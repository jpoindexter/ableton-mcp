import Foundation
import SwiftUI

struct SetTarget: Codable, Equatable {
    let instance: String
    let path: String
}

struct ClipSnapshot: Codable, Equatable {
    var selection: UUID?
    let target: SetTarget
    let name: String
    let track: String
    let beats: Double
    let notes: Int

    init?(url: URL) {
        guard url.scheme == "abletonmcp-clip", url.host == "chat",
              let value = URLComponents(url: url, resolvingAgainstBaseURL: false)?
                .queryItems?.first(where: { $0.name == "snapshot" })?.value,
              value.utf8.count <= 16000,
              let snapshot = try? JSONDecoder().decode(Self.self, from: Data(value.utf8)),
              snapshot.beats.isFinite, snapshot.beats >= 0, snapshot.notes >= 0 else { return nil }
        self = snapshot
        selection = UUID()
    }
}

private struct ChatMessage: Decodable, Identifiable {
    let id: Int
    let role: String
    let text: String
}

private struct PendingEdit: Decodable {
    let id: String
    let name: String
    let mute: Bool
    let track: String
}

private struct Conversation: Decodable {
    let target: SetTarget
    let name: String
    let messages: [ChatMessage]
    let pending: PendingEdit?
    let notice: String
}

private struct ChatRequest: Encodable {
    let route: String
    let selection: UUID?
    let client: String?
    let model: String?
    let clip: ClipSnapshot?
    let action: String
    let scope: String
    let target: SetTarget?
    let text: String
    let id: String?
}

// One serialized pipe keeps the Live connection and pending edit for this window's lifetime.
private final class ChatSession: ObservableObject, @unchecked Sendable {
    private let queue = DispatchQueue(label: "AbletonMCP.Chat")
    private var worker: Process?
    private var input: FileHandle?
    private var output: FileHandle?

    deinit { input?.closeFile() }

    func request(_ request: ChatRequest) async throws -> Conversation {
        try await withCheckedThrowingContinuation { continuation in
            queue.async {
                do {
                    if self.worker?.isRunning != true {
                        guard let url = Bundle.main.url(forResource: "ableton-tempo", withExtension: nil) else {
                            throw SetupFailure(message: "The packaged bridge is missing.")
                        }
                        let process = Process(), stdin = Pipe(), stdout = Pipe()
                        process.executableURL = url
                        process.arguments = ["chat"]
                        process.standardInput = stdin
                        process.standardOutput = stdout
                        try process.run()
                        self.worker = process
                        self.input = stdin.fileHandleForWriting
                        self.output = stdout.fileHandleForReading
                    }
                    var data = try JSONEncoder().encode(request)
                    data.append(10)
                    try self.input?.write(contentsOf: data)
                    var response = Data()
                    while response.last != 10 {
                        guard let chunk = self.output?.availableData, !chunk.isEmpty else {
                            throw SetupFailure(message: "Chat disconnected. Reconnect to Live.")
                        }
                        response.append(chunk)
                    }
                    let reply = try JSONDecoder().decode(Reply<Conversation>.self, from: response)
                    guard let value = reply.value else {
                        throw SetupFailure(message: reply.error ?? "Could not read the open Set.")
                    }
                    continuation.resume(returning: value)
                } catch { continuation.resume(throwing: error) }
            }
        }
    }
}

struct ChatView: View {
    @Binding var clip: ClipSnapshot?
    @StateObject private var session = ChatSession()
    @State private var scope = "set"
    @State private var route = "facts"
    @State private var plan: PlanState?
    @State private var conversation: Conversation?
    @State private var draft = ""
    @State private var notice = ""
    @State private var sending = false
    @State private var loading = false

