#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TS="$(date +%Y%m%d-%H%M%S)"

THEME_NAME="TuxFairy"
ICON_NAME="retrosmart-icon-theme"
CURSOR_NAME="Mario_Cursors"
WALLPAPER_NAME="tuxfairy.png"

ICEWM_DIR="$HOME/.icewm"
THEME_DIR="$ICEWM_DIR/themes/$THEME_NAME"
ICONS_DIR="$HOME/.icons"
ICON_THEME_DIR="$ICONS_DIR/$ICON_NAME"
CURSOR_DIR="$ICONS_DIR/$CURSOR_NAME"
WALLPAPER_DIR="$HOME/.local/share/backgrounds/$THEME_NAME"
WALLPAPER="$WALLPAPER_DIR/$WALLPAPER_NAME"
BACKUP_ROOT="$HOME/.config/tuxfairy-icewm-setup-backups/$TS"

ICON_PATH="$HOME/.icons:/usr/share/icons:/usr/share/pixmaps:/usr/local/share/icons:/usr/local/share/pixmaps"

info() { printf '[INFO] %s\n' "$*"; }
warn() { printf '[WARN] %s\n' "$*" >&2; }
die()  { printf '[ERROR] %s\n' "$*" >&2; exit 1; }

require_path() {
  [[ -e "$1" ]] || die "Missing required path: $1"
}

backup_path() {
  local target="$1"
  if [[ -e "$target" || -L "$target" ]]; then
    local rel="${target#"$HOME"/}"
    local dest="$BACKUP_ROOT/$rel"
    mkdir -p "$(dirname "$dest")"
    cp -a "$target" "$dest"
    info "Backed up: $target -> $dest"
  fi
}

copy_replace_dir() {
  local src="$1" dst="$2"
  mkdir -p "$(dirname "$dst")"
  if [[ -e "$dst" || -L "$dst" ]]; then
    backup_path "$dst"
    rm -rf "$dst"
  fi
  cp -a "$src" "$dst"
  info "Installed: $dst"
}

install_file() {
  local src="$1" dst="$2"
  mkdir -p "$(dirname "$dst")"
  backup_path "$dst"
  cp -a "$src" "$dst"
  info "Installed: $dst"
}

info "TuxFairy IceWM installer"
info "Source: $SCRIPT_DIR"

# ---------------------------------------------------------------- sanity
require_path "$SCRIPT_DIR/theme/$THEME_NAME/default.theme"
require_path "$SCRIPT_DIR/icons/$ICON_NAME/index.theme"
require_path "$SCRIPT_DIR/cursors/$CURSOR_NAME/cursors/left_ptr"
require_path "$SCRIPT_DIR/cursors/$CURSOR_NAME/index.theme"
require_path "$SCRIPT_DIR/wallpapers/$WALLPAPER_NAME"
require_path "$SCRIPT_DIR/config/icewm/preferences.in"

mkdir -p "$ICEWM_DIR/themes" "$ICONS_DIR" "$WALLPAPER_DIR" \
         "$HOME/.config/gtk-3.0" "$HOME/.config/gtk-4.0" "$BACKUP_ROOT"

# ---------------------------------------------------------------- assets
copy_replace_dir "$SCRIPT_DIR/theme/$THEME_NAME" "$THEME_DIR"
copy_replace_dir "$SCRIPT_DIR/icons/$ICON_NAME" "$ICON_THEME_DIR"
copy_replace_dir "$SCRIPT_DIR/cursors/$CURSOR_NAME" "$CURSOR_DIR"

# IceWM only indexes XDG category folders (scalable/apps, scalable/places, ...),
# not a flat scalable/ directory. Ensure the compatibility symlinks exist.
if [[ -d "$ICON_THEME_DIR/scalable" && ! -d "$ICON_THEME_DIR/scalable/apps" ]]; then
  mkdir -p "$ICON_THEME_DIR/scalable/apps"
  (
    cd "$ICON_THEME_DIR/scalable"
    for f in *.svg; do
      ln -s "../$f" "apps/$f"
    done
  )
  info "Added IceWM category symlinks for Retrosmart icons"
fi

backup_path "$WALLPAPER"
cp -a "$SCRIPT_DIR/wallpapers/$WALLPAPER_NAME" "$WALLPAPER"
info "Installed wallpaper: $WALLPAPER"

# ---------------------------------------------------------------- cursor default
mkdir -p "$ICONS_DIR/default"
backup_path "$ICONS_DIR/default/index.theme"
cat > "$ICONS_DIR/default/index.theme" <<'EOF'
[Icon Theme]
Name=Default
Inherits=Mario_Cursors
EOF
info "Installed default cursor alias: $ICONS_DIR/default/index.theme"

# ---------------------------------------------------------------- configs
install_file "$SCRIPT_DIR/config/icewm/env" "$ICEWM_DIR/env"
install_file "$SCRIPT_DIR/config/icewm/theme" "$ICEWM_DIR/theme"
install_file "$SCRIPT_DIR/config/Xresources" "$HOME/.Xresources"
install_file "$SCRIPT_DIR/config/gtk-3.0/settings.ini" "$HOME/.config/gtk-3.0/settings.ini"
install_file "$SCRIPT_DIR/config/gtk-4.0/settings.ini" "$HOME/.config/gtk-4.0/settings.ini"
install_file "$SCRIPT_DIR/config/gtkrc-2.0" "$HOME/.gtkrc-2.0"

# preferences: substitute per-user paths
backup_path "$ICEWM_DIR/preferences"
sed \
  -e "s|@HOME@|$HOME|g" \
  -e "s|@WALLPAPER@|$WALLPAPER|g" \
  -e "s|@ICON_PATH@|$ICON_PATH|g" \
  "$SCRIPT_DIR/config/icewm/preferences.in" > "$ICEWM_DIR/preferences"
info "Generated: $ICEWM_DIR/preferences"

# theme defaults: point at installed wallpaper / icon path
sed -i \
  -e "s|^DesktopBackgroundImage=.*|DesktopBackgroundImage=\"$WALLPAPER\"|" \
  -e "s|^IconPath=.*|IconPath=\"$ICON_PATH\"|" \
  "$THEME_DIR/default.theme"
info "Updated wallpaper/icon paths in: $THEME_DIR/default.theme"

# ---------------------------------------------------------------- apply live
if [[ -n "${DISPLAY:-}" ]] && command -v xrdb >/dev/null 2>&1; then
  if xrdb -merge "$HOME/.Xresources" >/dev/null 2>&1; then
    info "Merged cursor resources into X (xrdb -merge ~/.Xresources)"
  else
    warn "Could not merge X resources; run: xrdb -merge ~/.Xresources"
  fi
fi

if [[ -n "${DISPLAY:-}" ]] && command -v pgrep >/dev/null 2>&1 && pgrep -x icewm >/dev/null 2>&1; then
  if command -v icewm >/dev/null 2>&1; then
    icewm --restart >/dev/null 2>&1 || warn "Could not restart IceWM automatically"
    info "Restarted IceWM"
  fi
  if command -v icewmbg >/dev/null 2>&1; then
    icewmbg --replace -t "$THEME_NAME" >/dev/null 2>&1 &
    info "Restarted icewmbg"
  fi
fi

info "Done! Log out and back in if any app still uses the old cursor/icon theme."
