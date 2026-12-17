#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
import os, sys, json, glob, configparser, subprocess, shlex, time, re, shutil, fcntl
import copy as _copy
from pathlib import Path
from PyQt5.QtGui import QIcon, QPainterPath, QRegion
from PyQt5.QtCore import QSize, Qt, QObject, QEvent, QRectF
from PyQt5.QtWidgets import QMenu
try:
    from PyQt5 import sip as _sip
    _sip.setdestroyonexit(False)
except Exception:
    pass
# 1.2.2: the display scale chosen in Eduka-Settings is used at once by every
# Eduka program that starts (and the programs it starts), without logging
# out; Qt reads it only when the program starts (eduka_device.use_saved_scale).
try:
    import eduka_device as _edev
    _edev.use_saved_scale()
except Exception:
    pass

def exit_now(code=0):
    """End an Eduka program after its window closed. PyQt5 tears down every
    Qt object in an arbitrary order while Python shuts down, which can
    crash (segfault) on the way out; settings are already written, so the
    process leaves directly."""
    try:
        sys.stdout.flush(); sys.stderr.flush()
    except Exception:
        pass
    os._exit(int(code or 0) if isinstance(code, int) else 0)

# Edukasaun Desktop Suite 1.1.29: the version number alone, without words
# like alpha, RC or stable (since 1.1.28). The package version is the same.
VERSION = "1.2.20"
DEB_VERSION = "1.2.20"
SETTINGS_REVISION = "0.9.6-transparency"
# 0.11: the official Edukasaun OS logo and "MENU" on the start button.
BRAND_REVISION = "0.11-official-logo"
# 1.1.29: the start button pictures moved to /usr/share/EdukasaunOS/Eduka-Menu.
ASSET_REVISION = "1.1.29-edukasaunos"
# 1.2.8: the clock of Eduka-Panel shows the seconds (switched on once).
CLOCK_REVISION = "1.2.8-seconds"
# 1.2.8: Eduka no longer offers its own Tetun (a choice of it is undone once).
LANGUAGE_REVISION = "1.2.8-tetun-package"
MAX_FAVORITES = 8          # 1.2.10: eight favorites (five before)
APP_ID = "eduka-desktop"
THEME_DEFAULT = "Eduka-Default-Theme"
THEME_PASTEL = "Eduka-Pastel"          # the default: the soft blue of the logo (0.11; mint before), round and raised
THEME_LIQUID = "Liquid Glass"
THEME_DARK = "Edukasaun-Dark"
THEME_LOW = "Eduka-Low-Theme"          # after Yaru-remix: flat, opaque, no effects
THEME_TRANSPARENT = "Eduka-Transparan" # after Transparent-Shell-Theme: dark glass
THEME_MULTI = "Eduka-MultiColor"      # after Graphite (light): a color for every menu
THEMES = [THEME_PASTEL, THEME_DEFAULT, THEME_LOW, THEME_LIQUID, THEME_DARK, THEME_TRANSPARENT, THEME_MULTI]
DEFAULT_THEME = THEME_PASTEL
# Eduka-Pastel: the soft colors of the cards, badges and category icons. Since
# 0.11 they follow the blue of the Edukasaun OS logo (#1E88E5),
# calmer (#3B87D4) and only as a faint tint on the surfaces. The 'mint' keys
# keep their old names for the code that reads them.
PASTEL = {'surface': '#eef4fa', 'card': '#fcfdff', 'mint': '#dce9f7', 'mint_deep': '#3a7cc0', 'accent': '#3b87d4', 'accent_deep': '#2c72ba',
          'blue': '#5b9bd5', 'blue_soft': '#d8e9f9', 'peach': '#fde3d6', 'butter': '#fdeec8', 'sky': '#dce8f7', 'lilac': '#ece3f7', 'text': '#22364a', 'sub': '#5b6c7d',
          'border': '#d8e4f0', 'shadow': '#cddced'}
PASTEL_COLORS = ['#3b87d4', '#3fa684', '#e0a42e', '#9b7fd2', '#e2729a', '#36a3ad', '#6cb85c', '#5b9bd5', '#6f8fe0', '#c084d6']
# Colors of Eduka-MultiColor (and of the "Multi-color" switch in Eduka-Settings):
# every category, Action Center tile and panel button group gets its own.
MULTI_COLORS = ['#ef5350', '#ff9800', '#f9a825', '#43a047', '#00acc1', '#1e88e5', '#5b6ee1', '#8e24aa', '#d81b60', '#00897b']

def multi_color(index):
    return MULTI_COLORS[int(index) % len(MULTI_COLORS)]

def multicolor_on(cfg=None):
    """Multi-color look: always with Eduka-MultiColor, or switched on in
    Eduka-Settings → Appearance for the other light and dark themes."""
    try:
        cfg=cfg if cfg is not None else read_desktop_config()
        if cfg.get('visual_accessibility', False): return False
        theme=normalize_theme_style(cfg.get('theme_style'))
        return theme == THEME_MULTI or (bool(cfg.get('multicolor', False)) and theme != THEME_LOW)
    except Exception:
        return False
DARK_THEMES = (THEME_DARK, THEME_TRANSPARENT)
# Themes whose look needs a compositor, and what they fall back to without one.
GLASS_FALLBACK = {THEME_LIQUID: THEME_DEFAULT, THEME_TRANSPARENT: THEME_DARK}

# Edukasaun-Dark: colors from the Orchis dark theme by vinceliuice
# (github.com/vinceliuice/Orchis-theme, GPL-3.0): gray 900/800 surfaces,
# white text at 87 %/60 % and the Orchis teal-300/400 accent.
DARK = {
    'base': (33, 33, 33),        # Orchis grey-900 #212121
    'surface': (44, 44, 44),     # Orchis dark window background
    'card': (56, 56, 56),
    'raised': (66, 66, 66),      # Orchis grey-800 #424242
    'border': 'rgba(255,255,255,30)',
    'text': 'rgba(255,255,255,222)',
    'text2': 'rgba(255,255,255,153)',
    'accent': '#4DB6AC',         # Orchis teal-300
    'accent_dark': '#26A69A',    # Orchis teal-400
}
# Internal registry/build name is Eduka-Desktop. The visible OS name stays "Edukasaun Desktop".
BASE_CONFIG = Path.home()/".config"/"eduka-desktop"
LEGACY_BASE_CONFIG = Path.home()/".config"/"edukasaun-desktop"
PANEL_CONFIG_DIR = BASE_CONFIG/"panel"
MENU_CONFIG_DIR = BASE_CONFIG/"menu"
DESKTOP_CONFIG_DIR = BASE_CONFIG/"desktop"

# The private runtime folder and the messages between Eduka-Panel and
# Eduka-Desktop live in eduka_ipc (no Qt, so a key press opens the menu fast).
import eduka_ipc
from eduka_ipc import _runtime_base, RUNTIME_BASE, RUNTIME_DIR, MENU_COMMAND_PATH, MENU_DAEMON_PID, \
    MENU_DAEMON_LOCK, MENU_DAEMON_BEAT, send_menu_command, _pid_alive, _is_eduka_menu, menu_daemon_alive, \
    panel_command
# Programs that import everything from eduka_common use these names too.
_FROM_IPC = (_runtime_base, MENU_COMMAND_PATH, MENU_DAEMON_PID, MENU_DAEMON_LOCK, MENU_DAEMON_BEAT, send_menu_command,
             _pid_alive, _is_eduka_menu, panel_command)
LEGACY_RUNTIME_DIR = RUNTIME_BASE/"edukasaun-desktop"
CACHE_DIR = Path.home()/'.cache'/'eduka-desktop'
LEGACY_CACHE_DIR = Path.home()/'.cache'/'edukasaun-desktop'
APP_REGISTRY_PATH = CACHE_DIR/'app-registry.json'
STATE_REGISTRY_PATH = RUNTIME_DIR/'state-registry.json'
SETTINGS_LOCK = RUNTIME_DIR/'menu-settings.lock'
EUS_RUNTIME_DIR = Path(os.environ.get('XDG_RUNTIME_DIR','/tmp'))/'eduka-update-system'
EUS_PANEL_STATUS_PATH = EUS_RUNTIME_DIR/'panel-status.json'
EUS_ICON_DIR = Path('/usr/lib/EUS-ICONS')
ASSET_DIR = Path('/usr/share/edukasaun-desktop/assets')
# 1.1.29: the pictures of Edukasaun OS live in one folder. The ISO copies its
# own pictures into the four folders; Eduka-Settings offers each folder where
# it belongs (Wallpaper, Login Screen, Eduka-Panel → start button, Users).
EDUKASAUN_OS_DIR = Path('/usr/share/EdukasaunOS')
OS_BACKGROUNDS_DIR = EDUKASAUN_OS_DIR/'Backgrounds'      # desktop wallpapers
OS_SDDM_DIR = EDUKASAUN_OS_DIR/'SDDM Wallpaper'          # login screen pictures (Default.png is the default)
OS_MENU_DIR = EDUKASAUN_OS_DIR/'Eduka-Menu'              # start button logos, the menu wordmark, the login logo
OS_AVATAR_DIR = EDUKASAUN_OS_DIR/'Avatar'                # account pictures
PICTURE_EXTENSIONS = ('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.svg')
# Official Edukasaun OS symbol (0.11): the start button and window icon.
START_ICON = str(OS_MENU_DIR/'StartMenu.svg')
# Defaults before 0.11 and the folder of 0.11–1.1.28 (links to the new one).
OLD_START_ICONS = (str(ASSET_DIR/'StartMenu.png'), str(ASSET_DIR/'StartMenu.svg'))
START_BUTTON_ICON = str(OS_MENU_DIR/'StartMenu-button.svg')  # the same with a white ring
# Edukasaun OS wordmark (symbol + name) at the top of Eduka-Desktop; the
# light copy has white letters for the dark themes.
BRAND_WORDMARK = str(OS_MENU_DIR/'edukasaun-os-wordmark.svg')
BRAND_WORDMARK_LIGHT = str(OS_MENU_DIR/'edukasaun-os-wordmark-light.svg')
# The logo of the login screen: "Edukasaun Logo.png" in Eduka-Menu, else the
# file of the ISOs before 1.1.29.
LOGIN_LOGOS = (str(OS_MENU_DIR/'Edukasaun Logo.png'), '/usr/share/Edukasaun/Logo/Edukasaun Logo.png')


def os_pictures(folder, extensions=PICTURE_EXTENSIONS):
    """The pictures of one folder of /usr/share/EdukasaunOS (or any
    folder), sorted by name; hidden files and sub-folders are left out."""
    try:
        items = [q for q in Path(folder).iterdir()
                 if q.suffix.lower() in extensions and not q.name.startswith('.') and q.is_file()]
    except OSError:
        return []
    return [str(q) for q in sorted(items, key=lambda q: q.name.casefold())]


def login_logo():
    """The default logo of the login screen ('' when there is none)."""
    return next((f for f in LOGIN_LOGOS if os.path.isfile(f)), '')
EDUKASAUN_WEBSITE = 'https://www.edukasaunos.tl'
DEFAULT_MENU_LABEL = 'MENU'
OLD_MENU_LABELS = ('Edukasaun',)                      # default before 0.11
GENERIC_ICON = str(ASSET_DIR/'app-generic.png')

# --- X11 / Wayland session handling -------------------------------------
# Eduka-Panel and Eduka-Desktop manage windows through EWMH (wmctrl, xprop,
# xdotool). On a Wayland session those only see XWayland, so the Eduka
# components themselves run through XWayland. Applications they launch get
# the user's original platform back through child_env().
_ORIGINAL_QT_QPA = os.environ.get('QT_QPA_PLATFORM')

def session_type():
    """Return 'wayland' or 'x11' for the current login session."""
    value=(os.environ.get('XDG_SESSION_TYPE') or '').strip().lower()
    if value in ('x11', 'wayland'):
        return value
    return 'wayland' if os.environ.get('WAYLAND_DISPLAY') else 'x11'

if session_type() == 'wayland' and os.environ.get('DISPLAY') and not os.environ.get('EDUKA_NATIVE_WAYLAND'):
    os.environ['QT_QPA_PLATFORM']='xcb'

def child_env():
    """Environment for programs started by Eduka components."""
    env=os.environ.copy()
    if _ORIGINAL_QT_QPA is None:
        env.pop('QT_QPA_PLATFORM', None)
    else:
        env['QT_QPA_PLATFORM']=_ORIGINAL_QT_QPA
    return env

# --- Rounded context menus -------------------------------------------------
# A QMenu is a rectangular native window, so a border-radius in a stylesheet
# alone leaves sharp corners. With a translucent, frameless, shadowless
# window only the rounded stylesheet background is painted.
ACCENT = '#00a879'
MENU_QSS = """
QMenu{background:#fbfefc;color:#1f2d2a;border:1px solid rgba(0,120,90,70);border-radius:14px;padding:6px 5px;}
QMenu::item{background:transparent;padding:7px 28px 7px 10px;margin:1px 2px;border-radius:9px;color:#1f2d2a;}
QMenu::item:selected{background:#00a879;color:#ffffff;}
QMenu::item:disabled{color:#8a9b96;background:transparent;}
QMenu::icon{padding-left:6px;}
QMenu::separator{height:1px;background:#e1ece8;margin:5px 12px;}
QMenu::indicator{width:14px;height:14px;padding-left:6px;}
QMenu::right-arrow{width:8px;height:8px;margin-right:8px;}
"""

_COMPOSITOR = {'checked': 0.0, 'value': True}

def compositor_running(force=False):
    """True when a compositing manager runs (needed for translucent windows).

    Without one, X11 paints the transparent corners of rounded windows black.
    Checks the EWMH _NET_WM_CM_Sn selection owner through libX11; cached for
    30 seconds. Wayland always composites.
    """
    now=time.monotonic()
    if not force and _COMPOSITOR['checked'] and now - _COMPOSITOR['checked'] < 30:
        return _COMPOSITOR['value']
    value=True
    if session_type() != 'wayland' and os.environ.get('DISPLAY'):
        try:
            import ctypes, ctypes.util
            x11=ctypes.cdll.LoadLibrary(ctypes.util.find_library('X11') or 'libX11.so.6')
            x11.XOpenDisplay.restype=ctypes.c_void_p; x11.XOpenDisplay.argtypes=[ctypes.c_char_p]
            x11.XDefaultScreen.argtypes=[ctypes.c_void_p]
            x11.XInternAtom.restype=ctypes.c_ulong; x11.XInternAtom.argtypes=[ctypes.c_void_p, ctypes.c_char_p, ctypes.c_int]
            x11.XGetSelectionOwner.restype=ctypes.c_ulong; x11.XGetSelectionOwner.argtypes=[ctypes.c_void_p, ctypes.c_ulong]
            x11.XCloseDisplay.argtypes=[ctypes.c_void_p]
            display=x11.XOpenDisplay(None)
            if display:
                atom=x11.XInternAtom(display, ('_NET_WM_CM_S%d' % x11.XDefaultScreen(display)).encode(), 0)
                value=x11.XGetSelectionOwner(display, atom) != 0
                x11.XCloseDisplay(display)
        except Exception:
            value=True
    _COMPOSITOR['checked']=now; _COMPOSITOR['value']=value
    return value

def ensure_compositor():
    """Start picom when no compositor runs (e.g. Openbox) in an Eduka session.

    Transparent Eduka windows need a compositor; without one X11 paints their
    transparent parts black. xfwm4 and KWin composite themselves, so picom is
    only started when nothing composites. xrender backend, no shadows, no
    fading: light and stable, also in VirtualBox.
    """
    if not in_eduka_session() or session_type() == 'wayland':
        return False
    # Eduka-Panel and Eduka-Desktop both start at login and both ask for the
    # compositor: one at a time, so picom is never started twice.
    try:
        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        lock=open(RUNTIME_DIR/'compositor.lock', 'w')
    except OSError:
        return _ensure_compositor_locked()
    with lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX)
        except OSError:
            pass
        return _ensure_compositor_locked()

def _ensure_compositor_locked():
    _note_picom_crash()
    choice=compositor_choice()
    _wm_compositing(choice)
    if shutil.which('picom') is None:
        return False
    mode, args = _picom_mode()
    own=_own_picom()
    if mode in ('none', 'wm'):
        # Off, Eduka-Low-Theme or the window manager's own compositor.
        if own: stop_own_picom()
        return False
    if own and own[1] == mode:
        return True
    if own:
        # Theme, blur or compositor choice changed: restart our picom.
        stop_own_picom()
    elif compositor_running(force=True):
        return False        # xfwm4, KWin or a user-started compositor
    if _picom_crashed_too_often(mode):
        if mode == 'xrender':
            return False    # picom keeps crashing here: stay opaque this session
        mode, args = 'xrender', picom_args('xrender')
    ok=_start_picom(mode, args)
    if not ok and mode != 'xrender':
        # No working OpenGL (e.g. VirtualBox without 3D): glass without blur.
        fallback_mode, fallback_args = 'xrender', picom_args('xrender')
        ok=_start_picom(fallback_mode, fallback_args)
    return ok

PICOM_STATE = RUNTIME_DIR/'picom.json'

COMPOSITOR_CHOICES = [
    ('auto', 'Automatic (recommended)'),
    ('xrender', 'picom — XRender (works everywhere, also VirtualBox)'),
    ('glx', 'picom — OpenGL (smoother, needs 3D graphics)'),
    ('wm', "Window manager's own compositor (xfwm4, KWin)"),
    ('off', 'Off — no transparency (lightest)'),
]

_PICOM_VERSION={}

def picom_version():
    """(major, minor) of the installed picom, e.g. (10, 2) or (12, 5);
    (0, 0) when unknown (development builds, not installed)."""
    if 'v' not in _PICOM_VERSION:
        v=(0, 0)
        if shutil.which('picom'):
            try:
                out=subprocess.run(['picom', '--version'], capture_output=True, text=True, timeout=3)
                m=re.match(r'v?(\d+)(?:\.(\d+))?\b', (out.stdout or out.stderr).strip())
                if m: v=(int(m.group(1)), int(m.group(2) or 0))
            except Exception:
                pass
        _PICOM_VERSION['v']=v
    return _PICOM_VERSION['v']

def picom_args(mode):
    """picom command line for Eduka, matched to the installed version.
    Based on picom's upstream changelog (github.com/yshui/picom):
      * v12 refuses to start without --backend: always given.
      * an option unknown to an older picom makes it exit: newer options are
        only used on versions that have them.
      * 12.0 / 12.1 had random delays before the screen updates (#1345,
        #1330): frame pacing is switched off there.
      * --unredir-if-possible lets full-screen videos and games bypass the
        compositor; the delay avoids flicker when they open and close.
      * --vsync only with real 3D graphics (it can stall virtual machines).
    No shadows, fading, animations or rules: light for old computers."""
    major, minor = picom_version()
    backend='xrender' if mode == 'xrender' else 'glx'
    args=['picom', '--backend', backend, '--config', '/dev/null']
    if major >= 8 or major == 0:
        args += ['--unredir-if-possible', '--unredir-if-possible-delay', '500']
    if major >= 8:
        args += ['--log-level', 'warn', '--log-file', str(RUNTIME_DIR/'picom.log')]
    if major == 12 and minor < 2:
        args += ['--no-frame-pacing']
    if backend == 'glx' and not virtual_machine():
        args += ['--vsync']
    if mode == 'glx-blur':
        args += ['--blur-method', 'dual_kawase', '--blur-strength', '4',
                 '--blur-background-exclude', "class_g != 'eduka-panel' && class_g != 'eduka-menu'"]
    return args

def restart_picom_after_screen_change():
    """picom 12.0 stops rendering correctly after the monitors change
    (upstream #1338, fixed in 12.1): restart the picom Eduka started."""
    major, minor = picom_version()
    if major == 12 and minor < 1 and _own_picom():
        stop_own_picom(); ensure_compositor()

def picom_advice():
    """Known problems of the installed picom version, for the report."""
    major, minor = picom_version()
    if major == 0: return ''
    if major < 10: return 'picom older than v10: please install a newer picom.'
    if major == 12 and minor < 3: return 'picom 12.0-12.2 has known crashes (#1350): update to 12.3 or newer if possible.'
    return ''

def compositor_choice():
    try:
        value=str(read_desktop_config().get('compositor', 'auto') or 'auto')
    except Exception:
        value='auto'
    return value if value in dict(COMPOSITOR_CHOICES) else 'auto'

_SYSINFO={}

def virtual_machine():
    """'oracle' (VirtualBox), 'kvm', 'vmware', ... or '' on real hardware."""
    if 'virt' not in _SYSINFO:
        v=''
        try:
            out=subprocess.run(['systemd-detect-virt', '--vm'], capture_output=True, text=True, timeout=3)
            v=out.stdout.strip() if out.returncode == 0 else ''
        except Exception:
            pass
        _SYSINFO['virt']='' if v == 'none' else v
    return _SYSINFO['virt']

def gl_renderer():
    """OpenGL renderer from glxinfo (mesa-utils), '' when unknown."""
    if 'gl' not in _SYSINFO:
        r=''
        if shutil.which('glxinfo') and os.environ.get('DISPLAY'):
            try:
                out=subprocess.run(['glxinfo', '-B'], capture_output=True, text=True, timeout=5, env=child_env()).stdout
                m=re.search(r'OpenGL renderer string:\s*(.+)', out)
                r=m.group(1).strip() if m else ''
            except Exception:
                pass
        _SYSINFO['gl']=r
    return _SYSINFO['gl']

def opengl_is_good():
    """False for software rendering (llvmpipe) and virtual machines: picom's
    OpenGL backend is then slower than XRender or does not work at all."""
    r=gl_renderer().lower()
    if virtual_machine() or any(x in r for x in ('llvmpipe', 'softpipe', 'swrast', 'svga3d', 'virgl')):
        return False
    return bool(r) or shutil.which('glxinfo') is None

def _wm_compositing(choice):
    """xfwm4 composites by itself; switch it on or off to match the choice so
    two compositors never fight (picom is not started while xfwm4 composites)."""
    if not shutil.which('xfconf-query') or not _process_running('xfwm4'):
        return
    try:
        theme=normalize_theme_style(read_desktop_config().get('theme_style'))
    except Exception:
        theme=THEME_DEFAULT
    light=theme == THEME_LOW or hardware_tier() == 'light'
    want={'wm': 'true', 'auto': 'false' if light else 'true', 'off': 'false', 'xrender': 'false', 'glx': 'false'}[choice]
    if (_xfwm4_get('/general/use_compositing') or '').lower() != want:
        _xfwm4_set('/general/use_compositing', 'bool', want)
        if want == 'false':
            # Give xfwm4 a moment to release the compositor selection.
            for _ in range(20):
                time.sleep(0.05)
                if not compositor_running(force=True): break

def _process_running(name):
    uid=os.getuid()
    for d in Path('/proc').iterdir():
        if not d.name.isdigit(): continue
        try:
            if d.stat().st_uid != uid: continue
            if (d/'comm').read_text().strip() == name: return int(d.name)
        except Exception:
            continue
    return 0

KNOWN_COMPOSITORS = [('picom', 'picom'), ('compton', 'compton'), ('xcompmgr', 'xcompmgr'), ('xfwm4', 'xfwm4 (built in)'),
                     ('kwin_x11', 'KWin (built in)'), ('compiz', 'Compiz'), ('marco', 'Marco (built in)'),
                     ('mutter', 'Mutter (built in)'), ('gnome-shell', 'GNOME Shell'), ('muffin', 'Muffin (built in)')]

def compositor_info():
    """What composites this desktop right now, for Eduka-Settings and
    eduka-compositor: name, pid, picom backend, who started it, the window
    manager, virtual machine and OpenGL renderer."""
    running=compositor_running(force=True)
    info={'running': running, 'name': '', 'pid': 0, 'backend': '', 'started_by': '', 'choice': compositor_choice(),
          'session': session_type(), 'wm': '', 'vm': virtual_machine(), 'renderer': gl_renderer(), 'picom_installed': bool(shutil.which('picom'))}
    for proc in ('xfwm4', 'kwin_x11', 'openbox', 'marco', 'fluxbox', 'icewm', 'compiz', 'mutter'):
        if _process_running(proc):
            info['wm']=proc; break
    if session_type() == 'wayland':
        info.update(running=True, name='Wayland compositor'); return info
    if running:
        for proc, label in KNOWN_COMPOSITORS:
            pid=_process_running(proc)
            if not pid: continue
            if proc == 'xfwm4' and (_xfwm4_get('/general/use_compositing') or 'true').lower() == 'false':
                continue
            info['name']=label; info['pid']=pid
            if proc in ('picom', 'compton'):
                try:
                    args=Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')
                    args=[a.decode('utf-8', 'ignore') for a in args]
                    info['backend']=args[args.index('--backend')+1] if '--backend' in args else 'xrender'
                except Exception:
                    pass
                own=_own_picom()
                info['started_by']='Eduka-Desktop' if own and own[0] == pid else _('another program')
            else:
                info['started_by']=_('the window manager')
            break
        if not info['name']:
            info['name']=_('unknown compositor')
    return info

def compositor_report():
    i=compositor_info(); lines=[f'Eduka-Desktop {VERSION} — compositor report']
    lines.append(f"Session: {i['session']} • window manager: {i['wm'] or 'unknown'}")
    if i['running']:
        lines.append(f"Compositor: {i['name']}" + (f" (backend {i['backend']})" if i['backend'] else '') + (f", started by {i['started_by']}" if i['started_by'] else '') + (f", pid {i['pid']}" if i['pid'] else ''))
    else:
        lines.append('Compositor: none — Eduka uses its opaque look (no black corners)')
    lines.append(f"Choice in Eduka-Settings: {i['choice']}")
    lines.append(f"Virtual machine: {i['vm'] or 'no'} • OpenGL: {i['renderer'] or 'unknown (install mesa-utils for glxinfo)'}")
    pv=picom_version()
    lines.append(f"picom installed: {('v%d.%d' % pv) if i['picom_installed'] and pv != (0, 0) else ('yes' if i['picom_installed'] else 'no')} • OpenGL good for picom: {'yes' if opengl_is_good() else 'no (XRender is used)'}")
    if picom_advice(): lines.append('Note: '+picom_advice())
    if i['pid'] and i['started_by'] == 'Eduka-Desktop':
        try: lines.append('Command: '+' '.join(Path(f"/proc/{i['pid']}/cmdline").read_bytes().decode('utf-8', 'ignore').split('\0')).strip())
        except Exception: pass
    try:
        log=(RUNTIME_DIR/'picom.log').read_text(encoding='utf-8', errors='ignore').strip().splitlines()[-5:]
        if log: lines.append('Last picom messages:'); lines += ['  '+l for l in log]
    except Exception:
        pass
    try:
        st=json.loads(PICOM_STATE.read_text(encoding='utf-8'))
        if st.get('crashes'): lines.append(f"picom stopped unexpectedly {len(st['crashes'])} time(s) recently")
    except Exception:
        pass
    return '\n'.join(lines)

def _picom_crashed_too_often(mode):
    """picom that keeps dying (bad OpenGL driver) must not make Eduka-Panel
    restart again and again: after 3 crashes in 5 minutes that mode is
    skipped for this session."""
    try:
        st=json.loads(PICOM_STATE.read_text(encoding='utf-8'))
    except Exception:
        return False
    now=time.time()
    crashes=[c for c in st.get('crashes', []) if now-c.get('t', 0) < 300 and c.get('mode') == mode]
    return len(crashes) >= 3

def _note_picom_crash():
    """Called when the picom Eduka started is gone without being stopped."""
    try:
        st=json.loads(PICOM_STATE.read_text(encoding='utf-8'))
    except Exception:
        return
    if not st.get('pid') or st.get('stopped'): return
    if _process_alive(st['pid']):
        return          # still runs
    crashes=[c for c in st.get('crashes', []) if time.time()-c.get('t', 0) < 300]
    crashes.append({'t': time.time(), 'mode': st.get('mode', 'xrender')})
    st.update(pid=0, crashes=crashes)
    try: write_json(PICOM_STATE, st)
    except Exception: pass

def picom_crash_count():
    try:
        st=json.loads(PICOM_STATE.read_text(encoding='utf-8'))
        return len([c for c in st.get('crashes', []) if time.time()-c.get('t', 0) < 300])
    except Exception:
        return 0

def clear_picom_crashes():
    """'Restart compositor' tries again even after crashes."""
    try:
        st=json.loads(PICOM_STATE.read_text(encoding='utf-8')); st['crashes']=[]; write_json(PICOM_STATE, st)
    except Exception:
        pass

def stop_own_picom():
    own=_own_picom()
    if own:
        try:
            st=json.loads(PICOM_STATE.read_text(encoding='utf-8')); st['stopped']=True; write_json(PICOM_STATE, st)
        except Exception:
            pass
        try: os.kill(own[0], 15)
        except Exception: pass
        # Wait until it is really gone (and its compositor selection free).
        for i in range(40):
            if not _process_alive(own[0]): break
            if i == 30:
                try: os.kill(own[0], 9)
                except Exception: pass
            time.sleep(0.05)
        compositor_running(force=True)

