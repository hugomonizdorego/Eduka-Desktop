Edukasaun Desktop Suite 1.2.8

All included components use the same version number:
- Eduka-Desktop 1.2.8
- Eduka-Panel 1.2.8
- Eduka-Menu 1.2.8
- Eduka-Settings 1.2.8
- Eduka-Quick 1.2.8
- Eduka-Norra 1.2.8
(Debian package version 1.2.8)

The full list of changes is in /usr/share/edukasaun-desktop/doc/HISTORY.txt;
the most important ones:

- Notifications in one place: in Eduka-Panel while Eduka-Norra is off; in
  Eduka-Norra while it is on (the bell leaves the panel, the Notifications
  tab shows a red number). Update notices are notifications too; the
  Action Center shows none.
- Eduka-Panel Wi-Fi: type the password or "Scan its QR code instead": the
  camera reads the code and the computer connects at once.
- Eduka-Norra opens folders, files, links and programs again (a click on
  Home only closed it).
- Translation by a translator chosen in the tab: Google Translate,
  Microsoft Bing Translator, DeepL or LibreTranslate of the school.
- The AI chat: Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok,
  a school server or Ollama; without a key the question opens in the chat
  page of that AI in the web browser.
- Eduka-Norra starts with only the important tabs on; no battery in
  Eduka-Norra (Eduka-Panel shows it).
- The calendar of the Action Center marks holidays and remembrance days
  like Eduka-Norra.
- The clock of Eduka-Panel shows the seconds.
- The login screen has no language menu; Tetun comes with its official
  Debian language package (Eduka keeps its Tetun translation).

Recommended settings and configuration (in addition to 1.2.7)
-------------------------------------------------------------
1. Packages for the ISO, Debian 13 with LXQt:
     apt install ./edukasaun-desktop-menu_1.2.8_all.deb
   Everything of 1.2.7 stays the same; 1.2.8 adds qtxdg-tools to the
   recommended packages. On LXQt, xdg-open of Debian 13 (xdg-utils) opens
   nothing without qtxdg-mat from qtxdg-tools; Eduka finds the programs
   itself, but other programs (Firefox downloads, PCManFM-Qt "Open with",
   links in mail) still use xdg-open. zbar-tools (recommended since 1.2.7)
   is needed to scan Wi-Fi QR codes with the camera.
2. Notifications: nothing to set. While Eduka-Norra is off they show in
   Eduka-Panel; while Eduka-Norra is on with its Notifications tab (on by
   default) they show only in Eduka-Norra and the bell of the panel is
   hidden. Switching the Notifications tab off gives them back to the
   panel. Eduka Update System writes its panel-status.json (version 1,
   state "available", count) as before; Eduka-Panel turns a new count
   into one notification with an "Open" button.
3. Eduka-Norra tabs: on from the start are Dashboard, Calendar, Apps,
   Folders, Notes, Wi-Fi & Bluetooth, Music & lyrics, Notifications,
   Control and Settings; every other tab is off until it is switched on
   in Eduka-Settings -> Eduka-Norra -> Modules. A choice saved with 1.2.7
   or before gets these once (it was switched on for everybody in 1.2.7);
   what is ticked afterwards stays. The address beside the flag is off.
4. Translation (tab off by default): the translator is chosen in the tab.
   Google Translate and Microsoft Bing Translator work without a key over
   the internet. Keys of the school are optional for Google (Cloud
   Translation API) and Microsoft (Azure Translator, written as
   "key:region"), needed for DeepL (a key ending in ":fx" uses the free
   plan); LibreTranslate needs the address of a server of the school
   (for example http://server:5000) and, when the server asks, its key.
   Eduka-Settings -> Eduka-Norra -> Features -> Translation; the keys are
   kept in ~/.config/eduka-norra/keys, readable only by the account.
   Eduka asks only Google Translate, which knows Tetun, for a translation
   into Tetun; the other translators say so and offer Google Translate.
5. AI chat (tab off by default): Eduka-Settings -> Eduka-Norra ->
   Features -> AI chat, or the list in the tab. Without a key, Claude,
   ChatGPT, Gemini, DeepSeek and Grok open their own chat page in the web
   browser with the question (it is also put in the clipboard; the person
   signs in there); Microsoft Copilot always does, it has no key for
   programs. With a key of the school the answers come into Eduka-Norra:
   Claude (console.anthropic.com), ChatGPT (platform.openai.com), Gemini
   (aistudio.google.com), DeepSeek (platform.deepseek.com, model
   deepseek-chat) and Grok (console.x.ai, model grok-4). Ollama or a
   server that speaks the OpenAI API need no internet.
6. Eduka-Panel clock: the seconds are on (also once for saved settings);
   right-click on the clock or Eduka-Settings -> Eduka-Panel switches them
   off.
7. Login screen: no language menu. The login screen speaks the language
   of the system (the installer or /etc/default/locale); each account
   chooses its language in Eduka-Settings -> Language & Startup. The
   greeter needs only QML_XHR_ALLOW_FILE_READ (for the fingerprint flag);
   /etc/sddm.conf.d/10-edukasaun.conf no longer allows it to write files.
8. Tetun: the ISO no longer needs anything of Eduka for Tetun. When the
   official Debian Tetun language package (a tet locale) is installed and
   generated, Eduka-Settings -> Language & Startup offers it like any
   other language, and Eduka-Desktop, Eduka-Panel and Eduka-Norra use
   their own Tetun translation in it.
9. Installing the same version again (1.2.8 over an earlier 1.2.8):
     apt install --reinstall ./edukasaun-desktop-menu_1.2.8_all.deb
