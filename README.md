# TuxFairy IceWM Setup

A complete, self-contained IceWM "rice" in glossy pink, matching the `tuxfairy.png`
fairy-Tux wallpaper: custom **TuxFairy** window theme, **Retrosmart** icons,
**Mario Bros** animated cursors, and the wallpaper — plus a one-command installer.

![TuxFairy preview](preview.png)

## Contents

- `theme/TuxFairy/` — glossy pink IceWM theme (titlebars, buttons, frames, menus,
  taskbar, workspace buttons, Start button, hand-drawn XPMs)
- `icons/retrosmart-icon-theme/` — Retrosmart icon theme (Haiku-style icons)
- `cursors/Mario_Cursors/` — Mario Bros animated cursor theme (with proper
  `cursors/` subdirectory layout and `index.theme`)
- `wallpapers/tuxfairy.png` — desktop wallpaper
- `config/` — IceWM, X resources and GTK config files used by the setup
- `tools/make_theme.py` — Python/PIL generator that draws the TuxFairy XPM assets
- `licenses/` — upstream license texts for the bundled icon/cursor themes
- `install.sh` — easy installer for applying everything on another machine

## Requirements

- IceWM 4.x (tested on IceWM 4.2.0) on X11
- `bash`, `cp`, `sed`
- Optional for live apply: `xrdb`, `icewmbg`, `icewm`
- No root/sudo is needed — everything installs under `$HOME`.

## Easy install

```bash
git clone https://github.com/Sobserius/tuxfairy-icewm-setup.git
cd tuxfairy-icewm-setup
chmod +x install.sh
./install.sh
```

Then log out and back in (or restart IceWM) if anything still shows the old look.

### What the installer does

- Installs the theme to `~/.icewm/themes/TuxFairy`
- Installs Retrosmart icons to `~/.icons/retrosmart-icon-theme`
- Installs Mario Bros cursors to `~/.icons/Mario_Cursors` (with `cursors/` + aliases)
- Installs the wallpaper to `~/.local/share/backgrounds/TuxFairy/tuxfairy.png`
- Writes `~/.icewm/theme`, `~/.icewm/preferences`, `~/.icewm/env`, `~/.Xresources`,
  `~/.gtkrc-2.0` and GTK 3/4 `settings.ini` (backs up anything it replaces under
  `~/.config/tuxfairy-icewm-setup-backups/<timestamp>/`)
- Sets `~/.icons/default/index.theme` to inherit `Mario_Cursors`
- Merges `~/.Xresources` with `xrdb` and restarts IceWM/icewmbg if running

## Manual install (optional)

1. Copy `theme/TuxFairy` to `~/.icewm/themes/TuxFairy`
2. Copy `icons/retrosmart-icon-theme` and `cursors/Mario_Cursors` to `~/.icons/`
3. Copy `wallpapers/tuxfairy.png` somewhere permanent and point
   `DesktopBackgroundImage` at it in `~/.icewm/preferences` and the theme's
   `default.theme`
4. Copy `config/icewm/theme` to `~/.icewm/theme`, copy `config/icewm/env` to
   `~/.icewm/env`, and generate `~/.icewm/preferences` from
   `config/icewm/preferences.in` (replace `@WALLPAPER@` and `@ICON_PATH@`)
5. Copy `config/Xresources` to `~/.Xresources`, GTK files to their locations
6. Run `xrdb -merge ~/.Xresources`, restart IceWM, and run
   `icewmbg --replace -t TuxFairy`

## Theme palette

Active titlebar gradient (top to bottom), sampled from the wallpaper:

```
#d76ac9 #e37fd4 #ee9de2 #f5b8ed #f9c9f2 #fcdcf7 #fde7fa #fbd7f6 #f7c4f0 #f2ade7
#ed9be0 #e98cdb #e785d8 #e57fd5 #e279d2 #df73cf #dc6dcc #d968c9 #d763c7 #d55ec4
#d25ac1 #cf56be #cb52ba #c54db5 #b943aa #8a2c80
```

Inactive titlebars are pearly pale pink with plum text; the Start button is a
glossy pink pill with a yellow sparkle from Tux's wand. Menus, dialogs, scrollbars,
taskbar buttons and workspace buttons all use matching pink gradients.

## Cursor note

Xcursor themes must be laid out as `<theme>/cursors/<cursor-name>` with an
`index.theme` alongside. A flat folder of cursor files makes
`XcursorLibraryLoadCursor()` silently fall back to the default black X cursor.
This repo (and the installer) keeps the proper layout.

## Retrosmart / IceWM note

IceWM's icon scanner only indexes XDG category folders such as
`scalable/apps/`, `scalable/places/`, etc. — it does not index a flat
`scalable/` folder, even though GTK does. Retrosmart ships all SVGs flat in
`scalable/`, which made IceWM drop toolbar/menu icons when restricted with
`IconThemes="retrosmart-icon-theme"`. The repo includes a
`scalable/apps/` folder of relative symlinks (`../<name>.svg`) so IceWM finds
every Retrosmart icon; the installer also creates it if it is missing.

## Regenerating the theme

```bash
python3 tools/make_theme.py   # writes to /tmp/opencode/work/out/TuxFairy
```

Requires Python 3 with Pillow, and the DejaVu Sans Bold Oblique font.

## Credits & third-party assets

- **TuxFairy theme** — custom glossy pink theme generated for this setup, based on
  the layout of the SilverXP IceWM theme.
- **Retrosmart Icon Theme** by mdomlop —
  <https://github.com/mdomlop/retrosmart-icon-theme> (GPL-3.0, see
  `licenses/retrosmart-COPYING`; icons are largely Haiku/MIT based).
- **Animated Cursor Theme Collection** by OliverKurz —
  <https://github.com/OliverKurz/animated-cursor-theme-collection>
  (GPL-2.0, see `licenses/animated-cursor-COPYING`); Mario Bros cursor from its
  `themes/Mario_Cursors.tar.gz`.
- **Wallpaper** — `tuxfairy.png`, included from the original local setup; check
  its original source/license before redistributing beyond personal use.

See `THIRD_PARTY_NOTICES.md` for details.
