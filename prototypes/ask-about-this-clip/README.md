# Ask about this clip

This Apple Silicon Mac preview adds a right-click action for MIDI clips in Live 12 Suite beta. The matching Clip Chat Preview companion opens the snapshot in Set chat. The v2.2.1 Remote Script must be connected.

## Try the preview

1. Download all four assets (extension, companion ZIP, INSTALL.md and SHA256SUMS.txt) from the [clip chat prerelease](https://github.com/jpoindexter/ableton-mcp/releases/tag/v2.3.0-beta.1). From the download folder run `shasum -a 256 -c SHA256SUMS.txt` with all listed files present. Unzip the companion, move Clip Chat Preview.app to Applications, and open it once to register its clip URL. Keep the stable Setup app installed. New users need the [v2.2.1 Remote Script and setup instructions](https://github.com/jpoindexter/ableton-mcp/releases/tag/v2.2.1).
2. In Live beta, open Settings → Extensions and install Ask-about-this-clip.ablx. Confirm the publisher is Jason Poindexter and restart Live when prompted. Open a saved disposable Set. Right-click a MIDI clip and choose Extensions → Ask about this clip.
3. Check the track, length in beats and MIDI note count, then choose Ask in Set chat. Local facts works without a model. For Ollama, run qwen2.5:3b at 127.0.0.1:11434. ChatGPT plan uses the selected subscription account and model. Each Send on that route uses the account’s allowance.
4. Ask which track contains the clip, then ask a follow-up. The snapshot describes the clip at selection time. Select it again after changing it. The chat receives names, length and note count. It cannot hear audio or inspect individual notes.
5. To try muting, preview the track mute and apply it from the same clip. Use a disposable track and unmute it in Live afterward.

To remove the preview, expand the extension in Live’s Extensions settings, click Uninstall, then restart Live. Quit the preview companion and remove Clip Chat Preview.app. Leave the stable Setup app, Remote Script and chat data in place.

## Build from source

Use the official Extensions SDK 1.0.0-beta.2 download, its matching CLI and Node meeting that CLI’s engine requirement. Extract the SDK npm archive and install the supplied CLI archive in a temporary npm project. From the repository root:

```sh
python3 prototypes/ask-about-this-clip/build.py /path/to/sdk/package/dist/index.cjs /path/to/node_modules/.bin/ableton-extensions-cli Ask-about-this-clip.ablx
SIGN_ID=- bash setup/macos/build.sh --clip-preview
```

For a distributed companion, use a Developer ID Application identity and notarize and staple the app before zipping. The extension embeds the SDK runtime inside the application. The SDK archive and standalone runtime are excluded from the downloads.

## Previous local evidence

On Live Suite 12.4.25b4 the two Echo MIDI clips had different snapshots. Keys contained one note in four beats. Bass contained two notes in eight beats. Local Ollama answered clip questions. A two-turn ChatGPT test identified Keys and the four-beat length, remembered the nickname Lantern and returned the one-note count. That test reused the open Keys snapshot. Both tracks remained unmuted. These observations refer to the local prototype.

## Candidate verification

The first tester build used Live Suite 12.4.25b4 on Apple Silicon. The clean build’s companion and extension passed right-click chat checks for both Echo clips. Ollama remembered three repeats of four beats and answered 12 beats. In a separate question it confused a nickname with the saved clip name. Check model answers against the snapshot. Switching Sets or choosing Bass after previewing Keys blocked the edit. Applying to the original Keys track succeeded once. Both tracks were restored unmuted.

### Published download check

On the same Mac, the downloaded extension and notarized companion matched the release checksums. With an empty extension list and fresh companion chat profile, the installed download opened Bass / Echo from its right-click menu. Ollama answered eight beats and two notes. After uninstalling and restarting Live, the companion from the v2.2.1 download read 120 BPM. An independent Remote Script read showed Keys and Bass both unmuted.

Ableton and Live are trademarks of Ableton AG.