def _picom_mode():
    """xrender (light, works everywhere) or glx with blur behind the glass of
    Eduka-Panel and Eduka-Desktop when Liquid Glass blur is switched on."""
    try:
        cfg=read_desktop_config()
        theme=normalize_theme_style(cfg.get('theme_style'))
        # Frosted glass (since 0.11): every theme with see-through
        # panels, not only Liquid Glass and Eduka-Transparan.
        blur=theme != THEME_LOW and bool(cfg.get('glass_blur', False))
    except Exception:
        theme=THEME_DEFAULT; blur=False
    choice=compositor_choice()
    if choice == 'off' or (theme == THEME_LOW and choice == 'auto'):
        return 'none', []
    if choice == 'auto' and hardware_tier() == 'light':
        return 'none', []           # 1.1.28: under 4 GB the desktop stays opaque and light
    if choice == 'wm':
        return 'wm', []
    # Compiz composites by itself; picom started first would stop it.
    try:
        import eduka_compiz
        if eduka_compiz.compiz_configured() or _process_running('compiz'):
            return 'wm', []
    except Exception:
        pass
    if choice == 'glx' or (blur and opengl_is_good()):
        mode='glx-blur' if blur else 'glx'
        return mode, picom_args(mode)
    return 'xrender', picom_args('xrender')

def _process_alive(pid):
    """True while the process runs. A picom that died is a zombie of the
    Eduka program that started it until it is reaped: reap it here."""
    try:
        state=Path(f'/proc/{int(pid)}/stat').read_text().rsplit(')', 1)[1].split()[0]
    except Exception:
        return False
    if state in ('Z', 'X'):
        try: os.waitpid(int(pid), os.WNOHANG)
        except Exception: pass
        return False
    return True

def _own_picom():
    """(pid, mode) of the picom this session's Eduka started, if it runs."""
    try:
        data=json.loads(PICOM_STATE.read_text(encoding='utf-8'))
        pid=int(data.get('pid', 0))
        cmdline=Path(f'/proc/{pid}/cmdline').read_bytes().split(b'\0')[0]
        if pid > 0 and _process_alive(pid) and os.path.basename(cmdline.decode('utf-8', 'ignore')) == 'picom':
            return pid, data.get('mode', 'xrender')
    except Exception:
        pass
    return None

def _start_picom(mode, args):
    try:
        proc=subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=child_env())
    except Exception:
        return False
    for _ in range(30):
        time.sleep(0.05)
        if proc.poll() is not None:
            return False
        if compositor_running(force=True):
            break
    if proc.poll() is not None:
        return False
    try:
        old=json.loads(PICOM_STATE.read_text(encoding='utf-8')) if PICOM_STATE.exists() else {}
    except Exception:
        old={}
    try:
        write_json(PICOM_STATE, {'pid': proc.pid, 'mode': mode, 'crashes': old.get('crashes', []), 'stopped': False, 'started': time.time()})
    except Exception:
        pass
    return True

def wait_for_compositor(timeout=2.5):
    """Before creating windows: start picom if needed and give the
    compositor (picom, or xfwm4/KWin still starting) a moment to appear, so
    the first window is already created transparent."""
    if session_type() == 'wayland' or not os.environ.get('DISPLAY'):
        return True
    if compositor_running(force=True):
        return True
    ensure_compositor()
    deadline=time.monotonic()+timeout
    while time.monotonic() < deadline:
        time.sleep(0.1)
        if compositor_running(force=True):
            return True
    return False

def restart_self(before=None, args=None):
    """Start this Eduka program again inside the same process: the PID stays,
    so lxqt-session keeps it as its module and `pkill -x eduka-panel` still
    finds it (starting it through the Python binary showed up as "python3").
    `args` replaces the arguments (Eduka-Settings opens on its page again)."""
    if before:
        try: before()
        except Exception: pass
    try:
        sys.stdout.flush(); sys.stderr.flush()
    except Exception:
        pass
    rest=list(sys.argv[1:] if args is None else args)
    script=os.path.abspath(sys.argv[0]) if sys.argv and sys.argv[0] else ''
    if script and os.path.isfile(script) and os.access(script, os.X_OK):
        os.execv(script, [script]+rest)
    os.execv(sys.executable, [sys.executable, sys.argv[0]]+rest)

def _package_stamp():
    """Identity of the eduka_common.py this process loaded; it changes when
    the package is updated."""
    try:
        st=os.stat(__file__)
        return (st.st_ino, st.st_mtime_ns, st.st_size)
    except OSError:
        return None

PACKAGE_TOOLS = ('dpkg', 'apt', 'apt-get', 'aptitude', 'unattended-upgr', 'synaptic')

def package_manager_running():
    """True while dpkg or apt runs (an update is being installed)."""
    for d in Path('/proc').iterdir():
        if not d.name.isdigit(): continue
        try:
            if (d/'comm').read_text().strip() in PACKAGE_TOOLS: return True
        except Exception:
            continue
    return False

def watch_package_update(parent, before_restart=None, busy=None, interval=15000):
    """After an update of Eduka-Desktop (its files were replaced and dpkg has
    finished) this program starts again by itself, so the new version runs
    without logging out. `busy()` True postpones it (menu or popup open).
    The package scripts no longer kill the running programs."""
    from PyQt5.QtCore import QTimer
    state={'stamp': _package_stamp(), 'quiet': 0}
    def check():
        now=_package_stamp()
        if now is None or now == state['stamp']:
            return
        if package_manager_running() or (busy is not None and busy()):
            state['quiet']=0; return
        state['quiet']+=1
        if state['quiet'] < 2:
            return            # one more quiet round: dpkg may run again
        try:
            compile(Path(__file__).read_text(encoding='utf-8'), __file__, 'exec')
        except Exception:
            return            # half written: try again later
        restart_self(before_restart)
    timer=QTimer(parent); timer.timeout.connect(check); timer.start(interval)
    return timer

def watch_compositor(parent, before_restart=None, interval=4000, initial=None):
    """Restart this Eduka program when a compositor starts or stops.

    Whether a window may be transparent is fixed when it is created, so the
    cleanest switch between the transparent and the opaque look is a fresh
    start of the program (same PID, a fraction of a second).
    """
    from PyQt5.QtCore import QTimer
    # `initial` must be the value the window was created with; reading it
    # again here could already see a compositor that started meanwhile.
    state={'value': compositor_running(force=True) if initial is None else bool(initial)}
    def check():
        now=compositor_running(force=True)
        if now == state['value']:
            return
        try:
            restart_self(before_restart)
        except Exception:
            state['value']=now
    timer=QTimer(parent); timer.timeout.connect(check); timer.start(interval)
    return timer

def effective_theme(value):
    """Liquid Glass only when a compositor can show it; otherwise the
    default theme, so the desktop never turns black."""
    theme=normalize_theme_style(value)
    if theme in GLASS_FALLBACK and not compositor_running():
        return GLASS_FALLBACK[theme]
    return theme

_WALL = {'conf': None, 'lum': None}

def wallpaper_luminance():
    """Mean brightness of the desktop wallpaper (0 black … 1 white), or None
    when it is not known. Read again only when PCManFM-Qt's settings change;
    the picture is decoded at 64 pixels wide, which is fast also for photos."""
    conf=Path.home()/'.config'/'pcmanfm-qt'/'lxqt'/'settings.conf'
    try:
        st=conf.stat(); key=(st.st_mtime_ns, st.st_size)
    except OSError:
        return None
    if key == _WALL['conf']:
        return _WALL['lum']
    lum=None
    try:
        from PyQt5.QtGui import QColor, QImageReader
        from PyQt5.QtCore import QSize
        path=_get_ini_value(conf, 'Desktop', 'Wallpaper', '') or ''
        mode=(_get_ini_value(conf, 'Desktop', 'WallpaperMode', '') or '').strip().lower()
        if mode == 'none' or not os.path.isfile(path):
            color=(_get_ini_value(conf, 'Desktop', 'BgColor', '') or '').strip()
            if re.fullmatch(r'#[0-9a-fA-F]{6}', color): lum=_luminance(QColor(color))
        else:
            reader=QImageReader(path); size=reader.size()
            if size.isValid() and size.width() > 0:
                reader.setScaledSize(QSize(64, max(1, round(64*size.height()/size.width()))))
            img=reader.read()
            if not img.isNull() and img.width()*img.height():
                lum=sum(_luminance(QColor(img.pixel(x, y))) for y in range(img.height()) for x in range(img.width()))/(img.width()*img.height())
    except Exception:
        lum=None
    _WALL.update(conf=key, lum=lum)
    return lum

def glass_boost():
    """The light Liquid Glass gets less see-through over a dark wallpaper, so
    the dark text on it stays readable (about 4.5:1 also over black)."""
    lum=wallpaper_luminance()
    if lum is None: return 1.0
    return 1.45 if lum < 0.10 else (1.25 if lum < 0.22 else 1.0)

def liquid_glass_surface(alpha_scale=1.0, radius=18, rim=1):
    """Liquid Glass surface (0.9.16): soft milky glass, a gentle highlight
    along the top edge, an even body and a slightly brighter foot, with a
    thin light rim. After github.com/ryohsuke1231/liquid-glass, drawn with
    Qt stylesheets (blur comes from picom when enabled)."""
    k=max(0.4, min(1.6, float(alpha_scale)*glass_boost()))
    a=lambda v: max(0, min(255, int(v*k)))
    return (f'background:qlineargradient(x1:0,y1:0,x2:0,y2:1,'
            f'stop:0 rgba(255,255,255,{a(150)}),stop:0.04 rgba(255,255,255,{a(118)}),'
            f'stop:0.5 rgba(246,250,252,{a(96)}),stop:0.96 rgba(240,247,250,{a(108)}),stop:1 rgba(255,255,255,{a(140)}));'
            f'border:{rim}px solid rgba(255,255,255,{a(150)});border-top:{rim}px solid rgba(255,255,255,{a(215)});'
            f'border-radius:{radius}px;')

def _old_liquid_glass_surface(alpha_scale=1.0, radius=18, rim=1):
    """Liquid Glass surface: clear glass with a bright specular band at the
    top, a soft base and a light rim (after the Liquid Glass look of
    github.com/ryohsuke1231/liquid-glass, rendered with Qt stylesheets)."""
    k=max(0.4, min(1.6, float(alpha_scale)))
    a=lambda v: max(0, min(255, int(v*k)))
    return (f'background:qlineargradient(x1:0,y1:0,x2:0,y2:1,'
            f'stop:0 rgba(255,255,255,{a(175)}),stop:0.07 rgba(255,255,255,{a(120)}),'
            f'stop:0.45 rgba(240,248,252,{a(92)}),stop:1 rgba(226,240,246,{a(122)}));'
            f'border:{rim}px solid rgba(255,255,255,{a(200)});border-bottom:{rim}px solid rgba(255,255,255,{a(110)});'
            f'border-radius:{radius}px;')

TOOLTIP_QSS = 'QToolTip{background:#fbfefc;color:#1f2d2a;border:1px solid rgba(0,120,90,70);padding:5px 8px;border-radius:8px;}'
TOOLTIP_QSS_DARK = 'QToolTip{background:#383838;color:#ffffff;border:1px solid rgba(255,255,255,40);padding:5px 8px;border-radius:8px;}'

# Colors of every Eduka theme for menus, tooltips and dialog boxes, so a
# message box or a right-click menu looks like the rest of the theme.
THEME_TOKENS = {
    THEME_PASTEL: dict(bg='#eef4fa', card='#fcfdff', text='#22364a', sub='#5b6c7d', border='#d8e4f0', field='#fcfdff', hover='#e4eefa'),
    THEME_DEFAULT: dict(bg='#f4f8f6', card='#ffffff', text='#1f2d2a', sub='#5b6e69', border='#d3e0db', field='#ffffff', hover='#e7f3ee'),
    THEME_LOW: dict(bg='#f7f7f7', card='#ffffff', text='#3d3d3d', sub='#666666', border='#d6d6d6', field='#ffffff', hover='#e9e9e9'),
    THEME_LIQUID: dict(bg='#f0f5f9', card='#ffffff', text='#1c2b33', sub='#5a6b75', border='#d3e3ec', field='#ffffff', hover='#e4f1f8'),
    THEME_DARK: dict(bg='#2c2c2c', card='#383838', text='#f0f0f0', sub='#a6a6a6', border='#474747', field='#383838', hover='#404040'),
    THEME_TRANSPARENT: dict(bg='#1e1e1e', card='#262626', text='#f2f2f2', sub='#9c9c9c', border='#3a3a3a', field='#2b2b2b', hover='#333333'),
    THEME_MULTI: dict(bg='#f5f5f5', card='#ffffff', text='#212121', sub='#616161', border='#dcdcdc', field='#ffffff', hover='#eceffd'),
}

def theme_tokens(theme=None):
    theme=theme or current_theme()
    t=dict(THEME_TOKENS.get(theme, THEME_TOKENS[DEFAULT_THEME]))
    t['accent']=custom_accent() or THEME_ACCENTS.get(theme, '#00a879')
    t['radius']=8 if theme == THEME_LOW else 18 if theme == THEME_PASTEL else 12
    return t

def dialog_qss(scoped=True):
    """Message boxes, input boxes, file and color choosers of the Eduka
    programs in the colors of the theme (scoped: only those dialog types)."""
    t=theme_tokens(); r=t['radius']
    kinds=['QMessageBox', 'QInputDialog', 'QFileDialog', 'QColorDialog', 'QFontDialog', 'QProgressDialog'] if scoped else ['QDialog']
    def sel(rule): return ','.join(f'{k}{rule}' for k in kinds)
    def sub(child): return ','.join(f'{k} {child}' for k in kinds)
    return (f"{sel('')}{{background:{t['bg']};color:{t['text']};}}"
            f"{sub('QLabel')}{{color:{t['text']};background:transparent;}}"
            f"{sub('QPushButton')}{{background:{t['card']};color:{t['text']};border:1px solid {t['border']};border-radius:{r-2}px;padding:6px 16px;min-width:70px;font-weight:700;}}"
            f"{sub('QPushButton:hover')}{{background:{t['hover']};border:1px solid {t['accent']};}}"
            f"{sub('QPushButton:default')}{{background:{t['accent']};color:#ffffff;border:1px solid {t['accent']};}}"
            f"{sub('QLineEdit')},{sub('QSpinBox')},{sub('QComboBox')},{sub('QTextEdit')},{sub('QPlainTextEdit')},{sub('QTextBrowser')}{{background:{t['field']};color:{t['text']};border:1px solid {t['border']};border-radius:{r-4}px;padding:4px 6px;selection-background-color:{t['accent']};selection-color:#ffffff;}}"
            f"{sub('QLineEdit:focus')}{{border:1px solid {t['accent']};}}"
            f"{sub('QListView')},{sub('QTreeView')}{{background:{t['field']};color:{t['text']};border:1px solid {t['border']};border-radius:{r-4}px;selection-background-color:{t['accent']};selection-color:#ffffff;}}"
            f"{sub('QCheckBox')},{sub('QRadioButton')}{{color:{t['text']};}}")

def tooltip_qss():
    """Application stylesheet: tooltips and dialog boxes follow the theme."""
    t=theme_tokens()
    tip=(f"QToolTip{{background:{t['card']};color:{t['text']};border:1px solid {t['border']};padding:5px 8px;border-radius:8px;}}")
    return tip+dialog_qss()

def menu_qss():
    t=theme_tokens(); dark=is_dark_theme()
    return (f"QMenu{{background:{t['card'] if not dark else t['bg']};color:{t['text']};border:1px solid {t['border']};border-radius:14px;padding:6px 5px;}}"
            f"QMenu::item{{background:transparent;padding:7px 28px 7px 10px;margin:1px 2px;border-radius:9px;color:{t['text']};}}"
            f"QMenu::item:selected{{background:{t['accent']};color:#ffffff;}}"
            f"QMenu::item:disabled{{color:{t['sub']};background:transparent;}}"
            "QMenu::icon{padding-left:6px;}"
            f"QMenu::separator{{height:1px;background:{t['border']};margin:5px 12px;}}"
            "QMenu::indicator{width:14px;height:14px;padding-left:6px;}"
            "QMenu::right-arrow{width:8px;height:8px;margin-right:8px;}")

MENU_QSS_DARK = """
QMenu{background:#2c2c2c;color:#ffffff;border:1px solid rgba(255,255,255,40);border-radius:14px;padding:6px 5px;}
QMenu::item{background:transparent;padding:7px 28px 7px 10px;margin:1px 2px;border-radius:9px;color:rgba(255,255,255,222);}
QMenu::item:selected{background:#26A69A;color:#ffffff;}
QMenu::item:disabled{color:rgba(255,255,255,90);background:transparent;}
QMenu::icon{padding-left:6px;}
QMenu::separator{height:1px;background:rgba(255,255,255,30);margin:5px 12px;}
QMenu::indicator{width:14px;height:14px;padding-left:6px;}
QMenu::right-arrow{width:8px;height:8px;margin-right:8px;}
"""

# --- Arrows for spin boxes and combo boxes --------------------------------
# A stylesheet on QSpinBox/QComboBox replaces the native arrows; without an
# image they disappear. Small SVG chevrons are written once to the cache.
_ARROW_SVG = ('<svg xmlns="http://www.w3.org/2000/svg" width="12" height="12" viewBox="0 0 12 12">'
              '<path d="{d}" fill="none" stroke="{c}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>')
_ARROW_PATHS = {'up': 'M2.5 7.8 6 4.2 9.5 7.8', 'down': 'M2.5 4.2 6 7.8 9.5 4.2',
                'left': 'M7.8 2.5 4.2 6 7.8 9.5', 'right': 'M4.2 2.5 7.8 6 4.2 9.5'}

def arrow_icon_path(direction, color='#2d4a43'):
    folder=CACHE_DIR/'ui'
    path=folder/f"arrow-{direction}-{color.strip('#')}.svg"
    svg=_ARROW_SVG.format(d=_ARROW_PATHS[direction], c=color)
    try:
        # Rewritten when a newer version draws the arrow differently.
        if not path.exists() or path.read_text(encoding='utf-8') != svg:
            folder.mkdir(parents=True, exist_ok=True)
            path.write_text(svg, encoding='utf-8')
    except Exception:
        pass
    return str(path)

def arrow_qss(dark=None):
    """Up/down arrows for spin boxes and the drop-down arrow for combo boxes."""
    dark=is_dark_theme() if dark is None else dark
    color='#e0e0e0' if dark else '#2d4a43'
    hover='rgba(255,255,255,30)' if dark else 'rgba(0,168,121,40)'
    up=arrow_icon_path('up', color); down=arrow_icon_path('down', color)
    return (
        'QSpinBox,QDoubleSpinBox{padding-right:28px;}'
        'QSpinBox::up-button,QDoubleSpinBox::up-button{subcontrol-origin:border;subcontrol-position:top right;width:24px;border:0;border-top-right-radius:9px;background:transparent;}'
        'QSpinBox::down-button,QDoubleSpinBox::down-button{subcontrol-origin:border;subcontrol-position:bottom right;width:24px;border:0;border-bottom-right-radius:9px;background:transparent;}'
        f'QSpinBox::up-button:hover,QDoubleSpinBox::up-button:hover,QSpinBox::down-button:hover,QDoubleSpinBox::down-button:hover{{background:{hover};}}'
        f'QSpinBox::up-arrow,QDoubleSpinBox::up-arrow{{image:url("{up}");width:12px;height:12px;}}'
        f'QSpinBox::down-arrow,QDoubleSpinBox::down-arrow{{image:url("{down}");width:12px;height:12px;}}'
        'QComboBox{padding-right:28px;}'
        'QComboBox::drop-down{subcontrol-origin:padding;subcontrol-position:center right;width:26px;border:0;background:transparent;}'
        f'QComboBox::down-arrow{{image:url("{down}");width:12px;height:12px;}}'
        f'QComboBox::down-arrow:on{{image:url("{up}");}}'
    )

# --- Icon themes -------------------------------------------------------------
def list_icon_themes():
    """Installed icon themes that contain icons (cursor-only themes skipped)."""
    names={}
    for root in [Path.home()/'.local/share/icons', Path.home()/'.icons', Path('/usr/local/share/icons'), Path('/usr/share/icons')]:
        try:
            entries=list(root.iterdir())
        except Exception:
            continue
        for d in entries:
            index=d/'index.theme'
            if d.name in names or d.name.casefold() == 'default' or not index.is_file():
                continue
            try:
                text=index.read_text(encoding='utf-8', errors='ignore')
            except Exception:
                continue
            if re.search(r'^\s*Directories\s*=\s*\S', text, re.M) is None:
                continue
            if re.search(r'^\s*Hidden\s*=\s*true', text, re.M | re.I):
                continue
            label=re.search(r'^\s*Name\s*=\s*(.+)$', text, re.M)
            names[d.name]=(label.group(1).strip() if label else d.name)
    return sorted(names.items(), key=lambda item: item[1].casefold())

def _real_file(path):
    """The file a settings path points to: a symbolic link (dotfiles kept in
    another folder) stays a link, its target file is changed."""
    path=Path(path)
    try:
        if path.is_symlink():
            return Path(os.path.realpath(path))
    except OSError:
        pass
    return path

def _write_atomic_text(path, text):
    path=Path(path)
    tmp=path.with_suffix(path.suffix+'.eduka-tmp')
    tmp.write_text(text, encoding='utf-8'); os.replace(tmp, path)

def _set_ini_value(path, section, key, value):
    path=_real_file(path); path.parent.mkdir(parents=True, exist_ok=True)
    lines=path.read_text(encoding='utf-8', errors='ignore').splitlines() if path.exists() else []
    out=[]; in_section=False; done=False; seen_section=False
    for line in lines:
        stripped=line.strip()
        if stripped.startswith('[') and stripped.endswith(']'):
            if in_section and not done:
                out.append(f'{key}={value}'); done=True
            in_section = stripped == f'[{section}]'
            seen_section = seen_section or in_section
        elif in_section and re.match(r'\s*%s\s*=' % re.escape(key), line):
            if not done:
                out.append(f'{key}={value}'); done=True
            continue
        out.append(line)
    if not done:
        if not seen_section:
            if out and out[-1].strip():
                out.append('')
            out.append(f'[{section}]')
        out.append(f'{key}={value}')
    _write_atomic_text(path, '\n'.join(out)+'\n')

def _get_ini_value(path, section, key, default=None):
    try:
        lines=Path(path).read_text(encoding='utf-8', errors='ignore').splitlines()
    except Exception:
        return default
    in_section=False
    for line in lines:
        stripped=line.strip()
        if stripped.startswith('[') and stripped.endswith(']'):
            in_section = stripped == f'[{section}]'
        elif in_section:
            m=re.match(r'\s*%s\s*=\s*(.*)$' % re.escape(key), line)
            if m:
                return m.group(1).strip()
    return default

def _remove_ini_value(path, section, key):
    path=_real_file(path)
    if not path.exists():
        return
    out=[]; in_section=False; removed=False
    for line in path.read_text(encoding='utf-8', errors='ignore').splitlines():
        stripped=line.strip()
        if stripped.startswith('[') and stripped.endswith(']'):
            in_section = stripped == f'[{section}]'
        elif in_section and re.match(r'\s*%s\s*=' % re.escape(key), line):
            removed=True
            continue
        out.append(line)
    if removed:
        _write_atomic_text(path, '\n'.join(out)+'\n')

DARK_PALETTE = {
    # LXQt's Qt platform plugin reads these from lxqt.conf [Palette].
    'window_color': '#2c2c2c', 'base_color': '#212121', 'highlight_color': '#26a69a',
    'window_text_color': '#ffffff', 'text_color': '#ffffff', 'highlighted_text_color': '#ffffff',
    'link_color': '#4db6ac', 'link_visited_color': '#80cbc4',
}
LOW_PALETTE = {
    # Yaru-remix colors: porcelain surfaces, jet text, blue accent.
    'window_color': '#f7f7f7', 'base_color': '#ffffff', 'highlight_color': '#315bef',
    'window_text_color': '#3d3d3d', 'text_color': '#3d3d3d', 'highlighted_text_color': '#ffffff',
    'link_color': '#315bef', 'link_visited_color': '#5d5d5d',
}
MULTI_PALETTE = {
    # Graphite light (vinceliuice, GPL-3.0): white and gray surfaces, near-black text.
    'window_color': '#f5f5f5', 'base_color': '#ffffff', 'highlight_color': '#5b6ee1',
    'window_text_color': '#212121', 'text_color': '#212121', 'highlighted_text_color': '#ffffff',
    'link_color': '#1e88e5', 'link_visited_color': '#8e24aa',
}
LIGHT_PALETTE = {
    # Readable light colors for Qt programs (pcmanfm-qt desktop menu, LXQt
    # dialogs) with the light Eduka themes.
    'window_color': '#eff1f1', 'base_color': '#ffffff', 'highlight_color': '#00a879',
    'window_text_color': '#1f2d2a', 'text_color': '#1f2d2a', 'highlighted_text_color': '#ffffff',
    'link_color': '#00785a', 'link_visited_color': '#5b6e69',
}
PASTEL_PALETTE = {
    'window_color': '#eef4fa', 'base_color': '#fcfdff', 'highlight_color': '#3b87d4',
    'window_text_color': '#22364a', 'text_color': '#22364a', 'highlighted_text_color': '#ffffff',
    'link_color': '#2c72ba', 'link_visited_color': '#5b6c7d',
}
LIQUID_PALETTE = {
    'window_color': '#eef3f7', 'base_color': '#ffffff', 'highlight_color': '#1e9bd7',
    'window_text_color': '#1c2b33', 'text_color': '#1c2b33', 'highlighted_text_color': '#ffffff',
    'link_color': '#126f9c', 'link_visited_color': '#5a6b75',
}
TRANS_PALETTE = dict(DARK_PALETTE, **{'window_color': '#1e1e1e', 'base_color': '#171717', 'highlight_color': '#6c6c6c',
                                       'window_text_color': '#f2f2f2', 'text_color': '#f2f2f2', 'link_color': '#d9d9d9', 'link_visited_color': '#a0a0a0'})
THEME_BACKUP = BASE_CONFIG/'desktop-theme-backup.json'

def _contrast(a, b):
    """WCAG contrast ratio of two colors (1 = same, 21 = black on white)."""
    from PyQt5.QtGui import QColor
    def lum(c):
        c=QColor(c)
        if not c.isValid(): return None
        ch=[]
        for v in (c.redF(), c.greenF(), c.blueF()):
            ch.append(v/12.92 if v <= 0.03928 else ((v+0.055)/1.055)**2.4)
        return 0.2126*ch[0]+0.7152*ch[1]+0.0722*ch[2]
    la, lb=lum(a), lum(b)
    if la is None or lb is None: return 21.0
    hi, lo=max(la, lb), min(la, lb)
    return (hi+0.05)/(lo+0.05)

def repair_qt_palette():
    """Qt programs read their colors from lxqt.conf [Palette]. If text and
    background ended up (almost) the same color — for example white text on a
    white menu after a theme was changed — write a complete, readable palette
    for the current theme. Returns True when something was repaired."""
    lxqt=_home('.config','lxqt','lxqt.conf')
    def get(key):
        for path in (lxqt, Path('/etc/xdg/lxqt/lxqt.conf'), Path('/usr/share/lxqt/lxqt.conf')):
            v=_get_ini_value(path, 'Palette', key)
            if v: return v.strip('"')
        return None
    pairs=[('window_color', 'window_text_color'), ('base_color', 'text_color'), ('highlight_color', 'highlighted_text_color')]
    bad=False; known=False
    for bg, fg in pairs:
        b, f=get(bg), get(fg)
        if b or f: known=True
        if b and f and _contrast(b, f) < 3.0: bad=True
    # Only one of a pair set: Qt mixes it with its default, which can be unreadable.
    if not bad and known:
        for bg, fg in pairs[:2]:
            b, f=get(bg), get(fg)
            if bool(b) != bool(f):
                bad=True
    if not bad:
        return False
    theme=current_theme()
    palette=SYSTEM_THEMES[theme][2] if theme in SYSTEM_THEMES else LIGHT_PALETTE
    for key, value in palette.items():
        _set_ini_value(lxqt, 'Palette', key, value)
    return True
DESKTOP_DARK_THEME = 'Edukasaun-Dark'
# Eduka theme -> (GTK theme, prefer dark, Qt palette, window border theme)
# 1.1.28: the Eduka themes are Qt/LXQt themes. Qt and LXQt programs get the
# Eduka colors (LXQt palette, Fusion) and the window borders; no GTK theme is
# installed any more, GTK programs use the Adwaita that comes with GTK, light
# or dark with the theme (no GTK theme of an older version is left to break).
GTK_FALLBACK = 'Adwaita'
SYSTEM_THEMES = {
    THEME_PASTEL: (GTK_FALLBACK, False, PASTEL_PALETTE, 'Eduka-Pastel'),
    THEME_DEFAULT: (GTK_FALLBACK, False, LIGHT_PALETTE, 'Eduka-Default'),
    THEME_LIQUID: (GTK_FALLBACK, False, LIQUID_PALETTE, 'Eduka-Liquid'),
    THEME_DARK: (GTK_FALLBACK, True, DARK_PALETTE, 'Edukasaun-Dark'),
    THEME_TRANSPARENT: (GTK_FALLBACK, True, TRANS_PALETTE, 'Eduka-Transparan'),
    THEME_LOW: (GTK_FALLBACK, False, LOW_PALETTE, 'Eduka-Low'),
    THEME_MULTI: (GTK_FALLBACK, False, MULTI_PALETTE, 'Eduka-MultiColor'),
}

