import SwiftUI

struct PlanOption: Decodable, Identifiable {
    let id: String
    let name: String
}

private struct PlanState: Decodable {
    let accounts: [PlanOption]
    let active: String
    let models: [PlanOption]
    let selected: String
    let connected: Bool
    let allowed: Bool
    let welcome: Bool
}

private struct ChatGPTPlanView: View {
    @Binding var authorizing: Bool
    @State private var state: PlanState?
    @State private var busy = ""
    @State private var notice = ""
    @State private var welcome = false

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("Chat in Max").font(.headline)
            Text("Send uses the selected account’s ChatGPT allowance. Sign-in opens in your browser.")
            if let state, !state.accounts.isEmpty {
                LabeledContent("Account / workspace") {
                    Menu(state.accounts.first { $0.id == state.active }?.name ?? "Choose account") {
                        ForEach(state.accounts) { option in
                            Button(option.name) { start("connect", client: option.id) }
                        }
                    }
                }
            }
            HStack {
                Button(state?.connected == true ? "Add account" : "Continue with ChatGPT") {
                    start("connect", client: state?.connected == true ? "" : state?.active ?? "")
                }
                if let state, state.connected {
                    if !state.allowed { Button("Enable plan usage") { start("connect") } }
                    Button("Disconnect") { start("disconnect") }
                } else if let state, !state.accounts.isEmpty {
                    Button("Add account") { start("connect", client: "") }
                }
            }.disabled(!busy.isEmpty)
            if busy == "connect" {
                Button("Cancel sign-in") { Task { _ = try? await command("cancel") } }
            }
            if let state, state.allowed {
                Divider()
                LabeledContent("Model") {
                    Menu(state.models.first { $0.id == state.selected }?.name ?? "Choose a model") {
                        ForEach(state.models) { model in
                            Button(model.name) { start("select", model: model.id) }
                        }
                    }.disabled(state.models.isEmpty || !busy.isEmpty)
                }
                if state.models.isEmpty { Text("No eligible models available.") }
                HStack {
                    Button("Refresh models") { start("models") }.disabled(!busy.isEmpty)
                    Link("Manage usage", destination: URL(string: "https://chatgpt.com/settings/usage")!)
                }
                Text("Using ChatGPT plan · Select ChatGPT in the device and press Send.").font(.callout)
            } else {
                Text(state?.connected == true ? "Signed in · Plan usage disabled" : "Disconnected")
            }
            if !notice.isEmpty { Text(notice).textSelection(.enabled) }
            if !busy.isEmpty { ProgressView().controlSize(.small) }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .onAppear { start("state") }
        .alert("You’re using your ChatGPT plan", isPresented: $welcome) {
            Button("Got it") { start("welcome") }
        } message: { Text("Eligible requests use your ChatGPT plan or credits. Use Manage usage to review your limits.") }
    }

    private func command(_ action: String, client: String? = nil, model: String = "") async throws -> PlanState {
        let request = ["action": action, "client": client ?? state?.active ?? "", "model": model]
        let payload = try JSONEncoder().encode(request)
        return try await perform(["subscription", String(decoding: payload, as: UTF8.self)], as: PlanState.self)
    }

    private func start(_ action: String, client: String? = nil, model: String = "") {
        guard busy.isEmpty else { return }
        busy = action
        authorizing = action == "connect"
        notice = action == "connect" ? "Finish signing in in your browser." : ""
        Task { @MainActor in
            defer { busy = ""; authorizing = false }
            do {
                state = try await command(action, client: client, model: model)
                if action == "state", state?.allowed == true { state = try await command("models") }
                notice = ""
                welcome = state?.welcome == true
            } catch {
                notice = error.localizedDescription
                state = try? await command("state")
            }
        }
    }
}

private enum SubscriptionRoute: String, CaseIterable {
    case chatGPT = "ChatGPT"
    case claude = "Claude Code"
    case google = "Google Antigravity"

    var cli: String { self == .claude ? "claude" : "agy" }
    var providerURL: URL {
        URL(string: self == .claude ? "https://code.claude.com/docs/en/setup" : "https://antigravity.google/docs/install/?tab=cli")!
    }

