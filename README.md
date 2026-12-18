# Eduka-Desktop

Edukasaun Desktop Suite: Eduka-Desktop (start menu), Eduka-Panel and
Eduka-Settings (formerly Eduka-Menu Settings) for Edukasaun OS (Debian 13 Trixie, LXQt).
Current version: **Edukasaun Desktop Suite 1.2.20** (package 1.2.20), with Merkadu, Photo,
Gallery, Xanara and Taca of SDE as packages of their own (0.2.0~alpha4+eduka1). From 1.1.28 on a
release is named only by its version number.

## Build the .deb

```sh
sh tools/build-deb.sh
# -> dist/edukasaun-desktop-menu_<version>_all.deb
```

Requires `dpkg-deb`, `gzip` and `python3`. The script fixes file permissions,
checks Python syntax, adds the Debian changelog (`packaging/changelog`) and
the manual pages (`tools/gen-manpages.py`), computes Installed-Size and
md5sums (without the conffiles), and refuses to build when `DEBIAN/control`,
`DEB_VERSION` in `eduka_common.py` and the first changelog entry disagree.
Check the result with `lintian dist/edukasaun-desktop-menu_<version>_all.deb`
(no errors or warnings; one documented override for the LXQt menu category).

## Build the SDE programs (Merkadu, Photo, Gallery, Xanara, Taca)

```sh
sudo sh tools/build-sde-apps.sh                       # on Debian 13
sudo sh tools/build-sde-apps.sh --chroot /srv/trixie  # or in a Debian 13 chroot
# -> dist/merkadu_*.deb, sde-photo_*.deb, sde-gallery_*.deb, xanara_*.deb, taca_*.deb
```

They come from SDE (github.com/hugomonizdorego/SDE-Desktop) at the commit of
`packaging/sde-apps/SOURCE`, with the patches of `packaging/sde-apps/patches`
(Debian 13 build, launchers on every desktop, Xanara keeps PDF passwords);
`packaging/sde-apps/README.md` explains them.

## Install in the chroot of the ISO

1. Copy the `.deb` into the chroot of the ISO (for example into `/root`, the
   folder of the root terminal).
2. Install it with apt so dependencies are pulled from the Debian repository:

   ```sh
   apt update
   apt install -y ./edukasaun-desktop-menu_1.2.20_all.deb ./merkadu_0.2.0~alpha4+eduka1_amd64.deb \
       ./sde-photo_0.2.0~alpha4+eduka1_amd64.deb ./sde-gallery_0.2.0~alpha4+eduka1_amd64.deb \
       ./xanara_0.2.0~alpha4+eduka1_amd64.deb ./taca_0.2.0~alpha4+eduka1_amd64.deb
   ```

3. Check the result and remove the copied file:

   ```sh
   dpkg -s edukasaun-desktop-menu | grep -E 'Status|Version'
   rm ./edukasaun-desktop-menu_1.2.20_all.deb ./*_0.2.0~alpha4+eduka1_amd64.deb
   ```

The package scripts never start a program with a window (in the chroot or
elsewhere); Eduka-Panel and the Eduka-Desktop daemon start from
`/etc/xdg/autostart` after login. On a running desktop they start again by
themselves a few seconds after `apt` has finished (from 0.10.0~beta3 on;
after updating from an older version, log out and in once).

To update later, build the new version and run the same `apt install ./...deb`
command; the old version is replaced and user settings are kept.

Recommended packages, settings and configuration for the ISO are listed in
`README_1.2.20.txt` (release notes of 1.2.20; those of 1.2.10, 1.2.8, 1.2.7, 1.2.3, 1.2.2, 1.2.1, 1.1.30, 1.1.29 and 1.1.28
are in `README_1.2.10.txt`, `README_1.2.8.txt`, `README_1.2.7.txt`, `README_1.2.3.txt`, `README_1.2.2.txt`, `README_1.2.1.txt`, `README_1.1.30.txt`, `README_1.1.29.txt` and `README_1.1.28.txt`, those of 0.11 Pre-Stable, RC3, RC2 and RC in
`README_0.11-prestable.txt`).

## User guide (PDF)

`docs/manual/` holds the user guide of Edukasaun Desktop Suite in three
languages, with English screenshots of a real session:
`Edukasaun-Desktop-Guide-English.pdf`, `Edukasaun-Desktop-Guide-Tetun.pdf`
and `Edukasaun-Desktop-Guide-Portugues.pdf`. The texts are in
`content_en.py`, `content_tet.py` and `content_pt.py` (one structure); rebuild
the PDFs with `python3 docs/manual/build-manual.py` (Chromium through
Playwright, `print-pdf.js`). The guides are not part of the .deb.

## Login sessions

Only **Eduka-Desktop** (`/usr/share/xsessions/edukasaun-desktop.desktop`,
started by `eduka-desktop-session` → `startlxqt`) is listed by SDDM, LightDM
and other greeters.

- The LXQt, Openbox and labwc session entries are hidden with `dpkg-divert`
  into `/usr/share/edukasaun-desktop/hidden-sessions/`. The programs stay
  installed (xfwm4 or Openbox still runs as the window manager). Removing the
  package restores the entries. To show one again by hand:
  `dpkg-divert --package edukasaun-desktop-menu --remove --rename /usr/share/xsessions/lxqt.desktop`
- **SDDM** preselects the session in `/var/lib/sddm/state.conf`; the package
  points it (and an autologin `Session=` for a hidden session) to Eduka-Desktop.
- **LightDM** uses `/usr/share/lightdm/lightdm.conf.d/60-edukasaun-desktop.conf`.
- `eduka-desktop-session` must **never** export `XDG_CONFIG_DIRS`: `startlxqt`
  only adds LXQt's default configuration when that variable is unset.

## Login screen, live session and accounts

- SDDM theme `edukasaun` (`/usr/share/sddm/themes/edukasaun`), selected by
  `/etc/sddm.conf.d/10-edukasaun.conf`.
- Background: put any picture at **`/usr/share/Edukasaun/SDDM/Default.png`**.
  Logo: `/usr/share/Edukasaun/Logo/Edukasaun Logo.png` (without it the
  official Edukasaun OS logo `logo.png` of the theme is shown; it is also in
  the bottom bar). Both paths are set in
  `/usr/share/sddm/themes/edukasaun/theme.conf`.
- **Eduka-Settings → Login Screen** changes the style (follow the desktop
  theme, light, dark, glass), accent color, title, clock, background, logo,
  pre-filled user and automatic login. It runs
  `pkexec /usr/lib/edukasaun-desktop/eduka-sddm-apply` (polkit action
  `org.edukasaun.desktop.sddm-config`, administrator password), which checks
  every value and writes `theme.conf.user`, the pictures in
  `/usr/share/Edukasaun/SDDM/` and `/etc/sddm.conf.d/20-eduka-autologin.conf`.
- The login screen has a user picture row, keyboard layout, Language,
  Accessibility (larger text, high contrast, Qt Virtual Keyboard when
  `qml-module-qtquick-virtualkeyboard` is installed) and Power menus. The
  language picked there is written with the user name to
  `/var/lib/edukasaun-desktop/login/language` (directory owned by `sddm`;
  `GreeterEnvironment=QML_XHR_ALLOW_FILE_READ=1,QML_XHR_ALLOW_FILE_WRITE=1`
  in `10-edukasaun.conf`). `eduka-desktop-session` uses it only when the user
  matches and the language is in its list; `LANG` is set only when that
  locale is generated.
- Test the theme without logging out:
  `sddm-greeter --test-mode --theme /usr/share/sddm/themes/edukasaun`.
- Live boot (`boot=live`): `eduka-live-autologin.service` writes an SDDM and
  LightDM autologin for the live user before the login screen starts (and
  fixes the `[Autologin]` section live-config writes into `/etc/sddm.conf`),
  so the live session opens Eduka-Desktop directly. On installed systems it
  removes its file again.
- Standard account `edukasaun` / password `edukasaun`: created by the package
  while the ISO is built (when no personal account exists), with administrator
  rights (group `sudo`), so polkit prompts ask for this password and not for
  root. `/etc/live/config.conf.d/90-edukasaun.conf` makes live-config use the
  same account. On another system: `sudo eduka-default-user`.
- After installation the installer creates the owner's account. At the next
  boot `eduka-live-autologin.service` locks `edukasaun` and hides it from SDDM
  (`/etc/sddm.conf.d/30-eduka-hide-live-user.conf`); its files are kept.
- Saving the Login Screen page also writes `/etc/sddm.conf.d/zz-edukasaun-theme.conf`
  (read last) and adds `QtVersion=6` to the theme when only the Qt 6 greeter
  exists. Administrators save without a password prompt
  (`/usr/share/polkit-1/rules.d/50-edukasaun-desktop.rules`).

## Languages

- Eduka follows `LANGUAGE`/`LC_ALL`/`LC_MESSAGES`/`LANG` (the boot or installer
  choice). Catalogs: `usr/share/edukasaun-desktop/i18n/<lang>.json`
  (`{"English text": "translation"}`, `pt_BR.json` only holds the words that
  differ from `pt.json`). Edit `tools/i18n/catalog_full.py` (pt, id, tet) or
  `tools/i18n/catalog_core.py` (ms, tl, th, vi, zh_CN, zh_TW) and run
  `python3 tools/i18n/build-catalogs.py`.
- Eduka-Settings → Language & Startup lists every UTF-8 locale of `locale -a`
  (generate them in the ISO with the `locales` package); `eduka-desktop-session`
  sets `LANG` and `LANGUAGE` of the chosen one at login.
- 1.2.8: Tetun comes with its official Debian language package. Eduka no longer
  adds Tetun to the list or sets `LANGUAGE=tet:pt:...`; a `tet` locale is
  offered like any other, and `tet.json` is used for it (`_catalog()` loads the
  language without its country). The login screen has no language menu: it
  speaks the language of the system.
