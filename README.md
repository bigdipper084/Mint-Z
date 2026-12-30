# Mint-Z Icon Theme

Mint-Z is based on [Mint-Y](https://github.com/linuxmint/Mint-Y-Icons), with some application icons taken from [Palette](https://github.com/mjkim0727/Palette-icon-theme).

The goal is to introduce more modern application icons while remaining visually coherent.

## License

Mint-Z is licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).

Mint-Y-derived artwork originated under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0). Palette-derived icons remain under GPL-3.0.

## Credits

- [Mint-Y](https://github.com/linuxmint/Mint-Y-Icons) by Linux Mint. Application and category icons originate from [Moka](https://github.com/moka-project/moka-icon-theme); device icons from [Paper](https://github.com/snwh/paper-icon-theme); mimetype icons from [Elementary](https://github.com/elementary/icons); places, action, and panel icons from [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme).
- [Palette](https://github.com/mjkim0727/Palette-icon-theme) for some application icons.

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
