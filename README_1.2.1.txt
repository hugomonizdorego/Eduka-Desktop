Edukasaun Desktop Suite 1.2.1

All included components use the same version number:
- Eduka-Desktop 1.2.1
- Eduka-Panel 1.2.1
- Eduka-Menu 1.2.1
- Eduka-Settings 1.2.1
- Eduka-Quick 1.2.1
- Eduka-Notch 1.2.1
(Debian package version 1.2.1)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- The LXQt parts Edukasaun Desktop Suite needs come with it, so nothing is
  missing and nothing shows an error: keyboard shortcuts (the Super key,
  Super+Q for Eduka-Quick), the password dialogs of administrator actions,
  the look and icons of Qt programs, and gvfs for Trash, Computer and
  drives.
- The LXQt tools and programs that help are installed by default and can
  each be uninstalled again: LXQt Preferences, power management, the
  runner, LXQt Archiver, QTerminal, FeatherPad, Qps, ScreenGrab, the screen
  lock, Openbox settings and the sound mixer. No media player or picture
  viewer is installed with Edukasaun Desktop Suite.
- Eduka-Notch starts switched off (also where it was on); every tab of
  Eduka-Settings -> Eduka-Notch has an On/Off switch, and the Action Center
  has its button.
- Eduka-Quick works from the first login and in the live system (Super+Q).
- Desktop icons: Home, Trash and Computer; Network is no longer shown, and
  Computer and Trash open without "Operation not supported".

Recommended settings and configuration (in addition to 1.1.30)
---------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.2.1_all.deb
   What the package needs (Depends) is always installed with it:
     lxqt-session, lxqt-globalkeys, lxqt-policykit, lxqt-qtplugin, Openbox
     (or xfwm4), pcmanfm-qt, gvfs, sddm, pkexec
   What helps (Recommends) is installed by apt by default and can be
   removed again without harm to the desktop:
     lxqt-config (LXQt Preferences), lxqt-powermanagement, lxqt-runner,
     lxqt-sudo, lxqt-archiver, qterminal, featherpad, qps, screengrab,
     xscreensaver (screen lock), obconf-qt, pavucontrol-qt, gvfs-backends
     (phones and network shares), network-manager, bluez, picom and the
     other recommended packages of earlier versions
   Media players and picture viewers are not installed with it. When the
   base image already has some (for example VLC or LXImage-Qt), they can
   be uninstalled with a right click in Eduka-Desktop -> Uninstall... .
2. Eduka-Notch: off on new accounts, in the live system and, once, on
   accounts that had it on. Eduka-Settings -> Eduka-Notch (On/Off switch at
   the top of each tab) or the Eduka-Notch button of the Action Center
   switches it on.
3. Eduka-Quick: on from the first login (Super+Q); Eduka-Settings ->
   Eduka-Quick changes the key or switches it off.
4. Desktop icons: Home, Trash and Computer are set once per account (new
   accounts, the live account and accounts made with older versions);
   Eduka-Settings -> Wallpaper & Desktop -> Desktop Icons can hide them.
   Network is not offered.
5. The programs of LXQt that Eduka-Desktop does not use are not installed
   with it: lxqt-panel and lxqt-notificationd (Eduka-Panel replaces them),
   lxqt-admin (Eduka-Settings -> Users and Date & Time replace it),
   lxqt-about, LXImage-Qt and the media players.