- 1.2.10: the education news of Eduka-Norra (`eduka_edu_facts.py`) carries its
  own texts in English, Portuguese, Indonesian and Tetun (other languages get
  English); `tools/i18n/catalog_1210.py` holds the new texts of the programs.
- 1.2.20: `tools/i18n/catalog_1220.py` holds the new texts (Software and
  Merkadu in Eduka-Desktop and Eduka-Settings, Archives, the sources of the
  weather and the warnings, About). The SDE programs bring their own
  translations (`po/` of SDE).

## Window manager and transparency

- LXQt asks for a window manager ("Welcome to LXQt") when `window_manager`
  is empty or names a program that is not installed. Openbox comes with the
  package (1.1.30), and at every login, before LXQt starts, the session
  launcher fills an empty value or replaces one whose program is gone
  (Openbox first, then xfwm4, KWin, Marco, Fluxbox, IceWM and
  `x-window-manager`). A working choice is never changed.
- Transparency needs a compositor. xfwm4 and KWin have one built in; with
  Openbox, Eduka-Panel starts `picom` (xrender, no shadows). Without any
  compositor Eduka uses an opaque look instead of black areas, and Liquid
  Glass falls back to Eduka-Default-Theme.
- picom's own autostart entry (`/etc/xdg/autostart/picom.desktop`, without
  `OnlyShowIn`) is switched off in Eduka-Desktop sessions, so only the picom
  Eduka starts runs (0.11).

## Themes

- **Eduka-Default-Theme**: light, opaque enough for any computer.
- **Liquid Glass**: milky glass; needs a compositor (started automatically)
  and at least 2 GB of memory. "Blur behind Liquid Glass" restarts picom with
  the glx backend and dual_kawase blur for Eduka-Panel and Eduka-Desktop only;
  without working OpenGL (VirtualBox without 3D) it falls back to xrender.
- **Edukasaun-Dark**: Orchis dark (vinceliuice, GPL-3.0) installed as
  `/usr/share/themes/Edukasaun-Dark` (GTK 2/3/4, xfwm4, Openbox). Choosing it
  sets the GTK theme, the LXQt Qt palette and the window border theme; the old
  values are saved in `~/.config/eduka-desktop/desktop-theme-backup.json` and
  restored when another Eduka theme is chosen.
- Reset to Defaults restores Eduka-Default-Theme and sends `reset` to
  Eduka-Desktop, which then drops its remembered layout, section and search.

## Panel position, effects and clock

- `position` in the panel settings: `Bottom`, `Top`, `Left`, `Right`.
  Struts (`_NET_WM_STRUT_PARTIAL`) follow the edge.
- Effects: `effects_enabled`, `effect_hover` (`wave`, `glow`, `slide`) and
  `effect_launch` (`bubble`, `zoom-in`, `zoom-out`, `ripple`, `bounce`,
  `confetti`, `fade`) in the desktop settings. Used only with 4 GB of memory
  and 4 CPU threads and never with Eduka-Low-Theme.
- Clock: `clock_style` (`digital`, `analog`, `led`), `clock_format`,
  `clock_seconds`, `clock_blink`, `clock_color` (one color for every clock face;
  empty follows the theme). The globe map
  (`usr/share/edukasaun-desktop/assets/world-map.png`) is drawn by
  `tools/gen-globe-map.py` from Natural Earth 1:110m land (public domain).
- Per-application sound: `pactl list sink-inputs` (pulseaudio-utils) and
  MPRIS players through `dbus-send`, read only while the Action Center is open.

## Compositor

- `compositor` in the desktop settings: `auto`, `xrender`, `glx`, `wm`, `off`
  (Eduka-Settings → Appearance → Compositor, or `eduka-compositor set MODE`).
- `auto`: xfwm4/KWin composite themselves; with Openbox Eduka starts picom
  (XRender; OpenGL only for Liquid Glass blur on real 3D graphics).
  Eduka-Low-Theme: no compositor.
- `picom_args()` builds the picom command for the installed version
  (`picom --version`), following picom's upstream changelog; see
  the 0.9.21 entry of HISTORY.txt. Eduka never ships its own picom build: Debian's picom
  is used, so security updates arrive through apt.
- `eduka-compositor` prints a report (window manager, compositor, backend,
  virtual machine, OpenGL renderer, picom version and its last warnings).
- State: `$XDG_RUNTIME_DIR/eduka-desktop/picom.json` (pid, mode, crashes),
  log: `$XDG_RUNTIME_DIR/eduka-desktop/picom.log`.

## License and credits

Edukasaun Desktop is free software under the **GNU General Public License,
version 3 or later** (`LICENSE`, an SPDX line in every source file). The
parts made by others keep their own licenses; all of them are listed in the
Debian copyright file `usr/share/doc/edukasaun-desktop-menu/copyright`
(machine-readable, DEP-5):

| Part | Source | License |
| --- | --- | --- |
| Eduka-Default, Eduka-Liquid, Eduka-Pastel, Edukasaun-Dark (GTK) | Orchis theme by Vince Liu (vinceliuice) | GPL-3.0 |
| Eduka-MultiColor (GTK) | Graphite GTK theme by Vince Liu (vinceliuice) | GPL-3.0 |
| Eduka-Low (GTK) | Yaru-remix by Muqtxdir | GPL-3.0, pictures CC BY-SA 4.0 |
| Window borders (Openbox, xfwm4) of all themes | `tools/gen-wm-themes.py` | GPL-3.0-or-later |
| Parental Control emoji pictures | Noto Emoji by Google | Apache-2.0 |
| World map of the globe | Natural Earth | public domain |
| Sound presets Laptop speakers, Loudness, Headphones, Bass (EasyEffects) | EasyEffects-Presets by Matteo Iervasi (JackHack96) | MIT |
| Eduka sound presets (clear voice, music, even volume, clear microphone) | `tools/gen-audio-presets.py` | GPL-3.0-or-later |

Eduka-Desktop runs on LXQt (LGPL-2.1+), Openbox or xfwm4 (GPL-2.0+) and picom
(MPL-2.0, MIT), and optionally EasyEffects (GPL-3.0) and Compiz (GPL-2.0+), as
separate programs; none of their code is copied into this
package, so their licenses stay as they are. The SDE programs (Merkadu, Photo,
Gallery, Xanara, Taca; GPL-3.0-or-later) are packages of their own, built from
SDE's source (`packaging/sde-apps`), not part of this one. PyQt5 (GPL-3.0) is the reason
the whole program is GPL-3.0-or-later. The About window
(`eduka-about`) lists every project with its license.

## 1.2.20: Merkadu and the SDE programs for Debian 13, more live sources of earthquakes and weather

- SDE packages for Debian 13: `tools/build-sde-apps.sh` fetches SDE at
  `packaging/sde-apps/SOURCE` (`git fetch --depth 1` of the commit), applies
  `packaging/sde-apps/patches/*.patch`, runs `apt-get build-dep` and SDE's own
  `dpkg-buildpackage` with `SDE_CMAKE_OPTIONS=-DSDE_BUILD_COMPONENTS=OFF` (the
  session components fetch Openbox and picom forks from the network and are
  not needed), on Debian 13 or with `--chroot`, and copies the five packages
  to `dist/`. Patch 1: `libaudit-dev` (pam.pc of Debian 13 has
  `Requires.private: audit`), `Suggests: sde-core`, version `+eduka1`. Patch 2:
  no `OnlyShowIn=SDE` in `data/applications/{merkadu,sde-gallery,sde-view,
  xanara,taca}.desktop`. Patch 3: `PdfFile::rewrite()` of Xanara no longer
  calls `QPDFWriter::setCompressStreams(false)` for an encrypted document
  (qpdf 12.2 then writes it unencrypted; `qpdf --compress-streams=n` shows
  the same) and `kept_encryption()` removes an output that lost its
  encryption. Patch 4: Merkadu's Updates page without `sde-update` (Software
  Updater of SDE, not in Edukasaun OS) offers "Update the System…":
  `Store::mark_system_updates()` marks every installed, upgradable Debian
  package with `Mark::Upgrade` (one `Event::Packages`) and opens
  `View::Changes`, the APT simulation of All Software; `Event::Packages` now
  rebuilds the Updates page too. With them `ctest` passes for sde-gallery-model, sde-xanara,
  sde-xanara-ui, taca-engine, sde-photo-{model,draw,collage,plugins},
  sde-gallery-plugins, merkadu-model and merkadu-ui on Debian 13.
- `eduka_sde.py`: `follow_theme()` writes `theme`, `accent` and
  `low_resource` of `[appearance]` in `~/.config/sde/sde.conf` (and drops
  `accent_name`), called by `apply_desktop_theme()` and every login
  (`eduka-session-prepare`, step `sde_apps`); `first_defaults()` once per
  account (mark `sde-defaults-1.2.20`) makes `sde-view.desktop`,
  `xanara.desktop` and `taca.desktop` the defaults of the MIME types that
  `mime_default_desktop(…, any_program=False)` has none for.
- Eduka-Desktop: the footer chip Software (`merkadu`), visible while
  `shutil.which('merkadu')`, again after `apps_changed()`. Eduka-Settings:
  tool `@merkadu` and its entry in `eduka_settings_index.py`; kind `archive`
  in `DEFAULT_KINDS`. `DEBIAN/control` recommends the five packages.
- `eduka_alerts.py`: `emsc_quakes()` (FDSN event service of seismicportal.eu,
  `evtype` ke only, the rules of `usgs_quakes()`); `merge_quakes()` orders
  BMKG, USGS, EMSC and keeps `ids` of every source; `check()` and
  `mark_read()` count a warning seen or read when any of its ids is
  (`_ids()`); `_http()` follows no redirect (`_Stay`); `met_warnings()` when
  Open-Meteo fails. `eduka_common.met_weather()` and `met_symbol()` for the
  clock card, `eduka_notch_modules.met_forecast()` for the Weather tab; the
  weather has `source`.
