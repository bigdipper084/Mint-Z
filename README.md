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
./install.sh [OPTIONS]
```

| OPTIONS | |
|:--------|:--|
| `-c COLOR` | Install a colour variant: `default`, `all`, or a colour name |
| `-d DIR` | Specify the theme destination directory (**Default:** `$HOME/.local/share/icons`, or `/usr/share/icons` when run as root) |
| `-n NAME` | Specify the theme name (**Default:** `Mint-Z`) |
| `-m` | Inherit Mint-Y and install only Mint-Z artwork |
| `-r`, `-u` | Remove/uninstall icon themes (default: all installed variants) |
| `-h` | Show this help |

| COLOR VARIANTS | |
|:---------------|:--|
| `default` | Standard green folder version |
| `aqua` | Aqua folder version |
| `blue` | Blue folder version |
| `cyan` | Cyan folder version |
| `grey` | Grey folder version |
| `navy` | Navy folder version |
| `orange` | Orange folder version |
| `pink` | Pink folder version |
| `purple` | Purple folder version |
| `red` | Red folder version |
| `sand` | Sand folder version |
| `teal` | Teal folder version |
| `yaru` | Yaru folder version |
| `all` | Every colour variant, including default |

By default, only the **default** variant is installed. Colour variants are complete themes: the installer copies the standard Mint-Z icons and replaces the folder icons, so the colour variants work without installing Mint-Z as well.

The default install also copies the Mint-Y icons that Mint-Z does not replace, so the theme can stand alone. On Linux Mint, `./install.sh -m` installs only the Mint-Z artwork and inherits Mint-Y for everything else.

Examples:

```
./install.sh
./install.sh -c teal
./install.sh -c default
./install.sh -c all
./install.sh -m -c all
./install.sh -d ~/.icons -n Mint-Z
./install.sh -u
```

Root privileges are only needed to install system-wide.

## TODO

- Support arbitrary folder colours in `install.sh`, not just the bundled variants.

## Sources

Rendered themes live under `src/Mint-Z/`:

- `Mint-Z` — standard theme
- `Mint-Z-Aqua`, `Mint-Z-Blue`, `Mint-Z-Cyan`, `Mint-Z-Grey`, `Mint-Z-Navy`, `Mint-Z-Orange`, `Mint-Z-Pink`, `Mint-Z-Purple`, `Mint-Z-Red`, `Mint-Z-Sand`, `Mint-Z-Teal`, `Mint-Z-Yaru` — places-only folder colour overlays

`install.sh` turns those overlays into complete themes.

`make-icon-theme.py` can generate extra colour variants from the standard places icons. Use `--front` and `--back` when the two folder faces need different colours, and `--paper` / `--emblem` for the interior sheet and engraved glyph:

```
./make-icon-theme.py --front '#b8d8eb' --back '#004988' --paper '#f4f4f4' --emblem '#081f2d' --name 'Mint-Z-Navy'
./make-icon-theme.py --front '#676767' --back '#973552' --paper '#ff7446' --emblem '#e4e4e4' --name 'Mint-Z-Yaru'
./make-icon-theme.py --color '#000000' --name 'Mint-Z-Black'
```
