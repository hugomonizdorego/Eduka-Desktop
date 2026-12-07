#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Write the manual pages of the Eduka-Desktop commands.

    python3 tools/gen-manpages.py OUTDIR

tools/build-deb.sh calls it and installs the pages (gzip -9n) to
/usr/share/man/man1. Text markup: **bold**, *italic*; a paragraph per string.
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# command: (summary, synopsis, description paragraphs, options, files, see also)
PAGES = {
    'eduka-panel': (
        'task bar, Action Center and notifications of Eduka-Desktop',
        ['[**--autostart**]'],
        ['**eduka-panel** shows the Eduka-Panel on one edge of the screen: the menu button, the open windows, '
         'the clock and the status icons for sound, network, Bluetooth, battery and drives. A click on the clock '
         'opens the Action Center with the calendar, the agenda, the weather and quick settings.',
         'Inside an Eduka-Desktop session it is also the notification service (org.freedesktop.Notifications) '
         'and replaces lxqt-panel and lxqt-notificationd: eduka-desktop-session switches both off before LXQt '
         'starts (if one runs anyway, Eduka-Panel stops it through lxqt-session). Only one Eduka-Panel runs per '
         'session. After a package update it starts again by itself.'],
        [('--autostart', 'Started by the session autostart (/etc/xdg/autostart). Outside an Eduka-Desktop session '
          '(a plain LXQt session) the program quits at once, so LXQt keeps its own panel and notifications, '
          'unless "run_in_lxqt_sessions" is true in the Eduka-Desktop settings.')],
        [('~/.config/eduka-desktop/panel/settings.json', 'panel settings (written by eduka-settings)'),
         ('~/.config/eduka-desktop/agenda.json', 'agenda of the Action Center calendar'),
         ('~/.config/eduka-desktop/notifications.json', 'the last notifications'),
         ('$XDG_RUNTIME_DIR/eduka-desktop/', 'locks and state of the running session')],
        ['eduka-menu', 'eduka-settings', 'eduka-session-action', 'eduka-compositor', 'lxqt-session']),
    'eduka-menu': (
        'Eduka-Desktop start menu',
        ['[**--show** | **--hide** | **--toggle**]', '**--daemon** [**--show**] [**--autostart**]'],
        ['**eduka-menu** opens or closes Eduka-Desktop, the start menu of Edukasaun OS with the application '
         'categories, search, favorites and the session buttons. The menu itself runs as a small resident '
         'program (the daemon) so it opens at once; **eduka-menu** without **--daemon** only tells the daemon '
         'what to do and starts it when it does not run yet.'],
        [('--toggle', 'Open the menu when it is closed, close it when it is open (the default).'),
         ('--show', 'Open the menu.'),
         ('--hide', 'Close the menu.'),
         ('--daemon', 'Run the resident menu program. A second daemon in the same session quits at once.'),
         ('--autostart', 'Used by the session autostart: outside an Eduka-Desktop session the program quits.')],
        [('~/.config/eduka-desktop/menu/settings.json', 'menu settings'),
         ('~/.config/eduka-desktop/menu/favorites.json', 'favorite applications'),
         ('~/.cache/eduka-desktop/app-registry.json', 'cache of the application list')],
        ['eduka-panel', 'eduka-settings', 'eduka-app-cache', 'edukasaun-desktop-menu-open']),
    'eduka-settings': (
        'settings of Eduka-Desktop',
        ['[**--page** *PAGE*]'],
        ['**eduka-settings** is the one place for every setting of Edukasaun Desktop Suite: theme, accent color, '
         'fonts, icons and cursor, wallpaper, desktop icons, effects, the menu, Eduka-Quick and the panel, clock and '
         'weather, notifications, windows, workspaces and hot corners, screenshots and screen recording, Wi-Fi and '
         'networks (NetworkManager), Bluetooth (BlueZ), the display and graphics cards, power and battery (with the '
         'idle, lid and power button actions of LXQt Power Management), sound (devices, tests, clear sound with '
         'EasyEffects, quality and fixes), keyboard, mouse, touchpad, touch screen and pen tablets, printers '
         '(CUPS), user accounts, the SDDM login screen, fingerprints, language, date and time, default programs, '
         'accessibility (vision, hearing, screen reader), Parental Control, privacy, performance (memory and the '
         'hardware tier) and maintenance (drivers, firmware, reset). It opens on an overview of all settings with '
         'a search box; pages about the same thing share one entry with tabs. The tools of LXQt and Debian that are '
         'installed are listed under Advanced tools. Changes to other accounts, Parental Control, the login screen '
         'and fingerprint login ask for an administrator password (pkexec).',
         'When Eduka-Settings is already open, its window is raised and shows the requested page.'],
        [('--page PAGE', 'Open one page or tab: overview, appearance, fonts, effects, wallpaper, desktopicons, '
          'desktop, quick, panel, clock, notifications, windows, workspaces, capture, network, bluetooth, display, '
          'power, sound, soundfx, soundfix, keyboard, shortcuts, mouse, touchpad, touchscreen, printers, users, '
          'login, fingerprint, general, datetime, apps, accessibility, hearing, screenreader, parental, privacy, '
          'memory or maintenance.')],
        [('~/.config/eduka-desktop/', 'settings of this account'),
         ('/etc/edukasaun-desktop/parental.json', 'Parental Control settings (system-wide)'),
         ('/etc/edukasaun-desktop/hidden-users', 'accounts hidden on the login screens'),
         ('/usr/share/sddm/themes/edukasaun/theme.conf.user', 'SDDM login screen settings')],
        ['eduka-panel', 'eduka-menu', 'eduka-quick', 'eduka-panel-reset', 'eduka-compositor', 'pkexec']),
    'eduka-quick': (
        'Eduka-Quick, the round quick launcher of Eduka-Desktop',
        ['[**--settings**]'],
        ['**eduka-quick** shows Eduka-Quick where the mouse is: a circle of programs, actions and groups. Point in '
         'a direction and click; a group opens a smaller circle. Only a click on a slice (pressed and released on '
         'it), Enter or a number starts something: Esc, the key again or a click outside or on the center only '
         'close it. Keys: the arrows, 1 to 9, Enter; Esc closes or goes back. The Edukasaun slice holds every '
         'learning program, by class level when there are many.',
         'The circle is drawn by the resident Eduka-Desktop daemon (**eduka-menu --daemon**), so it appears at '
         'once; the command starts the daemon when it does not run. Super+Q opens it (lxqt-globalkeys); the key, '
         'the slices and the options are chosen in Eduka-Settings → Eduka-Quick. The idea comes from Gnome-Pie '
         'by Simon Schneegans.'],
        [('--settings', 'Open Eduka-Settings on the Eduka-Quick page.')],
        [('~/.config/eduka-desktop/desktop/quick.json', 'on or off, key, options and slices'),
         ('~/.config/lxqt/globalkeyshortcuts.conf', 'the key (entry "Eduka-Quick")')],
        ['eduka-menu', 'eduka-settings', 'lxqt-globalkeysd']),
    'eduka-norra-add': (
        'add programs to the Apps tab of Eduka-Norra',
        ['*FILE.desktop* ...'],
        ['**eduka-norra-add** adds the programs of the given desktop files (menu entries) to the Apps tab of '
         'Eduka-Norra, the pill at the top of the screen (called Eduka-Notch before 1.2.7). The file manager runs '
         'it for "Add app to Eduka-Norra" on a .desktop file; Eduka-Desktop offers the same in the right-click '
         'menu of a program. A notification says whether it worked. A right click on a program in the Apps tab '
         'removes it again (Remove from Eduka-Norra).',
         'The exit status is 0 when every file was a program, 1 when one was not, and 2 without a file.'],
        [],
        [('~/.config/eduka-norra/apps.json', 'the programs of the Apps tab (desktop IDs)'),
         ('/usr/share/file-manager/actions/eduka-norra-add.desktop', 'the action of the file manager')],
        ['eduka-menu', 'eduka-settings', 'eduka-panel']),
    'eduka-uninstall': (
        'uninstall a program shown in Eduka-Desktop',
        ['*FILE.desktop* | *DESKTOP-ID*'],
        ['**eduka-uninstall** removes the program of a menu entry; Eduka-Desktop runs it from the right-click menu '
         '(Uninstall…). It shows what would be removed and asks first. A Debian package is checked and removed by '
         '/usr/lib/edukasaun-desktop/eduka-uninstall-apply through **pkexec** (an administrator password is '
         'needed); packages of the system (Essential, required or important packages, Edukasaun Desktop Suite '
         'and what it needs, the session, window manager, login screen, Qt, sound, network, drivers, kernel) are '
         'refused, and when apt would remove one of them nothing is removed. Programs that only a removed '
         'metapackage (lxqt, task-*) held stay installed. Flatpak and Snap programs are removed with their own '
         'tools; for a launcher in ~/.local/share/applications only the launcher goes. Files and settings in '
         'the home folder always stay.'],
        [],
        [('/usr/lib/edukasaun-desktop/eduka-uninstall-apply', 'checks (--check, any user) and removes (--remove, root)')],
        ['eduka-menu', 'apt-get', 'pkexec']),
    'eduka-shortcut': (
        'run an action of the keyboard shortcuts of Eduka-Desktop',
        ['*ACTION*', '**--list**'],
        ['**eduka-shortcut** does what a keyboard shortcut of Eduka-Desktop asks for. lxqt-globalkeysd runs it for '
         'the Windows shortcuts and the sound and media keys that Eduka adds next to the shortcuts of LXQt: for '
         'example Super+E (file manager), Super+D (show the desktop), Super+L (lock), Super+arrows (snap and '
         'maximize windows), Super+Shift+S (screenshot of an area), Ctrl+Shift+Esc (task manager) and the volume keys.',
         'A key that LXQt, the user or the window manager (xfwm4, Openbox, KWin) already uses is never taken; '
         'Eduka-Settings → Keyboard → Shortcuts lists every shortcut and its state. Window actions use the '
         'standard window manager hints (**wmctrl**, **xdotool**); sound uses PipeWire or PulseAudio and shows '
         'the volume above Eduka-Panel.'],
        [('ACTION', 'One of: search, run, menu, show-desktop, minimize-all, restore-all, maximize, restore, '
          'snap-left, snap-right, monitor-left, monitor-right, desktop-prev, desktop-next, files, browser, mail, '
          'settings, accessibility, display, action-center, notifications, emoji, calculator, task-manager, leave, '
          'lock, screenshot-region, screenshot-window, screenshot-save, record, clipboard, force-close, '
          'screen-reader, osk, magnifier, volume-up, volume-down, volume-mute, mic-mute, media-play, media-next, '
          'media-prev, media-stop, touchpad-toggle.'),
         ('--list', 'Print the actions.')],
        [('~/.config/lxqt/globalkeyshortcuts.conf', 'the shortcuts (Eduka\'s entries run eduka-shortcut)'),
         ('~/.config/eduka-desktop/desktop/shortcuts.json', 'Eduka\'s shortcuts on or off, and the ones turned off')],
        ['eduka-settings', 'eduka-panel', 'lxqt-globalkeysd', 'wmctrl', 'xdotool']),
    'eduka-force-close': (
        'force close a program that does not answer',
        ['[**--window** *ID* | **--pick**]'],
        ['**eduka-force-close** closes a program at once, also when it hangs, after asking first: work that is '
         'not saved in that program is lost. Without options it closes the program of the active window '
         '(Ctrl+Alt+Esc). The taskbar menu of Eduka-Panel uses **--window**.',
         'Eduka-Panel also watches the windows (the _NET_WM_PING of the window manager, read through the X RECORD '
         'extension) and offers Force Close for a program that has not answered for two minutes; Eduka-Settings → '
         'Windows & Workspaces → Windows turns this on or off and sets the time. Programs that run the desktop '
         'itself, and programs of other accounts, are never closed. X11 only.'],
        [('--window ID', 'The window to close (decimal or hexadecimal, 0x...).'),
         ('--pick', 'Click the window to close.')],
        [('~/.config/eduka-desktop/desktop/windows.json', 'Force Close on or off and the time to wait')],
        ['eduka-panel', 'eduka-settings', 'eduka-shortcut', 'xkill']),
    'eduka-menu-settings': (
        'old name of eduka-settings',
        ['[*OPTION*]...'],
        ['**eduka-menu-settings** starts **eduka-settings** with the same arguments. It is kept so menu entries '
         'and scripts written for versions before 0.9.16 keep working.'],
        [], [], ['eduka-settings']),
    'eduka-about': (
        'About Edukasaun Desktop Suite: version, what is new, thanks, credits and licenses',
        [''],
        ['**eduka-about** shows the version of Edukasaun Desktop Suite and what is new in it, thanks the people and '
         'organizations who helped Edukasaun OS, lists the projects it is built on with their authors and '
         'licenses, and shows the license of Edukasaun Desktop Suite itself (GNU GPL version 3 or later).'],
        [], [('/usr/share/doc/edukasaun-desktop-menu/copyright', 'copyright and license of every part')],
        ['eduka-settings']),
    'eduka-app-cache': (
        'build the application list of Eduka-Desktop',
        ['[**--warm** | **--rebuild**] [**--print**]'],
        ['**eduka-app-cache** reads the desktop entries of the installed applications (XDG data directories, '
         'Flatpak and Snap) and stores the list Eduka-Desktop and Eduka-Panel use. The list is rebuilt by '
         'itself when applications are installed or removed, so this command is only needed for tests.'],
        [('--warm, --rebuild', 'Read every desktop entry again instead of using the stored list.'),
         ('--print', 'Print the path of the stored list instead of a summary.')],
        [('~/.cache/eduka-desktop/app-registry.json', 'the stored list')],
        ['eduka-menu', 'eduka-app-registry']),
    'eduka-app-registry': (
        'build the application list of Eduka-Desktop',
        ['[**--warm** | **--rebuild**] [**--print**]'],
        ['**eduka-app-registry** is the same program as **eduka-app-cache**.'],
        [('--warm, --rebuild', 'Read every desktop entry again instead of using the stored list.'),
         ('--print', 'Print the path of the stored list instead of a summary.')],
        [], ['eduka-app-cache']),
    'eduka-compositor': (
        'show or change the compositor used by Eduka-Desktop',
        ['[**status**]', '**restart**', '**set** *MODE*'],
        ['Eduka-Panel and Eduka-Desktop are transparent and have rounded corners only while a compositor runs. '
         'xfwm4 composites by itself; with Openbox Eduka-Desktop starts picom. Without a compositor every '
         'Eduka window uses an opaque look, so no part of the screen turns black.',
         'Without arguments **eduka-compositor** prints a report: window manager, compositor, picom backend, '
         'who started it, virtual machine and OpenGL renderer.'],
        [('restart', 'Start the compositor again, also after it crashed several times.'),
         ('set MODE', 'auto, xrender, glx, wm or off; the same as Eduka-Settings, Appearance, Compositor.')],
        [('$XDG_RUNTIME_DIR/eduka-desktop/picom.json', 'state of the picom started by Eduka-Desktop'),
         ('$XDG_RUNTIME_DIR/eduka-desktop/picom.log', 'its last messages')],
        ['picom', 'xfwm4', 'openbox', 'eduka-settings']),
    'eduka-default-user': (
        'create the standard Edukasaun account',
        [''],
        ['**eduka-default-user** creates the account *edukasaun* with the password *edukasaun* and administrator '
         'rights (group sudo). It must be run as root. The package runs it by itself only while the Edukasaun OS '
         'image is built, when no personal account exists yet; the live session uses this account. On an '
         'installed computer the account is locked once its owner has an own account. An existing account '
         'only gets its groups updated; its password is never changed.'],
        [], [('/var/lib/edukasaun-desktop/default-user', 'marks an account made by this command')],
        ['useradd(8)', 'chpasswd(8)']),
    'eduka-desktop-session': (
        'start an Eduka-Desktop login session',
        ['[**--wayland**]'],
        ['**eduka-desktop-session** is started by the display manager for the Eduka-Desktop session '
         '(/usr/share/xsessions/edukasaun-desktop.desktop). It applies the language chosen in Eduka-Settings '
         '(Language & Startup) when that locale is installed, '
         'prepares the LXQt settings of the account (lxqt-panel and lxqt-notificationd stay off, because '
         'Eduka-Panel replaces them; the Super key opens Eduka-Desktop), makes sure LXQt knows a window manager '
         'and starts LXQt with **startlxqt**; LXQt then starts Eduka-Panel and Eduka-Desktop from '
         '/etc/xdg/autostart.'],
        [('--wayland', 'Start LXQt on Wayland (startlxqtwayland). For tests only; not offered on the login screen.')],
        [('~/.config/eduka-desktop/menu/settings.json', 'the language chosen in Eduka-Settings'),
         ('~/.config/lxqt/session.conf', 'LXQt session settings (window manager; compositor for --wayland)'),
         ('~/.config/autostart/lxqt-panel.desktop', 'switches lxqt-panel off (Hidden=true, written by Eduka)'),
         ('~/.config/lxqt/globalkeyshortcuts.conf', 'LXQt shortcuts; Eduka adds Super_L for the start menu')],
        ['startlxqt', 'lxqt-session', 'eduka-panel']),
    'eduka-lxqt-repair': (
        'start again with the LXQt defaults',
        [''],
        ['**eduka-lxqt-repair** moves ~/.config/lxqt to ~/.config/lxqt.backup-*DATE-TIME*, so LXQt uses its '
         'defaults at the next login. It repairs accounts that ask for a window manager or look unthemed after '
         'a broken LXQt configuration. It is also found in Eduka-Settings, Maintenance.'],
        [], [('~/.config/lxqt/', 'LXQt settings of this account')],
        ['lxqt-session', 'eduka-settings']),
    'eduka-panel-reset': (
        'restore the default Eduka-Desktop settings',
        ['[**--all**]'],
        ['**eduka-panel-reset** restores the default settings of Eduka-Desktop, Eduka-Panel and the menu for '
         'this account and restarts a running Eduka-Panel. A copy of ~/.config/eduka-desktop is kept first. '
         'The agenda, favorites, pinned applications and saved notifications stay.'],
        [('--all', 'Start again from an empty settings folder (after the copy).')],
        [('~/.config/eduka-desktop.backup-*DATE-TIME*', 'copy of the old settings')],
        ['eduka-settings', 'eduka-panel']),
    'eduka-session-action': (
        'leave screen of Eduka-Desktop: lock, log out, sleep, hibernate, restart, shut down',
        ['[**lock** | **logout** | **suspend** | **hibernate** | **restart** | **shutdown**]', '**--now** *ACTION*'],
        ['**eduka-session-action** dims the desktop and shows the actions as large buttons: lock, log out, '
         'sleep and hibernate (when the computer can), restart and shut down. One click on a button runs it '
         '(there is no countdown and no second button); Escape or a click on the dim area '
         'cancels. The keys 1 to 6, the arrows, Tab and Enter work too. With an action as argument that '
         'action has the keyboard focus. Sleep and hibernate lock the screen first.'],
        [('--now ACTION', 'Run lock, logout, suspend (or sleep, standby), hibernate, restart or shutdown at once '
          '(through lxqt-session, else systemd).')],
        [], ['lxqt-leave', 'loginctl', 'eduka-panel']),
    'edukasaun-desktop-menu-open': (
        'open or close the Eduka-Desktop menu',
        [''],
        ['**edukasaun-desktop-menu-open** runs **eduka-menu --toggle**. Keyboard shortcuts and older menu entries '
         'use it.'],
        [], [], ['eduka-menu']),
}


