import AppKit
import SwiftUI

struct SetupFailure: LocalizedError {
    let message: String
    var errorDescription: String? { message }
}

struct Connection: Decodable {
    let live: LiveStatus
    let account: String
    let registered: Bool
}

enum LiveStatus: Decodable {
    case connected(Double)
    case unavailable(String)

    init(from decoder: Decoder) throws {
        let value = try decoder.singleValueContainer()
        if let tempo = try? value.decode(Double.self) {
            self = .connected(tempo)
        } else {
            self = .unavailable(try value.decode(String.self))
        }
    }

    var description: String {
        switch self {
        case .connected(let tempo): return "Connected · \(tempo.formatted()) BPM"
        case .unavailable(let reason): return reason
        }
    }

    var connected: Bool {
        if case .connected = self { return true }
        return false
    }
}

struct Reply<Value: Decodable>: Decodable {
    let value: Value?
    let error: String?
}

func perform<Value: Decodable>(_ args: [String], as: Value.Type) async throws -> Value {
    try await Task.detached {
        guard let executable = Bundle.main.url(forResource: "ableton-tempo", withExtension: nil) else {
            throw SetupFailure(message: "The bundled bridge is missing. Extract a fresh copy of the app.")
        }
        let process = Process()
        let pipe = Pipe()
        process.executableURL = executable
        process.arguments = args
        process.standardOutput = pipe
        try process.run()
        let data = pipe.fileHandleForReading.readDataToEndOfFile()
        process.waitUntilExit()
        let reply = try JSONDecoder().decode(Reply<Value>.self, from: data)
        guard process.terminationStatus == 0, let value = reply.value else {
            throw SetupFailure(message: reply.error ?? "Could not finish the request.")
        }
        return value
    }.value
}

@main
struct SetupApp: App {
    @State private var tab = "chat"
    @State private var clip: ClipSnapshot?
    var body: some Scene {
        Window("AbletonMCP Setup", id: "setup") {
            TabView(selection: $tab) {
                ChatView(clip: $clip).tabItem { Text("Chat") }.tag("chat")
                SetupView().tabItem { Text("Setup") }.tag("setup")
                SubscriptionView().tabItem { Text("Subscriptions") }.tag("plan")
            }.frame(width: 600, height: 560)
            .onOpenURL { url in
                if let snapshot = ClipSnapshot(url: url) {
                    clip = snapshot
                    tab = "chat"
                    NSApp.activate(ignoringOtherApps: true)
                } else if url.scheme == "abletonmcp-setup", ["subscriptions", "chatgpt"].contains(url.host ?? "") {
                    tab = "plan"
                    NSApp.activate(ignoringOtherApps: true)
                }
            }
        }.windowResizability(.contentSize)
    }
}

struct SetupView: View {
    @AppStorage("library") var library = FileManager.default.homeDirectoryForCurrentUser
        .appendingPathComponent("Music/Ableton/User Library").path
    @State private var connection: Connection?
    @State private var busy = true
    @State private var message = ""
    @State private var answer = ""

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Connect Codex to Ableton").font(.title.bold())
            GroupBox("Live User Library") {
                HStack {
                    Text(library).lineLimit(2).truncationMode(.middle)
                    Spacer()
                    Button("Choose…") { chooseLibrary() }
                }.padding(6)
            }
            Button("Install connection") { submit("install") }
            Divider()
            LabeledContent("Ableton Live", value: connection?.live.description ?? "Checking…").fixedSize(horizontal: false, vertical: true)
            LabeledContent("Codex sign-in", value: connection?.account ?? "Checking…").fixedSize(horizontal: false, vertical: true)
            LabeledContent("Tempo tool", value: connection?.registered == true ? "Registered" : "Setup required")
            HStack {
                Button("Refresh") { submit("status") }
                if connection?.account.hasPrefix("Install Codex") == true {
                    Button("Get Codex") {
                        NSWorkspace.shared.open(URL(string: "https://developers.openai.com/codex/quickstart/")!)
                    }
                }
            }
            if !message.isEmpty { Text(message).font(.callout).fixedSize(horizontal: false, vertical: true).textSelection(.enabled) }
            Divider()
            Text("Ask through the Codex agent").font(.headline)
            HStack {
                if let account = connection?.account, account.hasPrefix("Signed out") || account.hasPrefix("API billing") {
                    Button("Sign in with ChatGPT") { submit("login") }
                } else {
                    Button("What’s my tempo?") { submit("ask") }
                        .disabled(connection?.registered != true || connection?.live.connected != true ||
                                  connection?.account != "ChatGPT subscription")
                }
                if !answer.isEmpty { Text(answer).bold().textSelection(.enabled) }
                if busy { ProgressView().controlSize(.small) }
            }
        }
        .padding(24).frame(width: 550, alignment: .leading)
        .disabled(busy)
        .task { await execute("status") }
    }

    private func chooseLibrary() {
        let picker = NSOpenPanel()
        picker.canChooseDirectories = true
        picker.canChooseFiles = false
        picker.allowsMultipleSelection = false
        picker.prompt = "Use this library"
        if picker.runModal() == .OK, let url = picker.url { library = url.path }
    }

    private func submit(_ action: String) {
        guard !busy else { return }
        busy = true
        Task { await execute(action) }
    }

    @MainActor private func execute(_ action: String) async {
        answer = ""
        message = ""
        defer { busy = false }
        do {
            if action == "install" {
                message = try await perform(["install", library], as: String.self)
            } else if action == "login" {
                message = "Finish signing in in your browser."
                message = try await perform(["login"], as: String.self)
            } else if action == "ask" {
                answer = try await perform(["ask"], as: String.self)
            }
        } catch { message = error.localizedDescription }
        do { connection = try await perform(["status"], as: Connection.self) }
        catch {
            connection = nil
            answer = ""
            message = error.localizedDescription
        }
        if connection?.live.connected != true { answer = "" }
    }
}
