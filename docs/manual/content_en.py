# User guide of Edukasaun Desktop Suite: English.
# Blocks: ('p', text) ('h3', text) ('ul'|'ol', [items]) ('tip'|'note'|'warn', text)
# ('img', name, caption[, 'half'|'third']) ('img2', [(name, caption), ...]) ('table', head, rows)
# [[Ctrl+Alt+T]] becomes keys, **text** bold.
HTML_LANG = 'en'
FILE_SUFFIX = 'English'
TITLE = 'Edukasaun Desktop Suite — User Guide'
SUBTITLE = 'Version {version} · Eduka-Desktop, Eduka-Panel, Eduka-Quick, Eduka-Norra and Eduka-Settings'
COVER_META = ('The desktop of **Edukasaun OS**, made for schools, on the LXQt session of Debian. '
              'Screenshots: English interface, theme Eduka-Pastel, 1366 × 768 screen. Version {version}, December 2026.')
FOOTER = 'Edukasaun Desktop Suite — User Guide (English)'
TOC_INTRO = 'Every part of the desktop: the start menu, the panel, the Action Center, the settings and Merkadu, Photo, Gallery, Xanara, Taca and the new features of 1.1.30, 1.2.1, 1.2.2, 1.2.3, 1.2.7, 1.2.8, 1.2.10 and 1.2.20.'
LABELS = {'contents': 'Contents', 'tip': 'Tip', 'note': 'Note', 'warn': 'Important'}

