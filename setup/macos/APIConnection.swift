import AppKit
import Security

struct Failure: LocalizedError {
    let message: String
    init(_ message: String) { self.message = message }
    var errorDescription: String? { message }
}

final class NoRedirect: NSObject, URLSessionTaskDelegate {
    func urlSession(_ session: URLSession, task: URLSessionTask,
                    willPerformHTTPRedirection response: HTTPURLResponse,
                    newRequest request: URLRequest, completionHandler: @escaping (URLRequest?) -> Void) {
        completionHandler(nil)
    }
}

struct Connection {
    let profile: String
    let base: URL
    var identity: String { profile + " " + base.absoluteString }
    var item: [String: Any] {
        [kSecClass as String: kSecClassGenericPassword,
         kSecAttrService as String: "studio.theft.abletonmcp.api",
         kSecAttrAccount as String: identity]
    }

    init(_ input: [String: Any]) throws {
        guard let profile = input["profile"] as? String, ["openai","claude","groq","compatible"].contains(profile),
              let address = input["base"] as? String, let url = URL(string: address),
              let host = url.host, !host.isEmpty, url.user == nil, url.password == nil, url.query == nil,
              url.fragment == nil, url.scheme == "https" ||
                (url.scheme == "http" && ["127.0.0.1","localhost","[::1]","::1"].contains(host))
        else { throw Failure("Use an HTTPS API base URL or an HTTP loopback address.") }
        self.profile = profile
        self.base = url
    }

    func manageKey() throws -> String {
        let app = NSApplication.shared
        app.setActivationPolicy(.regular)
        app.finishLaunching()
        app.activate(ignoringOtherApps: true)
        let alert = NSAlert()
        alert.messageText = "API key for " + profile
        alert.informativeText = base.absoluteString + "\nAPI billing · Stored in your macOS Keychain"
        let field = NSSecureTextField(frame: NSRect(x: 0, y: 0, width: 360, height: 24))
        field.placeholderString = "New API key"
        alert.accessoryView = field
        alert.window.initialFirstResponder = field
        alert.addButton(withTitle: "Save key")
        alert.addButton(withTitle: "Cancel")
        alert.addButton(withTitle: "Remove key")
        alert.window.level = .floating
        alert.window.center()
        alert.window.makeKeyAndOrderFront(nil)
        app.activate(ignoringOtherApps: true)
        let answer = alert.runModal()
        defer { field.stringValue = "" }
        if answer == .alertThirdButtonReturn {
            let code = SecItemDelete(item as CFDictionary)
            guard code == errSecSuccess || code == errSecItemNotFound else { throw Failure("Keychain could not remove this key.") }
            return "Key removed."
        }
        guard answer == .alertFirstButtonReturn else { return "Cancelled." }
        let key = field.stringValue.trimmingCharacters(in: .whitespacesAndNewlines)
        guard !key.isEmpty, !key.contains(where: { $0.isNewline }) else { throw Failure("Enter a single-line API key.") }
        let change = [kSecValueData as String: Data(key.utf8)]
        var code = SecItemUpdate(item as CFDictionary, change as CFDictionary)
        if code == errSecItemNotFound { code = SecItemAdd(item.merging(change) { _, rhs in rhs } as CFDictionary, nil) }
        guard code == errSecSuccess else { throw Failure("Keychain could not save this key.") }
        return "Key saved."
    }

    func key() throws -> String {
        var query = item
        query[kSecReturnData as String] = true
        var result: CFTypeRef?
        let code = SecItemCopyMatching(query as CFDictionary, &result)
        guard code != errSecItemNotFound else { throw Failure("Missing API key. Open Connection and choose Manage key.") }
        guard code == errSecSuccess, let data = result as? Data, let key = String(data: data, encoding: .utf8)
        else { throw Failure("Keychain access unavailable.") }
        return key
    }

    func request(_ action: String, _ input: [String: Any]) async throws -> Any {
        let secret = try key()
        let config = URLSessionConfiguration.ephemeral
        config.httpShouldSetCookies = false
        config.urlCredentialStorage = nil
        config.urlCache = nil
        let session = URLSession(configuration: config, delegate: NoRedirect(), delegateQueue: nil)
        defer { session.invalidateAndCancel() }
        var url = base.appendingPathComponent(action == "catalog" ? "models" : profile == "claude" ? "messages" : "chat/completions")
        var models = [String]()
        var cursors = Set<String>()
        while true {
            var req = URLRequest(url: url)
            req.timeoutInterval = action == "catalog" ? 15 : 90
            if profile == "claude" {
                req.setValue(secret, forHTTPHeaderField: "x-api-key")
                req.setValue("2023-06-01", forHTTPHeaderField: "anthropic-version")
            } else { req.setValue("Bearer " + secret, forHTTPHeaderField: "Authorization") }
            if action == "chat" {
                guard let body = input["body"] as? [String: Any] else { throw Failure("Missing chat request.") }
                req.httpMethod = "POST"
                req.setValue("application/json", forHTTPHeaderField: "Content-Type")
                req.httpBody = try JSONSerialization.data(withJSONObject: body)
            }
            let data: Data, reply: URLResponse
            do { (data,reply) = try await session.data(for: req) }
            catch { throw Failure("API offline or unreachable. Check the server and URL.") }
            switch (reply as? HTTPURLResponse)?.statusCode {
            case 200: break
            case 401,403: throw Failure("Invalid API key or access denied for this destination.")
            case 429: throw Failure("API rate limit reached. Try again later.")
            case 404,405,501:
                if action == "catalog" { return ["manual": true, "ids": []] as [String: Any] }
                throw Failure("API model or route unavailable. Refresh the connection.")
            default: throw Failure("API request failed (HTTP " + String((reply as? HTTPURLResponse)?.statusCode ?? 0) + ").")
            }
            guard let obj = try? JSONSerialization.jsonObject(with: data) as? [String: Any],
                  let display = String(data: try JSONSerialization.data(withJSONObject: obj, options: .withoutEscapingSlashes), encoding: .utf8),
                  !display.contains(secret) else { throw Failure("Unsafe or unreadable API response.") }
            if action == "chat" { return obj }
            guard let rows = obj["data"] as? [[String: Any]] else { throw Failure("Unreadable API model catalog.") }
            models += rows.compactMap { $0["id"] as? String }
            if profile != "claude" || obj["has_more"] as? Bool != true { return ["manual": false, "ids": models] as [String: Any] }
            guard let cursor = obj["last_id"] as? String, cursors.insert(cursor).inserted,
                  var next = URLComponents(url: url, resolvingAgainstBaseURL: false) else { throw Failure("Invalid model catalog cursor.") }
            next.queryItems = [URLQueryItem(name: "after_id", value: cursor)]
            guard let nextURL = next.url else { throw Failure("Invalid model catalog cursor.") }
            url = nextURL
        }
    }
}

func output(_ reply: [String: Any]) {
    if let data = try? JSONSerialization.data(withJSONObject: reply) { FileHandle.standardOutput.write(data) }
}

let data = FileHandle.standardInput.readDataToEndOfFile()
do {
    guard let input = try JSONSerialization.jsonObject(with: data) as? [String: Any],
          let action = input["action"] as? String, ["key","catalog","chat"].contains(action) else { throw Failure("Unknown API action.") }
    let connection = try Connection(input)
    if action == "key" { output(["value": try connection.manageKey()]) }
    else {
        Task {
            do { output(["value": try await connection.request(action, input)]) }
            catch { output(["error": error.localizedDescription]) }
            exit(0)
        }
        dispatchMain()
    }
} catch { output(["error": error.localizedDescription]) }
