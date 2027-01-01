#!/bin/bash
# Zeitgeist365 desktop wallpaper for macOS. Sets today's screenshot, with the date and quote, as your wallpaper.
#   Try it once:       bash zeitgeist365-mac.sh
#   Do it every day:   bash zeitgeist365-mac.sh install
#   Stop doing it:     bash zeitgeist365-mac.sh uninstall
# The first run asks for permission to control System Events. It only writes to the two places named below.
set -euo pipefail
SITE="${SITE:-https://enragedantelope.github.io/Zeitgeist365/}"; SITE="${SITE%/}/"
DIR="$HOME/Library/Application Support/Zeitgeist365"
JOB="$HOME/Library/LaunchAgents/zeitgeist365.wallpaper.plist"

if [ "${1:-}" = uninstall ]; then
  launchctl unload "$JOB" 2>/dev/null || true; rm -f "$JOB"
  echo "Done. The daily change is off. Your current wallpaper stays until you pick another."; exit 0
fi
mkdir -p "$DIR"
if [ "${1:-}" = install ]; then
  [ "$0" -ef "$DIR/wallpaper.sh" ] || cp "$0" "$DIR/wallpaper.sh"
  mkdir -p "$(dirname "$JOB")"
  cat > "$JOB" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>Label</key><string>zeitgeist365.wallpaper</string>
<key>ProgramArguments</key><array><string>/bin/bash</string><string>$DIR/wallpaper.sh</string></array>
<key>EnvironmentVariables</key><dict><key>SITE</key><string>$SITE</string></dict>
<key>RunAtLoad</key><true/>
<key>StartCalendarInterval</key><dict><key>Hour</key><integer>0</integer><key>Minute</key><integer>5</integer></dict>
</dict></plist>
PLIST
  launchctl unload "$JOB" 2>/dev/null || true; launchctl load "$JOB"
  echo "Installed. Your wallpaper will change just after midnight, or when your Mac next wakes up."; exit 0
fi
TODAY="$(date +%m-%d)"; FILE="$DIR/$(date +%Y-%m-%d).jpg"
curl -fsSL "${SITE}cards/$TODAY.jpg" -o "$FILE.part"; mv "$FILE.part" "$FILE"
osascript -e "tell application \"System Events\" to tell every desktop to set picture to \"$FILE\""
find "$DIR" -name '*.jpg' ! -path "$FILE" -delete