    func launch() async throws {
        guard self != .chatGPT, let tool = Bundle.main.url(forResource: "ableton-tempo", withExtension: nil) else {
            throw SetupFailure(message: "The packaged tempo tool is missing. Reinstall AbletonMCP Setup.")
        }
        let files = FileManager.default
        let support = try files.url(for: .applicationSupportDirectory, in: .userDomainMask, appropriateFor: nil, create: true)
        let workspace = support.appendingPathComponent("AbletonMCP Setup/Subscriptions/").appendingPathComponent(cli)
        let config = workspace.appendingPathComponent(self == .claude ? ".mcp.json" : ".agents/mcp_config.json")
        try files.createDirectory(at: config.deletingLastPathComponent(), withIntermediateDirectories: true)
        let data = try JSONSerialization.data(withJSONObject: ["mcpServers": ["ableton-tempo": ["command": tool.path, "args": [] as [String]]]], options: [.sortedKeys, .prettyPrinted])
        func install(_ data: Data, at file: URL) throws {
            if files.fileExists(atPath: file.path) {
                guard try Data(contentsOf: file) == data else {
                    throw SetupFailure(message: "The existing file differs. Review it in Finder before retrying: " + file.path)
                }
            } else {
                try data.write(to: file, options: .withoutOverwriting)
            }
        }
        try install(data, at: config)
        let launcher = workspace.appendingPathComponent("Open provider.command")
        let script = """
        #!/bin/zsh
        cd -- "${0:A:h}" || exit 1
        export PATH="$PATH:$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin"
        if ! command -v \(cli) >/dev/null; then
          echo 'Install \(rawValue) CLI from its official setup page, then reopen it from Subscriptions.'
          exit 1
        fi
        echo 'Chat and sign-in are managed by \(rawValue). Check the account and plan in the client before sending.'
        exec \(cli)
        """
        try install(Data(script.utf8), at: launcher)
        try files.setAttributes([.posixPermissions: 0o700], ofItemAtPath: launcher.path)
        guard let terminal = NSWorkspace.shared.urlForApplication(withBundleIdentifier: "com.apple.Terminal") else {
            throw SetupFailure(message: "Terminal is unavailable.")
        }
        _ = try await NSWorkspace.shared.open([launcher], withApplicationAt: terminal, configuration: .init())
    }
}

struct SubscriptionView: View {
    @State private var authorizing = false
    @State private var route = SubscriptionRoute.chatGPT
    @State private var notice = ""

    var body: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                Text("Use a subscription").font(.title.bold())
                Picker("Subscription", selection: $route) {
                    ForEach(SubscriptionRoute.allCases, id: \.self) { Text($0.rawValue).tag($0) }
                }.pickerStyle(.segmented).disabled(authorizing)
                if route == .chatGPT {
                    ChatGPTPlanView(authorizing: $authorizing)
                } else {
                    Text("Chat in " + route.rawValue).font(.headline)
                    Text(route == .claude
                         ? "Claude Code manages sign-in and usage. Choose your Claude plan in the CLI."
                         : "Antigravity manages sign-in and usage. Choose your Google account and check its plan in the CLI.")
                    Text("Open a dedicated Terminal workspace with Ableton’s read-only tempo tool. Review the MCP connection in /mcp, then ask for the tempo there.")
                    HStack {
                        Button("Open " + route.rawValue + " CLI") {
                            let selected = route
                            Task { @MainActor in
                                do {
                                    try await selected.launch()
                                    if route == selected { notice = "Continue in Terminal. Account and connection status appear in the provider." }
                                } catch { if route == selected { notice = error.localizedDescription } }
                            }
                        }
                        Link("Install CLI", destination: route.providerURL)
                    }
                    if !notice.isEmpty { Text(notice).textSelection(.enabled) }
                }
                Divider()
                Text("For API billing or local inference, choose that connection in Max.").font(.callout)
            }.padding(24).frame(maxWidth: .infinity, alignment: .leading)
        }.onChange(of: route) { _ in notice = "" }
    }
}
