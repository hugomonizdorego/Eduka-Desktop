Edukasaun Desktop Suite 1.2.20

All included components use the same version number:
- Eduka-Desktop 1.2.20
- Eduka-Panel 1.2.20
- Eduka-Menu 1.2.20
- Eduka-Settings 1.2.20
- Eduka-Quick 1.2.20
- Eduka-Norra 1.2.20
(Debian package version 1.2.20)

New with it, as packages of their own (built for Debian 13 "trixie"):
- Merkadu 0.2.0~alpha4+eduka1, the software center (package merkadu)
- Photo, Gallery, Xanara and Taca 0.2.0~alpha4+eduka1 (packages sde-photo,
  sde-gallery, xanara, taca)
They come from SDE, the Selviana Desktop Environment.

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Merkadu comes with Edukasaun Desktop Suite: it finds, installs, updates
  and removes programs from Debian, Flathub and Snap. Software in
  Eduka-Desktop opens it.
- Photo, Gallery, Xanara (PDF documents) and Taca (archives) are Edukasaun
  OS programs too, in the light or dark look of the Eduka theme.
- The SDE programs were made on Debian testing and did not install on
  Debian 13. They are built for Debian 13 now, with four small changes:
  a build dependency, their launchers on every desktop, Xanara keeps the
  password of a protected PDF that is edited, and Merkadu updates the
  system itself ("Update the System"), as the Software Updater of SDE is
  not part of Edukasaun OS.
- Earthquakes also from EMSC, the weather from MET Norway when Open-Meteo
  does not answer; an earthquake is announced once, however many sources
  report it.
- A clean install on Debian 13 no longer brings KDE Plasma with the login
  screen, and VLC plays videos from the start.
- The taskbar names every window right (the Crash Report of the LXQt
  session was named after another program).
- Symbols that Debian 13 drew as empty boxes (calendar, bell, battery,
  smile) are replaced in Eduka-Norra and Eduka-Panel; LibreOffice has the
  Qt look of the session (libreoffice-qt6 is recommended).
- Matadalan Edukasaun OS, the handbook for print in formal Tetun with
  Portuguese below, is made from the source (docs/matadalan), with
  pictures of 1.2.20.

Recommended settings and configuration (in addition to 1.2.10)
--------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt: install the six packages
   together, so that apt sees Merkadu and the other programs that
   Edukasaun Desktop Suite recommends:
     apt install ./edukasaun-desktop-menu_1.2.20_all.deb ./merkadu_0.2.0~alpha4+eduka1_amd64.deb ./sde-photo_0.2.0~alpha4+eduka1_amd64.deb ./sde-gallery_0.2.0~alpha4+eduka1_amd64.deb ./xanara_0.2.0~alpha4+eduka1_amd64.deb ./taca_0.2.0~alpha4+eduka1_amd64.deb
   apt brings what they need from Debian 13 (PackageKit, AppStream,
   Flatpak, qpdf, poppler, libarchive, Tesseract …) and VLC. Everything
   of 1.2.10 stays the same. Without the five packages Edukasaun Desktop Suite works
   as before; Software is then not shown.
2. Merkadu sets up Flathub when it is installed (no network is needed for
   that); its catalog of programs is downloaded when Merkadu refreshes the
   software lists. A school that does not want Flathub writes
   "setup-flathub=false" in the [Flatpak] group of /etc/merkadu/merkadu.conf
   before installing it. Installing and removing programs asks for an
   administrator password (polkit), like the rest of Edukasaun OS.
   Updates of the system: Merkadu → Updates → Update the System shows
   every update and what it changes before it is installed.
3. The SDE programs follow the Eduka theme through ~/.config/sde/sde.conf
   ([appearance]: theme, accent, low_resource); Eduka writes these three
   values at every login and when the theme changes, the other settings of
   the programs stay.
4. Default programs: the first time an account logs in with Photo, Xanara
   and Taca installed, they open pictures, PDF documents and archives for
   which no program was chosen yet. Eduka-Settings → Default Programs
   changes this at any time (Archives is new there).
5. Weather and warnings: nothing to set. The sources are USGS, EMSC and
   BMKG for earthquakes, GDACS for disasters, Open-Meteo for the weather
   and MET Norway when Open-Meteo does not answer; GeoJS finds the town.
   Switching the weather or the warnings off in Eduka-Settings → Clock &
   Weather stops every request to them.
6. Building the SDE programs again (another SDE commit, another processor):
   packaging/sde-apps/README.md in the source of Edukasaun Desktop Suite.
7. Installing the same version again (1.2.20 over an earlier 1.2.20):
     apt install --reinstall ./edukasaun-desktop-menu_1.2.20_all.deb
