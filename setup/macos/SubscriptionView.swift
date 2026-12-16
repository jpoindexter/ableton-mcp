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

struct SubscriptionView: View {
    @State private var state: PlanState?
    @State private var busy = ""
    @State private var notice = ""
    @State private var welcome = false

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text("ChatGPT in Ableton").font(.title.bold())
            Text("Chat here in the Max device using your ChatGPT plan. Sign-in opens in your browser.")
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
        .padding(24).frame(width: 550, alignment: .leading)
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
        notice = action == "connect" ? "Finish signing in in your browser." : ""
        Task { @MainActor in
            defer { busy = "" }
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