- `DEBIAN/control`: `Provides: sddm-theme`, so sddm's Recommends
  "sddm-theme-debian-breeze | sddm-theme" no longer pulls Breeze and with it
  plasma-workspace (KDE Plasma) into a clean Debian 13; Recommends `vlc`
  (a clean install had no video player).
- `eduka_common.GENERIC_WINDOW_WORDS` gains lxqt, gnome, xfce, plasma and
  session: the Crash Report window of lxqt-session ("lxqt-session") matched
  LXQt File Archiver by "lxqt" in the taskbar.
- Qt 5 of Debian 13 draws 📅 🎉 🔔 🔋 🙂 as empty boxes: `eduka_notch_modules.py`
  (next event 🗓, holidays ★, Bluetooth battery as text) and `eduka-panel`
  (agenda ✉, break reminder ☺) use symbols it draws; `catalog_0111.py`
  follows. `DEBIAN/control` recommends `libreoffice-qt6` (LibreOffice
  picks its Qt 6 plugin in the LXQt session only when it is installed).
- `docs/matadalan`: the printed handbook "Matadalan Edukasaun OS" (formal
  Tetun, Portuguese below). `build-matadalan.py` takes the chapters of the
  user guide (`content_tet.py`, `content_pt.py`, "ita" → "Ita-Boot" by
  `tetun.formal()`), inserts more pictures (`insert`, `after` in `book.py`)
  and adds the chapters of `ch_*.py`; the shortcuts and the credits are read
  from `eduka_shortcuts.py` and `eduka-about` with the translations of
  Eduka. Chromium prints it twice (the table of contents gets the pages of
  `find_pages()`), with the foot in `@page` margin boxes and Inter converted
  to TrueType with fontTools (no Type 3 fonts); `pdfunite` puts the cover in
  front. Pictures are at least 150 dpi; a heading stays with what follows.

## 1.2.10: eight favorites, Eduka-Norra apps and clocks, the Wi-Fi camera, world warnings, lyrics, display scale, education news

- Favorites: `MAX_FAVORITES = 8` in `eduka_common.py`; `refresh_side()` of
  Eduka-Desktop makes the buttons smaller with more than five,
  `ElideLabel` keeps each value of System Information on one line and
  `ElideButton` ends a long favorite name with "…" (style contents rect).
- Eduka-Norra: `DashboardPage` (a `QStackedWidget`) shows the favorites of
  Eduka-Desktop two in a row (`npg.AppPicker` adds one) and the places of
  option `dash_places` (kind `zones`, three at most, `ChoicePicker` with the
  cities of `eduka_notch_data.CITIES`; `show_places()` runs every second,
  `place_lines()` makes two lines at most and rotates the third, again on
  a resize of the label, which does not wrap by itself); `AppsPage`
  shows only `eduka_norra_apps.read_apps()`. Module `settings` is gone
  (`ACTION_TABS = {'control': 'overview'}`); `modules_version` 1210 adds
  `weather` once to a saved choice.
- Eduka-Desktop: `category_entries()` leaves out categories without a program;
  `apps_watch` (`QFileSystemWatcher` on `DESKTOP_DIRS`) and `apps_changed()`
  (also 450 ms after `show_menu()`) reload the programs and the categories
  when a program comes or goes.
- Wi-Fi QR: `eduka_wifi_qr.launch()` starts the scan as a program of its own
  (`QProcess.startDetached`; `--corner` puts the window in the corner);
  `CameraFeed` reads MJPEG frames of ffmpeg (v4l2) for the picture and
  zbarimg every 500 ms, else `zbarcam --nodisplay`. Eduka-Panel and the
  Eduka-Desktop daemon call `setQuitOnLastWindowClosed(False)`: Qt ended them
  when their last visible window (the scan) closed.
- Warnings: `eduka_alerts.check(place, world=True)`; `usgs_quakes()` and
  `gdacs_events()` give `world: True` items (level `info`, `WORLD_HOURS` 24)
  for magnitude 7 or more (`WORLD_QUAKE_MAG`) and red alerts (no droughts, one
  id per event); `seen` keeps an event that goes on. Panel option
  `alerts_world`; `eduka_weather_fx.alert_colors()`/`alert_mark()` draw them
  blue with an "i".
- Lyrics: `MediaWatch` connects PropertiesChanged, Seeked and
  NameOwnerChanged to one slot (`_bus_signal`, by `member()`): with three
  slots PyQt5 delivered NameOwnerChanged to the first one. `eduka_mpris.scan()`
  returns the names on the bus too: a player that did not answer is kept
  (`MISSES`, `retry`). `_stray_zero()` never believes a 0 mid-song (but at the
  end or within 3 s of Seeked); `_ask_position()` uses `QDBusPendingReply`;
  `sampled_at()` stamps a slow answer near its end; `lyric_line` is a
  `Qt.PreciseTimer`; `fetch_lyrics()` runs up to `LYRIC_JOBS` lookups at once;
  `eduka_lyrics.fetch()` has `FETCH_SECONDS` and caches "not found" only when
  every server answered; `around()`/`line_shown()` keep a line over a short
  pause (`HOLD`).
- Display scale: `eduka_device.scale_environment()` gives `QT_FONT_DPI` (96 x
  text size) and `GDK_DPI_SCALE = 1/GDK_SCALE` (GDK_SCALE 2 from 175 %), and
  `dpi()`/`write_dpi()` put Xft.dpi = 96 x text size x scale into
  `~/.Xresources`; `follow_saved_scale()` runs at every login
  (eduka-session-prepare) and after a new text size. `eduka_wm_scale.py`
  draws the Openbox button masks (`masks(n)`, written for 100 % by
  `tools/gen-wm-themes.py`), writes scaled copies of the Eduka themes to
  `~/.local/share/themes` (marked `.eduka-scaled`) and restarts Openbox.
  Wayland sessions keep `GDK_DPI_SCALE = scale` and no Xft.dpi.
- Education news: `eduka_edu_facts.fact(day, lang)` (124 dated entries, 31
  facts; `wiki_url()`); `NotchWindow.edu_news()` once a day from
  `_services()` (state `~/.config/eduka-desktop/notch/edu-news.json`), a peek
  of three lines (`take_notification(..., lines=3)`) and a ticker item `edu`.
  Option `edu_news`.

## 1.2.8: notifications in one place, Wi-Fi QR in the panel, clicks in Eduka-Norra, translators, AI choice, calendar, seconds, login languages

- Notifications: `EdukaPanel.norra_notifications()` is true while Eduka-Norra is
  on with option `notifications` and its Notifications tab;
  `NotificationServer.notify()` then hands every notification to
  `NotchWindow.take_notification()` and `apply_status()` hides the bell.
  `update_notification_badge()` calls `NotchWindow.set_unread()` (a red dot with
  the number on the tab, `_badge_tab()`). `NotchWindow.stop()` sets `enabled`
  to false first, so a switched-off Eduka-Norra no longer keeps them.
  `update_eus_status()` turns a new `count` of the EUS v1 `panel-status.json`
  into one `notify_local()` with an Open action (`eus_notified` in
  `panel-state.json`); the update button of the Action Center is gone.
- Opening things: `eduka_common.open_target()` (URLs, `file://`, `trash:` and
  other remote folders, `mailto:`, folders, files by MIME type),
  `mime_default_desktop()` (Default Applications of `mimeapps.list` and
  `<desktop>-mimeapps.list` in the config and data dirs, Added Associations,
  `mimeinfo.cache`), `desktop_command()` (field codes, `Terminal=true`),
  `set_mime_default()` (atomic `mimeapps.list`, also `lxqt-mimeapps.list`),
  `open_folder()` and `open_website()` start the program themselves and fall back
  to `gio open` and `xdg-open`. `eduka_notch.open_path()` uses `open_target()`;
  `run_detached()` passes `_child_env()`. Recommends `qtxdg-tools`.
- `eduka_translate` (new, standard library only): `PROVIDERS` google (web `gtx`
  endpoint, or Cloud Translation v2 with a key), bing (the tokens of
  bing.com/translator and `ttranslatev3`, or Microsoft Translator v3 with
  `key:region`), deepl (`api-free` for keys ending in `:fx`), libre (option
  `libre_url`); `CODES` per service (`None`: not known), `translate()` raises
  `TranslateError` (`offline`, `busy`, `key`, `language`, `server`),
  `web_page()`. `TranslatePage` keeps the choice in
  `~/.config/eduka-desktop/notch/translate.json`; keys via `eduka_norra_ai`
  (`google_translate`, `microsoft_translator`, `deepl`, `libretranslate`).
- AI: `eduka_notch.PROVIDERS` adds copilot, deepseek and grok (options
  `deepseek_model`, `grok_model`); `eduka_norra_ai.OPENAI_LIKE` (OpenAI,
  `api.deepseek.com`, `api.x.ai/v1`). `eduka_notch_modules.ai_in_browser()`:
  Copilot always, the others without a key; `AI_WEB` are their chat pages
  (`?q=` where the page reads it, the question also goes to the clipboard).
  `AiPage` has its own picker (saved in `panel.json`). The AI translation of
  `eduka_notch_claude` is gone.
- Defaults: `MODULES` marks only the important tabs; `modules_version` 128
  resets a list saved before once (Eduka-Settings writes 128). Option `ip` is
  off; the battery left `SLOTS`, the System tab and the summary.
- Calendar of the Action Center: `HOLIDAY_RED`, `calendar_country()` (option
  `holiday_country` of Eduka-Norra, the place found, the time zone),
  `holiday_label()`; `ModernCalendar` paints the holidays of
  `eduka_holidays`, `CalendarCard` lists them and the next holiday.
- Wi-Fi QR in Eduka-Panel: `NetworkPopup.scan_qr(ssid)` opens
  `eduka_wifi_qr.WifiQrDialog(mode='scan', auto_connect=True, ssid=...)`;
  `offer()` connects at once or asks when the code names another network.
- Clock: `panel_clock_seconds` is true in `DEFAULT_PANEL`; `CLOCK_REVISION`
  switches it on once in `read_panel_config()`.
