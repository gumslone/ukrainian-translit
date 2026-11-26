# Ukrainian Translit keyboard layout

Type Ukrainian Cyrillic on the keys where the matching Latin letters are
(`a` → а, `w` → в). The repository holds a macOS "Ukrainian Translit" layout
with ґ added, and ports of it to Ubuntu and Windows.

| Platform | Folder | Status |
|---|---|---|
| macOS | [`macos-uatranslit`](macos-uatranslit) | The source layout; the added ґ keys are not yet tried by typing |
| Ubuntu | [`ubuntu-uatranslit`](ubuntu-uatranslit) | Compiles with XQuartz `xkbcomp` on macOS; not yet tried on Ubuntu |
| Windows | [`windows-uatranslit`](windows-uatranslit) | Layout source only; not yet built or tried on Windows |

## Download

```bash
git clone https://github.com/gumslone/ukrainian-translit.git
```

## macOS

```bash
cp -R ukrainian-translit/macos-uatranslit/ukrainian_translit.bundle ~/Library/"Keyboard Layouts"/
```

Log out and back in, then open **System Settings → Keyboard**, edit the input
sources and add **Ukrainian Translit** (listed under Ukrainian).

## Ubuntu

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

On Ubuntu and Windows, Right Alt (AltGr) works like Option on the Mac. On the
Mac, use Option where the table says AltGr.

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

The Ubuntu and Windows folders each have a `convert.py` that builds their files
from the macOS layout. After changing the layout, run these from the repository
root:

```bash
python3 ubuntu-uatranslit/convert.py "macos-uatranslit/ukrainian_translit.bundle/Contents/Resources/Ukrainian Translit.keylayout" ubuntu-uatranslit
```

```bash
python3 windows-uatranslit/convert.py "macos-uatranslit/ukrainian_translit.bundle/Contents/Resources/Ukrainian Translit.keylayout" windows-uatranslit/uatransl.klc
```