def dash(text):
    return text.replace('-', '\\-')


def roff(text):
    """Escape for roff and turn **bold** / *italic* into fonts."""
    text = text.replace('\\', '\\e')
    def mark(m, font):
        return f'\\f{font}' + m.group(1).replace('-', '\\-') + '\\fR'
    text = re.sub(r'\*\*(.+?)\*\*', lambda m: mark(m, 'B'), text)
    text = re.sub(r'\*(.+?)\*', lambda m: mark(m, 'I'), text)
    return text


def line(text):
    out = roff(text)
    return '\\&' + out if out[:1] in ('.', "'") else out


def release():
    control = (ROOT / 'DEBIAN/control').read_text(encoding='utf-8')
    version = re.search(r'^Version: *(\S+)', control, re.M).group(1)
    shown = re.search(r'^VERSION = "(.*)"', (ROOT / 'usr/lib/edukasaun-desktop/eduka_common.py').read_text(encoding='utf-8'), re.M).group(1)
    date = 'October 2026'
    changelog = ROOT / 'packaging/changelog'
    if changelog.exists():
        m = re.search(r'^ -- .*?  \w{3}, +(\d+) (\w{3}) (\d{4})', changelog.read_text(encoding='utf-8'), re.M)
        if m:
            months = dict(Jan='January', Feb='February', Mar='March', Apr='April', May='May', Jun='June', Jul='July',
                          Aug='August', Sep='September', Oct='October', Nov='November', Dec='December')
            date = f'{months.get(m.group(2), m.group(2))} {m.group(3)}'
    return version, shown, date


