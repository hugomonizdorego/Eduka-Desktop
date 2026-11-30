Edukasaun Desktop Suite 1.1.29

All included components use the same version number:
- Eduka-Desktop 1.1.29
- Eduka-Panel 1.1.29
- Eduka-Menu 1.1.29
- Eduka-Settings 1.1.29
- Eduka-Quick 1.1.29
- Eduka-Notch 1.1.29 (new)
(Debian package version 1.1.29)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Projectors, TVs and second monitors: when a cable is plugged in, Eduka-Panel
  asks Only this screen, Duplicate, Extend or Only the second screen (or uses
  the choice remembered for that screen). A new picture is kept only after
  "Keep" within 15 seconds. Super+P, the Display tile of the Action Center and
  Eduka-Settings -> Display (Detect screens, arrangement, resolution, refresh
  rate, turning, main screen) arrange them.
- /usr/share/EdukasaunOS holds the pictures of the system in four folders:
  Backgrounds, SDDM Wallpaper, Eduka-Menu and Avatar.
- Each learning program has one class level in the Edukasaun category.
- Eduka-Notch: a pill at the top of the screen with 25 modules (music and
  lyrics, radio, calendar, to-dos, notes, world clock, teleprompter,
  currency, day progress, Pomodoro and timers, health, screen time, when the
  PC is left, AI chat and translation, shelf, files from a phone, text from
  the screen, bookmarks, control, Wi-Fi and Bluetooth, notifications, system
  and weather), a Buddy, Snap Zones for windows and a teleprompter strip.
  The idea comes from Poni by Alim AJ (poni.web.id); Eduka-Notch is written
  for Eduka-Desktop and uses no code of Poni.
- Eduka-Settings -> Eduka-Notch: four tabs (Eduka-Notch, Modules, Features,
  Buddy & more), backup and restore. The Action Center has a switch for it;
  Super+Alt+N opens it. It follows the Eduka theme in every style.

Recommended settings and configuration (in addition to 1.1.28)
---------------------------------------------------------------
1. Packages for the ISO (Cubic chroot), Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.1.29_all.deb
   apt installs the recommended packages, now also python3-venv (to install
   the Claude library for an account) and qrencode (the QR code of "Files
   from a phone"). Optional, for the modules that use them:
     apt install tesseract-ocr tesseract-ocr-por tesseract-ocr-ind   # text from the screen
     apt install ffmpeg ghostscript mpv                               # smaller videos and PDFs, radio
2. The folders of /usr/share/EdukasaunOS (copy the school pictures there
   when the ISO is made):
     /usr/share/EdukasaunOS/Backgrounds        wallpapers (JPEG, PNG, WebP)
     /usr/share/EdukasaunOS/SDDM Wallpaper     login screen pictures;
                                               Default.png is the default
     /usr/share/EdukasaunOS/Eduka-Menu         start button pictures and the
                                               logo of the login screen
     /usr/share/EdukasaunOS/Avatar             account pictures (PNG, JPEG)
   Eduka-Settings shows each folder on its page (Wallpaper, Login Screen,
   Panel, Users). Pictures someone chooses from elsewhere for the login
   screen are checked and copied to /var/lib/edukasaun-desktop/login-screen.
   The old paths (/usr/share/edukasaun-desktop/assets/StartMenu.svg and the
   wordmarks) are links to the new folder.
3. Projectors: "When a projector, TV or monitor is plugged in" in
   Eduka-Settings -> Display can be "Ask what to show" (recommended),
   "Duplicate at once" or "Extend at once". For the sound of a TV or
   projector choose its HDMI output in Eduka-Settings -> Sound. Arranging
   screens works in the X11 session (the normal session of Edukasaun OS).
4. Class levels: one level per program. In
   /etc/edukasaun-desktop/edu-levels.json a list still works; only its first
   level counts, for example
     {"org.kde.kbruch.desktop": ["eb2"], "gcompris-qt.desktop": ["pre"]}
   Level keys: pre, eb1, eb2, eb3, sec, sup, all.
5. Eduka-Notch is on by default on computers that can carry the full
   desktop (Eduka-Settings -> Performance "Full") and off on light ones; it
   can be switched on or off in Eduka-Settings -> Eduka-Notch or with its
   button in the Action Center. Its settings are in
   ~/.config/eduka-desktop/panel/settings.json ("notch"); its data (to-dos,
   notes, bookmarks, shelf) in ~/.config/eduka-desktop/notch.
6. AI chat and translation (optional): Claude needs an API key of the
   school (console.anthropic.com); Eduka-Settings -> Eduka-Notch -> Features
   -> "Install the Claude library" installs the official anthropic library
   for the account (internet, python3-venv), and the key is kept in
   ~/.config/eduka-desktop/notch/claude-api-key (mode 0600, never in a
   backup). Claude Opus 5.5 is the default model. Without internet, run
   Ollama on a school server and set its address (http://server:11434).
   Nothing is sent anywhere until a module is used.
7. Files from a phone: the page is served only while the module is
   receiving, only to phones in the private school network, under a secret
   address, and stops after 15 minutes without use. Files land in
   ~/Downloads/Eduka-Notch (changeable) and never replace a file. A
   firewall (gufw) must allow the port the module shows, or the module is
   simply not used.
