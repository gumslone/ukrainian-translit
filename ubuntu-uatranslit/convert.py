"""Convert a Ukelele .keylayout into an XKB symbols file and an XCompose file."""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

src, out_dir = sys.argv[1], sys.argv[2]
text = open(src, encoding="utf-8").read().replace('version="1.1"', 'version="1.0"')
text = re.sub(r"<!DOCTYPE[^>]*>", "", text)
text = re.sub(r"&#x00(?:[01][0-9A-Fa-f]|7[Ff]);", "", text)  # control chars
root = ET.fromstring(text)

actions = {a.get("id"): {w.get("state"): w for w in a} for a in root.find("actions")}
maps = {int(m.get("index")): {int(k.get("code")): k for k in m} for m in root.find("keyMapSet")}
DEAD = {"1": "dead_circumflex", "2": "dead_acute", "3": "dead_grave",
        "4": "dead_diaeresis", "5": "dead_tilde"}

# macOS virtual key code -> XKB key name (physical position)
KEYS = {
    10: "TLDE", 18: "AE01", 19: "AE02", 20: "AE03", 21: "AE04", 23: "AE05", 22: "AE06",
    26: "AE07", 28: "AE08", 25: "AE09", 29: "AE10", 27: "AE11", 24: "AE12",
    12: "AD01", 13: "AD02", 14: "AD03", 15: "AD04", 17: "AD05", 16: "AD06",
    32: "AD07", 34: "AD08", 31: "AD09", 35: "AD10", 33: "AD11", 30: "AD12",
    0: "AC01", 1: "AC02", 2: "AC03", 3: "AC04", 5: "AC05", 4: "AC06",
    38: "AC07", 40: "AC08", 37: "AC09", 41: "AC10", 39: "AC11", 42: "BKSL",
    50: "LSGT", 6: "AB01", 7: "AB02", 8: "AB03", 9: "AB04", 11: "AB05",
    45: "AB06", 46: "AB07", 43: "AB08", 47: "AB09", 44: "AB10",
}

CYRILLIC = dict(zip(
    "абвгдежзийклмнопрстуфхцчшщьюяыэё",
    "a be ve ghe de ie zhe ze i shorti ka el em en o pe er es te u ef ha tse che "
    "sha shcha softsign yu ya yeru e io".split()))


def keysym(char):
    if not char or unicodedata.category(char) == "Co":  # empty or Apple logo
        return "NoSymbol"
    low = char.lower()
    ukr = {"є": "ie", "і": "i", "ї": "yi", "ґ": "ghe_with_upturn"}
    if low in ukr or low in CYRILLIC:
        prefix = "Ukrainian" if low in ukr else "Cyrillic"
        name = ukr.get(low) or CYRILLIC[low]
        if char != low:
            name = name.upper()
        return f"{prefix}_{name}"
    return f"U{ord(char):04X}"


def lookup(index, code):
    key = maps[index].get(code)
    if key is None:
        return "NoSymbol"
    if key.get("action") is None:
        return keysym(key.get("output"))
    when = actions[key.get("action")]["none"]
    if when.get("next"):
        return DEAD[when.get("next")]
    return keysym(when.get("output"))


lines = [
    "// Generated from the macOS layout 'Ukrainian Translit'",
    "default partial alphanumeric_keys",
    'xkb_symbols "basic" {',
    '    name[Group1] = "Ukrainian (Mac Translit)";',
    "",
]
for code, name in KEYS.items():
    # mac maps: 0 plain, 1 shift, 2 caps lock, 3 option, 4 shift+option
    plain, shift, caps, opt, shift_opt = (lookup(i, code) for i in range(5))
    syms = [plain, shift, opt, shift_opt]
    if caps == shift and plain != shift:
        kind = "FOUR_LEVEL_SEMIALPHABETIC"
    elif caps == plain:
        kind = "FOUR_LEVEL"
    else:  # Caps Lock gives something neither plain nor Shift does
        kind = "FOUR_LEVEL_PLUS_LOCK"
        syms.append(caps)
    lines.append(f'    key <{name}> {{ type[Group1] = "{kind}", '
                 f'symbols[Group1] = [ {", ".join(syms)} ] }};')
lines += ["", '    include "level3(ralt_switch)"', "};", ""]
open(f"{out_dir}/uatranslit", "w", encoding="utf-8").write("\n".join(lines))

# Dead keys followed by Cyrillic letters produce accented Latin letters on the Mac.
compose = ['include "%L"', ""]
for states in actions.values():
    base = states.get("none")
    if base is None or not base.get("output"):
        continue
    for state, when in states.items():
        if state in DEAD and when.get("output"):
            compose.append(f'<{DEAD[state]}> <{keysym(base.get("output"))}> : "{when.get("output")}"')
open(f"{out_dir}/XCompose", "w", encoding="utf-8").write("\n".join(compose) + "\n")
