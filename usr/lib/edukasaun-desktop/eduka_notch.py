#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Eduka-Norra (Edukasaun Desktop Suite 1.1.29).

A pill at the top of the screen, in the middle, like the notch of a phone,
with modules: each module is one tab (34 in 1.2.7), switched on or off in
Eduka-Settings → Eduka-Norra.

  Music            music & lyrics, radio, the song title under the notch,
                   volume and brightness in the notch (HUD)
  Schedule & notes calendar (the agenda of the Action Center and iCalendar
                   files or links), to-do, notes and flashcards, world
                   clock, teleprompter, currency, day progress
  Focus & body     Pomodoro & timer, health, screen time, when the
                   computer is left alone
  AI               AI chat and translation (Claude or Ollama; off until set)
  Files & screen   shelf & drop (with smaller photos, videos and PDFs),
                   files from a phone, text copied from the screen,
                   bookmarks
  PC control       control (sound, brightness, night light), Wi-Fi &
                   Bluetooth, notifications, system, dashboard, weather
Around it: the dock of Eduka-Panel, snap zones, animations and liquid
glass, and Buddy.

Closed, it shows two things the user picks (time, date, weather,
next event or to-do, temperature, processor, memory, disk, Wi-Fi, day
progress, world clock, screen time), a running timer, a little wave while
music plays, and new notifications for a moment. Pointing at it, clicking
it or Super+Alt+N opens it.

The idea comes from Poni by Alim AJ (https://poni.web.id), an interactive
notch for Windows. Poni's source code is not published, so Eduka-Norra is
written new for Eduka-Desktop. It runs inside Eduka-Panel (no program more
in memory) and follows the theme of the Edukasaun Desktop Suite; its
calendar is the agenda of the Action Center, its toggles are the ones of
the Action Center, its settings live in Eduka-Settings.
"""
import math
import os
import re
import shutil
import subprocess
import time
import datetime as dt
from pathlib import Path

from PyQt5.QtCore import (Qt, QEasingCurve, QEvent, QLocale, QObject, QPointF, QRect, QRectF, QSize, QThread, QTimer,
                          QUrl, QVariantAnimation, pyqtSignal, pyqtSlot)
from PyQt5.QtGui import (QBrush, QColor, QCursor, QFont, QFontMetrics, QGuiApplication, QIcon, QImage, QLinearGradient,
                         QPainter, QPainterPath, QPen, QPixmap, QRegion)
from PyQt5.QtWidgets import (QApplication, QButtonGroup, QHBoxLayout, QLineEdit, QMenu, QPlainTextEdit, QScrollArea,
                             QSizePolicy, QSpinBox, QStackedWidget, QToolButton, QVBoxLayout, QWidget)

import eduka_notch_data as nd

try:
    from eduka_common import _
except Exception:                       # stand-alone tests
    def _(text):
        return text

try:
    # Importing QtDBus registers QDBusMessage for the slots of MediaWatch
    # (Eduka-Settings imports this module without D-Bus otherwise).
    from PyQt5.QtDBus import QDBusMessage
    _dbus_slot = pyqtSlot(QDBusMessage)
except (ImportError, TypeError):
    def _dbus_slot(fn):
        return fn

# ---------------------------------------------------------------- modules
# (key, name, icon, group, on from the start)
# 1.2.7 (Eduka-Norra): the order of the tabs; Control and Settings (the end)
# open Eduka-Settings. 1.2.8: only the important tabs are on from the start
# (and once for a choice saved before); the others are switched on in
# Eduka-Settings → Eduka-Norra → Modules when they are needed. Notifications
# is on: while Eduka-Norra is on it keeps the notifications (the bell of
# Eduka-Panel steps aside).
MODULES = (
    ('dashboard', 'Dashboard', 'go-home', 'Main', True),
    ('calendar', 'Calendar', 'x-office-calendar', 'Main', True),
    ('apps', 'Apps', 'view-app-grid', 'Main', True),
    ('folder', 'Folders', 'folder', 'Main', True),
    ('notes', 'Notes', 'accessories-text-editor', 'Main', True),
    ('timer', 'Pomodoro & timer', 'chronometer', 'Main', False),
    ('shelf', 'Shelf & drop', 'folder-open', 'Main', False),
    ('network', 'Wi-Fi & Bluetooth', 'network-wireless', 'Main', True),
    ('music', 'Music & lyrics', 'audio-x-generic', 'Main', True),
    ('notifications', 'Notifications', 'preferences-system-notifications', 'Main', True),
    ('faith', 'Faith', 'emblem-favorite', 'Faith', False),
    ('system', 'System', 'computer', 'Information', False),
    ('weather', 'Weather', 'weather-few-clouds', 'Information', True),      # 1.2.10: on again
    ('world', 'World clock', 'preferences-system-time', 'Information', False),
    ('currency', 'Currency', 'accessories-calculator', 'Information', False),
    ('progress', 'Day progress', 'view-calendar-day', 'Information', False),
    ('translate', 'Translation', 'preferences-desktop-locale', 'AI & code', False),
    ('ai', 'AI chat', 'dialog-messages', 'AI & code', False),
    ('aiusage', 'AI usage', 'utilities-system-monitor', 'AI & code', False),
    ('claudecode', 'Claude Code', 'utilities-terminal', 'AI & code', False),
    ('github', 'GitHub', 'vcs-pull-request', 'AI & code', False),
    ('bookmarks', 'Bookmarks', 'bookmarks', 'More', False),
    ('health', 'Health', 'emblem-favorite', 'More', False),
    ('phone', 'Receive from a phone', 'phone', 'More', False),
    ('edukasaun', 'Edukasaun', 'applications-education', 'More', False),
    ('todo', 'To-do', 'view-task', 'More', False),
    ('teleprompter', 'Teleprompter', 'x-office-presentation', 'More', False),
    ('radio', 'Radio', 'radio', 'More', False),
    ('buddy', 'Buddy', 'face-smile', 'More', False),
    ('screentime', 'Screen time', 'preferences-desktop-screensaver', 'More', False),
    ('away', 'When the PC is left', 'system-suspend', 'More', False),
    ('grab', 'Text from the screen', 'edit-select-text', 'More', False),
    ('control', 'Control', 'preferences-system', 'Main', True),
)
GROUPS = ('Main', 'Faith', 'Information', 'AI & code', 'More')
# Tabs that open Eduka-Settings instead of a page of their own (1.2.7).
# 1.2.10: the Settings tab is gone; the gear of Eduka-Norra opens its settings.
ACTION_TABS = {'control': 'overview'}
MODULE_NAMES = {k: n for k, n, *_r in MODULES}
SLOTS = (('clock', 'The time'), ('date', 'The date'), ('weather', 'The weather'),
         ('event', 'The next event'), ('task', 'The next to-do'), ('temperature', 'The processor temperature'),
         ('cpu', 'The processor'), ('memory', 'The memory'), ('disk', 'The disk'), ('wifi', 'The Wi-Fi'),
         ('progress', 'The day progress'), ('world', 'The first world clock'), ('screentime', 'Screen time today'),
         ('none', 'Nothing'))
STYLES = (('theme', 'The theme of Eduka-Desktop'), ('black', 'Black, like the notch of a phone'),
          ('color', 'An own color'), ('glass', 'Dark glass'), ('frosted', 'Frosted glass'),
          ('liquid', 'Liquid glass'))
POSITIONS = (('attached', 'Attached to the top edge'), ('floating', 'Floating a little below the edge'))
SIZES = (('small', 'Small'), ('normal', 'Normal'), ('large', 'Large'))
OPEN_ON = (('hover', 'When the pointer rests on it'), ('click', 'Only with a click or Super+Alt+N'))
AUTOHIDE = (('never', 'Never'), ('always', 'Always (a thin handle stays)'),
            ('programs', 'While the programs below are in front'))
# 1.2.2: behind the programs by default; the top edge brings it forward.
LAYERS = (('behind', 'Behind the programs (the top edge brings it forward)'),
          ('front', 'Always in front of the programs'))
AWAY_ACTIONS = (('lock', 'Lock the screen'), ('suspend', 'Sleep'), ('hibernate', 'Hibernate'), ('shutdown', 'Shut down'))
TOGGLES = (('wifi', 'Wi-Fi'), ('bluetooth', 'Bluetooth'), ('awake', 'Keep awake'), ('dark', 'Dark theme'),
           ('mic', 'Microphone off'), ('dnd', 'Do Not Disturb'), ('night', 'Night light'), ('lock', 'Lock'))
BUDDIES = (('cat', 'Cat'), ('dog', 'Dog'), ('owl', 'Owl'))
BUDDY_COLORS = (('orange', 'Orange'), ('grey', 'Grey'), ('black', 'Black'), ('white', 'White'), ('brown', 'Brown'))
# 1.2.8: the person chooses the AI. Without a key, Claude, ChatGPT, Gemini,
# DeepSeek and Grok open their own chat page in the web browser; Microsoft
# Copilot has no key for programs and always opens copilot.microsoft.com.
PROVIDERS = (('claude', 'Claude (Anthropic, internet)'), ('openai', 'ChatGPT (OpenAI, internet)'),
             ('gemini', 'Gemini (Google, internet)'), ('copilot', 'Microsoft Copilot (in the web browser)'),
             ('deepseek', 'DeepSeek (internet)'), ('grok', 'Grok (xAI, internet)'),
             ('compatible', 'A server that speaks the OpenAI API'),
             ('ollama', 'Ollama (on this computer or a school server)'))
SCALES = {'small': 0.86, 'normal': 1.0, 'large': 1.18}
# 1.2.7: notifications in the color of the program or site they come from
# (the words are looked for in the program, its icon, the title and the
# text; a browser names the site, e.g. web.whatsapp.com).
SOURCE_COLORS = (('whatsapp', '#25D366'), ('gmail', '#EA4335'), ('mail.google', '#EA4335'),
                 ('telegram', '#0088CC'), ('slack', '#4A154B'), ('discord', '#5865F2'), ('signal', '#3A76F0'),
                 ('outlook', '#0078D4'), ('office.com', '#0078D4'), ('live.com', '#0078D4'),
                 ('claude code', '#d97757'), ('github', '#24292f'), ('calendar', '#f08c2e'), ('agenda', '#f08c2e'),
                 ('kalender', '#f08c2e'))
NEUTRAL_COLOR = '#9aa5b1'                  # the system and Eduka themselves


def source_color(*texts):
    blob = ' '.join(str(t or '') for t in texts).casefold()
    return next((c for word, c in SOURCE_COLORS if word in blob), NEUTRAL_COLOR)

# The options of Eduka-Norra: key → (default, kind, extra). Eduka-Settings
# builds its pages from this list; notch_config() checks every value.
OPTIONS = {
    'enabled': (None, 'bool', None), 'style': ('theme', 'choice', STYLES), 'color': ('#1f2937', 'color', None),
    'position': ('attached', 'choice', POSITIONS), 'size': ('normal', 'choice', SIZES),
    'open_on': ('hover', 'choice', OPEN_ON), 'autohide': ('never', 'choice', AUTOHIDE),
    'layer': ('behind', 'choice', LAYERS), 'opacity': (100, 'int', (30, 100)),
    'flag': (True, 'bool', None), 'ip': (False, 'bool', None), 'greetings': (True, 'bool', None),
    'holidays': (True, 'bool', None),
    # 1.2.10: the education news of the day (eduka_edu_facts), once a day.
    'edu_news': (True, 'bool', None),
    'holiday_country': ('', 'text', None),
    'autohide_programs': ('vlc, libreoffice-impress', 'text', None), 'hide_fullscreen': (True, 'bool', None),
    'animations': (True, 'bool', None),
    'left': ('clock', 'choice', SLOTS), 'right': ('date', 'choice', SLOTS), 'show_music': (True, 'bool', None),
    # 1.2.3: 'song_under' (its old name is kept for saved settings) runs the
    # song inside the pill; 'ticker' runs the news of the day when nothing plays.
    'song_under': (True, 'bool', None), 'lyrics_closed': (False, 'bool', None), 'show_timer': (True, 'bool', None),
    'ticker': (True, 'bool', None),
    'notifications': (True, 'bool', None), 'notify_seconds': (5, 'int', (3, 15)), 'notify_stack': (3, 'int', (1, 3)),
    'hud': (True, 'bool', None),
    'modules': ([k for k, _n, _i, _g, on in MODULES if on], 'modules', None),
    'lyrics': (False, 'bool', None), 'visualizer': (True, 'bool', None), 'art_glow': (True, 'bool', None),
    'lyrics_server': ('', 'text', None),
    'radio_country': ('TL', 'text', None),
    'calendars': ('', 'lines', None), 'event_remind': (10, 'int', (0, 120)),
    'todo_remind': (True, 'bool', None), 'todo_autotick': (False, 'bool', None),
    'timer_minutes': (10, 'int', (1, 180)), 'pomodoro_work': (25, 'int', (5, 90)), 'pomodoro_break': (5, 'int', (1, 30)),
    'chime': (True, 'bool', None),
    'water_every': (0, 'int', (0, 240)), 'water_goal': (8, 'int', (1, 20)), 'break_every': (0, 'int', (0, 240)),
    'eyes': (False, 'bool', None),
    'places': ([list(p) for p in nd.DEFAULT_PLACES], 'places', None), 'hourly_chime': (False, 'bool', None),
    # 1.2.10: the times of other places on the Dashboard (+ and −), Dili at first
    'dash_places': ([['Dili', 'Asia/Dili']], 'zones', None),
    'currency_from': ('USD', 'choice', nd.CURRENCIES), 'currency_to': ('IDR', 'choice', nd.CURRENCIES),
    'currency_auto': (False, 'bool', None),
    'prompter_speed': (4, 'int', (1, 10)), 'prompter_size': (26, 'int', (14, 56)),
    'away_minutes': (0, 'int', (0, 240)), 'away_action': ('lock', 'choice', AWAY_ACTIONS),
    'shutdown_time': ('', 'time', None), 'shutdown_action': ('shutdown', 'choice', AWAY_ACTIONS),
    'ai_provider': ('claude', 'choice', PROVIDERS), 'ai_model': ('claude-opus-5-5', 'text', None),
    # 1.2.7: more AI services (their keys are kept like the Claude key).
    'openai_model': ('gpt-4o-mini', 'text', None), 'gemini_model': ('gemini-2.0-flash', 'text', None),
    'compatible_url': ('', 'text', None), 'compatible_model': ('', 'text', None),
    # 1.2.8: DeepSeek and Grok (OpenAI API), LibreTranslate of the school
    'deepseek_model': ('deepseek-chat', 'text', None), 'grok_model': ('grok-4', 'text', None),
    'libre_url': ('', 'text', None),
    'ollama_url': ('http://localhost:11434', 'text', None),
    'ollama_model': ('', 'text', None), 'translate_to': ('tet', 'text', None),
    'phone_folder': ('', 'text', None), 'weather_days': (7, 'int', (3, 7)),
    'dash_toggles': ([k for k, _t in TOGGLES], 'list', TOGGLES), 'system_summary': (0, 'int', (0, 240)),
    'snap': (False, 'bool', None),
    'buddy': (False, 'bool', None), 'buddy_kind': ('cat', 'choice', BUDDIES), 'buddy_color': ('orange', 'choice', BUDDY_COLORS),
    'buddy_size': ('normal', 'choice', SIZES), 'buddy_sleep': (2, 'int', (1, 30)),
    # 1.2.7 (Eduka-Norra)
    'modules_version': (1210, 'int', (0, 99999)),
    'panel_network': (False, 'bool', None),        # Wi-Fi and Bluetooth also in Eduka-Panel
    'notify_colors': (True, 'bool', None),         # notifications in the color of their program
    'calendar_desktop': (False, 'bool', None),     # reminders also as desktop notifications
    'holiday_remind': (True, 'bool', None),        # a day before a holiday or holy day
    'lyrics_netease': (True, 'bool', None),        # NetEase Cloud Music when the others have nothing
    'bedtime': ('', 'time', None),
    'github_remind': (True, 'bool', None), 'claude_notify': (True, 'bool', None),
    'religions': ([], 'religions', None),
    'prayer_method': ('kemenag', 'prayer', None), 'asr_school': ('shafii', 'choice', (('shafii', 'Shafi\'i, Maliki, Hanbali'), ('hanafi', 'Hanafi'))),
    'hijri_adjust': (0, 'int', (-2, 2)),
    'faith_remind': (True, 'bool', None), 'faith_remind_minutes': (10, 'int', (0, 60)),
    'faith_sound': (True, 'bool', None),
    'faith_service': ('', 'time', None),           # Sunday Mass or service
    'faith_custom': ('', 'lines', None),           # days of one's own: "MM-DD Name" or "YYYY-MM-DD Name"
    'faith_ical': ('', 'text', None),              # an iCalendar file or link of one's community
    'faith_online': (True, 'bool', None),          # verses in the language of the desktop from open services
    'faith_audio': ('', 'text', None),             # a sound file for the call to prayer (one's own)
}


def notch_config(raw=None, light=False):
    """The settings of Eduka-Norra, every value checked; `raw` is
    panel.json's "notch". 1.2.1: off until it is switched on (on every
    computer; `light` is kept for the callers)."""
    raw = raw if isinstance(raw, dict) else {}
    cfg = {}
    for key, (default, kind, extra) in OPTIONS.items():
        value = raw.get(key, default)
        if kind == 'bool':
            value = False if value is None and key == 'enabled' else bool(value)
        elif kind == 'choice':
            value = value if value in dict(extra) else default
        elif kind == 'int':
            try:
                value = max(extra[0], min(extra[1], int(value)))
            except (TypeError, ValueError):
                value = default
        elif kind in ('text', 'password', 'lines'):
            value = str(value if value is not None else '')[:4000]
        elif kind == 'color':
            value = value if isinstance(value, str) and QColor(value).isValid() else default
        elif kind == 'time':
            value = value if isinstance(value, str) and (value == '' or (len(value) == 5 and value[2] == ':')) else ''
        elif kind == 'modules':
            value = [k for k, *_r in MODULES if k in (value if isinstance(value, (list, tuple)) else default)]
        elif kind == 'list':
            value = [k for k, _t in extra if k in (value if isinstance(value, (list, tuple)) else default)]
        elif kind == 'places':
            value = nd.clean_places(value)
        elif kind == 'zones':
            value = nd.clean_places(value, fallback=False, most=3)
        elif kind == 'religions':
            try:
                import eduka_religion
                known = eduka_religion.IDS
            except Exception:
                known = ()
            value = [k for k in known if k in (value if isinstance(value, (list, tuple)) else [])]
        elif kind == 'prayer':
            try:
                import eduka_religion
                value = value if value in dict(eduka_religion.PRAYER_METHODS) else default
            except Exception:
                value = default
        cfg[key] = value
    # 1.2.8: too many tabs were on. A choice saved before 1.2.8 gets the
    # important tabs once (the others are switched on again when needed), and
    # the internet address beside the flag is off once.
    version = int(raw.get('modules_version', 0) or 0)
    if isinstance(raw.get('modules'), list) and version < 128:
        cfg['modules'] = [k for k, *_r, on in MODULES if on]
        cfg['ip'] = False
    elif isinstance(raw.get('modules'), list) and version < 1210:
        # 1.2.10: the Weather tab is on again (off by default in 1.2.8).
        cfg['modules'] = [k for k, *_r in MODULES if k in cfg['modules'] or k == 'weather']
    cfg['modules_version'] = OPTIONS['modules_version'][0]     # saved as done
    # A chosen religion shows its tab (Eduka-Settings → Eduka-Norra → Religion).
    if cfg['religions'] and 'faith' not in cfg['modules'] and not raw.get('faith_hidden'):
        cfg['modules'] = [k for k, *_r in MODULES if k in cfg['modules'] or k == 'faith']
    # The settings of the first Eduka-Norra (before its modules) still count.
    if 'tabs' in raw and 'modules' not in raw and isinstance(raw['tabs'], list):
        old = {'home': ['music', 'dashboard']}
        cfg['modules'] = [k for k, *_r in MODULES if any(k == t or k in old.get(t, []) for t in raw['tabs'])] or cfg['modules']
    return cfg


def qcolor(value):
    """QColor of '#rrggbb' or 'rgba(r,g,b,a)' (the theme colors of
    Eduka-Panel use both; QColor alone does not read rgba())."""
    if isinstance(value, QColor):
        return QColor(value)
    m = re.match(r'rgba?\((\d+),(\d+),(\d+)(?:,(\d+))?\)', str(value).replace(' ', ''))
    if m:
        r, g, b, a = m.groups()
        return QColor(int(r), int(g), int(b), int(a) if a is not None else 255)
    c = QColor(str(value))
    return c if c.isValid() else QColor('#808080')


def clock_text(seconds):
    s = max(0, int(round(seconds)))
    h, rest = divmod(s, 3600)
    m, s = divmod(rest, 60)
    return f'{h}:{m:02d}:{s:02d}' if h else f'{m:02d}:{s:02d}'


def _child_env():
    try:
        from eduka_common import child_env
        return child_env()
    except Exception:
        return None


def run_detached(cmd):
    if cmd and shutil.which(cmd[0]):
        try:
            subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
                             env=_child_env())
            return True
        except OSError:
            return False
    return False


def open_path(path):
    """1.2.8: a folder, file or link opens with the program chosen for it
    (eduka_common.open_target). xdg-open alone opened nothing on LXQt without
    qtxdg-tools, so a click in Folders only closed Eduka-Norra."""
    try:
        from eduka_common import open_target
        return open_target(path)
    except Exception:
        return run_detached(['xdg-open', path]) or run_detached(['gio', 'open', path])


# ---------------------------------------------------------------- timer
class ClassTimer(QObject):
    """One timer at a time: a class timer, Pomodoro or a stopwatch."""
    changed = pyqtSignal()
    finished = pyqtSignal(str, str)         # title, text

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mode = 'timer'; self.running = False; self.total = 10 * 60
        self.phase = 'work'; self.rounds = 0; self.work, self.rest = 25 * 60, 5 * 60
        self._left = self.total; self._elapsed = 0.0; self._since = None
        self.tick = QTimer(self); self.tick.setInterval(500); self.tick.timeout.connect(self._tick)

    def active(self):
        return self.running or (self.mode != 'stopwatch' and self._left < self.total) or \
            (self.mode == 'stopwatch' and self._elapsed > 0)

    def seconds(self):
        now = time.monotonic()
        if self.mode == 'stopwatch':
            return self._elapsed + ((now - self._since) if self.running and self._since else 0)
        return max(0.0, self._left - ((now - self._since) if self.running and self._since else 0))

    def fraction(self):
        if self.mode == 'stopwatch':
            return (self.seconds() % 60) / 60
        return 1 - self.seconds() / max(1, self.total)

    def text(self):
        return clock_text(self.seconds())

    def set_mode(self, mode):
        if mode == self.mode:
            return
        self.reset(); self.mode = mode
        if mode == 'pomodoro':
            self.phase = 'work'; self.total = self._left = self.work
        self.changed.emit()

    def set_minutes(self, minutes):
        self.reset(); self.mode = 'timer'; self.total = self._left = max(1, min(180, int(minutes))) * 60
        self.changed.emit()

    def set_pomodoro(self, work, rest):
        self.work, self.rest = max(5, int(work)) * 60, max(1, int(rest)) * 60
        if self.mode == 'pomodoro' and not self.running:
            self.total = self._left = self.work if self.phase == 'work' else self.rest

    def add_minute(self):
        if self.mode == 'timer':
            left = self.seconds() + 60
            self.total = max(self.total, left); self._left = left
            if self.running:
                self._since = time.monotonic()
            self.changed.emit()

    def start(self):
        if self.running:
            return
        if self.mode != 'stopwatch' and self.seconds() <= 0:
            self._left = self.total
        self.running = True; self._since = time.monotonic(); self.tick.start(); self.changed.emit()

    def pause(self):
        if not self.running:
            return
        if self.mode == 'stopwatch':
            self._elapsed = self.seconds()
        else:
            self._left = self.seconds()
        self.running = False; self._since = None; self.tick.stop(); self.changed.emit()

    def toggle(self):
        self.pause() if self.running else self.start()

    def reset(self):
        self.running = False; self._since = None; self.tick.stop(); self._elapsed = 0.0; self.rounds = 0
        if self.mode == 'pomodoro':
            self.phase = 'work'; self.total = self.work
        self._left = self.total
        self.changed.emit()

    def _tick(self):
        if self.mode != 'stopwatch' and self.seconds() <= 0:
            self.running = False; self._since = None; self.tick.stop(); self._left = 0
            if self.mode == 'pomodoro':
                if self.phase == 'work':
                    self.rounds += 1; self.phase = 'break'; self.total = self._left = self.rest
                    self.finished.emit(_('Time for a break'), _('{n} minutes of rest. Pomodoro starts the break by itself.')
                                       .replace('{n}', str(self.rest // 60)))
                else:
                    self.phase = 'work'; self.total = self._left = self.work
                    self.finished.emit(_('Back to work'), _('The break is over.'))
                self.start()
            else:
                self.finished.emit(_('Time is up'), _('The class timer of {n} minutes has ended.')
                                   .replace('{n}', str(max(1, self.total // 60))))
        self.changed.emit()


# ---------------------------------------------------------------- threads and music
class Worker(QThread):
    """Runs one function off the GUI thread; `done` carries its result."""
    done = pyqtSignal(object)

    def __init__(self, fn, parent=None):
        super().__init__(parent); self.fn = fn

    def run(self):
        try:
            self.done.emit(self.fn())
        except Exception as e:                       # noqa: BLE001 - the caller shows it
            self.done.emit(e)


def run_in_thread(owner, fn, then):
    """fn() in a thread, then(result) back on the GUI thread."""
    w = Worker(fn, owner)
    w.done.connect(then)
    holders = owner.__dict__.setdefault('_workers', set())
    holders.add(w)
    w.finished.connect(lambda: (holders.discard(w), w.deleteLater()))
    w.start()
    return w


class MediaWatch(QObject):
    """Music players (MPRIS), heard through D-Bus signals (no polling).
    1.2.2: every player that speaks MPRIS, read with one call each
    (eduka_mpris); a jump in the song (Seeked) and, while lyrics show, a
    look at the position every few seconds keep the lyrics on time; the
    player the controls act on can be chosen.

    1.2.10 (the lyrics stopped, came late or went away): a player that is
    still on the bus but did not answer in time (a busy browser) is kept
    and read again soon (before, it was dropped until its next signal,
    often the next song); a 0 in the middle of a song is never believed
    (players that do not say where they are answer 0: the fourth 0 sent
    the lyrics back to the start); the position is read through Qt's
    D-Bus (no program is started every two seconds, the moment is exact)
    and from the player whose lyrics show."""
    changed = pyqtSignal(object)
    position_changed = pyqtSignal()
    # 1.2.3 (as LyricsMPRIS-Rust): after a song starts or plays on, the
    # position is read again a few times (a browser buffers first), then
    # every two seconds while lyrics show (the notch sets `precise`).
    PROBES = (50, 150, 300, 500, 800, 1200, 2000)
    MISSES = 12               # 1.2.10: reads a busy player may miss before it counts as gone

    def __init__(self, fetch=None, parent=None):
        super().__init__(parent)
        self.fetch = fetch or _read_players; self.players = []; self.busy = False; self.again = False
        self.chosen = ''; self._pos_busy = False; self._pos_since = 0.0; self.precise = False; self._probes = []
        self._gone = set(); self._seeked_at = 0.0
        self.debounce = QTimer(self); self.debounce.setSingleShot(True); self.debounce.timeout.connect(self.refresh)
        self.probe_timer = QTimer(self); self.probe_timer.setSingleShot(True); self.probe_timer.timeout.connect(self._probe)
        self.retry = QTimer(self); self.retry.setSingleShot(True); self.retry.timeout.connect(self.refresh)
        try:
            from PyQt5.QtDBus import QDBusConnection
            bus = QDBusConnection.sessionBus()
            if bus.isConnected():
                # 1.2.10: one slot for the three signals, told apart by their
                # names: with a slot each, PyQt5 gave NameOwnerChanged (every
                # program that uses D-Bus, dbus-send of this class too) to the
                # slot of PropertiesChanged, and the players were read again
                # and again, four times a second (a 0 of a player was then
                # always believed: the lyrics stood still).
                bus.connect('', '/org/mpris/MediaPlayer2', 'org.freedesktop.DBus.Properties', 'PropertiesChanged',
                            self._bus_signal)
                bus.connect('', '/org/mpris/MediaPlayer2', 'org.mpris.MediaPlayer2.Player', 'Seeked', self._bus_signal)
                bus.connect('org.freedesktop.DBus', '/org/freedesktop/DBus', 'org.freedesktop.DBus',
                            'NameOwnerChanged', self._bus_signal)
        except Exception:
            pass
        QTimer.singleShot(1500, self.refresh)

    @_dbus_slot
    def _bus_signal(self, msg):
        try:
            member, args = msg.member(), msg.arguments()
        except Exception:
            return
        if member == 'PropertiesChanged':
            if args and str(args[0]).startswith('org.mpris.MediaPlayer2'):
                self.debounce.start(250)
        elif member == 'Seeked':
            self._seeked_at = time.monotonic()        # a jump: a 0 now is the start
            self.sync_position()
        elif member == 'NameOwnerChanged':
            self._name_changed(args)

    def _name_changed(self, args):
        try:
            name = str(args[0])
            owner = str(args[2]) if len(args) > 2 else ''
        except Exception:
            name, owner = '', ''
        if name.startswith('org.mpris.MediaPlayer2.'):
            if owner:
                self._gone.discard(name)
            else:
                self._gone.add(name)              # the player quit: not kept
            try:
                import eduka_mpris
                eduka_mpris.forget(name)
            except Exception:
                pass
            self.debounce.start(400)

    def refresh(self):
        if self.busy:
            self.again = True; return
        self.busy = True
        run_in_thread(self, self.fetch, self._ready)

    def _ready(self, found):
        self.busy = False
        listed = None
        if isinstance(found, tuple) and len(found) == 2:
            found, listed = found                 # 1.2.10: (players, names on the bus)
        new = list(found) if isinstance(found, list) else []
        old = {p['name']: p for p in self.players}
        start = False
        for p in new:
            o = old.get(p['name'])
            same = o is not None and (o.get('trackid'), o.get('title'), o.get('artist')) == \
                (p.get('trackid'), p.get('title'), p.get('artist'))
            if same:
                est = self.estimate(o, p['position_at'])
                if not p.get('position_known', True):
                    # No Position from this player: the time is counted here.
                    p['position'] = est
                elif self._stray_zero(o, p['position'], est):
                    p['position'] = est
            if p.get('status') == 'Playing' and (not same or o.get('status') != 'Playing'):
                start = True                      # a new song, or it plays on
        # 1.2.10: a player still on the bus that did not answer in time is
        # kept as it was (its time goes on) and read again soon.
        answered = {p['name'] for p in new}
        kept = []
        for name, o in old.items():
            if name in answered or name in self._gone or (listed is not None and name not in listed) \
                    or o.get('misses', 0) >= self.MISSES:
                continue
            q = dict(o); q['misses'] = o.get('misses', 0) + 1
            q['position'] = self.estimate(o); q['position_at'] = time.monotonic()
            kept.append(q)
        if kept:
            rank = {p['name']: i for i, p in enumerate(self.players)}
            new = sorted(new + kept, key=lambda p: rank.get(p['name'], len(rank)))
            self.retry.start(2000)
        self._gone.intersection_update(listed or ())
        self.players = new
        self.changed.emit(self.players)
        if start and self.precise:
            self._probes = list(self.PROBES); self._next_probe(0)
        if self.again:
            self.again = False; QTimer.singleShot(0, self.refresh)

    @staticmethod
    def estimate(p, at=None):
        """Where the song of player `p` is at time.monotonic() `at` (now)."""
        at = time.monotonic() if at is None else at
        pos = float(p.get('position', 0) or 0)
        if p.get('status') == 'Playing':
            pos += (at - float(p.get('position_at', at))) * float(p.get('rate') or 1.0)
        length = float(p.get('length') or 0)
        return max(0.0, min(pos, length) if length > 0 else pos)

    def _stray_zero(self, old, pos, est):
        """A 0 for a song that already plays (some players answer 0 while
        they buffer or are asked too early, some always) is not believed.
        1.2.10: never, but at the end of the song (it starts again) and
        right after a jump (Seeked); before, a 0 within the first second was
        believed again and again and the fourth 0 always: with players that
        do not say where they are, the lyrics stood still or went back to
        the start. A song that really starts again shows at the next look."""
        if pos >= 0.5:
            return False
        length = float(old.get('length') or 0)
        if length > 0 and est >= length - 3.0:
            return False
        return time.monotonic() - self._seeked_at > 3.0

    def _next_probe(self, elapsed):
        if not self._probes:
            return
        at = self._probes.pop(0)
        self.probe_timer.start(max(10, at - elapsed))
        self._probe_at = at

    def _probe(self):
        self.sync_position()
        self._next_probe(getattr(self, '_probe_at', 0))

    def sync_position(self):
        """Read the position of the player again (beside the window); 1.2.3:
        with the moment the player read it. 1.2.10: of the player whose
        lyrics show (the playing one; before, the chosen one, which may be
        paused), through Qt's D-Bus (dbus-send when it is missing)."""
        p = self.playing() or self.current()
        if p is None or not p.get('position_known', True):
            return
        if self._pos_busy and time.monotonic() - self._pos_since < 3.0:
            return
        self._pos_busy = True; self._pos_since = time.monotonic()
        name = p['name']
        if self._ask_position(name):
            return

        def work():
            import eduka_mpris
            return eduka_mpris.position_sample(name)
        run_in_thread(self, work, lambda got: self._position_read(name, got))

    def _ask_position(self, name):
        """Ask for the Position without waiting (QtDBus); False without it."""
        try:
            from PyQt5.QtDBus import QDBusConnection, QDBusMessage, QDBusPendingCallWatcher, QDBusPendingReply
            bus = QDBusConnection.sessionBus()
            if not bus.isConnected():
                return False
            msg = QDBusMessage.createMethodCall(name, '/org/mpris/MediaPlayer2', 'org.freedesktop.DBus.Properties', 'Get')
            msg.setArguments(['org.mpris.MediaPlayer2.Player', 'Position'])
            t0 = time.monotonic()
            watcher = QDBusPendingCallWatcher(bus.asyncCall(msg, 800), self)
        except Exception:
            return False

        def finished(w):
            t1 = time.monotonic()
            try:
                import eduka_mpris
                sampled = eduka_mpris.sampled_at(t0, t1)     # when the player read it
            except Exception:
                sampled = (t0 + t1) / 2
            got = None
            try:
                reply = QDBusPendingReply(w)
                if reply.isValid() and not reply.isError():
                    value = reply.argumentAt(0)
                    value = value.variant() if hasattr(value, 'variant') else value
                    got = (max(0.0, float(value) / 1e6), sampled)
            except Exception:
                got = None
            w.deleteLater()
            self._position_read(name, got)
        watcher.finished.connect(finished)
        return True

    def _position_read(self, name, got):
        self._pos_busy = False
        if not isinstance(got, tuple) or len(got) != 2:
            return
        pos, sampled = got
        for q in self.players:
            if q['name'] == name and not self._stray_zero(q, pos, self.estimate(q, sampled)):
                q['position'] = float(pos); q['position_at'] = float(sampled)
        self.position_changed.emit()

    def playing(self):
        chosen = next((p for p in self.players if p['name'] == self.chosen), None)
        if chosen is not None and chosen.get('status') == 'Playing':
            return chosen
        return next((p for p in self.players if p.get('status') == 'Playing'), None)

    def current(self):
        chosen = next((p for p in self.players if p['name'] == self.chosen), None)
        return chosen or self.playing() or next((p for p in self.players if p.get('status') == 'Paused'), None) \
            or (self.players[0] if self.players else None)

    def choose(self, name):
        self.chosen = str(name or '')
        self.changed.emit(self.players)

    def send(self, player, method):
        if player:
            try:
                import eduka_mpris
                eduka_mpris.command(player['name'], method)
            except Exception:
                run_detached(['dbus-send', '--session', '--type=method_call', f"--dest={player['name']}",
                              '/org/mpris/MediaPlayer2', f'org.mpris.MediaPlayer2.Player.{method}'])
            self.debounce.start(350)


