Edukasaun Desktop Suite 1.2.2

All included components use the same version number:
- Eduka-Desktop 1.2.2
- Eduka-Panel 1.2.2
- Eduka-Menu 1.2.2
- Eduka-Settings 1.2.2
- Eduka-Quick 1.2.2
- Eduka-Notch 1.2.2
(Debian package version 1.2.2)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Eduka-Panel: Always show, Always hide or Smart hide (Eduka-Settings ->
  Eduka-Panel -> Display mode). Hidden, the panel gives the whole screen to
  the programs and comes back when the pointer rests on its screen edge.
- Screen brightness works on LXQt: the sliders and the brightness keys
  (also Shift+Ctrl+F6 and F7) set it through systemd-logind, without a
  password, and show the value.
- Display scale: a new size is used at once, without logging out.
- Smoother: Eduka-Panel no longer starts window tools every second, and
  Eduka-Desktop opens quickly also the first time after login.
- Eduka-Settings starts with the details of this computer (model,
  processor, memory, storage, graphics, screen, battery) and "Copy
  details"; scrolling a page no longer changes a setting by mistake.
- Eduka-Notch: no black boxes under the pointer, follows the theme, can be
  see-through, stays behind the programs and comes forward at the top
  edge, shows the flag of the country, greets in the morning, at noon, in
  the afternoon and in the evening, and marks the national holidays.
- Music: every MPRIS player can be chosen, installed players can be
  started, and the lyrics follow the song (Lyrica or LRCLIB).
- Warnings for this place: earthquakes, tsunamis, cyclones, floods,
  volcanoes and heavy weather, in Eduka-Notch or, with Eduka-Notch off, on
  the clock of the Action Center with a notification that stays.
- Action Center: the weather animation starts as soon as there is internet.

Recommended settings and configuration (in addition to 1.2.1)
-------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.2.2_all.deb
   Everything of 1.2.1 stays the same; 1.2.2 adds libxcb1 to the
   dependencies (it is part of every X11 system). fonts-noto-color-emoji
   (recommended) draws the flag of Eduka-Notch; without it the country code
   is shown.
2. Eduka-Panel: Eduka-Settings -> Eduka-Panel -> Display mode. Always show
   is the default. Always hide and Smart hide reserve no screen space; the
   panel comes back at its screen edge (bottom, top, left or right).
3. Brightness: nothing has to be set. Laptops use the backlight through
   systemd-logind (the user needs no "video" group and no password);
   monitors, projectors and virtual machines are dimmed in software, never
   below 30 %. The brightness keys and Shift+Ctrl+F6 / F7 work in every
   session of Eduka-Desktop.
4. Display scale: Eduka-Settings -> Display -> Scale. A click on a size
   uses it at once: Eduka-Panel, Eduka-Desktop, the desktop icons and
   Eduka-Settings start again in the new size; programs that are open keep
   their size until they are started again (or log out and in).
5. Eduka-Notch (off until it is switched on):
   - Eduka-Settings -> Eduka-Notch -> Look: style, see-through (30-100 %),
     the flag of the country.
   - Opening and hiding -> Programs: behind the programs (default; the
     pointer at the top edge brings it forward) or always in front.
   - Features -> Music: synced lyrics (off by default; they use the
     internet), and an optional Lyrica server address for a school that
     runs one (github.com/Wilooper/Lyrica, MIT License). Without an address
     a Lyrica server on the computer itself (port 9999 or 7860) is used
     when it runs, otherwise LRCLIB.
   - Features -> Day, country and warnings: the greetings, the national
     holidays and their country (empty = the country of the internet
     connection, or of the time zone without internet; Timor-Leste is
     built in, other countries come from Nager.Date once a month).
6. Warnings: Eduka-Settings -> Clock & Weather -> "Earthquake, tsunami,
   storm and heavy weather warnings" (on by default). Every five minutes,
   when online, Eduka-Panel asks USGS, BMKG (Indonesia and Timor-Leste),
   GDACS and Open-Meteo; only the position of the computer is sent (to
   Open-Meteo). The place comes from GeoJS (the internet address) or the
   time zone. Only recent events near the computer or in its country count.
7. Weather of the Action Center: Eduka-Settings -> Clock & Weather ->
   "Weather on the clock card" (on by default).
