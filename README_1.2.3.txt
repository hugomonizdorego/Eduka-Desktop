Edukasaun Desktop Suite 1.2.3

All included components use the same version number:
- Eduka-Desktop 1.2.3
- Eduka-Panel 1.2.3
- Eduka-Menu 1.2.3
- Eduka-Settings 1.2.3
- Eduka-Quick 1.2.3
- Eduka-Notch 1.2.3
(Debian package version 1.2.3)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Logging out and in again (also with a language chosen on the login
  screen) gives a whole desktop again: a display scale below 100 % is set
  back to 100 %. With it Qt 5 cut off Eduka-Desktop, the panel and the
  Action Center, drew black blocks and left a strip of the desktop picture
  white.
- Documents, Downloads, Music, Pictures, Videos, Templates and Public are
  in the home folder of every account, and in the side pane of the file
  manager.
- The calendar of Eduka-Notch is no longer black (see-through, Liquid
  Glass, Transparan).
- Eduka-Notch: the moving weather of the Action Center behind its clock and
  on its weather page, warnings that pulse on the notch, tabs that fade in,
  readable icons on dark looks.
- Eduka-Notch: the flag with the internet address on the dashboard, on the
  Wi-Fi & Bluetooth page (with the address of this computer) and in the
  menu of the notch.
- Eduka-Notch: the song (or its line of the lyrics) runs inside the notch
  as a marquee, no second line under it; with nothing playing, the news of
  the day run there (warning, notifications, event, to-do, holiday,
  weather, greeting).
- Louder sound: up to 150 % by default (200 % can be chosen), as in
  pavucontrol, everywhere the volume is set; every program that plays
  sound has its own volume (Eduka-Settings -> Sound and the panel).
- Eduka-Notch lyrics on time (a line shows when it is sung), going on
  through buffering and pauses, and more songs found.
- Eduka-Panel status icons readable with every icon theme (also the
  Eduka-Icons themes of Edukasaun OS) after logging out and in.
- fastfetch and neofetch show the Edukasaun OS logo; "This computer" shows
  the system name without the date stamp of the image builder.

Recommended settings and configuration (in addition to 1.2.2)
-------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.2.3_all.deb
   Everything of 1.2.2 stays the same; 1.2.3 adds xdg-user-dirs to the
   dependencies (it was recommended before).
2. Display scale: Eduka-Settings -> Display -> Scale offers 100 to 200 %
   (100, 110, 125, 150, 175 and 200 % ready-made, any size in steps of
   5 % with the slider). A saved scale below 100 % is set back to 100 % at
   the next login; a session that runs with one repairs itself right after
   the update. Smaller letters: Eduka-Settings -> Fonts -> Text scaling
   factor (80 % and more).
3. Folders of the account: nothing has to be set. At every login, before
   LXQt starts, the folders are made with their English names (the same in
   every language, so a change of language never makes a second set) and
   written in ~/.config/user-dirs.dirs. A folder moved elsewhere stays
   there. For the live system nothing has to be put into /etc/skel.
4. Eduka-Notch (off until it is switched on):
   - Look: "The internet address beside the flag" (on by default) shows the
     internet address on the dashboard, on the Wi-Fi & Bluetooth page and
     in the menu of the notch (right click). The address comes from the
     same GeoJS answer as the flag; nothing more is sent.
   - Look: "Animations" moves the weather and the warnings, fades the tabs
     in and makes the edge of the notch pulse for a warning. Off, or in
     Eduka-Low-Theme, everything is drawn still.
   - The calendar follows the style and "See-through" of Eduka-Notch on
     every theme.
5. Warnings: as in 1.2.2 (Eduka-Settings -> Clock & Weather). A click on a
   warning in Eduka-Notch or on the clock of the Action Center marks it
   read.
6. Sound: Eduka-Settings -> Sound -> Highest volume: 100 %, up to 125 %,
   up to 150 % (the default; a 100 % saved before becomes 150 % once) or
   up to 200 %. It counts for Eduka-Settings, the Sound popup of
   Eduka-Panel, the Action Center, Eduka-Notch and the volume keys; the
   microphone goes up to 150 %. The mark on each slider is 100 %, orange
   means the computer amplifies the sound itself. "Programs"
   (Eduka-Settings -> Sound and the Sound popup) gives each program that
   plays sound its own volume; in Eduka-Settings also mute and the
   speakers it plays on. For a school that wants the old limit: choose
   "Normal: 100 %" once per account (it is kept).
7. Eduka-Notch, Closed notch (Eduka-Settings -> Eduka-Notch):
   - "The song playing runs inside the notch" (on): the song, or with "The
     line of the lyrics instead of the name of the song" its line of the
     lyrics, runs between the left and the right side.
   - "When nothing plays: ..." (on): the news of the day run there in
     turn. New notifications show at most twice and not with Do Not
     Disturb; an unread warning comes first.
   - With "Animations" off (or in Eduka-Low-Theme) the text does not move:
     a long text ends with "...".
8. Lyrics: nothing has to be set. Lyrics are asked from Lyrica (when a
   server of the school is set, or one runs on this computer) and LRCLIB;
   without internet they are asked for again after 20, 40 and 80 seconds.
   A music video with an intro can still be moved with - and + on the
   music page of Eduka-Notch (remembered per song).
9. fastfetch and neofetch (Debian packages, installed separately when
   wanted): /etc/xdg/fastfetch/config.jsonc of this package shows the logo
   while an account has no ~/.config/fastfetch/config.jsonc of its own;
   neofetch gets ~/.config/neofetch/config.conf with the logo at the next
   login (only when the account has none).
10. Installing the same version again (1.2.3 over an earlier 1.2.3):
     apt install --reinstall ./edukasaun-desktop-menu_1.2.3_all.deb