def _read_players():
    """(players, names on the bus) for MediaWatch (1.2.10)."""
    try:
        import eduka_mpris
        return eduka_mpris.scan()
    except Exception:
        return [], None


def players_with_art(fetch):
    """Kept for older callers: eduka_mpris reads album art, length and
    position with the rest (1.2.2)."""
    return _read_players


# ---------------------------------------------------------------- the notch
class _TabStrip(QScrollArea):
    """The row of module tabs; the wheel scrolls it sideways (no scroll bar)."""

    def wheelEvent(self, e):
        bar = self.horizontalScrollBar()
        delta = e.angleDelta().y() or e.angleDelta().x()
        bar.setValue(bar.value() - delta // 2)
        e.accept()


class NotchWindow(QWidget):
    """The pill and, open, the modules (one window that grows and shrinks)."""
    settings_requested = pyqtSignal(str)

    def __init__(self, panel=None, helpers=None):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.NoDropShadowWindowHint)
        self._forward = True          # in front of the programs (1.2.2: only while needed)
        self.setObjectName('edukaNotch'); self.setWindowTitle('Eduka-Norra')
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.setAttribute(Qt.WA_X11NetWmWindowTypeUtility, True)
        self.setAcceptDrops(True); self.setMouseTracking(True)
        self.panel = panel; self.helpers = helpers or {}
        self.cfg = notch_config({}); self.colors = {}; self.composited = False
        self.status = {}; self.covered = False; self.is_open = False; self.pinned = False
        self.tucked = False; self.autohidden = False; self.active_class = ''; self._grow = False
        self.peeks = []; self.glow = 0.0
        self._anim_from = self._anim_to = QRect()
        self.todos = nd.read_todos()
        self.timer = ClassTimer(self)
        self.timer.changed.connect(self._timer_changed); self.timer.finished.connect(self._timer_finished)
        self.media = MediaWatch(None, self)
        self.media.changed.connect(self._media_changed)
        self.media.position_changed.connect(self._position_synced)
        self.lyrics = {'key': '', 'lines': [], 'plain': '', 'busy': False, 'offset': 0.0, 'source': '',
                       'song': ('', ''), 'pending': None}
        # 1.2.2: while lyrics show, the position is read again every few
        # seconds (players report it only when asked; the lyrics drifted).
        # 1.2.3: every two seconds, and a timer for the moment the next line
        # starts (the music page looked once a second: up to a second late).
        self.lyric_sync = QTimer(self); self.lyric_sync.setInterval(2000); self.lyric_sync.timeout.connect(self._lyric_sync)
        self.lyric_line = QTimer(self); self.lyric_line.setSingleShot(True); self.lyric_line.timeout.connect(self._lyric_line_due)
        # 1.2.10: to the millisecond (a coarse timer may wake 5 % late: a
        # line four seconds away came up to 0.2 s late).
        self.lyric_line.setTimerType(Qt.PreciseTimer)
        self.wave = 0
        self.wave_timer = QTimer(self); self.wave_timer.setInterval(140); self.wave_timer.timeout.connect(self._wave)
        # 1.2.3: the running text inside the closed pill (the song, the line
        # of the lyrics or the news of the day), 25 frames a second.
        self._mq = {'item': None, 'old': None, 'x': 0.0, 'since': 0.0, 'rounds': 0, 'switch': 1.0,
                    'round': set(), 'last': 0.0, 'shown': {}, 'box': 0.0}
        self.marquee_timer = QTimer(self); self.marquee_timer.setInterval(40)
        self.marquee_timer.timeout.connect(self._marquee_tick)
        self.clock = QTimer(self); self.clock.timeout.connect(self._clock); self.clock.start(15000)
        self.open_delay = QTimer(self); self.open_delay.setSingleShot(True); self.open_delay.timeout.connect(self.open)
        self.close_delay = QTimer(self); self.close_delay.setSingleShot(True); self.close_delay.timeout.connect(self._maybe_close)
        self.hide_delay = QTimer(self); self.hide_delay.setSingleShot(True); self.hide_delay.timeout.connect(self._autohide_again)
        self.peek_timer = QTimer(self); self.peek_timer.setInterval(250); self.peek_timer.timeout.connect(self._peeks_tick)
        # 1.2.2: behind the programs, the top edge is watched for the pointer
        # (the window in front gets the pointer, not the notch).
        self.edge_timer = QTimer(self); self.edge_timer.setInterval(160); self.edge_timer.timeout.connect(self._edge_poll)
        self._edge_hits = 0
        self.back_delay = QTimer(self); self.back_delay.setSingleShot(True); self.back_delay.timeout.connect(self.go_back)
        self.anim = QVariantAnimation(self); self.anim.setDuration(190); self.anim.setEasingCurve(QEasingCurve.OutCubic)
        self.anim.valueChanged.connect(self._animate); self.anim.finished.connect(self._animated)
        self.glow_anim = QVariantAnimation(self); self.glow_anim.setDuration(1400); self.glow_anim.setStartValue(1.0)
        self.glow_anim.setEndValue(0.0)
        self.glow_anim.valueChanged.connect(lambda v: (setattr(self, 'glow', float(v)), self.update()))
        self.second = QTimer(self); self.second.setInterval(1000); self.second.timeout.connect(self._second)
        self.services = QTimer(self); self.services.setInterval(30000); self.services.timeout.connect(self._services)
        self._service_state = {'away_warned': False, 'chimed': '', 'water': time.time(), 'break': time.time(),
                               'eyes': time.time(), 'summary': time.time(), 'shutdown_done': '', 'rates': 0.0,
                               'ics': 0.0, 'screen': time.time(), 'started': time.time()}
        self.events = []; self._ics_busy = False
        # 1.2.2: the country (flag, holidays) and the greetings of the day.
        self.place_info = None; self._place_busy = False; self._place_time = 0.0; self._flag_pix = None
        self.holiday_days = {}; self.holiday_cc = ''
        # 1.2.3: the warning for this place (from Eduka-Panel) and the
        # addresses of this computer (beside the flag in the open notch).
        self.alert = None; self.alert_text = ''; self.alert_t = 0.0
        self.alert_timer = QTimer(self); self.alert_timer.setInterval(60); self.alert_timer.timeout.connect(self._alert_tick)
        self.local_ips = []; self._ips_time = 0.0; self._ips_busy = False
        self._cpu = None; self._cpu_pct = 0.0
        self.body = None; self.pages = {}; self.tab_buttons = {}; self.stack = None
        self.extras = {}
        self._drag_over = False
        app = QGuiApplication.instance()
        if app is not None:
            app.primaryScreenChanged.connect(lambda *_a: QTimer.singleShot(300, self.place))
            for scr in app.screens():
                scr.geometryChanged.connect(lambda *_a: QTimer.singleShot(300, self.place))
            app.screenAdded.connect(lambda scr: scr.geometryChanged.connect(lambda *_a: QTimer.singleShot(300, self.place)))

    # ------------------------------------------------------------ settings
    def apply_config(self, cfg, colors=None, composited=False):
        old = self.cfg
        self.cfg = cfg; self.colors = colors or self.colors; self.composited = bool(composited)
        self.timer.set_pomodoro(cfg['pomodoro_work'], cfg['pomodoro_break'])
        if self.timer.mode == 'timer' and not self.timer.active():
            self.timer.set_minutes(cfg['timer_minutes'])
        translucent = self.composited and not self.low_theme() and \
            (self.cfg['style'] not in ('black', 'color') or self.cfg['opacity'] < 100)
        if translucent != self.testAttribute(Qt.WA_TranslucentBackground):
            visible = self.isVisible()
            if visible:
                self.hide()
            self.setAttribute(Qt.WA_TranslucentBackground, translucent)
            if visible:
                self.show()
        if self.body is not None:
            self.body.setStyleSheet(self.qss())
            self._tint_icons()
            for key, b in self.tab_buttons.items():
                b.setVisible(self.tab_visible(key))
            if not self.tab_visible(self.current_tab()) and self.first_tab():
                self.show_tab(self.first_tab())
            for page in self.pages.values():
                if hasattr(page, 'apply_config'):
                    page.apply_config()
        if cfg['autohide'] == 'never':
            self.autohidden = False
        elif cfg['autohide'] == 'always' and not self.is_open:
            self.autohidden = True
        if (old.get('calendars'), old.get('modules')) != (cfg['calendars'], cfg['modules']):
            self._service_state['ics'] = 0.0
        self._extras()
        self._wave_state()
        self.services.start(); QTimer.singleShot(4000, self._services)
        self.place(); self.update()
        if self.cfg['layer'] == 'front':
            self.edge_timer.stop(); self.come_forward()
        else:
            QTimer.singleShot(600, self.go_back)

    def module_on(self, key):
        return key in self.cfg.get('modules', [])

    def s(self, value):
        return int(round(value * SCALES.get(self.cfg['size'], 1.0)))

    def low_theme(self):
        try:
            from eduka_common import current_theme, THEME_LOW
            return current_theme() == THEME_LOW
        except Exception:
            return False

    def animations(self):
        return bool(self.cfg.get('animations')) and not self.low_theme()

    def look(self):
        """The style in force; 'theme' follows the Eduka theme."""
        style = self.cfg['style']
        if style != 'theme':
            return style
        try:
            from eduka_common import current_theme, THEME_LIQUID, THEME_TRANSPARENT, DARK_THEMES
            theme = current_theme()
            if theme == THEME_LIQUID and self.composited:
                return 'liquid'
            if theme == THEME_TRANSPARENT:
                return 'glass'
            if theme in DARK_THEMES:
                return 'theme-dark'
        except Exception:
            pass
        return 'theme'

    def palette_colors(self):
        """(background brush, text, soft text, accent, line) of the style."""
        u = {k: qcolor(v) for k, v in (self.colors or {}).items() if k in ('accent', 'cal', 'text', 'sub')}
        accent = QColor(u.get('accent', QColor('#3b87d4')))
        style = self.look()
        clear = self.testAttribute(Qt.WA_TranslucentBackground)
        if style in ('theme', 'theme-dark'):
            bg = QColor(u.get('cal', '#fcfdff')); bg.setAlpha(255)
            text = QColor(u.get('text', '#1c2b33')); text.setAlpha(255)
            sub = QColor(u.get('sub', '#5a6b75')); sub.setAlpha(255)
            brush = QBrush(bg)
        elif style == 'color':
            bg = QColor(self.cfg['color']); light = bg.lightness() > 150
            text = QColor('#14202b' if light else '#f6f7f9'); sub = QColor('#46525e' if light else '#c8ced6')
            brush = QBrush(bg)
        elif style == 'glass':
            text = QColor('#f4f6f8'); sub = QColor('#aab4bf'); brush = QBrush(QColor(18, 22, 28, 205 if clear else 255))
        elif style == 'frosted':
            text = QColor('#16232e'); sub = QColor('#56636f'); brush = QBrush(QColor(238, 243, 249, 222 if clear else 255))
        elif style == 'liquid':
            g = QLinearGradient(0, 0, 0, max(1, self.height()))
            g.setColorAt(0.0, QColor(255, 255, 255, 205 if clear else 255))
            g.setColorAt(1.0, QColor(226, 238, 250, 180 if clear else 255))
            text = QColor('#13232f'); sub = QColor('#4f6170'); brush = QBrush(g)
        else:
            text = QColor('#f2f2f2'); sub = QColor('#a3a3ab'); brush = QBrush(QColor('#0b0b0c'))
        line = QColor(text); line.setAlpha(40)
        opacity = self.cfg.get('opacity', 100)
        if clear and opacity < 100:
            # 1.2.2: see-through as chosen (the text stays solid).
            k = max(0.3, min(1.0, opacity / 100.0))
            g = brush.gradient()
            if g is not None:
                stops = [(pos, QColor(col)) for pos, col in g.stops()]
                g2 = QLinearGradient(0, 0, 0, max(1, self.height()))
                for pos, col in stops:
                    col.setAlpha(int(col.alpha() * k)); g2.setColorAt(pos, col)
                brush = QBrush(g2)
            else:
                col = QColor(brush.color()); col.setAlpha(int(col.alpha() * k)); brush = QBrush(col)
        return brush, text, sub, accent, line

    def is_light(self):
        return self.palette_colors()[1].lightness() < 128

    def qss(self):
        _brush, text, sub, accent, _line = self.palette_colors()
        light = self.is_light()
        card = 'rgba(0,0,0,14)' if light else 'rgba(255,255,255,20)'
        line = 'rgba(0,0,0,30)' if light else 'rgba(255,255,255,34)'
        hover = 'rgba(0,0,0,26)' if light else 'rgba(255,255,255,36)'
        pressed = 'rgba(0,0,0,44)' if light else 'rgba(255,255,255,56)'
        t, sb, a = text.name(), sub.name(), accent.name()
        menu_bg = '#ffffff' if light else '#1d2126'
        brush = self.palette_colors()[0]
        g = brush.gradient()
        bg = QColor(g.stops()[0][1]) if g is not None and g.stops() else QColor(brush.color())
        solid = f'rgba({bg.red()},{bg.green()},{bg.blue()},{bg.alpha()})'
        # 1.2.2: every button, menu and list has its own hover and pressed
        # colors here. Without them the style of the system drew its own
        # (a black box over "December" in the calendar, over the arrows of
        # a spin box and in the lists of choice boxes).
        return (f'QWidget#notchBody{{background:transparent;}}'
                # 1.2.7: the scrolled grids of Apps, Folders and Edukasaun.
                'QScrollArea{background:transparent;border:0;}QWidget#notchClear{background:transparent;}'
                f'QToolButton{{color:{t};background:transparent;border:0;border-radius:9px;padding:3px 6px;}}'
                f'QToolButton:hover{{background:{hover};color:{t};}}'
                f'QToolButton:pressed,QToolButton:open{{background:{pressed};color:{t};}}'
                f'QToolButton:checked{{background:{a};color:#ffffff;}}'
                f'QToolButton:disabled{{color:{sb};}}'
                'QToolButton::menu-indicator{image:none;width:0px;}'
                f'QMenu{{background:{menu_bg};color:{t};border:1px solid {line};padding:4px;}}'
                'QMenu::item{padding:6px 18px 6px 14px;border-radius:7px;background:transparent;}'
                f'QMenu::item:selected{{background:{a};color:#ffffff;}}'
                f'QMenu::item:disabled{{color:{sb};}}'
                f'QMenu::separator{{height:1px;background:{line};margin:4px 8px;}}'
                f'QLabel{{color:{t};background:transparent;}}'
                f'QLabel#notchSub{{color:{sb};font-size:12px;}}'
                f'QLabel#notchBig{{color:{t};font-size:{self.s(40)}px;font-weight:800;}}'
                f'QLabel#notchTitle{{color:{t};font-size:14px;font-weight:800;}}'
                f'QLabel#notchAccent{{color:{a};font-weight:800;}}'
                f'QFrame#notchCard{{background:{card};border:1px solid {line};border-radius:16px;}}'
                f'QToolButton#notchTab{{color:{sb};background:transparent;border:0;border-radius:12px;padding:4px 7px;'
                f'font-weight:700;font-size:12px;}}'
                f'QToolButton#notchTab:hover{{background:{hover};color:{t};}}'
                f'QToolButton#notchTab:checked{{background:{a};color:#ffffff;}}'
                f'QToolButton#notchIcon{{background:{card};border:1px solid {line};border-radius:15px;padding:4px;color:{t};}}'
                f'QToolButton#notchIcon:hover{{background:{hover};border:1px solid {a};}}'
                f'QToolButton#notchIcon:checked{{background:{a};border:1px solid {a};color:#ffffff;}}'
                f'QToolButton#notchToggle{{background:{card};border:1px solid {line};border-radius:14px;padding:4px;'
                f'color:{t};font-weight:700;font-size:10px;}}'
                f'QToolButton#notchToggle:hover{{border:1px solid {a};}}'
                f'QToolButton#notchToggle:checked{{background:{a};border:1px solid {a};color:#ffffff;}}'
                f'QPushButton{{color:{t};background:{card};border:1px solid {line};border-radius:11px;padding:6px 12px;'
                f'font-weight:700;}}'
                f'QPushButton:hover{{background:{hover};border:1px solid {a};}}'
                f'QPushButton:pressed{{background:{pressed};border:1px solid {a};}}'
                f'QPushButton:disabled{{color:{sb};}}'
                f'QPushButton:checked,QPushButton#notchPrimary{{background:{a};color:#ffffff;border:1px solid {a};}}'
                f'QPushButton#notchPrimary:disabled{{background:{card};color:{sb};border:1px solid {line};}}'
                # 1.2.7: chips (levels, weather, religions) are smaller buttons.
                f'QPushButton#notchChip{{padding:{self.s(3)}px {self.s(10)}px;font-size:{self.s(12)}px;'
                f'border-radius:{self.s(10)}px;}}'
                f'QLineEdit,QSpinBox,QDoubleSpinBox,QPlainTextEdit,QTextEdit,QComboBox,QTimeEdit,QDateEdit{{color:{t};'
                f'background:{card};border:1px solid {line};border-radius:10px;padding:5px 8px;'
                f'selection-background-color:{a};}}'
                f'QLineEdit:focus,QSpinBox:focus,QPlainTextEdit:focus,QTextEdit:focus,QComboBox:focus{{border:1px solid {a};}}'
                f'QComboBox QAbstractItemView{{background:{menu_bg};color:{t};selection-background-color:{a};'
                f'selection-color:#ffffff;border:1px solid {line};outline:0;}}'
                'QComboBox QAbstractItemView::item{min-height:24px;padding:2px 8px;}'
                f'QComboBox QAbstractItemView::item:hover,QComboBox QAbstractItemView::item:selected{{background:{a};'
                f'color:#ffffff;}}'
                'QComboBox::drop-down{border:0;width:18px;background:transparent;}'
                f'QAbstractSpinBox::up-button,QAbstractSpinBox::down-button{{border:0;background:transparent;width:16px;}}'
                f'QAbstractSpinBox::up-button:hover,QAbstractSpinBox::down-button:hover{{background:{hover};}}'
                f'QAbstractSpinBox::up-button:pressed,QAbstractSpinBox::down-button:pressed{{background:{pressed};}}'
                f'QListWidget,QTreeWidget{{color:{t};background:transparent;border:0;outline:0;}}'
                f'QListWidget::item{{padding:4px;border-radius:8px;}}'
                f'QListWidget::item:hover{{background:{hover};}}'
                f'QListWidget::item:selected{{background:{a};color:#ffffff;}}'
                f'QTreeWidget::item:hover{{background:{hover};}}'
                f'QTreeWidget::item:selected{{background:{a};color:#ffffff;}}'
                f'QListWidget::indicator{{width:15px;height:15px;border:2px solid {sb};border-radius:5px;background:{solid};}}'
                f'QListWidget::indicator:checked{{background:{a};border:2px solid {a};}}'
                f'QProgressBar{{background:{card};border:0;border-radius:4px;max-height:8px;text-align:center;'
                f'color:transparent;}}'
                f'QProgressBar::chunk{{background:{a};border-radius:4px;}}'
                f'QSlider::groove:horizontal{{height:6px;background:{card};border-radius:3px;}}'
                f'QSlider::sub-page:horizontal{{background:{a};border-radius:3px;}}'
                f'QSlider::handle:horizontal{{background:#ffffff;border:2px solid {a};width:14px;margin:-5px 0;'
                f'border-radius:8px;}}'
                f'QCheckBox{{color:{t};}}'
                # 1.2.3: the calendar shows the background of Eduka-Norra
                # itself. A half see-through color of its own (glass themes,
                # "See-through" below 100 %) was drawn black, with dark
                # numbers on it: the whole calendar looked black.
                'QCalendarWidget,QCalendarWidget QWidget{background:transparent;}'
                f'QCalendarWidget QAbstractItemView{{background:transparent;alternate-background-color:transparent;color:{t};'
                f'selection-background-color:transparent;selection-color:{t};outline:0;border:0;}}'
                f'QCalendarWidget QToolButton{{color:{t};background:transparent;font-weight:700;border:0;'
                f'border-radius:9px;padding:3px 8px;}}'
                f'QCalendarWidget QToolButton:hover{{background:{hover};color:{t};}}'
                f'QCalendarWidget QToolButton:pressed,QCalendarWidget QToolButton:open{{background:{pressed};}}'
                'QCalendarWidget QToolButton::menu-indicator{image:none;width:0px;}'
                f'QCalendarWidget #qt_calendar_navigationbar{{background:transparent;}}'
                f'QCalendarWidget QMenu{{background:{menu_bg};color:{t};}}'
                f'QCalendarWidget QSpinBox{{color:{t};background:{menu_bg};border:1px solid {a};border-radius:8px;'
                f'padding:2px 4px;selection-background-color:{a};selection-color:#ffffff;}}'
                f'QCalendarWidget QAbstractItemView:disabled{{color:{sb};}}'
                'QScrollArea,QScrollArea>QWidget>QWidget{background:transparent;border:0;}'
                'QScrollBar:vertical{background:transparent;width:6px;}'
                'QScrollBar:horizontal{background:transparent;height:6px;}'
                f'QScrollBar::handle{{background:{line};border-radius:3px;min-height:20px;min-width:20px;}}'
                f'QScrollBar::handle:hover{{background:{sb};}}'
                'QScrollBar::add-page,QScrollBar::sub-page{background:transparent;}'
                f'QRadioButton{{color:{t};}}'
                'QScrollBar::add-line,QScrollBar::sub-line{height:0px;width:0px;}')

    # ------------------------------------------------------------ geometry
    def screen_rect(self):
        scr = QGuiApplication.primaryScreen()
        return scr.geometry() if scr else QRect(0, 0, 1366, 768)

    def top_y(self):
        g = self.screen_rect()
        y = g.y() + (0 if self.cfg['position'] == 'attached' else self.s(6))
        try:
            if self.panel is not None and getattr(self.panel, 'edge', 'Bottom') == 'Top' and self.panel.isVisible():
                y = max(y, self.panel.geometry().bottom() + self.s(6))
        except Exception:
            pass
        return y

    def attached(self):
        return self.cfg['position'] == 'attached' and self.top_y() == self.screen_rect().y()

    def pill_height(self):
        return self.s(32 if self.attached() else 34)

    def song_line(self):
        """The song that plays ("Title — Artist") or, with "the line of the
        lyrics", the line sung now. 1.2.3: it runs inside the pill (before,
        it had its own line under the notch)."""
        return self.song_item()[1]

    def song_item(self):
        """('lyric', the line sung now), ('song', "Title — Artist") or ('', '')."""
        if not self.cfg.get('song_under'):
            return '', ''
        p = self.media.playing()
        if not p:
            return '', ''
        if self.cfg.get('lyrics_closed') and self.cfg.get('lyrics') and self.lyrics['lines'] and self.lyrics_for(p):
            line = self.current_lyric(p)
            if line:
                return 'lyric', line
        title = p.get('title') or ''
        return ('song', title + (' — ' + p['artist'] if p.get('artist') else '')) if title else ('', '')

    def closed_size(self):
        if self.handle_only():
            return QSize(self.s(96), self.s(6))
        if self.peeks:
            rows = sum(self.peek_height(x) for x in self.peeks[:self.cfg['notify_stack']])
            return QSize(self.s(400), self.pill_height() + rows + self.s(6))
        h = self.pill_height()
        fm = QFontMetrics(self.pill_font())
        w = self.s(40) + fm.horizontalAdvance(self.slot_text(self.cfg['left'])) + fm.horizontalAdvance(self.right_text())
        if self.music_shown():
            w += self.s(26)
        if self.timer_shown():
            w += self.s(22)
        if self.flag_shown():
            w += self.s(28)
        if self.alert:
            w += self.s(24)
        box = self.marquee_width()
        if box:
            # 1.2.3: the running text takes the middle (no second line).
            return QSize(max(self.s(190), min(self.s(560), w + box + self.s(24))), h)
        return QSize(max(self.s(190), min(self.s(360), w + self.s(70))), h)

    # ------------------------------------------------------------ 1.2.3: the running text (marquee)
    MARQUEE_SPEED = 40.0        # pixels a second (at size "normal")
    MARQUEE_PAUSE = 1.4         # seconds still at the start of a round
    MARQUEE_GAP = 48            # pixels between the end and the next start
    TICKER_HOLD = 6.0           # seconds a text that fits stays

    def marquee_font(self):
        f = QFont(self.font()); f.setPixelSize(self.s(12)); f.setWeight(QFont.DemiBold)
        return f

    def marquee_width(self):
        """The width of the running text in the middle of the closed pill:
        fixed while it shows (the pill does not jump with every text)."""
        item = self._mq.get('item')
        if not item or not self.cfg.get('enabled'):
            return 0
        return self.s(200 if item['kind'] in ('song', 'lyric') else 176)

    def ticker_items(self):
        """The news of the day for the running text when nothing plays
        (warning, new notifications, the next event, to-do and holiday, the
        weather and a greeting), each (kind, text, icon)."""
        items = []
        if self.alert and self.alert_text:
            items.append(('alert', self.alert_text, 'dialog-warning'))
        now = time.time()
        if not self.helpers.get('dnd', lambda: False)():
            center = self.helpers.get('notifications')
            notes = list(getattr(center, 'items', []) or [])[:max(0, min(3, int(getattr(center, 'unread', 0) or 0)))]
            for n in notes:
                key = f"{n.get('time', 0)}|{n.get('summary', '')}"
                if now - float(n.get('time', 0) or 0) > 1800 or self._mq['shown'].get(key, 0) >= 2:
                    continue
                body = ' '.join(str(n.get('body', '')).split())[:160]
                title = str(n.get('summary', '') or n.get('app', ''))
                items.append(('note:' + key, title + (' — ' + body if body else ''),
                              str(n.get('icon') or '') or 'preferences-system-notifications'))
        nxt = self.next_event(1)
        if nxt:
            start, e = nxt
            mins = int((start - dt.datetime.now()).total_seconds() // 60)
            when = (_('in {n} min').replace('{n}', str(mins)) if mins < 90 else start.strftime('%H:%M'))
            if start.date() != dt.date.today():
                when = _('Tomorrow') + ' ' + start.strftime('%H:%M')
            items.append(('event', when + ' · ' + str(e.get('title', '')), 'x-office-calendar'))
        t = nd.next_todo(self.todos)
        if t:
            when = nd.due_datetime(t['due']) if t.get('due') else None
            text = str(t.get('text', ''))
            if when and when.date() == dt.date.today() and len(t['due']) > 10:
                text = when.strftime('%H:%M') + ' · ' + text
            items.append(('todo', text, 'view-task'))
        if self.cfg.get('holidays'):
            for h in self.holidays_on(dt.date.today()):
                items.append(('holiday', _('Today: {name}').replace('{name}', self.holiday_name(h)), 'flag'))
            nh = self.next_holiday()
            if nh and 0 < nh[0] <= 7:
                text = (_('Tomorrow: {name}') if nh[0] == 1 else _('In {n} days: {name}').replace('{n}', str(nh[0])))
                items.append(('holiday', text.replace('{name}', nh[1]), 'flag'))
        w = self.helpers.get('weather', lambda: None)()
        if isinstance(w, dict) and w.get('temp') is not None:
            try:
                from eduka_common import WEATHER_TEXT
                from eduka_notch_modules import WEATHER_ICONS
                text = f"{round(float(w['temp']))} °C, " + _(WEATHER_TEXT.get(w.get('kind'), 'Cloudy')).lower()
                if w.get('tmax') is not None and w.get('tmin') is not None:
                    text += f" · {round(float(w['tmax']))}° / {round(float(w['tmin']))}°"
                if w.get('city'):
                    text = str(w['city']) + ': ' + text
                items.append(('weather', text, WEATHER_ICONS.get(w.get('kind'), 'weather-overcast')))
            except (TypeError, ValueError, ImportError):
                pass
        if self.cfg.get('edu_news'):
            item = self.edu_fact()
            if item:
                items.append(('edu', item['title'] + ': ' + item['text'], item['icon']))
        if self.cfg.get('greetings'):
            key, text = self.day_period(dt.datetime.now().hour)
            try:
                from eduka_common import user_display_name
                name = (user_display_name() or '').split()[0]
            except Exception:
                name = ''
            items.append(('greeting', _(text) + (', ' + name if name else '') + ' · ' +
                          QLocale().toString(dt.date.today(), QLocale.LongFormat),
                          'weather-clear-night' if key == 'evening' else 'weather-clear'))
        return items

    def _marquee_pick(self, force_next=False):
        """The text that runs now: the song (or its line of lyrics) while
        music plays, else the next news of the day."""
        kind, song = self.song_item()
        if song:
            return {'kind': kind, 'text': self.one_line(song), 'icon': None if self.music_shown() else '♪'}
        if not self.cfg.get('ticker') or not self.cfg.get('enabled'):
            return None
        cur = self._mq.get('item')
        if cur and cur['kind'] not in ('song', 'lyric') and not force_next:
            return cur
        items = self.ticker_items()
        if not items:
            return None
        # Every news once per round, in this order; a new one (a warning, a
        # notification) comes next. Texts that change (the weather) are new.
        m = self._mq
        keys = [kind + '|' + text for kind, text, _i in items]
        todo = [i for i, k in enumerate(keys) if k not in m['round']]
        if not todo:
            m['round'] = set()
            last = (cur['kind'] + '|' + cur['text']) if cur else ''
            todo = [i for i, k in enumerate(keys) if k != last] or [0]
        kind, text, icon = items[todo[0]]
        m['round'].add(keys[todo[0]])
        return {'kind': kind, 'text': self.one_line(text), 'icon': icon}

    @staticmethod
    def one_line(text):
        """Lines of a text joined with " · " (the running text is one line)."""
        return ' · '.join(' '.join(line.split()) for line in str(text or '').splitlines() if line.strip())

    def _marquee_follow(self, force_next=False):
        """Take a new text (a new song, the next line of the lyrics, the
        next news); it slides in from below, the old one leaves upwards."""
        m = self._mq
        item = self._marquee_pick(force_next)
        cur = m.get('item')
        if self._mq_key(item) == self._mq_key(cur):
            return
        width_before = self.marquee_width()
        same_place = bool(cur and item)
        m['old'] = dict(cur, x=m['x']) if (same_place and self.animations()) else None
        m['item'] = item; m['x'] = 0.0; m['rounds'] = 0
        m['since'] = time.monotonic(); m['switch'] = 0.0 if m['old'] else 1.0
        if item and item['kind'] == 'lyric':
            m['since'] -= self.MARQUEE_PAUSE * 0.6      # a sung line starts to run soon
        if self.marquee_width() != width_before and not self.is_open and not self.peeks:
            self.place()
        self.update()

    @staticmethod
    def _mq_key(item):
        return (item['kind'], item['text'], item['icon']) if item else None

    def _marquee_text_width(self, item):
        key = (item['text'], self.s(12))
        cache = self._mq.setdefault('widths', {})
        if key not in cache:
            if len(cache) > 32:
                cache.clear()
            cache[key] = QFontMetrics(self.marquee_font()).horizontalAdvance(item['text'])
        return cache[key]

    def _marquee_text_pixmap(self, text, color, height):
        """The text drawn once: a long text is moved 25 times a second, not
        drawn again each time."""
        dpr = self.devicePixelRatioF() if hasattr(self, 'devicePixelRatioF') else 1.0
        key = (text, color.rgba(), self.s(12), int(height), dpr)
        cache = self._mq.setdefault('pix', {})
        pix = cache.get(key)
        if pix is None:
            w = QFontMetrics(self.marquee_font()).horizontalAdvance(text) + 4
            pix = QPixmap(int(math.ceil(w * dpr)), int(math.ceil(height * dpr)))
            pix.setDevicePixelRatio(dpr); pix.fill(Qt.transparent)
            q = QPainter(pix); q.setRenderHint(QPainter.TextAntialiasing); q.setFont(self.marquee_font()); q.setPen(color)
            q.drawText(QRectF(0, 0, w, height), Qt.AlignVCenter | Qt.AlignLeft, text); q.end()
            if len(cache) > 6:
                cache.clear()
            cache[key] = pix
        return pix

    def _marquee_runs(self, item):
        box = self._mq.get('box') or 0
        return bool(item) and box > 0 and self._marquee_text_width(item) > box - self._marquee_icon_room(item)

    def _marquee_icon_room(self, item):
        return self.s(20) if item and item.get('icon') else 0

    def _marquee_tick(self):
        m = self._mq
        now = time.monotonic()
        step = max(0.0, min(0.25, now - (m['last'] or now))); m['last'] = now
        before = m.get('item')
        self._marquee_follow()                  # repaints by itself when the text changes
        item = m.get('item')
        if not item:
            self._marquee_state(); return
        moved = False
        if m['switch'] < 1.0:
            m['switch'] = min(1.0, m['switch'] + step / 0.38); moved = True
            if m['switch'] >= 1.0:
                m['old'] = None
        news = item['kind'] not in ('song', 'lyric')
        if self._marquee_runs(item):
            over = self._marquee_text_width(item) - (m['box'] - self._marquee_icon_room(item))
            speed = self.s(self.MARQUEE_SPEED)
            x = m['x']
            if item['kind'] == 'lyric':
                # A long sung line runs to its end before the next line.
                speed = max(speed, over / max(1.2, self._lyric_line_left() - 0.6))
                if now - m['since'] > self.MARQUEE_PAUSE and m['switch'] >= 1.0:
                    m['x'] = min(over, m['x'] + speed * step)
            elif now - m['since'] > self.MARQUEE_PAUSE and m['switch'] >= 1.0:
                m['x'] += speed * step
                loop = self._marquee_text_width(item) + self.s(self.MARQUEE_GAP)
                if m['x'] >= loop:
                    m['x'] = 0.0; m['since'] = now; m['rounds'] += 1
                    if news:
                        self._marquee_done(item)
            moved = moved or m['x'] != x
        elif news and now - m['since'] > self.TICKER_HOLD:
            m['since'] = now; m['rounds'] += 1
            self._marquee_done(item)
        if m.get('item') is not before:
            return                              # the new text repainted the pill
        if moved:
            # Only the running text is painted again (not the whole pill).
            rect = m.get('rect')
            if rect is not None and self.anim.state() != QVariantAnimation.Running:
                self.update(rect.toAlignedRect().adjusted(-2, -2, 2, 2))
            else:
                self.update()

    def _marquee_done(self, item):
        """A news text has run once: notifications twice at most, a warning
        stays in the turn as long as it is not read, then the next one."""
        if item['kind'].startswith('note:'):
            key = item['kind'][5:]
            self._mq['shown'][key] = self._mq['shown'].get(key, 0) + 1
        if item['kind'] == 'alert' and self._mq['rounds'] < 2:
            return
        self._marquee_follow(force_next=True)

    def _lyric_line_left(self):
        """Seconds until the next line of the lyrics (for a long line)."""
        p = self.media.playing()
        lines = self.lyrics.get('lines') or []
        if not p or not lines:
            return 4.0
        import eduka_lyrics
        pos = self.lyric_position(p)
        i = eduka_lyrics.line_at(lines, pos)
        if 0 <= i < len(lines) - 1:
            return max(0.5, lines[i + 1][0] - pos)
        return 4.0

    def _marquee_state(self):
        """The running text moves only while it can be seen (closed pill on
        the screen, no notification over it) and with animations on;
        without, a text that is too long ends with "…" and the news change
        every few seconds (by the clock of seconds)."""
        if not self.is_open and not self.handle_only() and self.cfg.get('enabled'):
            if not self.marquee_timer.isActive():
                self._marquee_follow()
        on = bool(self._mq.get('item')) and self.isVisible() and not self.is_open and not self.covered \
            and not self.handle_only() and not self.peeks and self.animations() \
            and (self.anim.state() != QVariantAnimation.Running or self._grow)
        if on and not self.marquee_timer.isActive():
            self._mq['last'] = time.monotonic(); self.marquee_timer.start()
        elif not on and self.marquee_timer.isActive():
            self.marquee_timer.stop()

    def _marquee_still(self):
        """Without animations: the news change every few seconds."""
        m = self._mq
        item = m.get('item')
        self._marquee_follow()
        if item and item is m.get('item') and item['kind'] not in ('song', 'lyric') and \
                time.monotonic() - m['since'] > self.TICKER_HOLD:
            m['since'] = time.monotonic(); m['rounds'] += 1
            self._marquee_done(item)

    def _marquee_icon(self, icon, size):
        if not icon:
            return None
        if icon == 'flag':
            return self.flag_pixmap(int(size * 0.8)) if (self.place_info or {}).get('cc') else \
                self.themed_icon('x-office-calendar', 'office-calendar').pixmap(QSize(size, size))
        if icon.startswith('/') or icon.startswith('file://'):
            ic = QIcon(QUrl(icon).toLocalFile() if icon.startswith('file://') else icon)
            return None if ic.isNull() else ic.pixmap(QSize(size, size))
        fallbacks = {'view-task': 'checkbox', 'x-office-calendar': 'office-calendar',
                     'dialog-warning': 'emblem-important'}
        ic = self.themed_icon(icon, fallbacks.get(icon, 'dialog-information'))
        return None if ic.isNull() else ic.pixmap(QSize(size, size))

    def _paint_marquee(self, p, box, text, accent):
        """The running text in `box`: the old text leaves upwards while the
        new one comes in; soft edges where a long text is cut."""
        m = self._mq
        m['box'] = box.width(); m['rect'] = QRectF(box)
        item = m.get('item')
        if not item or box.width() < self.s(30):
            return
        t = m['switch']
        e = t * t * (3 - 2 * t)
        if m.get('old') is not None and t < 1.0:
            self._paint_marquee_line(p, box, m['old'], m['old'].get('x', 0.0), -e * box.height() * 0.75, 1.0 - e,
                                     text, accent)
            self._paint_marquee_line(p, box, item, m['x'], (1.0 - e) * box.height() * 0.75, e, text, accent)
        else:
            self._paint_marquee_line(p, box, item, m['x'], 0.0, 1.0, text, accent)

    def _paint_marquee_line(self, p, box, item, x, dy, alpha, text, accent):
        tw = self._marquee_text_width(item)
        icon = item.get('icon')
        room = self._marquee_icon_room(item)
        avail = box.width() - room
        moving = self.marquee_timer.isActive()
        start = box.x() + ((avail - tw) / 2 if tw <= avail else 0)   # short: in the middle, with its picture
        p.save()
        p.setClipRect(box)
        p.setOpacity(max(0.0, min(1.0, alpha)))
        size = self.s(14)
        if icon == '♪':
            p.setFont(self.marquee_font()); p.setPen(accent)
            p.drawText(QRectF(start, box.y() + dy, room, box.height()), Qt.AlignVCenter | Qt.AlignLeft, '♪')
        elif icon:
            pix = self._marquee_icon(icon, size)
            if pix is not None and not pix.isNull():
                pw = pix.width() / pix.devicePixelRatio(); ph = pix.height() / pix.devicePixelRatio()
                p.drawPixmap(QPointF(start + (size - pw) / 2, box.y() + dy + (box.height() - ph) / 2), pix)
        if tw <= avail:
            p.drawPixmap(QPointF(round(start + room), box.y() + dy), self._marquee_text_pixmap(item['text'], text, box.height()))
        elif not moving:
            p.setFont(self.marquee_font()); p.setPen(text)
            p.drawText(QRectF(start + room, box.y() + dy, avail, box.height()), Qt.AlignVCenter | Qt.AlignLeft,
                       QFontMetrics(self.marquee_font()).elidedText(item['text'], Qt.ElideRight, int(avail)))
        else:
            # The cached text moved to the left (twice, for the next round),
            # with soft edges where it is cut.
            dpr = self.devicePixelRatioF() if hasattr(self, 'devicePixelRatioF') else 1.0
            w, h = max(1, int(math.ceil(avail))), max(1, int(math.ceil(box.height())))
            buf = QPixmap(int(w * dpr), int(h * dpr)); buf.setDevicePixelRatio(dpr); buf.fill(Qt.transparent)
            tp = self._marquee_text_pixmap(item['text'], text, box.height())
            q = QPainter(buf)
            q.drawPixmap(QPointF(-round(x), dy), tp)
            gap = self.s(self.MARQUEE_GAP)
            if item['kind'] != 'lyric' and tw - x + gap < w:
                q.drawPixmap(QPointF(round(tw - x + gap), dy), tp)
            q.setCompositionMode(QPainter.CompositionMode_DestinationIn)
            fade = min(self.s(16), w / 4)
            g = QLinearGradient(0, 0, w, 0)
            left = fade / w if x > 0.5 else 0.0
            g.setColorAt(0.0, QColor(0, 0, 0, 0 if left else 255))
            g.setColorAt(max(left, 0.0001), QColor(0, 0, 0, 255))
            g.setColorAt(1.0 - fade / w, QColor(0, 0, 0, 255))
            g.setColorAt(1.0, QColor(0, 0, 0, 0))
            q.fillRect(QRectF(0, 0, w, h), g)
            q.end()
            p.drawPixmap(QPointF(start + room, box.y()), buf)
        p.restore()

    def open_size(self):
        return QSize(self.s(680), self.s(310))

    def rect_for(self, size):
        g = self.screen_rect()
        return QRect(g.x() + (g.width() - size.width()) // 2, self.top_y(), size.width(), size.height())

    def handle_only(self):
        return (self.tucked or self.autohidden) and not self.is_open and not self.peeks

    def place(self):
        if not self.cfg.get('enabled') or self.anim.state() == QVariantAnimation.Running:
            return
        target = self.rect_for(self.open_size() if self.is_open else self.closed_size())
        cur = self.geometry()
        if cur != target:
            if not self.is_open and not self.peeks and self.isVisible() and self.animations() \
                    and cur.height() == target.height() and cur.y() == target.y() \
                    and abs(cur.width() - target.width()) > self.s(24):
                # 1.2.3: the closed pill grows or shrinks smoothly when the
                # running text comes or goes (its content moves along).
                self._animate_between(cur, target); self._grow = True
                return
            self.setGeometry(target)
        self._shape()
        if self.body is not None and self.is_open:
            self.body.setGeometry(self.rect().adjusted(self.s(14), self.s(8), -self.s(14), -self.s(12)))

    def _shape(self):
        """Without a compositor: a mask cuts the rounded shape (no black corners)."""
        if self.testAttribute(Qt.WA_TranslucentBackground):
            if not self.mask().isEmpty():
                self.clearMask()
            return
        region = QRegion()
        for path in self.shape_paths(QRectF(self.rect())):
            region = region.united(QRegion(path.toFillPolygon().toPolygon()))
        self.setMask(region)

    def _rounded(self, r, rad, attached):
        path = QPainterPath()
        if attached:
            path.moveTo(r.left(), r.top()); path.lineTo(r.right(), r.top())
            path.lineTo(r.right(), r.bottom() - rad); path.quadTo(r.right(), r.bottom(), r.right() - rad, r.bottom())
            path.lineTo(r.left() + rad, r.bottom()); path.quadTo(r.left(), r.bottom(), r.left(), r.bottom() - rad)
            path.closeSubpath()
        else:
            path.addRoundedRect(r, rad, rad)
        return path

    def shape_paths(self, r):
        """The pill (or the open notch). 1.2.3: the song runs inside the
        pill, so there is no second shape under it any more."""
        rad = r.height() / 2 if self.handle_only() else min(r.height() / 2, self.s(22 if (self.is_open or self.peeks) else 16))
        return [self._rounded(r, rad, self.attached())]

    def resizeEvent(self, e):
        super().resizeEvent(e)
        if self.anim.state() != QVariantAnimation.Running:
            self._shape()

    # ------------------------------------------------------------ showing
    def start(self):
        if self.cfg.get('enabled') and not self.covered:
            self.place(); self.show(); self.raise_()
        self.second.start()
        if self.cfg.get('layer') == 'behind':
            QTimer.singleShot(1200, self.go_back)
        QTimer.singleShot(2500, self.refresh_place)
        QTimer.singleShot(3000, self.refresh_addresses)

    # ------------------------------------------------------------ the country, greetings, holidays (1.2.2)
    def online(self):
        return (self.status or {}).get('net', 'wifi') != 'offline'

    def refresh_place(self, force=False):
        """The country of the internet connection (eduka_place): the flag
        and the national holidays. At most every six hours."""
        if self._place_busy or not self.cfg.get('enabled'):
            return
        if not force and self.place_info and time.time() - self._place_time < 6 * 3600:
            return
        self._place_busy = True
        online = self.online()

        def work():
            import eduka_place
            return eduka_place.lookup(online=online)

        def done(info):
            self._place_busy = False
            if isinstance(info, dict):
                self.place_info = info; self._place_time = time.time()
                if info.get('source') != 'internet':
                    self._place_time -= 5 * 3600       # ask the internet again within the hour
            self._flag_pix = None
            self.refresh_holidays()
            if not self.is_open:
                self.place(); self.update()
            else:
                for page in self.pages.values():
                    if hasattr(page, 'show_place'):
                        page.show_place()
        run_in_thread(self, work, done)

    def country_code(self):
        chosen = str(self.cfg.get('holiday_country') or '').strip().upper()
        if len(chosen) == 2 and chosen.isalpha():
            return chosen
        return str((self.place_info or {}).get('cc') or '').upper()

    def refresh_holidays(self):
        cc = self.country_code()
        if not cc or not self.cfg.get('holidays'):
            self.holiday_days = {}; self.holiday_cc = ''; return
        online = self.online()

        def work():
            import eduka_holidays
            year = dt.date.today().year
            days = []
            for y in (year - 1, year, year + 1):
                days += eduka_holidays.holidays(y, cc, online=online)
            return eduka_holidays.by_date(days)

        def done(days):
            if isinstance(days, dict):
                self.holiday_days = days; self.holiday_cc = cc
                page = self.pages.get('calendar')
                if page is not None and hasattr(page, 'mark_days'):
                    page.mark_days()
        run_in_thread(self, work, done)

    def holidays_on(self, day):
        """The holidays of a date (datetime.date or 'YYYY-MM-DD')."""
        key = day if isinstance(day, str) else day.isoformat()
        return list(self.holiday_days.get(key, []))

    def holiday_name(self, h):
        import eduka_holidays
        try:
            from eduka_common import ui_language
            lang = ui_language()
        except Exception:
            lang = 'en'
        name = eduka_holidays.name_of(h, lang, self.holiday_cc)
        if name == h.get('en'):
            name = _(name)                      # Indonesian and the other catalogs
        return name + (' ' + _('(the date can move by a day)') if h.get('approx') else '')

    def next_holiday(self):
        """(days until, name) of the next national holiday, or None."""
        today = dt.date.today()
        for key in sorted(self.holiday_days):
            if key < today.isoformat():
                continue
            for h in self.holiday_days[key]:
                if h.get('kind') == 'holiday' and not h.get('regional'):
                    return (dt.date.fromisoformat(key) - today).days, self.holiday_name(h)
        return None

    def flag_shown(self):
        return bool(self.cfg.get('flag')) and bool((self.place_info or {}).get('cc')) and not self.handle_only()

    def flag_pixmap(self, height=None):
        """The small flag of the country (the color emoji font, else its
        two letters on a badge); 1.2.3: in any height (network page)."""
        h = int(height or self.s(15))
        cache = self._flag_pix if isinstance(self._flag_pix, dict) else {}
        if h in cache:
            return cache[h]
        cc = str((self.place_info or {}).get('cc') or '').upper()
        w = int(h * 1.45)
        dpr = self.devicePixelRatioF() if hasattr(self, 'devicePixelRatioF') else 1.0
        pix = QPixmap(int(w * dpr), int(h * dpr)); pix.setDevicePixelRatio(dpr); pix.fill(Qt.transparent)
        p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
        from PyQt5.QtGui import QFontDatabase
        emoji = next((f for f in QFontDatabase().families() if 'color emoji' in f.lower()), '')
        if emoji and cc:
            import eduka_place
            f = QFont(emoji); f.setPixelSize(int(h * 0.95)); p.setFont(f)
            p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, eduka_place.flag(cc))
        elif cc:
            _b, text, _s, accent, _l = self.palette_colors()
            p.setPen(Qt.NoPen); p.setBrush(accent); p.drawRoundedRect(QRectF(0, 1, w, h - 2), 3, 3)
            f = QFont(self.font()); f.setPixelSize(int(h * 0.62)); f.setBold(True); p.setFont(f)
            p.setPen(QColor('#ffffff')); p.drawText(QRectF(0, 0, w, h), Qt.AlignCenter, cc)
        p.end()
        cache[h] = pix; self._flag_pix = cache
        return pix

    DAY_PERIODS = (('morning', 4, 11, 'Good morning'), ('noon', 11, 15, 'Good day'),
                   ('afternoon', 15, 18, 'Good afternoon'), ('evening', 18, 28, 'Good evening'))

    @classmethod
    def day_period(cls, hour):
        h = hour if hour >= 4 else hour + 24
        return next((k, text) for k, lo, hi, text in cls.DAY_PERIODS if lo <= h < hi)

    def edu_fact(self, day=None):
        """The education news of a day in the language of Eduka-Desktop
        (eduka_edu_facts), or None."""
        try:
            import eduka_edu_facts
            from eduka_common import ui_language
            lang = ui_language()
            item = eduka_edu_facts.fact(day or dt.date.today(), lang)
            item['url'] = eduka_edu_facts.wiki_url(item, lang)
            return item
        except Exception:
            return None

    def edu_news(self, now=None, force=False):
        """1.2.10: discoveries, inventors, climate and the days of the world,
        once a day: a notification a few minutes after the start (not over
        a full screen program, not with Do Not Disturb) and the running text
        all day. A click looks the subject up on Wikipedia."""
        now = now or dt.datetime.now()
        st = self._service_state
        path = nd.CONFIG_DIR/'edu-news.json'
        if 'edu_shown' not in st:
            st['edu_shown'] = str(nd.read_json(path, {}).get('shown', ''))
        today = now.date().isoformat()
        if not force and (st['edu_shown'] == today or time.time() - st.get('started', time.time()) < 150
                          or now.hour < 7 or self.covered or self.is_open
                          or self.helpers.get('dnd', lambda: False)()):
            return False
        item = self.edu_fact(now.date())
        if not item:
            return False
        url = item['url']
        shown = self.take_notification(item['title'], item['text'], item['icon'], lambda u=url: open_path(u), 25, lines=3)
        if shown or force:
            st['edu_shown'] = today
            nd.write_json(path, {'shown': today})
        return shown

    def greet(self, now=None, force=False):
        """Good morning (pagi), good day (siang), good afternoon (sore) or
        good evening (malam), in the language of Eduka-Desktop, with the
        date, the weather and a holiday of today; once per part of the day."""
        now = now or dt.datetime.now()
        key, text = self.day_period(now.hour)
        st = self._service_state
        stamp = (now - dt.timedelta(hours=4)).strftime('%Y-%m-%d') + key
        path = nd.CONFIG_DIR/'greeting.json'
        if 'greeted' not in st:
            # Once per part of the day, also when Eduka-Panel starts again.
            st['greeted'] = str(nd.read_json(path, {}).get('greeted', ''))
        if not force and st.get('greeted') == stamp:
            return False
        st['greeted'] = stamp
        nd.write_json(path, {'greeted': stamp})
        try:
            from eduka_common import user_display_name
            name = (user_display_name() or '').split()[0]
        except Exception:
            name = ''
        title = _(text) + (', ' + name if name else '') + '!'
        parts = [QLocale().toString(now.date(), QLocale.LongFormat)]
        w = (self.helpers.get('weather') or (lambda: None))()
        if isinstance(w, dict) and w.get('temp') is not None:
            try:
                from eduka_common import WEATHER_TEXT
                parts.append(f"{round(float(w['temp']))} °C, " + _(WEATHER_TEXT.get(w.get('kind'), 'Cloudy')).lower())
            except Exception:
                pass
        for h in self.holidays_on(now.date()):
            parts.append(_('Today: {name}').replace('{name}', self.holiday_name(h)))
        icon = {'morning': 'weather-clear', 'noon': 'weather-clear', 'afternoon': 'weather-few-clouds',
                'evening': 'weather-clear-night'}[key]
        return self.take_notification(title, ' · '.join(parts), icon, lambda: self.open(focus=True, tab='calendar')
                                      if self.module_on('calendar') else None, 7, force=True)

    # ------------------------------------------------------------ in front or behind (1.2.2)
    def _x11(self):
        try:
            import eduka_x11
            return eduka_x11.get()
        except Exception:
            return None

    def _set_layer(self, front):
        x = self._x11()
        if x is None or not self.isVisible():
            return False
        wid = int(self.winId())
        if front:
            x.request_state(wid, False, '_NET_WM_STATE_BELOW')
            x.request_state(wid, True, '_NET_WM_STATE_ABOVE')
        else:
            x.request_state(wid, False, '_NET_WM_STATE_ABOVE')
            x.request_state(wid, True, '_NET_WM_STATE_BELOW')
        return True

    def come_forward(self):
        """In front of the programs: while open, while it shows a
        notification and while the pointer is on it."""
        self.back_delay.stop()
        if not self._forward:
            self._forward = True
            self._set_layer(True)
        if self.isVisible():
            self.raise_()
        if self.cfg.get('layer') == 'behind':
            self.edge_timer.stop()

    def go_back(self):
        """Behind the programs again: a program that is opened (or one
        over the top of the screen) covers the notch, and the pointer at the
        top edge brings it forward."""
        if self.cfg.get('layer') != 'behind' or not self.cfg.get('enabled'):
            return
        if self.is_open or self.peeks or self.underMouse() or QApplication.activePopupWidget() is not None:
            self.back_delay.start(800); return
        if self._forward and self._set_layer(False):
            self._forward = False
        if not self._forward and self.isVisible():
            self.edge_timer.start()

    def _edge_poll(self):
        """The pointer rests at the top edge over the notch: forward."""
        if self._forward or not self.isVisible() or self.covered:
            self.edge_timer.stop(); return
        pos = QCursor.pos(); r = self.geometry()
        near = pos.y() <= self.screen_rect().y() + self.s(3) and r.left() - self.s(30) <= pos.x() <= r.right() + self.s(30)
        self._edge_hits = self._edge_hits + 1 if near else 0
        if self._edge_hits >= 2:
            self._edge_hits = 0
            self.come_forward()
            if self.cfg.get('open_on') == 'hover' and not self.is_open:
                self.open_delay.start(220)
            self.back_delay.start(2500)

    def showEvent(self, e):
        super().showEvent(e)
        # Mapping the window again puts it in front (its window flags).
        self._forward = True
        if self.cfg.get('layer') == 'behind' and not self.is_open and not self.peeks:
            self.back_delay.start(900)

    def stop(self):
        # 1.2.8: switched off means off: without this the settings in memory
        # still said "on", so notifications (and the panel's bell and Wi-Fi
        # icons) kept going to a hidden Eduka-Norra.
        self.cfg['enabled'] = False
        self._drop_peeks(self.peeks); self.peeks = []
        for t in (self.timer.tick, self.wave_timer, self.clock, self.second, self.services, self.peek_timer,
                  self.marquee_timer, self.lyric_sync, self.lyric_line, self.media.probe_timer):
            t.stop()
        for w in list(self.extras.values()):
            try:
                w.stop()
            except Exception:
                pass
        self.extras.clear()
        for page in self.pages.values():
            if hasattr(page, 'shutdown'):
                try:
                    page.shutdown()
                except Exception:
                    pass
        self.hide()

    def set_covered(self, covered):
        """A program fills the screen (a video, a presentation): step aside."""
        covered = bool(covered) and self.cfg.get('hide_fullscreen', True)
        if covered == self.covered:
            return
        self.covered = covered
        if covered:
            if self.is_open:
                self.close_notch(animate=False)
            if not self.peeks:
                self.hide()
        elif self.cfg.get('enabled'):
            self.place(); self.show(); self.raise_()
        self._wave_state()

    def set_status(self, st):
        old = self.status or {}
        self.status = st or {}
        if not self.is_open and old.get('connection') != self.status.get('connection'):
            self.place(); self.update()

    def set_active_program(self, wm_class):
        """The window in front changed (Eduka-Panel tells)."""
        self.active_class = (wm_class or '').lower()
        if self.cfg['autohide'] == 'programs' and not self.is_open:
            words = [w.strip().lower() for w in self.cfg['autohide_programs'].split(',') if w.strip()]
            hide = any(w in self.active_class for w in words)
            if hide != self.autohidden:
                self.autohidden = hide; self.place(); self.update()

    def _clock(self):
        if not self.is_open:
            self.place(); self.update()

    def _second(self):
        if self.cfg.get('lyrics'):
            self._lyric_sync_state()            # 1.2.3: the lyrics keep going
        if self.is_open:
            page = self.pages.get(self.current_tab())
            if page is not None and hasattr(page, 'tick'):
                page.tick()
            # The pointer left without a leave event (a grab of another
            # program): close after two seconds outside, as on leaving.
            outside = not self.geometry().adjusted(-6, -6, 6, 6).contains(QCursor.pos())
            self._outside = (getattr(self, '_outside', 0) + 1) if outside else 0
            if self._outside >= 2 and getattr(self, '_by_hover', False) and not self.isActiveWindow() \
                    and self.cfg.get('open_on') == 'hover':
                self._maybe_close()
        elif not self.marquee_timer.isActive() and self.isVisible() and not self.handle_only():
            # 1.2.3: still (no animations): a new line or the next news.
            before = self._mq.get('item')
            self._marquee_still()
            if self._mq.get('item') != before:
                self.update()

    # ------------------------------------------------------------ the closed pill
    def pill_font(self):
        f = QFont(self.font()); f.setPixelSize(self.s(13)); f.setBold(True)
        return f

    def small_font(self):
        f = QFont(self.font()); f.setPixelSize(self.s(11)); f.setBold(True)
        return f

    def slot_text(self, kind):
        st = self.status or {}
        if kind == 'clock':
            return time.strftime('%H:%M')
        if kind == 'date':
            from PyQt5.QtCore import QDate, QLocale
            return QLocale().toString(QDate.currentDate(), 'ddd d')
        if kind == 'weather':
            w = self.helpers.get('weather', lambda: None)()
            return f"{round(w['temp'])}°" if w else ''
        if kind == 'task':
            t = nd.next_todo(self.todos)
            if not t:
                return ''
            when = nd.due_datetime(t['due'])
            if when and len(t['due']) > 10:
                mins = int((when - dt.datetime.now()).total_seconds() // 60)
                if 0 <= mins < 600:
                    return f"{t['text'][:14]} {mins // 60}:{mins % 60:02d}" if mins >= 60 else f"{t['text'][:16]} {mins}′"
            return t['text'][:20]
        if kind == 'event':
            nxt = self.next_event()
            return (nxt[0].strftime('%H:%M') + ' ' + nxt[1].get('title', '')[:14]) if nxt else ''
        if kind == 'temperature':
            t = nd.cpu_temperature()
            return f'{round(t)}°C' if t else ''
        if kind == 'cpu':
            return f'{round(self.cpu_percent())}%'
        if kind == 'memory':
            m = nd.memory_use()
            return f'{round(m[0] * 100)}%' if m else ''
        if kind == 'disk':
            d = nd.disk_use(str(Path.home()))
            return f'{round(d[1])} GB' if d else ''
        if kind == 'wifi':
            return (st.get('connection') or '')[:14] if st.get('net') == 'wifi' else ('LAN' if st.get('net') == 'ethernet' else '')
        if kind == 'progress':
            return f"{round(nd.progress()['day'] * 100)}%"
        if kind == 'world':
            places = self.cfg['places']
            return (places[0][0][:10] + ' ' + nd.zone_now(places[0][1]).strftime('%H:%M')) if places else ''
        if kind == 'screentime':
            day = nd.screen_time().get(dt.date.today().isoformat(), {})
            return nd.duration_text(day.get('total', 0), _) if day else ''
        return ''

    def right_slot(self):
        """The right side; when it has nothing to show (no weather yet, no
        event) the date (or the time) takes its place instead of an empty
        half. 1.2.8: no battery (Eduka-Panel shows it)."""
        slot = self.cfg['right']
        if slot != 'none' and not self.slot_text(slot):
            return 'date' if self.cfg['left'] != 'date' else 'clock'
        return slot

    def right_text(self):
        if self.timer_shown():
            return self.timer.text()
        return self.slot_text(self.right_slot())

    def music_shown(self):
        return bool(self.cfg.get('show_music')) and self.media.playing() is not None

    def timer_shown(self):
        return bool(self.cfg.get('show_timer')) and self.timer.active()

    def cpu_percent(self):
        now = nd.cpu_times()
        if now and self._cpu:
            total, idle = now[0] - self._cpu[0], now[1] - self._cpu[1]
            if total > 0:
                self._cpu_pct = 100 * (1 - idle / total)
        self._cpu = now
        return self._cpu_pct

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
        brush, text, sub, accent, line = self.palette_colors()
        r = QRectF(self.rect())
        if self.testAttribute(Qt.WA_TranslucentBackground):
            p.setCompositionMode(QPainter.CompositionMode_Source); p.fillRect(self.rect(), Qt.transparent)
            p.setCompositionMode(QPainter.CompositionMode_SourceOver)
        paths = self.shape_paths(r.adjusted(0.5, 0, -0.5, -0.5))
        look = self.look()
        for path in paths:
            p.fillPath(path, brush)
            if look in ('liquid', 'frosted'):
                p.setPen(QPen(QColor(255, 255, 255, 150), 1)); p.drawPath(path)
            elif look != 'black':
                p.setPen(QPen(line, 1)); p.drawPath(path)
        if self._drag_over or self.glow > 0.01:
            g = QColor(accent); g.setAlpha(int(255 * (1.0 if self._drag_over else self.glow)))
            p.setPen(QPen(g, self.s(2.5))); p.setBrush(Qt.NoBrush); p.drawPath(paths[0])
        elif self.alert and not self.is_open:
            # 1.2.3: an unread warning: the edge pulses red (danger) or orange.
            import eduka_weather_fx as wfx
            base, speed = wfx.alert_colors(self.alert)
            pulse = 0.5 + 0.5 * math.sin(self.alert_t * speed) if self.alert_timer.isActive() else 0.75
            c = QColor(base); c.setAlpha(int(90 + 165 * pulse))
            p.setPen(QPen(c, self.s(1.6 + 1.4 * pulse))); p.setBrush(Qt.NoBrush); p.drawPath(paths[0])
        if self.is_open or (self.anim.state() == QVariantAnimation.Running and not self._grow) or self.handle_only():
            return
        if self.peeks:
            self._paint_peeks(p, r, text, sub, accent)
            return
        ph = self.pill_height()
        p.setFont(self.pill_font())
        pad = self.s(16)
        left = self.slot_text(self.cfg['left'])
        x = pad
        if left:
            p.setPen(text); p.drawText(QRectF(x, 0, r.width() / 2, ph), Qt.AlignVCenter | Qt.AlignLeft, left)
            x += QFontMetrics(self.pill_font()).horizontalAdvance(left) + self.s(10)
        if self.flag_shown():
            pix = self.flag_pixmap()
            fw = pix.width() / pix.devicePixelRatio(); fh = pix.height() / pix.devicePixelRatio()
            p.drawPixmap(QPointF(x, (ph - fh) / 2), pix)
            x += fw + self.s(8)
        if self.alert:
            import eduka_weather_fx as wfx
            base, _speed = wfx.alert_colors(self.alert)
            d = self.s(15); badge = QRectF(x, (ph - d) / 2, d, d)
            p.setPen(Qt.NoPen); p.setBrush(base); p.drawEllipse(badge)
            f = QFont(self.font()); f.setPixelSize(self.s(11)); f.setBold(True); p.setFont(f)
            p.setPen(QColor('#ffffff')); p.drawText(badge, Qt.AlignCenter, wfx.alert_mark(self.alert))
            p.setFont(self.pill_font())
            x += d + self.s(9)
        if self.music_shown():
            self._paint_wave(p, QRectF(x, ph * 0.28, self.s(18), ph * 0.44), accent)
            x += self.s(26)
        right = self.right_text()
        rx = r.width() - pad
        if self.timer_shown():
            ring = QRectF(rx - self.s(14), (ph - self.s(14)) / 2, self.s(14), self.s(14))
            p.setPen(QPen(QColor(sub), self.s(2))); p.drawEllipse(ring)
            p.setPen(QPen(accent, self.s(2))); p.drawArc(ring, 90 * 16, -int(360 * 16 * self.timer.fraction()))
            rx -= self.s(20); p.setPen(accent if self.timer.running else sub)
        else:
            p.setPen(text)
        if right:
            p.drawText(QRectF(r.width() / 2 - self.s(10), 0, rx - r.width() / 2 + self.s(10), ph),
                       Qt.AlignVCenter | Qt.AlignRight, right)
            rx -= QFontMetrics(self.pill_font()).horizontalAdvance(right)
        if self._mq.get('item'):
            # 1.2.3: the song, its lyrics or the news run in the middle.
            self._paint_marquee(p, QRectF(x + self.s(4), 0, rx - x - self.s(14), ph), text, accent)

    def _paint_wave(self, p, box, accent):
        p.setPen(Qt.NoPen); p.setBrush(accent)
        w = box.width() / (4 * 1.7)
        for i in range(4):
            level = (0.35, 0.6, 0.85, 1.0, 0.75, 0.5, 0.3, 0.55)[(self.wave + i * 3) % 8]
            h = box.height() * level
            p.drawRoundedRect(QRectF(box.left() + i * w * 1.7, box.bottom() - h, w, h), w / 2, w / 2)

    def peek_height(self, item):
        """One notification row; 1.2.7: a row with buttons is higher; 1.2.10:
        a text of more lines (`lines`, the education news) too."""
        return self.s((76 if item.get('actions') else 48) + 16 * (self._peek_lines(item) - 1))

    @staticmethod
    def _peek_lines(item):
        try:
            return max(1, min(4, int(item.get('lines') or 1)))
        except (TypeError, ValueError):
            return 1

    @staticmethod
    def _wrap(fm, text, width, most):
        """`text` on at most `most` lines of `width` pixels, the last one
        shortened with … when it does not fit."""
        lines, words = [], text.split()
        while words and len(lines) < most:
            line = words.pop(0)
            while words and fm.horizontalAdvance(line + ' ' + words[0]) <= width:
                line += ' ' + words.pop(0)
            lines.append(line)
        if words and lines:
            lines[-1] = fm.elidedText(lines[-1] + ' ' + ' '.join(words), Qt.ElideRight, int(width))
        return [fm.elidedText(line, Qt.ElideRight, int(width)) for line in lines]

    def _paint_peeks(self, p, r, text, sub, accent):
        """The pill row, then up to three notifications below each other."""
        ph = self.pill_height()
        p.setFont(self.pill_font()); p.setPen(text)
        p.drawText(QRectF(self.s(16), 0, r.width() - self.s(32), ph), Qt.AlignVCenter | Qt.AlignLeft,
                   self.slot_text(self.cfg['left']))
        y = ph
        for item in self.peeks[:self.cfg['notify_stack']]:
            row = QRectF(self.s(12), y + self.s(2), r.width() - self.s(24), self.s(44))
            item['rect'] = QRectF(row.left(), row.top(), row.width(), self.peek_height(item) - self.s(4))
            ir = QRectF(row.left() + self.s(6), row.top() + (row.height() - self.s(30)) / 2, self.s(30), self.s(30))
            if item.get('color'):
                # 1.2.7: the color of the program: a stripe and a ring.
                tone = QColor(item['color'])
                p.setPen(Qt.NoPen); p.setBrush(tone)
                p.drawRoundedRect(QRectF(row.left() - self.s(2), row.top() + self.s(5), self.s(4),
                                         item['rect'].height() - self.s(10)), self.s(2), self.s(2))
                halo = QColor(tone); halo.setAlpha(70)
                p.setBrush(halo); p.drawEllipse(ir.adjusted(-self.s(3), -self.s(3), self.s(3), self.s(3)))
            if item.get('alert'):
                # 1.2.3: waves around the picture of a warning.
                import eduka_weather_fx as wfx
                base, _speed = wfx.alert_colors(item['alert'])
                for i in range(3):
                    rr = ((self.alert_t * 22 + i * 9) % 26) + self.s(15)
                    ring = QColor(base); ring.setAlpha(int(200 * max(0.0, 1 - (rr - self.s(15)) / 27)))
                    p.setPen(QPen(ring, 2)); p.setBrush(Qt.NoBrush); p.drawEllipse(ir.center(), rr, rr)
            icon = item.get('pixmap')
            if icon is not None and not icon.isNull():
                p.drawPixmap(ir.toRect(), icon)
            else:
                p.setPen(Qt.NoPen); p.setBrush(QColor(item['color']) if item.get('color') else accent); p.drawEllipse(ir)
            x = ir.right() + self.s(10); width = row.right() - x
            f = QFont(self.font()); f.setPixelSize(self.s(13)); f.setBold(True); p.setFont(f); p.setPen(text)
            p.drawText(QRectF(x, row.top() + self.s(3), width, self.s(18)), Qt.AlignLeft | Qt.AlignVCenter,
                       QFontMetrics(f).elidedText(item['title'], Qt.ElideRight, int(width)))
            if item.get('level') is not None:
                bar = QRectF(x, row.top() + self.s(26), width, self.s(6))
                c = QColor(sub); c.setAlpha(90)
                p.setPen(Qt.NoPen); p.setBrush(c); p.drawRoundedRect(bar, 3, 3)
                top = item.get('top', 100)
                level = max(0, min(top, item['level']))
                p.setBrush(accent)
                p.drawRoundedRect(QRectF(bar.x(), bar.y(), bar.width() * level / top, bar.height()), 3, 3)
                if top > 100:
                    # 1.2.3: above 100 % warm, a mark at 100 %.
                    mark = bar.x() + bar.width() * 100 / top
                    if level > 100:
                        p.setBrush(QColor('#f59e0b'))
                        p.drawRoundedRect(QRectF(mark - 2, bar.y(), bar.width() * (level - 100) / top + 2, bar.height()), 3, 3)
                    ink = QColor(text); ink.setAlpha(150); p.setBrush(ink)
                    p.drawRect(QRectF(mark - 0.75, bar.y() - 1, 1.5, bar.height() + 2))
            else:
                f.setBold(False); f.setPixelSize(self.s(12)); p.setFont(f); p.setPen(sub)
                body = ' '.join(str(item.get('body', '')).split())
                lines = self._wrap(QFontMetrics(f), body, width, self._peek_lines(item))
                for n, line in enumerate(lines):
                    p.drawText(QRectF(x, row.top() + self.s(21 + 16 * n), width, self.s(18)),
                               Qt.AlignLeft | Qt.AlignVCenter, line)
            item['buttons'] = []
            if item.get('actions'):
                # 1.2.7: the buttons of the notification (Reply, Open …).
                f.setPixelSize(self.s(12)); f.setBold(True); p.setFont(f)
                fm = QFontMetrics(f); bx = x
                tone = QColor(item.get('color') or accent.name())
                for label, callback in item['actions']:
                    bw = min(fm.horizontalAdvance(label) + self.s(22), (row.right() - x) / 2 - self.s(4))
                    br = QRectF(bx, row.top() + self.s(44 + 16 * (self._peek_lines(item) - 1)), bw, self.s(24))
                    fill = QColor(tone); fill.setAlpha(60)
                    p.setPen(QPen(tone, 1)); p.setBrush(fill); p.drawRoundedRect(br, br.height() / 2, br.height() / 2)
                    p.setPen(text)
                    p.drawText(br, Qt.AlignCenter, fm.elidedText(label, Qt.ElideRight, int(bw - self.s(12))))
                    item['buttons'].append((br, callback))
                    bx += bw + self.s(8)
            y += self.peek_height(item)

    def _wave(self):
        self.wave = (self.wave + 1) % 8
        if not self.is_open and not self.peeks:
            self.update()

    def _wave_state(self):
        on = self.music_shown() and self.isVisible() and not self.is_open and not self.covered and not self.handle_only()
        if on and not self.wave_timer.isActive():
            self.wave_timer.start()
        elif not on and self.wave_timer.isActive():
            self.wave_timer.stop()
        self._alert_state()

    # ------------------------------------------------------------ 1.2.3: warnings and the address
    def set_alert(self, alert, text=''):
        """The newest unread warning for this place (Eduka-Panel,
        eduka_alerts): the edge of the pill pulses red or orange with a "!"
        until it is read; the dashboard and the weather page show it like
        the clock card of the Action Center."""
        self.alert = alert if isinstance(alert, dict) else None
        self.alert_text = str(text or '') if self.alert else ''
        self._alert_state()
        for page in self.pages.values():
            if hasattr(page, 'show_sky'):
                page.show_sky()
        if not self.is_open:
            self.place()
        self.update()

    def alert_read(self):
        reader = self.helpers.get('alerts_read')
        if reader:
            reader()                      # Eduka-Panel gives the next one, or none
        else:
            self.set_alert(None)

    def _alert_state(self):
        warned = bool(self.alert) or any(x.get('alert') for x in self.peeks)
        on = warned and self.isVisible() and not self.is_open and not self.covered and self.animations() \
            and (not self.handle_only() or bool(self.peeks))
        if on and not self.alert_timer.isActive():
            self.alert_timer.start()
        elif not on and self.alert_timer.isActive():
            self.alert_timer.stop()
        self._marquee_state()                   # 1.2.3: and the running text

    def _alert_tick(self):
        self.alert_t += self.alert_timer.interval() / 1000.0
        self.update()

    def refresh_addresses(self, force=False):
        """The addresses of this computer in its own network (every two
        minutes at most, read by eduka_place without blocking)."""
        if self._ips_busy or (not force and time.time() - self._ips_time < 120):
            return
        self._ips_busy = True; self._ips_time = time.time()

        def work():
            import eduka_place
            return eduka_place.local_addresses()

        def done(found):
            self._ips_busy = False
            if isinstance(found, list):
                self.local_ips = found
                for key in ('network', 'dashboard'):
                    page = self.pages.get(key)
                    if page is not None and self.is_open and hasattr(page, 'show_place'):
                        page.show_place()
        run_in_thread(self, work, done)

    def public_ip(self):
        return str((self.place_info or {}).get('ip') or '')

    def address_text(self):
        """The internet address of the connection, else the one of this
        computer in its own network; '' when the setting is off."""
        if not self.cfg.get('ip'):
            return ''
        return self.public_ip() or (self.local_ips[0][1] if self.local_ips else '')

    def place_line(self):
        """'Timor-Leste · 180.189.10.5' for the menu of the pill."""
        info = self.place_info or {}
        return '  ·  '.join(x for x in (str(info.get('country') or ''), self.address_text()) if x)

    # ------------------------------------------------------------ peeks and HUD
    def _pixmap(self, icon):
        if not icon:
            return None
        if isinstance(icon, QPixmap):
            return icon
        ic = icon if isinstance(icon, QIcon) else QIcon(icon) if str(icon).startswith('/') else QIcon.fromTheme(str(icon))
        return None if ic.isNull() else ic.pixmap(QSize(self.s(30), self.s(30)))

    def take_notification(self, title, body, icon='', on_click=None, seconds=None, force=False, alert=None,
                          color=None, app='', actions=None, on_close=None, lines=1):
        """Show a notification in the notch for a moment. False when it can
        not (off, hidden, open): the bubble in the corner shows it. 1.2.3:
        a warning (`alert`) gets waves around its picture. 1.2.7: in the
        color of its program (`app`; Eduka-Settings: "Notifications in the
        color of their program"), with up to two buttons (`actions`:
        [(text, callback)]); `on_close` is called when it leaves without a
        click (the program that sent it is told it was closed)."""
        if not self.cfg.get('enabled') or (not force and (not self.cfg.get('notifications') or self.covered or self.is_open)):
            return False
        secs = float(seconds or self.cfg['notify_seconds'])
        if color is None and self.cfg.get('notify_colors', True):
            color = source_color(app, icon if isinstance(icon, str) else '', title, body)
        self.peeks.append({'title': str(title), 'body': str(body or ''), 'pixmap': self._pixmap(icon),
                           'on_click': on_click, 'until': time.monotonic() + secs,
                           'alert': alert if isinstance(alert, dict) else None,
                           'color': color if self.cfg.get('notify_colors', True) else None,
                           'actions': [(str(t)[:24], cb) for t, cb in (actions or [])][:2], 'on_close': on_close,
                           'lines': lines})
        self._drop_peeks(self.peeks[:-self.cfg['notify_stack']])
        self.peeks = self.peeks[-self.cfg['notify_stack']:]
        self._show_peeks()
        return True

    @staticmethod
    def _drop_peeks(items):
        """Notifications that leave without a click (1.2.7)."""
        for item in items:
            if item.get('on_close'):
                try:
                    item['on_close']()
                except Exception:
                    pass

    def hud(self, icon, title, level=None, top=100):
        """Volume, brightness or a key state, for a short moment. 1.2.3: a
        volume above 100 % (`top`: the highest volume) is drawn warm."""
        if not self.cfg.get('enabled') or not self.cfg.get('hud') or self.covered or self.is_open:
            return False
        self.peeks = [x for x in self.peeks if not x.get('hud')]
        self.peeks.insert(0, {'title': str(title), 'body': '', 'pixmap': self._pixmap(icon), 'level': level, 'hud': True,
                              'top': max(100, int(top or 100)), 'until': time.monotonic() + 1.6})
        self._drop_peeks(self.peeks[self.cfg['notify_stack']:])
        self.peeks = self.peeks[:self.cfg['notify_stack']]
        self._show_peeks(glow=False)
        return True

    def _show_peeks(self, glow=True):
        if not self.isVisible():
            self.show()
        self.come_forward(); self.place(); self.update()
        self.peek_timer.start()
        if glow and self.animations():
            self.glow_anim.stop(); self.glow_anim.start()
        self._alert_state()

    def _peeks_tick(self):
        now = time.monotonic()
        before = len(self.peeks)
        self._drop_peeks([x for x in self.peeks if x['until'] <= now])
        self.peeks = [x for x in self.peeks if x['until'] > now]
        if len(self.peeks) != before:
            if not self.peeks:
                self.peek_timer.stop()
                if self.covered:
                    self.hide()
                self.back_delay.start(600)
            self.place(); self.update(); self._alert_state()

    # ------------------------------------------------------------ opening
    def toggle(self):
        self.close_notch() if self.is_open else self.open(focus=True)

    def open(self, focus=False, tab=None):
        if not self.cfg.get('enabled') or not self.cfg['modules']:
            return
        self.covered = False
        self._drop_peeks(self.peeks); self.peeks = []; self.peek_timer.stop()
        self._build()
        if tab and tab in self.cfg['modules']:
            self.show_tab(tab)
        if self.is_open:
            if focus:
                self.activateWindow()
            return
        self.is_open = True; self.wave_timer.stop(); self.alert_timer.stop(); self.marquee_timer.stop()
        self.body.hide(); self.show(); self.come_forward()
        self._animate_between(self.geometry(), self.rect_for(self.open_size()))
        self._refresh_tab()
        self.refresh_addresses()
        # Opened by resting the pointer on it: it closes again when the
        # pointer goes (opened with a click or the keyboard it stays).
        self._by_hover = not focus and tab is None
        if focus:
            self.activateWindow()

    def close_notch(self, animate=True):
        if not self.is_open:
            return
        self.is_open = False; self.pinned = False
        if self.body is not None:
            self.body.hide()
            if getattr(self, 'pin', None) is not None:
                self.pin.setChecked(False)
        page = self.pages.get(self.current_tab())
        if page is not None and hasattr(page, 'hidden'):
            page.hidden()
        if self.cfg['autohide'] == 'always':
            self.autohidden = True
        end = self.rect_for(self.closed_size())
        if animate and self.animations():
            self._animate_between(self.geometry(), end)
        else:
            self.setGeometry(end); self._shape(); self.update()
        self._wave_state()
        if self.covered:
            self.hide()
        self.back_delay.start(700)
        self._lyric_sync_state()

    def _animate_between(self, start, end):
        self._grow = False
        if not self.animations():
            self.setGeometry(end); self._animated(); return
        self._anim_from, self._anim_to = QRect(start), QRect(end)
        self.anim.stop(); self.anim.setStartValue(0.0); self.anim.setEndValue(1.0)
        if self.testAttribute(Qt.WA_TranslucentBackground):
            self.clearMask()
        self.anim.start()

    def _animate(self, value):
        a, b = self._anim_from, self._anim_to; v = float(value)
        self.setGeometry(QRect(int(a.x() + (b.x() - a.x()) * v), int(a.y() + (b.y() - a.y()) * v),
                               int(a.width() + (b.width() - a.width()) * v), int(a.height() + (b.height() - a.height()) * v)))
        if not self.testAttribute(Qt.WA_TranslucentBackground):
            self._shape()
        self.update()

    def _animated(self):
        self._grow = False
        self.place()
        if not self.is_open:
            self._alert_state()                 # 1.2.3: the running text goes on
        if self.is_open and self.body is not None:
            self.body.setGeometry(self.rect().adjusted(self.s(14), self.s(8), -self.s(14), -self.s(12)))
            self.body.show()
            page = self.pages.get(self.current_tab())
            if page is not None and hasattr(page, 'focus'):
                page.focus()
            # 1.2.7: the chosen tab is in view (the row is laid out only now).
            b = self.tab_buttons.get(self.current_tab())
            if b is not None:
                QTimer.singleShot(0, lambda b=b: (self.tab_scroll.ensureWidgetVisible(b, self.s(36), 0), self._tab_arrows()))
        self.update()

    def _maybe_close(self):
        if not self.is_open or self.pinned or self.underMouse():
            return
        focus = QApplication.focusWidget()
        if isinstance(focus, (QLineEdit, QSpinBox, QPlainTextEdit)) and focus.window() is self and self.isActiveWindow():
            return
        if QApplication.activePopupWidget() is not None:
            return
        self.close_notch()

    def _autohide_again(self):
        if self.cfg['autohide'] == 'always' and not self.is_open and not self.underMouse():
            self.autohidden = True; self.place(); self.update()

    # ------------------------------------------------------------ events
    def enterEvent(self, e):
        self.close_delay.stop(); self.hide_delay.stop()
        if self.handle_only():
            if not self.tucked:
                self.autohidden = False; self.place(); self.update()
        elif not self.is_open and not self.peeks and self.cfg.get('open_on') == 'hover' and not self.dragging_window():
            self.open_delay.start(260)
        super().enterEvent(e)

    def dragging_window(self):
        """A window is being dragged to Snap Zones: the notch stays closed."""
        snap = self.extras.get('snap')
        return bool(snap is not None and getattr(snap, 'pressed', False))

    def leaveEvent(self, e):
        self.open_delay.stop()
        if self.is_open:
            self.close_delay.start(650)
        elif self.cfg['autohide'] == 'always':
            self.hide_delay.start(1500)
        if not self.is_open:
            self.back_delay.start(900)
        super().leaveEvent(e)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton and not self.is_open:
            if self.handle_only():
                self.tucked = False; self.autohidden = False; self.place(); self.update(); return
            for item in list(self.peeks):
                for rect, callback in item.get('buttons') or []:
                    if rect.contains(QPointF(e.pos())):
                        self.peeks.remove(item); self.place(); self.update()
                        try:
                            callback()
                        except Exception:
                            pass
                        return
                if item.get('rect') is not None and item['rect'].contains(QPointF(e.pos())):
                    self.peeks.remove(item); self.place(); self.update()
                    if item.get('on_click'):
                        try:
                            item['on_click']()
                        except Exception:
                            pass
                    return
            self.open_delay.stop(); self.open(focus=True)
            return
        if e.button() == Qt.RightButton and not self.is_open:
            self._closed_menu(e.globalPos())
            return
        super().mousePressEvent(e)

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.RightButton and not self.is_open:
            self.tuck(); return
        super().mouseDoubleClickEvent(e)

    def tuck(self):
        """A thin handle only, until it is clicked (double right-click)."""
        self.tucked = True; self._drop_peeks(self.peeks); self.peeks = []; self.place(); self.update()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.close_notch(); return
        super().keyPressEvent(e)

    def changeEvent(self, e):
        if e.type() == QEvent.ActivationChange and self.is_open and not self.isActiveWindow() and not self.underMouse():
            self.close_delay.start(400)
        super().changeEvent(e)

    def _closed_menu(self, pos):
        m = QMenu(self)
        m.addAction(QIcon.fromTheme('go-home'), _('Open Eduka-Norra'), lambda: self.open(focus=True))
        # 1.2.3: the country and the internet address (the network page has more).
        line = self.place_line()
        if line:
            flag = QIcon(self.flag_pixmap()) if (self.place_info or {}).get('cc') else QIcon.fromTheme('network-workgroup')
            target = 'network' if self.module_on('network') else ''
            m.addAction(flag, line, (lambda: self.open(focus=True, tab='network')) if target else (lambda: None))
            ip = self.address_text()
            if ip:
                m.addAction(QIcon.fromTheme('edit-copy'), _('Copy the internet address'),
                            lambda: QApplication.clipboard().setText(ip))
            m.addSeparator()
        if self.timer.active():
            m.addAction(_('Pause the timer') if self.timer.running else _('Go on with the timer'), self.timer.toggle)
            m.addAction(_('Stop the timer'), self.timer.reset)
        m.addAction(QIcon.fromTheme('go-up'), _('Tuck away (double right-click)'), self.tuck)
        m.addSeparator()
        m.addAction(QIcon.fromTheme('preferences-system'), _('Eduka-Norra settings…'), lambda: self.settings_requested.emit('notch'))
        m.exec_(pos)

    def dragEnterEvent(self, e):
        if e.mimeData().hasUrls() and self.module_on('shelf'):
            e.acceptProposedAction(); self._drag_over = True; self.update()
            if self.is_open:
                self.show_tab('shelf')
            else:
                self.open(tab='shelf')
        else:
            e.ignore()

    def dragMoveEvent(self, e):
        if e.mimeData().hasUrls():
            e.acceptProposedAction()

    def dragLeaveEvent(self, e):
        self._drag_over = False; self.update()
        super().dragLeaveEvent(e)

    def dropEvent(self, e):
        self._drag_over = False
        paths = [u.toLocalFile() for u in e.mimeData().urls() if u.isLocalFile() and u.toLocalFile()]
        if paths:
            self.add_to_shelf(paths); e.acceptProposedAction()
        self.update()

    def add_to_shelf(self, paths):
        shelf = [p for p in nd.load('shelf', []) if isinstance(p, str)]
        for path in paths:
            if path not in shelf:
                shelf.insert(0, path)
        nd.save('shelf', shelf[:60])
        if self.is_open:
            self.show_tab('shelf')
        else:
            self.open(tab='shelf')
        page = self.pages.get('shelf')
        if page is not None:
            page.refresh()

    # ------------------------------------------------------------ the open notch
    def _build(self):
        if self.body is not None:
            return
        self.body = QWidget(self); self.body.setObjectName('notchBody')
        v = QVBoxLayout(self.body); v.setContentsMargins(self.s(4), self.s(2), self.s(4), self.s(2)); v.setSpacing(self.s(8))
        head = QHBoxLayout(); head.setSpacing(self.s(2))
        tabs = QWidget(); tl = QHBoxLayout(tabs); tl.setContentsMargins(0, 0, 0, 0); tl.setSpacing(self.s(2))
        tl.setSizeConstraint(QHBoxLayout.SetMinAndMaxSize)
        group = QButtonGroup(self.body); group.setExclusive(True)
        for key, title, icon, _g, _on in MODULES:
            b = QToolButton(); b.setObjectName('notchTab'); b.setCheckable(True)
            b.setProperty('eduka_icon', icon)
            b.setIcon(self.themed_icon(icon))
            b.setIconSize(QSize(self.s(16), self.s(16))); b.setToolButtonStyle(Qt.ToolButtonIconOnly)
            b.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
            b.setToolTip(_(title)); b.setAccessibleName(_(title)); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, k=key: self.show_tab(k))
            b.setVisible(self.tab_visible(key))
            if key in ACTION_TABS:
                b.setCheckable(False)              # 1.2.7: it opens Eduka-Settings
            group.addButton(b); tl.addWidget(b); self.tab_buttons[key] = b
        tl.addStretch(1)
        scroll = _TabStrip(); scroll.setWidget(tabs); scroll.setWidgetResizable(True); scroll.setFrameShape(0)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff); scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setFixedHeight(self.s(34)); self.tab_scroll = scroll
        # 1.2.7: with many modules the row is longer than the notch: arrows
        # at both ends move it (the wheel too).
        self.tab_left = self._icon_button('go-previous', _('More tabs'))
        self.tab_right = self._icon_button('go-next', _('More tabs'))
        for b, way in ((self.tab_left, -1), (self.tab_right, 1)):
            b.setFixedWidth(self.s(22)); b.clicked.connect(lambda _c=False, w=way: self._scroll_tabs(w))
        bar = scroll.horizontalScrollBar()
        bar.rangeChanged.connect(lambda *_a: self._tab_arrows()); bar.valueChanged.connect(lambda *_a: self._tab_arrows())
        head.addWidget(self.tab_left); head.addWidget(scroll, 1); head.addWidget(self.tab_right)
        self._tab_arrows()
        self.pin = self._icon_button('window-pin', _('Keep Eduka-Norra open'), checkable=True)
        self.pin.toggled.connect(lambda on: setattr(self, 'pinned', on))
        gear = self._icon_button('preferences-system', _('Eduka-Norra settings'))
        gear.clicked.connect(lambda: (self.close_notch(), self.settings_requested.emit('notchfeatures')))
        close = self._icon_button('window-close', _('Close'))
        close.clicked.connect(self.close_notch)
        for b in (self.pin, gear, close):
            head.addWidget(b)
        v.addLayout(head)
        self.stack = QStackedWidget(); v.addWidget(self.stack, 1)
        self.body.setStyleSheet(self.qss()); self.body.hide()
        self.show_tab(self.first_tab() or 'dashboard')

    def tab_visible(self, key):
        """A module that is switched on (Faith: only with a religion chosen)."""
        return key in self.cfg['modules'] and (key != 'faith' or bool(self.cfg.get('religions')))

    def first_tab(self):
        return next((k for k in self.cfg['modules'] if self.tab_visible(k) and k not in ACTION_TABS), '')

    def tab_title(self, key):
        """The name on a tab; Faith shows the religion when only one is chosen."""
        if key == 'faith' and len(self.cfg.get('religions') or []) == 1:
            try:
                import eduka_religion
                return _(eduka_religion.name(self.cfg['religions'][0]))
            except Exception:
                pass
        return _(MODULE_NAMES.get(key, key))

    def themed_icon(self, name, fallback='applications-other'):
        """An icon of the icon theme; 1.2.3: on the dark looks (black, dark
        glass, dark theme) a dark one-color icon is drawn in the light text
        color (it was nearly invisible); colored icons stay as they are."""
        icon = QIcon.fromTheme(name, QIcon.fromTheme(fallback))
        if self.is_light() or icon.isNull():
            return icon
        pix = icon.pixmap(QSize(self.s(16), self.s(16)))
        img = pix.toImage().convertToFormat(QImage.Format_ARGB32)
        seen = dark = colored = light = 0
        step = max(1, img.width() // 16)
        for y in range(0, img.height(), step):
            for x in range(0, img.width(), step):
                c = img.pixelColor(x, y)
                if c.alpha() < 90:
                    continue
                seen += 1
                if c.hsvSaturation() > 100 and c.value() > 140:
                    colored += 1                 # a vivid color (not the dark slate of Papirus)
                if c.value() < 120:
                    dark += 1
                elif c.value() > 200:
                    light += 1
        if not seen or colored > seen * 0.2 or dark < seen * 0.55:
            return icon
        if light > seen * 0.08:
            # 1.2.7: a dark badge with a light sign on it (the dots of Apps,
            # the heart of Faith): one flat color hid the sign, so the two
            # tones change places: the badge light, the sign dark.
            fg = QColor(self.palette_colors()[1])
            back = QColor(self.palette_colors()[0].color())
            if not back.isValid() or back.alpha() == 0 or back.lightness() > 128:
                back = QColor('#1f2933')
            out = QImage(img)
            for y in range(out.height()):
                for x in range(out.width()):
                    c = out.pixelColor(x, y)
                    if c.alpha() == 0:
                        continue
                    v = c.valueF()
                    out.setPixelColor(x, y, QColor.fromRgbF(fg.redF() * (1 - v) + back.redF() * v,
                                                            fg.greenF() * (1 - v) + back.greenF() * v,
                                                            fg.blueF() * (1 - v) + back.blueF() * v, c.alphaF()))
            swapped = QPixmap.fromImage(out); swapped.setDevicePixelRatio(pix.devicePixelRatio())
            return QIcon(swapped)
        tinted = QPixmap(pix.size()); tinted.setDevicePixelRatio(pix.devicePixelRatio()); tinted.fill(Qt.transparent)
        p = QPainter(tinted); p.drawPixmap(0, 0, pix)
        p.setCompositionMode(QPainter.CompositionMode_SourceIn); p.fillRect(tinted.rect(), self.palette_colors()[1]); p.end()
        return QIcon(tinted)

    def _tint_icons(self):
        for b in list(self.tab_buttons.values()) + list(getattr(self, '_head_buttons', [])):
            name = b.property('eduka_icon')
            if name:
                b.setIcon(self.themed_icon(str(name)))
        self._badge_tab()

    def set_unread(self, count):
        """1.2.8: the unread notifications (Eduka-Panel counts them) as a red
        dot with the number on the Notifications tab, while the bell of the
        panel steps aside for Eduka-Norra."""
        count = max(0, int(count or 0))
        if count != getattr(self, '_unread', 0):
            self._unread = count
            self._badge_tab()
        page = self.pages.get('notifications')
        if page is not None and self.is_open and self.current_tab() == 'notifications':
            page.refresh()

    def _badge_tab(self):
        b = getattr(self, 'tab_buttons', {}).get('notifications')
        if b is None or not b.property('eduka_icon'):
            return
        icon = self.themed_icon(str(b.property('eduka_icon')))
        count = getattr(self, '_unread', 0)
        if count:
            size = b.iconSize() if b.iconSize().width() > 0 else QSize(self.s(16), self.s(16))
            pix = icon.pixmap(size)
            ratio = pix.devicePixelRatio() or 1
            w = pix.width() / ratio
            p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
            d = max(8.0, w * 0.62)
            r = QRectF(w - d, 0, d, d)
            p.setPen(Qt.NoPen); p.setBrush(QColor('#e5484d')); p.drawEllipse(r)
            f = QFont(self.font()); f.setPixelSize(max(6, int(d * 0.7))); f.setBold(True); p.setFont(f)
            p.setPen(QColor('#ffffff')); p.drawText(r, Qt.AlignCenter, str(count) if count < 10 else '9+'); p.end()
            icon = QIcon(pix)
        b.setIcon(icon)
        text = _('Notifications')
        b.setToolTip(text + (f' ({count})' if count else ''))

    def _scroll_tabs(self, way):
        bar = self.tab_scroll.horizontalScrollBar()
        step = max(self.s(120), self.tab_scroll.viewport().width() * 2 // 3)
        target = max(bar.minimum(), min(bar.maximum(), bar.value() + way * step))
        if self.animations():
            from PyQt5.QtCore import QPropertyAnimation
            anim = QPropertyAnimation(bar, b'value', self); anim.setDuration(220)
            anim.setStartValue(bar.value()); anim.setEndValue(target); anim.setEasingCurve(QEasingCurve.OutCubic)
            anim.start(QPropertyAnimation.DeleteWhenStopped)
        else:
            bar.setValue(target)

    def _tab_arrows(self):
        bar = self.tab_scroll.horizontalScrollBar()
        more = bar.maximum() > 0
        self.tab_left.setVisible(more); self.tab_right.setVisible(more)
        self.tab_left.setEnabled(bar.value() > bar.minimum()); self.tab_right.setEnabled(bar.value() < bar.maximum())

    def _icon_button(self, icon, tip, checkable=False):
        b = QToolButton(); b.setObjectName('notchIcon'); b.setCheckable(checkable)
        b.setProperty('eduka_icon', icon); self.__dict__.setdefault('_head_buttons', []).append(b)
        b.setIcon(self.themed_icon(icon)); b.setIconSize(QSize(self.s(16), self.s(16)))
        b.setToolTip(tip); b.setAccessibleName(tip); b.setCursor(Qt.PointingHandCursor); b.setFixedSize(self.s(30), self.s(30))
        return b

    def current_tab(self):
        return next((k for k, b in self.tab_buttons.items() if b.isChecked()), '')

    def show_tab(self, key):
        if self.body is None or key not in MODULE_NAMES:
            return
        if key in ACTION_TABS:
            # 1.2.7: Control and Settings open Eduka-Settings.
            self.close_notch()
            self.settings_requested.emit(ACTION_TABS[key])
            return
        cur = self.current_tab()
        old = self.pages.get(cur)
        if old is not None and hasattr(old, 'hidden') and cur != key:
            old.hidden()
        if key not in self.pages:
            import eduka_notch_modules as mods
            page = mods.create(key, self)
            self.pages[key] = page; self.stack.addWidget(page)
        self.stack.setCurrentWidget(self.pages[key])
        if self.is_open and cur and cur != key and self.animations():
            self._fade_in(self.pages[key])
        if self.is_open:
            self._by_hover = False             # a tab was chosen: it stays open
        for k, b in self.tab_buttons.items():
            b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon if k == key else Qt.ToolButtonIconOnly)
            b.setText(self.tab_title(k).replace('&', '&&') if k == key else '')
        self.tab_buttons[key].setChecked(True)
        QTimer.singleShot(0, lambda b=self.tab_buttons[key]: self.tab_scroll.ensureWidgetVisible(b, self.s(36), 0))
        self._refresh_tab()
        self._lyric_sync_state()

    def _fade_in(self, page):
        """1.2.3: a tab that is chosen fades in (170 ms; off with the
        animations of Eduka-Norra and in Eduka-Low-Theme)."""
        from PyQt5.QtCore import QPropertyAnimation
        from PyQt5.QtWidgets import QGraphicsOpacityEffect
        old = page.graphicsEffect()
        if isinstance(old, QGraphicsOpacityEffect):
            return                             # still fading in
        effect = QGraphicsOpacityEffect(page); effect.setOpacity(0.0); page.setGraphicsEffect(effect)
        fade = QPropertyAnimation(effect, b'opacity', page); fade.setDuration(170)
        fade.setStartValue(0.0); fade.setEndValue(1.0); fade.setEasingCurve(QEasingCurve.OutCubic)
        fade.finished.connect(lambda: page.setGraphicsEffect(None))
        fade.start(QPropertyAnimation.DeleteWhenStopped)

    def _refresh_tab(self):
        page = self.pages.get(self.current_tab())
        if page is not None and hasattr(page, 'refresh'):
            page.refresh()

    # ------------------------------------------------------------ music, timer, calendar
    def _media_changed(self, _players):
        self._wave_state()
        p = self.media.playing() or self.media.current()
        if p and self.cfg.get('lyrics') and (self.module_on('music') or self.cfg.get('lyrics_closed')):
            self.fetch_lyrics(p)
        self._lyric_sync_state()
        if self.is_open:
            if self.current_tab() in ('music', 'dashboard'):
                self._refresh_tab()
        else:
            self.place(); self.update()

    def _lyrics_wanted(self):
        """Lyrics show now when the song has them: the music page is open,
        or the line of the lyrics runs in the closed pill."""
        if not self.cfg.get('lyrics'):
            return False
        return (self.is_open and self.current_tab() == 'music') or bool(self.cfg.get('lyrics_closed') and self.cfg.get('song_under'))

    def _lyrics_shown(self):
        return bool(self.lyrics.get('lines')) and self._lyrics_wanted()

    def lyrics_for(self, player):
        """True when the lyrics in hand are those of the song of `player`
        (1.2.10: another player's song never shows them)."""
        return bool(player) and self.lyrics.get('key') == f"{player.get('artist', '')}|{player.get('title', '')}"

    def _lyric_sync_state(self):
        on = self._lyrics_shown() and self.media.playing() is not None
        # 1.2.10: the start of a song is followed closely as soon as lyrics
        # would show, also while they are still being looked up.
        self.media.precise = self._lyrics_wanted() and self.media.playing() is not None
        if on and not self.lyric_sync.isActive():
            self.lyric_sync.start(); self.media.sync_position()
        elif not on and self.lyric_sync.isActive():
            self.lyric_sync.stop()
        if on and not self.lyric_line.isActive():
            self._schedule_lyric_line()
        elif not on:
            self.lyric_line.stop()

    def _schedule_lyric_line(self):
        """Wake up when the next line of the lyrics starts."""
        self.lyric_line.stop()
        p = self.media.playing()
        lines = self.lyrics.get('lines') or []
        if p is None or not lines or not self._lyrics_shown():
            return
        import eduka_lyrics
        pos = self.lyric_position(p)
        i = eduka_lyrics.line_at(lines, pos)
        if i + 1 >= len(lines):
            return
        wait = (lines[i + 1][0] - eduka_lyrics.LEAD - pos) / max(0.25, float(p.get('rate') or 1.0))
        self.lyric_line.start(int(max(0.0, min(wait, 30.0)) * 1000) + 6)

    def _lyric_line_due(self):
        if self.is_open:
            page = self.pages.get('music')
            if page is not None and self.current_tab() == 'music':
                page.tick()
        elif not self.handle_only():
            self._marquee_follow()
        self._schedule_lyric_line()

    def _lyric_sync(self):
        if self._lyrics_shown() and self.media.playing() is not None:
            self.media.sync_position()
        else:
            self.lyric_sync.stop()

    def _position_synced(self):
        page = self.pages.get('music')
        if page is not None and self.is_open and self.current_tab() == 'music':
            page.tick()
        if self.media.precise:
            self._schedule_lyric_line()

    LYRIC_JOBS = 3            # 1.2.10: songs looked up at the same time, at most

    def fetch_lyrics(self, player):
        """The synced lyrics of the song that plays (eduka_lyrics: Lyrica,
        then LRCLIB); an answer for an older song is not shown (1.2.2).
        1.2.10: a new song is looked up at once (before, it waited until the
        song before was found, up to a minute on a slow network: a short
        change of the artist's name hid the lyrics that long); the answer
        of the older one still goes to the cache."""
        artist, title = player.get('artist', ''), player.get('title', '')
        key = f'{artist}|{title}'
        if not title or key == self.lyrics['key']:
            return
        self.lyrics.update(key=key, lines=[], plain='', busy=True, offset=0.0, source='', song=(artist, title))
        jobs = self.lyrics.setdefault('jobs', set())
        if key in jobs:
            return                          # already asked: it shows when it comes
        if len(jobs) >= self.LYRIC_JOBS:
            self.lyrics['pending'] = dict(player); return
        jobs.add(key)
        album, length, server = player.get('album', ''), float(player.get('length') or 0), self.cfg.get('lyrics_server', '')

        def work():
            import eduka_lyrics
            return eduka_lyrics.fetch(artist, title, album, length, server, self.cfg.get('lyrics_netease', True))

        def done(res):
            jobs.discard(key)
            pending = self.lyrics.get('pending')
            if pending is not None and len(jobs) < self.LYRIC_JOBS:
                self.lyrics['pending'] = None
                if f"{pending.get('artist', '')}|{pending.get('title', '')}" == self.lyrics['key']:
                    self.lyrics['key'] = ''            # its turn now
                    self.fetch_lyrics(pending)
            if self.lyrics['key'] != key:
                return                              # another song plays now
            self.lyrics['busy'] = False
            if isinstance(res, dict):
                self.lyrics['lines'] = list(res.get('lines') or [])
                self.lyrics['plain'] = str(res.get('plain') or '')
                self.lyrics['offset'] = float(res.get('offset') or 0.0)
                self.lyrics['source'] = str(res.get('source') or '')
                if res.get('retry'):
                    self._lyrics_retry(key)
            self._lyric_sync_state()
            page = self.pages.get('music')
            if page is not None and self.is_open:
                page.refresh()
            if not self.is_open:
                self.place(); self.update()
        run_in_thread(self, work, done)

    def _lyrics_retry(self, key):
        """No lyrics server answered (no internet yet, a slow network): ask
        again after 20, 40 and 80 seconds while the same song plays (1.2.3;
        before, the song stayed without lyrics)."""
        tries = self.lyrics.get('tries', {})
        n = tries.get(key, 0)
        if n >= 3:
            return
        tries = {key: n + 1}; self.lyrics['tries'] = tries

        def again():
            p = self.media.playing() or self.media.current()
            if p and self.lyrics['key'] == key and not self.lyrics['lines'] and not self.lyrics['busy'] \
                    and f"{p.get('artist', '')}|{p.get('title', '')}" == key:
                self.lyrics['key'] = ''
                self.fetch_lyrics(p)
        QTimer.singleShot(20000 * (2 ** n), again)

    def move_lyrics(self, seconds):
        """Lines earlier (negative) or later, remembered for the song."""
        artist, title = self.lyrics.get('song') or ('', '')
        if not self.lyrics.get('lines'):
            return
        self.lyrics['offset'] = max(-30.0, min(30.0, float(self.lyrics.get('offset', 0.0)) + seconds))
        try:
            import eduka_lyrics
            eduka_lyrics.set_offset(artist, title, self.lyrics['offset'])
        except Exception:
            pass
        self._schedule_lyric_line()

    def position_of(self, player):
        return MediaWatch.estimate(player)

    def lyric_position(self, player):
        """Where the song is for its lyrics (with the chosen shift)."""
        return self.position_of(player) - float(self.lyrics.get('offset') or 0.0)

    def current_lyric(self, player):
        """The line sung now. 1.2.10: an empty line (it ends the one before)
        keeps that line when the next one comes within eight seconds; the
        pill no longer goes to the title and back between two lines."""
        lines = self.lyrics.get('lines') or []
        import eduka_lyrics
        return eduka_lyrics.line_shown(lines, self.lyric_position(player))

    def _timer_changed(self):
        page = self.pages.get('timer')
        if self.is_open and page is not None and self.current_tab() == 'timer':
            page.refresh()
        elif not self.is_open and self.isVisible():
            if self.closed_size().width() != self.width() and not self.peeks:
                self.place()
            self.update()

    def _timer_finished(self, title, text):
        self.chime()
        if self.is_open:
            self._refresh_tab(); return
        # Shown even over a presentation: the class must see it.
        self.take_notification(title, text, 'chronometer', lambda: self.open(focus=True, tab='timer'), 7, force=True)

    def chime(self, times=2):
        if self.cfg.get('chime') and self.helpers.get('chime'):
            try:
                self.helpers['chime'](times)
            except Exception:
                pass

    def next_event(self, within_days=2):
        """(start, event) of the next timed calendar event, or None."""
        now = dt.datetime.now()
        best = None
        for start, _end, e in nd.occurrences(self.all_events(), now.date(), now.date() + dt.timedelta(days=within_days)):
            if isinstance(start, dt.datetime) and start >= now and (best is None or start < best[0]):
                best = (start, e)
        return best

    def all_events(self):
        events = list(self.events)
        try:
            from eduka_common import read_agenda
            events += nd.agenda_events(read_agenda())
        except Exception:
            pass
        return events

    def refresh_calendars(self, force=False):
        sources = [x.strip() for x in self.cfg['calendars'].splitlines() if x.strip()]
        if not sources:
            self.events = []; return
        if self._ics_busy or (not force and time.time() - self._service_state['ics'] < 1800):
            return
        self._ics_busy = True; self._service_state['ics'] = time.time()

        def load():
            out = []
            for src in sources[:10]:
                out += nd.parse_ics(nd.fetch_ics(src))
            return out

        def done(res):
            self._ics_busy = False
            if isinstance(res, list):
                self.events = res
                page = self.pages.get('calendar')
                if page is not None and self.is_open:
                    page.refresh()
        run_in_thread(self, load, done)

    # ------------------------------------------------------------ services (every 30 s)
    def _services(self):
        if not self.cfg.get('enabled'):
            return
        st = self._service_state
        now = dt.datetime.now()
        idle = nd.idle_seconds()
        if self.module_on('screentime'):
            gone = time.time() - st['screen']
            if gone > 0 and (idle is None or idle < 120):
                program = ''
                if self.panel is not None and hasattr(self.panel, 'active_program'):
                    program = self.panel.active_program()[1]
                nd.add_screen_time(min(gone, 60), program)
        st['screen'] = time.time()
        if time.time() - self._place_time > 6 * 3600:
            self.refresh_place()
        if self.cfg.get('greetings') and (idle is None or idle < 600) and not self.covered:
            self.greet(now)
        if self.cfg.get('edu_news') and (idle is None or idle < 600):
            self.edu_news(now)
        if self.module_on('todo') and (self.cfg['todo_remind'] or self.cfg['todo_autotick']):
            changed = False
            for t in list(self.todos):
                when = nd.due_datetime(t['due'])
                if t['done'] or when is None:
                    continue
                if self.cfg['todo_remind'] and len(t['due']) > 10 and when <= now and t.get('fired') != t['due']:
                    t['fired'] = t['due']; changed = True
                    self.take_notification(_('To-do'), t['text'], 'view-task', lambda: self.open(focus=True, tab='todo'),
                                           8, force=True)
                    self.chime(1)
                if self.cfg['todo_autotick'] and when + dt.timedelta(hours=1) < now:
                    self.tick_todo(t, quiet=True); changed = True
            if changed:
                nd.save_todos(self.todos)
        if self.module_on('calendar') or 'event' in (self.cfg['left'], self.cfg['right']):
            self.refresh_calendars()
            if self.cfg['event_remind']:
                nxt = self.next_event(1)
                if nxt:
                    mins = (nxt[0] - now).total_seconds() / 60
                    key = nxt[0].strftime('%Y-%m-%d %H:%M') + nxt[1].get('title', '')
                    if 0 <= mins <= self.cfg['event_remind'] and st.get('event') != key:
                        st['event'] = key
                        self.take_notification(_('In {n} min').replace('{n}', str(int(round(mins)))) + ': '
                                               + nxt[1].get('title', ''), nxt[1].get('place', ''), 'x-office-calendar',
                                               lambda: self.open(focus=True, tab='calendar'), 10, force=True)
        if self.module_on('health'):
            active = idle is None or idle < 300
            for key, minutes, title, text, icon in (
                    ('water', self.cfg['water_every'], _('Drink some water'), _('A glass of water keeps the head clear.'), 'emblem-favorite'),
                    ('break', self.cfg['break_every'], _('Time to stand up'), _('Stretch and walk for a minute.'), 'user-idle'),
                    ('eyes', 20 if self.cfg['eyes'] else 0, _('Rest the eyes'),
                     _('Look at something 6 metres away for 20 seconds.'), 'view-visible')):
                if not active:
                    st[key] = time.time()
                elif minutes and time.time() - st[key] >= minutes * 60:
                    st[key] = time.time()
                    self.take_notification(title, text, icon, lambda: self.open(focus=True, tab='health'), 8)
        if self.cfg['hourly_chime'] and now.minute == 0 and st['chimed'] != now.strftime('%Y-%m-%d %H') and (idle or 0) < 600:
            st['chimed'] = now.strftime('%Y-%m-%d %H')
            if not self.helpers.get('dnd', lambda: False)():
                self.chime(1)
        if self.cfg['system_summary'] and time.time() - st['summary'] >= self.cfg['system_summary'] * 60:
            st['summary'] = time.time()
            mem = nd.memory_use(); temp = nd.cpu_temperature()
            parts = [_('Processor') + f' {round(self.cpu_percent())}%']
            if mem:
                parts.append(_('Memory') + f' {round(mem[0] * 100)}%')
            if temp:
                parts.append(f'{round(temp)}°C')
            self.take_notification(_('System'), ' · '.join(parts), 'computer', lambda: self.open(focus=True, tab='system'), 6)
        if self.module_on('currency') and self.cfg['currency_auto'] and time.time() - st['rates'] > 6 * 3600:
            st['rates'] = time.time()
            rates = nd.read_rates()
            if not rates or time.time() - float(rates.get('fetched', 0)) > 20 * 3600:
                run_in_thread(self, nd.fetch_rates, lambda _r: None)
        self._norra_services(now, idle)
        self._away(idle, now)

    # ------------------------------------------------------------ 1.2.7: reminders of Eduka-Norra
    def remind(self, title, text, icon, tab=None, seconds=10, color=None):
        """A reminder of the calendar, a holiday or a religion: in Eduka-Norra,
        or (Eduka-Settings: "Reminders also as notifications of the desktop")
        as a notification of the desktop, which also stays in the history of
        Eduka-Panel (and shows in Eduka-Norra from there, once)."""
        if self.cfg.get('calendar_desktop'):
            try:
                import eduka_ipc
                if eduka_ipc.notify(title, text, icon, 'Eduka-Norra'):
                    return True
            except Exception:
                pass
        on_click = (lambda t=tab: self.open(focus=True, tab=t)) if tab and self.module_on(tab) else None
        return self.take_notification(title, text, icon, on_click, seconds, force=True, color=color)

    def _faith_services(self, now):
        """1.2.7: the prayer and worship times of the chosen religions: a
        reminder some minutes before (Eduka-Settings) and at the time, with
        a sound (one's own sound file for the call to prayer, or the chime)."""
        st = self._service_state
        if not self.cfg.get('religions') or not self.cfg.get('faith_remind'):
            return
        import eduka_religion as rel
        day = now.date()
        if st.get('faith_day') != day:
            loc = rel.location(self.helpers.get('weather', lambda: None)(), self.place_info)
            items = []
            for rid in self.cfg['religions']:
                items += [(rid, x) for x in rel.schedule(rid, self.cfg, day, loc) if x['remind']]
            st['faith_day'], st['faith_items'], st['faith_done'] = day, items, set()
        ahead = dt.timedelta(minutes=int(self.cfg.get('faith_remind_minutes', 10) or 0))
        for rid, x in st['faith_items']:
            for when, kind in ((x['time'] - ahead, 'soon'), (x['time'], 'now')):
                if kind == 'soon' and not ahead:
                    continue
                key = (rid, x['key'], kind)
                if key in st['faith_done'] or not when <= now < when + dt.timedelta(minutes=2):
                    continue
                st['faith_done'].add(key)
                name = _(x['name'])
                if kind == 'soon':
                    title = _('{name} in {n} minutes').replace('{name}', name).replace('{n}', str(ahead.seconds // 60))
                else:
                    title = f"{name} — {x['time']:%H:%M}"
                    if self.cfg.get('faith_sound'):
                        self._faith_sound(rid)
                self.remind(title, _(rel.name(rid)), rel.icon(rid), 'faith', 15 if kind == 'now' else 10,
                            color=rel.color(rid))

    def _faith_sound(self, rid):
        path = str(self.cfg.get('faith_audio') or '')
        if rid == 'islam' and path and os.path.isfile(path) and not os.path.islink(path):
            for cmd in (['pw-play', path], ['paplay', path], ['mpv', '--no-video', '--really-quiet', path]):
                if shutil.which(cmd[0]):
                    run_detached(cmd)
                    return
        chime = self.helpers.get('chime')
        if chime is not None:
            try:
                chime(times=2)
            except Exception:
                pass

    @staticmethod
    def _once_today(key):
        """True the first time today for this account: kept in the cache, so
        logging out and in again does not repeat a once-a-day reminder (1.2.7)."""
        today = dt.date.today().isoformat()
        path = nd.CACHE_DIR/'reminded.json'
        data = nd.read_json(path, {})
        if data.get(key) == today:
            return False
        data = {k: v for k, v in data.items() if v == today}
        data[key] = today
        try:
            nd.CACHE_DIR.mkdir(parents=True, exist_ok=True)
            nd.write_json(path, data)
        except OSError:
            pass
        return True

    def _norra_services(self, now, idle):
        st = self._service_state
        today = now.strftime('%Y-%m-%d')
        try:
            self._faith_services(now)
        except Exception:
            pass
        # Bedtime: half an hour before, once a day.
        bed = self.cfg.get('bedtime') or ''
        if bed:
            try:
                at = dt.datetime.combine(now.date(), dt.time(int(bed[:2]), int(bed[3:5])))
            except ValueError:
                at = None
            if at is not None and dt.timedelta(0) <= at - now <= dt.timedelta(minutes=30) and st.get('bedtime') != today:
                st['bedtime'] = today
                if self._once_today('bedtime'):
                    self.remind(_('Bedtime in half an hour'), _('Save your work and put the screen away soon. Sleep well!'),
                                'weather-clear-night', 'progress')
        # A holiday (or holy day) tomorrow: in the evening before, once.
        if self.cfg.get('holiday_remind') and now.hour >= 17 and st.get('holiday_eve') != today:
            tomorrow = now.date() + dt.timedelta(days=1)
            names = [self.holiday_name(h) for h in self.holidays_on(tomorrow)] if self.cfg.get('holidays') else []
            try:
                import eduka_religion
                names += [d['name'] for d in eduka_religion.days_on(self.cfg, tomorrow) if d.get('remind', True)]
            except Exception:
                pass
            st['holiday_eve'] = today
            if names and self._once_today('holiday_eve'):
                self.remind(_('Tomorrow: {name}').replace('{name}', ', '.join(dict.fromkeys(names))), '',
                            'x-office-calendar', 'calendar', 12, color='#f08c2e')
        # GitHub: pull requests that wait for a review (every ten minutes).
        if self.module_on('github') and self.cfg.get('github_remind') and time.time() - st.get('github', 0) > 600 \
                and (idle is None or idle < 1800) and not st.get('github_busy'):
            import eduka_norra_ai as nai
            key = nai.read_key('github')
            if key:
                st['github'] = time.time(); st['github_busy'] = True

                def work():
                    import eduka_norra_dev as dev
                    return dev.github_reviews(key)

                def done(res):
                    st['github_busy'] = False
                    items, err = res if isinstance(res, tuple) else ([], 'offline')
                    if err:
                        return
                    seen = st.setdefault('github_seen', None)
                    keys = {f"{i['repo']}#{i['number']}" for i in items}
                    if seen is not None:
                        for i in items:
                            if f"{i['repo']}#{i['number']}" not in seen:
                                self.take_notification(_('Review requested: {repo}').replace('{repo}', f"{i['repo']}#{i['number']}"),
                                                       i['title'], 'vcs-pull-request',
                                                       lambda: self.open(focus=True, tab='github'), 10, force=True,
                                                       color='#24292f')
                    st['github_seen'] = keys
                run_in_thread(self, work, done)

    def _away(self, idle, now):
        st = self._service_state
        if self.module_on('away') and self.cfg['shutdown_time'] and now.strftime('%H:%M') == self.cfg['shutdown_time'] \
                and st['shutdown_done'] != now.strftime('%Y-%m-%d'):
            st['shutdown_done'] = now.strftime('%Y-%m-%d')
            self.countdown(self.cfg['shutdown_action'])
            return
        # A film or a presentation on the whole screen, or music, is no
        # absence (nobody touches the keys while watching).
        if not self.module_on('away') or not self.cfg['away_minutes'] or idle is None or self.covered \
                or self.media.playing() is not None:
            st['away_warned'] = False
            return
        if idle >= self.cfg['away_minutes'] * 60:
            if not st['away_warned']:
                st['away_warned'] = True
                self.countdown(self.cfg['away_action'], away=True)
        else:
            st['away_warned'] = False

    def countdown(self, action, seconds=60, away=False):
        """A minute of warning in the notch, then the action; a click stops
        it (for Away, so does coming back)."""
        import eduka_notch_extras as ex
        old = self.extras.get('countdown')
        if old is not None:
            old.stop()
        self.extras['countdown'] = ex.Countdown(self, action, seconds, away=away)

    def tick_todo(self, t, quiet=False):
        t['done'] = True
        if t.get('repeat') and t.get('due') and t in self.todos:
            nxt = dict(t, done=False, due=nd.next_due(t['due'], t['repeat']), fired='')
            self.todos.insert(self.todos.index(t) + 1, nxt)
        if not quiet and self.animations() and self.todos and all(x['done'] for x in self.todos):
            import eduka_notch_extras as ex
            ex.confetti(self)

    # ------------------------------------------------------------ Buddy, snap zones
    def _extras(self):
        import eduka_notch_extras as ex
        buddy = self.extras.get('buddy')
        if buddy is not None and buddy.needs_new():
            buddy.stop(); self.extras.pop('buddy', None); buddy = None
        if self.cfg['enabled'] and self.cfg['buddy']:
            if buddy is None:
                buddy = self.extras['buddy'] = ex.Buddy(self)
            buddy.apply_config()
        elif buddy is not None:
            buddy.stop(); self.extras.pop('buddy', None)
        snap = self.extras.get('snap')
        if self.cfg['enabled'] and self.cfg['snap']:
            if snap is None:
                self.extras['snap'] = ex.SnapZones(self)
        elif snap is not None:
            snap.stop(); self.extras.pop('snap', None)


__all__ = ['NotchWindow', 'notch_config', 'MODULES', 'GROUPS', 'OPTIONS', 'SLOTS', 'STYLES', 'POSITIONS', 'SIZES',
           'OPEN_ON', 'AUTOHIDE', 'AWAY_ACTIONS', 'TOGGLES', 'BUDDIES', 'BUDDY_COLORS', 'PROVIDERS', 'players_with_art',
           'run_detached', 'open_path', 'run_in_thread', 'clock_text']
