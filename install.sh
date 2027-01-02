#!/usr/bin/env bash
# TODO: Support arbitrary folder colours, not just the bundled colour variants.

set -euo pipefail

if [[ ${UID} -eq 0 ]]; then
  DEST_DIR="/usr/share/icons"
else
  DEST_DIR="${HOME}/.local/share/icons"
fi

readonly SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
readonly THEME_SRC="${SRC_DIR}/src/Mint-Z"

readonly COLOR_VARIANTS=("default" "aqua" "blue" "cyan" "grey" "navy" "orange" "pink" "purple" "red" "sand" "teal" "yaru")
INHERIT_MINT_Y="false"

export c_default="\033[0m"
export c_cyan="\033[1;36m"
export c_green="\033[1;32m"
export c_red="\033[1;31m"
export c_yellow="\033[1;33m"

prompt() {
  case "${1}" in
    "-s") echo -e "  ${c_green}${2}${c_default}" ;;
    "-e") echo -e "  ${c_red}${2}${c_default}" ;;
    "-w") echo -e "  ${c_yellow}${2}${c_default}" ;;
    "-i") echo -e "  ${c_cyan}${2}${c_default}" ;;
  esac
}

usage() {
  cat << EOF
Usage: $0 [OPTION]...

OPTIONS:
  -c COLOR      Install a colour variant: default, all, or a colour name
  -d DIR        Specify theme destination directory (Default: ${DEST_DIR})
  -n NAME       Specify theme name (Default: Mint-Z)
  -m            Inherit Mint-Y and install only Mint-Z artwork
  -r, -u        Remove/uninstall icon themes (Default: all)
  -h            Show this help

COLOR VARIANTS:
  default       Standard green folder version
  aqua          Aqua colour folder version
  blue          Blue colour folder version
  cyan          Cyan colour folder version
  grey          Grey colour folder version
  navy          Navy colour folder version
  orange        Orange colour folder version
  pink          Pink colour folder version
  purple        Purple colour folder version
  red           Red colour folder version
  sand          Sand colour folder version
  teal          Teal colour folder version
  yaru          Yaru colour folder version
  all           Every colour variant, including default

By default, only the default one is selected.
The default install copies Mint-Y icons into the theme so it can stand alone.
Use -m on Linux Mint, where Mint-Y is already installed.

TODO: Support arbitrary folder colours.
EOF
}

theme_name_for() {
  local color="$1"
  if [[ "${color}" == "default" ]]; then
    echo "${NAME}"
  else
    echo "${NAME}-${color^}"
  fi
}

source_dir_for() {
  local color="$1"
  if [[ "${color}" == "default" ]]; then
    echo "${THEME_SRC}/Mint-Z"
  else
    echo "${THEME_SRC}/Mint-Z-${color^}"
  fi
}

rewrite_index() {
  local theme_dir="$1"
  local theme_name="$2"
  local color="$3"
  local index="${theme_dir}/index.theme"
  local inherits

  if [[ ! -f "${index}" ]]; then
    prompt -e "Missing index.theme in ${theme_dir}"
    exit 1
  fi

  sed -i "s/^Name=.*/Name=${theme_name}/" "${index}"

  if [[ "${color}" == "default" ]]; then
    inherits="Mint-Y,Adwaita,gnome,hicolor"
  else
    local mint_y_variant="Mint-Y-${color^}"
    inherits="${mint_y_variant},Mint-Y,Adwaita,gnome,hicolor"
  fi
  sed -i "s/^Inherits=.*/Inherits=${inherits}/" "${index}"
}

update_cache() {
  local theme_dir="$1"
  rm -f "${theme_dir}/icon-theme.cache"
  if command -v gtk-update-icon-cache >/dev/null 2>&1; then
    gtk-update-icon-cache -f -t "${theme_dir}" >/dev/null
  fi
}

copy_tree() {
  local src="$1"
  local dest="$2"

  if [[ ! -d "${src}" ]]; then
    prompt -e "Source theme not found: ${src}"
    exit 1
  fi

  if [[ -e "${dest}" || -L "${dest}" ]]; then
    rm -rf "${dest}"
  fi

  mkdir -p "${dest}"
  cp -a "${src}/." "${dest}/"
  rm -f "${dest}/icon-theme.cache"
}

install_theme() {
  local color="$1"
  local theme_name
  local theme_dir
  local src
  local base_src="${THEME_SRC}/Mint-Z"

  theme_name="$(theme_name_for "${color}")"
  theme_dir="${DEST_DIR}/${theme_name}"
  src="$(source_dir_for "${color}")"

  prompt -i "Installing '${theme_name}'..."

  if [[ "${color}" == "default" ]]; then
    copy_tree "${src}" "${theme_dir}"
  else
    # Build a complete theme so colour variants work without Mint-Z installed.
    copy_tree "${base_src}" "${theme_dir}"
    if [[ ! -d "${src}/places" ]]; then
      prompt -e "Missing places directory in ${src}"
      exit 1
    fi
    rm -rf "${theme_dir}/places"
    cp -a "${src}/places" "${theme_dir}/places"
  fi

  rewrite_index "${theme_dir}" "${theme_name}" "${color}"
  if [[ "${INHERIT_MINT_Y}" == "true" ]]; then
    prompt -i "Keeping Mint-Z artwork only; missing icons will inherit Mint-Y."
    strip_mint_y_copies "${theme_dir}" "${color}"
  fi
  update_cache "${theme_dir}"
}

