Edukasaun Desktop Suite 1.1.30

All included components use the same version number:
- Eduka-Desktop 1.1.30
- Eduka-Panel 1.1.30
- Eduka-Menu 1.1.30
- Eduka-Settings 1.1.30
- Eduka-Quick 1.1.30
- Eduka-Notch 1.1.30
(Debian package version 1.1.30)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
1.1.30 is a fix of 1.1.29:

- After the login screen, and on the live system, the desktop starts at
  once. LXQt no longer stops the login with "Welcome to LXQt - Please
  select your default Window Manager" (only "Other ..." in its list and a
  black screen behind it). The cause: no window manager was installed,
  because Openbox was only a recommended package. Openbox, the window
  manager of Edukasaun Desktop Suite, is now installed with the package
  (openbox | xfwm4).
- The LXQt file manager (pcmanfm-qt, it also draws the wallpaper) and SDDM
  are installed with the package too. The Edukasaun login screen theme and
  the Eduka-Desktop session are set when the package is installed, and
  SDDM becomes the login screen of the computer (on a new installation and
  on the update to 1.1.30; a later choice of the administrator stays).
- At every login the session checks the window manager first and replaces
  an empty value or one whose program is gone; a working choice of
  Eduka-Settings -> Windows & Workspaces stays. This covers the live
  account, new accounts and accounts that already exist.
- The live system logs in to Eduka-Desktop by itself also on images based
  on Ubuntu (casper).

Recommended settings and configuration (in addition to 1.1.29)
---------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.1.30_all.deb
   apt now installs Openbox, PCManFM-Qt and SDDM with the package (they are
   dependencies), and the recommended packages as before. Nothing has to be
   set by hand: the package sets the Edukasaun login screen, the
   Eduka-Desktop session and the automatic login of the live system, and
   each account (the live account, new accounts and existing ones) gets
   Openbox at its next login.
2. Another window manager: Eduka-Settings -> Windows & Workspaces ->
   Window manager (xfwm4, KWin, Marco or Compiz when installed). The choice
   is kept as long as its program is installed; when it is removed,
   Eduka-Desktop goes back to Openbox at the next login.
3. Another display manager than SDDM is not supported by Edukasaun Desktop
   Suite (since 1.1.28). SDDM becomes the login screen on a new
   installation and on the update to 1.1.30; a display manager chosen by
   the administrator after that stays.
