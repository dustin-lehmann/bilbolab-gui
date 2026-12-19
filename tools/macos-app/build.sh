#!/bin/bash
# Build a Mac app for one bilbolab-gui application (see README.md).
#
#   tools/macos-app/build.sh --name CrazyflieLab --icon path/to/icon.svg
#
# Options:
#   --name   app name (window, Dock, menu)                                  required
#   --match  name or id of the GUI to find in the network                   default: the app name
#   --url    address to try while nothing has been found (optional)
#   --icon   .svg or .png, square (padded to the macOS icon grid)            default: none (generic icon)
#   --id     bundle identifier                                               default de.bilbolab.<name lower case>
#   --out    folder for the .app                                             default tools/macos-app/build
# Needs the Xcode command line tools (swiftc, iconutil); rsvg-convert (Homebrew librsvg) for an .svg icon.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
NAME=""
URL=""
MATCH=""
ICON=""
ID=""
OUT="$HERE/build"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --name) NAME="$2"; shift 2 ;;
    --url) URL="$2"; shift 2 ;;
    --match) MATCH="$2"; shift 2 ;;
    --icon) ICON="$2"; shift 2 ;;
    --id) ID="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    -h|--help) sed -n '2,13p' "$0"; exit 0 ;;
    *) echo "Unknown option $1" >&2; exit 1 ;;
  esac
done
[[ -n "$NAME" ]] || { echo "--name is required" >&2; exit 1; }
[[ -n "$ID" ]] || ID="de.bilbolab.$(echo "$NAME" | tr '[:upper:]' '[:lower:]' | tr -cd 'a-z0-9.-')"

APP="$OUT/$NAME.app"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

echo "Compiling…"
swiftc -O -o "$APP/Contents/MacOS/$NAME" "$HERE/main.swift" "$HERE/discovery.swift" -framework Cocoa -framework WebKit

ICON_ENTRY=""
if [[ -n "$ICON" ]]; then
  echo "Icon…"
  SRC="$TMP/icon.png"
  case "$ICON" in
    *.svg) rsvg-convert -w 824 -h 824 "$ICON" -o "$SRC" ;;
    *) sips -z 824 824 "$ICON" --out "$SRC" >/dev/null ;;
  esac
  # macOS icon grid: the artwork is 824 of 1024 px, centred
  sips --padToHeightWidth 1024 1024 "$SRC" --out "$TMP/icon1024.png" >/dev/null
  SET="$TMP/icon.iconset"
  mkdir -p "$SET"
  for size in 16 32 128 256 512; do
    sips -z $size $size "$TMP/icon1024.png" --out "$SET/icon_${size}x${size}.png" >/dev/null
    sips -z $((size * 2)) $((size * 2)) "$TMP/icon1024.png" --out "$SET/icon_${size}x${size}@2x.png" >/dev/null
  done
  iconutil -c icns "$SET" -o "$APP/Contents/Resources/AppIcon.icns"
  ICON_ENTRY="<key>CFBundleIconFile</key><string>AppIcon</string>"
fi

cat > "$APP/Contents/Info.plist" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>CFBundleName</key><string>$NAME</string>
  <key>CFBundleDisplayName</key><string>$NAME</string>
  <key>CFBundleExecutable</key><string>$NAME</string>
  <key>CFBundleIdentifier</key><string>$ID</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>1.0</string>
  <key>CFBundleVersion</key><string>1</string>
  <key>LSMinimumSystemVersion</key><string>13.3</string>
  <key>NSHighResolutionCapable</key><true/>
  <key>NSPrincipalClass</key><string>NSApplication</string>
  $ICON_ENTRY
  <key>BLGDefaultURL</key><string>$URL</string>
  <key>BLGMatch</key><string>$MATCH</string>
  <!-- the GUI is served over plain http in the lab network -->
  <key>NSAppTransportSecurity</key>
  <dict>
    <key>NSAllowsArbitraryLoads</key><true/>
    <key>NSAllowsLocalNetworking</key><true/>
  </dict>
  <key>NSLocalNetworkUsageDescription</key>
  <string>$NAME connects to the GUI of the robot application in your network.</string>
</dict>
</plist>
EOF

codesign --force --deep --sign - "$APP" >/dev/null 2>&1  # ad hoc: runs on this Mac without a Gatekeeper prompt
echo "Built $APP (finds: ${MATCH:-$NAME})"
