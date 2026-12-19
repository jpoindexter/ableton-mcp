#!/bin/bash
set -eu
: "${SIGN_ID:?Set SIGN_ID to a Developer ID Application identity or - for a local ad-hoc build}"
freeze_args=(--onefile)
app_sign=(--sign "$SIGN_ID")
if [[ "$SIGN_ID" != "-" ]]; then
    freeze_args+=(--codesign-identity "$SIGN_ID")
    app_sign+=(--options runtime --timestamp)
fi
cd "$(dirname "$0")/../.."
work="$PWD/build/mac-setup"
app="$PWD/dist/AbletonMCP Setup.app"
archive="$PWD/dist/AbletonMCP-Setup-macOS-arm64.zip"
if [[ "${1:-}" == "--clip-preview" ]]; then
    app="$PWD/dist/Clip Chat Preview.app"
    archive="$PWD/dist/Clip-Chat-Preview-macOS-arm64.zip"
fi
resources="$app/Contents/Resources"
mkdir -p "$work" "$resources" "$app/Contents/MacOS"
uv venv --allow-existing --python 3.13 "$work/env"
uv export --frozen --no-dev --no-emit-project --format requirements-txt --output-file "$work/runtime.txt" >/dev/null
uv pip install --python "$work/env/bin/python" -r "$work/runtime.txt" 'pyinstaller==6.19.0'
"$work/env/bin/python" -m PyInstaller --noconfirm "${freeze_args[@]}" --target-arch arm64 --paths "$PWD" --copy-metadata mcp --name ableton-tempo --specpath "$work" --workpath "$work/freeze" --distpath "$resources" setup/macos/bridge.py
cp AbletonMCP_Remote_Script/__init__.py "$resources/RemoteScript.py"
xcrun swiftc -parse-as-library -target arm64-apple-macos13.0 -O setup/macos/Setup.swift setup/macos/ChatView.swift setup/macos/SubscriptionView.swift -o "$app/Contents/MacOS/Setup"
mkdir -p "$app/Contents/Helpers"
xcrun swiftc -target arm64-apple-macos13.0 -O setup/macos/APIConnection.swift -o "$app/Contents/Helpers/api-connection"
codesign --force "${app_sign[@]}" "$app/Contents/Helpers/api-connection"
cp setup/macos/Info.plist "$app/Contents/Info.plist"
if [[ "${1:-}" == "--clip-preview" ]]; then
    plist="$app/Contents/Info.plist"
    /usr/libexec/PlistBuddy -c 'Set :CFBundleIdentifier studio.theft.abletonmcp.setup.clip-preview' "$plist"
    /usr/libexec/PlistBuddy -c 'Set :CFBundleName Clip Chat Preview' "$plist"
    /usr/libexec/PlistBuddy -c 'Set :CFBundleShortVersionString 2.3.0' "$plist"
    /usr/libexec/PlistBuddy -c 'Delete :CFBundleURLTypes:0:CFBundleURLSchemes:0' "$plist"
fi
codesign --force "${app_sign[@]}" "$app"
ditto -c -k --keepParent "$app" "$archive"
