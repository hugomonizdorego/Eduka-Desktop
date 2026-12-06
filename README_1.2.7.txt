Edukasaun Desktop Suite 1.2.7

All included components use the same version number:
- Eduka-Desktop 1.2.7
- Eduka-Panel 1.2.7
- Eduka-Menu 1.2.7
- Eduka-Settings 1.2.7
- Eduka-Quick 1.2.7
- Eduka-Norra 1.2.7 (called Eduka-Notch before 1.2.7)
(Debian package version 1.2.7)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Eduka-Notch is now Eduka-Norra (Notch Overlay for Responsive Regions &
  Activities). Settings, notes and the choice of modules are kept.
- Eduka-Norra tabs in a new order: Dashboard, Calendar, Apps, Folders,
  Notes, Pomodoro & timer, Shelf & drop, Wi-Fi & Bluetooth, Music &
  lyrics, Faith, ..., Control and Settings. The important modules are on,
  the others off until they are switched on.
- New tabs: Apps (with "Add app to Eduka-Norra" in Eduka-Desktop and the
  file manager, and the favorites of Eduka-Desktop), Folders, Edukasaun,
  AI usage, Claude Code, GitHub and Buddy.
- Faith: thirteen religions and beliefs to choose from (none by default),
  each with its calendar, the worship of the day (prayer times and qibla,
  Angelus, Puja Trisandhya, Shabbat ...), a daily verse, prayers and
  reminders.
- Notifications show in Eduka-Norra in the color of their program
  (WhatsApp, Gmail, Telegram, Slack, Discord, Signal, Outlook ...), with
  their buttons, never twice.
- The connection right now (signal, speed, connected or limited) in
  Eduka-Norra and in Eduka-Settings -> Network -> Connection.
- Wi-Fi with a QR code: scan, read a picture, type it in, or show the code
  of this Wi-Fi for a phone.
- Lyrics from NetEase Cloud Music too; songs with titles in Asian scripts
  are found.
- Eduka-Settings -> Language & Startup: every installed language; the
  login screen offers only the languages ticked there.

Recommended settings and configuration (in addition to 1.2.3)
-------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.2.7_all.deb
   Everything of 1.2.3 stays the same; 1.2.7 adds zbar-tools to the
   recommended packages (scanning Wi-Fi QR codes with the camera or from a
   picture). qrencode (showing a code) was already recommended. Without
   zbar-tools the network can still be typed in by hand.
2. Eduka-Norra (off until it is switched on, as before):
   - The name changed, nothing has to be set again: the settings files,
     the shortcut (Super+Alt+N) and the button of the Action Center stay.
     The notes move once to ~/.config/eduka-norra/notes (one Markdown file
     per note; notes.json is kept as notes.json.moved-to-eduka-norra).
   - Modules: Eduka-Settings -> Eduka-Norra -> Modules. On from the
     start: Dashboard, Calendar, Apps, Folders, Notes, Wi-Fi & Bluetooth,
     Music & lyrics, System, Weather, World clock, Currency, Day progress,
     Translation, AI chat, AI usage, Claude Code, GitHub, Bookmarks,
     Health, Receive from a phone, Edukasaun, Control and Settings. Off:
     Pomodoro & timer, Shelf & drop, To-do, Teleprompter, Radio, Buddy,
     Screen time, When the PC is left, Text from the screen and
     Notifications. A choice of modules saved before 1.2.7 gets the new
     modules once.
   - AI chat, AI usage, Claude Code and GitHub need nothing on a school
     computer: they only show something when a key, a token or Claude Code
     or Codex is there. Keys and tokens are kept in
     ~/.config/eduka-norra/keys, readable only by the account. The hook of
     Claude Code is added to ~/.claude/settings.json only with the button
     of the Claude Code tab.
3. Faith (religion): off on every computer. Eduka-Settings -> Eduka-Norra
   -> Religion: tick one or several religions; the Faith tab shows only
   the ticked ones. Prayer times: the way of reckoning (Kemenag, the
   method of Indonesia, by default; eight others), the Asr school and a
   correction of the Hijri calendar; reminders before and at the time
   with the chime or one's own sound file. The calendars are computed on
   the computer. "The verse of the day in the language of the desktop,
   from open services when online" (on) can be switched off for a
   computer that must not go online; the verses and prayers built in stay.
   A parish, mosque or temple can give the address of its iCalendar.
4. Notifications: while Eduka-Norra is on, every notification shows there
   (also urgent ones and ones with buttons) and the corner of Eduka-Panel
   stays empty; they all stay in the history behind the bell. Eduka-Settings
   -> Eduka-Norra -> Notifications and keys: "Notifications in the color
   of their program" (on). With Eduka-Norra off, the notifications are
   shown by Eduka-Panel as before.
5. Wi-Fi and Bluetooth: while Eduka-Norra is on with its Wi-Fi & Bluetooth
   tab, Eduka-Panel leaves out these two icons. "Wi-Fi and Bluetooth also
   in Eduka-Panel" (Eduka-Settings -> Eduka-Norra -> Notifications and
   keys) keeps them in the panel.
6. Wi-Fi QR codes: Eduka-Norra -> Wi-Fi & Bluetooth, or Eduka-Settings ->
   Network -> Connection. "Remember this network (connect by itself next
   time)" is ticked by default; untick it and the network is used only
   this time (NetworkManager, not saved). The code of this Wi-Fi holds
   its password when NetworkManager gives it (else it is typed in); the
   password field stays hidden until "Show" is ticked.
7. Lyrics: NetEase Cloud Music is asked only when Lyrica and LRCLIB have
   no timed lyrics. Eduka-Settings -> Eduka-Norra -> Features -> "Also
   NetEase Cloud Music ..." switches it off.
8. Languages: Eduka-Settings -> Language & Startup lists every language
   generated on the computer (locale -a) and Tetun. To offer a language,
   generate its locale in the ISO (Debian: the locales package, for
   example en_US.UTF-8, pt_PT.UTF-8, pt_BR.UTF-8, id_ID.UTF-8). "Languages
   on the login screen" chooses which of them the login screen offers
   (all when none is ticked); saving asks for the administrator password.
9. Installing the same version again (1.2.7 over an earlier 1.2.7):
     apt install --reinstall ./edukasaun-desktop-menu_1.2.7_all.deb
