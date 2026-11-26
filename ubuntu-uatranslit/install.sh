#!/usr/bin/env bash
# Installs the "Ukrainian (Mac Translit)" keyboard layout on Ubuntu.
#   ./install.sh              install
#   ./install.sh --uninstall  remove
# Run as your normal user; it asks for sudo itself.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
xkb="${XKB_ROOT:-/usr/share/X11/xkb}"
sudo_cmd=""
[ "$(id -u)" -eq 0 ] || sudo_cmd="sudo"

mode="install"
[ "${1:-}" = "--uninstall" ] && mode="uninstall"

if [ "$mode" = "install" ]; then
    $sudo_cmd install -m 644 "$here/uatranslit" "$xkb/symbols/uatranslit"
else
    $sudo_cmd rm -f "$xkb/symbols/uatranslit"
fi

# Register (or unregister) the layout so Settings can list it.
$sudo_cmd python3 -I - "$mode" "$xkb/rules/evdev.xml" <<'EOF'
import re, shutil, sys
mode, path = sys.argv[1:]
text = open(path, encoding="utf-8").read()
entry = """    <layout>
      <configItem>
        <name>uatranslit</name>
        <shortDescription>uk</shortDescription>
        <description>Ukrainian (Mac Translit)</description>
        <languageList><iso639Id>ukr</iso639Id></languageList>
      </configItem>
    </layout>
"""
clean = text.replace(entry, "")
if mode == "install":
    if "</layoutList>" not in clean:
        sys.exit("No </layoutList> in " + path)
    clean = re.sub(r"[ \t]*</layoutList>", lambda m: entry + m.group(0), clean, count=1)
if clean != text:
    shutil.copy2(path, path + ".bak")
    open(path, "w", encoding="utf-8").write(clean)
EOF

if [ "$mode" = "uninstall" ]; then
    echo "Removed. Log out and back in."
    exit 0
fi

# Optional: accented Latin letters via dead keys. Never overwrite an existing file.
if [ -e "$HOME/.XCompose" ]; then
    echo "~/.XCompose already exists, left unchanged (extra rules: $here/XCompose)."
else
    cp "$here/XCompose" "$HOME/.XCompose"
fi

cat <<'EOF'

Installed. Now:
  1. Log out and back in.
  2. Settings > Keyboard > Input Sources > "+" > search "Mac Translit"
     (it may be listed under Ukrainian).
  3. Switch layouts with Super+Space. Right Alt works like Option on the Mac.
EOF
