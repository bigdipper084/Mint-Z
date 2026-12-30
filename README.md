# Mint-Z Icon Theme

Mint-Z is based on [Mint-Y](https://github.com/linuxmint/Mint-Y-Icons). Most application icons come from [Palette](https://github.com/mjkim0727/Palette-icon-theme), with some from Moka. The category icons are still from Moka.

The goal is to introduce more modern application icons while remaining visually coherent.

## License

Mint-Z is licensed under the GNU General Public License v3.0. See [LICENSE](LICENSE).

Mint-Y-derived artwork originated under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0). Palette-derived icons remain under GPL-3.0.

## Credits

- [Mint-Y](https://github.com/linuxmint/Mint-Y-Icons) by Linux Mint. Category icons and some application icons originate from [Moka](https://github.com/moka-project/moka-icon-theme); device icons from [Paper](https://github.com/snwh/paper-icon-theme); mimetype icons from [Elementary](https://github.com/elementary/icons); places, action, and panel icons from [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme).
- [Palette](https://github.com/mjkim0727/Palette-icon-theme) for most application icons.

## Desktop layout

GNOME loads icon themes through the FreeDesktop layout: a theme directory with a valid `index.theme` file, context folders such as `apps`, `places`, `mimetypes`, `devices`, `actions`, `status`, and `categories`, and an `Inherits` fallback chain. Installed Mint-Z, Mint-Z-Aqua, and Mint-Z-Cyan follow that layout, so they work on GNOME. The same structure is what KDE Plasma expects.

OpenDesktop asks icon themes for a valid `.theme` file and completeness for desktop use under GNOME or KDE Plasma. Mint-Z ships `index.theme` and the Mint-Y contexts needed for a full desktop theme. Missing artwork still falls back through `Inherits`.

In this repository, `Mint-Z-Aqua` and `Mint-Z-Cyan` are folder overlays. `install.sh` and the OpenDesktop archive assemble complete standalone themes from those overlays.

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

By default, only the **standard** variant is installed. Colour variants are complete themes: the installer copies the standard Mint-Z icons and replaces the folder icons, so Aqua and Cyan work without installing Mint-Z as well.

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
- `Mint-Z-Aqua` — aqua folder overlays
- `Mint-Z-Cyan` — cyan folder overlays

`install.sh` turns those overlays into complete standalone themes.

`make-icon-theme.py` can generate extra colour variants from the standard places icons.
