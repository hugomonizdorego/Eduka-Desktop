Edukasaun Desktop Suite 1.2.10

All included components use the same version number:
- Eduka-Desktop 1.2.10
- Eduka-Panel 1.2.10
- Eduka-Menu 1.2.10
- Eduka-Settings 1.2.10
- Eduka-Quick 1.2.10
- Eduka-Norra 1.2.10
(Debian package version 1.2.10)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Eight favorites (five before) in Eduka-Desktop, Eduka-Quick and the
  dashboard of Eduka-Norra; the dashboard shows exactly the favorites of
  Eduka-Desktop, the Apps tab of Eduka-Norra only the programs chosen for
  it.
- Eduka-Norra: no Settings tab (the gear opens Eduka-Settings), the times
  of other places on the dashboard with + and -, the Weather tab on again,
  and education news once a day (inventors, discoveries, climate, space,
  health, the days of the world) in English, Portuguese, Indonesian and
  Tetun, without internet.
- Eduka-Desktop hides categories without programs; a program installed in
  any way shows with its category at once.
- The Wi-Fi QR scan opens a small camera window in the corner and can no
  longer close Eduka-Panel.
- Small earthquakes and tsunami warnings count near this computer; the
  big earthquakes and disasters of the whole world come as news.
- The lyrics of Eduka-Norra keep running on time.
- The display scale reaches every program and the window buttons
  (minimize, maximize, close), which were tiny before.

Recommended settings and configuration (in addition to 1.2.8)
-------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.2.10_all.deb
   Everything of 1.2.8 stays the same; 1.2.10 recommends ffmpeg (the
   picture of the camera while a Wi-Fi QR code is scanned; zbar-tools,
   recommended since 1.2.7, reads the code). Without ffmpeg the scan still
   works, without the picture.
2. Favorites: nothing to set. Up to eight programs; a saved list keeps its
   order. The dashboard of Eduka-Norra follows the favorites of
   Eduka-Desktop at once; the Apps tab keeps its own list.
3. Display scale (Eduka-Settings -> Display -> Scale): the scale now also
   sets Xft.dpi in ~/.Xresources (96 x text size x scale), QT_FONT_DPI,
   GDK_SCALE and GDK_DPI_SCALE in ~/.config/lxqt/session.conf, and writes
   copies of the Eduka window themes with buttons of that scale into
   ~/.local/share/themes (removed again at 100 %). This happens again at
   every login, so a newer theme is followed and the values of older
   versions are replaced. Programs that are open keep their size until
   they start again; after logging out every program follows. A scale
   set with LXQt's own appearance settings is left alone, and a Wayland
   session keeps the way of 1.2.8. The window titles get the Edukasaun
   title font (10 points, bold) once when they still have LXQt's sans 8.
4. Warnings (Eduka-Settings -> Clock & Weather): the world news (magnitude
   7 or more, red GDACS alerts) is on by default and can be switched off
   on its own; the warnings near this place stay as before.
5. Education news (Eduka-Settings -> Eduka-Norra -> Day, country and
   warnings): on by default, once a day from 7 o'clock and in the running
   text of the notch; nothing is downloaded. A click opens Wikipedia in
   the web browser.
6. Eduka-Desktop watches /usr/share/applications, ~/.local/share/
   applications and the Flatpak folders: a program installed or removed
   in any way shows (or goes) with its category without logging out.
7. Installing the same version again (1.2.10 over an earlier 1.2.10):
     apt install --reinstall ./edukasaun-desktop-menu_1.2.10_all.deb
