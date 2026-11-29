Edukasaun Desktop Suite 1.1.28

All included components use the same version number:
- Eduka-Desktop 1.1.28
- Eduka-Panel 1.1.28
- Eduka-Menu 1.1.28
- Eduka-Settings 1.1.28
- Eduka-Quick 1.1.28
(Debian package version 1.1.28; it sorts after 0.11.0~rc4, the 0.11
Pre-Stable package)

From 1.1.28 on a release is named only by its version number: there is no
Stable, RC or alpha any more. Every program was checked again. The full list
of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt; the most
important ones:

- Eduka-Desktop opens fast and answers at once, also on old computers.
- Eduka-Quick starts a program only when you click a slice; closing it never
  opens a program. New Edukasaun slice with every learning program.
- The Edukasaun category is sorted by the class levels of the school system
  of Timor-Leste: pre-school, basic education 1st cycle (years 1-4), 2nd
  cycle (5-6), 3rd cycle (7-9), secondary (10-12), higher education and all
  ages. Programs installed later are sorted too.
- Right-click a program in Eduka-Desktop -> Uninstall... (parts of the
  system are protected; LXQt is never removed with a program).
- SDDM is the one login screen (LightDM removed). Qt and LXQt themes only;
  GTK programs use Adwaita. Openbox is the preferred window manager.
- Eduka-Settings, redesigned, is the one place for every setting, with new
  pages for Wi-Fi & Network, Bluetooth, Power & Battery, Printers and
  Default Programs. The LXQt settings tools are hidden from the menu.
- Workspaces are added, renamed and removed with a right click on the
  panel. The Action Center no longer scrolls when everything fits.
- Smooth with 2 GB of memory; transparency, glass and effects from 4 GB
  with a graphics driver (Eduka-Settings -> Performance).
- About: thanks to WAWATA BIEN, Lda, Puru Timor, Likisahost and the
  Fundasaun Desenvolvimento Software Livre (FDSL).

Recommended settings and configuration (in addition to 0.11 Pre-Stable)
------------------------------------------------------------------------
1. Packages for the ISO (Cubic chroot), Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.1.28_all.deb
   apt installs the recommended packages, among them sddm, openbox (or
   xfwm4), lxqt-powermanagement, network-manager, bluez and
   power-profiles-daemon. For printers add:
     apt install cups cups-client system-config-printer
   QTerminal, Blueman and network-manager-gnome are only suggested now:
   Eduka-Settings covers Wi-Fi, Bluetooth and printers itself. Install a
   terminal of your choice (qterminal, xterm, konsole ...); Ctrl+Alt+T and
   the Terminal button of Eduka-Panel open the one chosen in Eduka-Settings
   -> Default Programs.
2. Login screen: SDDM only. Do not install LightDM on the ISO. On a computer
   that still has it:
     apt purge lightdm slick-greeter lightdm-gtk-greeter
     dpkg-reconfigure sddm
   The upgrade to 1.1.28 already removes the Eduka LightDM themes and
   settings and switches back to SDDM when Eduka-Settings had chosen
   LightDM.
3. LXQt stays underneath, Edukasaun Desktop Suite is the desktop on top:
   Eduka-Panel replaces lxqt-panel, Eduka-Desktop the LXQt menu and
   Eduka-Settings the LXQt configuration tools (hidden from the menu, still
   reachable under Eduka-Settings -> All Settings -> Advanced tools). Text
   editor, image viewer, media players and other programs can be removed:
   right-click them in Eduka-Desktop -> Uninstall..., which keeps the rest
   of LXQt (it marks the parts of the lxqt metapackage as installed by
   hand). With apt directly, run this first so "apt autoremove" keeps LXQt:
     apt-mark manual $(apt-cache depends --no-recommends --installed lxqt lxqt-core | sed -n 's/^ *|\{0,1\}Depends: \([a-z0-9][^ ]*\)$/\1/p' | sort -u)
4. Class levels for a school: put the levels of programs the automatic
   sorting does not know into /etc/edukasaun-desktop/edu-levels.json, for
   example
     {"org.kde.kbruch.desktop": ["eb1", "eb2"], "gcompris-qt.desktop": ["pre", "eb1"]}
   Level keys: pre, eb1, eb2, eb3, sec, sup, all. A user's own choice
   (right-click -> Class level) comes first.
5. Old computers (from 2010): with less than 4 GB of memory, one CPU thread
   or no graphics driver Eduka-Settings -> Performance shows "Light" and the
   desktop stays opaque, without compositor or animations, so it stays
   fast with 2 GB. Keep zram-tools and earlyoom (recommended) on such
   computers. From 4 GB with a working graphics driver "Full" allows
   transparency, glass and effects; a school can force either tier there.
6. Power: Eduka-Settings -> Display & Power -> Power & Battery sets what
   happens when the computer is not used, the lid is closed, the power
   button is pressed or the battery is almost empty (LXQt Power Management
   carries it out; it starts without its first-run notice).
7. GTK programs that remain (for example onboard, gufw, easyeffects,
   blueman and nm-connection-editor when installed) use the standard
   Adwaita look, light or dark; for GTK 2 programs install
   gnome-themes-extra.

Everything else from 0.11 Pre-Stable stays valid (see
README_0.11-prestable.txt).
