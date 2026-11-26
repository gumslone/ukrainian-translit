"""Convert the Mac 'Ukrainian Translit' .keylayout into an MSKLC .klc file.

    python3 convert.py "Ukrainian Translit.keylayout" uatransl.klc
"""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

src, dst = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read().replace('version="1.1"', 'version="1.0"')
text = re.sub(r"<!DOCTYPE[^>]*>", "", text)
text = re.sub(r"&#x00(?:[01][0-9A-Fa-f]|7[Ff]);", "", text)  # control chars
root = ET.fromstring(text)

actions = {a.get("id"): {w.get("state"): w for w in a} for a in root.find("actions")}
dead_chars = {w.get("state"): w.get("output") for w in root.find("terminators")}
maps = {int(m.get("index")): {int(k.get("code")): k for k in m} for m in root.find("keyMapSet")}

# (Windows scan code, virtual key, macOS key code). The virtual keys follow the
# German layout, so Ctrl shortcuts match the Mac's Command shortcuts.
KEYS = [
    ("29", "OEM_5", 10), ("02", "1", 18), ("03", "2", 19), ("04", "3", 20), ("05", "4", 21),
    ("06", "5", 23), ("07", "6", 22), ("08", "7", 26), ("09", "8", 28), ("0a", "9", 25),
    ("0b", "0", 29), ("0c", "OEM_4", 27), ("0d", "OEM_6", 24),
    ("10", "Q", 12), ("11", "W", 13), ("12", "E", 14), ("13", "R", 15), ("14", "T", 17),
    ("15", "Z", 16), ("16", "U", 32), ("17", "I", 34), ("18", "O", 31), ("19", "P", 35),
    ("1a", "OEM_1", 33), ("1b", "OEM_PLUS", 30),
    ("1e", "A", 0), ("1f", "S", 1), ("20", "D", 2), ("21", "F", 3), ("22", "G", 5),
    ("23", "H", 4), ("24", "J", 38), ("25", "K", 40), ("26", "L", 37), ("27", "OEM_3", 41),
    ("28", "OEM_7", 39), ("2b", "OEM_2", 42),
    ("56", "OEM_102", 50), ("2c", "Y", 6), ("2d", "X", 7), ("2e", "C", 8), ("2f", "V", 9),
    ("30", "B", 11), ("31", "N", 45), ("32", "M", 46), ("33", "OEM_COMMA", 43),
    ("34", "OEM_PERIOD", 47), ("35", "OEM_MINUS", 44),
]


def code(char):
    return f"{ord(char):04x}"


def lookup(index, mac):
    """Return the .klc cell for one Mac key map and key ('@' marks a dead key)."""
    key = maps[index].get(mac)
    if key is None:
        return "-1"
    char = key.get("output")
    if key.get("action") is not None:
        when = actions[key.get("action")]["none"]
        if when.get("next"):
            return code(dead_chars[when.get("next")]) + "@"
        char = when.get("output")
    if not char or unicodedata.category(char) == "Co":  # empty or Apple logo
        return "-1"
    return code(char)


out = [
    'KBD\tuatransl\t"Ukrainian (Mac Translit)"', "",
    'COPYRIGHT\t"(c) 2026"', "",
    'COMPANY\t"Custom"', "",
    'LOCALENAME\t"uk-UA"', "",
    'LOCALEID\t"00000422"', "",
    "VERSION\t1.0", "",
    "SHIFTSTATE", "", "0", "1", "2", "6", "7", "",
    "LAYOUT", "",
]
for scan, vk, mac in KEYS:
    # mac maps: 0 plain, 1 shift, 2 caps, 3 option, 4 shift+option, 5 caps+option
    plain, shift, caps, opt, shift_opt, caps_opt = (lookup(i, mac) for i in range(6))
    sgcap = caps not in (plain, shift)
    flags = 1 if caps == shift and plain != shift else 0
    if caps_opt == shift_opt and opt != shift_opt:
        flags |= 4
    cap = "SGCap" if sgcap else str(flags)
    out.append("\t".join([scan, vk, cap, plain, shift, "-1", opt, shift_opt]))
    if sgcap:  # second row: Caps Lock, Caps Lock + Shift (on the Mac the same as Shift)
        out.append("\t".join(["-1", "-1", "", "0", caps, shift]))
out.append("\t".join(["39", "SPACE", "0", "0020", "0020", "0020", "-1", "-1"]))
out.append("\t".join(["53", "DECIMAL", "0", lookup(0, 65), lookup(0, 65), "-1", "-1", "-1"]))
out.append("")

# Dead keys: base character -> accented character, as on the Mac.
for state, dead in sorted(dead_chars.items()):
    out += [f"DEADKEY\t{code(dead)}", ""]
    for states in actions.values():
        base, when = states.get("none"), states.get(state)
        if base is not None and base.get("output") and when is not None and when.get("output"):
            out.append(f'{code(base.get("output"))}\t{code(when.get("output"))}')
    out += [f"0020\t{code(dead)}", ""]

names = {
    "01": "Esc", "0e": "Backspace", "0f": "Tab", "1c": "Enter", "1d": "Ctrl", "2a": "Shift",
    "36": '"Right Shift"', "37": '"Num *"', "38": "Alt", "39": "Space", "3a": '"Caps Lock"',
    **{f"{0x3b + i:02x}": f"F{i + 1}" for i in range(10)},
    "45": "Pause", "46": '"Scroll Lock"', "47": '"Num 7"', "48": '"Num 8"', "49": '"Num 9"',
    "4a": '"Num -"', "4b": '"Num 4"', "4c": '"Num 5"', "4d": '"Num 6"', "4e": '"Num +"',
    "4f": '"Num 1"', "50": '"Num 2"', "51": '"Num 3"', "52": '"Num 0"', "53": '"Num Del"',
    "54": '"Sys Req"', "57": "F11", "58": "F12",
}
extended = {
    "1c": '"Num Enter"', "1d": '"Right Ctrl"', "35": '"Num /"', "37": '"Prnt Scrn"',
    "38": '"Right Alt"', "45": '"Num Lock"', "46": "Break", "47": "Home", "48": "Up",
    "49": '"Page Up"', "4b": "Left", "4d": "Right", "4f": "End", "50": "Down",
    "51": '"Page Down"', "52": "Insert", "53": "Delete", "5b": '"Left Windows"',
    "5c": '"Right Windows"', "5d": "Application",
}
for title, table in (("KEYNAME", names), ("KEYNAME_EXT", extended)):
    out += [title, ""] + [f"{k}\t{v}" for k, v in table.items()] + [""]
out += ["KEYNAME_DEAD", ""]
out += [f'{code(c)}\t"{unicodedata.name(c)}"' for _, c in sorted(dead_chars.items())]
out += [
    "", "DESCRIPTIONS", "", "0409\tUkrainian (Mac Translit)", "",
    "LANGUAGENAMES", "", "0409\tUkrainian (Ukraine)", "", "ENDKBD", "",
]

# MSKLC expects UTF-16 with a byte order mark and Windows line endings.
with open(dst, "wb") as f:
    f.write(b"\xff\xfe" + "\r\n".join(out).encode("utf-16-le"))
