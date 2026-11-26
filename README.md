# Ukrainian Translit keyboard layout

Type Ukrainian Cyrillic on the keys where the matching Latin letters are
(`a` → а, `w` → в). This is a port of a macOS "Ukrainian Translit" layout to
Ubuntu and Windows, with ґ added.

| Platform | Folder | Status |
|---|---|---|
| Ubuntu | [`ubuntu-uatranslit`](ubuntu-uatranslit) | Compiles with XQuartz `xkbcomp` on macOS; not yet tried on Ubuntu |
| Windows | [`windows-uatranslit`](windows-uatranslit) | Layout source only; not yet built or tried on Windows |

## Ubuntu

```bash
git clone https://github.com/gumslone/ukrainian-translit.git
```

```bash
bash ukrainian-translit/ubuntu-uatranslit/install.sh
```

Log out and back in, then open **Settings → Keyboard → Input Sources → +** and
search for "Mac Translit" (it may be listed under Ukrainian). Switch layouts
with **Super+Space**.

To remove it, run the same script with `--uninstall`. If a system update makes
the layout disappear, run the install script again.

The script also copies `XCompose` to `~/.XCompose` if you have none. It adds
accented Latin letters through the dead keys and has not been tested.
`--uninstall` leaves that file in place.

## Windows

Build `uatransl.klc` with Microsoft Keyboard Layout Creator 1.4, then run the
generated setup program. Step-by-step instructions are in
[`windows-uatranslit/README.txt`](windows-uatranslit/README.txt).

## Typing

Right Alt (AltGr) works like Option on the Mac.

| Keys | Types |
|---|---|
| AltGr + `g` | ґ |
| AltGr + Shift + `g` | Ґ |
| AltGr + `e` | ё |
| `ß` key (right of `0`) | ї |
| Caps Lock + `ß` key | Ї |
| AltGr + `´` key (two right of `0`) | ' (apostrophe) |

Key names follow a German keyboard. Letters are assigned by physical position.

With Caps Lock on, Shift types a lowercase letter.

## Regenerating

Each folder has a `convert.py` that reads a macOS `.keylayout` file, which is
not included in this repository. Run it with `python3`:

```bash
python3 ubuntu-uatranslit/convert.py "Ukrainian Translit.keylayout" ubuntu-uatranslit
```

```bash
python3 windows-uatranslit/convert.py "Ukrainian Translit.keylayout" windows-uatranslit/uatransl.klc
```