SECTIONS = [
('intro', 'Welcome to Edukasaun Desktop', [
    ('p', '**Edukasaun Desktop Suite** is the desktop of Edukasaun OS. It is designed for schools: pupils, teachers and school '
          'offices get a clear, friendly desktop that works on new laptops and on old computers alike. It runs in the **LXQt** '
          'session of Debian, so it stays light and fast; LXQt provides the session, the file manager (PCManFM-Qt), the terminal '
          'and many tools, and Eduka adds its own start menu, panel and settings.'),
    ('h3', 'The parts of the suite'),
    ('table', ['Part', 'What it does'], [
        ['**Eduka-Desktop**', 'The start menu: all programs in categories, a search box, favorites and system information.'],
        ['**Eduka-Panel**', 'The bar at the bottom: MENU button, taskbar, workspaces, status icons, notifications and the clock.'],
        ['**Action Center**', 'Opens from the clock: calendar and agenda, quick switches, volume, brightness and the session buttons.'],
        ['**Eduka-Quick**', 'A round, see-through quick launcher for the programs used most ([[Super+Q]]).'],
        ['**Eduka-Norra**', 'A small pill at the top of the screen with the time, the music, notifications in color, Wi-Fi and '
                            'more than 30 tabs ([[Super+Alt+N]]); called Eduka-Notch before 1.2.7.'],
        ['**Eduka-Settings**', 'The one place for every setting: look, panel, windows, network, Bluetooth, power, printers, display, sound, keyboard, mouse, users and more.'],
        ['**Merkadu**', 'The software center: finds, installs, updates and removes programs (since 1.2.20, with Photo, Gallery, '
                        'Xanara and Taca).'],
    ]),
    ('img', 'desktop', 'The desktop after logging in: desktop icons on the left, Eduka-Panel at the bottom.'),
    ('h3', 'What is new in 1.2.20'),
    ('ul', [
        '**Merkadu, the software center**: programs of Debian, Flathub and the Snap Store in one window, to find, install, '
        'update and remove; the new **Software** button of Eduka-Desktop opens it.',
        '**Photo, Gallery, Xanara and Taca**: a picture viewer and editor, a photo library, a PDF viewer and editor and an '
        'archive manager. From the first login they open pictures, PDF documents and archives (ZIP, 7z, tar …).',
        'These five programs come from **SDE**, the Selviana Desktop Environment. They ran on Debian testing only; now they '
        'are made for **Debian 13 (stable)**, the base of Edukasaun OS.',
        '**Merkadu updates the system** too: **Update the System…** shows every update of Debian and what it changes before '
        'it is installed.',
        '**Archives** is a new row of Eduka-Settings → Default Programs.',
        '**More sources for warnings and weather**: earthquakes also from **EMSC**, the European-Mediterranean Seismological '
        'Centre (one earthquake reported by several sources is shown once), and the weather from **MET Norway** when '
        'Open-Meteo does not answer.',
        '**A clean install on Debian 13** no longer brings the KDE Plasma desktop with the login screen, and **VLC** plays '
        'videos from the start.',
        '**The taskbar names every window right**: a message of the LXQt session was shown with the name of another program.',
    ]),
    ('h3', 'What is new in 1.2.10'),
    ('ul', [
        '**Eight favorites** (five before) in Eduka-Desktop, Eduka-Quick and on the dashboard of Eduka-Norra; a long name '
        'ends with "…".',
        '**Eduka-Norra**: the dashboard shows exactly the favorites of Eduka-Desktop, the **Apps** tab only the programs you '
        'choose for Eduka-Norra. The **time of other places** is on the dashboard: Dili at first, **+** adds a place and '
        '**−** removes one.',
        '**No Settings tab** in Eduka-Norra (the gear opens Eduka-Settings; **Control** stays), and **Weather** is on again '
        'from the start.',
        '**Education news** once a day: an inventor, a discovery, the climate, space, health or a day of the world, in '
        'English, Portuguese, Indonesian and Tetun, without internet (it can be switched off).',
        '**Warnings near and far**: small earthquakes and tsunami warnings count near this computer; the big earthquakes and '
        'disasters of the whole world come as news in blue.',
        '**The lyrics keep running on time**, also with players that answer late.',
        '**The display scale reaches every program** (also Firefox, Chromium and GTK programs), and the **window buttons** '
        '(minimize, maximize, close) are clear and grow with the scale.',
        '**Wi-Fi QR code**: the camera opens in a small window in the corner, and closing it never closes Eduka-Panel.',
        '**Categories without programs are hidden** until a program of them is installed, in any way.',
    ]),
    ('h3', 'What is new in 1.2.8'),
    ('ul', [
        '**Notifications in one place**: in Eduka-Panel while Eduka-Norra is off, in Eduka-Norra while it is on (the bell '
        'leaves the panel and the Notifications tab shows a red number). Update notices come as notifications too.',
        '**Wi-Fi with the camera in Eduka-Panel**: choose **Scan its QR code instead**, show the QR code of the Wi-Fi and the '
        'computer connects.',
        '**Clicks in Eduka-Norra work again**: Folders, files, links and programs open.',
        '**Translation by a translator**: Google Translate, Microsoft Bing Translator, DeepL or LibreTranslate of the school.',
        '**Choose your AI**: Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, a school server or Ollama; without '
        'a key the chat page of that AI opens in the web browser.',
        '**Only the important tabs at first** in Eduka-Norra; the battery is shown by Eduka-Panel only.',
        '**The calendar of the Action Center** marks holidays in red and remembrance days, like Eduka-Norra.',
        '**The clock of the panel shows the seconds.**',
        '**The login screen has no language menu**: choose your language in Eduka-Settings → Language & Startup.',
    ]),
    ('h3', 'What is new in 1.2.7'),
    ('ul', [
        '**Eduka-Notch is now Eduka-Norra**: the same pill at the top of the screen, with a new name; its settings and notes '
        'are kept.',
        '**Tabs in a new order**: Dashboard, Calendar, Apps, Folders, Notes, Wi-Fi & Bluetooth, Music & lyrics … Control and '
        'Settings. The important ones are on; the others can be switched on.',
        '**Apps and Folders**: your programs (also with "Add app to Eduka-Norra" in Eduka-Desktop and the file manager) and '
        'your folders, one click away.',
        '**Faith**: thirteen religions and beliefs to choose from (none at first), each with its calendar, the times of '
        'prayer, a verse of the day, prayers and reminders.',
        '**Notifications in the color of their program** (WhatsApp, Gmail, Telegram …) with their buttons, never twice.',
        '**The connection right now** (signal, speed, connected or limited) and **Wi-Fi with a QR code**: scan it, or show '
        'it to a phone.',
        '**Lyrics from NetEase Cloud Music** too; songs with titles in Asian scripts are found.',
        '**Every installed language** in Eduka-Settings, used at once.',
    ]),
    ('h3', 'What is new in 1.2.3'),
    ('ul', [
        '**A whole desktop after every login**: a display scale below 100 % is set back to 100 %. It cut off the start menu, '
        'the panel and the Action Center, also after logging out and choosing a language. For smaller letters use '
        'Eduka-Settings → Fonts.',
        '**Your folders**: Documents, Downloads, Music, Pictures, Videos, Templates and Public are in your home folder, and the '
        'file manager shows them in its side pane.',
        '**The calendar of Eduka-Notch is no longer black**: today is a round mark, holidays are red and days with events have a dot.',
        '**Moving weather and warnings in Eduka-Notch**, like in the Action Center; tabs fade in.',
        '**Flag and internet address** in Eduka-Notch: on the dashboard, on the Wi-Fi & Bluetooth page and in its menu.',
        '**The song runs inside Eduka-Notch**: the song, or the line of its lyrics, moves through the closed notch, and with '
        'nothing playing the news of the day run there.',
        '**Louder sound**: up to 150 % (200 % when chosen) everywhere the volume is set, and every program that plays sound has '
        'its own volume.',
        '**Lyrics on time**: each line of the lyrics comes when it is sung, also after a pause, and more songs are found.',
        '**Readable panel icons** with every icon theme, and the Edukasaun OS logo in fastfetch and neofetch.',
    ]),
    ('h3', 'What is new in 1.2.2'),
    ('ul', [
        '**Eduka-Panel can hide**: **Always show**, **Always hide** or **Smart hide** (Eduka-Settings → Eduka-Panel → Display '
        'mode). Hidden, programs use the whole screen; rest the pointer on the screen edge and the panel comes back.',
        '**Brightness works on LXQt**: the sliders and the brightness keys of a laptop change the screen at once and show the value.',
        '**Display scale at once**: a new size is used without logging out.',
        '**Smoother**: the panel answers a click at once and Eduka-Desktop opens quickly, also the first time.',
        '**This computer** on the first page of Eduka-Settings: model, processor, memory, storage, graphics, screen and battery, '
        'with **Copy details**.',
        '**Eduka-Notch**: follows the theme without dark boxes, can be see-through, stays behind the programs and comes forward at '
        'the top edge, shows the **flag** of the country, **greets** in the morning, at noon, in the afternoon and in the evening, '
        'and marks the **national holidays** in its calendar.',
        '**Music**: every music player can be chosen in Eduka-Notch, and the **lyrics follow the song**.',
        '**Warnings** for earthquakes, tsunamis, storms and heavy weather near the computer: in Eduka-Notch, or on the clock of the '
        'Action Center with a notification that stays.',
    ]),
    ('h3', 'What is new in 1.2.1'),
    ('ul', [
        '**Wi-Fi and sound work at once**: the drivers and firmware of Wi-Fi, sound, Bluetooth and graphics cards, PipeWire and '
        'NetworkManager come with Edukasaun Desktop Suite.',
        '**Sound**: the volume also works with PipeWire alone; when there is no sound, the sound popup says why and '
        '**Check my sound** finds the cause.',
        '**Wi-Fi**: a wrong or changed password can be typed again at once; when no network is listed, the reason is shown with '
        'a button that helps.',
        '**Slimmer popups** on Eduka-Panel, with **−** and **+** beside the volume and the brightness.',
        '**Display scale**: 85 % and 95 % too, and any size from 75 to 200 % with **Custom size**.',
        '**Two workspaces** to start with; right-click the numbers to add more.',
        '**Eduka-Notch starts switched off**: switch it on when it is needed with the **On/Off switch** at the top of each tab of '
        'Eduka-Settings → Eduka-Notch, or with its button in the Action Center.',
        '**Eduka-Quick** works from the first login and in the live system: press [[Super+Q]].',
        'The desktop shows **Home, Trash and Computer**; Network is no longer shown, and Computer and Trash open without the '
        'error "Operation not supported".',
        'The LXQt tools and the programs of a school computer (Firefox ESR, Thunderbird, LibreOffice, GIMP, Transmission, '
        'Audacious, GParted) come with it, and each can be uninstalled again.',
    ]),
    ('h3', 'What is new in 1.1.30'),
    ('ul', [
        '**Straight into the desktop**: Openbox, the window manager of Edukasaun Desktop Suite, comes with it, like the LXQt file manager '
        'and the SDDM login screen with the Edukasaun theme. After the login screen and on the live system the desktop starts at once; '
        'LXQt no longer asks "Welcome to LXQt – Please select your default Window Manager".',
    ]),
    ('h3', 'What is new in 1.1.29'),
    ('ul', [
        '**Eduka-Notch**: a small pill at the top of the screen with 25 modules: music and lyrics, calendar, to-dos, notes, timers, health, AI chat and translation, files from a phone and more.',
        'Around Eduka-Notch: the **Buddy**, **Snap Zones** for windows, a teleprompter and a color picker.',
        '**Projectors, TVs and second monitors**: when a cable is plugged in, choose Only this screen, Duplicate, Extend or Only the second screen.',
        'Wallpapers, login screen pictures, start menu logos and account pictures live in **/usr/share/EdukasaunOS**.',
        'Each learning program has one class level in the **Edukasaun** category.',
        'Smooth on computers with 2 GB of memory; transparency and effects from 4 GB.',
    ]),
    ('note', 'The pictures in this guide show the English interface. Eduka-Desktop is also translated into Tetun, Portuguese '
             'and Indonesian (Eduka-Settings → Language & Time).'),
]),
('login', 'Logging in and out', [
    ('p', 'At the login screen choose your account (or type your name), type your password and press [[Enter]]. Computers with a '
          'fingerprint reader can also accept a finger when this was switched on in Eduka-Settings → Users & Login → Fingerprint.'),
    ('p', 'Only the **Eduka-Desktop** session is offered at the login screen; it starts LXQt with Eduka-Panel and Eduka-Desktop. '
          'The first login of a new account sets up the wallpaper, the theme, the keyboard and the recommended display scale.'),
    ('img', 'login-screen', 'The login screen: sign in, the clock, your picture with the date, the session and the power '
                            'buttons; on the right the keyboard layout and accessibility.'),
    ('p', 'The login screen speaks the language of the computer. Your own language is chosen in Eduka-Settings → **Language & '
          'Startup** and is used from your next login (Eduka-Desktop, Eduka-Panel and Eduka-Norra change at once).'),
    ('h3', 'Your folders'),
    ('p', 'At every login your home folder gets the folders **Desktop**, **Documents**, **Downloads**, **Music**, **Pictures**, '
          '**Videos**, **Templates** and **Public** when one is missing. The file manager lists Documents, Downloads, Music, '
          'Pictures and Videos under **Bookmarks** in its side pane, and programs save into them (a browser into Downloads, '
          'a camera program into Pictures). A folder you moved elsewhere stays where you put it.'),
    ('img', 'file-manager-folders', 'The home folder with its folders; the bookmarks in the side pane of the file manager.'),
    ('h3', 'The leave screen'),
    ('p', 'Press [[Ctrl+Alt+Delete]], or use the buttons at the bottom of the Action Center, to open the leave screen. One click runs '
          'the action at once: **Lock** (your programs stay open and your password unlocks the screen), **Log Out**, **Sleep**, '
          '**Hibernate** (when the computer supports it), **Restart** or **Shut Down**. [[Esc]] closes the screen without doing anything.'),
    ('img', 'leave', 'The leave screen with the blurred desktop behind it.'),
    ('tip', 'Save your work before you log out, restart or shut down. [[Super+L]] locks the screen quickly when you leave the computer.'),
]),
('menu', 'Eduka-Desktop: the start menu', [
    ('p', 'Click **MENU** at the left end of the panel, or press the [[Super]] key (the key with the Windows logo), to open '
          'Eduka-Desktop. Click MENU again, press [[Super]] again or press [[Esc]] to close it. The menu also opens with one click '
          'while the Action Center or another popup of the panel is open.'),
    ('img', 'menu', 'Eduka-Desktop with the category All in the Grid view, eight favorites on the right and the Software button '
                    'at the bottom.'),
    ('h3', 'Categories'),
    ('p', 'The column on the left lists the categories. **Edukasaun** collects the programs for learning, science and games; '
          'the others follow the usual groups: Accessories, Graphics, Internet, Office, Programming, Sound & Video, System Tools, '
          'Universal Access and Preferences. **All** shows every program. A category without any program (for example '
          '**Edukasaun** or Programming on a new computer) is not shown; it comes as soon as a program of it is installed, '
          'also with apt, a .deb file or Flatpak, and goes again with its last program. In **Edukasaun** the '
          'programs are sorted by class level (see below).'),
    ('h3', 'Search'),
    ('p', 'Just start typing when the menu is open. The search covers every program, whatever category is chosen, and it '
          'understands names, descriptions and keywords. [[Enter]] starts the first result. The search also '
          'lists the matching **pages of Eduka-Settings**: type "sound", "mouse" or "workspace" and open the setting directly.'),
    ('img', 'menu-search', 'Searching for "sound": the matching pages of Eduka-Settings.'),
    ('h3', 'Class levels in the Edukasaun category'),
    ('p', 'The learning programs of **Edukasaun** are sorted by the levels of the school system of Timor-Leste (Lei de Bases '
          'da Educação, Lei n.º 14/2008). Every level has its own heading with the number of programs; a program that suits '
          'several levels is shown in each of them.'),
    ('table', ['Level', 'Classes'], [
        ['Pre-school', 'Pre-school education, ages 3 to 5'],
        ['1st cycle', 'Basic education, years 1 to 4'],
        ['2nd cycle', 'Basic education, years 5 and 6'],
        ['3rd cycle', 'Basic education, years 7 to 9'],
        ['Secondary', 'Secondary education, years 10 to 12'],
        ['Higher education', 'Higher education and teachers'],
        ['All ages', 'Dictionaries, puzzles and programs for everyone'],
    ]),
    ('img', 'menu-levels', 'The Edukasaun category with the class levels.'),
    ('p', 'The buttons above the programs (**All levels**, **Pre-school**, **1st cycle** …) show one level only. Programs that are '
          'installed later are sorted by themselves from their description. To change the level of a program, right-click it → '
          '**Class level** and tick the levels; **Automatic** gives the choice back to Eduka-Desktop.'),
    ('img', 'menu-class-level', 'Right-click → Class level.'),
    ('h3', 'Grid, List and favorites'),
    ('ul', [
        '**Grid** shows big tiles; **List** shows names with a short description (good for screen readers and small screens).',
        'The column **Favorites** on the right keeps up to eight programs you use most. Right-click a program → **Add to '
        'Favorites**. A long name ends with "…"; rest the pointer on it to read the whole name.',
        '**System Information** shows the version of Edukasaun OS and of the desktop.',
        'The buttons at the bottom open the File Manager, the Terminal (the programs chosen in Eduka-Settings → Default Programs), '
        '**Software** (Merkadu, to install programs; the button shows while Merkadu is installed), Eduka-Settings and About.',
        'On small screens (under 900 pixels wide) the menu uses a narrower layout and shows the favorites as a category.',
    ]),
    ('h3', 'The right-click menu of a program'),
    ('ul', [
        '**Open** starts the program; **Run with the dedicated graphics card** appears on laptops with two graphics cards.',
        '**Add to Favorites**, **Add to Desktop** (an icon on the desktop) and **Pin to Taskbar** (a button on the panel).',
        '**Add to Eduka-Quick** puts the program into the round quick launcher.',
        '**Open Containing Folder** shows where the program file is.',
        '**Class level** (programs of the Edukasaun category) chooses the school levels of the program.',
        '**Uninstall…** removes the program from the computer (see below).',
    ]),
    ('h3', 'Uninstalling a program'),
    ('p', 'Right-click a program → **Uninstall…**. Eduka-Desktop first checks what would be removed and shows it; **Uninstall** '
          'asks for an administrator password and removes the program. Your own files and settings stay. Flatpak and Snap programs '
          'are removed the same way; a launcher you made yourself is only taken out of the menu.'),
    ('img', 'uninstall', 'Uninstall: what will be removed is shown first.', 'half'),
    ('note', 'Parts of the system cannot be removed here: the desktop session, the window manager, the login screen, sound, '
             'network, drivers, the kernel and Edukasaun Desktop Suite itself. Removing a program such as the text editor or a '
             'media player never takes LXQt away, so another program can be used instead (Eduka-Settings → Default Programs).'),
]),
('software', 'Merkadu: installing and removing programs', [
    ('p', '**Merkadu** is the software center of Edukasaun OS. It finds, installs, updates and removes programs. Open it with '
          'the **Software** button at the bottom of Eduka-Desktop, from the category System Tools, or in Eduka-Settings: '
          'type "install" into **Find a setting**. Looking around needs no password; installing, updating and removing ask '
          'for an administrator password.'),
    ('table', ['Source', 'What it offers'], [
        ['**Debian**', 'The programs and packages of Debian 13. They are checked by Debian and updated with the system.'],
        ['**Flathub** (Flatpak)', 'Programs that Debian does not have and newer versions. Each one runs in a sandbox. Flathub '
                                  'is set up when Merkadu is installed.'],
        ['**Snap Store**', 'Snaps, after **Enable Snap Support** on the page **Sources** (off at first).'],
    ]),
    ('img', 'merkadu', 'Merkadu: the Home page with the highlights and the categories on the left.'),
    ('h3', 'Finding a program'),
    ('ul', [
        '**Home** shows highlights, new and updated programs, popular programs and the categories.',
        'The **categories** on the left (Accessories, Education, Games, Office, Science & Engineering …) list the programs of a '
        'subject.',
        '**Search apps** at the top (or [[Ctrl+F]]) searches every source at once. Small labels show where a program comes '
        'from: **Debian**, **Flatpak** or **Snap**.',
    ]),
    ('h3', 'Installing a program'),
    ('p', 'Click a program to open its page: what it does, pictures, version, size and license. When several sources have it, '
          '**Choose where to get it** lists them, for example the **Debian package** and the **Flatpak app**. Choose one and '
          'press **Install**. Merkadu asks for an administrator password and shows the progress; **Pause** and **Cancel** '
          'stop it. The new program appears in Eduka-Desktop at once, in its category.'),
    ('img', 'merkadu-app', 'The page of a program: the Debian package or the Flatpak app.'),
    ('tip', 'In a school the **Debian package** is usually the better choice: the download is smaller and it is updated with '
            'the system. Choose the Flatpak app when Debian does not have the program or when a newer version is needed.'),
    ('h3', 'Updates'),
    ('p', '**Updates** lists the updates of the programs from Flathub and the Snap Store, with **Update All**. Below them, '
          '**System Updates** counts the updates of Debian: **Update the System…** marks all of them and shows the review: '
          'what is updated, installed or removed, the size of the download and the disk space. **Apply Changes** installs '
          'them. Updates of the system often fix security problems, so install them regularly.'),
    ('img', 'merkadu-updates', 'Updates: the updates of the system with Update the System….'),
    ('h3', 'Installed programs and removing them'),
    ('ul', [
        '**Installed** lists the installed programs by category and by source.',
        '**Remove** on the page of a program removes it, after a question. Right-click a program in Eduka-Desktop → '
        '**Uninstall…** does the same from the start menu.',
        '**History** shows what was installed, updated and removed, day by day.',
    ]),
    ('h3', 'For teachers and administrators'),
    ('ul', [
        '**All Software** lists every package of Debian, also libraries, fonts and drivers, like Synaptic: mark packages for '
        'installation, update or removal, then **Review and Apply…**.',
        '**Sources** shows the state of Debian, Flathub and Snap: **Set Up Flathub** when Flathub is missing, **Enable Snap '
        'Support** for snaps.',
        '**Storage** shows the space that the programs of Flatpak and Snap use; **Clean Up** frees what is no longer needed.',
    ]),
    ('note', 'Merkadu never removes what the computer needs to start (the essential packages and the running kernel), and '
             'removing a program never removes your own files.'),
]),
('sde-apps', 'Photo, Gallery, Xanara and Taca', [
    ('p', 'Four programs of SDE, the Selviana Desktop Environment, come with Edukasaun Desktop Suite. From the first login a '
          'double-click on a picture opens **Photo**, on a PDF document **Xanara** and on an archive (ZIP, 7z, tar …) '
          '**Taca**. Eduka-Settings → Default Programs can choose other programs.'),
    ('img', 'sde-apps', 'Gallery, Photo, Xanara and Taca.'),
    ('table', ['Program', 'What it does', 'Category'], [
        ['**Photo**', 'Shows a picture with its details (size, camera, date) and the other pictures of the folder below it. '
                      'Edits: adjust the light and colors, filters, crop, draw, effects. Makes collages of many photos.',
         'Graphics'],
        ['**Gallery**', 'Shows the photos of the Pictures folder by month, with favorites, albums, places and screenshots. '
                        'Imports from a camera or phone, finds duplicate photos, prints and plays a slideshow.', 'Graphics'],
        ['**Xanara**', 'Reads and edits PDF documents: highlight and notes, edit text and pictures, pages, forms, fill and sign, '
                       'protect with a password, convert, compress and recognize the text of a scan.', 'Office'],
        ['**Taca**', 'Opens, creates and extracts archives: **Add**, **Extract To**, **Test**, **Find**, **Wizard** and '
                     '**Repair** (saves what can still be read from a damaged archive).', 'Accessories'],
    ]),
    ('tip', 'The four programs follow the theme of Eduka-Desktop: light or dark and the accent color (Eduka-Settings → '
            'Appearance); with the theme Eduka-Low they leave out animations and see-through effects, like Eduka-Desktop.'),
    ('note', 'The programs of SDE speak English for now; they have no other language yet.'),
]),
('panel', 'Eduka-Panel', [
    ('p', 'Eduka-Panel is the bar at the bottom of the screen. From left to right it shows the MENU button, the pinned '
          'programs, the open windows (the taskbar), the workspaces, the status icons and the clock.'),
    ('h3', 'Taskbar'),
    ('p', 'Every open window has a button. A click shows the window, a second click minimizes it. With several workspaces the '
          'taskbar shows the windows of the current workspace. Right-click a window button for more:'),
    ('ul', [
        '**Activate**, **Minimize**, **Maximize** or **Restore**, and **Close**.',
        '**Add to Favorites** and **Pin to Taskbar** (the program keeps its button when it is closed).',
        '**Force Close**: closes a program at once, also when it no longer answers (see chapter "Programs that stop answering").',
    ]),
    ('img', 'task-menu', 'The right-click menu of a window on the taskbar.', 'half'),
    ('h3', 'Workspaces'),
    ('p', 'The numbers **1 2** are the virtual workspaces (two to start with): separate desktops for different tasks, for example a lesson on '
          'workspace 1 and the browser on workspace 2. Click a number, scroll over the numbers, or press [[Ctrl+Super+Left]] and '
          '[[Ctrl+Super+Right]]. The number of workspaces is set in Eduka-Settings → Windows & Workspaces. Right-click the numbers to '
          '**add**, **rename** or **remove** a workspace.'),
    ('img', 'workspace-menu', 'Right-click the workspaces: add, rename or remove.', 'half'),
    ('h3', 'Status icons'),
    ('table', ['Icon', 'Click', 'Right-click or more'], [
        ['Removable drives', 'Lists USB sticks and cards; eject them safely.', 'Open the drive in the file manager.'],
        ['Network', 'Wi-Fi networks and cable connection; a password or the QR code of a Wi-Fi.', 'Eduka-Settings → Wi-Fi & Network.'],
        ['Bluetooth', 'Switch on or off, pair a device (only when the computer has Bluetooth).', 'Eduka-Settings → Bluetooth; Send Files (with Blueman).'],
        ['Sound', 'Volume with − and + (orange above 100 %), output device, the volume of each program that plays sound and the Clear sound switch; says why when there is no sound.', 'Scroll to change the volume.'],
        ['Battery', 'Charge, time left and power mode (laptops).', 'Eduka-Settings → Power & Battery.'],
        ['Notifications', 'The latest messages; Do Not Disturb. Hidden while Eduka-Norra shows the notifications.', 'Notification settings.'],
        ['Keyboard (US, PT …)', 'Switches the keyboard layout.', 'Keyboard settings.'],
        ['Clock', 'The time with the seconds; opens the Action Center.', 'Seconds on or off, clock style and settings.'],
    ]),
    ('img', 'sound-popup', 'The sound popup: the volume (orange above 100 %), output device, the programs that play sound, Clear sound and Sound Settings.', 'half'),
    ('tip', 'A small red **REC** button appears on the panel while the screen is being recorded; click it to stop.'),
    ('h3', 'Wi-Fi with a password or a QR code'),
    ('p', 'Click the network icon and then a Wi-Fi. A network with a password shows a password field: type it and press '
          '**Connect**, or click **Scan its QR code instead**. A small window with the picture of the camera opens in the '
          'bottom right corner, above the other windows; hold the QR code of the router, of a poster or of a phone that '
          'shares its Wi-Fi in front of it, and the computer connects at once. Eduka-Panel keeps running when the window '
          'closes. **Scan a Wi-Fi QR code…** at the '
          'bottom of the list does the same for any network. When the code is of another network than the one you clicked, '
          'Eduka-Panel asks first. (While Eduka-Norra shows Wi-Fi and Bluetooth, the network icon is in Eduka-Norra instead.)'),
    ('img2', [('panel-wifi-qr', 'The Wi-Fi of Eduka-Panel: the password, or the QR code with the camera. The clock shows '
                                'the seconds.'),
              ('wifi-qr-camera', 'The small camera window in the corner: it looks for the QR code by itself.')]),
    ('h3', 'Panel position and look'),
    ('p', 'Right-click an empty part of the panel to move it to another edge, to change its ends (oval, rounded or square) and to '
          'open the panel settings. Eduka-Panel keeps its place above maximized windows; only full-screen programs (videos, games, '
          'presentations) cover it.'),
    ('h3', 'Hiding the panel'),
    ('p', 'Eduka-Settings → Eduka-Panel → **Display mode** has three choices. **Always show** keeps the panel on the screen. '
          '**Always hide** gives the whole screen to the programs: rest the pointer on the edge of the screen where the panel '
          'lives and it slides back; it goes away again when the pointer leaves it. **Smart hide** shows the panel while no window '
          'covers its place and hides it when a window does.'),
    ('img', 'settings-panel-mode', 'Eduka-Settings → Eduka-Panel: Position and Display mode.'),
]),
('action-center', 'The Action Center', [
    ('p', 'Click the clock on the panel (or press [[Super+A]]) to open the Action Center. Click the clock again, press [[Esc]] or '
          'click outside to close it.'),
    ('img', 'action-center', 'The Action Center.', 'half'),
    ('ul', [
        '**Clock card**: the time, a greeting and the date, with the weather of today. Click it for the world globe and the time '
        'zones; right-click it for the clock style (digital, analog, with seconds …).',
        '**Sync time** (top left): sets the clock and the time zone from the internet.',
        '**Tiles**: Network, Bluetooth, Airplane mode, Display (projector modes), Do Not Disturb and Settings. Right-click a tile '
        'to open its settings.',
        '**Music and video**: while a program plays, previous, play/pause and next appear at the top.',
        '**Calendar and agenda**: choose a day and press **+ Agenda** to write a note or a reminder with a time. National '
        'holidays are red and remembrance days marked, as in Eduka-Norra; the agenda names the holiday of the day and the next one.',
        '**Volume and brightness** sliders with **−** and **+**; the arrow next to the volume chooses the output device.',
        '**Lock, Log Out, Restart, Shut Down** at the bottom.',
        '**Warnings**: an earthquake, tsunami, cyclone, flood, volcano or heavy weather near the computer shows on the clock card '
        'with a pulsing animation, its source and its time; click it to mark it as read. With Eduka-Norra off, a notification '
        'stays until it is read and the clock on the panel blinks.',
        'The grip at the top makes the Action Center smaller or bigger; the arrow at the top right switches the compact mode.',
        'Everything fits without a scroll bar; on small screens the cards move closer. Notifications and update notices are '
        'behind the bell of the panel, or in Eduka-Norra while it is on; the Action Center shows none.',
    ]),
]),
('quick', 'Eduka-Quick', [
    ('p', 'Press [[Super+Q]] to open Eduka-Quick where the mouse pointer is. It shows the programs you use most in a circle. '
          'Point at a slice and click, or press the number shown on it ([[1]] to [[9]]). Only a click on a slice (or [[Enter]] or a '
          'number) starts a program: [[Esc]], [[Super+Q]] again or a click outside or on the center closes Eduka-Quick without '
          'starting anything.'),
    ('img', 'quick', 'Eduka-Quick, the round quick launcher.', 'half'),
    ('ul', [
        'The **Edukasaun** slice holds every learning program; with many programs it shows one group per class level.',
        'Hold the mouse button on the clear center and drag to move Eduka-Quick; it opens there next time.',
        'Right-click a program in Eduka-Desktop → **Add to Eduka-Quick** to add it.',
        'Eduka-Settings → Eduka-Quick chooses the number of slices (4 to 12), the look and the programs.',
    ]),
    ('img', 'quick-edukasaun', 'The Edukasaun slice of Eduka-Quick: every learning program.', 'third'),
]),
('notch', 'Eduka-Norra', [
    ('p', '**Eduka-Norra** (Notch Overlay for Responsive Regions & Activities; called Eduka-Notch before 1.2.7) is the small '
          'pill in the middle of the top edge of the screen. Closed, it shows the time on the left and the date (or the weather) '
          'on the right, a small wave while music plays, the song (or the line of its lyrics) running through the middle and the '
          'countdown of a running timer. With nothing playing, the news of the day run there in turn: a warning, new '
          'notifications, the next event, to-do and holiday, the weather and a greeting. The volume and microphone keys show in '
          'it for a moment.'),
    ('img', 'notch-closed', 'Eduka-Norra closed: the song running inside the pill (top) and, with nothing playing, the weather '
                            'among the news of the day (bottom).'),
    ('p', 'Eduka-Norra stays **behind the programs**: a program that is opened, or a big window, covers it. Rest the pointer at '
          'the top edge above it and it comes forward; a notification also brings it to the front for a moment. '
          'Eduka-Settings → Eduka-Norra → **Programs** keeps it always in front instead. It follows the theme of Eduka-Desktop and '
          'can be **see-through** (Look → See-through).'),
    ('img', 'settings-notch-look', 'Eduka-Settings → Eduka-Norra → Look: See-through, animations, the flag and the internet address.'),
    ('p', 'Rest the pointer on the pill, click it or press [[Super+Alt+N]] to open it. The tabs at the top are the modules; a '
          'click on a tab shows it, and when there are more tabs than room, the arrows at both ends move the row. The pin keeps '
          'the notch open, the gear opens its settings, [[Esc]] or a click elsewhere closes it. A double right-click tucks it '
          'away as a thin handle; a click brings it back. It steps aside while a video or a presentation fills the screen.'),
    ('img', 'notch-open', 'Eduka-Norra open with the Dashboard: the moving weather behind the clock (a night with the moon), '
                          'the next holiday, the times of other places with + and −, the flag, quick switches and the eight '
                          'favorites of Eduka-Desktop.'),
    ('p', 'Behind the clock of the **Dashboard** the weather of today moves as in the Action Center: a sun with turning rays, '
          'the moon and stars at night, clouds, rain, snow, fog or lightning. At the bottom of the clock are the temperature '
          'and, on the left, the **flag** of the country (Eduka-Settings → Eduka-Norra → Look → **The internet address beside '
          'the flag** adds the internet address of the connection). Below the date are the **times of other places**: Dili '
          'at first; **+** adds a place from a list (type a part of its name; the list shows its time and the difference to '
          'here), **−** removes one (choose which), three at most. They take two lines; with three places the last line shows '
          'the other two in turn. **Favorites** are the favorites of Eduka-Desktop, up to eight, two in a row: **+** adds one '
          'and a right click removes it, in Eduka-Desktop at the same time.'),
    ('h3', 'The tabs'),
    ('p', 'The tabs come in this order: **Dashboard**, **Calendar**, **Apps**, **Folders**, **Notes**, **Pomodoro & timer**, '
          '**Shelf & drop**, **Wi-Fi & Bluetooth**, **Music & lyrics** and **Faith**, then the tabs of information, AI and more, '
          'and at the end **Control**, which opens Eduka-Settings (the gear at the right end opens the settings of '
          'Eduka-Norra; the Settings tab of earlier versions did the same and is gone). Only the important tabs are on from '
          'the start: Dashboard, Calendar, Apps, Folders, Notes, Wi-Fi & Bluetooth, Music & lyrics, Notifications, Weather '
          'and Control. Switch on the others in Eduka-Settings → Eduka-Norra → **Modules** when they are needed.'),
    ('img', 'settings-notch-modules', 'Eduka-Settings → Eduka-Norra → Modules: the tabs that are on from the start (Weather '
                                      'is further down, under Information).'),
    ('table', ['Group', 'Tabs'], [
        ['Main', '**Dashboard**, **Calendar** (the agenda of the Action Center and school calendars), **Apps**, **Folders**, '
                 '**Notes** with flashcards, **Pomodoro & timer** (class timer, Pomodoro, stopwatch), **Shelf & drop** (drop '
                 'files on the notch; zip, smaller photos, videos and PDFs), **Wi-Fi & Bluetooth**, **Music & lyrics**, '
                 '**Notifications** and **Control**.'],
        ['Faith', '**Faith**: the religions chosen in Eduka-Settings (none at first).'],
        ['Information', '**System** (processor, memory, disk, network), **Weather** (the next hours or seven days), **World '
                        'clock** with a meeting planner, **Currency**, **Day progress** with the bedtime.'],
        ['AI & code', '**Translation** (Google Translate, Microsoft Bing Translator, DeepL or LibreTranslate), **AI chat** '
                      '(Claude, ChatGPT, Gemini, Microsoft Copilot, DeepSeek, Grok, a server of the OpenAI API or Ollama), '
                      '**AI usage**, **Claude Code**, **GitHub**.'],
        ['More', '**Bookmarks**, **Health** (water, breaks, rest for the eyes, breathing), **Receive from a phone**, '
                 '**Edukasaun** (the learning programs by class level), **To-do**, **Teleprompter**, **Radio**, **Buddy**, '
                 '**Screen time**, **When the PC is left**, **Text from the screen**.'],
    ]),
    ('img', 'notch-modules', 'Some tabs: Calendar, World clock (a sun or a moon: day or night there), Notes, Day progress, '
                             'System and Translation.'),
    ('tip', 'To-dos understand everyday words in English, Tetun, Portuguese and Indonesian: "Maths homework tomorrow 2pm", '
            '"aban tuku 10", "besok jam 2 siang" or "Read every day". In Notes, lines like "question :: answer" become flashcards. '
            'Each note is a file of its own in the folder .config/eduka-norra/notes of your home folder.'),
    ('h3', 'Apps and Folders'),
    ('p', '**Apps** shows only the programs you choose for Eduka-Norra (the favorites of Eduka-Desktop are on the '
          'Dashboard). **Add an app** chooses one from a list; in Eduka-Desktop right-click a program, and in the file manager '
          'right-click a program file (.desktop): **Add app to Eduka-Norra**. A click starts the program; a right click opens '
          'it or removes it from Eduka-Norra. **Folders** opens the home folder, Desktop, Documents, Downloads, Pictures, Music, Videos, '
          'the Trash and the USB drives that are plugged in, each with one click, in your file manager.'),
    ('img2', [('notch-apps', 'Apps: the programs chosen for Eduka-Norra; + Add an app adds one.'),
              ('notch-folders', 'Folders: the folders of the account and the Trash.')]),
    ('h3', 'Notifications in color'),
    ('p', 'While Eduka-Norra is on with its **Notifications** tab, every notification shows in it, below the pill, and never in '
          'the corner of the screen; the bell leaves Eduka-Panel and the Notifications tab shows the unread ones with a red '
          'number. Each has the color of its program as a stripe with a soft glow: WhatsApp green, Gmail red, Telegram '
          'blue, Slack aubergine, Discord violet, Signal and Outlook blue, the calendar orange, a religion its own color and '
          'the system light gray. The buttons of a message (**Reply**, **Mark as read** …) are there too. A click opens the '
          'program or the list of notifications; all of them stay in the Notifications tab. Switch Eduka-Norra (or its '
          'Notifications tab) off and the notifications are in Eduka-Panel again. Eduka-Settings → Eduka-Norra → '
          '**Notifications and keys** sets how long they stay and switches the colors off.'),
    ('img', 'notch-notifications', 'Three notifications in Eduka-Norra: WhatsApp with its buttons, Gmail and Telegram.', 'half'),
    ('h3', 'Wi-Fi, the connection and QR codes'),
    ('p', 'The **Wi-Fi & Bluetooth** tab starts with the country, the town, the internet address and the address of this '
          'computer in the school network; the copy button puts the address on the clipboard. Below them is the connection '
          'right now: the signal in dBm and as bars (−50 is very good, −70 fair, below −80 slow), the speed of the download and '
          'the upload, and whether the computer is **connected**, **limited** (a network without the internet) or **offline**. '
          'While Eduka-Norra shows Wi-Fi and Bluetooth, Eduka-Panel leaves out its own two icons; Eduka-Settings → Eduka-Norra '
          '→ Notifications and keys → **Wi-Fi and Bluetooth also in Eduka-Panel** keeps them there.'),
    ('img', 'notch-network', 'Wi-Fi & Bluetooth: the flag, the addresses, the signal and the speed, the networks and Bluetooth.'),
    ('p', 'The camera button opens the same small camera window in the corner and scans the **QR code of a Wi-Fi** (on a '
          'router, a poster or a phone that shares its Wi-Fi); a '
          'picture of a code can be opened too, and **Type it in…** takes the name, the security (WPA/WPA2, WPA3, WEP or open) '
          'and the password by hand, also for a hidden network. Before connecting you choose whether the network is '
          'remembered. The QR button shows the code of the Wi-Fi this computer uses, so a phone joins by pointing its camera at '
          'it. The same buttons are in Eduka-Settings → Network & Bluetooth → **Connection**.'),
    ('img', 'wifi-qr', 'Share this Wi-Fi with a phone: the QR code of the network.', 'half'),
    ('h3', 'Weather, music, lyrics, greetings and holidays'),
    ('p', '**Weather** (on from the start) shows the next hours (the sky, the temperature and the chance of rain) or, with '
          '**Days**, up to seven '
          'days; at night a clear sky shows the moon. The **World clock** shows a sun or a moon for each place: day or night '
          'there.'),
    ('img', 'notch-weather', 'Weather: the next hours with the chance of rain.'),
    ('p', '**Music & lyrics** shows the song of any music player (VLC, Rhythmbox, Audacious, Spotify, Firefox or Chromium with '
          'YouTube …); with two players a list chooses the one the buttons control, and without a player the installed ones can be '
          'started from here. With **Synced lyrics** on (Eduka-Settings → Eduka-Norra → Features), the lines follow the song; '
          '**−0.5 s** and **+0.5 s** move them when a video starts with an intro. The lyrics come from a Lyrica server of the '
          'school (its address in Features), from LRCLIB or, when these have none, from **NetEase Cloud Music**, which knows '
          'many songs of Asia (Features can switch it off). Each line comes when it is sung, also after a pause or a jump in '
          'the song and with players that answer late or do not tell where they are in the song; during a short pause the '
          'line before stays. Without internet, or when a server does not answer, the lyrics are asked for again a little '
          'later.'),
    ('img', 'notch-music', 'Music & lyrics: the player, the song and the line that is sung.'),
    ('p', 'In the morning, at noon, in the afternoon and in the evening Eduka-Norra **greets** with the date and the weather, in '
          'the language of Eduka-Desktop. Its **calendar** marks the national holidays of the country in red (Timor-Leste is '
          'built in, other countries come from the internet) and counts down to the next one. Today is a round mark, the day '
          'you click gets a ring and days with an event have a dot; the calendar follows the look and the see-through of '
          'Eduka-Norra.'),
    ('img', 'notch-calendar', 'The calendar of Eduka-Norra with the holidays of Timor-Leste.'),
    ('p', '**Warnings** for earthquakes, tsunamis, storms and heavy weather near the computer show in Eduka-Norra, with their '
          'source and time (switch them in Eduka-Settings → Clock & Weather). The notification of a warning has waves around '
          'its picture; until it is read, the edge of the closed notch pulses red or orange with a **!**, and the dashboard '
          'shows the warning behind the clock. A click on it marks it read.'),
    ('img', 'notch-alert', 'The notification of a warning in Eduka-Norra: an earthquake 60 km away.', 'half'),
    ('img', 'notch-dashboard-alert', 'The warning behind the clock of the dashboard until it is read.'),
    ('p', 'Small earthquakes count only **near this computer** (what people can feel here) and tsunami warnings only for '
          'this region. Earthquakes of magnitude 7 or more and the biggest disasters of the **whole world** (red alerts of '
          'GDACS: cyclones, floods, volcanoes, wildfires, tsunamis) come as **news**: "In the world: …", in a calm blue with an '
          '**i** instead of a red or orange **!**, once per event, quiet with Do Not Disturb and over a full screen program. '
          'Eduka-Settings → Eduka-Panel → Clock & Weather → **Also big earthquakes and disasters in the whole world (as '
          'news)** switches the world news off; the warnings near this place stay.'),
    ('img', 'notch-world', 'World news in Eduka-Norra: a big earthquake far away, in blue with an i.', 'half'),
    ('img', 'settings-clock', 'Eduka-Settings → Eduka-Panel → Clock & Weather: the weather, the warnings and the world news.'),
    ('note', 'Where the data comes from: the weather from **Open-Meteo** and, when it does not answer, from **MET Norway**; '
             'earthquakes from **BMKG**, **USGS** and **EMSC** (an earthquake that several of them report is shown once); '
             'tsunamis and other disasters from **GDACS**.'),
    ('h3', 'Education news'),
    ('p', 'Once a day, a few minutes after the start and from 7 o\'clock, Eduka-Norra tells about an **inventor**, a '
          '**discovery** or an **invention**, the **climate**, **space**, **health**, **education** or a **day of the world** '
          'of UNESCO and the United Nations: in a notification of three lines and all day in the running text of the closed '
          'notch. The news are written into Eduka in English, Portuguese, Indonesian and Tetun, so no internet is needed and '
          'nothing is sent, and every computer of a class shows the same on the same day. It waits while a program fills the '
          'screen or Do Not Disturb is on. A click looks the subject up on Wikipedia in the language of the desktop '
          '(Portuguese for Tetun). Eduka-Settings → Eduka-Norra → Features → **Day, country and warnings** → **Education news '
          'once a day** switches it off.'),
    ('img', 'notch-edu', 'Education news: on this day in 1815 Ada Lovelace was born.', 'half'),
    ('h3', 'Faith'),
    ('p', 'Eduka-Norra shows no religion at first. In Eduka-Settings → Eduka-Norra → **Religion**, tick one or several: '
          'Catholic, Protestant, Islam, Hindu, Buddhist, Jewish, Sikh, Bahá\'í, Jain, Shinto, Taoism, local customs (Adat) or '
          'non-religious. The **Faith** tab then has a button for each, in its own color, with three parts:'),
    ('ul', [
        '**The calendar and the worship of the day**: the date in its calendar (Hijri, Hebrew, the Chinese lunar calendar, the '
        'season of the church year, the Saka year and Pawukon of Bali …), the next holy day and the times of the day: the five '
        'prayers with Imsak and the direction of the qibla, the Angelus and Mass, Puja Trisandhya, Shabbat and more. Days that '
        'follow the sighting of the moon are marked with ≈: they can differ by a day from the date that is announced.',
        '**Verse of the day** and **Prayers**: from translations that are free to use, or in the original language; with the '
        'internet also in the language of the desktop, from open services (this can be switched off).',
        '**Holy days**: the coming feasts and days of fasting, with the days left.',
    ]),
    ('img2', [('notch-faith', 'Islam: the Hijri date, the times of prayer, the qibla and Al-Fatiha.'),
              ('notch-faith-days', 'Catholic: Advent, the Angelus and the coming feasts.')]),
    ('p', 'The **Religion** tab of Eduka-Settings also chooses the way of reckoning the times of prayer (Kemenag, the method of '
          'Indonesia, or eight others), the Asr school and a correction of the Hijri date, the reminders some minutes before and '
          'at the time (with the chime or your own call to prayer), the time of your own service, days of your own and the '
          'iCalendar address of your parish, mosque or temple. Everything is computed on the computer, also without internet.'),
    ('img', 'settings-notch-faith', 'Eduka-Settings → Eduka-Norra → Religion with Catholic and Islam chosen.'),
    ('h3', 'AI and code'),
    ('p', '**Translation** sends the text to a translator, not to an AI: choose **Google Translate**, **Microsoft Bing '
          'Translator**, **DeepL** or **LibreTranslate** (a server of the school) at the top of the tab and the language on the '
          'right; [[Ctrl+Enter]] translates. **In the browser** opens the page of the translator with the text, and **Copy** '
          'takes the translation. Google Translate knows Tetun; DeepL needs a key of the school.'),
    ('img', 'notch-translate', 'Translation with Google Translate: English into Tetun.'),
    ('p', '**AI chat** answers with the AI chosen at the bottom of the tab: **Claude**, **ChatGPT**, **Gemini**, **Microsoft '
          'Copilot**, **DeepSeek**, **Grok**, a **server** of the school that speaks the OpenAI API, or **Ollama** (without '
          'internet). Without a key of the school the button says **In the browser**: the question opens in the chat page of '
          'that AI in the web browser (sign in there) and is also put on the clipboard. Microsoft Copilot always opens there. '
          'With a key, the answers come into Eduka-Norra.'),
    ('img', 'notch-ai', 'AI chat: the list of AIs; without a key the question opens in the web browser.'),
    ('p', '**AI usage** shows how much Claude Code '
          'and Codex were used in the last hours, today and this week, read from their own files on this computer. **Claude '
          'Code** shows its questions, its requests for permission and finished work as notifications after **Connect Claude '
          'Code** in that tab. **GitHub** lists the pull requests that wait for your review (with a read-only token).'),
    ('h3', 'Files from a phone'),
    ('p', 'In **Receive from a phone** press **Receive**: a QR code and an address appear. A phone in the same Wi-Fi opens it, '
          'chooses photos, videos or files (or types a text) and sends them; they arrive on the shelf and in Downloads → '
          'Eduka-Norra. The address holds a secret word, only phones in the school network are answered, and receiving stops '
          'by itself after 15 minutes without use.'),
    ('h3', 'The Buddy and Snap Zones'),
    ('p', 'The **Buddy** is a small cat, dog or owl beside the notch: its eyes follow the pointer, it bobs to the music and '
          'dozes when the computer is left alone. Drag it anywhere; a double-click opens Eduka-Norra, a right-click hides it. '
          'With **Snap Zones** on, drag a window by its title to the notch: halves, thirds, quarters and the whole screen '
          'appear; drop the window on one and it takes that place.'),
    ('img', 'notch-snap', 'Snap Zones: a window dragged to the notch goes to the right half.'),
    ('h3', 'Eduka-Norra in the Action Center and in Eduka-Settings'),
    ('p', 'The small button next to the time-sync button at the top of the Action Center shows or hides Eduka-Norra; a '
          'right-click on it opens its settings. **Eduka-Settings → Eduka-Norra** has five tabs: **Eduka-Norra** (on or off, '
          'style, place, size, opening and hiding, the closed notch, notifications, a backup), **Modules** (switch on what you '
          'need), **Features** (lyrics, radio, calendars, reminders, education news, world clock, currency, timers, health, '
          'Away, AI chat, '
          'Translation, files from a phone, weather), **Religion** and **Buddy & more** (Buddy, Snap Zones and the Dock).'),
    ('img2', [('action-center-notch', 'The Eduka-Norra button of the Action Center.'), ('settings-notch', 'Eduka-Settings → Eduka-Norra.')]),
    ('img', 'settings-notch-translate', 'Eduka-Settings → Eduka-Norra → Features → Translation: keys of the school (only '
                                        'DeepL needs one) and the LibreTranslate server.'),
    ('note', 'The style "The theme of Eduka-Desktop" follows the theme of the desktop (light, dark, Liquid Glass, Transparan). '
             'Eduka-Norra starts switched off; the On/Off switch at the top of each tab of Eduka-Settings → Eduka-Norra turns it '
             'on. The idea comes from Poni by Alim AJ (poni.web.id).'),
    ('warn', 'Translation and the AI chat send only what is typed there, to the translator or the AI you chose. Keys of the '
             'school (Features → AI chat and Translation) are kept in files only your account can read.'),
]),
('notifications', 'Notifications', [
    ('p', 'Programs show short messages at the bottom right, above the clock. They disappear by themselves after a few seconds; '
          'the bell icon on the panel keeps the latest ones. Click it to read them again or to clear them. While Eduka-Norra '
          'is on, every message shows there instead, in the color of its program, and the bell leaves the panel (see '
          'Eduka-Norra); switch Eduka-Norra off and the messages are in the panel again.'),
    ('p', 'When Eduka Update System finds updates, a notification says how many there are; **Open** starts Eduka Update '
          'System. It comes once for each new number of updates.'),
    ('img', 'recording-saved', 'A notification: the screen recording was saved.', 'half'),
    ('p', '**Do Not Disturb** (in the Action Center and the notification list) keeps messages silent; only urgent ones still '
          'appear. Eduka-Settings → Eduka-Panel → Notifications sets how long messages stay and whether they are kept.'),
]),
('settings', 'Eduka-Settings', [
    ('p', 'Eduka-Settings is the one place for every setting of Edukasaun Desktop Suite. Open it from the menu (the **Settings** '
          'button), with [[Super+I]], or by right-clicking a tile of the Action Center or a status icon of the panel. The first page, '
          '**All Settings**, shows every setting as a tile with a short description; **Find a setting** at the top of the side bar '
          'searches all of them. The side bar has four groups; pages about the same subject share one entry with tabs at the top.'),
    ('img', 'settings-overview', 'All Settings, the first page of Eduka-Settings.'),
    ('p', 'At the top of **All Settings**, **This computer** shows the maker and model, the processor, the memory, the storage, '
          'the graphics, the screen, the battery and the system. **Copy details** copies them, for a teacher, a repair shop or a '
          'forum. A page scrolls with the mouse wheel without changing a choice box or slider on the way; click a control first to '
          'change it with the wheel.'),
    ('p', 'Most changes are used at once. **Apply** ([[Ctrl+S]]) applies everything and keeps the window open; **Save & Close** '
          'applies and closes. Settings for the whole computer (other accounts, login screen, Parental Control, fingerprints) '
          'ask for an administrator password. **Reset Eduka-Desktop to the defaults…** (Performance & Maintenance → '
          'Maintenance) restores the Edukasaun defaults of Eduka-Desktop and Eduka-Panel; favorites, pinned programs and the login '
          'screen are kept.'),
    ('table', ['Group', 'Pages'], [
        ['PERSONALIZE', 'Appearance (Theme, Fonts, Effects) · Wallpaper & Desktop (Wallpaper, Desktop Icons)'],
        ['EDUKA DESKTOP', 'Eduka-Desktop · Eduka-Quick · Eduka-Panel (Panel, Clock & Weather, Notifications) · Windows & Workspaces '
                          '(Windows, Workspaces & Corners, Screenshots & Recording)'],
        ['NETWORK & DEVICES', 'Network & Bluetooth (Wi-Fi & Network, Bluetooth) · Display & Power (Display, Power & Battery) · '
                              'Sound (Sound, Clear Sound, Quality & Fixes) · Keyboard (Keyboard, Shortcuts) · Mouse & Touch '
                              '(Mouse, Touchpad, Touch Screen) · Printers'],
        ['SYSTEM', 'Users & Login (Users, Login Screen, Fingerprint) · Language & Time · Default Programs · Accessibility · '
                   'Parental Control (Parental Control, Privacy) · Performance & Maintenance'],
    ]),
    ('p', 'At the end of All Settings, **Advanced tools** lists the tools of LXQt and Debian that are installed (startup programs, '
          'input method, network connections, Bluetooth manager, printer setup, disks, firewall, software sources). They are not '
          'needed for daily work and are hidden from the menu.'),
]),
('network', 'Network, Bluetooth, power, printers and default programs', [
    ('p', 'These pages of Eduka-Settings replace the separate tools of LXQt and GNOME, so every setting is in one place.'),
    ('h3', 'Wi-Fi & Network'),
    ('ul', [
        'The top line shows the connection, its address, the Wi-Fi switch and **Airplane mode**.',
        '**Wi-Fi networks**: choose a network and press **Connect**; a network with a lock asks for its password once. '
        '**Search again** looks for networks; **Hidden network…** connects to a network that does not show its name.',
        'A wrong or changed password is asked again. When no network is listed, the page says why (no Wi-Fi adapter, no driver '
        'or firmware, switched off, not used by NetworkManager) and offers a button where it helps: **Switch Wi-Fi on**, '
        '**Use this adapter** or **Drivers…**. The network popup of Eduka-Panel does the same.',
        '**Saved networks**: connect automatically or not, **Address…** for a fixed address (for example for a school server) and '
        '**Forget**. Changing a saved network may ask for an administrator password.',
        '**More options (VPN, proxy)…** opens the network connections tool when it is installed.',
    ]),
    ('img', 'settings-network', 'Network & Bluetooth → Wi-Fi & Network.'),
    ('h3', 'Connection'),
    ('p', 'The **Connection** tab shows the connection right now: connected to the internet, connected without the internet '
          '(limited) or offline, the network and its signal in dBm and bars (−50 is very good, −70 fair, below −80 slow), and '
          'the speed of the download and the upload. **Wi-Fi with a QR code**: **Scan a code** with the camera (or open a '
          'picture of a code), **Type it in…** by hand, or **Show the code of this Wi-Fi** so that a phone can join. You choose '
          'whether a scanned network is remembered. Scanning needs the package zbar-tools; typing it in works without it.'),
    ('img', 'settings-connection', 'Network & Bluetooth → Connection: the signal, the speed and Wi-Fi with a QR code.'),
    ('h3', 'Bluetooth'),
    ('p', 'Switch Bluetooth on, put the device in pairing mode (see its manual), press **Search for devices**, choose it and press '
          '**Connect**. Headphones, speakers, mice, keyboards and phones are listed as connected, paired or found; **Remove** forgets '
          'a device. Devices that show a code to type in need the Bluetooth Manager (Blueman).'),
    ('img', 'settings-bluetooth', 'Network & Bluetooth → Bluetooth.'),
    ('h3', 'Power & Battery'),
    ('ul', [
        'On laptops: the charge, the time left or until full, and the battery health.',
        '**Power mode**: Power saver (longer battery life), Balanced or Performance (when power-profiles-daemon is installed).',
        '**When the computer is not used**: turn off the screen, lock, sleep or shut down after some minutes, plugged in and on '
        'battery; not while a video or presentation fills the screen.',
        '**Closing the lid** (laptops), the **power button** and an **almost empty battery**: what the computer does then.',
    ]),
    ('img', 'settings-power', 'Display & Power → Power & Battery (a desktop computer without battery).'),
    ('h3', 'Printers'),
    ('p', 'Most network and USB printers appear by themselves. Choose a printer to make it the default, print a test page or '
          'cancel its print jobs. **Add a printer…** opens the printer setup (or the CUPS page in the web browser).'),
    ('img', 'settings-printers', 'Printers.'),
    ('h3', 'Default Programs'),
    ('p', 'Choose which program opens web pages, email, folders, text files, pictures, videos, music, PDF documents and '
          'archives (ZIP, 7z, tar …), and which terminal opens with [[Ctrl+Alt+T]]. Any installed program can be chosen, so '
          'the programs that come with LXQt can be removed or replaced freely; when a chosen program is uninstalled, the next '
          'one that can open the file is used. On a new account Photo opens pictures, Xanara PDF documents and Taca archives, '
          'unless another program was chosen before.'),
    ('img', 'settings-apps', 'System → Default Programs.'),
]),
('look', 'Appearance, wallpaper and fonts', [
    ('p', '**Appearance → Theme** chooses one of seven themes. Each theme styles the Qt and LXQt programs, the dialog boxes, the '
          'menus and the window borders; GTK programs use their standard light or dark look.'),
    ('table', ['Theme', 'For'], [
        ['**Eduka-Pastel** (default)', 'The soft blue of the Edukasaun OS logo; light and friendly for school.'],
        ['Eduka-Default-Theme', 'A calm, clear look with colored highlights.'],
        ['**Eduka-Low-Theme**', 'Very old or slow computers: no transparency, no effects, the least memory.'],
        ['Liquid Glass', 'Milky glass with light rims (needs a compositor and 4 GB of memory).'],
        ['Edukasaun-Dark', 'A dark theme for the evening or bright rooms with projectors.'],
        ['Eduka-Transparan', 'See-through panels and menus.'],
        ['Eduka-MultiColor', 'A different color for every category, tile and panel button.'],
    ]),
    ('img', 'settings-appearance', 'Appearance → Theme.'),
    ('ul', [
        '**Accent color**: the color of buttons, switches and highlights.',
        '**Frosted glass**: a blur behind Eduka-Panel, Eduka-Desktop and their popups (needs 3D graphics; it is off in VirtualBox).',
        '**Blurred desktop behind the leave screen**: works on every computer.',
        '**Fonts**: the fonts of the desktop, documents and window titles, their size and smoothing.',
        '**Effects**: animations and the compositor (Automatic is right for most computers).',
        '**Wallpaper & Desktop**: pictures from /usr/share/background/Edukasaun or your own, a slideshow, and which icons the desktop shows.',
    ]),
    ('note', 'The pictures of the system are in /usr/share/EdukasaunOS: Backgrounds (wallpapers), SDDM Wallpaper (the login '
             'screen), Eduka-Menu (the start button and logos) and Avatar (account pictures). Eduka-Settings shows each folder on '
             'its page.'),
]),
('desktop-panel', 'Eduka-Desktop, Eduka-Quick and Eduka-Panel settings', [
    ('p', '**Eduka-Desktop**: the size of the menu, Grid or List, the categories shown, tile colors and accessibility helpers.'),
    ('img', 'settings-desktop', 'Eduka-Settings → Eduka-Desktop.'),
    ('p', '**Eduka-Panel → Panel**: the height and position of the panel, the label of the MENU button, the pinned programs and the taskbar. '
          '**Clock**: digital or analog clock, seconds, the date and the weather. **Notifications**: how long messages stay, Do Not Disturb and the history.'),
    ('img', 'settings-panel', 'Eduka-Settings → Eduka-Panel → Panel.'),
]),
('windows', 'Windows, workspaces and screen capture', [
    ('p', '**Windows & Workspaces** has three tabs.'),
    ('h3', 'Windows'),
    ('ul', [
        '**Focus**: "Click a window to work in it" (like Windows), or "the window under the pointer gets the keyboard" (focus '
        'follows the mouse; the window is not raised).',
        '**Middle-click paste**: select text, then click the middle mouse button (or tap with three fingers) to paste it.',
        '**Clipboard history**: [[Super+V]] lists the texts you copied. It is kept in memory only, never on the disk; passwords '
        'copied from a password manager are not kept.',
        '**Programs that do not answer**: offer to force close a program that has not answered for 1, 2 or 5 minutes.',
        '**Window manager**: Openbox (recommended, the lightest), xfwm4 (with its own compositor), KWin, Marco or Compiz (3D '
        'effects, installed separately). '
        'The choice is used from the next login.',
    ]),
    ('img', 'settings-windows', 'Windows & Workspaces → Windows.'),
    ('img', 'clipboard', 'The clipboard history ([[Super+V]]): click a text to copy it again.', 'half'),
    ('h3', 'Workspaces & Corners'),
    ('p', 'Choose the number of workspaces (1 to 8), whether the panel shows them and whether the taskbar shows only the windows of '
          'the current workspace. **Hot corners**: push the pointer into a corner of the screen to open Eduka-Desktop, show the '
          'desktop, open the Action Center or Eduka-Quick, change the workspace, show notifications or lock the screen. '
          'Nothing happens while a mouse button is held. Hot corners work in the X11 session.'),
    ('img', 'settings-workspaces', 'Windows & Workspaces → Workspaces & Corners.'),
    ('h3', 'Screenshots & Recording'),
    ('ul', [
        '[[Print]]: the whole screen · [[Alt+Print]]: the active window · [[Super+Shift+S]]: a part of the screen · '
        '[[Super+Print]]: saved at once in Pictures/Screenshots.',
        '[[Super+Alt+R]] starts a **screen recording** and stops it again; the red REC button on the panel stops it too.',
        'The sound of the computer and, when wanted, the microphone are recorded. The videos are MP4 files in '
        'Videos/Screen recordings; they play on every computer and phone.',
        '"Smoothness" (15, 25 or 30 pictures a second) and "Size" (small file to best picture) fit old and new computers.',
    ]),
    ('img', 'recording', 'While recording: the red REC button with the time on Eduka-Panel.'),
    ('img', 'settings-capture', 'Windows & Workspaces → Screenshots & Recording.'),
]),
('hang', 'Programs that stop answering', [
    ('p', 'Sometimes a program freezes: its window stays but it no longer reacts. Eduka-Panel notices it. When a program has not '
          'answered for two minutes (the time can be changed), a small window asks what to do:'),
    ('img', 'hang-dialog', 'A program is not answering: Wait or Force Close.', 'half'),
    ('ul', [
        '**Wait**: the program gets more time; many programs answer again after a long task.',
        '**Force Close**: the program is closed at once. Work that was not saved in that program is lost.',
    ]),
    ('p', 'You can also close a frozen program yourself: press [[Ctrl+Alt+Esc]] for the active window, or right-click its button '
          'on the taskbar → **Force Close**. Eduka asks first. Programs that keep the desktop running (the panel, the window '
          'manager, the desktop icons) are never closed.'),
    ('img', 'force-close', 'Force close after [[Ctrl+Alt+Esc]].', 'half'),
]),
('display', 'Display and graphics', [
    ('p', 'The **Display** page shows what kind of computer Eduka-Desktop found (laptop, desktop computer, tablet or virtual '
          'machine) and the size of the screen.'),
    ('ul', [
        '**Scale**: 100, 110, 125, 150, 175 or 200 %, or **Custom size** in steps of 5 % with the slider, **−** and **+** '
        '(or the mouse wheel once the slider was clicked): makes text, icons, panels and windows bigger together. '
        'The recommended scale is marked. A new scale is used at once: Eduka-Panel, Eduka-Desktop, the desktop icons, the '
        'title bars and buttons of the windows and Eduka-Settings start again in it; programs that are open keep their size '
        'until they are started again, and after logging out every program follows, also Firefox, Chromium and GTK '
        'programs. Smaller than '
        '100 % is not offered, because it cut windows off; for smaller letters use **Fonts → Text scaling factor**.',
        '**Screens, projectors and TVs**: see below.',
        '**Graphics**: the graphics cards and their drivers, with advice when a driver or its firmware is missing. On laptops with '
        'two cards, games and programs that ask for it start on the dedicated card; any program can be started there from its '
        'right-click menu in Eduka-Desktop.',
    ]),
    ('img', 'settings-display-scale', 'Display → Scale: 100 to 200 %; a click on a size uses it at once.'),
    ('img', 'window-buttons', 'The title bar of a window at 100 % (top) and at 150 % (bottom): the minimize, maximize and '
                              'close buttons grow with the scale.'),
    ('h3', 'Projectors, TVs and second monitors'),
    ('p', 'When a projector, TV or second monitor is plugged in, Eduka-Panel asks what to show: **Only this screen**, '
          '**Duplicate** (the same picture on both screens, for lessons), **Extend** (one large desktop over both screens) or '
          '**Only the second screen**. Click a choice or press its number. [[Super+P]] and the **Display** tile of the Action '
          'Center open the same choice at any time; the choice is remembered for that screen.'),
    ('img', 'screen-chooser', 'A second screen was connected: what should be shown?'),
    ('p', 'A new picture is kept only when you press **Keep** within 15 seconds, so a screen that cannot show it never stays dark. '
          'When the cable is unplugged, the desktop comes back to the computer\'s own screen.'),
    ('p', '**Eduka-Settings → Display** shows the screens connected with a cable: **Detect screens**, the four choices, where '
          'the second screen stands, and for each screen the resolution, the refresh rate, turning and the main screen (the '
          'screen of Eduka-Panel). For the sound of a TV or projector, choose its HDMI output in **Sound**.'),
    ('img', 'settings-display', 'Eduka-Settings → Display with a laptop and a projector.'),
]),
('sound', 'Sound', [
    ('p', 'Sound problems are common on Linux computers, so Eduka-Settings has a complete **Sound** page with three tabs. It works '
          'with PipeWire and with PulseAudio.'),
    ('h3', 'Sound'),
    ('ul', [
        '**Speakers and headphones**: choose the output (built-in speakers, headphones, HDMI for a projector or TV, Bluetooth, USB) '
        'and its connector; set the volume; **Test left**, **Test both** and **Test right** play a short sound on each side.',
        '**Highest volume**: Normal (100 %), up to 125 %, up to 150 % (the default, as in pavucontrol) or up to 200 %. Above '
        '100 % the computer makes the sound louder itself: the mark on the slider is 100 % and the part above it is orange. The '
        'panel, the Action Center, Eduka-Norra and the volume keys go as high.',
        '**Programs**: every program that plays sound now, with its own volume (a quiet video can be louder than the rest), '
        'mute and the speakers it plays on.',
        '**Microphone**: the input device, its connector and its level.',
        '**Sound card**: the profile of each card. A profile with HDMI sends the sound to a projector; for Bluetooth headphones '
        '"High Fidelity Playback (A2DP)" sounds best, "Headset" is for calls with the microphone.',
    ]),
    ('img', 'settings-sound', 'Sound: the speakers, the highest volume and the volume of each program.'),
    ('h3', 'Clear Sound'),
    ('p', '**EasyEffects** improves the sound of every program. It is a separate program: press **Install EasyEffects…** once, '
          'then choose a sound. For speakers and headphones: Off, **Clear voice** (lessons, videos and calls), Music, Even volume, '
          'Laptop speakers, Loudness, Headphones and Bass (the last four are presets by JackHack96). For the microphone: '
          '**Clear microphone** (less background noise for online classes and recordings). The switch "Clear sound" in the sound '
          'popup of the panel turns it on or off quickly.'),
    ('img', 'settings-clear-sound', 'Clear Sound with EasyEffects.'),
    ('h3', 'Quality & Fixes'),
    ('ul', [
        '**Play music at its own rate** (44.1 or 48 kHz) instead of converting it.',
        '**Keep the sound card awake**: no cut-off first second and no pop; projectors keep their sound.',
        '**Bigger sound buffer**: no crackling on older or busy computers (a little delay).',
        '**Best converting quality** (uses more processor time).',
        '**Apply and restart the sound** uses the choices; **Reset sound settings** removes them again.',
        '**Check my sound** looks for the usual problems (muted, very low volume, no device, Bluetooth in phone mode, missing '
        'firmware) and offers a one-click fix for each.',
    ]),
    ('img', 'settings-sound-quality', 'Quality & Fixes with the result of "Check my sound".'),
    ('tip', 'No sound from the projector? Choose the HDMI output on the Sound tab, or the HDMI profile of the card, and press '
            '"Test both".'),
]),
('keyboard', 'Keyboard and shortcuts', [
    ('p', '**Keyboard**: the layouts (for example US, Portuguese, Indonesian), the key that switches between them, key repeat and '
          'Num Lock ("Automatic" switches it on for desktop computers and off for laptops). The panel shows the current layout.'),
    ('img', 'settings-keyboard', 'Keyboard.'),
    ('p', '**Shortcuts** lists every shortcut of LXQt and Eduka together. Untick a line to free its key. A key that LXQt, you or the '
          'window manager already use is never given a second job.'),
    ('table', ['Keys', 'What they do'], [
        ['[[Super]]', 'Open or close Eduka-Desktop'],
        ['[[Super+Q]]', 'Eduka-Quick'],
        ['[[Super+S]]', 'Search programs and files'],
        ['[[Super+R]] or [[Alt+F2]]', 'Run a command'],
        ['[[Super+V]]', 'Clipboard history'],
        ['[[Super+E]]', 'File manager'],
        ['[[Super+I]]', 'Eduka-Settings'],
        ['[[Super+A]]', 'Action Center'],
        ['[[Super+N]]', 'Notifications'],
        ['[[Super+D]]', 'Show the desktop (again: the windows come back)'],
        ['[[Super+M]] / [[Super+Shift+M]]', 'Minimize all windows / bring them back'],
        ['[[Super+Up]] / [[Super+Down]]', 'Maximize / restore the window'],
        ['[[Super+Left]] / [[Super+Right]]', 'Window on the left / right half of the screen'],
        ['[[Super+Shift+Left]] / [[Super+Shift+Right]]', 'Window to the screen on the left / right'],
        ['[[Ctrl+Super+Left]] / [[Ctrl+Super+Right]]', 'Previous / next workspace'],
        ['[[Alt+Tab]]', 'Switch between windows'],
        ['[[Alt+F4]]', 'Close the window'],
        ['[[Ctrl+Alt+Esc]]', 'Force close the program of the active window'],
        ['[[Ctrl+Shift+Esc]]', 'Task manager'],
        ['[[Ctrl+Alt+T]]', 'Terminal'],
        ['[[Super+L]]', 'Lock the screen'],
        ['[[Ctrl+Alt+Delete]]', 'Leave screen: lock, log out, sleep, restart, shut down'],
        ['[[Print]] / [[Alt+Print]]', 'Screenshot of the screen / of the window'],
        ['[[Super+Shift+S]]', 'Screenshot of an area'],
        ['[[Super+Print]]', 'Screenshot saved at once'],
        ['[[Super+Alt+R]]', 'Start or stop a screen recording'],
        ['[[Super+P]]', 'Screens and projector'],
        ['[[Super+.]]', 'Emoji and symbols'],
        ['[[Super+Space]]', 'Next keyboard layout'],
        ['[[Super+U]]', 'Accessibility settings'],
        ['[[Ctrl+Super+Enter]]', 'Screen reader on or off'],
        ['[[Ctrl+Super+O]]', 'On-screen keyboard on or off'],
        ['[[Super+=]]', 'Magnifier'],
    ]),
    ('img', 'settings-shortcuts', 'Keyboard → Shortcuts.'),
]),
('mouse', 'Mouse, touchpad, touch screen and pen', [
    ('ul', [
        '**Mouse**: pointer speed, left-handed buttons, double-click speed and the scroll wheel.',
        '**Touchpad**: on or off, tap to click (one finger left, two fingers right), natural scrolling, turn off while typing, '
        '**tap and drag** (tap, put the finger down again and move it) and **drag lock** (lifting the finger does not drop what '
        'you drag; tap to drop). Settings made without a touchpad are kept for when one is found.',
        '**Touch Screen**: the screen the touch belongs to, rotation, smooth finger scrolling, gestures with three and four fingers '
        'and the on-screen keyboard.',
        '**Pen tablet** (Touch Screen tab): with a projector or a second monitor the pen draws on one screen, so circles stay round.',
    ]),
    ('img', 'settings-touchpad', 'Mouse & Touch → Touchpad with tap and drag.'),
    ('img', 'settings-touchscreen', 'Mouse & Touch → Touch Screen and pen tablet.'),
]),
('system', 'Users, language, accessibility and Parental Control', [
    ('h3', 'Users'),
    ('p', 'Add and remove accounts, change names, passwords and pictures, and choose who is an administrator. Make one account '
          'per teacher (Administrator) and per pupil or class (Standard). Keep at least two administrator accounts at school.'),
    ('img', 'settings-users', 'Users.'),
    ('h3', 'Language & Time'),
    ('p', '**Language & Startup**: the language of Eduka-Desktop and of the other programs and the programs that start after '
          'login. The list holds every language installed on the computer, each in its own name (Tetun too, once its Debian '
          'language package is installed). Eduka-Desktop, Eduka-Panel and Eduka-Norra change at once; Eduka-Settings then '
          'offers to log out, so that the other programs follow too. The login screen has no language menu: it speaks the '
          'language of the computer. **Date & Time**: the time zone, network time and the clock.'),
    ('img', 'settings-language', 'Language & Startup: the language of your account.'),
    ('h3', 'Accessibility'),
    ('ul', [
        '**Vision**: strong contrast, large text, a bigger mouse pointer, less movement, the magnifier and the on-screen keyboard.',
        '**Hearing**: network, sound and alert status as text on Eduka-Panel, and mono sound (both ears and both speakers play everything).',
        '**Screen Reader**: Orca reads the screen aloud; choose and try the voice.',
    ]),
    ('img', 'settings-accessibility', 'Accessibility → Vision.'),
    ('h3', 'Parental Control and Privacy'),
    ('p', 'Parental Control sets a time limit for this computer and the time allowed, with recommendations by age (small children, '
          'primary school, teenagers, a computer lesson, homework). Eduka-Panel shows a friendly reminder to rest the eyes and move, '
          'also without a time limit, and a message before the computer shuts down. Changes need an administrator password. '
          '**Privacy** clears the recent files, thumbnails and the trash.'),
    ('img', 'settings-parental', 'Parental Control.'),
    ('h3', 'Login Screen and Fingerprint'),
    ('p', 'Users & Login → **Login Screen**: the look of the SDDM login screen and automatic login (always asks for an '
          'administrator password). **Fingerprint**: add a finger, then switch on "Use the fingerprint".'),
]),
('maintenance', 'Performance, maintenance, drivers and firmware', [
    ('ul', [
        '**Rebuild application list**: after installing or removing programs.',
        '**Reload Eduka-Desktop** and **Restart Eduka-Panel**: when the menu or the panel looks wrong or stops answering.',
        '**Repair LXQt theme and session**: when LXQt asks for a window manager or the theme looks wrong; the old settings are kept as a backup.',
        '**Drivers and firmware**: lists Wi-Fi, network, sound, graphics and Bluetooth devices that have no driver yet, with the '
        'firmware package to install ("Install the missing firmware…"). Restart the computer afterwards.',
        '**Reset Eduka-Desktop to the defaults…**: theme, transparency, size, layout and the menu button go back to the '
        'Edukasaun defaults; favorites, pinned programs and the login screen are kept.',
    ]),
    ('img', 'settings-maintenance', 'Performance & Maintenance → Maintenance.'),
    ('h3', 'Performance'),
    ('p', 'Edukasaun Desktop Suite runs on computers from 2010 to today. **Performance** shows what this computer can carry: '
          'with less than 4 GB of memory, one CPU thread or no graphics driver it is **Light** — the desktop stays opaque and calm, '
          'without compositor and animations, and runs smoothly with 2 GB. From 4 GB with a graphics driver it is **Full**: '
          'transparency, glass and effects are allowed. "Automatic" is right for most computers; a school can choose Light or '
          'Full by hand.'),
    ('ul', [
        'The memory in use and the programs that use the most memory (**Close program**).',
        '**Memory saver** and a warning before the memory is full.',
        '**zram** (compressed memory) and **earlyoom** keep computers with 2 to 4 GB of memory smooth.',
    ]),
    ('img', 'settings-memory', 'Performance & Maintenance → Performance.'),
]),
('old-pc', 'Old computers, Wayland and Compiz', [
    ('h3', 'Old and slow computers'),
    ('ul', [
        'Performance shows **Light** by itself on computers with less than 4 GB of memory: no compositor, no transparency, no animations.',
        'Choose **Eduka-Low-Theme** (Appearance → Theme): flat and fully opaque.',
        'Keep **Openbox**, the window manager of Edukasaun Desktop Suite (Windows & Workspaces → Windows), and the compositor on Automatic.',
        'Switch on zram and earlyoom (Performance & Maintenance → Performance); leave Clear Sound off on computers with 2 GB of memory.',
        'Record the screen with "15 pictures a second" and "Small file".',
    ]),
    ('h3', 'Wayland'),
    ('p', 'The usual session at school is X11. The LXQt Wayland session is for tests: Eduka-Desktop and Eduka-Panel run there '
          'through XWayland, and Eduka-Settings also writes the touchpad, mouse, keyboard, focus, middle-click and workspace '
          'settings into the Wayland compositor (labwc or KWin). Hot corners and Force Close work in X11 only.'),
    ('h3', 'Compiz'),
    ('p', 'Compiz adds 3D effects (wobbly windows, the cube, [[Super+W]] shows all windows side by side). It is installed '
          'separately ("Install Compiz (3D effects)…" on the Windows page) and needs real 3D graphics. If Compiz cannot start, '
          'xfwm4 or Openbox takes over by itself, so the windows always keep their borders.'),
]),
('help', 'Problems and help', [
    ('table', ['Problem', 'What to do'], [
        ['No sound', 'Click the speaker on the panel: it says why there is no sound. Sound → choose the right output and press "Test both"; Quality & Fixes → "Check my sound".'],
        ['Crackling sound', 'Quality & Fixes → "Bigger sound buffer" and "Keep the sound card awake", then "Apply and restart the sound".'],
        ['No sound on the projector', 'Choose the HDMI output or the HDMI profile of the card.'],
        ['Wi-Fi does not work', 'Click the network icon and the network, then type the password. No network listed: the popup says why and offers a button (Switch Wi-Fi on, Use this adapter, Drivers…); Maintenance → Drivers and firmware names the firmware to install, then restart.'],
        ['A program hangs', 'Wait, or [[Ctrl+Alt+Esc]] → Force Close.'],
        ['Remove a program', 'Right-click it in Eduka-Desktop → Uninstall…'],
        ['The menu or the panel looks wrong', 'Maintenance → Reload Eduka-Desktop / Restart Eduka-Panel.'],
        ['Everything is too small or too big', 'Display → Scale (used at once); smaller letters: Fonts → Text scaling factor.'],
        ['The menu, the panel or the Action Center is cut off after logging in', 'Update Edukasaun Desktop Suite to 1.2.3: a scale below 100 % is set back to 100 % (log out and in once).'],
        ['The sound is too quiet', 'Eduka-Settings → Sound → Highest volume: up to 150 % or 200 %, then raise the volume past the mark; for one quiet program, its own volume under Programs.'],
        ['Documents, Music or Pictures is missing', 'Log out and in: the folders of your account are made again at every login.'],
        ['The computer is slow', 'Performance: Light, Eduka-Low-Theme, zram and earlyoom (chapter "Old computers").'],
        ['Forgot the password', 'An administrator changes it in Users; with fingerprint login a new password can be set after logging in with the finger.'],
    ]),
    ('p', 'About Edukasaun Desktop Suite (menu → About, or Maintenance → About Edukasaun Desktop Suite) shows the version, what '
          'is new, the thanks to the people and organizations that supported Edukasaun OS — WAWATA BIEN, Lda, Puru Timor, Likisahost '
          'and the Fundasaun Desenvolvimento Software Livre (FDSL) — and the credits of the projects it uses. A click on a name '
          'opens its page. Website: www.edukasaunos.tl.'),
    ('img2', [('about', 'About Edukasaun Desktop Suite.'), ('about-thanks', 'Thank you and credits.')]),
]),
]
