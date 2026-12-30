# Mint-Z Icon Theme

Mint-Z is based on [Mint-Y](https://github.com/linuxmint/Mint-Y-Icons), with some application icons taken from [Palette](https://github.com/mjkim0727/Palette-icon-theme).

The goal is to introduce more modern application icons while remaining visually coherent.

## Installation

```
./install.sh [OPTIONS] [COLOR VARIANTS]
```

| OPTIONS | |
|:--------|:--|
| `-a` | Install all colour versions |
| `-d DIR` | Specify the theme destination directory (**Default:** `$HOME/.local/share/icons`, or `/usr/share/icons` when run as root) |
| `-n NAME` | Specify the theme name (**Default:** `Mint-Z`) |
| `-r`, `-u` | Remove/uninstall icon themes (default: all installed variants) |
| `-h` | Show this help |

| COLOR VARIANTS | |
|:---------------|:--|
| `standard` | Standard green folder version |
| `aqua` | Aqua folder version |
| `cyan` | Cyan folder version |

By default, only the **standard** variant is installed. Colour variants inherit the standard `Mint-Z` theme, so the installer copies the base theme when a colour variant is requested.

Examples:

```
./install.sh
./install.sh aqua cyan
./install.sh -a
./install.sh -d ~/.icons -n Mint-Z
./install.sh -u
```

Root privileges are only needed to install system-wide.

## TODO

- Support arbitrary folder colours in `install.sh`, not just the bundled variants.

## Sources

Rendered themes live under `src/Mint-Z/`:

- `Mint-Z` — standard theme
- `Mint-Z-Aqua` — aqua folders
- `Mint-Z-Cyan` — cyan folders

`make-icon-theme.py` can generate extra colour variants from the standard places icons.