uninstall_theme() {
  local color="$1"
  local theme_name
  local theme_dir

  theme_name="$(theme_name_for "${color}")"
  theme_dir="${DEST_DIR}/${theme_name}"

  if [[ -e "${theme_dir}" || -L "${theme_dir}" ]]; then
    rm -rf "${theme_dir}"
    prompt -i "Uninstalling '${theme_dir}'..."
  fi
}

find_icon_theme() {
  local name="$1"
  local candidate
  for candidate in \
    "${DEST_DIR}/${name}" \
    "${HOME}/.local/share/icons/${name}" \
    "${HOME}/.icons/${name}" \
    "/usr/share/icons/${name}"
  do
    if [[ -d "${candidate}" ]]; then
      echo "${candidate}"
      return 0
    fi
  done
  return 1
}

strip_mint_y_copies() {
  local theme_dir="$1"
  local color="$2"
  local mint_y
  local mint_y_places
  local mint_y_variant

  mint_y="$(find_icon_theme Mint-Y)" || {
    prompt -e "Mint-Y is required for -m"
    exit 1
  }

  mint_y_places="${mint_y}"
  if [[ "${color}" != "default" ]]; then
    mint_y_variant="Mint-Y-${color^}"
    if mint_y_places="$(find_icon_theme "${mint_y_variant}")"; then
      :
    else
      prompt -w "${mint_y_variant} not found; comparing folder icons with Mint-Y"
      mint_y_places="${mint_y}"
    fi
  fi

  python3 - "${theme_dir}" "${mint_y}" "${mint_y_places}" <<'PY'
import filecmp
import os
import sys
from pathlib import Path

theme = Path(sys.argv[1])
mint_y = Path(sys.argv[2])
mint_y_places = Path(sys.argv[3])
KEEP = {"index.theme", "icon-theme.cache"}

def resolved_file(path: Path):
    if not (path.exists() or path.is_symlink()):
        return None
    try:
        target = path.resolve(strict=True)
    except (FileNotFoundError, RuntimeError, OSError):
        return None
    return target if target.is_file() else None

def same(path: Path, other: Path) -> bool:
    # Compare resolved icon bytes. Alias symlinks such as
    # org.gnome.Terminal.png -> utilities-terminal.png must stay when the
    # Mint-Z target differs from Mint-Y, even if both themes use the same
    # symlink text.
    left = resolved_file(path)
    right = resolved_file(other)
    if left is None or right is None:
        return False
    return filecmp.cmp(left, right, shallow=False)

# Decide what to drop before unlinking anything, so alias targets are still
# present while their resolved contents are compared.
to_remove = []
dirs = []
for dirpath, dirnames, filenames in os.walk(theme, topdown=False):
    current = Path(dirpath)
    if current != theme:
        dirs.append(current)
    for name in filenames:
        path = current / name
        rel = path.relative_to(theme)
        if rel.as_posix() in KEEP:
            continue
        base = mint_y_places if rel.parts and rel.parts[0] == "places" else mint_y
        if same(path, base / rel):
            to_remove.append(path)

for path in to_remove:
    path.unlink()

for current in dirs:
    try:
        current.rmdir()
    except OSError:
        pass
PY
}

colors=()
uninstall="false"

while [[ $# -gt 0 ]]; do
  if [[ "$1" == "-c" ]]; then
    if [[ $# -lt 2 ]]; then
      prompt -e "ERROR: -c requires a colour variant."
      prompt -w "Try '$0 -h' for more information."
      exit 1
    fi
    if [[ "$2" == "all" ]]; then
      colors=("${COLOR_VARIANTS[@]}")
    elif [[ " ${COLOR_VARIANTS[*]} " == *" $2 "* ]]; then
      if [[ " ${colors[*]} " != *" $2 "* ]]; then
        colors+=("$2")
      fi
    else
      prompt -e "ERROR: Unrecognized colour variant '$2'."
      prompt -w "Try '$0 -h' for more information."
      exit 1
    fi
    shift
  elif [[ "$1" == "-d" ]]; then
    DEST_DIR="$2"
    shift
  elif [[ "$1" == "-n" ]]; then
    NAME="$2"
    shift
  elif [[ "$1" == "-m" ]]; then
    INHERIT_MINT_Y="true"
  elif [[ "$1" == "-u" || "$1" == "-r" ]]; then
    uninstall="true"
  elif [[ "$1" == "-h" ]]; then
    usage
    exit 0
  else
    prompt -e "ERROR: Unrecognized installation option '$1'."
    prompt -w "Try '$0 -h' for more information."
    exit 1
  fi
  shift
done

: "${NAME:=Mint-Z}"

mkdir -p "${DEST_DIR}"

if [[ "${uninstall}" == "true" ]]; then
  for color in "${COLOR_VARIANTS[@]}"; do
    uninstall_theme "${color}"
  done
else
  for color in "${colors[@]:-default}"; do
    install_theme "${color}"
  done
fi