    var body: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Connected Set").font(.caption).foregroundStyle(.secondary)
            Text(conversation?.name ?? "Waiting for Live").font(.title2.bold())
            if let path = conversation?.target.path, !path.isEmpty {
                Text(path).font(.caption).lineLimit(1).truncationMode(.middle).help(path)
            }
            Picker("Conversation", selection: $scope) {
                Text("Set chat").tag("set")
                Text("Global chat").tag("global")
            }.pickerStyle(.segmented).disabled(sending)
            ScrollViewReader { proxy in
                ScrollView {
                    VStack(alignment: .leading, spacing: 8) {
                        ForEach(conversation?.messages ?? []) { message in
                            Text(message.role).font(.caption.bold()).foregroundStyle(.secondary)
                            Text(message.text).textSelection(.enabled).id(message.id)
                        }
                    }.frame(maxWidth: .infinity, alignment: .leading)
                }.frame(height: 190)
                .onChange(of: conversation?.messages.last?.id) { id in
                    if let id { proxy.scrollTo(id, anchor: .bottom) }
                }
            }
            if scope == "set", let selected = clip {
                HStack {
                    Text("Clip snapshot · \(selected.track) / \(selected.name)").font(.headline)
                    Spacer()
                    Button("Clear clip") { clip = nil }
                }
                Picker("Answer with", selection: $route) {
                    Text("Clip facts").tag("facts")
                    Text("Ollama").tag("ollama")
                    Text("ChatGPT plan").tag("plan")
                }.pickerStyle(.segmented).disabled(sending)
                if route == "plan" {
                    Text(plan?.allowed == true && plan?.selected.isEmpty == false
                         ? "ChatGPT allowance · " + (plan?.selected ?? "") + " · Sends this snapshot and recent ChatGPT turns."
                         : "Choose a connected account and model in Subscriptions.")
                        .font(.caption)
                } else if route == "ollama" {
                    Text("Local Ollama · qwen2.5:3b").font(.caption)
                }
            }
            if clip == nil || route == "facts" { Text("Local chat · Save notes, ask for tempo or tracks, or type “mute” or “unmute” followed by a track name.")
                .font(.caption).foregroundStyle(.secondary) }
            HStack {
                TextField("Message", text: $draft).onSubmit { send("send") }
                Button("Send") { send("send") }.disabled(draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty)
            }.disabled(conversation == nil || sending)
            if let edit = conversation?.pending {
                HStack {
                    Text("\(edit.mute ? "Mute" : "Unmute") \(edit.track) in \(edit.name)?")
                    Spacer()
                    Button("Cancel edit") { send("cancel") }
                    Button("Apply edit") { send("apply") }
                }.disabled(sending)
            }
            if !notice.isEmpty { Text(notice).font(.callout).textSelection(.enabled) }
        }.padding(20).frame(width: 550)
        .task(id: route) {
            plan = nil
            if route == "plan" {
                do { plan = try await perform(["subscription", "{\"action\":\"state\"}"], as: PlanState.self) }
                catch { notice = error.localizedDescription }
            }
        }
        .onChange(of: clip) { selected in
            route = "facts"
            if selected != nil { scope = "set"; draft = "" }
        }
        .onChange(of: scope) { _ in
            if scope == "global" { clip = nil }
            conversation = nil
            draft = ""
            notice = ""
            Task { await refresh() }
        }
        .task {
            while !Task.isCancelled {
                await refresh()
                try? await Task.sleep(nanoseconds: 1_200_000_000)
            }
        }
    }

    @MainActor private func refresh() async {
        guard !loading && !sending else { return }
        loading = true
        defer { loading = false }
        await exchange("state")
    }

    private func send(_ action: String) {
        guard !sending, conversation != nil else { return }
        if action == "send" && draft.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty { return }
        if action == "send", clip != nil, route == "plan", plan?.allowed != true || plan?.selected.isEmpty != false {
            notice = "Choose a connected account and model in Subscriptions."
            return
        }
        sending = true
        Task { await exchange(action); sending = false }
    }

    @MainActor private func exchange(_ action: String) async {
        let selectedRoute = scope == "set" && clip != nil ? route : "facts"
        let request = ChatRequest(route: selectedRoute, selection: clip?.selection,
                                  client: selectedRoute == "plan" ? plan?.active : nil,
                                  model: selectedRoute == "plan" ? plan?.selected : nil, clip: scope == "set" ? clip : nil, action: action, scope: scope, target: conversation?.target,
                                  text: draft, id: conversation?.pending?.id)
        do {
            let result = try await session.request(request)
            guard request.scope == scope, action != "send" || request.clip == clip else { return }
            if conversation?.target != result.target && scope == "set" { draft = "" }
            if let selected = clip, selected == request.clip, selected.target != result.target {
                clip = nil
                draft = ""
                notice = "Set changed. Select the clip again."
            }
            let reconnected = conversation == nil
            conversation = result
            if !result.notice.isEmpty || (reconnected || action != "state") && clip == request.clip { notice = result.notice }
            if action == "send" { draft = "" }
        } catch {
            if request.scope == scope {
                if action == "state" { conversation = nil }
                notice = error.localizedDescription
            }
        }
    }
}