def _home(*parts):
    return Path.home().joinpath(*parts)

def _running_openbox_config():
    """--config-file of the Openbox this account runs, if it got one."""
    uid=os.getuid()
    for d in Path('/proc').iterdir():
        if not d.name.isdigit(): continue
        try:
            if (d/'comm').read_text().strip() != 'openbox' or d.stat().st_uid != uid: continue
            args=[a.decode('utf-8', 'ignore') for a in (d/'cmdline').read_bytes().split(b'\0')]
        except Exception:
            continue
        for i, a in enumerate(args):
            if a == '--config-file' and i+1 < len(args): return Path(os.path.expanduser(args[i+1]))
            if a.startswith('--config-file='): return Path(os.path.expanduser(a.split('=', 1)[1]))
        return None
    return None

def _openbox_rc_files(create=False):
    """The Openbox files that name the window border theme: the one the
    running Openbox reads (LXQt 1.x and 2.x start it without --config-file,
    so ~/.config/openbox/rc.xml) and an lxqt-rc.xml of older LXQt versions
    or earlier Eduka versions."""
    folder=_home('.config','openbox')
    main=_running_openbox_config() or folder/'rc.xml'
    if not main.exists() and create and shutil.which('openbox'):
        # Without a file of its own Openbox uses the system one, which the
        # border theme cannot change: start from it (or from lxqt-rc.xml,
        # which keeps the person's own key bindings).
        for src in (folder/'lxqt-rc.xml', Path('/etc/xdg/openbox/rc.xml'), Path('/usr/share/lxqt/openbox/rc.xml')):
            if src.is_file():
                try:
                    main.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(src, main)
                except Exception:
                    pass
                break
    return list(dict.fromkeys(f for f in (main, folder/'lxqt-rc.xml') if f.is_file()))

def _openbox_theme(path):
    try:
        m=re.search(r'<theme>.*?<name>([^<]*)</name>', path.read_text(encoding='utf-8', errors='ignore'), re.S)
        return m.group(1).strip() if m else None
    except Exception:
        return None

def _set_openbox_theme(paths, name):
    changed=False
    for path in paths:
        try:
            text=path.read_text(encoding='utf-8', errors='ignore')
            new=re.sub(r'(<theme>.*?<name>)[^<]*(</name>)', lambda m: m.group(1)+name+m.group(2), text, count=1, flags=re.S)
            if new != text:
                path.write_text(new, encoding='utf-8'); changed=True
        except Exception:
            pass
    if changed and shutil.which('openbox'):
        safe_popen(['openbox','--reconfigure'])

def _xfwm4_theme():
    if shutil.which('xfconf-query') is None:
        return None
    try:
        out=subprocess.run(['xfconf-query','-c','xfwm4','-p','/general/theme'], capture_output=True, text=True, timeout=2)
        return out.stdout.strip() or None if out.returncode == 0 else None
    except Exception:
        return None

def _xfwm4_get(prop):
    if shutil.which('xfconf-query') is None:
        return None
    try:
        out=subprocess.run(['xfconf-query','-c','xfwm4','-p',prop], capture_output=True, text=True, timeout=2)
        return out.stdout.strip() or None if out.returncode == 0 else None
    except Exception:
        return None

def _xfwm4_set(prop, kind, value):
    if shutil.which('xfconf-query'):
        safe_popen(['xfconf-query','-c','xfwm4','-p',prop,'-n','-t',kind,'-s',str(value)])

def _set_xfwm4_theme(name):
    if shutil.which('xfconf-query'):
        # -n -t string: also creates the property when xfwm4 never stored one.
        safe_popen(['xfconf-query','-c','xfwm4','-p','/general/theme','-n','-t','string','-s',name])

def follow_icon_theme_name(dark):
    """The Papirus variant that goes with a light or a dark theme. Papirus-
    Light has dark status icons (Wi-Fi, sound, battery) for a light panel;
    plain Papirus draws them light gray, for dark panels, which made them
    almost invisible on the light Eduka-Panel."""
    if dark:
        return 'Papirus-Dark'
    return 'Papirus-Light' if _theme_exists('Papirus-Light') else 'Papirus'

def _follow_icon_theme(dark):
    """One icon style everywhere: with the theme, Papirus-Light (light themes)
    or Papirus-Dark (dark themes) for LXQt, GTK and Eduka — unless the person
    chose another icon theme in Eduka-Settings (icon_theme_follow off)."""
    try:
        if not read_desktop_config().get('icon_theme_follow', True): return False
        want=follow_icon_theme_name(dark)
        if not _theme_exists(want): return False
        lxqt=_home('.config', 'lxqt', 'lxqt.conf')
        gtk=[_home('.config', g, 'settings.ini') for g in ('gtk-3.0', 'gtk-4.0')]
        if _get_ini_value(lxqt, 'General', 'icon_theme') == want and all(_get_ini_value(g, 'Settings', 'gtk-icon-theme-name') == want for g in gtk):
            return False
        return set_icon_theme(want)
    except Exception:
        return False

_GSETTINGS_DONE = {}

def _sync_gsettings(gtk_name, dark=False):
    """The GNOME interface keys (dconf), like LXQt Appearance writes them:
    GTK 4 / libadwaita, Electron and Flatpak programs (xdg-desktop-portal)
    read the theme, dark mode, icons and cursor from there."""
    if not shutil.which('gsettings'):
        return
    want={'gtk-theme': gtk_name, 'color-scheme': 'prefer-dark' if dark else 'default'}
    icons=_get_ini_value(_home('.config', 'lxqt', 'lxqt.conf'), 'General', 'icon_theme')
    if icons: want['icon-theme']=icons.strip('"')
    cursor=current_cursor_theme()
    if cursor: want['cursor-theme']=cursor
    for key, value in want.items():
        if not value or _GSETTINGS_DONE.get(key) == value:
            continue
        _GSETTINGS_DONE[key]=value
        safe_popen(['gsettings', 'set', 'org.gnome.desktop.interface', key, value])

GTK4_MARK = '/* Eduka-Desktop theme — written by Eduka-Settings, replaced on every theme change */'

def _link_gtk4_theme(name, dark=False):
    """GTK 4 / libadwaita programs ignore gtk-theme-name; they read
    ~/.config/gtk-4.0/gtk.css. Eduka writes a small file that imports the
    theme's GTK 4 style — only when the file is Eduka's own or missing."""
    css=_home('.config', 'gtk-4.0', 'gtk.css')
    src=None
    for base in (Path('/usr/share/themes'), _home('.themes'), _home('.local', 'share', 'themes')):
        for f in (('gtk-dark.css', 'gtk.css') if dark else ('gtk.css',)):
            if (base/name/'gtk-4.0'/f).exists():
                src=base/name/'gtk-4.0'/f; break
        if src: break
    try:
        if css.exists() and GTK4_MARK not in css.read_text(encoding='utf-8', errors='ignore'):
            return False           # the person's own GTK 4 style stays
        if src is None:
            if css.exists(): css.unlink()
            return False
        text=f'{GTK4_MARK}\n@import url("file://{src}");\n'
        if css.exists() and css.read_text(encoding='utf-8', errors='ignore') == text:
            return False
        css.parent.mkdir(parents=True, exist_ok=True)
        css.write_text(text, encoding='utf-8')
        return True
    except Exception:
        return False

def apply_desktop_theme(theme=None):
    """Make the whole desktop follow the Eduka theme.

    Every Eduka theme switches Qt and LXQt applications (LXQt palette with
    Fusion, the LXQt theme) and the window borders (Openbox or xfwm4) to its
    colors; GTK applications get Adwaita, light or dark (1.1.28). The user's
    previous choices are saved the first time and restored for a theme that
    has no system part.
    """
    theme=normalize_theme_style(theme if theme is not None else read_desktop_config().get('theme_style'))
    lxqt=_home('.config','lxqt','lxqt.conf')
    gtk3=_home('.config','gtk-3.0','settings.ini'); gtk4=_home('.config','gtk-4.0','settings.ini')
    gtk2=_home('.gtkrc-2.0')
    if theme in SYSTEM_THEMES:
        gtk_name, prefer_dark, palette, wm_name = SYSTEM_THEMES[theme]
        if not THEME_BACKUP.exists():
            ob=(_openbox_rc_files() or [None])[0]
            backup={
                'gtk3_theme': _get_ini_value(gtk3, 'Settings', 'gtk-theme-name'),
                'gtk3_dark': _get_ini_value(gtk3, 'Settings', 'gtk-application-prefer-dark-theme'),
                'gtk4_theme': _get_ini_value(gtk4, 'Settings', 'gtk-theme-name'),
                'gtk4_dark': _get_ini_value(gtk4, 'Settings', 'gtk-application-prefer-dark-theme'),
                'gtk2': gtk2.read_text(encoding='utf-8', errors='ignore') if gtk2.exists() else None,
                'palette': {k: _get_ini_value(lxqt, 'Palette', k) for k in DARK_PALETTE},
                'openbox': _openbox_theme(ob) if ob else None,
                'xfwm4': _xfwm4_theme(),
                'xfwm4_compositing': _xfwm4_get('/general/use_compositing'),
                'xfwm4_dock_shadow': _xfwm4_get('/general/show_dock_shadow'),
            }
            write_json(THEME_BACKUP, backup)
        # Only changed values are written: Eduka-Panel watches these files.
        for path in (gtk3, gtk4):
            for key, value in (('gtk-theme-name', gtk_name), ('gtk-application-prefer-dark-theme', 'true' if prefer_dark else 'false')):
                if _get_ini_value(path, 'Settings', key) != value:
                    _set_ini_value(path, 'Settings', key, value)
        old2=gtk2.read_text(encoding='utf-8', errors='ignore') if gtk2.exists() else ''
        lines=[l for l in old2.splitlines() if not l.strip().startswith('gtk-theme-name')]
        # GTK 2 has no built-in Adwaita: name it only when it is installed.
        if Path('/usr/share/themes', gtk_name, 'gtk-2.0').is_dir():
            lines.append(f'gtk-theme-name="{gtk_name}"')
        if lines and '\n'.join(lines)+'\n' != old2:
            gtk2.write_text('\n'.join(lines)+'\n', encoding='utf-8')
        elif not lines and gtk2.exists() and old2.strip():
            gtk2.write_text('', encoding='utf-8')
        palette=dict(palette)
        accent=custom_accent() if theme != THEME_MULTI else ''
        if accent:
            # The chosen accent color also marks selections in Qt programs.
            palette.update(highlight_color=accent, link_color=accent)
        for key, value in palette.items():
            if _get_ini_value(lxqt, 'Palette', key) != value:
                _set_ini_value(lxqt, 'Palette', key, value)
        # Fusion draws exactly these colors (other Qt styles may ignore them,
        # which gave white text on white menus).
        if (_get_ini_value(lxqt, 'Qt', 'style') or '').lower() not in ('fusion', 'kvantum', 'kvantum-dark'):
            _set_ini_value(lxqt, 'Qt', 'style', 'Fusion')
        lxqt_theme='dark' if prefer_dark else 'light'
        if Path('/usr/share/lxqt/themes', lxqt_theme).is_dir() and _get_ini_value(lxqt, 'General', 'theme') != lxqt_theme:
            _set_ini_value(lxqt, 'General', 'theme', lxqt_theme)
        _link_gtk4_theme(gtk_name, prefer_dark)
        _follow_icon_theme(prefer_dark)
        _sync_gsettings(gtk_name, prefer_dark)
        ob=[f for f in _openbox_rc_files(create=True) if _openbox_theme(f) != wm_name]
        if ob: _set_openbox_theme(ob, wm_name)
        if shutil.which('xfwm4'):
            xf=_xfwm4_theme()
            xfwm4_used=xf is not None or _process_running('xfwm4')
            # Also when xfwm4 never stored a theme (it then uses "Default").
            if xf != wm_name and xfwm4_used:
                _set_xfwm4_theme(wm_name)
                # The low theme also switches xfwm4's compositor off.
                _xfwm4_set('/general/use_compositing', 'bool', 'false' if theme == THEME_LOW else 'true')
            # xfwm4 draws a square shadow under dock windows, also see-through
            # ones: dark corners around the rounded Eduka-Panel. Eduka-Panel is
            # the only dock of an Eduka-Desktop session.
            if xfwm4_used and _xfwm4_get('/general/show_dock_shadow') != 'false':
                _xfwm4_set('/general/show_dock_shadow', 'bool', 'false')
        # 1.2.20: Merkadu, Gallery, Photo, Xanara and Taca (SDE) follow too.
        try:
            import eduka_sde
            eduka_sde.follow_theme(theme)
        except Exception:
            pass
        return True
    if not THEME_BACKUP.exists():
        return False
    try:
        backup=json.loads(THEME_BACKUP.read_text(encoding='utf-8'))
    except Exception:
        backup={}
    for path, tkey, dkey in ((gtk3, 'gtk3_theme', 'gtk3_dark'), (gtk4, 'gtk4_theme', 'gtk4_dark')):
        if backup.get(tkey): _set_ini_value(path, 'Settings', 'gtk-theme-name', backup[tkey])
        else: _remove_ini_value(path, 'Settings', 'gtk-theme-name')
        if backup.get(dkey): _set_ini_value(path, 'Settings', 'gtk-application-prefer-dark-theme', backup[dkey])
        else: _remove_ini_value(path, 'Settings', 'gtk-application-prefer-dark-theme')
    if backup.get('gtk2') is not None:
        gtk2.write_text(backup['gtk2'], encoding='utf-8')
    elif gtk2.exists():
        lines=[l for l in gtk2.read_text(encoding='utf-8', errors='ignore').splitlines() if not l.strip().startswith('gtk-theme-name')]
        gtk2.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    for key in DARK_PALETTE:
        old=(backup.get('palette') or {}).get(key)
        if old: _set_ini_value(lxqt, 'Palette', key, old)
        else: _remove_ini_value(lxqt, 'Palette', key)
    if backup.get('openbox'): _set_openbox_theme(_openbox_rc_files(), backup['openbox'])
    if backup.get('xfwm4'): _set_xfwm4_theme(backup['xfwm4'])
    if backup.get('xfwm4_compositing'): _xfwm4_set('/general/use_compositing', 'bool', backup['xfwm4_compositing'])
    if backup.get('xfwm4_dock_shadow'): _xfwm4_set('/general/show_dock_shadow', 'bool', backup['xfwm4_dock_shadow'])
    try: THEME_BACKUP.unlink()
    except Exception: pass
    try: repair_qt_palette()
    except Exception: pass
    return True

# ---------------------------------------------------------------------------
# Languages. Eduka follows the system language chosen at boot (live) or by
# the installer (locales, LANG), or the language an account chooses in
# Eduka-Settings → Language & Startup (1.2.7: any installed locale).
# 1.2.8: Tetun comes with its official Debian language package (a locale like
# any other); Eduka no longer adds Tetun to the list or sets LANGUAGE=tet:pt,
# and keeps its Tetun translation for a session in Tetun.
# Catalogs: /usr/share/edukasaun-desktop/i18n/<lang>.json {"English": "..."}.
# ---------------------------------------------------------------------------
I18N_DIRS = [Path('/usr/share/edukasaun-desktop/i18n'),
             Path(__file__).resolve().parents[2]/'share'/'edukasaun-desktop'/'i18n']
# A language code: a locale like pt_PT, id_ID, fil_PH, or a language alone.
LANGUAGE_CODE = re.compile(r'[a-z]{2,3}(?:_[A-Z]{2})?')
_INSTALLED = {}

def installed_languages():
    """[(code, name in that language)] of the languages this computer can
    show (`locale -a`, UTF-8)."""
    if 'list' in _INSTALLED:
        return _INSTALLED['list']
    codes = []
    try:
        out = subprocess.run(['locale', '-a'], capture_output=True, text=True, timeout=5).stdout
    except Exception:
        out = ''
    for line in out.splitlines():
        m = re.fullmatch(r'([a-z]{2,3}(?:_[A-Z]{2})?)\.(?:utf8|UTF-8)', line.strip())
        if m and m.group(1) not in codes:
            codes.append(m.group(1))
    out_list = []
    for code in codes:
        out_list.append((code, language_name(code)))
    out_list.sort(key=lambda x: x[1].casefold())
    _INSTALLED['list'] = out_list
    return out_list

# The usual names where Qt's differ ("American English", "Indonesia"); Qt
# does not know Tetun.
LANGUAGE_NAMES = {'en': 'English', 'id': 'Bahasa Indonesia', 'ms': 'Bahasa Melayu', 'tl': 'Filipino', 'fil': 'Filipino'}

def language_name(code):
    """The name of a language in itself: 'Português (Portugal)', 'Tetun'."""
    if code.split('_')[0] == 'tet':
        return 'Tetun'
    try:
        from PyQt5.QtCore import QLocale
        loc = QLocale(code)
        base = code.split('_')[0]
        # The plain name of the language and the country ("Português
        # (Portugal)", not "Português europeu"); Chinese keeps its script.
        name = LANGUAGE_NAMES.get(base) or (loc if base == 'zh' else QLocale(base)).nativeLanguageName()
        if name and '_' in code:
            region = loc.nativeCountryName()
            if region and region.casefold() not in name.casefold():
                name += f' ({region})'
        if name:
            return name[:1].upper() + name[1:]
    except Exception:
        pass
    return code

def eduka_translations():
    """The language codes Eduka itself is translated into (its catalogs)."""
    out = set()
    for d in I18N_DIRS:
        try:
            out |= {f.stem for f in d.glob('*.json')}
        except OSError:
            pass
    return out
CTX = '\x04'      # 'context\x04English' for words that need two translations

STRINGS = {
    'morning': 'Good morning', 'midday': 'midday\x04Good afternoon', 'afternoon': 'Good afternoon',
    'evening': 'Good evening', 'net_off': 'Network not connected', 'net_wifi': 'Connected to Wi-Fi',
    'net_lan': 'Connected by cable (Ethernet)', 'offline': 'Offline', 'lock': 'Lock', 'logout': 'Log Out',
    'restart': 'Restart', 'shutdown': 'Shut Down', 'dnd': 'Do Not Disturb', 'no_notif': 'No new notifications',
}

def system_language():
    """Language of the session: 'pt_BR', 'pt', 'id', 'zh_CN', ... or 'en'."""
    for var in ('LANGUAGE', 'LC_ALL', 'LC_MESSAGES', 'LANG'):
        value=os.environ.get(var, '')
        for part in value.split(':'):
            first=part.split('.')[0].split('@')[0]
            if first and first not in ('C', 'POSIX'):
                return first
    return 'en'

_LANG_CACHE={'stamp': None, 'lang': 'en'}

def ui_language():
    """The language of Eduka: the one chosen in Eduka-Settings → Language &
    Startup (any installed language; it counts at once), otherwise the
    system language."""
    try:
        st=menu_config_path().stat().st_mtime_ns
    except Exception:
        st=None
    if _LANG_CACHE['stamp'] != st or _LANG_CACHE['stamp'] is None:
        try:
            choice=str(read_menu_config().get('language', 'system') or 'system')
        except Exception:
            choice='system'
        _LANG_CACHE['lang']=choice if LANGUAGE_CODE.fullmatch(choice) else system_language()
        _LANG_CACHE['stamp']=st if st is not None else time.time()
    return _LANG_CACHE['lang']

_CATALOGS={}

def _catalog(lang=None):
    lang=lang or ui_language()
    if lang in _CATALOGS:
        return _CATALOGS[lang]
    data={}; patterns=[]
    names=[]
    base=lang.split('_')[0]
    if base != lang: names.append(base)
    names.append(lang)
    for name in names:
        for d in I18N_DIRS:
            path=d/f'{name}.json'
            if path.is_file():
                try:
                    data.update(json.loads(path.read_text(encoding='utf-8')))
                except Exception:
                    pass
                break
    for key, value in data.items():
        if '{' in key:
            rx='^'+re.sub(r'\\\{(\w+)\\\}', lambda m: f'(?P<{m.group(1)}>.+?)', re.escape(key))+'$'
            try: patterns.append((re.compile(rx, re.S), value))
            except re.error: pass
    _CATALOGS[lang]=(data, patterns)
    return _CATALOGS[lang]

_RECORD=os.environ.get('EDUKA_I18N_RECORD')

def _(text, lang=None):
    """Translate an English interface text into the interface language.
    Spaces around the text, a trailing ':' and '&&' are kept as they are."""
    if not isinstance(text, str) or not text.strip():
        return text
    lang=lang or ui_language()
    m=re.match(r'^(\s*)(.*?)(:?)(\s*)$', text, re.S)
    lead, core, colon, trail=m.groups()
    core_key=core.replace('&&', '&')
    if lang.startswith('en') and not _RECORD:
        return text.split(CTX, 1)[-1]
    data, patterns=_catalog(lang)
    out=data.get(core_key)
    if out is None and colon:
        out=data.get(core_key+':')
        if out is not None: colon=''
    if out is None and not colon:
        # Row titles of Eduka-Settings drop the ':' of their catalog text
        # ("Pointer speed" for "Pointer speed:"); before 0.11 they stayed English.
        alt=data.get(core_key+':')
        if alt is not None:
            out=alt.rstrip().rstrip(':：').rstrip()
    if out is None:
        for rx, value in patterns:
            mm=rx.match(core_key)
            if mm:
                try: out=value.format(**{k: _(v, lang) for k, v in mm.groupdict().items()})
                except Exception: out=None
                break
    if out is None:
        if _RECORD and core_key.strip() and not core_key.startswith(('/', 'http')):
            try:
                with open(_RECORD, 'a', encoding='utf-8') as f: f.write(json.dumps(core_key)+'\n')
            except Exception:
                pass
        return text.split(CTX, 1)[-1] if CTX in text else text
    if '&' in core and '&&' in core: out=out.replace('&', '&&')
    return lead+out+colon+trail

def tr(key, lang=None):
    return _(STRINGS.get(key, key), lang)

def greeting_text(hour=None, lang=None):
    """Selamat pagi / siang / sore / malam, Bondia / Botarde / Bonoite, ..."""
    import datetime
    hour=datetime.datetime.now().hour if hour is None else int(hour)
    if 4 <= hour < 11: key='morning'
    elif 11 <= hour < 15: key='midday'
    elif 15 <= hour < 18: key='afternoon'
    else: key='evening'
    return tr(key, lang)

def translate_tree(root):
    """Translate texts set in constructors (QLabel('...'), QPushButton('...'))
    of a window and its children. Later setText() calls are translated by
    install_translations()."""
    if ui_language().startswith('en') and not _RECORD:
        return root
    from PyQt5.QtWidgets import QWidget, QLabel, QAbstractButton, QLineEdit
    widgets=[root]+root.findChildren(QWidget)
    for w in widgets:
        try:
            if isinstance(w, (QLabel, QAbstractButton)) and not w.property('eduka_tr'):
                t=w.text()
                if t: _ORIG['label'](w, _(t)) if isinstance(w, QLabel) else _ORIG['button'](w, _(t))
                w.setProperty('eduka_tr', True)
            if isinstance(w, QLineEdit) and w.placeholderText():
                _ORIG['placeholder'](w, _(w.placeholderText()))
            if w.toolTip(): _ORIG['tooltip'](w, _(w.toolTip()))
            if w.isWindow() and w.windowTitle(): _ORIG['title'](w, _(w.windowTitle()))
        except Exception:
            pass
    return root

_ORIG={}

def wrap_long_texts(root, limit=560):
    """Check boxes and radio buttons cannot wrap their text: a long one made
    its page wider than the window and cut off the right side of the page
    (1.2.7). A text wider than `limit` pixels (already translated) gets line
    breaks between its words. Run it after translate_tree()."""
    from PyQt5.QtWidgets import QCheckBox, QRadioButton
    setter=_ORIG.get('button')
    for cls in (QCheckBox, QRadioButton):
        for w in root.findChildren(cls):
            try:
                t=w.text(); fm=w.fontMetrics()
                if '\n' in t or fm.horizontalAdvance(t) <= limit:
                    continue
                lines, line=[], ''
                for word in t.split(' '):
                    trial=word if not line else line+' '+word
                    if line and fm.horizontalAdvance(trial) > limit:
                        lines.append(line); line=word
                    else:
                        line=trial
                if line: lines.append(line)
                wrapped='\n'.join(lines)
                setter(w, wrapped) if setter else w.setText(wrapped)
            except Exception:
                pass
    return root

def apply_app_palette(app=None):
    """Qt colors of the current Eduka theme for this program, so its dialog
    boxes (messages, file and color choosers, input boxes) look like the
    theme even outside an LXQt session."""
    try:
        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtGui import QPalette, QColor
        app=app or QApplication.instance()
        if app is None: return
        theme=current_theme()
        pal=dict(SYSTEM_THEMES.get(theme, (None, False, LIGHT_PALETTE, None))[2])
        acc=custom_accent() or THEME_ACCENTS.get(theme)
        if acc: pal.update(highlight_color=acc)
        p=QPalette()
        win=QColor(pal['window_color']); base=QColor(pal['base_color']); text=QColor(pal['text_color']); wtext=QColor(pal['window_text_color'])
        dark=win.lightness() < 128
        for role, c in ((QPalette.Window, win), (QPalette.WindowText, wtext), (QPalette.Base, base),
                        (QPalette.AlternateBase, win.lighter(106) if dark else win.darker(103)), (QPalette.Text, text),
                        (QPalette.Button, win.lighter(115) if dark else win), (QPalette.ButtonText, wtext),
                        (QPalette.Highlight, QColor(pal['highlight_color'])), (QPalette.HighlightedText, QColor(pal['highlighted_text_color'])),
                        (QPalette.ToolTipBase, base), (QPalette.ToolTipText, text), (QPalette.Link, QColor(pal['link_color'])),
                        (QPalette.LinkVisited, QColor(pal['link_visited_color'])), (QPalette.BrightText, QColor('#ffffff'))):
            p.setColor(role, c)
        faint=QColor(text); faint.setAlpha(120)
        p.setColor(QPalette.PlaceholderText, faint)
        for role in (QPalette.WindowText, QPalette.Text, QPalette.ButtonText):
            p.setColor(QPalette.Disabled, role, faint)
        app.setPalette(p)
    except Exception:
        pass

def install_translations(app=None):
    """Translate texts the Eduka programs set at run time. Only exact
    interface texts from the catalogs change; names, titles and paths stay."""
    from PyQt5.QtWidgets import QLabel, QAbstractButton, QWidget, QLineEdit, QMenu, QMessageBox, QAction
    round_tooltips(app); install_accent(); apply_app_palette(app)
    if _ORIG:
        return
    _ORIG.update(label=QLabel.setText, button=QAbstractButton.setText, tooltip=QWidget.setToolTip,
                 title=QWidget.setWindowTitle, placeholder=QLineEdit.setPlaceholderText,
                 add_action=QMenu.addAction, add_menu=QMenu.addMenu, action_text=QAction.setText)
    if ui_language().startswith('en') and not _RECORD:
        return
    if ui_language().split('_')[0] == 'tet':
        # Dates in Timor-Leste are written with the Portuguese month names.
        from PyQt5.QtCore import QLocale
        QLocale.setDefault(QLocale(QLocale.Portuguese, QLocale.Portugal))
    QLabel.setText=lambda self, t: _ORIG['label'](self, _(t))
    QAbstractButton.setText=lambda self, t: _ORIG['button'](self, _(t))
    QWidget.setToolTip=lambda self, t: _ORIG['tooltip'](self, _(t))
    QWidget.setWindowTitle=lambda self, t: _ORIG['title'](self, _(t))
    QLineEdit.setPlaceholderText=lambda self, t: _ORIG['placeholder'](self, _(t))
    QAction.setText=lambda self, t: _ORIG['action_text'](self, _(t))
    def _first_str(args):
        args=list(args)
        for i, a in enumerate(args):
            if isinstance(a, str):
                args[i]=_(a); break
        return args
    # Widgets made later with a text, e.g. QLabel('No applications found').
    from PyQt5.QtWidgets import QPushButton, QCheckBox, QRadioButton, QGroupBox
    for cls in (QLabel, QPushButton, QCheckBox, QRadioButton, QGroupBox, QMenu):
        def init(self, *a, _o=cls.__init__, **k):
            _o(self, *_first_str(a), **k)
        cls.__init__=init
    QMenu.addAction=lambda self, *a: _ORIG['add_action'](self, *_first_str(a))
    QMenu.addMenu=lambda self, *a: _ORIG['add_menu'](self, *_first_str(a))
    for name in ('question', 'warning', 'information', 'critical'):
        orig=getattr(QMessageBox, name)
        def wrapped(parent, title, text, *rest, _o=orig):
            return _o(parent, _(title), _(text), *rest)
        setattr(QMessageBox, name, staticmethod(wrapped))
    try:
        from PyQt5.QtCore import QTranslator, QLibraryInfo, QLocale
        if app is not None and not ui_language().startswith('tet'):
            t=QTranslator(app)
            if t.load(QLocale(system_language()), 'qtbase', '_', QLibraryInfo.location(QLibraryInfo.TranslationsPath)):
                app.installTranslator(t)
    except Exception:
        pass

def user_display_name():
    try:
        import pwd
        entry=pwd.getpwuid(os.getuid())
        name=(entry.pw_gecos.split(',')[0] or entry.pw_name).strip()
    except Exception:
        name=os.environ.get('USER', '')
    return name.split()[0].capitalize() if name else ''

