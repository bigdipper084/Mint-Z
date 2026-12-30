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

readonly COLOR_VARIANTS=("standard" "aqua" "cyan")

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
Usage: $0 [OPTION] | [COLOR VARIANTS]...

OPTIONS:
  -a            Install all colour folder versions
  -d DIR        Specify theme destination directory (Default: ${DEST_DIR})
  -n NAME       Specify theme name (Default: Mint-Z)
  -r, -u        Remove/uninstall icon themes (Default: all)
  -h            Show this help

COLOR VARIANTS:
  standard      Standard colour folder version
  aqua          Aqua colour folder version
  cyan          Cyan colour folder version

By default, only the standard one is selected.

TODO: Support arbitrary folder colours.
EOF
}

theme_name_for() {
  local color="$1"
  if [[ "${color}" == "standard" ]]; then
    echo "${NAME}"
  else
    echo "${NAME}-${color^}"
  fi
}

source_dir_for() {
  local color="$1"
  if [[ "${color}" == "standard" ]]; then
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

  if [[ "${color}" == "standard" ]]; then
    inherits="Mint-Y,Adwaita,gnome,hicolor"
  else
    local mint_y_variant="Mint-Y-${color^}"
    inherits="${NAME},${mint_y_variant},Mint-Y,Adwaita,gnome,hicolor"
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

copy_theme() {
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

  theme_name="$(theme_name_for "${color}")"
  theme_dir="${DEST_DIR}/${theme_name}"
  src="$(source_dir_for "${color}")"

  if [[ "${color}" != "standard" ]]; then
    local base_dir="${DEST_DIR}/${NAME}"
    if [[ ! -f "${base_dir}/index.theme" ]]; then
      prompt -i "Installing base theme '${NAME}' for '${theme_name}'..."
      install_theme "standard"
    fi
  fi

  prompt -i "Installing '${theme_name}'..."
  copy_theme "${src}" "${theme_dir}"
  rewrite_index "${theme_dir}" "${theme_name}" "${color}"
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

colors=()
uninstall="false"

while [[ $# -gt 0 ]]; do
  if [[ "$1" == "-a" ]]; then
    colors=("${COLOR_VARIANTS[@]}")
  elif [[ "$1" == "-d" ]]; then
    DEST_DIR="$2"
    shift
  elif [[ "$1" == "-n" ]]; then
    NAME="$2"
    shift
  elif [[ "$1" == "-u" || "$1" == "-r" ]]; then
    uninstall="true"
  elif [[ "$1" == "-h" ]]; then
    usage
    exit 0
  elif [[ " ${COLOR_VARIANTS[*]} " == *" $1 "* ]] && [[ " ${colors[*]} " != *" $1 "* ]]; then
    colors+=("$1")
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
  for color in "${colors[@]:-standard}"; do
    install_theme "${color}"
  done
fi