def page(name, data, shown, date):
    summary, synopsis, description, options, files, see_also = data
    out = [f'.TH {dash(name.upper())} 1 "{date}" "Eduka-Desktop {shown}" "Edukasaun OS"',
           '.SH NAME', f'{dash(name)} \\- {roff(summary)}', '.SH SYNOPSIS']
    for i, syn in enumerate(synopsis):
        if i:
            out.append('.br')
        out.append(f'\\fB{dash(name)}\\fR {roff(syn)}'.rstrip())
    out.append('.SH DESCRIPTION')
    for i, para in enumerate(description):
        if i:
            out.append('.PP')
        out.append(line(para))
    if options:
        out.append('.SH OPTIONS')
        for opt, text in options:
            words = opt.split(' ', 1)
            head = f'\\fB{dash(words[0])}\\fR' + (f' \\fI{words[1]}\\fR' if len(words) > 1 else '')
            if ', ' in opt:
                head = ', '.join(f'\\fB{dash(o)}\\fR' for o in opt.split(', '))
            out += ['.TP', head, line(text)]
    if files:
        out.append('.SH FILES')
        for path, text in files:
            out += ['.TP', f'\\fI{roff(path)}\\fR', line(text)]
    out += ['.SH LICENSE',
            'Eduka-Desktop is free software under the GNU General Public License, version 3 or later. '
            'See /usr/share/doc/edukasaun-desktop-menu/copyright.']
    if see_also:
        out.append('.SH SEE ALSO')
        refs = []
        for ref in see_also:
            name_, _, section = ref.partition('(')
            refs.append(f'\\fB{dash(name_)}\\fR({section.rstrip(")") or "1"})')
        out.append(', '.join(refs))
    return '\n'.join(out) + '\n'


def main(argv):
    if len(argv) != 2:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    target = Path(argv[1])
    target.mkdir(parents=True, exist_ok=True)
    _, shown, date = release()
    missing = sorted(p.name for p in (ROOT / 'usr/bin').iterdir() if p.is_file() and p.name not in PAGES)
    if missing:
        print('No manual page for: ' + ', '.join(missing), file=sys.stderr)
        return 1
    for name, data in PAGES.items():
        (target / f'{name}.1').write_text(page(name, data, shown, date), encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