CLOCK_STYLES = ('digital', 'analog', 'led')
LED_COLORS = [('#ff3b30', 'Red'), ('#00e676', 'Green'), ('#2196f3', 'Blue'), ('#ffb300', 'Amber'),
              ('#00e5ff', 'Cyan'), ('#e040fb', 'Purple'), ('#ffffff', 'White')]

def clock_settings():
    cfg=read_panel_config()
    style=cfg.get('clock_style', 'digital'); fmt=cfg.get('clock_format', '24h')
    return (style if style in CLOCK_STYLES else 'digital'), (fmt if fmt in ('24h', '12h') else '24h')

def clock_options():
    """Every clock option: style, format, seconds, blinking colon, LED color."""
    cfg=read_panel_config(); style, fmt=clock_settings()
    # One color for every clock face; '' = the theme's own text color
    # (the LED face then uses green).
    color=str(cfg.get('clock_color', '') or '')
    if color and not re.fullmatch(r'#[0-9a-fA-F]{6}', color): color=''
    return {'style': style, 'format': fmt, 'seconds': bool(cfg.get('clock_seconds', False)),
            'blink': bool(cfg.get('clock_blink', False)), 'color': color, 'led_color': color or theme_accent()}

def format_clock(qtime, fmt=None, seconds=False, colon=':'):
    """'14:05' (24 hours) or '2:05 PM' (12 hours); colon=' ' hides the
    separators for a blinking clock (same width with a monospace font)."""
    fmt=fmt or clock_settings()[1]
    if fmt == '12h':
        text=qtime.toString('h:mm:ss AP' if seconds else 'h:mm AP')
    else:
        text=qtime.toString('HH:mm:ss' if seconds else 'HH:mm')
    return text.replace(':', colon) if colon != ':' else text

# ---------------------------------------------------------------- effects
EFFECT_HOVER = [('none', 'None'), ('wave', 'Wave (icon lifts)'), ('glow', 'Glow pulse'), ('slide', 'Slide in'),
                ('pop', 'Pop (icon grows)'), ('bounce', 'Bounce')]
EFFECT_SPEEDS = [(0.6, 'Slow'), (1.0, 'Normal'), (1.6, 'Fast')]
EFFECT_SIZES = [(0.6, 'Small'), (1.0, 'Normal'), (1.5, 'Big')]
TILE_SIZES = [(118, 'Small'), (132, 'Normal'), (150, 'Large')]
EFFECT_LAUNCH = [('none', 'None'), ('bubble', 'Bubbles'), ('zoom-in', 'Zoom in'), ('zoom-out', 'Zoom out'),
                 ('ripple', 'Ripple'), ('bounce', 'Bounce'), ('confetti', 'Confetti'), ('fade', 'Fade')]

def system_memory_gib():
    try:
        for line in Path('/proc/meminfo').read_text(encoding='utf-8').splitlines():
            if line.startswith('MemTotal:'):
                return float(line.split()[1])/(1024*1024)
    except Exception:
        pass
    return 0.0

# ---------------------------------------------------------------- hardware tier
# 1.1.28: Edukasaun Desktop Suite runs on computers from 2010 on. With less
# than 4 GB of memory (or one CPU thread, or no graphics driver) it is the
# "light" desktop: opaque, no compositor in automatic mode, no animations,
# smooth with 2 GB. Transparency, glass and effects need the "full" tier:
# 4 GB or more (the kernel shows about 3.6 GiB), two CPU threads and a
# graphics chip with its own driver. Eduka-Settings → Performance shows the
# tier and can force it ('hardware_tier': auto | light | full).
TIER_MEMORY_GIB = 3.5
PLAIN_FRAMEBUFFERS = {'simpledrm', 'simple-framebuffer', 'efifb', 'vesafb', 'vga16fb', 'offb', 'ofdrm'}
_TIER = {}

def graphics_driver_names():
    """The drivers of the graphics chips (i915, amdgpu, radeon, nouveau,
    nvidia, the virtual cards of virtual machines); [] when unknown."""
    try:
        import eduka_gpu
        return [c['driver'] for c in eduka_gpu.gpus()]
    except Exception:
        return []

def graphics_ok():
    drivers=graphics_driver_names()
    if not drivers:
        return True                      # nothing known (no DRM): not held against it
    return any(d and d not in PLAIN_FRAMEBUFFERS for d in drivers)

def hardware_info():
    """{'memory': GiB, 'threads': n, 'graphics': [drivers], 'auto': tier the
    computer gets by itself, 'tier': tier in force}."""
    if 'info' not in _TIER:
        mem=system_memory_gib(); threads=max(1, int(os.cpu_count() or 1)); drivers=graphics_driver_names()
        auto='full' if mem >= TIER_MEMORY_GIB and threads >= 2 and graphics_ok() else 'light'
        _TIER['info']={'memory': mem, 'threads': threads, 'graphics': drivers, 'auto': auto}
    info=dict(_TIER['info'])
    try:
        chosen=str(peek_desktop_config().get('hardware_tier') or 'auto')
    except Exception:
        chosen='auto'
    info['choice']=chosen if chosen in ('auto', 'light', 'full') else 'auto'
    info['tier']=info['auto'] if info['choice'] == 'auto' else info['choice']
    return info

def hardware_tier():
    """'light' or 'full' (see above)."""
    return hardware_info()['tier']

def effects_capability():
    """(memory GiB, CPU threads, allowed). Animated effects need the full
    tier (4 GB of memory, a graphics driver) and four CPU threads."""
    info=hardware_info()
    return info['memory'], info['threads'], info['tier'] == 'full' and (info['threads'] >= 4 or info['choice'] == 'full')

def effects_settings():
    """Effects in force: off unless the user enabled them, the computer is
    strong enough and the theme is not Eduka-Low-Theme."""
    cfg=read_desktop_config()
    on=bool(cfg.get('effects_enabled', False)) and effects_capability()[2] and current_theme() != THEME_LOW \
        and not cfg.get('visual_accessibility', False)
    hover=cfg.get('effect_hover', 'wave'); launch=cfg.get('effect_launch', 'bubble')
    def num(key, default, lo, hi):
        try: return max(lo, min(hi, float(cfg.get(key, default))))
        except Exception: return default
    return {'enabled': on, 'hover': hover if on else 'none', 'launch': launch if on else 'none',
            'speed': num('effect_speed', 1.0, 0.4, 2.0), 'size': num('effect_size', 1.0, 0.4, 2.0),
            'random': bool(cfg.get('effect_random', False)) and on, 'tile': int(num('tile_size', 132, 110, 170))}

# ---------------------------------------------------------------- panel position
PANEL_POSITIONS = ('Bottom', 'Top', 'Left', 'Right')
# Shape of Eduka-Panel (Eduka-Settings → Eduka-Panel, or right-click the panel).
PANEL_STYLES = [('full', 'Long (whole edge)'), ('floating', 'Floating bar'), ('short', 'Short (centered)'), ('dock', 'Dock (fits its icons)')]

def panel_style_preview(style, w=96, h=60, accent='#00a879', dark=False):
    """Small picture of a screen with the panel in that shape."""
    from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen
    from PyQt5.QtCore import Qt, QRectF
    pix=QPixmap(w, h); pix.fill(Qt.transparent)
    p=QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor('#7a8f89'), 1.5)); p.setBrush(QColor('#2f3b38' if dark else '#e9f2ee')); p.drawRoundedRect(QRectF(2, 2, w-4, h-4), 6, 6)
    bar=QColor('#ffffff' if not dark else '#505a57'); bar.setAlpha(235)
    if style == 'full': r=QRectF(3, h-13, w-6, 10); rad=0
    elif style == 'short': r=QRectF(w*0.2, h-15, w*0.6, 9); rad=4.5
    elif style == 'dock': r=QRectF(w*0.32, h-17, w*0.36, 11); rad=5
    else: r=QRectF(8, h-15, w-16, 9); rad=4.5
    p.setPen(QPen(QColor(0, 0, 0, 50), 1)); p.setBrush(bar); p.drawRoundedRect(r, rad, rad)
    p.setPen(Qt.NoPen); p.setBrush(QColor(accent))
    if style == 'dock':
        for i in range(4): p.drawRoundedRect(QRectF(r.x()+4+i*(r.width()-8)/4, r.y()+2.5, (r.width()-8)/4-2, r.height()-5), 1.5, 1.5)
    else:
        p.drawRoundedRect(QRectF(r.x()+3, r.y()+2, 12, r.height()-4), 2, 2)
        p.setBrush(QColor('#7a8f89')); p.drawRoundedRect(QRectF(r.right()-14, r.y()+2, 11, r.height()-4), 2, 2)
    p.end()
    return pix

# The ends of Eduka-Panel (0.11 RC3): oval as before, rounded or square.
PANEL_CORNERS = [('round', 'Oval'), ('soft', 'Rounded'), ('square', 'Square')]

def panel_corner_preview(corners, w=96, h=40, accent='#00a879', dark=False):
    """Small picture of a floating panel with oval, rounded or square ends."""
    from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen
    from PyQt5.QtCore import Qt, QRectF
    pix=QPixmap(w, h); pix.fill(Qt.transparent)
    p=QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    r=QRectF(4, h/2-9, w-8, 18)
    rad={'round': 9, 'soft': 5, 'square': 0.5}.get(corners, 9)
    bar=QColor('#ffffff' if not dark else '#505a57')
    p.setPen(QPen(QColor('#7a8f89'), 1.4)); p.setBrush(bar); p.drawRoundedRect(r, rad, rad)
    p.setPen(Qt.NoPen); p.setBrush(QColor(accent))
    srad={'round': 5, 'soft': 3, 'square': 1}.get(corners, 5)
    p.drawRoundedRect(QRectF(r.x()+4, r.y()+3.5, 20, r.height()-7), srad, srad)
    p.setBrush(QColor('#7a8f89')); p.drawRoundedRect(QRectF(r.right()-22, r.y()+4, 18, r.height()-8), srad, srad)
    p.end()
    return pix

def panel_corners(cfg=None):
    value=str((cfg or read_panel_config()).get('panel_corners', 'round'))
    return value if value in dict(PANEL_CORNERS) else 'round'

def panel_corner_radius(corners, width, height):
    """Radius of the panel ends in pixels."""
    full=int(min(width, height)/2.3)
    return {'soft': min(12, full), 'square': 0}.get(corners, full)

def panel_style(cfg=None):
    value=str((cfg or read_panel_config()).get('panel_style', 'floating'))
    return value if value in dict(PANEL_STYLES) else 'floating'

def panel_position(cfg=None):
    value=str((cfg or read_panel_config()).get('position', 'Bottom')).capitalize()
    return value if value in PANEL_POSITIONS else 'Bottom'

# Display mode of Eduka-Panel (1.2.2): always on the screen, hidden until the
# pointer reaches its screen edge, or hidden only while a window would cover
# it. The hidden modes give the screen edge to the programs (no reserved
# space), so a maximized program uses the whole screen.
PANEL_HIDE_MODES = [('show', 'Always show'), ('hide', 'Always hide'), ('smart', 'Smart hide')]

def panel_hide_mode(cfg=None):
    value=str((cfg or read_panel_config()).get('hide_mode', 'show'))
    return value if value in dict(PANEL_HIDE_MODES) else 'show'

def panel_hide_preview(mode, w=96, h=60, accent='#00a879', dark=False):
    """Small picture of the display mode: the panel below a window, a
    program over the whole screen with the panel waiting at the edge (dashed),
    or a program that covers only the panel's place."""
    from PyQt5.QtGui import QPixmap, QPainter, QColor, QPen, QPainterPath
    from PyQt5.QtCore import Qt, QRectF, QPointF
    pix=QPixmap(w, h); pix.fill(Qt.transparent)
    p=QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor('#7a8f89'), 1.5)); p.setBrush(QColor('#2f3b38' if dark else '#e9f2ee')); p.drawRoundedRect(QRectF(2, 2, w-4, h-4), 6, 6)
    win=QColor('#ffffff' if not dark else '#5b6764'); title=QColor(accent); title.setAlpha(170)
    bar=QRectF(12, h-13, w-24, 8)
    if mode == 'show':
        p.setPen(QPen(QColor('#9fb1ab'), 1)); p.setBrush(win); p.drawRoundedRect(QRectF(14, 9, w-28, h-26), 3, 3)
        p.setPen(Qt.NoPen); p.setBrush(title); p.drawRoundedRect(QRectF(14, 9, w-28, 5), 2, 2)
        p.setBrush(QColor(accent)); p.drawRoundedRect(bar, 4, 4)
    elif mode == 'smart':
        # Two moments: a small window leaves the panel in place (left); a
        # window over the panel's place sends it away (right).
        half=w/2
        p.setPen(QPen(QColor('#9fb1ab'), 1)); p.setBrush(win); p.drawRoundedRect(QRectF(8, 9, half-18, h-30), 3, 3)
        p.setPen(Qt.NoPen); p.setBrush(title); p.drawRoundedRect(QRectF(8, 9, half-18, 5), 2, 2)
        p.setBrush(QColor(accent)); p.drawRoundedRect(QRectF(8, h-13, half-14, 8), 4, 4)
        p.setPen(QPen(QColor('#9fb1ab'), 1)); p.setBrush(win); p.drawRoundedRect(QRectF(half+4, 6, half-10, h-12), 3, 3)
        p.setPen(Qt.NoPen); p.setBrush(title); p.drawRoundedRect(QRectF(half+4, 6, half-10, 5), 2, 2)
        p.setPen(QPen(QColor(accent), 1.4, Qt.DashLine)); p.setBrush(Qt.NoBrush); p.drawRoundedRect(QRectF(half+6, h-13, half-14, 8), 4, 4)
        p.setPen(QPen(QColor('#9fb1ab'), 1, Qt.DotLine)); p.drawLine(QPointF(half, 6), QPointF(half, h-6))
    else:
        p.setPen(QPen(QColor('#9fb1ab'), 1)); p.setBrush(win)
        p.drawRoundedRect(QRectF(6, 6, w-12, h-12), 3, 3)
        p.setPen(Qt.NoPen); p.setBrush(title)
        p.drawRoundedRect(QRectF(6, 6, w-12, 5), 2, 2)
        pen=QPen(QColor(accent), 1.4, Qt.DashLine); p.setPen(pen); p.setBrush(Qt.NoBrush); p.drawRoundedRect(bar, 4, 4)
        # The pointer at the edge brings the panel back.
        p.setPen(QPen(QColor('#2f3b38' if not dark else '#e9f2ee'), 1.6, Qt.SolidLine, Qt.RoundCap))
        c=QPointF(w/2, h-17); path=QPainterPath(); path.moveTo(c.x()-5, c.y()+3); path.lineTo(c.x(), c.y()-2); path.lineTo(c.x()+5, c.y()+3)
        p.drawPath(path)
    p.end()
    return pix

# ---------------------------------------------------------------- cursor themes
def list_cursor_themes():
    """Installed mouse cursor themes (folders with a cursors/ directory)."""
    names={}
    for root in [Path.home()/'.local/share/icons', Path.home()/'.icons', Path('/usr/local/share/icons'), Path('/usr/share/icons')]:
        try:
            entries=list(root.iterdir())
        except Exception:
            continue
        for d in entries:
            if d.name in names or d.name == 'default' or not (d/'cursors').is_dir():
                continue
            label=d.name
            try:
                m=re.search(r'^\s*Name\s*=\s*(.+)$', (d/'index.theme').read_text(encoding='utf-8', errors='ignore'), re.M)
                if m: label=m.group(1).strip()
            except Exception:
                pass
            names[d.name]=label
    return sorted(names.items(), key=lambda item: item[1].casefold())

def current_cursor_theme():
    for value in (_get_ini_value(Path.home()/'.config/lxqt/session.conf', 'Mouse', 'cursor_theme'),
                  _get_ini_value(Path.home()/'.config/gtk-3.0/settings.ini', 'Settings', 'gtk-cursor-theme-name'),
                  _get_ini_value(Path.home()/'.icons/default/index.theme', 'Icon Theme', 'Inherits')):
        if value:
            return value
    return os.environ.get('XCURSOR_THEME', '')

def current_cursor_size():
    try:
        return int(_get_ini_value(Path.home()/'.config/lxqt/session.conf', 'Mouse', 'cursor_size') or 24)
    except ValueError:
        return 24

