# Mint-Z Icon Theme

Mint-Z is based on [Mint-Y](https://github.com/linuxmint/Mint-Y-Icons). Most application icons come from [Palette](https://github.com/mjkim0727/Palette-icon-theme), with some from Moka. The category icons come from Palette.

The goal is to introduce more modern application icons while remaining visually coherent.

## License

Mint-Z is licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).

Mint-Y-derived artwork originated under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0). Palette-derived icons remain under GPL-3.0.

## Credits

- [Mint-Y](https://github.com/linuxmint/Mint-Y-Icons) by Linux Mint. Some application icons originate from [Moka](https://github.com/moka-project/moka-icon-theme); device icons from [Paper](https://github.com/snwh/paper-icon-theme); mimetype icons from [Elementary](https://github.com/elementary/icons); places, action, and panel icons from [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme).
- [Palette](https://github.com/mjkim0727/Palette-icon-theme) for most application icons and the category icons.

## Installation

```
./install.sh [OPTIONS] [COLOR VARIANTS]
```

| OPTIONS | |
|:--------|:--|
| `-a` | Install all colour versions |
| `-d DIR` | Specify the theme destination directory (**Default:** `$HOME/.local/share/icons`, or `/usr/share/icons` when run as root) |
| `-n NAME` | Specify the theme name (**Default:** `Mint-Z`) |
| `-m` | Inherit Mint-Y and install only Mint-Z artwork |
| `-r`, `-u` | Remove/uninstall icon themes (default: all installed variants) |
| `-h` | Show this help |

| COLOR VARIANTS | |
|:---------------|:--|
| `standard` | Standard green folder version |
| `aqua` | Aqua folder version |
| `cyan` | Cyan folder version |

By default, only the **standard** variant is installed. Colour variants are complete themes: the installer copies the standard Mint-Z icons and replaces the folder icons, so Aqua and Cyan work without installing Mint-Z as well.

The default install also copies the Mint-Y icons that Mint-Z does not replace, so the theme can stand alone. On Linux Mint, `./install.sh -m` installs only the Mint-Z artwork and inherits Mint-Y for everything else.

Examples:

```
./install.sh
./install.sh aqua cyan
./install.sh -a
./install.sh -m -a
./install.sh -d ~/.icons -n Mint-Z
./install.sh -u
```

Root privileges are only needed to install system-wide.

## TODO

- Support arbitrary folder colours in `install.sh`, not just the bundled variants.

## Sources

Rendered themes live under `src/Mint-Z/`:

- `Mint-Z` — standard theme
- `Mint-Z-Aqua` — aqua folder overlays
- `Mint-Z-Cyan` — cyan folder overlays

`install.sh` turns those overlays into complete standalone themes.

`make-icon-theme.py` can generate extra colour variants from the standard places icons.
