#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The pages of Eduka-Settings and their search words.

Eduka-Settings → All Settings shows these tiles, and the search box of
Eduka-Desktop finds the same pages ("sound", "mouse", "workspace" ...), so a
setting is one search away. Only the standard library is used, so the menu
loads it quickly.
"""
import re

# The pages of Eduka-Settings (1.1.28): the same groups as its side bar, one
# entry per page or tab, each with a short description, then the tools of
# LXQt and Debian ('@...', shown only when installed, opened by the first
# of their commands). (key, title, icon, search words, description)
SETTINGS_SECTIONS = [
    ('Personalize', [
        ('appearance', 'Theme', 'preferences-desktop-theme', 'theme style dark light colors accent icons cursor pointer',
         'Colors, light or dark, icons and the mouse pointer'),
        ('fonts', 'Fonts', 'preferences-desktop-font', 'fonts letters text size scaling hinting',
         'Letters of menus, windows and documents'),
        ('effects', 'Effects', 'applications-graphics', 'effects animation compositor transparency glass',
         'Animations and see-through glass'),
        ('wallpaper', 'Wallpaper', 'preferences-desktop-wallpaper', 'wallpaper picture background slideshow',
         'The picture behind the windows'),
        ('desktopicons', 'Desktop Icons', 'user-desktop', 'desktop icons home trash computer',
         'Icons on the desktop'),
    ]),
    ('Eduka Desktop', [
        ('desktop', 'Eduka-Desktop', 'start-here', 'menu start applications tiles categories',
         'The start menu: size, layout and first category'),
        ('quick', 'Eduka-Quick', '', 'pie quick launcher round hotkey super q',
         'The round quick launcher (Super+Q)'),
        ('panel', 'Eduka-Panel', 'preferences-desktop', 'panel taskbar start button position',
         'Task bar, start button and where the panel is'),
        ('notch', 'Eduka-Norra', 'eduka-norra', 'norra notch pill top island timer class pomodoro stopwatch todo to-do '
         'shelf files music system poni', 'The pill at the top: class timer, music, to-dos and files'),
        ('notchmodules', 'Eduka-Norra Modules', 'eduka-norra', 'notch modules tabs radio calendar notes world clock '
         'teleprompter currency day progress health screen time ai chat translate phone bookmarks weather dashboard',
         'The tabs of Eduka-Norra: switch on what you need'),
        ('notchfeatures', 'Eduka-Norra Features', 'eduka-norra', 'notch lyrics radio ics calendar reminder water break '
         'eyes away lock shutdown claude ollama api key translate phone folder ocr', 'Lyrics, calendars, reminders, Away, AI and more'),
        ('notchbuddy', 'Buddy, Snap Zones & Dock', 'eduka-norra', 'buddy pet cat dog owl snap zones layouts tile window '
         'dock', 'The Buddy, Snap Zones and the Dock'),
        ('clock', 'Clock & Weather', 'preferences-system-time', 'clock weather action center calendar',
         'Clock style and the weather'),
        ('notifications', 'Notifications', 'preferences-system-notifications', 'notifications messages do not disturb popup',
         'Messages of programs and Do not disturb'),
        ('windows', 'Windows', 'preferences-system-windows', 'windows focus follows mouse middle click paste clipboard history force close window manager openbox xfwm4',
         'Window manager, focus, clipboard and Force Close'),
        ('workspaces', 'Workspaces & Corners', 'preferences-desktop', 'workspaces virtual desktops hot corners',
         'Workspaces and the hot corners of the screen'),
        ('capture', 'Screenshots & Recording', 'camera-photo', 'screenshot screen recording video record',
         'Pictures and videos of the screen'),
    ]),
    ('Network & Devices', [
        ('network', 'Wi-Fi & Network', 'preferences-system-network', 'network wifi wireless wired ethernet cable internet ip dns airplane hotspot connection',
         'Wi-Fi, cable, saved networks and airplane mode'),
        ('bluetooth', 'Bluetooth', 'preferences-system-bluetooth', 'bluetooth wireless headphones speaker earphones mouse keyboard pair',
         'Pair and connect headphones, speakers and more'),
        ('display', 'Display', 'preferences-desktop-display', 'display monitor screen resolution projector scale size brightness graphics '
         'tv hdmi vga displayport second external duplicate mirror extend rotate refresh rate multi monitor',
         'Projector, TV, duplicate or extend, resolution and size'),
        ('power', 'Power & Battery', 'preferences-system-power-management', 'power battery charge suspend sleep lid screen off energy profile saver',
         'Battery, power mode, screen off and sleep'),
        ('sound', 'Sound', 'audio-volume-high', 'sound volume speakers headphones microphone test hdmi',
         'Speakers, headphones, microphone and tests'),
        ('soundfx', 'Clear Sound', 'audio-x-generic', 'easyeffects equalizer voice music noise clear sound presets',
         'Clearer voices and music'),
        ('soundfix', 'Sound Quality & Fixes', 'preferences-desktop-sound', 'crackling no sound fix pipewire pulseaudio firmware',
         'Crackling, no sound and other fixes'),
        ('printers', 'Printers', 'printer', 'printers printing print queue jobs test page',
         'Printers, test page and print jobs'),
        ('keyboard', 'Keyboard', 'input-keyboard', 'keyboard layout language num lock repeat',
         'Layouts, Num Lock and typing'),
        ('shortcuts', 'Keyboard Shortcuts', 'preferences-desktop-keyboard-shortcuts', 'shortcuts hotkeys keys windows super',
         'Every shortcut of the desktop'),
        ('mouse', 'Mouse', 'input-mouse', 'mouse pointer speed double click buttons',
         'Pointer speed, buttons and double-click'),
        ('touchpad', 'Touchpad', 'input-touchpad', 'touchpad tap scroll gestures palm',
         'Tapping, scrolling and gestures'),
        ('touchscreen', 'Touch Screen', 'input-tablet', 'touch screen tablet pen on-screen keyboard',
         'Touch screens, pens and the on-screen keyboard'),
    ]),
    ('System', [
        ('users', 'Users', 'system-users', 'users accounts administrator picture avatar name password',
         'Accounts, pictures, names and passwords'),
        ('login', 'Login Screen', 'system-users', 'login screen sddm autologin automatic',
         'The SDDM login screen and automatic login'),
        ('fingerprint', 'Fingerprint', 'fingerprint', 'fingerprint login reader',
         'Log in with a finger'),
        ('general', 'Language & Startup', 'preferences-desktop-locale', 'language tetun indonesia portugues english startup',
         'Language of the desktop and what starts with it'),
        ('datetime', 'Date & Time', 'preferences-system-time', 'date time zone clock ntp sync',
         'Time zone and the clock of the computer'),
        ('apps', 'Default Programs', 'preferences-desktop-default-applications', 'default programs applications open with browser email text editor image viewer video music pdf terminal file manager',
         'Which program opens web pages, pictures, music...'),
        ('accessibility', 'Vision', 'preferences-desktop-accessibility', 'accessibility vision contrast large text pointer zoom',
         'Bigger, clearer and easier to see'),
        ('hearing', 'Hearing', 'audio-volume-high', 'accessibility hearing deaf visual bell captions',
         'Sounds shown on the screen'),
        ('screenreader', 'Screen Reader', 'orca', 'orca screen reader voice speech blind',
         'Orca reads the screen aloud'),
        ('parental', 'Parental Control', 'preferences-system-parental-controls', 'parental time limit children break',
         'Time limits and breaks for children'),
        ('privacy', 'Privacy', 'preferences-system-privacy', 'privacy recent files history thumbnails trash',
         'What the computer remembers'),
        ('memory', 'Performance', 'utilities-system-monitor', 'memory ram zram earlyoom slow freeze performance old computer effects hardware',
         'Memory, speed and effects for this computer'),
        ('maintenance', 'Maintenance', 'applications-system', 'maintenance repair reset drivers firmware defaults',
         'Repair, reset, drivers and firmware'),
    ]),
    ('Advanced tools', [
        ('@startup', 'Startup Programs', 'preferences-system-session', 'startup autostart session',
         'Programs that start with the session (LXQt)'),
        ('@input', 'Input Method', 'fcitx', 'input method ime ibus fcitx chinese japanese',
         'Typing in other scripts'),
        ('@network', 'Network Connections', 'preferences-system-network', 'network vpn advanced connections',
         'Every option of a connection, VPN'),
        ('@bluetooth', 'Bluetooth Manager', 'bluetooth', 'bluetooth advanced send files',
         'Pairing with a code, sending files'),
        ('@printers', 'Printer Setup', 'printer', 'printers add driver',
         'Add printers and choose drivers'),
        ('@power', 'Power Management (LXQt)', 'preferences-system-power-management', 'power lid idle battery actions',
         'Lid, idle and low battery actions'),
        ('@disks', 'Disks', 'drive-harddisk', 'disks drives partitions usb format',
         'Partitions and drives'),
        ('@firewall', 'Firewall', 'gufw', 'firewall security ports',
         'Allow or block network ports'),
        ('@merkadu', 'Software (Merkadu)', 'merkadu', 'software store install remove uninstall apps programs '
         'merkadu flatpak flathub snap debian packages', 'Install and remove programs'),
        ('@software', 'Software Sources', 'software-properties', 'software sources repositories apt updates',
         'Where programs and updates come from'),
        ('@sysinfo', 'About Edukasaun', 'help-about', 'system information about version',
         'Version, credits and licenses'),
    ]),
]


def search(query, translate=None, limit=4):
    """Eduka pages for a search: [(key, title, icon, group)], best first.
    Every word of the query must start a word of the title, of its
    translation or of its search words; title matches come first."""
    words = [w for w in re.split(r'\W+', (query or '').lower()) if w]
    if not words or len(''.join(words)) < 3:
        return []
    found = []
    seen = set()
    for order, (group, entries) in enumerate(SETTINGS_SECTIONS):
        for key, title, icon, extra, *_desc in entries:
            if key.startswith('@') or key in seen:
                continue
            names = title.lower()
            if translate is not None:
                names += ' ' + str(translate(title)).lower()
            title_words = re.split(r'\W+', names)
            all_words = title_words + re.split(r'\W+', extra.lower())
            if not all(any(t.startswith(w) for t in all_words if t) for w in words):
                continue
            in_title = all(any(t.startswith(w) for t in title_words if t) for w in words)
            seen.add(key)
            found.append((0 if in_title else 1, len(found), (key, title, icon, group)))
    found.sort()
    return [hit for _score, _n, hit in found[:limit]]


if __name__ == '__main__':
    import sys
    for hit in search(' '.join(sys.argv[1:]) or 'sound'):
        print(*hit)