def set_cursor_theme(name, size=24):
    """Use a cursor theme everywhere: LXQt, GTK, X resources and the X
    default theme. New windows use it at once; the rest after logging in."""
    name=str(name or '').strip(); size=int(size or 24)
    if not name:
        return False
    try:
        _set_ini_value(Path.home()/'.config/lxqt/session.conf', 'Mouse', 'cursor_theme', name)
        _set_ini_value(Path.home()/'.config/lxqt/session.conf', 'Mouse', 'cursor_size', str(size))
        for gtk in ('gtk-3.0', 'gtk-4.0'):
            _set_ini_value(Path.home()/'.config'/gtk/'settings.ini', 'Settings', 'gtk-cursor-theme-name', name)
            _set_ini_value(Path.home()/'.config'/gtk/'settings.ini', 'Settings', 'gtk-cursor-theme-size', str(size))
        gtk2=Path.home()/'.gtkrc-2.0'
        lines=[l for l in (gtk2.read_text(encoding='utf-8', errors='ignore').splitlines() if gtk2.exists() else []) if not l.strip().startswith(('gtk-cursor-theme-name', 'gtk-cursor-theme-size'))]
        lines+= [f'gtk-cursor-theme-name="{name}"', f'gtk-cursor-theme-size={size}']
        gtk2.write_text('\n'.join(lines)+'\n', encoding='utf-8')
        default=Path.home()/'.icons/default/index.theme'
        default.parent.mkdir(parents=True, exist_ok=True)
        default.write_text(f'[Icon Theme]\nName=Default\nComment=Default cursor theme (Eduka-Settings)\nInherits={name}\n', encoding='utf-8')
        xres=Path.home()/'.Xresources'
        lines=[l for l in (xres.read_text(encoding='utf-8', errors='ignore').splitlines() if xres.exists() else []) if not l.strip().startswith(('Xcursor.theme', 'Xcursor.size'))]
        lines+= [f'Xcursor.theme: {name}', f'Xcursor.size: {size}']
        xres.write_text('\n'.join(lines)+'\n', encoding='utf-8')
    except Exception:
        return False
    if os.environ.get('DISPLAY'):
        if shutil.which('xrdb'):
            try:
                subprocess.run(['xrdb', '-merge', str(Path.home()/'.Xresources')], timeout=3, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
        if shutil.which('xsetroot'):
            env=dict(child_env(), XCURSOR_THEME=name, XCURSOR_SIZE=str(size))
            try:
                subprocess.Popen(['xsetroot', '-cursor_name', 'left_ptr'], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass
    return True

def set_icon_theme(name):
    """Use an icon theme for the whole desktop: LXQt (file manager, dialogs),
    GTK applications and the Eduka components."""
    name=str(name or '').strip()
    if not name:
        return False
    try:
        _set_ini_value(Path.home()/'.config/lxqt/lxqt.conf', 'General', 'icon_theme', name)
        for gtk in ('gtk-3.0', 'gtk-4.0'):
            _set_ini_value(Path.home()/'.config'/gtk/'settings.ini', 'Settings', 'gtk-icon-theme-name', name)
    except Exception:
        return False
    icon_theme_setup(force=True); touch_reload()
    return True

THEME_ACCENTS = {THEME_PASTEL: '#3b87d4', THEME_DEFAULT: '#00a879', THEME_LOW: '#315bef', THEME_LIQUID: '#1e9bd7', THEME_DARK: '#26a69a', THEME_TRANSPARENT: '#6c6c6c', THEME_MULTI: '#5b6ee1'}

# ---------------------------------------------------------------------------
# Accent color. Eduka-Settings → Appearance → Accent color replaces the green
# (or the theme's own accent) everywhere: every Eduka stylesheet passes
# through accentize(), so all greens of the themes follow the choice.
# ---------------------------------------------------------------------------
ACCENT_CHOICES = [
    ('', 'Theme color'), ('#10b981', 'Emerald'), ('#0d9488', 'Teal'), ('#0891b2', 'Cyan'),
    ('#0284c7', 'Sky blue'), ('#2563eb', 'Blue'), ('#4f46e5', 'Indigo'), ('#7c3aed', 'Violet'),
    ('#a21caf', 'Purple'), ('#db2777', 'Pink'), ('#e11d48', 'Rose'), ('#dc2626', 'Red'),
    ('#ea580c', 'Orange'), ('#d97706', 'Amber'), ('#65a30d', 'Lime'), ('#92400e', 'Brown'),
    ('#475569', 'Slate'),
]
# Eduka-Pastel's blue (#3b87d4 and its shades; the mint of older versions
# too) follows the chosen accent as well.
_ACCENT_PRIMARY = ('#00a879', '#26a69a', '#1e9bd7', '#315bef', '#3fa684', '#3b87d4')
_ACCENT_LIGHT = ('#00b683', '#4db6ac', '#14bd8e', '#3fbfa0', '#35aee6', '#4a6ff2', '#5bbf9c', '#6fcaa8', '#5d9fe0', '#73aee6')
_ACCENT_DARK = ('#00946b', '#00966c', '#00916a', '#008f68', '#00785a', '#00805f', '#126f9c', '#2a4fd6', '#2f8f6f', '#3f9a7e', '#2a7d61',
                '#2c72ba', '#3a7cc0', '#25659f')
_ACCENT_STATE = {'stamp': None, 'accent': '', 'rx': None, 'map': {}}

def custom_accent():
    """'#rrggbb' chosen in Eduka-Settings, or '' for the theme's own color."""
    try:
        st=desktop_config_path().stat().st_mtime_ns
    except Exception:
        st=None
    if st != _ACCENT_STATE['stamp'] or st is None:
        try:
            dcfg=read_desktop_config()
            value=str(dcfg.get('accent_color', '') or '')
        except Exception:
            dcfg={}; value=''
        if not re.fullmatch(r'#[0-9a-fA-F]{6}', value): value=''
        if not value and normalize_theme_style(dcfg.get('theme_style')) == THEME_MULTI:
            # Eduka-MultiColor is built on the light look with its own indigo.
            value=THEME_ACCENTS[THEME_MULTI]
        _ACCENT_STATE.update(stamp=st, accent=value.lower(), rx=None, map={})
    return _ACCENT_STATE['accent']

def _shade(hex_color, factor):
    from PyQt5.QtGui import QColor
    c=QColor(hex_color)
    return (c.lighter(factor) if factor > 100 else c.darker(int(10000/factor))).name()

def accentize(text):
    """Replace the built-in accent greens of a stylesheet (hex and rgb()) by
    the chosen accent color. Unchanged when the theme color is used."""
    if not isinstance(text, str) or not text:
        return text
    accent=custom_accent()
    if not accent:
        return text
    if _ACCENT_STATE['rx'] is None:
        from PyQt5.QtGui import QColor
        light=_shade(accent, 118); dark=_shade(accent, 82); deep=_shade(accent, 68)
        c=QColor(accent); d=QColor(deep)
        m={}
        for h in _ACCENT_PRIMARY: m[h]=accent
        for h in _ACCENT_LIGHT: m[h]=light
        for h in _ACCENT_DARK: m[h]=dark
        m['0,168,121']=f'{c.red()},{c.green()},{c.blue()}'
        m['0, 168, 121']=f'{c.red()}, {c.green()}, {c.blue()}'
        m['0,120,90']=f'{d.red()},{d.green()},{d.blue()}'
        for rgb in ('30,155,215', '38,166,154', '49,91,239', '63,166,132', '59,135,212'):
            m[rgb]=m['0,168,121']
        m['77,182,172']=','.join(str(x) for x in (lambda q: (q.red(), q.green(), q.blue()))(QColor(light)))
        _ACCENT_STATE['map']=m
        _ACCENT_STATE['rx']=re.compile('|'.join(re.escape(k) for k in sorted(m, key=len, reverse=True)), re.I)
    m=_ACCENT_STATE['map']
    return _ACCENT_STATE['rx'].sub(lambda mo: m.get(mo.group(0).lower(), mo.group(0)), text)

def _luminance(c):
    def ch(v):
        v=v/255.0
        return v/12.92 if v <= 0.03928 else ((v+0.055)/1.055)**2.4
    return 0.2126*ch(c.red())+0.7152*ch(c.green())+0.0722*ch(c.blue())

def contrast_ratio(a, b):
    """WCAG contrast ratio of two QColors (1 … 21)."""
    la, lb=_luminance(a), _luminance(b)
    return (max(la, lb)+0.05)/(min(la, lb)+0.05)

def readable_color(color, background, minimum=4.5):
    """`color` mixed towards black (light background) or white (dark
    background) until text in it has the contrast `minimum` (WCAG AA: 4.5)."""
    from PyQt5.QtGui import QColor
    c=QColor(color); bg=QColor(background)
    target=QColor('#ffffff') if _luminance(bg) < 0.3 else QColor('#000000')
    for _ in range(20):
        if contrast_ratio(c, bg) >= minimum:
            break
        c=QColor(int(c.red()*0.88+target.red()*0.12), int(c.green()*0.88+target.green()*0.12), int(c.blue()*0.88+target.blue()*0.12))
    return c

def accent_rgb():
    from PyQt5.QtGui import QColor
    c=QColor(theme_accent()); return (c.red(), c.green(), c.blue())

def theme_accent():
    return custom_accent() or THEME_ACCENTS.get(current_theme(), '#00a879')

_STYLE_ORIG={}

# ---------------------------------------------------------------------------
# Agenda of the Action Center calendar: ~/.config/eduka-desktop/agenda.json
#   [{"id": "...", "date": "2026-10-02", "time": "14:30" or "", "text": "...",
#     "alarm": "notify" | "sound" | "blink", "fired": "2026-10-02" or ""}]
# ---------------------------------------------------------------------------
AGENDA_ALARMS = [('notify', 'Notification'), ('sound', 'Notification and alarm sound'), ('blink', 'Blinking notification')]

def agenda_path():
    return BASE_CONFIG/'agenda.json'

def read_agenda():
    try:
        data=json.loads(agenda_path().read_text(encoding='utf-8'))
    except Exception:
        return []
    out=[]
    for e in data if isinstance(data, list) else []:
        if not isinstance(e, dict): continue
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', str(e.get('date', ''))): continue
        t=str(e.get('time', '') or '')
        if t and not re.fullmatch(r'\d{2}:\d{2}', t): t=''
        out.append({'id': str(e.get('id') or f"{e['date']}-{len(out)}"), 'date': e['date'], 'time': t,
                    'text': str(e.get('text', ''))[:200], 'alarm': e.get('alarm') if e.get('alarm') in dict(AGENDA_ALARMS) else 'notify',
                    'fired': str(e.get('fired', '') or '')})
    return sorted(out, key=lambda e: (e['date'], e['time'] or '00:00'))

def write_agenda(items):
    BASE_CONFIG.mkdir(parents=True, exist_ok=True)
    write_json(agenda_path(), list(items))

def add_agenda(date, time_text, text, alarm='notify'):
    items=read_agenda()
    items.append({'id': f'{date}-{int(time.time()*1000)}', 'date': date, 'time': time_text, 'text': text.strip()[:200], 'alarm': alarm, 'fired': ''})
    write_agenda(items)

def remove_agenda(item_id):
    write_agenda([e for e in read_agenda() if e['id'] != item_id])

def alarm_sound_file():
    for f in ('/usr/share/sounds/freedesktop/stereo/alarm-clock-elapsed.oga', '/usr/share/sounds/freedesktop/stereo/complete.oga',
              '/usr/share/sounds/freedesktop/stereo/bell.oga', '/usr/share/sounds/Oxygen-Im-Nudge.ogg'):
        if os.path.exists(f): return f
    return ''

def play_alarm_sound(times=3):
    """Ring a few times with whichever player exists (paplay, pw-play, ogg123)."""
    f=alarm_sound_file()
    if not f: return False
    for player in ('paplay', 'pw-play', 'canberra-gtk-play', 'ogg123'):
        if shutil.which(player):
            arg=['-f', f] if player == 'canberra-gtk-play' else [f]
            script='for i in $(seq 1 "$1"); do shift 0; "$2" "${@:3}" >/dev/null 2>&1 || break; done'
            subprocess.Popen(['bash', '-c', script, 'ring', str(int(times)), player, *arg], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
            return True
    return False

def install_accent():
    """Every stylesheet set by an Eduka program follows the accent color."""
    from PyQt5.QtWidgets import QWidget, QApplication
    if _STYLE_ORIG:
        return
    _STYLE_ORIG.update(widget=QWidget.setStyleSheet, app=QApplication.setStyleSheet)
    QWidget.setStyleSheet=lambda self, qss: _STYLE_ORIG['widget'](self, accentize(qss))
    QApplication.setStyleSheet=lambda self, qss: _STYLE_ORIG['app'](self, accentize(qss))

def round_combo(combo, radius=10):
    """Rounded drop-down list for a QComboBox (needs a compositor; without
    one the list stays square so no black corners appear)."""
    try:
        view=combo.view(); box=view.parentWidget()
        if box is None or not compositor_running():
            return combo
        box.setWindowFlags(box.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        box.setAttribute(Qt.WA_TranslucentBackground, True)
        box.setStyleSheet('background:transparent;border:0;')
        dark=is_dark_theme()
        view.setStyleSheet(f'QAbstractItemView{{border-radius:{radius}px;padding:4px;outline:0;'
                           f'background:{"#2f2f2f" if dark else "#ffffff"};color:{"#ffffff" if dark else "#1f2d2a"};'
                           f'border:1px solid {"rgba(255,255,255,40)" if dark else "rgba(0,120,90,60)"};}}'
                           f'QAbstractItemView::item{{min-height:26px;padding:2px 8px;border-radius:7px;}}'
                           f'QAbstractItemView::item:selected{{background:{theme_accent()};color:#ffffff;}}')
    except Exception:
        pass
    return combo

class _RoundMask(QObject):
    """Rounded window shape without a compositor: the corners are cut off
    with a mask, so no square corner shows behind a rounded style."""
    def __init__(self, radius, parent=None):
        super().__init__(parent); self.radius=radius
    def eventFilter(self, w, e):
        if e.type() in (QEvent.Resize, QEvent.Show) and w.isWindow():
            path=QPainterPath(); path.addRoundedRect(QRectF(w.rect()), self.radius, self.radius)
            w.setMask(QRegion(path.toFillPolygon().toPolygon()))
        return False

def round_window_shape(widget, radius=12):
    """Keep a frameless popup rounded on computers without a compositor."""
    f=_RoundMask(radius, widget); widget.installEventFilter(f)
    return widget

class _TooltipRounder(QObject):
    """Tooltips are separate windows (QTipLabel) with square corners."""
    def eventFilter(self, w, e):
        # A translucent QTipLabel loses its painted background, so the
        # corners are cut with a mask (QTipLabel gets no Polish event).
        if e.type() in (QEvent.Show, QEvent.Resize) and w.metaObject().className() == 'QTipLabel':
            path=QPainterPath(); path.addRoundedRect(QRectF(w.rect()), 8, 8)
            w.setMask(QRegion(path.toFillPolygon().toPolygon()))
        return False

def round_tooltips(app):
    if app is not None and not getattr(app, '_eduka_tooltips', None):
        app._eduka_tooltips=_TooltipRounder(app); app.installEventFilter(app._eduka_tooltips)

def fade_in(widget, ms=150):
    """Fade a window in. Timer steps instead of QPropertyAnimation: in
    Eduka-Panel the animation clock can stall while the status thread runs,
    which left popups at opacity 0 (invisible). Always ends fully opaque."""
    from PyQt5.QtCore import QTimer, QElapsedTimer
    old=getattr(widget, '_eduka_fade', None)
    if old is not None:
        old.stop()
    clock=QElapsedTimer(); clock.start()
    timer=QTimer(widget); timer.setInterval(16)
    def step():
        t=min(1.0, clock.elapsed()/float(max(1, ms)))
        widget.setWindowOpacity(1-(1-t)**3)
        if t >= 1.0:
            timer.stop(); widget.setWindowOpacity(1.0)
    def finish():
        try:
            timer.stop(); widget.setWindowOpacity(1.0)
        except RuntimeError:
            pass
    timer.timeout.connect(step)
    widget._eduka_fade=timer
    widget.setWindowOpacity(0.0); timer.start()
    # A child timer: when a popup closes (and is deleted) before the fade
    # ends, the timer goes with it (a plain singleShot hit the deleted popup).
    done=QTimer(widget); done.setSingleShot(True); done.timeout.connect(finish); done.start(ms+120)
    return timer

def place_window(window):
    """Center a normal application window on the screen and keep its title
    bar on the screen. Qt dialogs that are made normal windows (Eduka-Settings,
    About) were placed by Openbox with the title bar above the top edge,
    so the window could not be moved. QWidget.move() places the frame."""
    from PyQt5.QtCore import QTimer
    from PyQt5.QtWidgets import QApplication, QWidget
    screen=QApplication.primaryScreen()
    if screen is None:
        return
    avail=screen.availableGeometry()
    # QWidget.size(): Eduka-Settings has controls named width and height.
    size=QWidget.size(window); w, h=size.width(), size.height()
    title=30          # room for a typical title bar before the frame is known
    x=avail.x()+max(0, (avail.width()-w)//2)
    y=avail.y()+max(0, (avail.height()-h-title)//2)
    window.move(x, y)
    def check():
        try:
            if not window.isVisible():
                return
            fg=window.frameGeometry()
            if fg.top() < avail.top() or fg.left() < avail.left():
                window.move(max(fg.left(), avail.left()), max(fg.top(), avail.top()))
        except RuntimeError:
            pass
    for ms in (250, 900):
        QTimer.singleShot(ms, check)

def round_menu(menu):
    """Give any QMenu (also Qt's built-in ones) smooth rounded corners.

    Without a compositor the menu stays an opaque window with a small radius,
    so no black corners appear.
    """
    qss=menu_qss()
    if compositor_running():
        menu.setWindowFlags(menu.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
        menu.setAttribute(Qt.WA_TranslucentBackground, True)
        menu.setStyleSheet(qss)
    else:
        menu.setStyleSheet(qss.replace('border-radius:14px', 'border-radius:10px'))
        if not menu.property('eduka_mask'):
            menu.setProperty('eduka_mask', True); round_window_shape(menu, 10)
    return menu

class RoundedMenu(QMenu):
    """QMenu whose submenus are rounded as well."""
    def __init__(self, *args):
        super().__init__(*args)
        round_menu(self)

    def addMenu(self, *args):
        if len(args) == 1 and isinstance(args[0], QMenu):
            round_menu(args[0])
            return super().addMenu(args[0])
        if len(args) == 1:
            icon, title = None, args[0]
        else:
            icon, title = args[0], args[1]
        sub=RoundedMenu(title, self)
        if icon is not None:
            sub.setIcon(icon)
        super().addMenu(sub)
        return sub

# --- Popups and global shortcuts (since 0.11) --------------------------
# A Qt popup (the Action Center, the sound and network popups of Eduka-Panel)
# grabs the keyboard and the mouse while it is open. On X11 that hid every
# global shortcut from lxqt-globalkeysd (the Super key did nothing while the
# Action Center was open), and a click outside only closed the popup (Qt does
# not pass it on there), so the MENU button needed a second click.
# PopupKeys runs the global shortcut of a key pressed in a popup, and
# replay_outside_press() passes the click on to the button under the pointer.
_GLOBAL_KEYS = {'mtime': None, 'map': {}}
# Window manager keys: the popup closes, the next press reaches the manager.
_WM_KEYS = frozenset({'alt+tab', 'shift+alt+tab', 'alt+f4', 'meta+tab', 'alt+escape'})
# Media keys change the sound or the brightness and leave the popup open.
_KEEP_OPEN = ('xf86audio', 'xf86monbrightness', 'xf86kbdbrightness')
_XKS = {'fn': None}

def sip_deleted(obj):
    """True when the C++ side of a Qt object is gone."""
    try:
        return _sip.isdeleted(obj)
    except Exception:
        return False

def _qsettings_list(value):
    """Split a QSettings string list (a, "b,c", d) into its items."""
    out=[]; cur=''; quoted=False; had=False; i=0
    while i < len(value):
        c=value[i]
        if c == '\\' and i+1 < len(value):
            cur+=value[i+1]; had=True; i+=2; continue
        if c == '"':
            quoted=not quoted; had=True
        elif c == ',' and not quoted:
            out.append(cur.strip()); cur=''; had=False
        else:
            cur+=c
        i+=1
    if cur.strip() or had:
        out.append(cur.strip())
    return [a for a in out if a]

def global_shortcuts():
    """{key name in lower case: command} of lxqt-globalkeysd
    (~/.config/lxqt/globalkeyshortcuts.conf); D-Bus actions (path=) and
    switched off shortcuts are left out."""
    path=Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'lxqt'/'globalkeyshortcuts.conf'
    try:
        mtime=path.stat().st_mtime_ns
    except OSError:
        return {}
    if _GLOBAL_KEYS['mtime'] == mtime:
        return _GLOBAL_KEYS['map']
    from urllib.parse import unquote
    cp=configparser.RawConfigParser(strict=False, interpolation=None); cp.optionxform=str
    try:
        cp.read(path, encoding='utf-8')
    except Exception:
        return {}
    found={}
    for sec in cp.sections():
        if sec == 'General':
            continue
        name=unquote(sec).rsplit('.', 1)[0].strip()
        if not name or cp.get(sec, 'Enabled', fallback='true').strip().lower() == 'false':
            continue
        argv=_qsettings_list(cp.get(sec, 'Exec', fallback='').strip())
        if argv:
            found.setdefault(name.casefold(), argv)     # MultipleActionsBehaviour=first
    _GLOBAL_KEYS.update(mtime=mtime, map=found)
    return found

def _keysym_name(sym):
    if _XKS['fn'] is None:
        _XKS['fn']=False
        if os.environ.get('DISPLAY'):
            try:
                import ctypes, ctypes.util
                lib=ctypes.cdll.LoadLibrary(ctypes.util.find_library('X11') or 'libX11.so.6')
                fn=lib.XKeysymToString; fn.restype=ctypes.c_char_p; fn.argtypes=[ctypes.c_ulong]
                _XKS['fn']=fn
            except Exception:
                pass
    fn=_XKS['fn']
    if not fn or not sym:
        return ''
    try:
        name=fn(int(sym))
        return name.decode('ascii', 'ignore') if name else ''
    except Exception:
        return ''

def key_event_name(e):
    """The name lxqt-globalkeysd gives a key: 'Meta+E', 'Control+Alt+T',
    'Print', 'Super_L', 'XF86AudioRaiseVolume' ('' for a modifier alone)."""
    key=e.key()
    if key in (Qt.Key_Super_L, Qt.Key_Super_R, Qt.Key_Meta):
        return 'Super_R' if key == Qt.Key_Super_R else 'Super_L'
    if key in (0, Qt.Key_unknown, Qt.Key_Shift, Qt.Key_Control, Qt.Key_Alt, Qt.Key_AltGr, Qt.Key_CapsLock, Qt.Key_NumLock):
        return ''
    name=_keysym_name(e.nativeVirtualKey())
    if not name:
        from PyQt5.QtGui import QKeySequence
        name=QKeySequence(key).toString()
    if not name:
        return ''
    mods=e.modifiers(); parts=[]
    for flag, text in ((Qt.ShiftModifier, 'Shift'), (Qt.ControlModifier, 'Control'), (Qt.AltModifier, 'Alt'), (Qt.MetaModifier, 'Meta')):
        if mods & flag:
            parts.append(text)
    return '+'.join(parts+[name])

class PopupKeys(QObject):
    """While `popup` is open, a global shortcut pressed in it runs as it
    would without the popup, and the Super key alone opens Eduka-Desktop.
    fast(command) may run a command inside this program (return True)."""
    def __init__(self, popup, fast=None):
        super().__init__(popup)
        self.popup=popup; self.fast=fast; self.super_alone=False; self.installed=False

    def start(self):
        from PyQt5.QtWidgets import QApplication
        app=QApplication.instance()
        if app is not None and not self.installed:
            app.installEventFilter(self); self.installed=True

    def stop(self):
        from PyQt5.QtWidgets import QApplication
        app=QApplication.instance()
        if app is not None and self.installed:
            app.removeEventFilter(self); self.installed=False

    def eventFilter(self, obj, e):
        t=e.type()
        if t != QEvent.KeyPress and t != QEvent.KeyRelease:
            return False
        try:
            from PyQt5.QtWidgets import QApplication
            if QApplication.activePopupWidget() is not self.popup or e.isAutoRepeat():
                return False
            key=e.key()
            is_super=key in (Qt.Key_Super_L, Qt.Key_Super_R, Qt.Key_Meta)
            if t == QEvent.KeyPress:
                if is_super:
                    self.super_alone=True
                    return True
                self.super_alone=False
                name=key_event_name(e).casefold()
                if not name:
                    return False
                if name in _WM_KEYS:
                    self.close_popup()
                    return True
                command=global_shortcuts().get(name)
                if not command:
                    return False
                self.run(command, close=not name.startswith(_KEEP_OPEN))
                return True
            if is_super:
                alone, self.super_alone=self.super_alone, False
                command=global_shortcuts().get(key_event_name(e).casefold()) if alone else None
                if command:
                    self.run(command, close=True)
                return True
        except RuntimeError:
            return False
        return False

    def close_popup(self):
        self.stop()
        try:
            self.popup.close()
        except RuntimeError:
            pass

    def run(self, command, close=True):
        from PyQt5.QtCore import QTimer
        if close:
            self.close_popup()
        command=list(command); fast=self.fast
        def go():
            try:
                if fast is not None and fast(command):
                    return
            except Exception:
                pass
            safe_popen(command)
        # After the popup let the keyboard go, so the program gets it.
        QTimer.singleShot(40 if close else 0, go)

def replay_outside_press(popup, e, opener=None):
    """A left click outside an open popup closes it and, on X11 where Qt does
    not pass the click on, also presses the button of this program under the
    pointer (the MENU button, a task, a tray icon), except `opener`, the
    button that opened the popup: clicking it again only closes the popup.
    The button is clicked at once: a quick tap (touch screen) sends its
    release before the popup is gone, so a replayed press alone stayed down.
    True when the press was handled here."""
    from PyQt5.QtWidgets import QApplication, QAbstractButton
    from PyQt5.QtGui import QGuiApplication
    from PyQt5.QtCore import QTimer
    if e.button() != Qt.LeftButton or popup.rect().contains(e.pos()) or QGuiApplication.platformName() != 'xcb':
        return False
    target=QApplication.widgetAt(e.globalPos())
    popup.close()
    button=target
    while button is not None and not isinstance(button, QAbstractButton) and not button.isWindow():
        button=button.parentWidget()
    if not isinstance(button, QAbstractButton) or sip_deleted(button) or button is popup or popup.isAncestorOf(button):
        return True
    if opener is not None and not sip_deleted(opener) and (button is opener or opener.isAncestorOf(button)):
        return True
    if button.window().windowType() == Qt.Popup or not button.isEnabled() or not button.isVisible():
        return True
    QTimer.singleShot(0, lambda b=button: None if sip_deleted(b) else b.click())
    return True

def touch_scrolling_wanted():
    """Eduka-Settings → Mouse & Touch → Touch Screen: kinetic finger scrolling."""
    try:
        data=read_json(BASE_CONFIG/'input.json', {})
        return bool(data.get('ts_kinetic', True)) if isinstance(data, dict) else True
    except Exception:
        return True

def enable_touch_scrolling(root):
    """Lists and pages of a window scroll smoothly when a finger drags them
    on a touch screen (QScroller, kinetic). The mouse is not affected; a
    tap still clicks."""
    if not touch_scrolling_wanted():
        return
    try:
        from PyQt5.QtWidgets import QScroller, QScrollerProperties, QAbstractScrollArea
        for area in root.findChildren(QAbstractScrollArea):
            vp=area.viewport()
            if vp is None or vp.property('eduka_touch_scroll'):
                continue
            QScroller.grabGesture(vp, QScroller.TouchGesture)
            scroller=QScroller.scroller(vp); props=scroller.scrollerProperties()
            props.setScrollMetric(QScrollerProperties.HorizontalOvershootPolicy, QScrollerProperties.OvershootAlwaysOff)
            props.setScrollMetric(QScrollerProperties.VerticalOvershootPolicy, QScrollerProperties.OvershootAlwaysOff)
            props.setScrollMetric(QScrollerProperties.DecelerationFactor, 0.35)
            scroller.setScrollerProperties(props)
            vp.setProperty('eduka_touch_scroll', True)
    except Exception:
        pass

def rounded_text_context_menu(edit):
    """Replace a QLineEdit's square Cut/Copy/Paste menu with a rounded one."""
    edit.setContextMenuPolicy(Qt.CustomContextMenu)
    def show(pos, e=edit):
        menu=round_menu(e.createStandardContextMenu())
        menu.exec_(e.mapToGlobal(pos))
        menu.deleteLater()
    edit.customContextMenuRequested.connect(show)

DEFAULT_PANEL = {
    "height": 42,
    "width_percent": 96,
    "position": "Bottom",
    "transparency": 0.54,
    "icon_size": 24,
    "menu_label": DEFAULT_MENU_LABEL,
    "menu_icon": START_ICON,
    "menu_icon_size": 26,
    "menu_icon_keep_aspect": True,
    "show_menu_text": True,
    "taskbar_style": "Icon and Text",
    "taskbar_icon_size": 22,
    "autohide": False,
    "locked": True,
    "enable_shadows": False,
    "low_resource_mode": True,
    "theme_style": DEFAULT_THEME,
    "clock_style": "digital",
    "clock_format": "24h",
    "clock_seconds": False,
    "clock_blink": False,
    "panel_clock_seconds": True,
    "clock_color": "",
    "weather": True,
    "notify_seconds": 7,
    "notify_history": True,
    "reserve_workarea": True,
    "force_window_above_panel": True,
    "taskbar_max_button_width": 175,
    "taskbar_min_button_width": 46
}
DEFAULT_MENU = {"mode": "Eduka-Desktop", "language": "system", "sddm_follow": True}
DEFAULT_DESKTOP = {"last_category": "Edukasaun", "layout": "Grid", "width_percent": 98, "height_percent": 92, "transparency": 0.51, "enable_shadows": False, "low_resource_mode": True, "theme_style": DEFAULT_THEME, "show_right_panel": True, "smooth_animations": False, "corner_radius": 24, "visual_accessibility": False, "hearing_accessibility": False, "orca_enabled": False, "glass_blur": False, "frosted_leave": True, "effects_enabled": False, "effect_hover": "wave", "effect_launch": "bubble", "effect_speed": 1.0, "effect_size": 1.0, "effect_random": False, "tile_size": 132, "accent_color": "", "compositor": "auto", "multicolor": False}

CATEGORY_ORDER = [
    ("All", "view-app-grid", []),
    ("Edukasaun", "applications-education", ["education", "science", "game"]),
    ("Accessories", "applications-accessories", ["utility", "accessory", "accessories"]),
    ("Graphics", "applications-graphics", ["graphics", "2dgraphics", "photography"]),
    ("Internet", "applications-internet", ["network", "webbrowser", "email", "chat", "instantmessaging", "browser"]),
    ("Office", "applications-office", ["office", "wordprocessor", "spreadsheet", "presentation"]),
    ("Programming", "applications-development", ["development", "programming", "ide"]),
    ("Sound & Video", "applications-multimedia", ["audio", "video", "audiovideo", "multimedia", "player"]),
    ("System Tools", "applications-system", ["system", "monitor", "emulator", "filesystem"]),
    ("Universal Access", "preferences-desktop-accessibility", ["accessibility", "universalaccess"]),
    ("Preferences", "preferences-system", ["settings", "desktopsettings", "hardwareSettings".lower()]),
]

# Strong category overrides for common Edukasaun OS apps. This prevents apps
# such as VLC/Audacious from appearing under Programming only because their
# desktop file includes broad or vendor-specific categories.
CATEGORY_NAME_OVERRIDES = {
    # Education / learning
    'gcompris': 'Edukasaun', 'kde education': 'Edukasaun', 'tux paint': 'Edukasaun',
    'kturtle': 'Edukasaun', 'kwordquiz': 'Edukasaun', 'marble': 'Edukasaun',
    'geogebra': 'Edukasaun', 'kstars': 'Edukasaun', 'kgeography': 'Edukasaun',
    'kalzium': 'Edukasaun', 'kbruch': 'Edukasaun', 'klettres': 'Edukasaun',
    'kblocks': 'Edukasaun', 'khangman': 'Edukasaun', 'knetwalk': 'Edukasaun',
    'ktuberling': 'Edukasaun', 'childsplay': 'Edukasaun', 'scratch': 'Edukasaun',
    'turbowarp': 'Edukasaun', 'abacus': 'Edukasaun', '2048': 'Edukasaun',
    'blinken': 'Edukasaun', 'fretboard': 'Edukasaun', 'goldendict': 'Edukasaun',
    'duolingo': 'Edukasaun', 'bovo': 'Edukasaun', 'kanagram': 'Edukasaun',
    # Multimedia
    'vlc': 'Sound & Video', 'audacious': 'Sound & Video', 'mpv': 'Sound & Video',
    'celluloid': 'Sound & Video', 'rhythmbox': 'Sound & Video', 'parole': 'Sound & Video',
    'sound': 'Sound & Video', 'pulse': 'Sound & Video', 'volume': 'Sound & Video',
    # Internet
    'firefox': 'Internet', 'chromium': 'Internet', 'google chrome': 'Internet',
    'thunderbird': 'Internet', 'telegram': 'Internet', 'whatsapp': 'Internet',
    # Graphics
    'gimp': 'Graphics', 'inkscape': 'Graphics', 'krita': 'Graphics', 'ristretto': 'Graphics',
    'shotwell': 'Graphics', 'kolourpaint': 'Graphics', 'colorflow': 'Graphics',
    # Office
    'libreoffice': 'Office', 'writer': 'Office', 'calc': 'Office', 'impress': 'Office',
    'feathernotes': 'Office', 'featherpad': 'Accessories',
    # Preferences/System
    'appearance': 'Preferences', 'brightness': 'Preferences', 'date and time': 'Preferences',
    'dimensions': 'Preferences', 'desktop preferences': 'Preferences', 'desktop settings': 'Preferences',
    'qt5 configuration': 'Preferences', 'monitor settings': 'Preferences',
    'fcitx': 'Preferences', 'printer': 'System Tools', 'system monitor': 'System Tools', 'monitor': 'System Tools',
}
CATEGORY_EXEC_OVERRIDES = {
    'vlc': 'Sound & Video', 'audacious': 'Sound & Video', 'mpv': 'Sound & Video',
    'celluloid': 'Sound & Video', 'parole': 'Sound & Video', 'pavucontrol-qt': 'Sound & Video',
    'firefox': 'Internet', 'chromium': 'Internet', 'google-chrome': 'Internet',
    'thunderbird': 'Internet', 'telegram-desktop': 'Internet', 'whatsapp-linux-app': 'Internet',
    'gimp': 'Graphics', 'inkscape': 'Graphics', 'krita': 'Graphics', 'kolourpaint': 'Graphics',
    'libreoffice': 'Office', 'featherpad': 'Accessories', 'feathernotes': 'Office',
    'qterminal': 'System Tools', 'pcmanfm-qt': 'System Tools', 'lxqt-config': 'Preferences',
    'nm-connection-editor': 'Preferences', 'blueman-manager': 'Preferences',
    'gcompris-qt': 'Edukasaun', 'tuxpaint': 'Edukasaun', 'turbowarp': 'Edukasaun',
    'pcmanfm-qt': 'System Tools', 'pcmanfm': 'System Tools',
    'org.pwmt.zathura': 'Office', 'evince': 'Office', 'atril': 'Office',
    'brasero': 'Sound & Video', 'k3b': 'Sound & Video',
}

def _application_dirs():
    """applications/ folders in XDG order: the user's own first, so a
    changed or hidden copy in ~/.local/share/applications wins (like the
    LXQt menu), then $XDG_DATA_DIRS, Flatpak and Snap."""
    home=os.environ.get('XDG_DATA_HOME') or str(Path.home()/'.local/share')
    dirs=[home]
    dirs+=[d for d in (os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share').split(':') if d]
    dirs+=[str(Path.home()/'.local/share/flatpak/exports/share'), '/var/lib/flatpak/exports/share',
           '/usr/local/share', '/usr/share', '/var/lib/snapd/desktop']
    out=[]
    for d in dirs:
        path=os.path.join(d, 'applications')
        if path not in out: out.append(path)
    return out

DESKTOP_DIRS = _application_dirs()
# Bumped when the application list changes its form: old caches are rebuilt.
APP_REGISTRY_FORMAT = 6      # 1.1.28: LXQt settings tools hidden
HIDE_IDS = {
    'edukasaun-desktop.desktop','eduka-menu-settings.desktop','eduka-settings.desktop',
    'eduka-menu.desktop','eduka-panel.desktop','eduka-about.desktop',
    'edukasaun-desktop-menu-open.desktop','eduka-app-registry.desktop','eduka-app-cache.desktop',
    # LXQt pieces that Eduka-Desktop already provides (footer buttons, About,
    # Eduka-Panel). Eduka-Desktop only shows the LXQt tools it really needs.
    'lxqt-leave.desktop','lxqt-logout.desktop','lxqt-lockscreen.desktop','lxqt-reboot.desktop',
    'lxqt-shutdown.desktop','lxqt-suspend.desktop','lxqt-hibernate.desktop','lxqt-about.desktop',
    'lxqt-panel.desktop',
    # 1.1.28: Eduka-Settings is the one place for settings. The settings tools
    # of LXQt (and the GTK ones Eduka replaces) are not shown in the menu;
    # Eduka-Settings → All Settings → Advanced tools still opens them.
    'lxqt-config.desktop','lxqt-config-appearance.desktop','lxqt-config-brightness.desktop',
    'lxqt-config-file-associations.desktop','lxqt-config-globalkeyshortcuts.desktop','lxqt-config-input.desktop',
    'lxqt-config-locale.desktop','lxqt-config-monitor.desktop','lxqt-config-notificationd.desktop',
    'lxqt-config-powermanagement.desktop','lxqt-config-session.desktop','lxqt-admin-time.desktop',
    'lxqt-admin-user.desktop','lxqt-runner.desktop','pcmanfm-qt-desktop-pref.desktop','obconf-qt.desktop',
    'xfwm4-settings.desktop','xfwm4-tweaks-settings.desktop','xfwm4-workspace-settings.desktop',
    'nm-connection-editor.desktop','blueman-manager.desktop','blueman-adapters.desktop',
    'system-config-printer.desktop','pavucontrol-qt.desktop','pavucontrol.desktop',
}
INTERNAL_EXEC_MARKERS = (
    'eduka-menu', 'eduka-panel', 'eduka-about', 'eduka-app-registry', 'eduka-app-cache',
    'edukasaun-desktop-menu-open', 'eduka-session-action'
)
INTERNAL_APP_NAMES = {'edukasaun desktop','eduka desktop','eduka-desktop','eduka menu','eduka-menu','eduka panel','eduka-panel'}

_DIRS_CHECKED = [0.0]

def ensure_dirs():
    # Checked at most every 30 seconds (1.1.28): it ran for every settings
    # read, a dozen times per opening of Eduka-Desktop.
    now=time.monotonic()
    if now - _DIRS_CHECKED[0] < 30 and RUNTIME_DIR.is_dir() and BASE_CONFIG.is_dir():
        return
    _DIRS_CHECKED[0]=now
    # 0.8.0 migration: keep user settings from old Edukasaun Desktop settings
    # but store all new runtime/config/cache data under the internal Eduka-Desktop name.
    try:
        if LEGACY_BASE_CONFIG.exists() and not BASE_CONFIG.exists():
            shutil.copytree(LEGACY_BASE_CONFIG, BASE_CONFIG)
    except Exception:
        pass
    try:
        if LEGACY_CACHE_DIR.exists() and not CACHE_DIR.exists():
            shutil.copytree(LEGACY_CACHE_DIR, CACHE_DIR)
    except Exception:
        pass
    for d in [BASE_CONFIG, PANEL_CONFIG_DIR, MENU_CONFIG_DIR, DESKTOP_CONFIG_DIR, RUNTIME_DIR, CACHE_DIR]:
        try:
            d.mkdir(parents=True, exist_ok=True)
        except OSError:
            pass     # a full disk or a broken folder: reading still works

_JSON_CACHE = {}

def read_json(path, default):
    """A settings file merged over its defaults. The parsed file is kept
    until the file changes (its time and size), so the many reads of one
    opening of Eduka-Desktop or the panel cost a stat each (1.1.28)."""
    path=Path(path)
    try:
        st=path.stat()
    except OSError:
        ensure_dirs(); write_json(path, default); return _copy.deepcopy(dict(default))
    # The inode too: settings are replaced by a rename, also within one
    # clock tick of a file system with coarse times.
    key=str(path); stamp=(st.st_mtime_ns, st.st_size, st.st_ino, st.st_ctime_ns)
    hit=_JSON_CACHE.get(key)
    if hit is not None and hit[0] == stamp:
        data=_copy.deepcopy(hit[1])
    else:
        try:
            with path.open(encoding='utf-8') as f: data=json.load(f)
            if not isinstance(data, dict): raise ValueError('bad json')
            _JSON_CACHE[key]=(stamp, _copy.deepcopy(data))
        except Exception:
            data=dict(default); write_json(path,data)
    merged=_copy.deepcopy(dict(default)); merged.update(data); return merged

def write_json(path, data):
    # A temporary file of this process and thread (0.11): Eduka-Panel
    # and Eduka-Desktop writing the same file at once mixed their text.
    eduka_ipc.write_json_atomic(path, data, indent=4)

def panel_config_path(): return PANEL_CONFIG_DIR/'settings.json'
def menu_config_path(): return MENU_CONFIG_DIR/'settings.json'
def desktop_config_path(): return DESKTOP_CONFIG_DIR/'settings.json'
def normalize_theme_style(value):
    """Map stored or retired theme names to one of THEMES (unknown: Eduka-Pastel)."""
    text=str(value or '').strip().casefold()
    for theme in THEMES:
        if text == theme.casefold():
            return theme
    return DEFAULT_THEME

def current_theme():
    """Theme in effect for Eduka components right now."""
    try:
        return effective_theme(read_desktop_config().get('theme_style'))
    except Exception:
        return DEFAULT_THEME

def is_dark_theme():
    return current_theme() in DARK_THEMES

def is_low_theme():
    return current_theme() == THEME_LOW
def read_panel_config():
    data=read_json(panel_config_path(), DEFAULT_PANEL)
    changed=False
    if data.get('_settings_revision') != SETTINGS_REVISION:
        data['transparency']=0.54
        data['_settings_revision']=SETTINGS_REVISION
        changed=True
    theme=normalize_theme_style(data.get('theme_style'))
    if data.get('theme_style') != theme:
        data['theme_style']=theme
        changed=True
    if data.get('_brand_revision') != BRAND_REVISION:
        # Once, after the update to 0.11: the old default label and picture of
        # the start button become "MENU" and the official logo. A label or
        # picture the user chose stays as it is.
        if str(data.get('menu_label') or '').strip() in OLD_MENU_LABELS + ('',):
            data['menu_label']=DEFAULT_MENU_LABEL
        if str(data.get('menu_icon') or '').strip() in OLD_START_ICONS + ('',):
            data['menu_icon']=START_ICON
        data['_brand_revision']=BRAND_REVISION
        changed=True
    if data.get('_asset_revision') != ASSET_REVISION:
        # Once, after the update to 1.1.29: a start button picture of the old
        # assets folder becomes the same picture in /usr/share/EdukasaunOS.
        icon=str(data.get('menu_icon') or '').strip()
        if icon.startswith(str(ASSET_DIR)+'/') and (OS_MENU_DIR/Path(icon).name).exists():
            data['menu_icon']=str(OS_MENU_DIR/Path(icon).name)
        data['_asset_revision']=ASSET_REVISION
        changed=True
    if data.get('_clock_revision') != CLOCK_REVISION:
        # Once, after the update to 1.2.8: the panel clock ticks with seconds
        # (Eduka-Settings → Eduka-Panel can switch them off again).
        data['panel_clock_seconds']=True
        data['_clock_revision']=CLOCK_REVISION
        changed=True
    if changed:
        write_json(panel_config_path(), data)
    return data
def read_menu_config():
    data=read_json(menu_config_path(), DEFAULT_MENU)
    if data.get('language') == 'tet' and data.get('_language_revision') != LANGUAGE_REVISION:
        # Once, after the update to 1.2.8: Tetun chosen in Eduka's own list
        # (gone) becomes the Tetun locale of the system when there is one,
        # else the system language; LANGUAGE=tet:pt:en of the LXQt session goes.
        tetun=[code for code, _name in installed_languages() if code.split('_')[0] == 'tet']
        data['language']=tetun[0] if tetun else 'system'
        try:
            conf=_home('.config', 'lxqt', 'session.conf')
            if str(_get_ini_value(conf, 'Environment', 'LANGUAGE') or '').startswith('tet'):
                _remove_ini_value(conf, 'Environment', 'LANGUAGE')
        except Exception:
            pass
        data['_language_revision']=LANGUAGE_REVISION
        write_json(menu_config_path(), data)
    return data
def read_desktop_config():
    data=read_json(desktop_config_path(), DEFAULT_DESKTOP)
    changed=False
    if data.get('_settings_revision') != SETTINGS_REVISION:
        data['transparency']=0.51
        data['_settings_revision']=SETTINGS_REVISION
        changed=True
    theme=normalize_theme_style(data.get('theme_style'))
    if data.get('theme_style') != theme:
        data['theme_style']=theme
        changed=True
    if changed:
        write_json(desktop_config_path(), data)
    return data
def save_panel_config(c):
    current=read_panel_config(); current.update(c); current['theme_style']=normalize_theme_style(current.get('theme_style')); write_json(panel_config_path(), current); touch_reload()
def save_menu_config(c):
    current=read_menu_config(); current.update(c); write_json(menu_config_path(), current); touch_reload()
def save_desktop_config(c):
    current=read_desktop_config(); current.update(c); current['theme_style']=normalize_theme_style(current.get('theme_style')); write_json(desktop_config_path(), current); touch_reload()
def touch_reload(): ensure_dirs(); (RUNTIME_DIR/'reload').write_text(str(time.time()))

def peek_desktop_config():
    """The desktop settings without creating any file (start-up checks)."""
    try:
        data=json.loads(desktop_config_path().read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def autostart_elsewhere():
    """True when the session autostart started an Eduka program outside an
    Eduka-Desktop session (a plain LXQt session): LXQt's own panel, menu and
    notifications stay there. "run_in_lxqt_sessions": true in the desktop
    settings keeps the old behavior."""
    return '--autostart' in sys.argv and not in_eduka_session() and not peek_desktop_config().get('run_in_lxqt_sessions', False)

def in_eduka_session():
    """True inside an Eduka-Desktop login session (set by eduka-desktop-session)."""
    return bool(os.environ.get('EDUKA_DESKTOP_SESSION'))

def stop_lxqt_module_in_eduka_session(module, process):
    """Ask lxqt-session to stop one of its modules (Eduka-Desktop sessions only)."""
    if not in_eduka_session() or shutil.which('pgrep') is None:
        return False
    try:
        if subprocess.run(['pgrep','-x',process], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2).returncode != 0:
            return False
    except Exception:
        return False
    if shutil.which('dbus-send'):
        return safe_popen(['dbus-send','--session','--type=method_call','--dest=org.lxqt.session','/LXQtSession','org.lxqt.session.stopModule',f'string:{module}'])
    if shutil.which('qdbus'):
        return safe_popen(['qdbus','org.lxqt.session','/LXQtSession','org.lxqt.session.stopModule',module])
    return False

LXQT_NOTIFY_MARK = 'Disabled by Edukasaun Desktop'
LXQT_NOTIFY_OVERRIDE = '[Desktop Entry]\nType=Application\nName=LXQt Notification Daemon\nExec=lxqt-notificationd\n' \
    f'Hidden=true\nComment={LXQT_NOTIFY_MARK}: Eduka-Panel shows notifications.\n'

def lxqt_notify_override_path():
    return Path.home()/'.config/autostart/lxqt-notifications.desktop'

def restore_lxqt_notifications():
    """Outside Eduka-Desktop (a plain LXQt session) LXQt's own notification
    daemon is used again: the override Eduka-Panel wrote is removed (only
    Eduka's own file, recognized by its comment)."""
    path=lxqt_notify_override_path()
    try:
        if path.is_file() and not path.is_symlink() and LXQT_NOTIFY_MARK in path.read_text(encoding='utf-8', errors='ignore'):
            path.unlink()
            return True
    except Exception:
        pass
    return False

def stop_lxqt_notifications_in_eduka_session():
    """Eduka-Panel shows all notifications itself in Eduka-Desktop sessions:
    lxqt-session stops its daemon, it is hidden from future logins (user
    autostart override) and, if it still runs, it is ended."""
    if not in_eduka_session():
        return False
    try:
        override=lxqt_notify_override_path()
        if not override.exists():
            override.parent.mkdir(parents=True, exist_ok=True); override.write_text(LXQT_NOTIFY_OVERRIDE, encoding='utf-8')
    except Exception:
        pass
    stop_lxqt_module_in_eduka_session('lxqt-notifications.desktop', 'lxqt-notificationd')
    if shutil.which('pkill'):
        try:
            subprocess.run(['pkill','-u',str(os.getuid()),'-x','lxqt-notificationd'], timeout=2, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
    return True

def stop_lxqt_panel_in_eduka_session():
    """Stop lxqt-panel through lxqt-session, only in Eduka-Desktop sessions.

    Eduka-Panel replaces lxqt-panel. Asking lxqt-session (instead of killing
    the process) keeps it from restarting the panel, and a plain LXQt session
    is never touched.
    """
    if not in_eduka_session() or shutil.which('pgrep') is None:
        return False
    try:
        running=subprocess.run(['pgrep','-x','lxqt-panel'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=2).returncode == 0
    except Exception:
        return False
    if not running:
        return False
    if shutil.which('dbus-send'):
        cmd=['dbus-send','--session','--type=method_call','--dest=org.lxqt.session','/LXQtSession','org.lxqt.session.stopModule','string:lxqt-panel.desktop']
    elif shutil.which('qdbus'):
        cmd=['qdbus','org.lxqt.session','/LXQtSession','org.lxqt.session.stopModule','lxqt-panel.desktop']
    else:
        return False
    return safe_popen(cmd)

def orca_available():
    """Return True when the Orca executable is available for this session."""
    return shutil.which('orca') is not None

def orca_autostart_path():
    return Path.home()/'.config'/'autostart'/'eduka-orca.desktop'

def configure_orca(enabled):
    """Enable or disable Orca for the current user and future LXQt sessions.

    Orca is launched with its documented replacement and speech options.  The
    autostart entry is user-scoped, so system-wide desktop settings and other
    users are never changed.
    """
    enabled=bool(enabled)
    entry=orca_autostart_path()
    if enabled:
        if not orca_available():
            return False, 'Orca is not installed. Install the orca and speech-dispatcher-espeak-ng packages.'
        try:
            entry.parent.mkdir(parents=True, exist_ok=True)
            tmp=entry.with_suffix('.desktop.tmp')
            tmp.write_text(
                '[Desktop Entry]\n'
                'Type=Application\n'
                'Name=Orca Screen Reader for Eduka-Desktop\n'
                'Comment=Spoken navigation for Eduka-Desktop and LXQt\n'
                'TryExec=orca\n'
                'Exec=orca --replace --enable=speech\n'
                'OnlyShowIn=LXQt;LXDE;\n'
                'X-GNOME-Autostart-enabled=true\n'
                'NoDisplay=true\n',
                encoding='utf-8'
            )
            os.replace(tmp, entry)
        except Exception as exc:
            return False, f'Could not create Orca session autostart: {exc}'
        if shutil.which('gsettings'):
            safe_popen(['gsettings','set','org.gnome.desktop.a11y.applications','screen-reader-enabled','true'])
        if not safe_popen(['orca','--replace','--enable=speech']):
            try:
                entry.unlink(missing_ok=True)
            except Exception:
                pass
            if shutil.which('gsettings'):
                safe_popen(['gsettings','set','org.gnome.desktop.a11y.applications','screen-reader-enabled','false'])
            return False, 'Orca is installed but could not be started in this desktop session.'
        registry_update('accessibility', {'orca_enabled': True, 'version': VERSION})
        return True, 'Orca screen reader is enabled now and at the next LXQt login.'

    try:
        entry.unlink(missing_ok=True)
    except Exception:
        pass
    if shutil.which('gsettings'):
        safe_popen(['gsettings','set','org.gnome.desktop.a11y.applications','screen-reader-enabled','false'])
    if shutil.which('pkill'):
        safe_popen(['pkill','-TERM','-x','orca'])
    registry_update('accessibility', {'orca_enabled': False, 'version': VERSION})
    return True, 'Orca screen reader is disabled for Eduka-Desktop sessions.'


def menu_daemon_autostart_path():
    return Path.home()/'.config'/'autostart'/'eduka-menu-daemon.desktop'

def menu_daemon_autostart_enabled():
    """False only when the user placed a Hidden=true override for the daemon."""
    try:
        text=menu_daemon_autostart_path().read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return True
    return not re.search(r'^\s*Hidden\s*=\s*true\s*$', text, re.M | re.I)

def set_menu_daemon_autostart(enabled):
    """Enable or disable the Eduka-Desktop daemon for this user only.

    The system entry in /etc/xdg/autostart stays untouched; XDG autostart lets a
    same-named file in ~/.config/autostart override it.
    """
    entry=menu_daemon_autostart_path()
    try:
        if enabled:
            entry.unlink(missing_ok=True)
        else:
            entry.parent.mkdir(parents=True, exist_ok=True)
            entry.write_text(
                '[Desktop Entry]\n'
                'Type=Application\n'
                'Name=Eduka-Desktop (start menu)\n'
                'Exec=eduka-menu --daemon --autostart\n'
                'Hidden=true\n',
                encoding='utf-8'
            )
        return True
    except OSError:
        return False


def registry_read():
    """Compatibility state reader.
    Lightweight runtime state/cache map under XDG_RUNTIME_DIR. It is not a
    Windows-style registry or plugin system; it only lets Eduka-Desktop,
    Eduka-Menu and Eduka-Panel exchange safe runtime status.
    """
    ensure_dirs()
    try:
        data=json.loads(STATE_REGISTRY_PATH.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def registry_update(section, values):
    ensure_dirs(); data=registry_read()
    sec=data.get(section, {}) if isinstance(data.get(section, {}), dict) else {}
    values=dict(values or {})
    # Eduka-Panel and Eduka-Desktop report state on short timers. Skip the disk
    # write when nothing changed so old laptops are not woken every second.
    if values and all(sec.get(k) == v for k, v in values.items() if k != 'updated_at'):
        return data
    sec.update(values); sec['updated_at']=time.time(); data[section]=sec
    try: write_json(STATE_REGISTRY_PATH, data)
    except Exception: pass
    return data

PANEL_COMMAND_PATH = RUNTIME_DIR/'panel-command'

def panel_running():
    """True while an Eduka-Panel of this session holds its lock."""
    try:
        with open(RUNTIME_DIR/'panel.lock', 'a') as handle:   # 'a' keeps the file as it is
            try:
                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                return True
            fcntl.flock(handle, fcntl.LOCK_UN)
    except OSError:
        pass
    return False

def request_panel_restart():
    """Restart Eduka-Panel from Eduka-Settings: the running panel starts
    itself again (same process, so lxqt-session keeps it); without a panel
    a new one is started."""
    ensure_dirs()
    if panel_running():
        try:
            PANEL_COMMAND_PATH.write_text(json.dumps({'action': 'restart', 'time': time.time()}))
            return True
        except OSError:
            return False
    return safe_popen(['eduka-panel'])

class WheelGuard(QObject):
    """Scrolling a page with the mouse wheel over a choice box, a number box
    or a slider changed that setting instead of scrolling the page (1.2.2:
    "When a projector … is plugged in" became "Do nothing" by itself). Such
    controls take the wheel only after they were clicked or reached with
    Tab; otherwise the page scrolls on."""
    KINDS = None

    def eventFilter(self, obj, ev):
        kind = ev.type()
        if kind not in (QEvent.Polish, QEvent.Wheel):
            return False
        if WheelGuard.KINDS is None:
            from PyQt5.QtWidgets import QComboBox, QAbstractSpinBox, QAbstractSlider, QScrollBar
            WheelGuard.KINDS = ((QComboBox, QAbstractSpinBox, QAbstractSlider), QScrollBar)
        # The scroll bars scroll the page: they always take the wheel.
        if not isinstance(obj, WheelGuard.KINDS[0]) or isinstance(obj, WheelGuard.KINDS[1]):
            return False
        if kind == QEvent.Polish:
            if obj.focusPolicy() == Qt.WheelFocus:
                obj.setFocusPolicy(Qt.StrongFocus)      # the wheel alone gives no focus
            return False
        if obj.hasFocus() or obj.property('eduka_wheel_free'):
            return False
        ev.ignore()            # not handled here: Qt hands the wheel to the page
        return True


def install_wheel_guard(app):
    """WheelGuard for every window of a program with scrolling pages."""
    guard = WheelGuard(app)
    app.installEventFilter(guard)
    return guard


def install_crash_log(name):
    """Errors no longer close an Eduka program: a Python error in a button or
    timer is written to ~/.cache/eduka-desktop/<name>-errors.log and the
    program keeps running (PyQt5 would otherwise abort). A real crash writes
    its traceback to the same file (faulthandler), so it can be reported."""
    import faulthandler, traceback
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        path=CACHE_DIR/f'{name}-errors.log'
        if path.exists() and path.stat().st_size > 512*1024:
            path.write_text('')
        log=open(path, 'a', buffering=1, encoding='utf-8')
        faulthandler.enable(file=log, all_threads=True)
    except Exception:
        log=None
    def hook(etype, value, tb):
        text=''.join(traceback.format_exception(etype, value, tb))
        try:
            if log: log.write(time.strftime('%Y-%m-%d %H:%M:%S')+f' {name} {VERSION}\n'+text+'\n')
        except Exception:
            pass
        try: sys.__stderr__.write(text)
        except Exception: pass
    sys.excepthook=hook

def ensure_menu_daemon(show=False):
    ensure_dirs()
    if not menu_daemon_alive():
        safe_popen(['eduka-menu','--daemon'] + (['--show'] if show else []))
        return False
    return True

def _clean_theme_name(value):
    value = str(value or '').strip().strip('"').strip("'")
    if not value or value.lower() in ('true','false','1','0','theme'):
        return ''
    # LXQt/GTK files sometimes store comments after the value.
    value = value.split('#', 1)[0].strip().strip('"').strip("'")
    return value


def lxqt_appearance_files():
    """Files changed by LXQt Appearance Configuration and GTK icon settings.
    Eduka-Desktop and Eduka-Panel watch/read these so icon theme changes in
    LXQt Appearance are applied without using Eduka-specific blue fallback icons.
    """
    home = Path.home()
    return [
        home/'.config/lxqt/lxqt.conf',
        home/'.config/lxqt/session.conf',
        home/'.config/pcmanfm-qt/lxqt/settings.conf',
        home/'.config/gtk-3.0/settings.ini',
        home/'.config/gtk-4.0/settings.ini',
        home/'.gtkrc-2.0',
        Path('/etc/xdg/lxqt/lxqt.conf'),
    ]


def _read_theme_names_from_file(path):
    names=[]
    try:
        txt=Path(path).read_text(errors='ignore')
    except Exception:
        return names
    # LXQt keys seen in the wild: icon_theme, iconTheme, icon_theme_name.
    # GTK keys: gtk-icon-theme-name.
    keys=['icon_theme','iconTheme','icon_theme_name','IconThemeName','gtk-icon-theme-name','gtk_icon_theme_name']
    for key in keys:
        for m in re.finditer(r'^\s*%s\s*=\s*(.+?)\s*$' % re.escape(key), txt, re.M|re.I):
            n=_clean_theme_name(m.group(1))
            if n: names.append(n)
    # ~/.gtkrc-2.0 often uses: gtk-icon-theme-name="Papirus"
    for m in re.finditer(r'gtk-icon-theme-name\s*=\s*["\']?([^"\'\n]+)', txt, re.I):
        n=_clean_theme_name(m.group(1))
        if n: names.append(n)
    return names


def _theme_exists(name):
    if not name:
        return False
    for root in [Path('/usr/share/icons'), Path('/usr/local/share/icons'), Path.home()/'.icons', Path.home()/'.local/share/icons']:
        if (root/name).exists():
            return True
    return False


def lxqt_system_conf_files():
    """The lxqt.conf files LXQt itself reads after the account's own:
    $XDG_CONFIG_DIRS (/etc/xdg), then /usr/share (startlxqt adds it)."""
    dirs=[d for d in os.environ.get('XDG_CONFIG_DIRS', '').split(':') if d.startswith('/')] + ['/etc/xdg', '/usr/share']
    out=[]
    for d in dirs:
        p=Path(d)/'lxqt'/'lxqt.conf'
        if p not in out:
            out.append(p)
    return out


def _theme_candidates():
    names=[]
    # 1) LXQt Appearance Configuration has priority: the account's lxqt.conf,
    # then (1.2.3) the system's, as LXQt reads them. Before, the GTK files
    # came first, so Eduka-Panel could use another icon theme than the LXQt
    # programs (an icon theme made for dark panels: white status icons).
    home_lxqt=Path.home()/'.config/lxqt/lxqt.conf'
    for pth in [home_lxqt] + lxqt_system_conf_files() + [p for p in lxqt_appearance_files() if p != home_lxqt]:
        for n in _read_theme_names_from_file(pth):
            if n and n not in names and (_theme_exists(n) or n == 'hicolor'):
                names.append(n)
    # 2) Environment and current Qt theme.
    for env in ['QT_ICON_THEME','GTK_ICON_THEME','XDG_CURRENT_DESKTOP']:
        n=_clean_theme_name(os.environ.get(env,''))
        if n and _theme_exists(n) and n not in names:
            names.append(n)
    current=QIcon.themeName()
    if current and current not in names:
        names.append(current)
    # 3) Defaults. Papirus is preferred when present, then common fallbacks.
    for n in ['Papirus', 'Papirus-Dark', 'Papirus-Light', 'breeze', 'Adwaita', 'Humanity', 'hicolor']:
        if n not in names:
            names.append(n)
    out=[]
    for n in names:
        n=_clean_theme_name(n)
        if n and n not in out:
            out.append(n)
    return out


def current_icon_theme_name():
    for n in _theme_candidates():
        if _theme_exists(n) or n == 'hicolor':
            return n
    return QIcon.themeName() or 'hicolor'


_ICON_THEME_LAST_CHECK = 0.0
_ICON_THEME_LAST_SELECTED = ''
_ICON_THEME_STAMP = {}

def icon_theme_setup(force=False):
    global _ICON_THEME_LAST_CHECK, _ICON_THEME_LAST_SELECTED
    now=time.monotonic()
    # get_icon() is called for every application tile. Re-reading every LXQt/
    # GTK theme file for every tile made opening and refreshing the launcher
    # feel delayed. A short cache keeps theme changes responsive without doing
    # repeated filesystem work while one menu frame is being built.
    if not force and _ICON_THEME_LAST_CHECK and now - _ICON_THEME_LAST_CHECK < 2.0:
        return _ICON_THEME_LAST_SELECTED or QIcon.themeName()
    # 1.2.2: the theme files are read again only when one of them changed.
    stamp=[]
    for pth in lxqt_appearance_files():
        try:
            st=os.stat(pth); stamp.append((st.st_mtime_ns, st.st_size))
        except OSError:
            stamp.append(None)
    stamp=tuple(stamp)
    if not force and _ICON_THEME_LAST_SELECTED and stamp == _ICON_THEME_STAMP.get('files') \
            and QIcon.themeName() == _ICON_THEME_LAST_SELECTED:
        _ICON_THEME_LAST_CHECK=now
        return _ICON_THEME_LAST_SELECTED
    _ICON_THEME_STAMP['files']=stamp
    paths=QIcon.themeSearchPaths()+['/usr/share/icons','/usr/local/share/icons',str(Path.home()/'.icons'),str(Path.home()/'.local/share/icons'),'/usr/share/pixmaps']
    QIcon.setThemeSearchPaths(list(dict.fromkeys(paths)))
    selected=current_icon_theme_name()
    old=QIcon.themeName()
    _ICON_THEME_LAST_CHECK=now
    _ICON_THEME_LAST_SELECTED=selected or old
    if selected and selected != old:
        QIcon.setThemeName(selected)
        try:
            _ICON_OBJECT_CACHE.clear(); _ICON_FILE_CACHE.clear()
        except Exception:
            pass
        registry_update('appearance', {'icon_theme': selected, 'previous_icon_theme': old, 'updated_at': time.time()})
    return selected or old


# Icon files outside what QIcon.fromTheme finds (1.1.28): a direct look in
# the size and context folders of each theme, remembered per name. The old
# index walked every icon folder (about half a million files with Papirus)
# when a program started, which took seconds on a fast computer and much
# longer on an old one with a hard disk: Eduka-Desktop opened slowly.
_ICON_FILE_CACHE = {}
_ICON_DIR_CACHE = {}
_ICON_EXTS = ('.svg', '.png', '.xpm')
_ICON_SIZE_ORDER = ('scalable', 'symbolic', '512x512', '256x256', '128x128', '96x96', '64x64', '48x48', '32x32',
                    '24x24', '22x22', '16x16', '512', '256', '128', '96', '64', '48', '32', '24', '22', '16')

def _icon_dirs(root):
    """The folders of a theme that hold icons: [size/context, context/size, …],
    listed once per theme (two directory listings, not a walk)."""
    key=str(root)
    dirs=_ICON_DIR_CACHE.get(key)
    if dirs is not None:
        return dirs
    dirs=[]
    try:
        first=sorted(e.name for e in os.scandir(key) if e.is_dir())
    except OSError:
        first=[]
    order={n: i for i, n in enumerate(_ICON_SIZE_ORDER)}
    for a in sorted(first, key=lambda n: (order.get(n, len(order)), n)):
        try:
            second=sorted(e.name for e in os.scandir(os.path.join(key, a)) if e.is_dir())
        except OSError:
            second=[]
        if second:
            dirs.extend(os.path.join(key, a, b) for b in second)
        dirs.append(os.path.join(key, a))
    _ICON_DIR_CACHE[key]=dirs
    return dirs

def _find_icon_file(name):
    if not name: return None
    name=str(name).strip()
    if os.path.isabs(name) and os.path.exists(name): return name
    base=os.path.splitext(os.path.basename(name))[0]
    if base in _ICON_FILE_CACHE:
        return _ICON_FILE_CACHE[base]
    found=None
    for root in [Path('/usr/share/pixmaps'), ASSET_DIR]:
        for ext in _ICON_EXTS:
            path=root/(base+ext)
            if path.exists():
                found=str(path); break
        if found: break
    if not found:
        seen=set()
        for theme in _theme_candidates():
            for root in [Path('/usr/share/icons')/theme, Path('/usr/local/share/icons')/theme, Path.home()/'.icons'/theme, Path.home()/'.local/share/icons'/theme]:
                if str(root) in seen or not root.is_dir(): continue
                seen.add(str(root))
                for folder in _icon_dirs(root):
                    for ext in _ICON_EXTS:
                        path=os.path.join(folder, base+ext)
                        if os.path.exists(path):
                            found=path; break
                    if found: break
                if found: break
            if found: break
    _ICON_FILE_CACHE[base]=found
    return found

ICON_ALIASES = {
    'view-app-grid': ['view-app-grid','applications-all','application-menu','start-here'],
    'applications-education': ['applications-education','education','applications-science','accessories-dictionary'],
    'applications-accessories': ['applications-accessories','applications-utilities','preferences-desktop-accessibility'],
    'applications-graphics': ['applications-graphics','graphics','image-x-generic'],
    'applications-internet': ['applications-internet','internet-web-browser','network-wireless','web-browser'],
    'applications-office': ['applications-office','x-office-document','libreoffice-startcenter'],
    'applications-development': ['applications-development','development','text-x-script'],
    'applications-multimedia': ['applications-multimedia','multimedia-volume-control','audio-x-generic'],
    'applications-system': ['applications-system','preferences-system','system-run'],
    'preferences-desktop-accessibility': ['preferences-desktop-accessibility','preferences-desktop','accessibility'],
    'preferences-system': ['preferences-system','preferences-desktop','applications-system'],
    'emblem-favorite': ['emblem-favorite','starred','rating'],
    'application-x-executable': ['application-x-executable','application-default-icon','exec', GENERIC_ICON],
}

_ICON_OBJECT_CACHE = {}

def get_icon(name, fallback='application-x-executable'):
    icon_theme_setup()
    cache_key=(str(name), str(fallback), QIcon.themeName())
    cached=_ICON_OBJECT_CACHE.get(cache_key)
    if cached is not None:
        return cached
    candidates=[]
    for item in [name, *(ICON_ALIASES.get(str(name), []) if name else [])]:
        if item and item not in candidates: candidates.append(item)
    if isinstance(fallback, (list, tuple)):
        fb=list(fallback)
    else:
        fb=[fallback]
    for f in fb:
        if f and f not in candidates: candidates.append(f)
        for a in ICON_ALIASES.get(str(f), []):
            if a and a not in candidates: candidates.append(a)
    if GENERIC_ICON not in candidates: candidates.append(GENERIC_ICON)
    for n in candidates:
        if not n: continue
        if os.path.exists(str(n)):
            ic=QIcon(str(n))
        else:
            ic=QIcon.fromTheme(str(n))
            if ic.isNull():
                found=_find_icon_file(str(n))
                ic=QIcon(found) if found else ic
        if not ic.isNull():
            _ICON_OBJECT_CACHE[cache_key]=ic
            return ic
    ic=QIcon(GENERIC_ICON) if os.path.exists(GENERIC_ICON) else QIcon()
    _ICON_OBJECT_CACHE[cache_key]=ic
    return ic

def volume_slider(parent=None, maximum=None):
    """A horizontal volume slider that can go above 100 % (1.2.3, as in
    pavucontrol): a mark at 100 % (0 dB), the part above it drawn warm (the
    computer amplifies the sound itself there) and the volume in percent and
    decibels as its tooltip. `maximum`: the highest volume, else the one of
    Eduka-Settings → Sound."""
    from PyQt5.QtWidgets import QSlider, QStyle, QStyleOptionSlider
    from PyQt5.QtGui import QPainter, QColor, QPen, QPalette

    class VolumeSlider(QSlider):
        def __init__(self, parent=None):
            super().__init__(Qt.Horizontal, parent)
            self.setRange(0, 100)
            self.valueChanged.connect(self._tip)

        def _tip(self, value):
            try:
                import eduka_audio
                self.setToolTip(eduka_audio.volume_text(value))
            except Exception:
                self.setToolTip(f'{value} %')

        def paintEvent(self, e):
            super().paintEvent(e)
            if self.maximum() <= 100:
                return
            opt = QStyleOptionSlider(); self.initStyleOption(opt)
            groove = self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderGroove, self)
            handle = self.style().subControlRect(QStyle.CC_Slider, opt, QStyle.SC_SliderHandle, self)
            span = max(1, groove.width() - handle.width())
            left = groove.x() + handle.width() / 2
            mark = left + QStyle.sliderPositionFromValue(self.minimum(), self.maximum(), 100, span)
            now = left + QStyle.sliderPositionFromValue(self.minimum(), self.maximum(), self.value(), span)
            cy = groove.center().y() + 0.5
            p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
            if self.value() > 100 and self.isEnabled():
                # Above 100 %: a warm line over the filled part.
                warm = QColor('#f59e0b'); warm.setAlpha(230)
                p.setPen(QPen(warm, 4, Qt.SolidLine, Qt.RoundCap))
                p.drawLine(QRectF(mark, cy, max(0.0, now - handle.width() / 2 - mark), 0).topLeft(),
                           QRectF(mark, cy, max(0.0, now - handle.width() / 2 - mark), 0).topRight())
            if abs(now - mark) > handle.width() / 2 + 1:
                ink = QColor(self.palette().color(QPalette.WindowText)); ink.setAlpha(150 if self.isEnabled() else 70)
                p.setPen(QPen(ink, 1.6, Qt.SolidLine, Qt.RoundCap))
                p.drawLine(QRectF(mark, cy - 7, 0, 14).topLeft(), QRectF(mark, cy - 7, 0, 14).bottomLeft())
            p.end()

    slider = VolumeSlider(parent)
    if maximum is None:
        try:
            import eduka_audio
            maximum = eduka_audio.max_volume()
        except Exception:
            maximum = 100
    slider.setMaximum(int(maximum))
    slider.setAccessibleName('Volume')
    return slider


_INK_ICON_CACHE = {}

def ink_icon(icon, color, size=22):
    """1.2.3: a one-color (symbolic) icon drawn in `color`, so the status
    icons of Eduka-Panel stay readable with any icon theme. An icon theme
    made for dark panels draws them white, which was invisible on the light
    panel (after logging in again only the battery percentage and the red
    badge were left). Colored icons are returned as they are."""
    if icon is None or icon.isNull():
        return icon
    from PyQt5.QtGui import QPixmap, QPainter, QImage, QColor
    color=QColor(color)
    try:
        from PyQt5.QtWidgets import QApplication
        dpr=max(1.0, float(QApplication.instance().devicePixelRatio())) if QApplication.instance() else 1.0
    except Exception:
        dpr=1.0
    key=(icon.cacheKey(), color.rgba(), int(size), dpr)
    if key in _INK_ICON_CACHE:
        return _INK_ICON_CACHE[key]
    px=max(8, int(round(size*dpr)))
    pix=icon.pixmap(QSize(px, px))
    img=pix.toImage().convertToFormat(QImage.Format_ARGB32)
    seen=colored=0
    step=max(1, img.width()//24)
    for y in range(0, img.height(), step):
        for x in range(0, img.width(), step):
            c=img.pixelColor(x, y)
            if c.alpha() < 80:
                continue
            seen+=1
            if c.hsvSaturation() > 70 and c.value() > 60:
                colored+=1
    if not seen or colored > seen*0.15:
        out=icon                                 # a colored icon (or empty)
    else:
        tinted=QPixmap(pix.size()); tinted.fill(Qt.transparent)
        p=QPainter(tinted); p.drawPixmap(0, 0, pix)
        p.setCompositionMode(QPainter.CompositionMode_SourceIn); p.fillRect(tinted.rect(), color); p.end()
        tinted.setDevicePixelRatio(dpr)
        out=QIcon(tinted)
    if len(_INK_ICON_CACHE) > 300:
        _INK_ICON_CACHE.clear()
    _INK_ICON_CACHE[key]=out
    return out

def menu_button_icon_size(icon, height, keep_aspect=True):
    """Size for the Eduka-Menu button image.

    Theme icons are square. A custom picture keeps its proportions (up to 3:1,
    e.g. a school logo) so it is not squeezed into a square.
    """
    from PyQt5.QtGui import QImageReader
    height=max(12, int(height))
    width=height
    if keep_aspect and icon and os.path.isfile(str(icon)):
        try:
            real=QImageReader(str(icon)).size()
            if real.isValid() and real.height() > 0:
                ratio=max(0.5, min(3.0, real.width()/real.height()))
                width=int(round(height*ratio))
        except Exception:
            pass
    return QSize(width, height)

_FIELD_CODES = 'fFuUickdDnNvm'

def clean_exec(cmd):
    """The Exec line without its field codes: %f, %U, … are dropped (also the
    quoted "%f" some entries use, which would pass an empty argument) and %%
    becomes %."""
    if not cmd: return ''
    cmd=re.sub(r'(["\'])%[' + _FIELD_CODES + r']\1', '', cmd)
    cmd=re.sub(r'%(.)', lambda m: '%' if m.group(1) == '%' else ('' if m.group(1) in _FIELD_CODES else m.group(0)), cmd)
    return cmd.strip()

def safe_popen(cmd):
    """Start a helper program in the background (never through a shell)."""
    try:
        if isinstance(cmd, str): cmd=shlex.split(cmd)
        subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=child_env())
        return True
    except Exception:
        return False

def open_website(url=EDUKASAUN_WEBSITE):
    """Open a web page in the user's web browser (never a shell). 1.2.8: the
    browser is found by Eduka itself (open_target), not only by xdg-open."""
    url=str(url or '').strip()
    if not url.startswith(('https://', 'http://')):
        return False
    for mime in ('x-scheme-handler/https', 'x-scheme-handler/http'):
        entry=mime_default_desktop(mime)
        if entry and safe_popen(desktop_command(entry, url)):
            return True
    for browser in ('x-www-browser', 'sensible-browser', 'firefox-esr', 'firefox', 'chromium', 'chromium-browser',
                    'google-chrome', 'falkon', 'epiphany-browser', 'microsoft-edge'):
        if shutil.which(browser):
            return safe_popen([browser, url])
    return _open_with_tools(url)

# --- Opening files, folders and links (1.2.8) --------------------------------
# xdg-utils 1.2 opens everything through qtxdg-mat in an LXQt session; without
# the package qtxdg-tools nothing opened (Eduka-Norra closed and did nothing).
# Eduka finds the program itself, as the XDG specification describes: the
# mimeapps.list files (also lxqt-mimeapps.list), then the programs that say
# they open the type (mimeinfo.cache); gio and xdg-open come last.
_REMOTE_FOLDERS = ('trash:', 'computer:', 'network:', 'recent:', 'smb:', 'sftp:', 'ftp:', 'mtp:', 'afc:', 'admin:',
                   'dav:', 'davs:', 'nfs:')

def _xdg_dirs(kind):
    home=Path.home()
    if kind == 'config':
        first=Path(os.environ.get('XDG_CONFIG_HOME') or home/'.config')
        rest=os.environ.get('XDG_CONFIG_DIRS') or '/etc/xdg'
    else:
        first=Path(os.environ.get('XDG_DATA_HOME') or home/'.local'/'share')
        rest=os.environ.get('XDG_DATA_DIRS') or '/usr/local/share:/usr/share'
    return [first]+[Path(x) for x in rest.split(':') if x]

def _mimeapps_files():
    desktops=[d.lower() for d in (os.environ.get('XDG_CURRENT_DESKTOP') or '').split(':') if d] or ['lxqt']
    out=[]
    for base in _xdg_dirs('config'):
        out+=[base/f'{d}-mimeapps.list' for d in desktops]+[base/'mimeapps.list']
    for base in _xdg_dirs('data'):
        apps=base/'applications'
        out+=[apps/f'{d}-mimeapps.list' for d in desktops]+[apps/'mimeapps.list']
    return out

def _ini_values(path, section, key):
    """The ';' separated values of one key in one section of a .list file."""
    try:
        text=Path(path).read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return []
    current=''
    for line in text.splitlines():
        line=line.strip()
        if line.startswith('[') and line.endswith(']'):
            current=line[1:-1]
        elif current == section and '=' in line:
            k, v=line.split('=', 1)
            if k.strip() == key:
                return [x.strip() for x in v.split(';') if x.strip()]
    return []

def desktop_file_path(desktop_id):
    """The .desktop file of a desktop id, or None (kde4-x.desktop can also be
    kde4/x.desktop)."""
    if not desktop_id or not re.match(r'^[A-Za-z0-9_.+-]+\.desktop$', str(desktop_id)):
        return None
    for d in DESKTOP_DIRS:
        f=Path(d)/desktop_id
        if f.is_file():
            return f
        if '-' in desktop_id:
            f=Path(d)/desktop_id.replace('-', '/', 1)
            if f.is_file():
                return f
    return None

def _entry_values(path):
    try:
        text=Path(path).read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return {}
    body=text.split('[Desktop Entry]', 1)[-1].split('\n[', 1)[0]
    vals={}
    for line in body.splitlines():
        if '=' in line and not line.lstrip().startswith('#'):
            k, v=line.split('=', 1); vals.setdefault(k.strip(), v.strip())
    return vals

def _entry_usable(path):
    vals=_entry_values(path)
    if vals.get('Hidden', '').lower() == 'true' or not vals.get('Exec'):
        return False
    try:
        prog=shlex.split(vals['Exec'])[0]
    except (ValueError, IndexError):
        return False
    try_exec=vals.get('TryExec')
    if try_exec and not shutil.which(os.path.expanduser(try_exec)):
        return False
    # Entries that only hand the file on to xdg-open would fail the same way.
    return bool(shutil.which(prog)) and os.path.basename(prog) not in ('xdg-open', 'gio', 'exo-open', 'kde-open5')

def mime_default_desktop(mime, any_program=True):
    """The .desktop file that opens a MIME type: the default of the
    mimeapps.list files, then (with any_program) an added association and a
    program that says it opens the type; None when there is none."""
    if not mime:
        return None
    files=_mimeapps_files()
    for section in ('Default Applications', 'Added Associations') if any_program else ('Default Applications',):
        for f in files:
            for did in _ini_values(f, section, mime):
                path=desktop_file_path(did)
                if path and _entry_usable(path):
                    return path
    if not any_program:
        return None
    for base in _xdg_dirs('data'):
        for did in _ini_values(base/'applications'/'mimeinfo.cache', 'MIME Cache', mime):
            path=desktop_file_path(did)
            if path and _entry_usable(path):
                return path
    return None

def desktop_command(path, target):
    """The command of a .desktop file that opens `target`: its Exec with %f,
    %F, %u or %U replaced (or the target at the end), the other field codes
    dropped, inside a terminal for Terminal=true."""
    vals=_entry_values(path)
    try:
        args=shlex.split(vals.get('Exec', ''))
    except ValueError:
        return []
    out=[]; used=False
    for a in args:
        if a in ('%f', '%F', '%u', '%U'):
            out.append(target); used=True; continue
        if a in ('%i', '%c', '%k'):
            continue
        if '%' in a:
            def code(m):
                nonlocal used
                c=m.group(1)
                if c == '%':
                    return '%'
                if c in 'fFuU':
                    used=True
                    return target
                return ''
            a=re.sub(r'%(.)', code, a)
            if not a:
                continue
        out.append(a)
    if not out:
        return []
    if not used:
        out.append(target)
    if vals.get('Terminal', '').lower() == 'true':
        out=terminal_command(out)
    return out

def file_mime(path):
    """The MIME type of a file (by its name, else by `file`)."""
    import mimetypes
    mime=mimetypes.guess_type(str(path))[0]
    if mime:
        return mime
    try:
        out=subprocess.run(['file', '--brief', '--mime-type', str(path)], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, text=True, timeout=3).stdout.strip()
    except Exception:
        out=''
    return out or 'application/octet-stream'

def _open_with_tools(target):
    if shutil.which('gio') and safe_popen(['gio', 'open', target]):
        return True
    return bool(shutil.which('xdg-open')) and safe_popen(['xdg-open', target])

def open_target(target):
    """Open a folder, a file or a link with the program chosen for it (1.2.8).
    True when a program was started."""
    t=str(target or '').strip()
    if not t:
        return False
    low=t.lower()
    if low.startswith(('http://', 'https://')):
        return open_website(t)
    if low.startswith('file://'):
        import urllib.parse
        t=urllib.parse.unquote(t[7:]); low=t.lower()
    if low.startswith(_REMOTE_FOLDERS):
        return open_folder(t)
    if low.startswith('mailto:'):
        entry=mime_default_desktop('x-scheme-handler/mailto')
        return bool(entry and safe_popen(desktop_command(entry, t))) or _open_with_tools(t)
    local=os.path.expanduser(t)
    if os.path.isdir(local):
        return open_folder(local)
    if os.path.exists(local):
        mime=file_mime(local)
        entry=mime_default_desktop(mime) or (mime_default_desktop('text/plain') if mime.startswith('text/') else None)
        if entry:
            cmd=desktop_command(entry, local)
            if cmd and safe_popen(cmd):
                return True
    return _open_with_tools(t)

def set_mime_default(desktop_id, mimes):
    """Make a program the default for MIME types in ~/.config/mimeapps.list
    (and lxqt-mimeapps.list when LXQt keeps one), as xdg-mime does; 1.2.8:
    also when xdg-mime cannot work without qtxdg-mat."""
    if not desktop_file_path(desktop_id):
        return False
    cfg=_xdg_dirs('config')[0]
    targets=[cfg/'mimeapps.list']+([cfg/'lxqt-mimeapps.list'] if (cfg/'lxqt-mimeapps.list').is_file() else [])
    ok=True
    for f in targets:
        try:
            text=f.read_text(encoding='utf-8', errors='ignore') if f.is_file() else ''
        except OSError:
            text=''
        lines=text.splitlines()
        start=next((i for i, l in enumerate(lines) if l.strip() == '[Default Applications]'), None)
        if start is None:
            lines+=(['']  if lines and lines[-1].strip() else [])+['[Default Applications]']; start=len(lines)-1
        end=next((i for i in range(start+1, len(lines)) if lines[i].strip().startswith('[')), len(lines))
        body=[l for l in lines[start+1:end] if l.split('=', 1)[0].strip() not in mimes]
        while body and not body[-1].strip():
            body.pop()
        body+=[f'{m}={desktop_id};' for m in mimes]
        lines=lines[:start+1]+body+([''] if end < len(lines) else [])+lines[end:]
        try:
            f.parent.mkdir(parents=True, exist_ok=True)
            tmp=f.with_name(f.name+'.eduka-tmp')
            tmp.write_text('\n'.join(lines).rstrip('\n')+'\n', encoding='utf-8')
            os.replace(tmp, f)
        except OSError:
            ok=False
    return ok

# 1.1.28: Eduka-Desktop is not tied to the programs that come with LXQt. The
# terminal and the file manager are the user's defaults (Debian alternatives
# and xdg-mime), so FeatherPad, LXImage-Qt, QTerminal and others can be
# replaced by any other program.
TERMINALS = ('x-terminal-emulator', 'qterminal', 'konsole', 'xfce4-terminal', 'lxterminal', 'mate-terminal',
             'gnome-terminal', 'tilix', 'terminator', 'alacritty', 'kitty', 'xterm')
FILE_MANAGERS = ('pcmanfm-qt', 'dolphin', 'thunar', 'nemo', 'caja', 'nautilus', 'pcmanfm')

def _desktop_program(desktop_id):
    """The program of a .desktop file (its Exec), if it is installed."""
    if not desktop_id or not re.match(r'^[A-Za-z0-9_.+-]+\.desktop$', str(desktop_id)):
        return ''
    for d in DESKTOP_DIRS:
        f=Path(d)/desktop_id
        if f.is_file():
            try:
                exe=next((l.split('=', 1)[1] for l in f.read_text(encoding='utf-8', errors='ignore').splitlines()
                          if l.startswith('Exec=')), '')
                prog=shlex.split(exe)[0] if exe else ''
            except (ValueError, IndexError, OSError):
                prog=''
            return shutil.which(prog) or '' if prog else ''
    return ''

def default_terminal():
    """The terminal program to open: the one chosen in Eduka-Settings →
    Default Programs, then the system's choice."""
    try:
        chosen=_desktop_program(peek_desktop_config().get('terminal'))
    except Exception:
        chosen=''
    if chosen:
        return chosen
    for term in TERMINALS:
        path=shutil.which(term)
        if path:
            return path
    return ''

def default_file_manager():
    """The file manager for folders: the default for inode/directory, else
    the first one installed."""
    try:
        out=subprocess.run(['xdg-mime', 'query', 'default', 'inode/directory'], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, text=True, timeout=3).stdout.strip()
    except Exception:
        out=''
    if out.endswith('.desktop'):
        for d in DESKTOP_DIRS:
            f=Path(d)/out
            if f.is_file():
                try:
                    exe=next((l.split('=', 1)[1] for l in f.read_text(encoding='utf-8', errors='ignore').splitlines()
                              if l.startswith('Exec=')), '')
                    prog=shlex.split(exe)[0] if exe else ''
                except (ValueError, IndexError):
                    prog=''
                if prog and shutil.which(prog) and os.path.basename(prog) not in ('xdg-open', 'eduka-menu'):
                    return shutil.which(prog)
                break
    for fm in FILE_MANAGERS:
        path=shutil.which(fm)
        if path:
            return path
    return ''

def open_folder(path=None):
    """Show a folder in the user's file manager (1.2.8: never only through
    xdg-open, which fails on LXQt without qtxdg-tools)."""
    path=str(path or Path.home())
    # Only a file manager chosen for folders: other programs that can open a
    # folder (editors, disk usage) are not used for it.
    entry=mime_default_desktop('inode/directory', any_program=False)
    if entry:
        cmd=desktop_command(entry, path)
        if cmd and safe_popen(cmd):
            return True
    fm=default_file_manager()
    if fm:
        return safe_popen([fm, path])
    return _open_with_tools(path)

def open_terminal(workdir=None):
    term=default_terminal()
    if not term:
        # 1.2.1: QTerminal is recommended, not required, so it can be removed:
        # say so instead of doing nothing.
        eduka_ipc.notify(_('No terminal is installed'),
                         _('Install QTerminal (or another terminal) and choose it in Eduka-Settings → Default Programs.'),
                         'utilities-terminal')
        return False
    try:
        subprocess.Popen([term], cwd=str(workdir or Path.home()), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True, env=child_env())
        return True
    except Exception:
        return False

def terminal_command(args):
    """Run a Terminal=true application (htop, vim, …) inside a terminal
    window; without one it would run invisibly."""
    first=default_terminal()
    for term in ([first] if first else []) + list(TERMINALS):
        path=shutil.which(term)
        if not path:
            continue
        real=os.path.basename(os.path.realpath(path))
        if 'qterminal' in real:
            return [path, '-e', shlex.join(args)]   # qterminal takes one command line
        if real.startswith(('gnome-terminal', 'kgx')):
            return [path, '--', *args]
        return [path, '-e', *args]
    return list(args)

# Scratch 3 and TurboWarp (Electron) need these to show their stage with
# WebGL on old or blocklisted graphics chips.
WEBGL_FALLBACK_APPS = {'scratch-desktop', 'scratch3', 'turbowarp', 'turbowarp-desktop',
                       'org.turbowarp.turbowarp', 'edu.mit.scratch'}

def _webgl_fallback_app(args):
    names={os.path.basename(a).casefold() for a in args[:1]}
    if args and os.path.basename(args[0]) == 'flatpak':
        names|={a.casefold() for a in args[1:] if '.' in a and not a.startswith('-')}
    return bool(names & WEBGL_FALLBACK_APPS)

def launch_app(cmd, app_name='', terminal=False, workdir='', clean=True, dedicated_gpu=False):
    """Start an application from its Exec line, without a shell (as the
    desktop entry specification says). `clean=False`: the field codes were
    removed already (the application list stores cleaned Exec lines).
    `dedicated_gpu`: on the dedicated card of a computer with two (eduka_gpu)."""
    cmd=clean_exec(cmd) if clean else (cmd or '').strip()
    if not cmd: return False
    try:
        args=shlex.split(cmd)
    except ValueError:
        return False
    if not args: return False
    # Broken entries seen in the wild: "VAR=value program" and "~/bin/program".
    if '=' in args[0] and not args[0].startswith('/'):
        args=['env']+args
    elif args[0].startswith('~'):
        args[0]=os.path.expanduser(args[0])
    env=child_env()
    # Software OpenGL only where hardware OpenGL is missing (virtual machines,
    # llvmpipe): forcing it on every computer made games, videos and browsers slow.
    if virtual_machine() or not opengl_is_good():
        env.setdefault('LIBGL_ALWAYS_SOFTWARE', '1')
    env.setdefault('WEBKIT_DISABLE_DMABUF_RENDERER', '1')
    if dedicated_gpu:
        try:
            import eduka_gpu
            env.update(eduka_gpu.offload_env())
        except Exception:
            pass
    if _webgl_fallback_app(args):
        env.setdefault('MESA_GL_VERSION_OVERRIDE', '3.3')
        if '--ignore-gpu-blocklist' not in args:
            args += ['--ignore-gpu-blocklist', '--enable-unsafe-swiftshader']
    cwd=workdir if workdir and os.path.isdir(os.path.expanduser(workdir)) else None
    if cwd: cwd=os.path.expanduser(cwd)
    if terminal: args=terminal_command(args)
    try:
        subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True, env=env, cwd=cwd)
        return True
    except Exception:
        return False

def launch_entry(app, dedicated_gpu=False):
    """Start an application of the application list (Terminal= and Path=
    of its .desktop file are used; PrefersNonDefaultGPU= too)."""
    app=app or {}
    record_launch(app)
    gpu=bool(dedicated_gpu)
    if not gpu and app.get('gpu'):
        try:
            import eduka_gpu
            gpu=eduka_gpu.wants_dedicated(app)
        except Exception:
            gpu=False
    return launch_app(app.get('exec', ''), app.get('name', ''), bool(app.get('terminal')), app.get('workdir', ''), clean=False,
                      dedicated_gpu=gpu)

# How often programs are started from Eduka (0.11 RC3): Eduka-Quick fills its
# free slices with the programs used most. Only desktop ids and counts are
# kept, in the cache of the account.
USAGE_PATH = CACHE_DIR/'app-usage.json'

def read_usage():
    try:
        data=json.loads(USAGE_PATH.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}

def record_launch(app):
    did=str((app or {}).get('desktop_id') or '')
    if not did:
        return
    try:
        data=read_usage(); now=time.time()
        entry=data.get(did) if isinstance(data.get(did), dict) else {}
        # Older starts count less (half after about a month).
        age=max(0.0, now-float(entry.get('last', now)))
        score=float(entry.get('score', 0.0))*(0.5 ** (age/(30*86400)))+1.0
        data[did]={'score': round(score, 4), 'last': int(now)}
        if len(data) > 300:
            for key in sorted(data, key=lambda k: data[k].get('score', 0))[:len(data)-300]:
                data.pop(key, None)
        USAGE_PATH.parent.mkdir(parents=True, exist_ok=True)
        tmp=USAGE_PATH.with_suffix('.tmp'); tmp.write_text(json.dumps(data), encoding='utf-8'); os.replace(tmp, USAGE_PATH)
    except Exception:
        pass

def most_used_ids(limit=12):
    data=read_usage(); now=time.time()
    def score(item):
        entry=item[1] if isinstance(item[1], dict) else {}
        age=max(0.0, now-float(entry.get('last', now)))
        return float(entry.get('score', 0.0))*(0.5 ** (age/(30*86400)))
    return [k for k, _v in sorted(data.items(), key=score, reverse=True)[:limit]]

def current_desktops():
    """Desktop names for OnlyShowIn / NotShowIn (Eduka runs on LXQt)."""
    names={x.strip().casefold() for x in (os.environ.get('XDG_CURRENT_DESKTOP') or '').split(':') if x.strip()}
    return names | {'lxqt'}

def locale_keys():
    """['pt_BR', 'pt'], ['id_ID', 'id'], ['tet', 'pt_PT', 'pt'] …: the order in
    which translated names (Name[pt_BR]) of applications are used."""
    lang=ui_language()
    if lang.split('_')[0] == 'tet':      # Tetun, else Portuguese (as in Timor-Leste)
        return list(dict.fromkeys([lang, 'tet', 'pt_PT', 'pt']))
    if not lang or lang.startswith(('en', 'C')):
        return []
    keys=[lang]
    base=lang.split('_')[0]
    if base != lang: keys.append(base)
    return keys

def _localized(de, key, keys):
    for k in keys:
        value=de.get(f'{key}[{k}]')
        if value and value.strip():
            return value.strip()
    return (de.get(key) or '').strip()

def _true(value):
    return str(value or '').strip().lower() == 'true'

def _try_exec_ok(value):
    value=str(value or '').strip()
    if not value:
        return True
    if os.path.isabs(value):
        return os.access(value, os.X_OK)
    return shutil.which(value) is not None

def desktop_entry_state(path, keys=None, desktops=None):
    """(app or None, shown): shown is False for an entry that hides
    the application (NoDisplay, Hidden, OnlyShowIn/NotShowIn, TryExec)."""
    cp=configparser.ConfigParser(interpolation=None, strict=False)
    try: cp.read(path, encoding='utf-8')
    except Exception:
        try: cp.read(path)
        except Exception: return None, False
    if 'Desktop Entry' not in cp: return None, False
    de=cp['Desktop Entry']
    if de.get('Type','Application') != 'Application': return None, False
    if _true(de.get('NoDisplay')) or _true(de.get('Hidden')): return None, False
    desktops=current_desktops() if desktops is None else desktops
    only=[x.strip().casefold() for x in (de.get('OnlyShowIn') or '').split(';') if x.strip()]
    if only and not desktops.intersection(only): return None, False
    never=[x.strip().casefold() for x in (de.get('NotShowIn') or '').split(';') if x.strip()]
    if never and desktops.intersection(never): return None, False
    if not _try_exec_ok(de.get('TryExec')): return None, False
    keys=locale_keys() if keys is None else keys
    desktop_id=os.path.basename(path)
    raw_name=(de.get('Name') or '').strip()
    exec_cmd=(de.get('Exec') or '').strip()
    if is_internal_desktop_entry(desktop_id, raw_name, exec_cmd): return None, False
    if not raw_name or not exec_cmd: return None, False
    return {
        'name': _localized(de, 'Name', keys),
        'name_en': raw_name,
        'generic': _localized(de, 'GenericName', keys),
        'comment': _localized(de, 'Comment', keys),
        'icon': de.get('Icon','application-x-executable'),
        'exec': clean_exec(exec_cmd),
        'terminal': _true(de.get('Terminal')),
        'workdir': (de.get('Path') or '').strip(),
        'categories': de.get('Categories',''),
        'path': path,
        'desktop_id': desktop_id,
        'startup_wm_class': de.get('StartupWMClass',''),
        # Games that ask for the dedicated graphics card (since 0.11).
        'gpu': _true(de.get('PrefersNonDefaultGPU')),
        'keywords': ';'.join(x for x in (_localized(de, 'Keywords', keys), de.get('Keywords','')) if x)
    }, True

def parse_desktop_file(path):
    return desktop_entry_state(path)[0]

def _desktop_registry_signature():
    sig=[('format', APP_REGISTRY_FORMAT, DEB_VERSION), ('lang', ','.join(locale_keys())), ('desktops', ','.join(sorted(current_desktops())))]
    for d in DESKTOP_DIRS:
        d=os.path.expanduser(d)
        try:
            if not os.path.isdir(d):
                sig.append((d,0,0)); continue
            files=glob.glob(d+'/*.desktop')
            max_m=0
            for f in files:
                try: max_m=max(max_m, int(os.path.getmtime(f)))
                except Exception: pass
            sig.append((d,len(files),max_m))
        except Exception:
            sig.append((d,0,0))
    return sig


_APP_REGISTRY_MEMO = {'stamp': None, 'apps': []}

def read_app_registry_fast():
    """Return the current cached app list without checking signatures.
    This is used by the resident Eduka-Desktop startmenu so the window appears
    immediately. A background warm-up can rebuild the cache later.

    Eduka-Panel calls this for every window on every taskbar refresh, so the
    parsed list is kept in memory until the cache file itself changes.
    """
    ensure_dirs()
    try:
        st=APP_REGISTRY_PATH.stat()
        stamp=(st.st_mtime_ns, st.st_size)
    except OSError:
        return []
    if _APP_REGISTRY_MEMO['stamp'] == stamp:
        return list(_APP_REGISTRY_MEMO['apps'])
    try:
        data=json.loads(APP_REGISTRY_PATH.read_text(encoding='utf-8'))
        apps=data.get('apps', [])
        if isinstance(apps, list):
            apps=sorted(apps, key=lambda a: a.get('name','').casefold())
            _APP_REGISTRY_MEMO['stamp']=stamp; _APP_REGISTRY_MEMO['apps']=apps
            return list(apps)
    except Exception:
        pass
    return []

def is_internal_desktop_entry(desktop_id='', name='', exec_cmd=''):
    did=(desktop_id or '').strip().casefold()
    nm=(name or '').strip().casefold()
    ex=(exec_cmd or '').strip().casefold()
    if did in {x.casefold() for x in HIDE_IDS}: return True
    if nm in INTERNAL_APP_NAMES: return True
    if any(marker in ex for marker in INTERNAL_EXEC_MARKERS): return True
    # Virtual machine helpers (VirtualBox Guest Additions, VMware/SPICE agents)
    # are not applications for students; they work in the background.
    if any(m in did or m in nm or m in ex for m in VM_HELPER_MARKERS): return True
    return False

VM_HELPER_MARKERS = ('vboxclient', 'virtualbox guest', 'vbox-client', 'vboxservice', 'vboxdrmclient',
                     'virtualbox-guest', 'vmware-user', 'vmware user', 'spice-vdagent', 'qemu-guest')

def load_apps(force=False):
    """Fast application cache loader.
    The first scan builds a small JSON application cache in ~/.cache/eduka-desktop.
    Later Eduka-Menu openings read this cache, so clicking Eduka-Menu feels fast
    and RAM usage stays stable instead of repeatedly parsing every .desktop file.
    """
    ensure_dirs()
    sig=_desktop_registry_signature()
    if not force and APP_REGISTRY_PATH.exists():
        try:
            data=json.loads(APP_REGISTRY_PATH.read_text(encoding='utf-8'))
            if data.get('signature') == sig and isinstance(data.get('apps'), list):
                apps = sorted(data['apps'], key=lambda a: a.get('name','').casefold())
                registry_update('apps', {'count': len(apps), 'cache': 'hit', 'path': str(APP_REGISTRY_PATH)})
                return apps
        except Exception:
            pass
    seen={}; apps=[]; ids=set()
    keys=locale_keys(); desktops=current_desktops()
    for d in DESKTOP_DIRS:
        d=os.path.expanduser(d)
        if not os.path.isdir(d): continue
        for path in sorted(glob.glob(d+'/*.desktop')):
            desktop_id=os.path.basename(path)
            # The first file with a desktop ID wins, also when it hides the
            # application (a user copy with NoDisplay=true or Hidden=true).
            if desktop_id in ids: continue
            ids.add(desktop_id)
            app, _shown=desktop_entry_state(path, keys, desktops)
            if not app: continue
            exe=(app['exec'].split() or [''])[0]
            key=(app['name'].casefold(), os.path.basename(exe).casefold(), app['desktop_id'].casefold())
            if key in seen: continue
            seen[key]=True; apps.append(app)
    apps=sorted(apps, key=lambda a: a['name'].casefold())
    try:
        tmp=APP_REGISTRY_PATH.with_suffix('.json.tmp')
        tmp.write_text(json.dumps({'version': VERSION, 'signature': sig, 'apps': apps}, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, APP_REGISTRY_PATH)
        registry_update('apps', {'count': len(apps), 'cache': 'rebuilt', 'path': str(APP_REGISTRY_PATH)})
    except Exception:
        pass
    return apps

def rebuild_app_registry():
    return load_apps(force=True)

def _has_word(text, word):
    """True when `word` (or its plural) is a whole word of `text`: "calc"
    is in "LibreOffice Calc" but not in "Calculator"."""
    return re.search(r'(?<![a-z0-9])' + re.escape(word) + r's?(?![a-z0-9])', text) is not None

def app_override_category(app):
    # The English name decides (names may be translated now).
    name=(app.get('name_en','') or app.get('name','') or '').strip().casefold()
    exe=os.path.basename((app.get('exec','').split() or [''])[0]).casefold()
    did=(app.get('desktop_id','') or '').replace('.desktop','').casefold()
    for key, cat in CATEGORY_NAME_OVERRIDES.items():
        if key == did or _has_word(name, key):
            return cat
    for key, cat in CATEGORY_EXEC_OVERRIDES.items():
        if key == exe or key in did or _has_word(name, key):
            return cat
    return ''

# Edukasaun is the one menu for learning, science and games: the main
# categories Education, Science and Game of the freedesktop.org menu
# specification, their usual sub-categories, and well-known learning apps.
EDUKASAUN_CATEGORY_WORDS = ('education', 'science', 'game', 'math', 'astronomy', 'chemistry', 'physics',
                            'biology', 'geography', 'geoscience')
EDUKASAUN_APP_WORDS = ('gcompris', 'scratch', 'turbowarp', 'kdeedu', 'kbruch', 'kturtle', 'kstars', 'kalzium',
                       'marble', 'geogebra', 'tuxpaint', 'tux paint', 'tuxmath', 'tuxtype', 'stellarium', 'celestia')

def app_in_edukasaun(app):
    """True for an education, science or game application (shown only in
    the Edukasaun category, not a second time elsewhere)."""
    cats=(app.get('categories','') or '').casefold()
    if any(w in cats for w in EDUKASAUN_CATEGORY_WORDS):
        return True
    name=((app.get('name_en','') or '')+' '+(app.get('name','') or '')).casefold()
    did=(app.get('desktop_id','') or '').replace('.desktop','').casefold()
    exe=os.path.basename((app.get('exec','').split() or [''])[0]).casefold()
    return any(_has_word(name, w) or w == did or w == exe for w in EDUKASAUN_APP_WORDS)

def app_matches_category(app, category):
    if category == 'All':
        return True
    if category == 'Favorites':
        return False
    override = app_override_category(app)
    if override:
        return category == override
    # Games, learning and science applications: only in Edukasaun.
    if app_in_edukasaun(app):
        return category == 'Edukasaun'
    if category == 'Edukasaun':
        return False
    cats=(app.get('categories','') or '').lower()
    name=((app.get('name_en','') or '')+' '+(app.get('name','') or '')).lower()
    did=(app.get('desktop_id','') or '').lower()
    exe=os.path.basename((app.get('exec','').split() or [''])[0]).lower()
    blob=' '.join([cats,name,did,exe])
    # Category priority rules. These keep broad/incorrect .desktop categories from
    # placing multimedia/preference apps in Programming.
    multimedia_words=['audio','video','audiovideo','multimedia','player','vlc','audacious','mpv','celluloid','pavucontrol']
    pref_words=['settings','preferences','configuration','appearance','brightness','desktopsettings','lxqt-config','nm-connection-editor']
    if category == 'Sound & Video' and any(x in blob for x in multimedia_words):
        return True
    if category == 'Preferences' and any(x in blob for x in pref_words):
        return True
    if category == 'Programming' and (any(x in blob for x in multimedia_words+pref_words) or 'development' not in cats):
        return False
    for cname, icon, needles in CATEGORY_ORDER:
        if cname == category:
            return any(n.lower() in cats or n.lower() in name or n.lower() in did or n.lower() in exe for n in needles)
    return False


def pinned_config_path():
    return PANEL_CONFIG_DIR/'pinned-taskbar.json'

def read_pinned_apps():
    data=read_json(pinned_config_path(), {'pinned': []})
    pins=data.get('pinned', [])
    return pins if isinstance(pins, list) else []

def save_pinned_apps(pins):
    cleaned=[]
    for p in pins:
        if not p or p in cleaned:
            continue
        app = app_by_pin_key(p) if 'app_by_pin_key' in globals() else None
        if app and is_desktop_shell_app(app):
            continue
        cleaned.append(p)
    write_json(pinned_config_path(), {'pinned': cleaned})
    touch_reload()

def pin_app_key(app):
    if not app: return ''
    return app.get('desktop_id') or app.get('path') or app.get('name','')

def is_app_pinned(app):
    key=pin_app_key(app)
    return bool(key and key in read_pinned_apps())

def pin_app(app):
    key=pin_app_key(app)
    if not key: return False
    pins=read_pinned_apps()
    if key not in pins:
        pins.append(key); save_pinned_apps(pins)
    return True

def unpin_app(app_or_key):
    key=pin_app_key(app_or_key) if isinstance(app_or_key, dict) else str(app_or_key or '')
    pins=[p for p in read_pinned_apps() if p != key]
    save_pinned_apps(pins); return True

def favorite_config_path():
    return MENU_CONFIG_DIR/'favorites.json'

def read_favorites():
    data=read_json(favorite_config_path(), {'favorites': []})
    favs=data.get('favorites', [])
    if not isinstance(favs, list):
        return []
    # Keep the right-side Favorites area responsive and visually stable.
    return favs[:MAX_FAVORITES]

def is_favorite(app):
    key=pin_app_key(app)
    return bool(key and key in read_favorites())

def save_favorites(favs):
    cleaned=[]
    for f in favs:
        if f and f not in cleaned:
            cleaned.append(f)
        if len(cleaned) >= MAX_FAVORITES:
            break
    write_json(favorite_config_path(), {'favorites': cleaned})

def favorite_app(app):
    key=pin_app_key(app)
    if not key: return False
    favs=read_favorites()
    if key not in favs:
        if len(favs) >= MAX_FAVORITES:
            return False
        favs.append(key); save_favorites(favs); touch_reload()
    return True

def unfavorite_app(app_or_key):
    key=pin_app_key(app_or_key) if isinstance(app_or_key, dict) else str(app_or_key or '')
    favs=[f for f in read_favorites() if f != key]
    save_favorites(favs); touch_reload(); return True

def app_by_pin_key(key):
    key=str(key or '')
    if not key:
        return None
    apps = read_app_registry_fast() or load_apps(force=False)
    for app in apps:
        if key in [app.get('desktop_id'), app.get('path'), app.get('name')]:
            return app
    return None


def is_desktop_shell_app(app):
    """Return True for desktop/background/helper launchers that must never
    appear as real taskbar entries or pinned taskbar launchers."""
    if not isinstance(app, dict):
        return False
    name=(app.get('name','') or '').strip().casefold()
    did=(app.get('desktop_id','') or '').strip().casefold()
    exe=(app.get('exec','') or '').strip().casefold()
    path=(app.get('path','') or '').strip().casefold()
    blob=' '.join([name,did,exe,path])
    if name in {'desktop','workspace','background','desktop folder'}:
        return True
    if any(x in blob for x in ['eduka-menu','eduka-panel','eduka-desktop','edukasaun-desktop','edukasaun desktop']):
        return True
    if 'pcmanfm' in blob and any(x in blob for x in ['--desktop','desktop.desktop','desktop folder']):
        return True
    if did in {'pcmanfm-qt-desktop.desktop','pcmanfm-desktop.desktop','desktop.desktop'}:
        return True
    return False

def filter_apps(apps, category='All', query=''):
    q=(query or '').strip().casefold(); res=[]
    for app in apps:
        text=' '.join([app.get('name',''), app.get('name_en',''), app.get('generic',''), app.get('comment',''), app.get('keywords',''), app.get('categories','')]).casefold()
        if q and q not in text: continue
        if app_matches_category(app, category): res.append(app)
    return sorted(res, key=lambda a: a['name'].casefold())

def _norm_window_text(value):
    return re.sub(r'[^a-z0-9]+', ' ', (value or '').casefold()).strip()

EDUKA_OWN_WINDOWS = [
    (('eduka-settings', 'eduka-menu-settings', 'eduka settings'),
     {'name': 'Eduka-Settings', 'icon': 'preferences-system', 'exec': 'eduka-settings', 'desktop_id': 'eduka-settings.desktop'}),
    (('eduka-about', 'about edukasaun'),
     {'name': 'About Edukasaun', 'icon': 'help-about', 'exec': 'eduka-about', 'desktop_id': 'eduka-about.desktop'}),
]
# Words many application names share; they must not decide a match alone.
GENERIC_WINDOW_WORDS = {'eduka', 'edukasaun', 'settings', 'system', 'manager', 'update', 'updates',
                        'desktop', 'application', 'applications', 'viewer', 'editor', 'tools', 'center',
                        'centre', 'configuration', 'preferences', 'linux', 'debian', 'about',
                        # 1.2.20: the name of a desktop is no program: the crash report of
                        # lxqt-session showed as "LXQt File Archiver" on the taskbar.
                        'lxqt', 'gnome', 'xfce', 'plasma', 'session'}

def find_app_for_window(title, wm_class=''):
    """Match an X11/LXQt window to its .desktop application.
    0.9.6: improved for PCManFM-Qt and minimized windows so taskbar labels
    show the real app name instead of generic titles such as "Desktop".
    """
    apps=read_app_registry_fast() or load_apps()
    t=_norm_window_text(title)
    c=_norm_window_text(wm_class)
    raw_c=(wm_class or '').casefold()
    raw_t=(title or '').casefold()

    # Eduka's own windows are hidden from the application list, so they
    # would otherwise borrow another Eduka application's name and icon.
    for needles, own in EDUKA_OWN_WINDOWS:
        if any(n in raw_c or raw_t.startswith(n) for n in needles):
            return dict(own)

    # Explicit desktop/file-manager class mapping first. The program itself
    # (pcmanfm-qt.desktop, qterminal.desktop) wins over its other entries,
    # "Desktop" (pcmanfm-qt --desktop-pref) and the drop-down terminal.
    for needle, main_id, extra in (('pcmanfm', 'pcmanfm-qt.desktop', '--desktop'), ('qterminal', 'qterminal.desktop', '--drop')):
        if needle in raw_c:
            found=[app for app in apps
                   if needle in ' '.join([app.get('name',''), app.get('desktop_id',''), app.get('exec','')]).casefold()]
            found.sort(key=lambda a: (a.get('desktop_id','') != main_id, extra in (a.get('exec','') or ''), a.get('name','')))
            if found:
                return found[0]

    best=None; best_score=0
    t_words=set(t.split()); c_words=set(c.split()); t_pad=f' {t} '; c_pad=f' {c} '
    for app in apps:
        tokens=[app.get('name',''), app.get('name_en',''), app.get('startup_wm_class',''), app.get('desktop_id','').replace('.desktop',''), _exec_identity(app.get('exec',''))]
        norm_tokens=[_norm_window_text(x) for x in tokens if x]
        score=0
        for tok in norm_tokens:
            if not tok: continue
            tok_pad=f' {tok} '
            # Whole words only: "Reset settings" is not "…-Setting", a
            # window of class "python3" is not every Python program.
            if c and (tok == c or tok_pad in c_pad or c_pad in tok_pad): score=max(score, 100)
            elif t and (tok == t or tok_pad in t_pad): score=max(score, 80)
            else:
                # The name in a title like "file.txt - FeatherPad".
                for part in tok.split():
                    if len(part) >= 4 and part not in GENERIC_WINDOW_WORDS and (part in t_words or part in c_words): score=max(score, 40)
        if score > best_score:
            best_score=score; best=app
    return best

# Programs that only start the real application: the next argument names it.
_EXEC_WRAPPERS = {'env', 'sh', 'bash', 'dash', 'python', 'python3', 'perl', 'ruby', 'node', 'java', 'mono',
                  'wine', 'sudo', 'pkexec', 'flatpak', 'snap', 'nice', 'ionice', 'exec', 'run',
                  'gtk-launch', 'dbus-launch', 'xdg-open', 'torsocks'}

def _exec_identity(cmd):
    """The program an Exec line really starts: "python3 -m thonny" → thonny,
    "flatpak run org.gnome.gedit" → org.gnome.gedit."""
    try:
        args=shlex.split(cmd or '')
    except ValueError:
        args=(cmd or '').split()
    for a in args:
        if a.startswith('-') or ('=' in a and not a.startswith('/')):
            continue
        base=os.path.basename(a).casefold()
        if base in _EXEC_WRAPPERS:
            continue
        return re.sub(r'\.(py|sh|pl|rb|js|jar|exe)$', '', base)
    return ''

def distro_info():
    """Return the public Edukasaun identity shown in System Information.

    Live-image/remaster build tools can overwrite /etc/os-release with their
    own build metadata.  That implementation detail must not replace the
    product identity presented to desktop users.
    """
    return {
        'os': 'Edukasaun OS',
        'version': '1.0',
        'base': 'Based on Debian Stable',
        'desktop': 'Eduka-Desktop (LXQt Session)',
    }

def desktop_folder():
    """Return the user's Desktop folder, following xdg-user-dir when present."""
    try:
        out=subprocess.check_output(['xdg-user-dir','DESKTOP'], text=True, stderr=subprocess.DEVNULL).strip()
        if out:
            return Path(out).expanduser()
    except Exception:
        pass
    return Path.home()/'Desktop'

def _safe_desktop_filename(name):
    base=re.sub(r'[^A-Za-z0-9._-]+','-', str(name or 'application')).strip('-') or 'application'
    if not base.endswith('.desktop'):
        base += '.desktop'
    return base

def add_app_to_desktop(app):
    """Create a desktop shortcut for an application.
    Works with normal .desktop files and generated shortcuts.
    """
    try:
        folder=desktop_folder(); folder.mkdir(parents=True, exist_ok=True)
        src=Path(app.get('path','')) if isinstance(app, dict) else Path('')
        dest=folder/_safe_desktop_filename(app.get('desktop_id') or app.get('name','Application'))
        if src.exists() and src.suffix == '.desktop':
            data=src.read_text(errors='ignore')
        else:
            data='[Desktop Entry]\nType=Application\nName=%s\nExec=%s\nIcon=%s\nTerminal=false\nCategories=Application;\n' % (
                app.get('name','Application'), app.get('exec',''), app.get('icon','application-x-executable'))
        dest.write_text(data, encoding='utf-8')
        try:
            mode=dest.stat().st_mode
            dest.chmod(mode | 0o755)
        except Exception:
            pass
        safe_popen(['gio','set',str(dest),'metadata::trusted','true'])
        return True, str(dest)
    except Exception as e:
        return False, str(e)

_LXQT_SESSION = ['dbus-send','--session','--type=method_call','--print-reply','--dest=org.lxqt.session','/LXQtSession']
SESSION_COMMANDS = {
    # Run directly: Eduka asks for confirmation with its own leave screen
    # (eduka-session-action), so LXQt's plain dialog is never shown.
    'lock': [['lxqt-leave','--lockscreen'], ['loginctl','lock-session'], ['xdg-screensaver','lock']],
    'logout': [_LXQT_SESSION+['org.lxqt.session.logout'], ['loginctl','terminate-session', os.environ.get('XDG_SESSION_ID','')]],
    'shutdown': [_LXQT_SESSION+['org.lxqt.session.powerOff'], ['systemctl','poweroff']],
    'restart': [_LXQT_SESSION+['org.lxqt.session.reboot'], ['systemctl','reboot']],
    'suspend': [['systemctl','suspend']],
    'hibernate': [['systemctl','hibernate']],
}

def _logind_can(method):
    """'yes', 'no', 'challenge', 'na' … from systemd-logind (CanSuspend,
    CanHibernate); '' when logind cannot be asked."""
    if not shutil.which('busctl'):
        return ''
    try:
        out=subprocess.run(['busctl', 'call', 'org.freedesktop.login1', '/org/freedesktop/login1',
                            'org.freedesktop.login1.Manager', method], capture_output=True, text=True, timeout=3)
        m=re.search(r'"([a-z-]+)"', out.stdout or '')
        return m.group(1) if out.returncode == 0 and m else ''
    except Exception:
        return ''

def can_suspend():
    answer=_logind_can('CanSuspend')
    if answer:
        return answer in ('yes', 'challenge')
    try:
        return 'mem' in Path('/sys/power/state').read_text()
    except Exception:
        return False

def can_hibernate():
    """Hibernate needs a swap space as big as the memory and a resume
    setting; logind knows whether this computer has both."""
    answer=_logind_can('CanHibernate')
    if answer:
        return answer in ('yes', 'challenge')
    return False

def session_action(action):
    """Run the first available command for a session action (a missing
    program is skipped, so the next one is tried)."""
    for cmd in SESSION_COMMANDS.get(action, []):
        if not shutil.which(cmd[0]) or not all(cmd):
            continue
        if cmd[0] == 'dbus-send':
            # Only lxqt-session knows how to end the session cleanly; when it
            # does not answer, use the next command.
            try:
                if subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5).returncode == 0:
                    return True
            except Exception:
                pass
            continue
        if safe_popen(cmd):
            return True
    return False

def confirm_session_action(action):
    """Open the Eduka leave screen (lock runs at once)."""
    if action == 'lock':
        return session_action('lock')
    return safe_popen(['eduka-session-action', action])


# ---------------------------------------------------------------------------
# Time zone of this computer and its place on the map (zone1970.tab).
# ---------------------------------------------------------------------------
def local_timezone_name():
    tz=os.environ.get('TZ', '').lstrip(':')
    if tz and '/' in tz:
        return tz
    # /etc/localtime first: systemd-timedated (Eduka-Settings → Date & Time,
    # Sync time) changes only this link; /etc/timezone may be left behind.
    try:
        link=os.readlink('/etc/localtime')
        if '/zoneinfo/' in link:
            return link.split('/zoneinfo/', 1)[1]
    except Exception:
        pass
    try:
        name=Path('/etc/timezone').read_text().strip()
        if name: return name
    except Exception:
        pass
    try:
        link=os.path.realpath('/etc/localtime')
        if '/zoneinfo/' in link:
            return link.split('/zoneinfo/', 1)[1]
    except Exception:
        pass
    return 'Etc/UTC'

def _iso6709(text):
    """'-0833+12535' or '+394538-1045901' -> (lat, lon) in degrees."""
    m=re.fullmatch(r'([+-])(\d{2})(\d{2})(\d{2})?([+-])(\d{3})(\d{2})(\d{2})?', text)
    if not m: return None
    sa, d1, m1, s1, so, d2, m2, s2 = m.groups()
    lat=int(d1)+int(m1)/60+int(s1 or 0)/3600; lon=int(d2)+int(m2)/60+int(s2 or 0)/3600
    return (-lat if sa == '-' else lat, -lon if so == '-' else lon)

_ZONES={}

def zone_table():
    """{zone name: (lat, lon, country codes)} from tzdata."""
    if _ZONES: return _ZONES
    for name in ('/usr/share/zoneinfo/zone1970.tab', '/usr/share/zoneinfo/zone.tab'):
        try:
            for line in open(name, encoding='utf-8'):
                if line.startswith('#') or not line.strip(): continue
                parts=line.rstrip('\n').split('\t')
                if len(parts) >= 3:
                    pos=_iso6709(parts[1])
                    if pos and parts[2] not in _ZONES: _ZONES[parts[2]]=(pos[0], pos[1], parts[0])
        except Exception:
            pass
    return _ZONES

def zone_position(name=None):
    name=name or local_timezone_name()
    return zone_table().get(name)

def zone_info(name=None, when=None):
    """Offset, abbreviation and daylight saving of a zone (zoneinfo follows
    each country's own DST rules)."""
    import datetime
    name=name or local_timezone_name()
    try:
        from zoneinfo import ZoneInfo
        tz=ZoneInfo(name)
    except Exception:
        tz=datetime.timezone.utc; name='UTC'
    now=(when or datetime.datetime.now(datetime.timezone.utc)).astimezone(tz)
    off=now.utcoffset() or datetime.timedelta(0); dst=now.dst() or datetime.timedelta(0)
    mins=int(off.total_seconds()//60); sign='+' if mins >= 0 else '-'; mins=abs(mins)
    # Does this zone use daylight saving at all this year?
    uses=False
    try:
        jan=datetime.datetime(now.year, 1, 15, tzinfo=tz); jul=datetime.datetime(now.year, 7, 15, tzinfo=tz)
        uses=jan.utcoffset() != jul.utcoffset()
    except Exception:
        pass
    return {'name': name, 'local': now, 'offset': f'UTC{sign}{mins//60:02d}:{mins%60:02d}', 'abbr': now.tzname() or '',
            'dst_now': bool(dst.total_seconds()), 'uses_dst': uses, 'hours': (off.total_seconds()/3600.0)}


# ---------------------------------------------------------------------------
# Weather: location from the internet address (GeoJS, open source), else the
# time zone's city; forecast from Open-Meteo (open source, no key, CC BY 4.0).
# ---------------------------------------------------------------------------
WEATHER_CACHE = CACHE_DIR/'weather.json'
WEATHER_KINDS = {0: 'clear', 1: 'partly', 2: 'partly', 3: 'cloudy', 45: 'fog', 48: 'fog',
                 51: 'drizzle', 53: 'drizzle', 55: 'drizzle', 56: 'drizzle', 57: 'drizzle',
                 61: 'rain', 63: 'rain', 65: 'rain', 66: 'rain', 67: 'rain', 80: 'rain', 81: 'rain', 82: 'rain',
                 71: 'snow', 73: 'snow', 75: 'snow', 77: 'snow', 85: 'snow', 86: 'snow',
                 95: 'thunder', 96: 'thunder', 99: 'thunder'}
WEATHER_TEXT = {'clear': 'Clear sky', 'partly': 'Partly cloudy', 'cloudy': 'Cloudy', 'fog': 'Fog', 'drizzle': 'Drizzle',
                'rain': 'Rain', 'snow': 'Snow', 'thunder': 'Thunderstorm'}

def _get_json(url, timeout=6):
    import urllib.request
    req=urllib.request.Request(url, headers={'User-Agent': f'Eduka-Desktop/{VERSION} (Edukasaun OS)'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read(200000).decode('utf-8', 'replace'))

def weather_location():
    """(lat, lon, city) of this computer: GeoJS (open source, no account),
    otherwise the city of the time zone. Only one outside service is asked
    (the weather can be switched off in Eduka-Settings → Clock)."""
    for url, keys in (('https://get.geojs.io/v1/ip/geo.json', ('latitude', 'longitude', 'city')),):
        try:
            d=_get_json(url)
            lat=float(d[keys[0]]); lon=float(d[keys[1]])
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return lat, lon, str(d.get(keys[2]) or '')[:40]
        except Exception:
            continue
    pos=zone_position()
    if pos:
        return pos[0], pos[1], local_timezone_name().split('/')[-1].replace('_', ' ')
    return None

# 1.2.20: MET Norway (api.met.no, CC BY 4.0) answers when Open-Meteo does
# not: its symbols as the kinds and WMO codes of Open-Meteo.
MET_SYMBOLS = (('thunder', 'thunder', 95), ('sleet', 'snow', 66), ('snow', 'snow', 73), ('heavyrain', 'rain', 65),
               ('lightrain', 'drizzle', 53), ('rain', 'rain', 63), ('fog', 'fog', 45), ('partlycloudy', 'partly', 2),
               ('fair', 'partly', 1), ('clearsky', 'clear', 0), ('cloudy', 'cloudy', 3))

def met_symbol(symbol):
    """(kind, code, is_day) of a MET Norway symbol such as 'rainshowers_night'."""
    symbol=str(symbol or '')
    for part, kind, code in MET_SYMBOLS:
        if part in symbol:
            return kind, code, not symbol.endswith('_night')
    return 'cloudy', 3, not symbol.endswith('_night')

def met_weather(lat, lon, city=''):
    """The weather of fetch_weather() from MET Norway (1.2.20)."""
    import datetime
    d=_get_json('https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=%.3f&lon=%.3f' % (lat, lon), timeout=8)
    steps=(d.get('properties') or {}).get('timeseries') or []
    now=time.time(); cur=None; temps=[]
    for st in steps:
        try:
            t=datetime.datetime.fromisoformat(str(st.get('time')).replace('Z', '+00:00')).timestamp()
        except ValueError:
            continue
        details=((st.get('data') or {}).get('instant') or {}).get('details') or {}
        if cur is None and t >= now-3600:
            cur=st
        if now-3600 <= t <= now+24*3600 and details.get('air_temperature') is not None:
            temps.append(float(details['air_temperature']))
    if cur is None:
        raise ValueError('MET Norway: no forecast')
    data=cur.get('data') or {}
    inst=(data.get('instant') or {}).get('details') or {}
    nxt=data.get('next_1_hours') or data.get('next_6_hours') or {}
    kind, code, is_day=met_symbol((nxt.get('summary') or {}).get('symbol_code'))
    return {'code': code, 'kind': kind, 'temp': float(inst.get('air_temperature', 0.0)), 'is_day': is_day,
            'wind': float(inst.get('wind_speed', 0.0) or 0.0)*3.6, 'tmax': max(temps) if temps else None,
            'tmin': min(temps) if temps else None, 'city': city, 'lat': lat, 'lon': lon, 'time': time.time(),
            'source': 'MET Norway'}

def fetch_weather():
    """Current weather and today's range, or None without internet."""
    loc=weather_location()
    if not loc: return None
    lat, lon, city=loc
    url=('https://api.open-meteo.com/v1/forecast?latitude=%.3f&longitude=%.3f'
         '&current=temperature_2m,weather_code,is_day,wind_speed_10m&daily=temperature_2m_max,temperature_2m_min'
         '&timezone=auto&forecast_days=1' % (lat, lon))
    try:
        d=_get_json(url)
        cur=d.get('current') or {}
        code=int(cur.get('weather_code', 0))
        daily=d.get('daily') or {}
        out={'code': code, 'kind': WEATHER_KINDS.get(code, 'cloudy'), 'temp': float(cur.get('temperature_2m', 0.0)),
             'is_day': bool(cur.get('is_day', 1)), 'wind': float(cur.get('wind_speed_10m', 0.0) or 0.0),
             'tmax': (daily.get('temperature_2m_max') or [None])[0], 'tmin': (daily.get('temperature_2m_min') or [None])[0],
             'city': city, 'lat': lat, 'lon': lon, 'time': time.time(), 'source': 'Open-Meteo'}
    except Exception:
        out=met_weather(lat, lon, city)       # 1.2.20: the second source
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True); write_json(WEATHER_CACHE, out)
    except Exception:
        pass
    return out

def cached_weather(max_age=3*3600):
    try:
        d=json.loads(WEATHER_CACHE.read_text(encoding='utf-8'))
        if isinstance(d, dict) and time.time()-float(d.get('time', 0)) < max_age and d.get('kind') in WEATHER_TEXT:
            return d
    except Exception:
        pass
    return None