- Login languages removed: `Main.qml` has no language button, menu or file
  (`lang` is `Qt.locale().name`); `10-edukasaun.conf` keeps only
  `QML_XHR_ALLOW_FILE_READ`; postinst gives `/var/lib/edukasaun-desktop/login`
  back to root, removes its `language` file and the `languages=` line of
  `theme.conf.user`. `eduka-sddm-apply` knows `--look` and `--autologin` only;
  `ui_language()` reads the choice of Eduka-Settings, else the system.
- Tetun: `installed_languages()` lists `locale -a` only; `system_language()`
  accepts `tet` like any code; `tetun_pack_installed()` and
  `sync_session_language()` are gone; `read_menu_config()` turns a `tet`
  choice into the installed Tetun locale or `system` once (`LANGUAGE_REVISION`)
  and removes `LANGUAGE=tet…` of `~/.config/lxqt/session.conf`.

## 1.2.7: Eduka-Norra, its tabs, Faith, colored notifications, connection, Wi-Fi QR, NetEase, languages

- Eduka-Notch is called Eduka-Norra in every text; `tools/i18n/build-catalogs.py`
  renames the keys of the older catalogs (`rename()`, texts that already name
  Eduka-Norra stay). The modules keep their file names (`eduka_notch*.py`,
  `NotchWindow`) and settings files; icon `eduka-norra`. Notes are Markdown
  files in `~/.config/eduka-norra/notes` (`eduka_notch_data.NOTES_DIR`; the
  old `notes.json` moves once).
- `eduka_notch.MODULES` holds the order of the tabs with `GROUPS`; the
  `ACTION_TABS` Control and Settings open Eduka-Settings; `NEW_127` switches the
  new modules on once for a saved choice. The tab strip scrolls with arrows
  (`_scroll_tabs()`), the chosen tab is made visible.
- `eduka_norra_pages.PAGES` (new): Apps, Folders, Edukasaun, AI usage, Claude
  Code, GitHub, Buddy. `eduka_norra_apps`: `~/.config/eduka-norra/apps.json`,
  the favorites of Eduka-Desktop both ways, `eduka-norra-add` and the file
  manager action `eduka-norra-add.desktop`. `eduka_norra_ai`: ChatGPT, Gemini
  and OpenAI-API servers beside Claude and Ollama, keys in
  `~/.config/eduka-norra/keys/<service>` (0600). `eduka_norra_dev`: tokens of
  Claude Code (`~/.claude/projects`) and Codex (`~/.codex/sessions`), hooks of
  `eduka-norra-hook` in `~/.claude/settings.json` (backup
  `settings.json.before-eduka-norra`, log `~/.cache/eduka-norra/claude-code.jsonl`),
  GitHub REST search `is:open is:pr review-requested:@me`.
- Faith: `eduka_astro` (new; Meeus: sun, moon phases, equinoxes and solstices;
  the Hebrew calendar after Reingold and Dershowitz; tabular Hijri with a
  correction; the Chinese lunisolar calendar with leap months at UTC+8; Hindu
  months from sidereal sankranti with the Lahiri ayanamsa; Pawukon; Badí'),
  `eduka_religion` (new; `IDS`, colors, `holy_days()`, `schedule()`,
  `prayer_times()` with nine methods, `qibla()`, `prayers()`, verses) and
  `eduka_faith_page` (new). Options `religions` (empty), `prayer_method`
  (`kemenag`), `asr_school`, `hijri_adjust`, `faith_remind`,
  `faith_remind_minutes`, `faith_sound`, `faith_audio`, `faith_service`,
  `faith_custom`, `faith_ical`, `faith_online`; `NotchWindow._faith_services()`
  sends the reminders.
- Notifications: while Eduka-Norra is on, `NotificationServer.notify()` of
  Eduka-Panel hands every notification to `NotchWindow.take_notification()`
  with its color (`eduka_notch.source_color()` from the app name, the
  `desktop-entry` hint and the title; option `notify_colors`), up to two
  actions as buttons (`ActionInvoked`) and `on_close` (`NotificationClosed` 1
  or 2); urgent ones 15 s, with buttons at least 8 s. The latest notification
  card of the Action Center is gone.
- Connection: `eduka_network.Meter` (bytes of `/sys/class/net/<if>/statistics`,
  `/proc/net/wireless` or `iw dev <if> link`, `nmcli networking
  connectivity`), `link_text()`; Eduka-Settings page `connection`
  (`eduka_settings_gateway.page_connection`). `EdukaPanel.norra_network()`
  hides the Wi-Fi and Bluetooth icons while Eduka-Norra shows them (option
  `panel_network`).
- `eduka_wifi_qr` (new): `parse()` and `qr_text()` of `WIFI:` codes with the
  escapes `\ ; , : "`, `zbarcam --raw` / `zbarimg --raw`, `qrencode` through
  its standard input, `eduka_network.connect()` with `save no` when the
  network is not remembered (`_security_args()`: wpa-psk, sae, WEP, open,
  hidden). Recommends `zbar-tools`.
- Lyrics: `eduka_lyrics.from_netease()` (`music.163.com/api` search and lyric,
  `_netease_score()`, credit and pure-music lines dropped; option
  `lyrics_netease`); `_fold()` keeps the letters of every script,
  `CACHE_VERSION` 3.
- Weather: `fetch_forecast()` returns `{'days', 'hours'}` (Open-Meteo hourly,
  cached), `HourStrip`; world clock day and night icons (`weather_icon(kind,
  day)`); radio `radio_last`; `DayLine` in Day progress.
- Languages: `eduka_common.installed_languages()`, `language_name()` and
  `ui_language()` (the choice of Eduka-Settings during the session, else the
  login language, else the system); `eduka-desktop-session` `use_language()`
  reads `/var/lib/edukasaun-desktop/login/language`; Eduka-Settings
  `language_changed()` restarts Eduka-Panel and the Eduka-Desktop daemon and
  offers to log out. `eduka-sddm-apply --languages` (polkit action
  `org.edukasaun.desktop.sddm-languages`, `auth_admin_keep`) checks every
  code; `Main.qml` filters with `chosenLanguages`.
- `eduka_common.wrap_long_texts()` (Eduka-Settings runs it after
  `translate_tree()`): check boxes and radio buttons wider than 560 px get line
  breaks, so a translated text never widens a page past the window.
  `eduka_norra_pages._Grid` takes the width of a tile and reflows its columns
  on resize; wide items (a message, a drive) go below the tiles;
  `tile_label()` puts a name on two lines. `NotchWindow.themed_icon()` swaps
  the two tones of a dark badge with a light sign on the dark looks.
  `NotchWindow._once_today()` keeps the once-a-day reminders (the evening
  before a holiday, bedtime) in `~/.cache/eduka-desktop/notch/reminded.json`,
  so a new login does not repeat them.
- `eduka-norra-hook` is executable in the package (`tools/build-deb.sh`) and
  `eduka-norra-add` has a manual page.

## 1.2.3: whole desktop after login, user folders, notch calendar, moving weather, flag and address, marquee, louder sound, lyrics on time

- Display scale: `eduka_device.SCALES` and the slider of Eduka-Settings go from
  100 to 200 %. Qt 5 scales the geometry of a window with a `QT_SCALE_FACTOR`
  below 1 but paints its content at 1:1, so content was cut off and the parts
  not flushed stayed black. `eduka_device.repair_scale()` (run by
  `eduka-session-prepare` before `startlxqt`) sets such a saved scale back to
  100 %; `use_saved_scale()` drops a factor below 1 from the environment and
  flags it, and Eduka-Panel then repairs the files and starts the desktop
  icons again (`eduka_device.py --restart-desktop`).
- `eduka-session-prepare` makes the folders of the account (English names of
  `/etc/xdg/user-dirs.defaults`) before LXQt and `xdg-user-dirs-update` start,
  writes `~/.config/user-dirs.dirs` and, once, bookmarks in
  `~/.config/gtk-3.0/bookmarks` (the side pane of pcmanfm-qt);
  `eduka-session-prepare --user-folders` runs only that step (Eduka-Panel,
  right after an update). The package depends on `xdg-user-dirs`.
- Eduka-Notch calendar: `QCalendarWidget` paints its date cells black when the
  view's base color is not opaque; `NotchCalendar.paintCell` draws the days
  itself (the Action Center's `ModernCalendar` already did).
- `eduka_weather_fx` (new): the sky and the warning look of the Action
  Center's clock card as `Sky.paint()`, used by `WeatherBackdrop` (Eduka-Panel)
  and `SkyFrame` (Eduka-Notch: dashboard, weather page). Eduka-Panel passes the
  newest warning to `NotchWindow.set_alert()`; the pill pulses
  (`alert_timer`), notifications of warnings get rings, `_fade_in()` fades a
  chosen tab in, `themed_icon()` draws dark one-color icons light on dark
  looks.
- `eduka_place`: the `ip` of the GeoJS answer (a cached answer without it is
  asked again when online) and `local_addresses()` (`ip -j -4 addr`, else a
  UDP socket without sending). Eduka-Notch option `ip` (on).
- Panel status icons: `eduka_common.ink_icon()` draws one-color icons in the
  ink of the panel (`panel_ink()`), colored ones stay; the icon theme is read
  in the order of LXQt (`~/.config/lxqt/lxqt.conf`, `$XDG_CONFIG_DIRS`, then
  `/usr/share/lxqt`), so the own Eduka-Icons themes of the image are found.
- `eduka_sysinfo.clean_system_name()` drops a bracketed date stamp of an image
  builder from `PRETTY_NAME`.
- fastfetch and neofetch: `tools/gen-fetch-logos.py` renders
  `usr/share/edukasaun-desktop/branding/{fastfetch,neofetch}-logo.txt` from the
  symbol (true-color half blocks; `${c1}`/`${c2}` blocks for neofetch);
  `/etc/xdg/fastfetch/config.jsonc` (conffile) is read by fastfetch after
  `~/.config`; `eduka-session-prepare` writes `~/.config/neofetch/config.conf`
  when neofetch is installed and the account has none.
- Eduka-Notch marquee: the option `song_under` (old name kept) runs the song or
  its line of the lyrics inside the pill (`_paint_marquee`, a cached text
  pixmap moved 25 times a second, only the marquee rectangle repainted);
  `ticker` (on) runs `ticker_items()` (warning, unread notifications of the
  last 30 minutes, next event, to-do, holiday, weather, greeting) once per
  round; `place()` animates the width.
- Louder sound: `eduka_audio.VOLUME_CHOICES` (100/125/150/200), `max_volume()`
  (150 by default; `volume_version` 2 lifts a saved 100 once),
  `streams()`/`set_stream_volume()`/`set_stream_mute()`/`move_stream()` (pactl
  sink inputs); `eduka_common.volume_slider()` marks 100 % and draws the part
  above it orange; the OSD bars of the panel and the notch take a `top`.
- Lyrics: `eduka_mpris.read()` and `position_sample()` stamp the middle of the
  D-Bus call; `MediaWatch` probes after a start (50 ms to 2 s), ignores a stray
  0, counts the time for players without `Position`; `NotchWindow.lyric_line`
  fires at the start of the next line; `eduka_lyrics` asks LRCLIB without the
  album first, scores answers (`_score`), cleans file names and lyrics
  channels, returns `{'retry': True}` offline, and retries "not found" of
  older versions (`CACHE_VERSION`).

## 1.2.2: panel hide modes, brightness, live scale, smoother, notch, warnings

- Eduka-Panel: `hide_mode` (`show`, `hide`, `smart`) in the panel settings;
  hidden, the strut is zero, the panel slides off its edge and is unmapped,
  an edge poll of the pointer brings it back. `eduka_x11` (new) reads windows,
  WM_CLASS, titles, states, types and frames through XCB (libxcb1 via ctypes)
  instead of `wmctrl`, `xprop` and `xwininfo`; window rectangles are converted
  between real and Qt pixels (`QT_SCALE_FACTOR`).
- `eduka_brightness` (new): systemd-logind `SetBrightness` (busctl or gdbus),
  then brightnessctl, then the sysfs file; xrandr for screens without a
  backlight. `eduka-shortcut brightness-up|brightness-down` and the
  `XF86MonBrightnessUp/Down` and `Shift+Control+F6/F7` keys.
- Live display scale: `eduka_device.use_saved_scale()` (called when
  `eduka_common` is imported and by `eduka-shortcut`) sets `QT_SCALE_FACTOR`,
  `GDK_SCALE` and `GDK_DPI_SCALE` from `display.json`; Eduka-Settings restarts
  Eduka-Panel, the Eduka-Desktop daemon (`restart` command),
  `pcmanfm-qt --desktop` (`eduka_device.py --restart-desktop`, only when no file
  manager window is open) and itself (`--page display --show scale`).
- `eduka_sysinfo` (new): this computer on Eduka-Settings → All Settings.
  `WheelGuard` in `eduka_common`: choice boxes, number boxes and sliders take
  the mouse wheel only after a click.
- Eduka-Notch: QSS hover/pressed rules for every control, `opacity`,
  `layer` (`behind`/`front`, EWMH ABOVE/BELOW through XCB), `flag`,
  `greetings`, `holidays`, `holiday_country`, `lyrics_server`.
  `eduka_mpris`, `eduka_lyrics` (Lyrica, LRCLIB), `eduka_place` (GeoJS or the
  time zone), `eduka_holidays` (Nager.Date, Timor-Leste built in).
- `eduka_alerts` (new): USGS, BMKG, GDACS and Open-Meteo; state in
  `~/.cache/eduka-desktop/alerts.json`; panel setting `alerts`.

## 1.2.1: hardware dependencies, sound and Wi-Fi, slimmer popups, scale, LXQt tools

- `DEBIAN/control`: Depends adds `lxqt-globalkeys` (every shortcut, Super+Q),
  `lxqt-policykit`, `lxqt-qtplugin`, `gvfs` (Trash, Computer, drives),
  `pkexec`, and what the hardware needs: `pipewire-audio | pulseaudio`,
  `pulseaudio-utils`, `alsa-utils`, `alsa-ucm-conf`, `network-manager`,
  `wpasupplicant`, `wireless-regdb`, `rfkill`, `bluez`, `brightnessctl`,
  `xserver-xorg`, `xserver-xorg-input-libinput`, `xserver-xorg-video-all`,
  `libgl1-mesa-dri`, `udisks2`, `ntfs-3g`, `exfatprogs`, `dosfstools` and the
  firmware of Wi-Fi, sound, Bluetooth and graphics cards (non-free-firmware).
  Recommends holds the LXQt tools and the programs of a school computer
  (Firefox ESR, Thunderbird, LibreOffice, GIMP, Transmission, Audacious,
  GParted …), codecs, fonts, archive and file system tools, microcode, more
  X drivers and Mesa libraries; they stay removable.
- `eduka_volume` (new): volume and mute through pactl, wpctl or amixer,
  whichever answers, plus the outputs of `wpctl status`; used by Eduka-Panel,
  Eduka-Notch and `eduka-shortcut`. `eduka_audio.restart_sound()` starts
  PipeWire when it is installed but not running.
- `eduka_network` (new): `connect()` (saved networks with a new password,
  clean-up after a failed try, a full profile when NetworkManager reports
  `key-mgmt: property is missing`), `problem()` and `fix()` (no adapter, no
  driver or firmware, rfkill, unmanaged, wpa_supplicant), shared by
  Eduka-Panel, Eduka-Notch and Eduka-Settings.
- Eduka-Panel: slimmer `PopupFrame` and `popup_qss()`, narrower popups,
  `slider_steps()` (− and +) for volume and brightness, a Wi-Fi list that fits
  its rows, `resizeEvent()` keeps a growing popup above the panel;
  `two_workspaces_once()` (`workspaces_2_121` in the panel state) with
  `eduka_windows.prefer_two_workspaces()`.
- Display scale: `eduka_device.SCALES` adds 0.85 and 0.95; `valid_scale()`
  accepts 75–200 % in steps of 5 %; Eduka-Settings → Display has a custom
  size slider with − and + (`_StepSlider`, one step per wheel notch once
  focused).
- `eduka-uninstall-apply`: recommended LXQt tools and programs are not
  protected; everything in Depends is. `eduka_common.open_terminal()`
  notifies when no terminal exists.
- Eduka-Notch: `notch_config()` and `notch_enabled()` default to off;
  `notch_off_once()` (Eduka-Panel) switches it off once per account
  (`notch_off_121` in the panel state). `eduka_settings_notch.OnOffSwitch`
  at the top of each tab, all bound to one value (`_nt_switch()`).
- Desktop icons: `eduka_wallpaper.SHORTCUTS` is Home, Trash, Computer;
  `eduka-session-prepare` `desktop_icons()` sets them once per account
  (marker `desktop-icons-1.2.1`), keeps Network out and removes
  pcmanfm-qt's `network.desktop`.

## 1.1.30: Openbox, PCManFM-Qt and SDDM come with the package

- **No "Welcome to LXQt"**: LXQt asks for a window manager when none is
  installed (its list then holds only "Other ..."). `DEBIAN/control` depends
  on `openbox | xfwm4` (was recommended), `pcmanfm-qt` and `sddm`.
- `lxqt-defaults.sh`: `eduka_wm_usable()`; `eduka_ensure_window_manager()`
  also replaces a `window_manager=` whose program is gone (first word, or a
  full path such as the Compiz wrapper); `x-window-manager` is the last
  candidate. `eduka-desktop-session` calls it before `eduka-session-prepare`,
  whose `windows_shortcuts()` reads the same window manager (Openbox first,
  `x-window-manager` resolved to its program).
- `DEBIAN/postinst`: on a new installation and on the update from a version
  before 1.1.30, SDDM becomes the display manager
  (`/etc/X11/default-display-manager`, `display-manager.service`); the
  Edukasaun theme and the Eduka-Desktop session were already set there and
  now always find SDDM configured first.
- `live-autologin`: `boot=casper` too, with the user of `/etc/casper.conf`.

## 1.1.29: projectors and TVs, Eduka-Notch, /usr/share/EdukasaunOS

- **Screens, projectors and TVs** (`eduka_screens.py`, `eduka_screens_ui.py`,
  `eduka_settings_screens.py`): a cable plugged in shows *Only this screen*,
  *Duplicate*, *Extend* or *Only the second screen* (or the choice remembered
  for that screen); Super+P and the Display tile of the Action Center open
  it; a new picture is undone after 15 seconds unless *Keep* is pressed.
  Eduka-Settings → Display: Detect screens, arrangement, resolution, refresh
  rate, turning, main screen and what to do when a screen is plugged in.
- **/usr/share/EdukasaunOS**: `Backgrounds`, `SDDM Wallpaper` (`Default.png`
  is the login default), `Eduka-Menu` (start button pictures and logos) and
  `Avatar`; Eduka-Settings uses each folder on its page. `eduka-sddm-apply`
  uses gallery pictures in place and copies checked own pictures to
  `/var/lib/edukasaun-desktop/login-screen`.
- **One class level per program** in the Edukasaun category.
- **Eduka-Notch** (`eduka_notch.py`, `eduka_notch_modules.py`,
  `eduka_notch_extras.py`, `eduka_notch_data.py`, `eduka_notch_claude.py`,
  `eduka_notch_ollama.py`): a pill at the top of the screen inside
  Eduka-Panel with 25 modules (Dashboard, Music & lyrics, Radio, Calendar,
  To-do, Notes, World clock, Teleprompter, Currency, Day progress, Pomodoro &
  timer, Health, Screen time, When the PC is left, AI chat, Translation,
  Shelf & drop, Files from a phone, Text from the screen, Bookmarks,
  Control, Wi-Fi & Bluetooth, Notifications, System, Weather), notifications
  and volume in the notch, a Buddy, Snap Zones (XCB, no Xlib error can end
  the panel), a teleprompter strip and a color picker. The idea comes from
  Poni by Alim AJ (poni.web.id); no code of Poni is used. AI: Claude through
  the official `anthropic` library (installed per account into
  `~/.local/share/eduka-desktop/claude-sdk`, key in a 0600 file) or Ollama.
- **Eduka-Settings → Eduka-Notch** (`eduka_settings_notch.py`): four tabs
  built from `eduka_notch.OPTIONS`, backup and restore; the Action Center has
  an Eduka-Notch switch.

## 1.1.28: one place for settings, class levels, uninstall, Qt themes only, hardware tiers

- Version: `VERSION` and `DEB_VERSION` "1.1.28" (no release-stage words any
  more); the About window shows "Edukasaun Desktop Suite" and the number.
- Eduka-Desktop speed: `_find_icon_file()` looks in the size and context
  folders of each theme (`_icon_dirs()`, `_ICON_FILE_CACHE`) instead of
  indexing every icon file; `apply_visual_settings(force=False)` compares
  `visual_signature()` before setting the stylesheet; `start_icon_warmup()`
  renders icons while the menu is hidden; `read_json` caches by mtime and
  `ensure_dirs()` checks at most every 30 seconds.
- Eduka-Quick (`eduka_quick.py`): activation only when press and release
  are on the same slice (`press_slice`), Enter or a number; Esc, the hotkey
  (`_is_hotkey`), auto-repeat and modifier keys never activate; outside
  clicks close. `EDUKASAUN_SLICE` and `category_items()` (one group per
  class level, `paged()` with a More group).
- `eduka_levels.py`: `LEVELS` (pre-school, basic 1st/2nd/3rd cycle,
  secondary, higher, all ages after Lei n.º 14/2008), `levels_for()` from
  the user's choice (`edu-levels.json`, then the school's in
  `/etc/edukasaun-desktop/`), known programs, categories and words;
  `group_by_level()`; chips and Class level menu in `eduka-menu`.
- Uninstall: `eduka-uninstall` (dialog; deb, Flatpak, Snap, own launcher)
  and `usr/lib/edukasaun-desktop/eduka-uninstall-apply` (`--check` as any
  user with `apt-get -s`, `--remove` as root through pkexec, action
  `org.edukasaun.desktop.uninstall`, `PROTECTED`, `PROTECTED_PREFIXES`,
  priority and Essential checks, `keep_metapackage_parts()` with
  `apt-mark manual`).
- LightDM removed (code, polkit actions, themes); `DEBIAN/postinst` cleans
  up after an upgrade from a version before 1.1.28. GTK theme copies removed
  (`GTK_FALLBACK` Adwaita in `SYSTEM_THEMES`); `EDUKA_WM_CANDIDATES` in
  `lxqt-defaults.sh` prefers Openbox.
- Eduka-Settings: `groups` in `Settings.__init__` (side bar), `LAZY` pages
  built by `ensure_page()`, `Settings.PAGE_ALIASES`; `eduka_settings_gateway.py`
  (`GatewayPages`: `page_network` with nmcli, `page_bluetooth` with
  bluetoothctl, `page_power` with power-profiles-daemon and the QSettings
  of `lxqt-powermanagement.conf`, `page_printers` with CUPS, `page_apps`
  with xdg-mime and the desktop setting `terminal`);
  `eduka_settings_ext.py` (`page_overview` tiles, tier row of
  `page_memory`); `eduka_settings_index.py` (5-tuples with descriptions
  and the Advanced tools).
- Eduka-Panel: settings buttons open Eduka-Settings pages; workspace
  switcher context menu (`eduka_windows.add_workspace()`,
  `rename_workspace()`, `remove_workspace()`, names in Openbox `rc.xml`,
  xfwm4 and `_NET_DESKTOP_NAMES`); Action Center `place()` and
  `set_tight()`.
- Hardware tiers in `eduka_common.py`: `hardware_info()`, `hardware_tier()`
  (light under `TIER_MEMORY_GIB` 3.5 GiB, one thread or only a plain
  framebuffer driver), `effects_capability()`; `_picom_mode()` gives no
  compositor for the light tier in automatic mode.
- Default programs: `default_terminal()`, `default_file_manager()`,
  `open_terminal()`, `open_folder()`; the shortcut action `terminal`
  (Ctrl+Alt+T).
- `eduka-session-prepare` preseeds `lxqt-powermanagement.conf` (no
  first-run notice of LXQt Power Management).
- Translations: `tools/i18n/catalog_1128.py` (`ROWS_1128`).

## 0.11 Pre-Stable: menu opening, sound, windows, recording, Force Close, Wayland, drivers

- Popups of Eduka-Panel (`PopupFrame`) grab the keyboard and pointer (X11
  `Qt.Popup`); `PopupKeys` (eduka_common) passes Super and the global
  shortcuts of lxqt-globalkeysd on, and `replay_outside_press()` clicks the
  panel button under the pointer, so MENU opens with one click.
- `eduka_ipc.py` (standard library only): runtime folder, atomic writes,
  `menu_client()` for the fast `eduka-menu` path (no PyQt import),
  heartbeat (`menu.beat`) and `ping` before a menu daemon is replaced,
  `panel_command()` for `panel.sock` (new commands `close-popups`,
  `recording on|off`, `clipboard`, `reload-windows`).
- `eduka_settings_index.py`: `SETTINGS_SECTIONS` and `search()`, used by
  All Settings and by the Eduka-Desktop search (`SettingsHit` tiles).
- Sound: `eduka_audio.py` (pactl JSON with `LC_ALL=C.UTF-8`, devices, tests,
  PipeWire/WirePlumber 0.4 (Lua)/0.5 (SPA-JSON)/PulseAudio drop-ins with a
  "Written by Eduka-Settings" mark, EasyEffects 7/8 preset folders and CLI,
  `diagnose(tr)`/`fix_problem()`), presets from `tools/gen-audio-presets.py`
  in `usr/share/edukasaun-desktop/audio/easyeffects/`.
- Windows: `eduka_windows.py` (EWMH workspaces, focus for xfwm4, Openbox,
  KWin 5/6, Compiz and labwc, middle-click paste), `eduka_panel_extras.py`
  (WorkspaceSwitcher, HotCorners, ClipboardHistory, RecordButton),
  `eduka_capture.py` (ffmpeg x11grab + pulse monitor, wf-recorder),
  `eduka_hang.py` (X RECORD of `_NET_WM_PING` pongs through libXtst,
  `HangWatcher`, `force_close_window()`), `eduka-force-close`,
  `eduka_compiz.py` and the wrapper `usr/lib/edukasaun-desktop/eduka-compiz`.
- Devices: `eduka_gpu.py` (cards, `offload_env()` for DRI_PRIME / NVIDIA
  PRIME), `eduka_drivers.py` (PCI and USB devices without a driver and
  their firmware package), tablets and tap-and-drag in `eduka_input.py`.
- Wayland: `eduka_wayland.py` writes labwc's `~/.config/labwc/rc.xml`
  (ElementTree with comments, prolog kept, `rc.xml.eduka-backup` once,
  SIGHUP to `$LABWC_PID`) and `~/.config/labwc/environment` (XKB layout),
  and KWin's kwinrc through kwriteconfig6/5.
- `lxqt-defaults.sh`: `eduka_load_environment_d()` reads
  `~/.config/environment.d/*.conf` (the variables in `EDUKA_ENV_KEEP` and
  XDG_CONFIG_DIRS are never changed).
- Translations: `tools/i18n/catalog_0113.py` (`PRESTABLE_ROWS`).
- `VERSION` "0.11 Pre-Stable", `DEB_VERSION` 0.11.0~rc4.

## 0.11 RC3: login design, shortcuts, devices, scale, fingerprint, memory, touch

- SDDM theme (`usr/share/sddm/themes/edukasaun/`): `Main.qml` with the
  bento cards (`Card.qml`), `Avatar.qml`, `PowerTile.qml`, `RailButton.qml`
  and `PopupMenu.qml` (opens below or beside its anchor). The fingerprint
  button appears when `/var/lib/edukasaun-desktop/login/fingerprint` says
  `on` (written by `eduka-fingerprint-apply`). Test with
  `sddm-greeter --test-mode --theme <folder>`.
- LightDM: `greeter_css()` in `eduka-lightdm-apply` (glass card, accent
  fields, panel chips); backgrounds with lights from
  `tools/gen-login-backgrounds.py` (`LIGHTS`, the same as the QML canvas).
  Settings: `install_lightdm_greeter()` opens a terminal with apt.
- Shortcuts: `eduka_shortcuts.py` (`SHORTCUTS`, `plan()`, `render()`,
  `apply()`, `apply_now()`; key spellings of LXQt, xfwm4, Openbox and KWin
  normalized; lxqt-panel client actions are "dead" in Eduka sessions) and
  `/usr/bin/eduka-shortcut ACTION` (wmctrl/xdotool window actions, pactl or
  wpctl or amixer, MPRIS). `eduka-session-prepare` writes them before
  lxqt-globalkeysd starts; Eduka-Settings stops the daemon, writes and
  starts it again (it saves its own list when it stops).
- Eduka-Panel command socket `$XDG_RUNTIME_DIR/eduka-desktop/panel.sock`
  (`action-center`, `notifications`, `osd volume|mic|touchpad-on|touchpad-off`,
  `trim`), `OsdBubble`, `notify_local()` with local action callbacks,
  `check_memory()` every 30 s.
- Devices and scale: `eduka_device.py` (`kind()`, `keyboards()`,
  `screens()`, `recommended_scale()`, `apply_scale()` writes the
  `[Environment]` of `~/.config/lxqt/session.conf`: `QT_SCALE_FACTOR`,
  `GDK_SCALE`, `GDK_DPI_SCALE`; `first_login_scale()`), Num Lock mode
  `numlock_mode` in `eduka_input.py`.
- Fingerprint: `readers()` in `eduka_fingerprint.py` (USB devices against
  udev's hwdb of libfprint), PAM profile `usr/share/pam-configs/eduka-fingerprint`
  (priority 250, after pam_unix), `eduka-users-apply --admin` and
  `--reset-own-password` with their own polkit actions (`exec.argv1`).
- Memory: `eduka_memory.py` (`limit_arenas()`, `trim()`, `summary()`,
  `pressure()`, `top_programs()`), helper `eduka-memory-apply --zram|--earlyoom|--swappiness`.
- Touch: `eduka_touch.py` (Touchégg gestures in `~/.config/touchegg/touchegg.conf`
  with a mark, `enable_long_press(app)`, `MOZ_USE_XINPUT2`).
- `VERSION` "0.11 RC3", `DEB_VERSION` 0.11.0~rc3.

## 0.11 RC2: users, fonts, time, LightDM, accessibility, Eduka-Quick

- New pages live in `usr/lib/edukasaun-desktop/eduka_settings_ext.py`
  (mixin `ExtPages`, which `Settings` in `eduka-settings` inherits; `UI`
  hands over `Page`, `form` and `hint_label`). Pages that apply themselves
  are in `LIVE_SKIP`; single controls carry the property `eduka_no_live`.
  `run_in_background()` runs slow work in a thread and calls back in the
  window's thread.
- All Settings: `SETTINGS_SECTIONS` (Eduka page keys, `@tool` entries with
  the commands in `TOOLS`; missing tools are hidden); first nav entry.
- Users: `eduka_accounts.py` (user side: list, checks, own password via
  passwd in a pty, own picture via AccountsService `SetIconFile`) and the
  root helper `eduka-users-apply` (JSON on stdin; create, delete, password,
  full_name, rename, admin, lock, hidden, avatar; polkit
  `org.edukasaun.desktop.users`). Hidden accounts: `/etc/edukasaun-desktop/hidden-users`,
  SDDM `/etc/sddm.conf.d/40-eduka-hidden-users.conf` (together with the
  live account of `30-eduka-hide-live-user.conf`) and AccountsService
  `SystemAccount=true` (LightDM).
- Fonts: `eduka_fonts.py` (`apply_font(role, font)`, `apply_rendering()`,
  `reset_fonts()`), state in `~/.config/eduka-desktop/desktop/fonts.json`.
- Date & Time: `eduka_datetime.py` (`status()`, `set_zone()`, `set_ntp()`,
  `set_time()`, `detect_zone()` with GeoJS, `sync_now()`); polkit rule for
  `org.freedesktop.timedate1.set-ntp` (everyone at the computer) and
  `set-timezone` (group sudo). Action Center: `sync_time()` on the clock card.
- LightDM: `eduka-lightdm-apply --look|--seat|--autologin|--display-manager`
  writes `/etc/lightdm/slick-greeter.conf`,
  `/etc/xdg/lightdm/lightdm-gtk-greeter.conf.d/90-eduka-settings.conf`,
  `/etc/lightdm/lightdm.conf.d/50-eduka-settings.conf` and
  `50-eduka-autologin.conf`, and `~lightdm/.config/gtk-3.0/gtk.css`
  (`greeter_css()`). Package defaults: `usr/share/lightdm/lightdm-gtk-greeter.conf.d/60-edukasaun.conf`,
  `usr/share/glib-2.0/schemas/60_edukasaun-slick-greeter.gschema.override`;
  themes `Edukasaun-Login(-Dark)` and backgrounds from
  `tools/gen-login-backgrounds.py`.
- Accessibility: `eduka_a11y.py` (large text, pointer size, mono sound with
  a PulseAudio/PipeWire remap sink restored by Eduka-Panel, Orca voice in
  `~/.local/share/orca/user-settings.conf`, `spd-say` test).
- Parental Control: `RECOMMENDATIONS`, `TIPS`, `BREAK_CHOICES` in
  `eduka_parental.py`; `break_minutes` and `recommendation` in
  `parental.json`; Eduka-Panel `check_break_reminder()`.
- Eduka-Quick: `eduka_quick.py` (`QuickPie`, `read_config()`,
  `apply_hotkey()`), shown by the menu daemon (`send_menu_command('quick')`,
  command `eduka-quick`); `eduka-session-prepare` writes the key
  (`Meta+Q`) before lxqt-globalkeysd starts.
- `VERSION` "0.11 RC2", `DEB_VERSION` 0.11.0~rc2.

## 0.11 RC: official logo, LXQt modules, touch screen and fingerprint

- `eduka-desktop-session` runs `/usr/lib/edukasaun-desktop/eduka-session-prepare`
  as the user before `startlxqt`: `~/.config/autostart/lxqt-panel.desktop`,
  `lxqt-notifications.desktop` and `picom.desktop` with `Hidden=true` and the
  comment mark "Disabled by Edukasaun Desktop" (files without the mark are
  the user's and stay), and `Super_L → eduka-menu --toggle` in
  `~/.config/lxqt/globalkeyshortcuts.conf` (a missing file starts from LXQt's
  defaults). postrm removes the marked files in every account.
- Logo: `START_ICON` = `assets/StartMenu.svg` (the official symbol),
  `START_BUTTON_ICON` = the same with a white ring for the start button,
  `BRAND_WORDMARK` / `BRAND_WORDMARK_LIGHT` (symbol + traced "Edukasaun OS"
  letters) at the top of Eduka-Desktop and in About; `EDUKASAUN_WEBSITE`,
  `open_website()` (xdg-open). `read_panel_config()` moves the old default
  label and picture to `DEFAULT_MENU_LABEL` ("MENU") once (`BRAND_REVISION`).
  hicolor icons `edukasaun-os` and `eduka-desktop`.
- Eduka-Settings: `groups` in `build()` lists entries with one or more tabs
  (`QTabWidget#pageTabs`); `page_nav` maps every page key (also the old ones)
  to the entry and tab, `open_page()` accepts both and a few aliases.
  `place_window()` centers windows and keeps the title bar on the screen.
- Touch screens: `eduka_input.touch_modes()` (direct touch = touch screen),
  `apply_touchscreen()` (`Device Enabled`, `libinput Calibration Matrix`,
  `xinput map-to-output`), `ts_*` and `osk_autostart` in `input.json`;
  `enable_touch_scrolling()` (QScroller, kinetic) for Eduka windows.
- Fingerprint: `eduka_fingerprint.py` (fprintd command line tools as the
  user) and `eduka-fingerprint-apply --enable|--disable` (pam-auth-update of
  Debian's `fprintd` PAM profile, polkit action `org.edukasaun.desktop.fingerprint`).
- Categories: `app_in_edukasaun()` puts Education, Science and Game
  applications only into Edukasaun; overrides match whole words (`_has_word()`).
- Wallpapers: `WALLPAPER_DIR` = `/usr/share/background/Edukasaun`, plus
  `/usr/share/backgrounds/Edukasaun` and the old folder; `first_login_wallpaper()`.
- Wayland: `eduka_input.x11_input()` guards setxkbmap/xinput;
  `eduka_ensure_wayland_compositor` (lxqt-defaults.sh) for `--wayland`.
- `VERSION` "0.11 RC", `DEB_VERSION` 0.11.0~rc1.

## LXQt integration and packaging (0.10.0 Beta update 3)

- Autostart: `/etc/xdg/autostart/eduka-panel.desktop` and
  `eduka-menu-daemon.desktop` are LXQt modules (`X-LXQt-Module=true`,
  `TryExec=`): lxqt-session restarts them after a crash (5 times a minute at
  most) and lists them in its session settings. `--autostart` makes them quit
  outside an Eduka-Desktop session (`EDUKA_DESKTOP_SESSION` unset). Since 0.11
  `eduka-session-prepare` switches lxqt-panel, lxqt-notificationd and picom's
  autostart off for the account (see the 0.11 RC section). `restart_self()` keeps
  the process (and so the module) when Eduka-Panel or the menu start again
  after a package update (`watch_package_update()`) or a compositor change.
- Package scripts (`DEBIAN/`): no `pkill`, no programs started as root, no
  writes into home folders; units are handled the way dh_installsystemd does
  (`deb-systemd-helper`, `deb-systemd-invoke`). The three files in `/etc` are
  conffiles (`DEBIAN/conffiles`); preinst sets unchanged old copies aside so
  the move to conffiles asks no question. On removal every account drops
  Eduka's own `lxqt-notifications.desktop` override (as that user).
- Openbox: `_openbox_rc_files()` changes the file the running Openbox reads
  (`--config-file`, else `~/.config/openbox/rc.xml`, as LXQt 1.x/2.x start
  Openbox without one) and an older `lxqt-rc.xml`.
- xfwm4: `/general/show_dock_shadow` is switched off (xfwm4 draws a square
  shadow under see-through dock windows); the old value is in the theme backup.
- Login screen helper: `eduka-sddm-apply --look` (polkit action
  `org.edukasaun.desktop.sddm-config`, no password for administrators at the
  computer) and `eduka-sddm-apply --autologin` (`org.edukasaun.desktop.sddm-autologin`,
  always `auth_admin`), told apart by `org.freedesktop.policykit.exec.argv1`.
- Manual pages: `tools/gen-manpages.py` (a page for every program in
  `usr/bin`; the build stops when one is missing).

## Eduka-Pastel and versions (0.10.0 Beta)

- `THEME_PASTEL` (`Eduka-Pastel`) is `DEFAULT_THEME`: colors in `PASTEL`,
  `PASTEL_COLORS`, `PASTEL_PALETTE`, `THEME_TOKENS` (eduka_common.py),
  `PASTEL_UI` / `pastel_ac_qss()` (panel), `UI['pastel']` (menu) and
  `SETTINGS_PALETTES[THEME_PASTEL]` (settings, with `nav_sel_bg`, `radius`,
  `pill`, `shadow`). GTK theme `usr/share/themes/Eduka-Pastel` (Orchis with
  a changed `_color-palette-default.scss`), SDDM `style=pastel`.
- Icons: `_follow_icon_theme()` sets Papirus-Light / Papirus-Dark with the
  theme while `icon_theme_follow` is on (`follow_icon_theme_name()`; plain
  Papirus has light gray panel icons, made for dark panels).
- `VERSION` is the shown version ("0.10.0 Beta"), `DEB_VERSION` the
  package version (0.10.0~beta3) that `tools/build-deb.sh` compares with
  DEBIAN/control. `theme_applied` stores `DEB_VERSION`, so a package update
  that keeps the shown version still re-applies the theme once.
- Update 2 colors: accent mint `#3fa684`, sky blue `#5b9bd5` (start button),
  surfaces `#edf7f2` / `#fcfefd`, text `#24403a`; tiles and categories use
  `PASTEL_COLORS` / `PASTEL_TILES`. Raised cards use a vertical color fade
  and a 1 px outline (no thick `border-bottom` on round corners, which Qt
  draws with tails). GTK: Orchis `-t green` with `$green-*`, `$sea-*`,
  `$orange-*` (warnings), `$grey-050…250` and `$white` changed.

## One theme for the whole desktop (0.9.25)

- `SYSTEM_THEMES` in `eduka_common.py` covers every Eduka theme:
  GTK theme (`usr/share/themes/Eduka-Default`, `Eduka-Liquid`, `Eduka-Low`,
  `Edukasaun-Dark`, `Eduka-MultiColor`), Qt palette, window border theme.
- `apply_desktop_theme()` writes GTK 2/3/4 settings, lxqt.conf `[Palette]`
  (accent as highlight), `[Qt] style=Fusion`, `[General] theme=light|dark`,
  `~/.config/gtk-4.0/gtk.css` (only Eduka's own file) and the Openbox/xfwm4
  theme; only changed values are written.
- `THEME_TOKENS` / `theme_tokens()`, `dialog_qss()`, `menu_qss()` and
  `apply_app_palette()` give Eduka's dialogs, menus and tooltips the theme
  colors. Eduka-Panel applies the theme once after each update
  (`theme_applied` in the desktop settings).

## Panel styles and panel popups (0.9.24)

- `panel_style` in the panel settings: `full` (whole edge, no gap, square),
  `floating`, `short` (64 % centered) or `dock` (fits its buttons; task
  buttons icon-only, refit after every taskbar change).
- `panel_clock_seconds`, `panel_clock_blink` for the clock on Eduka-Panel.
- Popups of the panel icons: `NetworkPopup` (nmcli: wired devices, radio,
  inline password with show/hide), `SoundPopup` (installed players from the
  app registry, volume, output device), `BatteryPopup` (sysfs battery,
  brightness, `powerprofilesctl`), `BluetoothPopup` (bluetoothctl: power,
  devices, pair/trust/connect, scan). The Action Center is unchanged.

## Stability, palette and language (0.9.23)

- `install_crash_log(name)` in `eduka_common.py`: Python errors in Qt slots
  are logged to `~/.cache/eduka-desktop/<name>-errors.log` instead of
  aborting the program; `faulthandler` writes crash traces there too.
- The menu daemon touches `$XDG_RUNTIME_DIR/eduka-desktop/menu-daemon.beat`
  every 2 s; `menu_daemon_alive()` stops a daemon without heartbeat for
  20 s so the panel starts a fresh one.
- `repair_qt_palette()` checks the contrast of lxqt.conf `[Palette]` (and the
  system defaults) and writes a readable palette for the current theme.
- `sync_session_language()` writes `LANGUAGE=tet:pt:en` to
  `~/.config/lxqt/session.conf [Environment]` when Tetun is chosen and
  eduka-language-pack-tet is installed.
- Effects: `effect_speed`, `effect_size`, `effect_random`, `tile_size` in the
  desktop settings.

## Drives, touchpad, wallpaper and input devices (0.9.22)

- Removable drives: `lsblk -J` every 3 s in Eduka-Panel; USB sticks, memory
  cards and external HDD/SSD get a panel icon and a popup with Open
  (`udisksctl mount`), Eject (unmount) and Safely remove (unmount and
  `udisksctl power-off`). Disks mounted on system paths and the live medium
  (`/run/live`, `/lib/live`, `/cdrom`) are never listed or ejected.
  The drives and touchpad icons stay on the panel while the Action Center is open.
- Wallpaper: `eduka_wallpaper.py`; settings under `wallpaper` in the desktop
  settings. Eduka renders the picture with the chosen mode and background
  color to `~/.cache/eduka-desktop/wallpaper/` and hands the file to
  pcmanfm-qt (`--set-wallpaper FILE --wallpaper-mode stretch`); the
  slideshow runs in Eduka-Panel with a fade (only with a compositor).
- Desktop icons: pcmanfm-qt's `DesktopShortcuts` (Home, Trash, Computer,
  Network); drives appear as `eduka-drive-*.desktop` links while plugged in
  (`desktop_drives` in the desktop settings).
- Keyboard, mouse and touchpad: `eduka_input.py`, settings in
  `~/.config/eduka-desktop/input.json`, applied with `setxkbmap`, `xset`,
  `numlockx` and libinput properties through `xinput`; Eduka-Panel applies
  them at login and when a device is plugged in. The panel touchpad picture
  follows `xinput test-xi2 --root <id>` (raw motion and button events).
- Eduka-Settings applies every change at once (debounced); the login screen
  and Parental Control keep their Save button because they need an
  administrator password.
- Eduka-MultiColor: GTK theme built from Graphite (vinceliuice, GPL-3.0,
  `install.sh -c light`), window borders from `tools/gen-wm-themes.py`;
  `MULTI_COLORS` / `multicolor_on()` in `eduka_common.py` color the menu
  categories, Action Center tiles and panel buttons (also available as the
  `multicolor` switch for the other themes).
- Parental Control stores `seconds` (60 s – 24 h) besides `minutes`; emoji
  pictures come from Noto Emoji (Apache-2.0) in
  `/usr/share/edukasaun-desktop/emoji/`.

## Accent color, agenda, weather and time zones

- `accent_color` (`#rrggbb`, empty = theme color) in the desktop settings.
  `accentize()` in `eduka_common.py` replaces the built-in accent colors of
  every stylesheet, so new code only needs the usual green tokens.
- Agenda: `~/.config/eduka-desktop/agenda.json`; Eduka-Panel checks it every
  15 s and rings once per entry (`alarm`: `notify`, `sound`, `blink`).
- Weather: GeoJS (`get.geojs.io`) for the location, falling back to the time
  zone's city from `zone1970.tab`; forecast from `api.open-meteo.com`
  (no key, CC BY 4.0). Cache: `~/.cache/eduka-desktop/weather.json`.
  `"weather": false` in the panel settings switches it off.
- Time zone map: `zoneinfo` (IANA tzdata) gives offset and daylight saving.

## Parental Control

- `eduka-parental.service` (root) runs `/usr/lib/edukasaun-desktop/eduka-parental-daemon`,
  counts active graphical sessions (`loginctl`) and writes
  `/run/edukasaun-parental/state.json`; at the limit it waits 90 s and runs
  `systemctl poweroff`.
- Settings: `/etc/edukasaun-desktop/parental.json`, written only by
  `pkexec /usr/lib/edukasaun-desktop/eduka-parental-apply` (polkit action
  `org.edukasaun.desktop.parental`, always `auth_admin`, no exception rule).
  Used time: `/var/lib/edukasaun-desktop/parental-usage.json`.
- Eduka-Panel shows the warnings (10, 5, 1 minutes) and the message screen
  (keyboard and mouse grabbed). Ctrl+Alt+P on that screen asks for an
  administrator password and adds 30 minutes.

## Theme sources

- `tools/gen-wm-themes.py` writes the xfwm4 and Openbox borders of
  Edukasaun-Dark, Eduka-Low and Eduka-Transparan (fixed colors, no GTK
  symbolic colors).
- Eduka-Low GTK: Yaru-remix default flavor, built with
  `meson setup build -Dicons=false -Dgnome-shell=false -Dgresource=false -Dwallpapers=false -Dmetacity=false -Ddark=false -Dlight=false`.

## Notifications

In Eduka-Desktop sessions Eduka-Panel owns `org.freedesktop.Notifications`
and draws the bubbles itself; lxqt-notificationd is stopped through
lxqt-session (`stopModule lxqt-notifications.desktop`). The last 40 are kept in
`~/.config/eduka-desktop/notifications.json`; Do Not Disturb is stored in
`~/.config/eduka-desktop/panel-state.json`. When another server owns the name
(outside Eduka-Desktop) Eduka-Panel only records the calls with `dbus-monitor`.

## Action Center and leave screen

- Clock: `clock_style` (`digital`/`analog`) and `clock_format` (`24h`/`12h`) in
  the panel settings; greetings follow the Eduka-Settings language.
- The handle at the top shows or hides the month calendar (remembered in
  `panel-state.json`).
- `eduka-session-action lock|logout|restart|shutdown` shows the Eduka leave
  screen; `--now` runs the action directly (lxqt-session D-Bus, then systemd).

## Repairing an account used with 0.9.12

0.9.12 started LXQt without its defaults. If an account still asks for a
window manager or looks unthemed, run **Eduka-Settings → Maintenance →
Repair LXQt theme and session** (or `eduka-lxqt-repair`) and log in again.
Accounts created after installing 0.9.13 or later are not affected.

## Release checklist

1. Bump `Version:` in `DEBIAN/control` and `DEB_VERSION` in
   `usr/lib/edukasaun-desktop/eduka_common.py` (`VERSION` is the version shown).
2. Add an entry at the top of `packaging/changelog` (Debian changelog format)
   and the changes to `usr/share/edukasaun-desktop/doc/HISTORY.txt`.
3. New texts: a `tools/i18n/catalog_XXXX.py` registered in
   `tools/i18n/build-catalogs.py`, then `python3 tools/i18n/build-catalogs.py`.
4. A new command in `usr/bin` needs a page in `tools/gen-manpages.py`.
5. `sh tools/build-deb.sh`, then `lintian` on the result.
