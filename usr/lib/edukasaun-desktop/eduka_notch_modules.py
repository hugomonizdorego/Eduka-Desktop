#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The modules (tabs) of Eduka-Norra (Edukasaun Desktop Suite 1.1.29).

Each module is a page made the first time its tab opens. A page may have
refresh() (shown), tick() (every second while shown), hidden(),
apply_config() (settings changed) and shutdown() (Eduka-Panel restarts).
The pages share the backends of the Action Center and Eduka-Settings:
the agenda, Do Not Disturb, the sound outputs, the brightness, the weather,
the notifications and the theme.
"""
import datetime as dt
import html
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from PyQt5.QtCore import QDate, QEvent, QFileInfo, QLocale, QMimeData, QPointF, QRectF, QSize, Qt, QTime, QTimer, QUrl, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QIcon, QImageReader, QPainter, QPen, QPixmap, QPolygonF, QTextCharFormat
from PyQt5.QtWidgets import (QAbstractItemView, QApplication, QCalendarWidget, QComboBox, QFileIconProvider, QFrame,
                             QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMenu,
                             QPlainTextEdit, QProgressBar, QPushButton, QSizePolicy, QSlider, QSpinBox, QStackedWidget,
                             QTextBrowser, QTimeEdit, QToolButton, QVBoxLayout, QWidget)

import eduka_notch_data as nd
import eduka_weather_fx as wfx
from eduka_notch import TOGGLES, clock_text, open_path, run_detached, run_in_thread

try:
    from eduka_common import _
except Exception:                       # stand-alone tests
    def _(text):
        return text

ICON_FALLBACK = 'applications-other'


def icon(name, fallback=ICON_FALLBACK):
    return QIcon.fromTheme(name, QIcon.fromTheme(fallback))


_SOUND = {}


def sound_later(name, *args, **kw):
    """eduka_volume.<name>(...) in a thread, one call after the other: the
    volume and mute work with pactl, wpctl or amixer (1.2.1)."""
    import threading
    lock = _SOUND.setdefault('lock', threading.Lock())

    def work():
        with lock:
            try:
                import eduka_volume
                getattr(eduka_volume, name)(*args, **kw)
            except Exception:
                pass
    threading.Thread(target=work, daemon=True).start()


def mic_muted():
    try:
        import eduka_volume
        return bool(eduka_volume.read(mic=True)[1])
    except Exception:
        return False


def quiet_run(cmd, timeout=8):
    """Output of a short command ('' when it is missing or fails)."""
    if not shutil.which(cmd[0]):
        return ''
    try:
        return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout).stdout or ''
    except (OSError, subprocess.SubprocessError):
        return ''


# ---------------------------------------------------------------- base
class Page(QWidget):
    def __init__(self, notch):
        super().__init__()
        self.notch = notch
        self.build()

    @property
    def cfg(self):
        return self.notch.cfg

    def s(self, v):
        return self.notch.s(v)

    def build(self):
        pass

    def card(self, title=''):
        f = QFrame(); f.setObjectName('notchCard')
        lay = QVBoxLayout(f); lay.setContentsMargins(self.s(12), self.s(9), self.s(12), self.s(9)); lay.setSpacing(self.s(5))
        if title:
            t = QLabel(title); t.setObjectName('notchTitle'); lay.addWidget(t)
        return f, lay

    @staticmethod
    def sub(text=''):
        lab = QLabel(text); lab.setObjectName('notchSub'); lab.setWordWrap(True)
        return lab

    @staticmethod
    def button(text, icon_name=None, slot=None, primary=False):
        b = QPushButton(icon(icon_name), (' ' + text) if icon_name else text) if icon_name else QPushButton(text)
        b.setCursor(Qt.PointingHandCursor)
        if primary:
            b.setObjectName('notchPrimary')
        if slot is not None:
            b.clicked.connect(lambda _c=False: slot())
        return b

    def row(self, *widgets, stretch_at=None):
        r = QHBoxLayout(); r.setSpacing(self.s(8))
        for i, w in enumerate(widgets):
            if w is None:
                r.addStretch(1)
            elif isinstance(w, (QHBoxLayout, QVBoxLayout, QGridLayout)):
                r.addLayout(w)
            else:
                r.addWidget(w, 1 if i == stretch_at else 0)
        return r

    def steps(self, slider, apply, less, more):
        """− and + beside a slider (1.2.1): 5 % a click, held down it repeats."""
        out = []
        for text, sign, name in (('−', -1, less), ('+', 1, more)):
            b = QToolButton(); b.setObjectName('notchIcon'); b.setText(text); b.setCursor(Qt.PointingHandCursor)
            b.setAutoRepeat(True); b.setAutoRepeatDelay(350); b.setAutoRepeatInterval(140)
            b.setAccessibleName(name); b.setToolTip(name)

            def move(_c=False, sign=sign):
                v = slider.value()
                target = (v // 5 + 1) * 5 if sign > 0 else (-(-v // 5) - 1) * 5
                slider.setValue(max(slider.minimum(), min(slider.maximum(), target)))
                apply()
            b.clicked.connect(move); out.append(b)
        return out

    def say(self, title, text='', icon_name='dialog-information'):
        """A short word in the closed notch, or in the status line here."""
        lab = getattr(self, 'status_line', None)
        if lab is not None and self.notch.is_open:
            lab.setText(title + (' — ' + text if text else ''))
        else:
            self.notch.take_notification(title, text, icon_name, force=True)


def h(text):
    return html.escape(str(text))


# ---------------------------------------------------------------- night light and keep awake
NIGHT = {'on': False}
AWAKE = {'proc': None}


class SkyFrame(QFrame):
    """1.2.3: a card of Eduka-Norra with the animated weather and warnings
    of the Action Center behind its words (eduka_weather_fx): sun, moon and
    stars, clouds, rain, snow, fog or lightning, and a warning for this place
    as a pulsing tint with rings (a click marks it read). It moves only
    while it is shown and the animations of Eduka-Norra are on."""

    def __init__(self, notch, chip=True, label_at='top', seed=7):
        super().__init__()
        self.setObjectName('notchCard')
        self.notch = notch; self.chip = chip; self.label_at = label_at
        self.sky = wfx.Sky(seed); self.t = 0.0
        self.weather = None; self.alert = None; self.alert_text = ''; self.left_text = ''; self.left_pix = None
        self.timer = QTimer(self); self.timer.setInterval(wfx.FRAME_MS); self.timer.timeout.connect(self._tick)

    def set_state(self, weather, alert=None, alert_text='', left_text='', left_pix=None):
        self.weather = weather or None; self.alert = alert or None; self.alert_text = alert_text if alert else ''
        self.left_text = left_text or ''; self.left_pix = left_pix
        self.setCursor(Qt.PointingHandCursor if self.alert else Qt.ArrowCursor)
        self.setToolTip((self.alert_text + '\n' + _('Click to mark it as read.')) if self.alert else '')
        self._sync(); self.update()

    def _sync(self):
        live = bool(self.weather or self.alert) and self.isVisible() and self.notch.is_open and self.notch.animations()
        if live and not self.timer.isActive():
            self.timer.start()
        elif not live and self.timer.isActive():
            self.timer.stop()

    def showEvent(self, e):
        super().showEvent(e); self._sync()

    def hideEvent(self, e):
        self.timer.stop(); super().hideEvent(e)

    def _tick(self):
        if not self.notch.is_open:
            self.timer.stop(); return
        self.t += self.timer.interval() / 1000.0
        self.update()

    def mousePressEvent(self, e):
        if self.alert and e.button() == Qt.LeftButton:
            self.notch.alert_read(); e.accept(); return
        super().mousePressEvent(e)

    def paintEvent(self, e):
        super().paintEvent(e)                       # the card of the style sheet
        if not (self.weather or self.alert or self.left_text or self.left_pix is not None):
            return
        _b, _text, sub, _accent, _l = self.notch.palette_colors()
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        self.sky.paint(p, QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), self.weather, self.t,
                       dark=not self.notch.is_light(), ink=sub, radius=self.notch.s(16),
                       chip=wfx.chip_text(self.weather) if self.chip and self.weather else '',
                       alert=self.alert, alert_text=self.alert_text, label_at=self.label_at,
                       chip_left=self.left_text, chip_left_pixmap=self.left_pix)


def active_outputs():
    out = quiet_run(['xrandr', '--current'])
    return [m.group(1) for m in re.finditer(r'^(\S+) connected(?: primary)? \d+x\d+\+', out, re.M)]


def set_night_light(on):
    gamma = '1:0.86:0.70' if on else '1:1:1'
    for name in active_outputs():
        run_detached(['xrandr', '--output', name, '--gamma', gamma])
    NIGHT['on'] = bool(on)


def set_keep_awake(on):
    proc = AWAKE['proc']
    if on and (proc is None or proc.poll() is not None):
        if shutil.which('systemd-inhibit'):
            try:
                AWAKE['proc'] = subprocess.Popen(['systemd-inhibit', '--what=idle:sleep', '--who=Eduka-Norra',
                                                  '--why=Keep awake', 'sleep', 'infinity'],
                                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except OSError:
                AWAKE['proc'] = None
        run_detached(['xset', 's', 'off', '-dpms'])
    elif not on:
        if proc is not None and proc.poll() is None:
            proc.terminate()
        AWAKE['proc'] = None
        run_detached(['xset', 's', 'on', '+dpms'])


def keep_awake():
    return AWAKE['proc'] is not None and AWAKE['proc'].poll() is None


def dark_theme_on():
    try:
        from eduka_common import is_dark_theme
        return is_dark_theme()
    except Exception:
        return False


def set_dark_theme(on):
    """The Eduka theme switches for the whole desktop (LXQt, Openbox, GTK)."""
    try:
        from eduka_common import (THEME_DARK, THEME_PASTEL, apply_desktop_theme, read_desktop_config,
                                  save_desktop_config, save_panel_config, current_theme)
        cfg = read_desktop_config()
        if on:
            if current_theme() != THEME_DARK:
                save_desktop_config({'notch_light_theme': current_theme()})
            theme = THEME_DARK
        else:
            theme = cfg.get('notch_light_theme') or THEME_PASTEL
        save_desktop_config({'theme_style': theme}); save_panel_config({'theme_style': theme})
        apply_desktop_theme(theme)
    except Exception:
        pass


# ---------------------------------------------------------------- Dashboard
class ChoicePicker(QWidget):
    """A list to choose from, with a search line (1.2.10: the places of the
    world clock of the Dashboard)."""
    chosen = pyqtSignal(object)
    closed = pyqtSignal()

    def __init__(self, page, placeholder):
        super().__init__()
        self.setObjectName('notchClear')
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(page.s(6))
        self.search = QLineEdit(); self.search.setPlaceholderText(placeholder); self.search.setClearButtonEnabled(True)
        v.addLayout(page.row(self.search, page.button(_('Back'), 'go-previous', self.closed.emit), stretch_at=0))
        self.list = QListWidget()
        self.list.itemActivated.connect(lambda it: self.chosen.emit(it.data(Qt.UserRole)))
        self.list.itemClicked.connect(lambda it: self.chosen.emit(it.data(Qt.UserRole)))
        v.addWidget(self.list, 1)
        self.items = []
        self.search.textChanged.connect(self.fill)
        self.search.returnPressed.connect(lambda: self.list.count() and self.chosen.emit(self.list.item(0).data(Qt.UserRole)))

    def start(self, items):
        """items: [(text, data)]."""
        self.items = list(items)
        self.search.clear(); self.fill(''); self.search.setFocus()

    def fill(self, text):
        q = str(text or '').casefold().strip()
        self.list.clear()
        for label, data in self.items:
            if q and q not in label.casefold():
                continue
            it = QListWidgetItem(label); it.setData(Qt.UserRole, data); self.list.addItem(it)


DASH_PLACES_MAX = 3          # the times of other places on the Dashboard (1.2.10)


class DashboardPage(Page):
    def build(self):
        # 1.2.10: a stack, so the + of the favorites and of the world clock
        # choose here, also when the Apps tab is switched off.
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0)
        self.stack = QStackedWidget(); outer.addWidget(self.stack)
        main = QWidget(); main.setObjectName('notchClear'); self.stack.addWidget(main)
        self.app_picker = None; self.place_picker = None
        row = QHBoxLayout(main); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        # 1.2.3: the weather and the warnings move behind the clock, as in
        # the Action Center; the flag and the internet address at the bottom.
        today = SkyFrame(self.notch, chip=True, label_at='bottom')
        tl = QVBoxLayout(today); tl.setContentsMargins(self.s(12), self.s(9), self.s(12), self.s(9)); tl.setSpacing(self.s(4))
        self.today, self.today_layout = today, tl
        self.big = QLabel(); self.big.setObjectName('notchBig')
        self.date = QLabel(); self.date.setObjectName('notchTitle'); self.date.setWordWrap(True)
        self.daybar = QProgressBar(); self.daybar.setRange(0, 100); self.daybar.setTextVisible(False)
        self.weather = self.sub(); self.next_event = QLabel(); self.next_event.setObjectName('notchSub')
        self.next_task = QLabel()
        # 1.2.10: up to three places, on two lines at most; place_lines()
        # makes the lines, so the label itself never wraps them.
        self.world = QLabel(); self.world.setObjectName('notchSub'); self._place_parts = None
        self.world.installEventFilter(self)
        for lab in (self.next_event, self.next_task, self.world):
            lab.setMinimumWidth(1); lab.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        for lab in (self.next_event, self.next_task):
            lab.setWordWrap(True)
        for w in (self.big, self.date, self.daybar, self.weather, self.next_event, self.next_task):
            tl.addWidget(w)
        # 1.2.10: the times of other places, with + to add one and − to remove one.
        world_row = QHBoxLayout(); world_row.setContentsMargins(0, 0, 0, 0); world_row.setSpacing(self.s(4))
        world_row.addWidget(self.world, 1)
        self.world_add = self.mini_button('+', _('Add the time of another place'), self.pick_place)
        self.world_del = self.mini_button('−', _('Remove the time of a place'), self.remove_place)
        world_row.addWidget(self.world_add); world_row.addWidget(self.world_del)
        tl.addLayout(world_row)
        tl.addStretch(1)
        row.addWidget(today, 1)
        quick, ql = self.card(_('Quick'))
        self.grid = QGridLayout(); self.grid.setSpacing(self.s(6)); ql.addLayout(self.grid); ql.addStretch(1)
        quick.setFixedWidth(4 * self.s(66) + 3 * self.s(6) + 2 * self.s(12))
        self.toggles = {}
        row.addWidget(quick)
        apps, al = self.card(_('Favorites'))     # 1.2.7: the favorites of Eduka-Desktop (both ways)
        self.app_grid = QGridLayout(); self.app_grid.setSpacing(self.s(5)); al.addLayout(self.app_grid); al.addStretch(1)
        # 1.2.10: up to eight favorites (or seven and the +), two in a row on
        # four rows, so the clock card keeps its width for the date, the
        # places and a warning.
        apps.setFixedWidth(2 * self.s(40) + self.s(5) + 2 * self.s(12))
        row.addWidget(apps)
        self.apply_config()

    def mini_button(self, text, tip, slot):
        b = QToolButton(); b.setObjectName('notchIcon'); b.setText(text); b.setCursor(Qt.PointingHandCursor)
        b.setToolTip(tip); b.setAccessibleName(tip); b.setFixedSize(self.s(22), self.s(22))
        b.clicked.connect(lambda _c=False: slot())
        return b

    def apply_config(self):
        while self.grid.count():
            w = self.grid.takeAt(0).widget()
            if w is not None:
                w.deleteLater()
        self.toggles = {}
        names = dict(TOGGLES)
        short = {'wifi': 'Wi-Fi', 'bluetooth': 'Bluetooth', 'awake': 'Awake', 'dark': 'Dark', 'mic': 'Mic off',
                 'dnd': 'Quiet', 'night': 'Night', 'lock': 'Lock'}
        icons = {'wifi': 'network-wireless', 'bluetooth': 'bluetooth', 'awake': 'caffeine', 'dark': 'weather-clear-night',
                 'mic': 'microphone-sensitivity-muted', 'dnd': 'notifications-disabled', 'night': 'redshift-status-on',
                 'lock': 'system-lock-screen'}
        for i, key in enumerate(self.cfg['dash_toggles']):
            b = QToolButton(); b.setObjectName('notchToggle'); b.setCheckable(key != 'lock')
            fallbacks = {'dnd': 'preferences-system-notifications', 'awake': 'video-display', 'night': 'weather-clear-night'}
            name = icons[key] if QIcon.hasThemeIcon(icons[key]) else fallbacks.get(key, 'preferences-system')
            b.setIcon(self.notch.themed_icon(name)); b.setIconSize(QSize(self.s(18), self.s(18)))
            b.setText(_(short[key])); b.setToolTip(_(names[key])); b.setAccessibleName(_(names[key]))
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setFixedSize(self.s(66), self.s(56)); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda on=False, k=key: self.toggle(k, on))
            self.grid.addWidget(b, i // 4, i % 4); self.toggles[key] = b
        while self.app_grid.count():
            w = self.app_grid.takeAt(0).widget()
            if w is not None:
                w.deleteLater()
        self.fill_favorites()

    def fill_favorites(self):
        """1.2.7: the favorites of Eduka-Desktop, read each time the
        Dashboard shows (a favorite added in Eduka-Desktop shows here at
        once); + adds one, a right click removes it (both ways)."""
        while self.app_grid.count():
            w = self.app_grid.takeAt(0).widget()
            if w is not None:
                w.deleteLater()
        import eduka_norra_pages as npg
        try:
            from eduka_common import MAX_FAVORITES as most
        except Exception:
            most = 8
        apps = npg._apps()
        favs = [a for a in (npg._app_by_key(k, apps) for k in npg.favorites()) if a is not None][:most]
        self._fav_keys = [a.get('desktop_id') for a in favs]
        for i, app in enumerate(favs):
            name = str(app.get('name') or '')
            b = QToolButton(); b.setObjectName('notchToggle'); b.setIcon(npg._app_icon(app))
            b.setIconSize(QSize(self.s(24), self.s(24))); b.setToolTip(name); b.setAccessibleName(name)
            b.setFixedSize(self.s(40), self.s(40)); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, a=app: (self.notch.close_notch(), npg._launch(a)))
            b.setContextMenuPolicy(Qt.CustomContextMenu)
            b.customContextMenuRequested.connect(lambda pos, a=app, w=b: self.favorite_menu(a, w, pos))
            self.app_grid.addWidget(b, i // 2, i % 2)
        if len(favs) < most:
            add = QToolButton(); add.setObjectName('notchToggle'); add.setIcon(icon('list-add'))
            add.setIconSize(QSize(self.s(20), self.s(20))); add.setFixedSize(self.s(40), self.s(40))
            add.setToolTip(_('Add a favorite (Eduka-Desktop too)')); add.setAccessibleName(add.toolTip())
            add.setCursor(Qt.PointingHandCursor); add.clicked.connect(self.add_favorite)
            n = len(favs); self.app_grid.addWidget(add, n // 2, n % 2)

    def favorite_menu(self, app, widget, pos):
        import eduka_norra_pages as npg
        m = QMenu(self)
        m.addAction(icon('system-run'), _('Open'), lambda: (self.notch.close_notch(), npg._launch(app)))
        m.addAction(icon('list-remove'), _('Remove from the favorites of Eduka-Desktop'),
                    lambda: (npg.set_favorite(app, False), self.fill_favorites()))
        m.exec_(widget.mapToGlobal(pos))

    def add_favorite(self):
        """Choose a program here; it becomes a favorite of Eduka-Desktop
        (and so of this Dashboard). 1.2.10: the Apps tab keeps its own
        programs, apart from the favorites."""
        import eduka_norra_pages as npg
        if self.app_picker is None:
            self.app_picker = npg.AppPicker(self)
            self.app_picker.chosen.connect(self.favorite_chosen)
            self.app_picker.closed.connect(lambda: self.stack.setCurrentIndex(0))
            self.stack.addWidget(self.app_picker)
        self.stack.setCurrentWidget(self.app_picker); self.app_picker.start()

    def favorite_chosen(self, app):
        import eduka_norra_pages as npg
        self.stack.setCurrentIndex(0)
        if isinstance(app, dict) and app.get('desktop_id'):
            npg.set_favorite(app, True)
        self.fill_favorites()

    # ------------------------------------------------ 1.2.10: other places
    def places(self):
        return [list(p) for p in self.cfg.get('dash_places', [])][:DASH_PLACES_MAX]

    def save_places(self, places):
        places = [list(p) for p in places][:DASH_PLACES_MAX]
        self.cfg['dash_places'] = places
        try:
            from eduka_common import read_panel_config, save_panel_config
            n = dict(read_panel_config().get('notch') or {}); n['dash_places'] = places
            save_panel_config({'notch': n})
        except Exception:
            pass
        self.tick()

    def pick_place(self):
        have = {p[0] for p in self.places()}
        if len(have) >= DASH_PLACES_MAX:
            return
        if self.place_picker is None:
            self.place_picker = ChoicePicker(self, _('Search a place…'))
            self.place_picker.chosen.connect(self.place_chosen)
            self.place_picker.closed.connect(lambda: self.stack.setCurrentIndex(0))
            self.stack.addWidget(self.place_picker)
        here = dt.datetime.now().astimezone()
        items = [(f"{name}   {nd.zone_now(zone, here).strftime('%H:%M')}   ({nd.zone_difference(zone, here)} h)", [name, zone])
                 for name, zone in nd.CITIES if name not in have]
        self.stack.setCurrentWidget(self.place_picker); self.place_picker.start(items)

    def place_chosen(self, place):
        self.stack.setCurrentIndex(0)
        if isinstance(place, list) and len(place) == 2:
            self.save_places([p for p in self.places() if p[0] != place[0]] + [place])

    def remove_place(self):
        places = self.places()
        if not places:
            return
        if len(places) == 1:
            self.save_places([])
            return
        m = QMenu(self)
        for name, zone in places:
            m.addAction(icon('list-remove'), name, lambda n=name: self.save_places([p for p in self.places() if p[0] != n]))
        m.exec_(self.world_del.mapToGlobal(self.world_del.rect().bottomLeft()))

    def toggle(self, key, on):
        if key == 'wifi':
            run_detached(['nmcli', 'radio', 'wifi', 'on' if on else 'off'])
        elif key == 'bluetooth':
            run_detached(['bluetoothctl', 'power', 'on' if on else 'off'])
        elif key == 'awake':
            set_keep_awake(on)
        elif key == 'dark':
            set_dark_theme(on)
        elif key == 'mic':
            sound_later('set_mute', bool(on), mic=True)
            self.notch.hud('microphone-sensitivity-muted' if on else 'audio-input-microphone',
                           _('Microphone off') if on else _('Microphone on'))
        elif key == 'dnd':
            setter = self.notch.helpers.get('set_dnd')
            if setter:
                setter(on)
        elif key == 'night':
            set_night_light(on)
        elif key == 'lock':
            self.notch.close_notch(); run_detached(['eduka-session-action', '--now', 'lock'])
        if self.notch.panel is not None and key in ('wifi', 'bluetooth', 'mic'):
            QTimer.singleShot(800, getattr(self.notch.panel, 'update_status_icons', lambda: None))

    def states(self):
        st = self.notch.status or {}
        mic = mic_muted()
        return {'wifi': bool(st.get('wifi_on')), 'bluetooth': bool(st.get('bt_on')), 'awake': keep_awake(),
                'dark': dark_theme_on(), 'mic': mic, 'dnd': bool(self.notch.helpers.get('dnd', lambda: False)()),
                'night': NIGHT['on']}

    def refresh(self):
        self.fill_favorites()                  # 1.2.7: as Eduka-Desktop has them now
        self.tick()
        for key, on in self.states().items():
            b = self.toggles.get(key)
            if b is not None:
                b.setChecked(on)
        st = self.notch.status or {}
        if 'wifi' in self.toggles:
            self.toggles['wifi'].setEnabled(st.get('wifi_hw', True) is not False)
        if 'bluetooth' in self.toggles:
            self.toggles['bluetooth'].setEnabled(bool(st.get('bt_hw', True)))
        w = self.notch.helpers.get('weather', lambda: None)()
        # The weather is the chip at the bottom of the card; without it, how to
        # switch it on (1.2.10: or that it waits for the internet).
        on = self.notch.helpers.get('weather_on', lambda: True)()
        self.weather.setText('' if w else (_('Weather: it comes when the internet is there.') if on else
                                           _('Weather: switch it on in Eduka-Settings → Clock & Weather.')))
        self.weather.setVisible(not w)
        self.show_sky()
        nxt = self.notch.next_event(2)
        text = ('🗓 ' + nxt[0].strftime('%H:%M') + ' ' + nxt[1].get('title', '')) if nxt else ''
        hol = self.notch.next_holiday()
        if not text and hol is not None and hol[0] <= 45:
            # 1.2.2: the next national holiday, counted down.
            days, name = hol
            when = _('today') if days == 0 else (_('tomorrow') if days == 1 else _('in {n} days').replace('{n}', str(days)))
            text = f'★ {name} · {when}'
        self.set_line(self.next_event, text)
        t = nd.next_todo(self.notch.todos)
        self.set_line(self.next_task, ('☐ ' + t['text'] + ('  ' + nd.due_text(t['due'], tr=_, fmt_date=_local_date) if t['due'] else '')) if t else '')
        self.show_places()

    def show_places(self):
        """1.2.10: the places chosen with + (Dili at first); − removes one.
        Every second while open, so the times go on and the third place
        takes its turn."""
        places = self.places()
        self.place_lines([f'{p[0]} {nd.zone_now(p[1]).strftime("%H:%M")}' for p in places])
        self.world_add.setEnabled(len(places) < DASH_PLACES_MAX)
        self.world_del.setEnabled(bool(places))

    def eventFilter(self, obj, event):
        # The first layout can come before the card has its width: lay the
        # places out again when the label gets its real width.
        if obj is self.world and event.type() == QEvent.Resize and self._place_parts is not None:
            QTimer.singleShot(0, lambda: self.place_lines(self._place_parts))
        return super().eventFilter(obj, event)

    def place_lines(self, parts, most=2):
        """The times of the places beside + and −: as many on a line as fit,
        on two lines at most; with more, the last line shows the others in
        turn (four seconds each). A line is shortened with … when needed."""
        label = self.world
        self._place_parts = list(parts)
        fm = QFontMetrics(label.font())
        width = label.width() if label.width() > self.s(40) else self.today.width() - self.s(84)
        lines = []
        for part in self._place_parts:
            if lines and fm.horizontalAdvance(lines[-1] + ' · ' + part) <= width:
                lines[-1] += ' · ' + part
            else:
                lines.append(part)
        if len(lines) > most:
            rest = lines[most - 1:]
            lines = lines[:most - 1] + [rest[int(time.monotonic() // 4) % len(rest)]]
        text = '\n'.join(fm.elidedText(t, Qt.ElideRight, max(self.s(40), width)) for t in lines)
        if text != label.text():
            label.setText(text)
        label.setToolTip('\n'.join(self._place_parts))
        label.setVisible(bool(self._place_parts))

    def set_line(self, label, text):
        """At most one line (two for the next event and to-do), shortened
        with … when the card is too narrow (1.2.3: long words of other
        languages no longer push the card out)."""
        width = label.width() if label.width() > self.s(60) else self.today.width() - self.s(24)
        lines = 2 if label.wordWrap() else 1
        label.setToolTip(text if text else '')
        label.setText(QFontMetrics(label.font()).elidedText(text, Qt.ElideRight, max(self.s(60), width * lines - self.s(24) * (lines - 1))))
        label.setVisible(bool(text))

    def show_sky(self):
        """The weather, the warning and the flag with the address."""
        w = self.notch.helpers.get('weather', lambda: None)()
        n = self.notch
        flag = n.flag_pixmap(self.s(12)) if n.flag_shown() else None
        self.today.set_state(w, n.alert, n.alert_text, n.address_text(), flag)
        chips = bool(w) or bool(n.address_text()) or flag is not None
        bottom = self.s(9) + (self.s(24) if chips else 0) + (self.s(50) if n.alert else 0)
        self.today_layout.setContentsMargins(self.s(12), self.s(9), self.s(12), bottom)

    def show_place(self):
        self.show_sky()

    def tick(self):
        loc = QLocale()
        self.big.setText(time.strftime('%H:%M'))
        self.date.setText(loc.toString(QDate.currentDate(), 'dddd, d MMMM'))
        self.daybar.setValue(int(nd.progress()['day'] * 100))
        self.show_places()


# ---------------------------------------------------------------- Music & lyrics
class ArtLabel(QLabel):
    """Album art with a soft glow in its own color."""
    def __init__(self, size):
        super().__init__(); self.setFixedSize(size, size); self.pix = None; self.glow = QColor(0, 0, 0, 0)

    def set_art(self, pix, glow):
        self.pix = pix; self.glow = glow; self.update()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
        r = QRectF(self.rect()).adjusted(6, 6, -6, -6)
        if self.glow.alpha():
            for i in range(6, 0, -1):
                c = QColor(self.glow); c.setAlpha(18); p.setPen(Qt.NoPen); p.setBrush(c)
                p.drawRoundedRect(r.adjusted(-i, -i, i, i), 14 + i, 14 + i)
        if self.pix is not None and not self.pix.isNull():
            from PyQt5.QtGui import QPainterPath
            path = QPainterPath(); path.addRoundedRect(r, 12, 12); p.setClipPath(path)
            p.drawPixmap(r.toRect(), self.pix.scaled(r.size().toSize(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation))


class Visualizer(QWidget):
    """Bars that move with the music (drawn, light on the processor)."""
    def __init__(self, notch):
        super().__init__(); self.notch = notch; self.t = 0; self.setFixedHeight(notch.s(26))
        self.timer = QTimer(self); self.timer.setInterval(90); self.timer.timeout.connect(self.step)

    def step(self):
        self.t += 1; self.update()

    def paintEvent(self, _e):
        import math
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        accent = self.notch.palette_colors()[3]
        n = 28; w = self.width() / (n * 1.5)
        for i in range(n):
            level = 0.25 + 0.75 * abs(math.sin(self.t * 0.23 + i * 0.7) * math.cos(self.t * 0.11 + i * 0.31))
            hh = self.height() * level
            c = QColor(accent); c.setAlpha(110 + int(140 * level)); p.setPen(Qt.NoPen); p.setBrush(c)
            p.drawRoundedRect(QRectF(i * w * 1.5, self.height() - hh, w, hh), w / 2, w / 2)


class MusicPage(Page):
    """The song that plays, its controls and its synced lyrics. 1.2.2: every
    player that speaks MPRIS can be chosen; with none running, the players
    installed on this computer can be started from here; the lyrics can be
    moved earlier or later when a video starts with an intro."""
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        left, ll = self.card()
        top = QHBoxLayout(); top.setSpacing(self.s(12))
        self.art = ArtLabel(self.s(96)); top.addWidget(self.art)
        words = QVBoxLayout(); words.setSpacing(self.s(2))
        self.song = QLabel(); self.song.setObjectName('notchTitle'); self.song.setWordWrap(True)
        self.artist = self.sub(); self.player = self.sub()
        self.choice = QComboBox(); self.choice.setToolTip(_('The player the buttons control'))
        self.choice.activated.connect(lambda i: self.notch.media.choose(self.choice.itemData(i)))
        words.addStretch(1); words.addWidget(self.song); words.addWidget(self.artist); words.addWidget(self.player)
        words.addWidget(self.choice); words.addStretch(1)
        top.addLayout(words, 1); ll.addLayout(top)
        self.bar = QProgressBar(); self.bar.setRange(0, 1000); self.bar.setTextVisible(False); ll.addWidget(self.bar)
        self.times = self.sub(); ll.addWidget(self.times)
        self.viz = Visualizer(self.notch); ll.addWidget(self.viz)
        controls = QHBoxLayout(); controls.addStretch(1); self.buttons = {}
        for method, ic, tip in (('Previous', 'media-skip-backward', _('Previous')), ('PlayPause', 'media-playback-start', _('Play or pause')),
                                ('Next', 'media-skip-forward', _('Next'))):
            b = QToolButton(); b.setObjectName('notchIcon'); b.setIcon(icon(ic)); b.setIconSize(QSize(self.s(20), self.s(20)))
            b.setFixedSize(self.s(40), self.s(40)); b.setToolTip(tip); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, m=method: self.notch.media.send(self.notch.media.current(), m))
            controls.addWidget(b); self.buttons[method] = b
        controls.addStretch(1); ll.addLayout(controls)
        # No player running: the installed ones, to start one.
        self.launchers = QHBoxLayout(); self.launchers.setSpacing(self.s(6)); ll.addLayout(self.launchers)
        row.addWidget(left, 5)
        right, rl = self.card(_('Lyrics'))
        self.lyric_prev = self.sub(); self.lyric_now = QLabel(); self.lyric_now.setObjectName('notchAccent')
        self.lyric_now.setWordWrap(True); self.lyric_next = self.sub(); self.lyric_next.setWordWrap(True)
        self.lyric_prev.setWordWrap(True)
        f = self.lyric_now.font(); f.setPixelSize(self.s(17)); self.lyric_now.setFont(f)
        for w in (self.lyric_prev, self.lyric_now, self.lyric_next):
            w.setAlignment(Qt.AlignCenter); rl.addWidget(w)
        rl.addStretch(1)
        shift = QHBoxLayout(); shift.setSpacing(self.s(4))
        self.earlier = QToolButton(); self.earlier.setText('−0.5 s'); self.earlier.setToolTip(_('Lyrics earlier'))
        self.later = QToolButton(); self.later.setText('+0.5 s'); self.later.setToolTip(_('Lyrics later'))
        self.earlier.clicked.connect(lambda: (self.notch.move_lyrics(-0.5), self.tick()))
        self.later.clicked.connect(lambda: (self.notch.move_lyrics(0.5), self.tick()))
        self.lyric_hint = self.sub(); self.lyric_hint.setWordWrap(True)
        shift.addWidget(self.lyric_hint, 1); shift.addWidget(self.earlier); shift.addWidget(self.later)
        rl.addLayout(shift)
        row.addWidget(right, 4)
        self._launch_key = None

    def fill_launchers(self, show):
        key = bool(show)
        if key == self._launch_key:
            return
        self._launch_key = key
        while self.launchers.count():
            item = self.launchers.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        if not show:
            return
        try:
            from eduka_common import load_apps, launch_entry, get_icon as eicon
            import eduka_mpris
            apps = eduka_mpris.installed_players(load_apps(force=False))[:4]
        except Exception:
            apps = []
        if not apps:
            return
        self.launchers.addStretch(1)
        for app in apps:
            b = QToolButton(); b.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            b.setIcon(eicon(app.get('icon') or 'multimedia-player', 'multimedia-player')); b.setIconSize(QSize(self.s(18), self.s(18)))
            b.setText(str(app.get('name') or '')[:16]); b.setToolTip(_('Open {name}').replace('{name}', str(app.get('name') or '')))
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, a=app: launch_entry(a))
            self.launchers.addWidget(b)
        self.launchers.addStretch(1)

    def refresh(self):
        media = self.notch.media
        player = media.current()
        playing = player is not None and player.get('status') == 'Playing'
        self.viz.setVisible(bool(self.cfg['visualizer']))
        if playing and self.cfg['visualizer'] and self.notch.animations():
            self.viz.timer.start()
        else:
            self.viz.timer.stop()
        if player:
            self.song.setText(player.get('title') or player.get('identity') or _('Music'))
            self.artist.setText(player.get('artist') or '')
            self.player.setText(player.get('identity') or '')
        else:
            self.song.setText(_('No music is playing'))
            self.artist.setText(_('Music of VLC, Rhythmbox, Audacious, Spotify, Firefox, Chromium or any player that speaks MPRIS shows here.'))
            self.player.setText('')
        # More than one player: choose the one the buttons control.
        self.choice.blockSignals(True); self.choice.clear()
        for p in media.players:
            state = {'Playing': '▶ ', 'Paused': '❚❚ '}.get(p.get('status'), '■ ')
            self.choice.addItem(state + str(p.get('identity') or p['name'].split('.')[3]), p['name'])
        if player is not None:
            self.choice.setCurrentIndex(max(0, self.choice.findData(player['name'])))
        self.choice.blockSignals(False)
        self.choice.setVisible(len(media.players) > 1)
        self.player.setVisible(len(media.players) <= 1)
        self.fill_launchers(not media.players)
        pix = None; glow = QColor(0, 0, 0, 0)
        url = (player or {}).get('art', '')
        if url.startswith('file://'):
            from urllib.parse import unquote, urlparse
            pix = QPixmap(unquote(urlparse(url).path))
            if not pix.isNull() and self.cfg['art_glow']:
                img = pix.toImage().scaled(1, 1, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
                glow = QColor(img.pixel(0, 0)); glow.setAlpha(255)
        if pix is None or pix.isNull():
            pix = icon(str((player or {}).get('desktop') or 'audio-x-generic'), 'audio-x-generic').pixmap(QSize(self.s(64), self.s(64)))
        self.art.set_art(pix, glow)
        for b in self.buttons.values():
            b.setEnabled(player is not None)
        if player is not None:
            self.buttons['Next'].setEnabled(player.get('can_next', True) is not False)
            self.buttons['Previous'].setEnabled(player.get('can_prev', True) is not False)
        self.buttons['PlayPause'].setIcon(icon('media-playback-pause' if playing else 'media-playback-start'))
        lyr = self.notch.lyrics
        synced = bool(lyr.get('lines'))
        for b in (self.earlier, self.later):
            b.setVisible(synced and bool(self.cfg['lyrics']))
        if not self.cfg['lyrics']:
            self.lyric_hint.setText(_('Lyrics are off. Eduka-Settings → Eduka-Norra switches them on (internet).'))
        elif lyr.get('busy'):
            self.lyric_hint.setText(_('Looking for the lyrics…'))
        elif player and not synced and not lyr.get('plain'):
            self.lyric_hint.setText(_('No lyrics found for this song.') if lyr.get('key') else '')
        else:
            self.lyric_hint.setText(_('Lyrics: {source}').replace('{source}', lyr.get('source') or 'LRCLIB'))
        self.tick()

    def tick(self):
        player = self.notch.media.current()
        if not player:
            self.bar.setValue(0); self.times.setText(''); self.lyric_prev.setText(''); self.lyric_now.setText(''); self.lyric_next.setText('')
            return
        pos = self.notch.position_of(player); length = float(player.get('length') or 0)
        self.bar.setValue(int(1000 * pos / length) if length > 0 else 0)
        self.times.setText(f'{clock_text(pos)} / {clock_text(length)}' if length else clock_text(pos))
        # 1.2.10: only the lyrics of this player's song; empty lines (pauses)
        # are left out, a short pause keeps the line sung before it.
        mine = self.notch.lyrics_for(player)
        lines = (self.notch.lyrics.get('lines') or []) if mine else []
        import eduka_lyrics
        if lines:
            before, now, after = eduka_lyrics.around(lines, self.notch.lyric_position(player))
            now = now or '♪'
        else:
            before, now, after = '', (self.notch.lyrics.get('plain', '')[:160] if mine else ''), ''
        self.lyric_prev.setText(before)
        self.lyric_now.setText(now)
        self.lyric_next.setText(after)

    def hidden(self):
        self.viz.timer.stop()


# ---------------------------------------------------------------- Radio
RADIO = {'proc': None, 'station': None}


def radio_stop():
    proc = RADIO['proc']
    if proc is not None and proc.poll() is None:
        proc.terminate()
    RADIO['proc'] = None; RADIO['station'] = None


class RadioPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.query = QLineEdit(); self.query.setPlaceholderText(_('Search stations (Radio Browser), e.g. RTTL, news, music'))
        self.query.returnPressed.connect(self.search)
        self.country = QLineEdit(self.cfg['radio_country']); self.country.setMaxLength(2); self.country.setFixedWidth(self.s(48))
        self.country.setToolTip(_('Country code, e.g. TL, ID, PT, AU'))
        v.addLayout(self.row(self.query, self.country, self.button(_('Search'), 'edit-find', self.search), stretch_at=0))
        body = QHBoxLayout(); body.setSpacing(self.s(10))
        self.results = QListWidget(); self.results.itemDoubleClicked.connect(lambda it: self.play(it.data(Qt.UserRole)))
        self.results.setContextMenuPolicy(Qt.CustomContextMenu); self.results.customContextMenuRequested.connect(self.result_menu)
        favs, fl = self.card(_('Favorites'))
        self.favs = QListWidget(); self.favs.itemDoubleClicked.connect(lambda it: self.play(it.data(Qt.UserRole)))
        self.favs.setContextMenuPolicy(Qt.CustomContextMenu); self.favs.customContextMenuRequested.connect(self.fav_menu)
        fl.addWidget(self.favs)
        self.own = QLineEdit(); self.own.setPlaceholderText(_('Or paste a stream link and press Enter'))
        self.own.returnPressed.connect(self.add_own); fl.addWidget(self.own)
        body.addWidget(self.results, 3); body.addWidget(favs, 2); v.addLayout(body, 1)
        self.now = self.sub()
        # 1.2.7: the last station plays again with one click.
        self.again = self.button(_('Play again'), 'media-playback-start', self.play_last)
        self.heart = self.button('', 'starred', lambda: RADIO['station'] and self.add_fav(RADIO['station']))
        self.heart.setToolTip(_('Add to favorites')); self.heart.setAccessibleName(_('Add to favorites'))
        v.addLayout(self.row(self.now, None, self.again, self.heart,
                             self.button(_('Stop'), 'media-playback-stop', self.stop), stretch_at=0))
        self.status_line = self.now

    def refresh(self):
        self.favs.clear()
        for st in nd.load('radio', []):
            if isinstance(st, dict) and st.get('url'):
                it = QListWidgetItem(icon('radio', 'audio-x-generic'), st.get('name') or st['url']); it.setData(Qt.UserRole, st)
                self.favs.addItem(it)
        playing = RADIO['station']
        on = bool(playing and RADIO['proc'] and RADIO['proc'].poll() is None)
        self.now.setText((_('Playing: ') + playing['name']) if on
                         else (_('No player: install mpv or VLC.') if nd.radio_player() is None else _('Double-click a station to play it.')))
        last = nd.load('radio_last', {})
        self.again.setVisible(not on and isinstance(last, dict) and bool(last.get('url')))
        if self.again.isVisible():
            self.again.setToolTip(str(last.get('name') or last['url']))
        favs = {x.get('url') for x in nd.load('radio', []) if isinstance(x, dict)}
        self.heart.setVisible(on and playing.get('url') not in favs)

    def search(self):
        words = self.query.text().strip(); country = self.country.text().strip().upper()
        self.now.setText(_('Searching…'))

        def done(res):
            self.results.clear()
            if isinstance(res, Exception):
                self.now.setText(_('No connection to Radio Browser.')); return
            for st in res:
                it = QListWidgetItem(icon('radio', 'audio-x-generic'), f"{st['name']}  ·  {st['country']}")
                it.setToolTip(st['tags']); it.setData(Qt.UserRole, st); self.results.addItem(it)
            self.now.setText(_('{n} stations').replace('{n}', str(len(res))))
        run_in_thread(self, lambda: nd.search_stations(words, country), done)

    def play(self, station):
        cmd = nd.radio_player()
        if cmd is None or not station:
            self.now.setText(_('No player: install mpv or VLC.')); return
        radio_stop()
        try:
            RADIO['proc'] = subprocess.Popen(cmd + [station['url']], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            RADIO['station'] = station
            nd.save('radio_last', {k: str(station.get(k) or '') for k in ('name', 'url', 'country', 'tags')})
        except OSError:
            RADIO['proc'] = None
        self.refresh()

    def play_last(self):
        last = nd.load('radio_last', {})
        if isinstance(last, dict) and str(last.get('url', '')).startswith(('http://', 'https://')):
            self.play(last)

    def stop(self):
        radio_stop(); self.refresh()

    def add_fav(self, st):
        favs = [x for x in nd.load('radio', []) if isinstance(x, dict) and x.get('url') != st['url']]
        nd.save('radio', [st] + favs[:49]); self.refresh()

    def add_own(self):
        url = self.own.text().strip()
        if url.startswith(('http://', 'https://')):
            self.add_fav({'name': url.split('/')[2], 'url': url, 'country': '', 'tags': ''}); self.own.clear()

    def result_menu(self, pos):
        it = self.results.itemAt(pos)
        if it is not None:
            m = QMenu(self); m.addAction(icon('media-playback-start'), _('Play'), lambda: self.play(it.data(Qt.UserRole)))
            m.addAction(icon('starred', 'bookmarks'), _('Add to favorites'), lambda: self.add_fav(it.data(Qt.UserRole)))
            m.exec_(self.results.mapToGlobal(pos))

    def fav_menu(self, pos):
        it = self.favs.itemAt(pos)
        if it is not None:
            st = it.data(Qt.UserRole)
            m = QMenu(self); m.addAction(icon('media-playback-start'), _('Play'), lambda: self.play(st))
            m.addAction(icon('list-remove'), _('Remove'),
                        lambda: (nd.save('radio', [x for x in nd.load('radio', []) if x.get('url') != st['url']]), self.refresh()))
            m.exec_(self.favs.mapToGlobal(pos))

    def shutdown(self):
        radio_stop()


# ---------------------------------------------------------------- Calendar
HOLIDAY_RED = '#e5484d'


class NotchCalendar(QCalendarWidget):
    """1.2.3: the days are drawn by Eduka-Norra itself, on its own
    background. Qt drew every day of its calendar black as soon as that
    background was not completely solid (glass themes, "See-through" below
    100 %), with dark numbers on it. As in the Action Center today is an
    accent circle and the chosen day a ring; national holidays are red, days
    of remembrance underlined and days with events get a small dot."""

    def __init__(self, notch):
        super().__init__()
        self.notch = notch
        self.event_days = set()          # QDate
        self.holiday_days = {}           # QDate → 'holiday' or 'remembrance'

    def color_arrows(self):
        """The month arrows in the text color of the look (the icons of the
        icon theme were dark on the black and dark looks)."""
        text = self.notch.palette_colors()[1]
        for name, left in (('qt_calendar_prevmonth', True), ('qt_calendar_nextmonth', False)):
            b = self.findChild(QToolButton, name)
            if b is None:
                continue
            size = self.notch.s(16)
            pix = QPixmap(size * 2, size * 2); pix.fill(Qt.transparent); pix.setDevicePixelRatio(2)
            p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
            p.setPen(QPen(text, 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            m, c = size * 0.36, size / 2
            if left:
                p.drawPolyline(QPolygonF([QPointF(c + m * 0.5, c - m), QPointF(c - m * 0.5, c), QPointF(c + m * 0.5, c + m)]))
            else:
                p.drawPolyline(QPolygonF([QPointF(c - m * 0.5, c - m), QPointF(c + m * 0.5, c), QPointF(c - m * 0.5, c + m)]))
            p.end()
            b.setIcon(QIcon(pix)); b.setIconSize(QSize(size, size))

    def paintCell(self, p, rect, date):
        _brush, text, sub, accent, _line = self.notch.palette_colors()
        p.save()
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(rect).adjusted(1.5, 1.5, -1.5, -1.5)
        side = min(r.width(), r.height())
        circle = QRectF(r.center().x() - side / 2, r.center().y() - side / 2, side, side)
        other = date.month() != self.monthShown() or date.year() != self.yearShown()
        kind = self.holiday_days.get(date)
        weekend = date.dayOfWeek() in (6, 7)
        color = QColor(HOLIDAY_RED) if kind == 'holiday' or weekend else QColor(text)
        font = QFont(self.font())
        if kind == 'holiday':
            font.setBold(True)
        if kind == 'remembrance':
            font.setUnderline(True)
        today = date == QDate.currentDate()
        if other:
            color = QColor(sub); color.setAlpha(150)
        if today:                        # as in the Action Center
            p.setPen(Qt.NoPen); p.setBrush(accent); p.drawEllipse(circle)
            color = QColor('#ffffff'); font.setBold(True)
        elif date == self.selectedDate():
            p.setPen(QPen(accent, 2)); p.setBrush(Qt.NoBrush)
            p.drawEllipse(circle.adjusted(1, 1, -1, -1))
            font.setBold(True)
        p.setFont(font); p.setPen(color)
        p.drawText(rect, Qt.AlignCenter, str(date.day()))
        if date in self.event_days and not other:
            dot = QColor('#ffffff') if today else QColor(accent)
            p.setPen(Qt.NoPen); p.setBrush(dot)
            d = max(3.0, side * 0.1)
            p.drawEllipse(QRectF(circle.center().x() - d / 2, circle.bottom() - d * 1.9, d, d))
        p.restore()


class CalendarPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        self.cal = NotchCalendar(self.notch); self.cal.setGridVisible(False)
        self.cal.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        weekend = QTextCharFormat(); weekend.setForeground(QColor(HOLIDAY_RED))
        for day in (Qt.Saturday, Qt.Sunday):
            self.cal.setWeekdayTextFormat(day, weekend)
        self.cal.color_arrows()
        self.cal.setFirstDayOfWeek(Qt.Monday); self.cal.selectionChanged.connect(self.show_day)
        self.cal.currentPageChanged.connect(lambda *_a: self.mark_days())
        row.addWidget(self.cal, 5)
        day, dl = self.card()
        self.day_title = QLabel(); self.day_title.setObjectName('notchTitle'); dl.addWidget(self.day_title)
        self.events = QListWidget(); self.events.itemDoubleClicked.connect(self.open_event)
        self.events.setWordWrap(True); self.events.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.events.setContextMenuPolicy(Qt.CustomContextMenu); self.events.customContextMenuRequested.connect(self.event_menu)
        dl.addWidget(self.events, 1)
        self.time = QTimeEdit(QTime(8, 0)); self.time.setDisplayFormat('HH:mm')
        self.text = QLineEdit(); self.text.setPlaceholderText(_('New event, e.g. Mathematics, room 3'))
        self.text.returnPressed.connect(self.add_event)
        dl.addLayout(self.row(self.time, self.text, self.button('+', None, self.add_event), stretch_at=1))
        self.status_line = self.sub(_('Shared with the agenda of the Action Center.')); dl.addWidget(self.status_line)
        row.addWidget(day, 4)

    def refresh(self):
        self.mark_days(); self.show_day()

    def apply_config(self):
        self.cal.color_arrows(); self.cal.update()

    def mark_days(self):
        """Days with events get a dot; national holidays are red and
        remembrance days underlined (1.2.2), with their name as tip. 1.2.3:
        drawn by NotchCalendar; the formats only carry the tips."""
        self.cal.setDateTextFormat(QDate(), QTextCharFormat())
        y, m = self.cal.yearShown(), self.cal.monthShown()
        first = dt.date(y, m, 1); last = (first + dt.timedelta(days=32)).replace(day=1) - dt.timedelta(days=1)
        events, holidays = set(), {}
        for start, _e, _x in nd.occurrences(self.notch.all_events(), first, last):
            d = start.date() if isinstance(start, dt.datetime) else start
            events.add(QDate(d.year, d.month, d.day))
        day = first
        while day <= last:
            found = self.notch.holidays_on(day)
            if found:
                q = QDate(day.year, day.month, day.day)
                national = any(h.get('kind') == 'holiday' and not h.get('regional') for h in found)
                holidays[q] = 'holiday' if national else 'remembrance'
                hf = QTextCharFormat(); hf.setToolTip('\n'.join(self.notch.holiday_name(h) for h in found))
                self.cal.setDateTextFormat(q, hf)
            day += dt.timedelta(days=1)
        self.cal.event_days, self.cal.holiday_days = events, holidays
        self.cal.update()

    def show_day(self):
        q = self.cal.selectedDate(); day = dt.date(q.year(), q.month(), q.day())
        self.day_title.setText(QLocale().toString(q, 'dddd, d MMMM'))
        self.events.clear()
        for h in self.notch.holidays_on(day):
            kind = _('National holiday') if h.get('kind') == 'holiday' and not h.get('regional') else _('Remembrance day')
            it = QListWidgetItem(icon('flag', 'emblem-important'), f"{self.notch.holiday_name(h)}\n{kind}")
            if h.get('kind') == 'holiday':
                it.setForeground(QColor(HOLIDAY_RED))
            self.events.addItem(it)
        nxt = self.notch.next_holiday()
        if nxt is not None:
            days, name = nxt
            when = _('today') if days == 0 else (_('tomorrow') if days == 1 else _('in {n} days').replace('{n}', str(days)))
            self.status_line.setText(_('Next holiday: {name}, {when}.').replace('{name}', name).replace('{when}', when))
        for start, end, e in nd.occurrences(self.notch.all_events(), day, day):
            when = start.strftime('%H:%M') + '–' + end.strftime('%H:%M') if isinstance(start, dt.datetime) else _('All day')
            text = f"{when}  {e.get('title', '')}" + (f"  ·  {e['place']}" if e.get('place') else '')
            it = QListWidgetItem(icon('x-office-calendar'), text); it.setData(Qt.UserRole, e)
            if e.get('url'):
                it.setToolTip(_('Double-click to join: ') + e['url'])
            self.events.addItem(it)
        if not self.events.count():
            self.events.addItem(QListWidgetItem(_('Nothing on this day.')))

    def add_event(self):
        text = self.text.text().strip()
        if not text:
            return
        try:
            from eduka_common import add_agenda
            q = self.cal.selectedDate()
            add_agenda(q.toString('yyyy-MM-dd'), self.time.time().toString('HH:mm'), text)
        except Exception:
            return
        self.text.clear(); self.refresh()

    def open_event(self, it):
        e = it.data(Qt.UserRole)
        if isinstance(e, dict) and e.get('url'):
            open_path(e['url'])

    def event_menu(self, pos):
        it = self.events.itemAt(pos)
        e = it.data(Qt.UserRole) if it is not None else None
        if not isinstance(e, dict):
            return
        m = QMenu(self)
        if e.get('url'):
            m.addAction(icon('call-start', 'internet-web-browser'), _('Join'), lambda: open_path(e['url']))
        if e.get('agenda'):
            def remove():
                from eduka_common import remove_agenda
                remove_agenda(e['agenda']); self.refresh()
            m.addAction(icon('edit-delete'), _('Remove'), remove)
        if not m.isEmpty():
            m.exec_(self.events.mapToGlobal(pos))


# ---------------------------------------------------------------- To-do
class TodoPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.edit = QLineEdit(); self.edit.setMaxLength(200)
        self.edit.setPlaceholderText(_('Add a to-do, e.g. "Maths homework tomorrow 2pm" or "Read every day"'))
        self.edit.returnPressed.connect(self.add); self.edit.textChanged.connect(self.preview)
        v.addLayout(self.row(self.edit, self.button(_('Clear done'), 'edit-clear', self.clear_done), stretch_at=0))
        self.hint = self.sub(); v.addWidget(self.hint)
        self.list = QListWidget(); self.list.itemChanged.connect(self.ticked)
        self.list.setContextMenuPolicy(Qt.CustomContextMenu); self.list.customContextMenuRequested.connect(self.menu)
        v.addWidget(self.list, 1)

    def focus(self):
        self.edit.setFocus()

    def preview(self, text):
        words, due, repeat = nd.parse_task(text)
        bits = []
        if due:
            bits.append('⏰ ' + nd.due_text(due, tr=_, fmt_date=_local_date))
        if repeat:
            bits.append('↻ ' + repeat_text(repeat))
        self.hint.setText('  ·  '.join(bits) if bits and text.strip() else
                          _('Times in everyday words: today, tomorrow, at 14:00, in 30 min, every Monday… (English, Tetun, Portuguese, Indonesian)'))

    def refresh(self):
        self.preview(self.edit.text())
        self.list.blockSignals(True); self.list.clear()
        for i, t in enumerate(self.notch.todos):
            extra = []
            if t['due']:
                extra.append(nd.due_text(t['due'], tr=_, fmt_date=_local_date))
            if t['repeat']:
                extra.append('↻ ' + repeat_text(t['repeat']))
            it = QListWidgetItem(t['text'] + (('   ' + ' · '.join(extra)) if extra else ''))
            it.setFlags(it.flags() | Qt.ItemIsUserCheckable); it.setCheckState(Qt.Checked if t['done'] else Qt.Unchecked)
            it.setData(Qt.UserRole, i)
            when = nd.due_datetime(t['due'])
            if t['done']:
                f = it.font(); f.setStrikeOut(True); it.setFont(f)
            elif when is not None and when < dt.datetime.now():
                it.setForeground(QColor('#e5484d'))
            self.list.addItem(it)
        self.list.blockSignals(False)

    def add(self):
        text = self.edit.text().strip()
        if not text:
            return
        words, due, repeat = nd.parse_task(text)
        self.notch.todos.insert(0, {'text': words, 'done': False, 'due': due, 'repeat': repeat, 'fired': ''})
        nd.save_todos(self.notch.todos); self.edit.clear(); self.refresh(); self.notch.update()

    def ticked(self, it):
        i = it.data(Qt.UserRole)
        if isinstance(i, int) and 0 <= i < len(self.notch.todos):
            t = self.notch.todos[i]
            if it.checkState() == Qt.Checked and not t['done']:
                self.notch.tick_todo(t)
            else:
                t['done'] = it.checkState() == Qt.Checked
            nd.save_todos(self.notch.todos); QTimer.singleShot(0, self.refresh); self.notch.update()

    def menu(self, pos):
        it = self.list.itemAt(pos)
        if it is None:
            return
        i = it.data(Qt.UserRole); t = self.notch.todos[i]
        m = QMenu(self)
        for label, minutes in ((_('Snooze 10 minutes'), 10), (_('Snooze 1 hour'), 60), (_('Snooze until tomorrow'), 24 * 60)):
            m.addAction(icon('alarm-symbolic', 'chronometer'), label, lambda mm=minutes: self.snooze(t, mm))
        m.addSeparator()
        m.addAction(icon('edit-delete'), _('Remove'), lambda: self.remove(t))
        m.exec_(self.list.mapToGlobal(pos))

    def snooze(self, t, minutes):
        t['due'] = nd.snooze(t['due'], minutes); t['fired'] = ''
        nd.save_todos(self.notch.todos); self.refresh(); self.notch.update()

    def remove(self, t):
        if t in self.notch.todos:
            self.notch.todos.remove(t); nd.save_todos(self.notch.todos); self.refresh(); self.notch.update()

    def clear_done(self):
        self.notch.todos[:] = [t for t in self.notch.todos if not t['done']]
        nd.save_todos(self.notch.todos); self.refresh(); self.notch.update()


def repeat_text(repeat):
    if repeat.startswith('weekday:'):
        names = (_('every Monday'), _('every Tuesday'), _('every Wednesday'), _('every Thursday'), _('every Friday'),
                 _('every Saturday'), _('every Sunday'))
        return names[int(repeat.split(':')[1])]
    return {'day': _('every day'), 'week': _('every week'), 'weekdays': _('every weekday')}.get(repeat, repeat)


# ---------------------------------------------------------------- Notes and flashcards
class NotesPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        side = QVBoxLayout(); side.setSpacing(self.s(6))
        self.list = QListWidget(); self.list.currentRowChanged.connect(self.choose); side.addWidget(self.list, 1)
        side.addLayout(self.row(self.button(_('New'), 'document-new', self.new), self.button(_('Delete'), 'edit-delete', self.delete)))
        row.addLayout(side, 2)
        self.stack = QStackedWidget(); row.addWidget(self.stack, 5)
        editor = QWidget(); ev = QVBoxLayout(editor); ev.setContentsMargins(0, 0, 0, 0)
        self.edit = QPlainTextEdit(); self.edit.setPlaceholderText(_('Write here. Lines like "question :: answer" become flashcards.'))
        self.edit.textChanged.connect(lambda: self.save_timer.start(700)); ev.addWidget(self.edit, 1)
        self.cards_hint = self.sub()
        ev.addLayout(self.row(self.cards_hint, None, self.button(_('Study the cards'), 'view-presentation', self.study), stretch_at=0))
        self.stack.addWidget(editor)
        study, sl = self.card()
        self.q = QLabel(); self.q.setObjectName('notchTitle'); self.q.setWordWrap(True); self.q.setAlignment(Qt.AlignCenter)
        f = self.q.font(); f.setPixelSize(self.s(18)); self.q.setFont(f)
        self.a = QLabel(); self.a.setObjectName('notchAccent'); self.a.setWordWrap(True); self.a.setAlignment(Qt.AlignCenter)
        self.count = self.sub(); self.count.setAlignment(Qt.AlignCenter)
        sl.addStretch(1); sl.addWidget(self.q); sl.addWidget(self.a); sl.addStretch(1); sl.addWidget(self.count)
        self.show_btn = self.button(_('Show the answer'), None, self.reveal, primary=True)
        sl.addLayout(self.row(None, self.button(_('Back to the note'), 'go-previous', lambda: self.stack.setCurrentIndex(0)),
                              self.show_btn, self.button(_('I knew it'), 'emblem-ok', lambda: self.next_card(True)),
                              self.button(_('Again'), 'view-refresh', lambda: self.next_card(False)), None))
        self.stack.addWidget(study)
        self.save_timer = QTimer(self); self.save_timer.setSingleShot(True); self.save_timer.timeout.connect(self.save)
        self.notes = nd.read_notes(); self.current = -1; self.deck = []; self.known = 0

    def refresh(self):
        self.list.blockSignals(True); self.list.clear()
        for n in self.notes:
            self.list.addItem(QListWidgetItem(icon('text-x-generic'), nd.note_title(n['text']) or _('(empty note)')))
        self.list.blockSignals(False)
        if not self.notes:
            self.new()
        elif 0 <= self.current < len(self.notes):
            self.list.setCurrentRow(self.current)
        else:
            self.list.setCurrentRow(0)

    def choose(self, row):
        if 0 <= row < len(self.notes):
            self.save(); self.current = row
            self.edit.blockSignals(True); self.edit.setPlainText(self.notes[row]['text']); self.edit.blockSignals(False)
            self.stack.setCurrentIndex(0); self.update_hint()

    def update_hint(self):
        n = len(nd.parse_cards(self.edit.toPlainText()))
        self.cards_hint.setText(_('{n} flashcards in this note').replace('{n}', str(n)) if n else '')

    def save(self):
        if 0 <= self.current < len(self.notes):
            text = self.edit.toPlainText()
            if text != self.notes[self.current]['text']:
                self.notes[self.current].update(text=text, time=time.time())
                nd.save('notes', self.notes)
                it = self.list.item(self.current)
                if it is not None:
                    it.setText(nd.note_title(text) or _('(empty note)'))
            self.update_hint()

    def new(self):
        self.save()
        self.notes.insert(0, {'id': str(int(time.time() * 1000)), 'text': '', 'time': time.time()})
        nd.save('notes', self.notes); self.current = 0; self.refresh(); self.edit.setFocus()

    def delete(self):
        if 0 <= self.current < len(self.notes):
            del self.notes[self.current]; nd.save('notes', self.notes); self.current = 0; self.refresh()

    def study(self):
        import random
        self.save()
        self.deck = nd.parse_cards(self.edit.toPlainText()); random.shuffle(self.deck); self.known = 0
        if not self.deck:
            self.cards_hint.setText(_('Write lines like "Capital of Timor-Leste :: Dili" to make flashcards.')); return
        self.stack.setCurrentIndex(1); self.show_card()

    def show_card(self):
        if not self.deck:
            self.q.setText(_('Well done! Every card is known.')); self.a.setText(''); self.show_btn.setEnabled(False)
            self.count.setText(''); return
        self.q.setText(self.deck[0][0]); self.a.setText(''); self.show_btn.setEnabled(True)
        self.count.setText(_('{k} known · {n} left').replace('{k}', str(self.known)).replace('{n}', str(len(self.deck))))

    def reveal(self):
        if self.deck:
            self.a.setText(self.deck[0][1])

    def next_card(self, knew):
        if not self.deck:
            return
        card = self.deck.pop(0)
        if knew:
            self.known += 1
        else:
            self.deck.append(card)
        self.show_card()

    def hidden(self):
        self.save()


# ---------------------------------------------------------------- World clock
class WorldPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        self.list = QListWidget(); row.addWidget(self.list, 5)
        plan, pl = self.card(_('Meeting planner'))
        self.slider = QSlider(Qt.Horizontal); self.slider.setRange(0, 23); self.slider.setValue(dt.datetime.now().hour)
        self.slider.valueChanged.connect(self.plan); pl.addWidget(self.slider)
        self.plan_text = QLabel(); self.plan_text.setWordWrap(True); self.plan_text.setTextFormat(Qt.RichText); pl.addWidget(self.plan_text, 1)
        pl.addWidget(self.sub(_('Green: a working hour there (8:00–17:00). Places: Eduka-Settings → Eduka-Norra.')))
        row.addWidget(plan, 4)

    def refresh(self):
        self.tick(); self.plan()

    def tick(self):
        self.list.clear()
        here = dt.datetime.now().astimezone()
        for name, zone in self.cfg['places']:
            t = nd.zone_now(zone, here)
            day = (t.date() - here.date()).days
            dd = {1: ' ' + _('tomorrow'), -1: ' ' + _('yesterday')}.get(day, '')
            # 1.2.7: day or night there (from 6:00 to 18:00 the sun is up).
            sun = 6 <= t.hour < 18
            it = QListWidgetItem(icon('weather-clear' if sun else 'weather-clear-night', 'preferences-system-time'),
                                 f"{name}   {t.strftime('%H:%M')}{dd}   ({nd.zone_difference(zone, here)} h)")
            it.setToolTip(_('Day') if sun else _('Night'))
            f = it.font(); f.setPixelSize(self.s(15)); f.setBold(True); it.setFont(f)
            self.list.addItem(it)

    def plan(self):
        hour = self.slider.value()
        here = dt.datetime.now().astimezone().replace(hour=hour, minute=0, second=0, microsecond=0)
        accent = self.notch.palette_colors()[3].name()
        lines = [f"<b>{_('Here')} {here.strftime('%H:%M')}</b>"]
        for name, zone in self.cfg['places']:
            t = nd.zone_now(zone, here)
            good = 8 <= t.hour < 17 and t.weekday() < 5
            lines.append(f"<span style='color:{'#2fb171' if good else accent}'>{h(name)} {t.strftime('%H:%M')}</span>")
        self.plan_text.setText('<br>'.join(lines))


# ---------------------------------------------------------------- Teleprompter
class TeleprompterPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.edit = QPlainTextEdit(); self.edit.setPlaceholderText(_('Paste the script here. It scrolls in a strip under the notch, '
                                                                       'near the camera, while you speak.'))
        path = nd.CONFIG_DIR/'prompter.txt'
        try:
            self.edit.setPlainText(path.read_text(encoding='utf-8')[:200000])
        except OSError:
            pass
        self.edit.textChanged.connect(lambda: self.save_timer.start(800)); v.addWidget(self.edit, 1)
        self.speed = QSpinBox(); self.speed.setRange(1, 10); self.speed.setValue(self.cfg['prompter_speed'])
        self.speed.setPrefix(_('Speed') + ' ')
        self.speed.valueChanged.connect(lambda val: self.strip() and self.strip().set_speed(val))
        v.addLayout(self.row(self.button(_('Start'), 'media-playback-start', self.start, primary=True),
                             self.button(_('Pause or go on'), 'media-playback-pause', lambda: self.strip() and self.strip().toggle()),
                             self.button(_('One line back'), 'go-up', lambda: self.strip() and self.strip().back()),
                             self.speed, None, self.button(_('Stop'), 'media-playback-stop', self.stop)))
        self.save_timer = QTimer(self); self.save_timer.setSingleShot(True)
        self.save_timer.timeout.connect(lambda: (nd.CONFIG_DIR.mkdir(parents=True, exist_ok=True),
                                                 (nd.CONFIG_DIR/'prompter.txt').write_text(self.edit.toPlainText(), encoding='utf-8')))

    def strip(self):
        return self.notch.extras.get('prompter')

    def start(self):
        import eduka_notch_extras as ex
        text = self.edit.toPlainText().strip()
        if not text:
            return
        self.stop()
        self.notch.extras['prompter'] = ex.Prompter(self.notch, text, self.speed.value(), self.cfg['prompter_size'])
        self.notch.close_notch()

    def stop(self):
        old = self.notch.extras.pop('prompter', None)
        if old is not None:
            old.stop()


# ---------------------------------------------------------------- Currency
class CurrencyPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        conv, cl = self.card()
        self.amount = QLineEdit('100'); self.amount.setPlaceholderText(_('Amount: 50rb, 1,5jt, 2k, 1.500.000'))
        self.amount.textChanged.connect(self.convert)
        self.src = QComboBox(); self.dst = QComboBox()
        for code, name in nd.CURRENCIES:
            self.src.addItem(f'{code} · {_(name)}', code); self.dst.addItem(f'{code} · {_(name)}', code)
        self.src.setCurrentIndex(max(0, self.src.findData(self.cfg['currency_from'])))
        self.dst.setCurrentIndex(max(0, self.dst.findData(self.cfg['currency_to'])))
        self.src.currentIndexChanged.connect(self.convert); self.dst.currentIndexChanged.connect(self.convert)
        swap = QToolButton(); swap.setObjectName('notchIcon'); swap.setIcon(icon('object-flip-vertical', 'view-refresh'))
        swap.setToolTip(_('Swap')); swap.clicked.connect(self.swap)
        cl.addWidget(self.amount); cl.addLayout(self.row(self.src, swap, self.dst, stretch_at=0))
        self.result = QLabel(); self.result.setObjectName('notchBig'); self.result.setWordWrap(True); cl.addWidget(self.result)
        self.rate = self.sub(); cl.addWidget(self.rate); cl.addStretch(1)
        row.addWidget(conv, 5)
        side, sl = self.card(_('Quick pairs'))
        for a, b in (('USD', 'IDR'), ('IDR', 'USD'), ('AUD', 'USD'), ('USD', 'EUR'), ('USD', 'AUD'), ('EUR', 'USD')):
            sl.addWidget(self.button(f'{a} → {b}', None, lambda a=a, b=b: self.pair(a, b)))
        sl.addStretch(1)
        self.update_btn = self.button(_('Update the rates'), 'view-refresh', self.fetch); sl.addWidget(self.update_btn)
        row.addWidget(side, 2)

    def pair(self, a, b):
        self.src.setCurrentIndex(self.src.findData(a)); self.dst.setCurrentIndex(self.dst.findData(b))

    def swap(self):
        a, b = self.src.currentIndex(), self.dst.currentIndex()
        self.src.setCurrentIndex(b); self.dst.setCurrentIndex(a)

    def refresh(self):
        self.convert()

    def convert(self, *_a):
        rates = nd.read_rates(); lang = _lang()
        amount = nd.parse_amount(self.amount.text())
        src, dst = self.src.currentData(), self.dst.currentData()
        if not rates:
            self.result.setText('—')
            self.rate.setText(_('No rates yet. "Update the rates" fetches the rates of the European Central Bank (internet).'))
            return
        if amount is None:
            self.result.setText('—'); self.rate.setText(_('Type an amount, e.g. 50rb, 1,5jt or 2k.')); return
        value = nd.convert(amount, src, dst, rates)
        one = nd.convert(1, src, dst, rates)
        self.result.setText(nd.money(value, dst, lang) if value is not None else '—')
        self.rate.setText(f"1 {src} = {nd.money(one, dst, lang) if one is not None else '?'}  ·  "
                          + _('rates of {d}').replace('{d}', rates.get('date', '?')))

    def fetch(self):
        self.update_btn.setEnabled(False); self.rate.setText(_('Fetching the rates…'))

        def done(res):
            self.update_btn.setEnabled(True)
            if not isinstance(res, dict) or not res:
                self.rate.setText(_('No connection: the last rates stay in use.'))
            self.convert()
        run_in_thread(self, nd.fetch_rates, done)


def _local_date(d):
    """'sex 4 dez' / 'Fri 4 Dec': a date in the language of the desktop."""
    return QLocale().toString(QDate(d.year, d.month, d.day), 'ddd d MMM')


def _lang():
    try:
        from eduka_common import ui_language
        return ui_language()
    except Exception:
        return 'en'


# ---------------------------------------------------------------- Day progress
class DayLine(QWidget):
    """The day from midnight to midnight: the hours gone, 6, 12 and 18
    o'clock, now, and the bedtime (1.2.7)."""

    def __init__(self, page):
        super().__init__()
        self.page = page; self.setMinimumHeight(page.s(28)); self.setMaximumHeight(page.s(28))

    def paintEvent(self, _e):
        s = self.page.s
        _bg, text, sub, accent, _line = self.page.notch.palette_colors()
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        w = self.width() - s(8); x0 = s(4); y = s(6); hgt = s(8)
        now = dt.datetime.now(); part = (now.hour * 3600 + now.minute * 60 + now.second) / 86400
        track = QColor(sub); track.setAlpha(60)
        p.setPen(Qt.NoPen); p.setBrush(track); p.drawRoundedRect(QRectF(x0, y, w, hgt), hgt / 2, hgt / 2)
        p.setBrush(accent); p.drawRoundedRect(QRectF(x0, y, max(hgt, w * part), hgt), hgt / 2, hgt / 2)
        f = QFont(self.font()); f.setPixelSize(s(10)); p.setFont(f)
        for hour in (6, 12, 18):
            x = x0 + w * hour / 24
            p.setPen(QPen(sub, 1)); p.drawLine(QPointF(x, y + hgt + s(1)), QPointF(x, y + hgt + s(4)))
            p.drawText(QRectF(x - s(20), y + hgt + s(4), s(40), s(12)), Qt.AlignCenter, f'{hour}:00')
        bed = self.page.cfg.get('bedtime') or ''
        if re.fullmatch(r'\d{1,2}:\d{2}', bed):
            hh, mm = (int(v) for v in bed.split(':'))
            x = x0 + w * (hh * 60 + mm) / 1440
            p.setPen(Qt.NoPen); p.setBrush(QColor('#6d5bd0'))
            p.drawEllipse(QPointF(x, y + hgt / 2), s(6), s(6))
            p.setPen(QColor('#ffffff')); f.setPixelSize(s(9)); p.setFont(f)
            p.drawText(QRectF(x - s(6), y + hgt / 2 - s(6), s(12), s(12)), Qt.AlignCenter, '☾')
        p.setPen(Qt.NoPen); p.setBrush(text)
        p.drawEllipse(QPointF(x0 + w * part, y + hgt / 2), s(3), s(3))
        p.end()


class ProgressPage(Page):
    def build(self):
        grid = QGridLayout(self); grid.setContentsMargins(0, 0, 0, 0); grid.setSpacing(self.s(10))
        self.rows = {}
        for i, (key, title) in enumerate((('day', _('Today')), ('week', _('This week')), ('month', _('This month')),
                                          ('year', _('This year')))):
            c, cl = self.card()
            name = QLabel(title); name.setObjectName('notchTitle')
            pct = QLabel(); pct.setObjectName('notchBig'); pct.setStyleSheet(f'font-size:{self.s(30)}px;')
            bar = QProgressBar(); bar.setRange(0, 1000); bar.setTextVisible(False)
            left = self.sub()
            cl.addWidget(name); cl.addWidget(pct); cl.addWidget(bar); cl.addWidget(left)
            if key == 'day':
                # 1.2.7: the timeline of today, with the bedtime.
                self.line = DayLine(self); cl.addWidget(self.line); bar.hide()
            cl.addStretch(1)
            grid.addWidget(c, i // 2, i % 2); self.rows[key] = (pct, bar, left)

    def refresh(self):
        self.tick()

    def tick(self):
        now = dt.datetime.now(); pr = nd.progress(now)
        ends = {'day': dt.datetime.combine(now.date() + dt.timedelta(days=1), dt.time()),
                'week': dt.datetime.combine(now.date() + dt.timedelta(days=7 - now.weekday()), dt.time()),
                'month': dt.datetime.combine((now.date().replace(day=1) + dt.timedelta(days=32)).replace(day=1), dt.time()),
                'year': dt.datetime(now.year + 1, 1, 1)}
        for key, (pct, bar, left) in self.rows.items():
            pct.setText(f'{pr[key] * 100:.1f} %'); bar.setValue(int(pr[key] * 1000))
            rest = ends[key] - now
            left.setText(_('{t} left').replace('{t}', nd.duration_text(rest.total_seconds(), _) if rest.days < 1 else
                                               _('{n} days').replace('{n}', str(rest.days))))
        self.line.update()
        bed = self.cfg.get('bedtime') or ''
        day_left = self.rows['day'][2]
        if re.fullmatch(r'\d{1,2}:\d{2}', bed):
            hh, mm = (int(v) for v in bed.split(':'))
            at = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
            if at < now - dt.timedelta(hours=6):
                at += dt.timedelta(days=1)
            if at > now:
                day_left.setText(_('Bedtime {time}: in {t}').replace('{time}', bed)
                                 .replace('{t}', nd.duration_text((at - now).total_seconds(), _)))
            else:
                day_left.setText(_('Bedtime {time}: it is time to sleep').replace('{time}', bed))
        day_left.setToolTip(_('A bedtime: Eduka-Settings → Eduka-Norra → Features.'))


# ---------------------------------------------------------------- Pomodoro & timer
class TimerPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        left, ll = self.card()
        modes = QHBoxLayout(); self.mode_buttons = {}
        from PyQt5.QtWidgets import QButtonGroup
        group = QButtonGroup(self); group.setExclusive(True)
        t = self.notch.timer
        for key, title in (('timer', _('Class timer')), ('pomodoro', _('Pomodoro')), ('stopwatch', _('Stopwatch'))):
            b = QPushButton(title); b.setCheckable(True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, k=key: (t.set_mode(k), t.set_minutes(self.cfg['timer_minutes']) if k == 'timer' else None))
            group.addButton(b); modes.addWidget(b); self.mode_buttons[key] = b
        modes.addStretch(1); ll.addLayout(modes)
        self.big = QLabel('10:00'); self.big.setObjectName('notchBig'); self.big.setAlignment(Qt.AlignCenter); ll.addWidget(self.big, 1)
        self.hint = self.sub(); self.hint.setAlignment(Qt.AlignCenter); ll.addWidget(self.hint)
        self.start_button = self.button(_('Start'), None, t.toggle, primary=True)
        self.plus = self.button(_('+1 minute'), None, t.add_minute)
        ll.addLayout(self.row(None, self.start_button, self.button(_('Reset'), None, t.reset), self.plus, None))
        row.addWidget(left, 3)
        right, rl = self.card(_('Minutes'))
        grid = QGridLayout(); grid.setSpacing(self.s(6))
        for i, m in enumerate((1, 3, 5, 10, 15, 20, 30, 45)):
            grid.addWidget(self.button(str(m), None, lambda n=m: (t.set_minutes(n), t.start())), i // 4, i % 4)
        rl.addLayout(grid)
        self.minutes = QSpinBox(); self.minutes.setRange(1, 180); self.minutes.setValue(self.cfg['timer_minutes'])
        self.minutes.setSuffix(' ' + _('min'))
        rl.addLayout(self.row(self.minutes, self.button(_('Set'), None, lambda: t.set_minutes(self.minutes.value())), stretch_at=0))
        self.pomo = self.sub(); rl.addWidget(self.pomo); rl.addStretch(1)
        row.addWidget(right, 2)

    def refresh(self):
        t = self.notch.timer
        self.mode_buttons[t.mode].setChecked(True)
        self.big.setText(t.text())
        self.start_button.setText(_('Pause') if t.running else (_('Go on') if t.active() and t.mode != 'stopwatch'
                                                                  and 0 < t.seconds() < t.total else _('Start')))
        self.plus.setVisible(t.mode == 'timer')
        if t.mode == 'pomodoro':
            self.hint.setText((_('Work') if t.phase == 'work' else _('Break')) + ' · ' + _('{n} done').replace('{n}', str(t.rounds)))
        elif t.mode == 'stopwatch':
            self.hint.setText(_('The stopwatch counts up.'))
        else:
            self.hint.setText(_('The closed notch counts down; a chime rings at the end.'))
        self.pomo.setText(_('Pomodoro: {w} minutes of work, then {b} minutes of break.')
                          .replace('{w}', str(t.work // 60)).replace('{b}', str(t.rest // 60)))

    def tick(self):
        self.big.setText(self.notch.timer.text())


# ---------------------------------------------------------------- Health
class Breath(QWidget):
    """A circle that grows (breathe in 4 s), stays (4 s) and shrinks (6 s)."""
    def __init__(self, notch):
        super().__init__(); self.notch = notch; self.t0 = None; self.setMinimumSize(notch.s(120), notch.s(120))
        self.timer = QTimer(self); self.timer.setInterval(50); self.timer.timeout.connect(self.update)

    def toggle(self):
        if self.timer.isActive():
            self.timer.stop(); self.t0 = None
        else:
            self.t0 = time.monotonic(); self.timer.start()
        self.update()

    def phase(self):
        if self.t0 is None:
            return _('Press Start and breathe with the circle.'), 0.3
        x = (time.monotonic() - self.t0) % 14
        if x < 4:
            return _('Breathe in'), 0.3 + 0.7 * x / 4
        if x < 8:
            return _('Hold'), 1.0
        return _('Breathe out'), 1.0 - 0.7 * (x - 8) / 6

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        text, k = self.phase()
        accent = self.notch.palette_colors()[3]
        r = min(self.width(), self.height()) / 2 - 6
        c = QColor(accent); c.setAlpha(70); p.setPen(Qt.NoPen); p.setBrush(c)
        p.drawEllipse(QRectF(self.width() / 2 - r, self.height() / 2 - r, 2 * r, 2 * r))
        c.setAlpha(200); p.setBrush(c)
        rr = r * k
        p.drawEllipse(QRectF(self.width() / 2 - rr, self.height() / 2 - rr, 2 * rr, 2 * rr))
        p.setPen(self.notch.palette_colors()[1]); f = p.font(); f.setBold(True); p.setFont(f)
        p.drawText(self.rect(), Qt.AlignCenter | Qt.TextWordWrap, text)


class HealthPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        water, wl = self.card(_('Water today'))
        self.glasses = QLabel(); self.glasses.setObjectName('notchBig'); self.glasses.setAlignment(Qt.AlignCenter)
        wl.addWidget(self.glasses)
        self.wbar = QProgressBar(); self.wbar.setTextVisible(False); wl.addWidget(self.wbar)
        wl.addLayout(self.row(self.button(_('+1 glass'), 'list-add', lambda: self.water(1), primary=True),
                              self.button('−', None, lambda: self.water(-1))))
        wl.addStretch(1)
        row.addWidget(water, 3)
        breath, bl = self.card(_('Breathing'))
        self.breath = Breath(self.notch); bl.addWidget(self.breath, 1)
        bl.addWidget(self.button(_('Start or stop'), 'media-playback-start', self.breath.toggle))
        row.addWidget(breath, 3)
        rem, rl = self.card(_('Reminders'))
        self.rem = self.sub(); rl.addWidget(self.rem)
        self.eye = QLabel(); self.eye.setObjectName('notchAccent'); rl.addWidget(self.eye)
        rl.addWidget(self.button(_('Rest the eyes now (20 s)'), 'view-visible', self.eyes_now))
        rl.addStretch(1)
        row.addWidget(rem, 3)
        self.eye_left = 0

    def data(self):
        d = nd.load('health', {})
        return d if isinstance(d, dict) else {}

    def water(self, n):
        d = self.data(); key = dt.date.today().isoformat()
        d[key] = max(0, int(d.get(key, 0)) + n)
        for k in sorted(d)[:-30]:
            d.pop(k, None)
        nd.save('health', d); self.refresh()

    def refresh(self):
        n = int(self.data().get(dt.date.today().isoformat(), 0)); goal = self.cfg['water_goal']
        self.glasses.setText(f'{n} / {goal}'); self.wbar.setRange(0, goal); self.wbar.setValue(min(n, goal))
        bits = []
        bits.append(_('Water every {n} min').replace('{n}', str(self.cfg['water_every'])) if self.cfg['water_every'] else _('Water: off'))
        bits.append(_('A break every {n} min').replace('{n}', str(self.cfg['break_every'])) if self.cfg['break_every'] else _('Breaks: off'))
        bits.append(_('Eyes 20-20-20: on') if self.cfg['eyes'] else _('Eyes 20-20-20: off'))
        self.rem.setText('\n'.join(bits) + '\n' + _('Eduka-Settings → Eduka-Norra sets them.'))

    def eyes_now(self):
        self.eye_left = 20; self.tick()

    def tick(self):
        if self.eye_left > 0:
            self.eye_left -= 1
            self.eye.setText(_('Look far away… {n} s').replace('{n}', str(self.eye_left)) if self.eye_left else _('Done. Thank you!'))

    def hidden(self):
        self.breath.timer.stop()


# ---------------------------------------------------------------- Screen time
class Bars(QWidget):
    """Seven days of screen time."""
    def __init__(self, notch):
        super().__init__(); self.notch = notch; self.days = []; self.setMinimumHeight(notch.s(90))

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        _b, text, sub, accent, _l = self.notch.palette_colors()
        if not self.days:
            return
        top = max(3600, max(v for _d, v in self.days)); n = len(self.days); w = self.width() / n
        for i, (d, v) in enumerate(self.days):
            hh = (self.height() - 18) * v / top
            c = QColor(accent); c.setAlpha(255 if i == n - 1 else 150); p.setPen(Qt.NoPen); p.setBrush(c)
            p.drawRoundedRect(QRectF(i * w + w * 0.2, self.height() - 16 - hh, w * 0.6, hh), 4, 4)
            p.setPen(sub); p.drawText(QRectF(i * w, self.height() - 15, w, 14), Qt.AlignCenter, d)


class ScreenTimePage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        today, tl = self.card(_('Today'))
        self.total = QLabel(); self.total.setObjectName('notchBig'); tl.addWidget(self.total)
        self.apps = QListWidget(); tl.addWidget(self.apps, 1)
        row.addWidget(today, 4)
        week, wl = self.card(_('The last 7 days'))
        self.bars = Bars(self.notch); wl.addWidget(self.bars, 1)
        wl.addWidget(self.sub(_('Counted while the keyboard or the mouse is used; kept on this computer only.')))
        row.addWidget(week, 4)

    def refresh(self):
        data = nd.screen_time(); today = data.get(dt.date.today().isoformat(), {})
        self.total.setText(nd.duration_text(today.get('total', 0), _))
        self.apps.clear()
        for name, secs in sorted((today.get('apps') or {}).items(), key=lambda x: -x[1])[:8]:
            self.apps.addItem(f'{name}   {nd.duration_text(secs, _)}')
        days = []
        for k in range(6, -1, -1):
            d = dt.date.today() - dt.timedelta(days=k)
            days.append((d.strftime('%a')[:2], int((data.get(d.isoformat()) or {}).get('total', 0))))
        self.bars.days = days; self.bars.update()


# ---------------------------------------------------------------- When the PC is left
class AwayPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(8))
        c, cl = self.card(_('When the computer is left alone'))
        self.state = self.sub(); cl.addWidget(self.state)
        cl.addWidget(self.sub(_('Eduka-Norra shows a minute of warning first; a click on it stops the action.')))
        v.addWidget(c)
        now, nl = self.card(_('Now'))
        nl.addLayout(self.row(self.button(_('Lock'), 'system-lock-screen', lambda: run_detached(['eduka-session-action', '--now', 'lock'])),
                              self.button(_('Sleep'), 'system-suspend', lambda: self.notch.countdown('suspend', 10)),
                              self.button(_('Shut down in a minute'), 'system-shutdown', lambda: self.notch.countdown('shutdown', 60)),
                              None))
        v.addWidget(now); v.addStretch(1)

    def refresh(self):
        names = {'lock': _('lock the screen'), 'suspend': _('sleep'), 'hibernate': _('hibernate'), 'shutdown': _('shut down')}
        lines = []
        if self.cfg['away_minutes']:
            lines.append(_('After {n} minutes without keyboard or mouse: {a}.').replace('{n}', str(self.cfg['away_minutes']))
                         .replace('{a}', names[self.cfg['away_action']]))
        else:
            lines.append(_('Nothing happens when the computer is left alone.'))
        if self.cfg['shutdown_time']:
            lines.append(_('Every day at {t}: {a}.').replace('{t}', self.cfg['shutdown_time']).replace('{a}', names[self.cfg['shutdown_action']]))
        lines.append(_('Eduka-Settings → Eduka-Norra changes this.'))
        self.state.setText('\n'.join(lines))


# ---------------------------------------------------------------- AI chat and translation
class Streamer(QWidget):
    """Carries the pieces of an answer from the thread to the page."""
    piece = pyqtSignal(str)


# 1.2.8: the chat page of each AI in the web browser, for a question without
# a key ({q}: the question in the address; it is also put in the clipboard).
AI_WEB = {'claude': 'https://claude.ai/new?q={q}', 'openai': 'https://chatgpt.com/?q={q}',
          'gemini': 'https://gemini.google.com/app', 'copilot': 'https://copilot.microsoft.com/?q={q}',
          'deepseek': 'https://chat.deepseek.com/', 'grok': 'https://grok.com/?q={q}'}
AI_NAMES = {'claude': 'Claude', 'openai': 'ChatGPT', 'gemini': 'Gemini', 'copilot': 'Copilot', 'deepseek': 'DeepSeek',
            'grok': 'Grok', 'compatible': 'Server', 'ollama': 'Ollama'}


def ai_error_text(err):
    if err.startswith('request: '):
        return _('The request was not accepted: ') + err[9:]
    return {'sdk': _('Claude needs its library: Eduka-Settings → Eduka-Norra → AI → "Install the Claude library".'),
            'key': _('The key of the AI service is missing or not valid. Eduka-Settings → Eduka-Norra → Features → AI.'),
            'permission': _('This key may not use this model.'), 'model': _('This model does not exist (check the name).'),
            'busy': _('Too many questions at once; wait a moment.'), 'server': _('The AI service has a problem; try later.'),
            'offline': _('No connection to the AI service (internet, or Ollama not running).'),
            'refusal': _('The AI declined to answer this request.'),
            'web': _('Microsoft Copilot answers only in the web browser; for answers here choose another AI '
                     '(Eduka-Settings → Eduka-Norra → Features → AI).')}.get(err, err)


def ai_in_browser(cfg):
    """True when the chosen AI answers in the web browser: Copilot always,
    Claude, ChatGPT, Gemini, DeepSeek and Grok while they have no key."""
    provider = cfg['ai_provider']
    if provider == 'copilot':
        return True
    if provider == 'claude':
        import eduka_notch_claude as cl
        return not cl.key_present(nd.read_key())
    if provider in ('openai', 'gemini', 'deepseek', 'grok'):
        import eduka_norra_ai as nai
        return not nai.read_key(provider)
    return False


def ai_web_address(provider, question):
    import urllib.parse
    return AI_WEB.get(provider, AI_WEB['openai']).replace('{q}', urllib.parse.quote(question[:1500]))


def ai_ask(notch, messages, system, on_piece):
    cfg = notch.cfg
    provider = cfg['ai_provider']
    if provider == 'copilot':
        return '', 'web'
    if provider in ('openai', 'gemini', 'deepseek', 'grok', 'compatible'):
        # 1.2.7: ChatGPT, Gemini and servers that speak the OpenAI API;
        # 1.2.8: DeepSeek and Grok.
        import eduka_norra_ai as nai
        return nai.ask(provider, messages, system=system, model=cfg.get(provider + '_model') or '',
                       url=cfg.get('compatible_url', ''), on_text=on_piece)
    if provider == 'ollama':
        import eduka_notch_ollama as ol
        return ol.ask(messages, system=system, model=cfg['ollama_model'], url=cfg['ollama_url'] or ol.DEFAULT_URL, on_text=on_piece)
    import eduka_notch_claude as cl
    return cl.ask(messages, system=system, model=cfg['ai_model'] or cl.DEFAULT_MODEL, api_key=nd.read_key(), on_text=on_piece)


class AiPage(Page):
    """The AI chat. 1.2.8: the AI is chosen here too (Claude, ChatGPT,
    Gemini, Copilot, DeepSeek, Grok, a server, Ollama); without a key the
    question opens in the chat page of that AI in the web browser."""

    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.view = QTextBrowser(); self.view.setOpenLinks(False)       # 1.2.8: links without xdg-open
        self.view.anchorClicked.connect(lambda url: (self.notch.close_notch(), open_path(url.toString())))
        v.addWidget(self.view, 1)
        self.pick = QComboBox(); self.pick.setAccessibleName(_('AI'))
        for key, _name in self.notch_providers():
            self.pick.addItem(_(AI_NAMES.get(key, key)), key)
        self.pick.setToolTip(_('The AI that answers (Eduka-Settings → Eduka-Norra → Features → AI)'))
        self.pick.currentIndexChanged.connect(self.choose)
        self.edit = QLineEdit(); self.edit.setPlaceholderText(_('Ask something, in any language…'))
        self.edit.returnPressed.connect(self.send)
        self.send_btn = self.button(_('Send'), 'document-send', self.send, primary=True)
        v.addLayout(self.row(self.edit, self.send_btn, self.button(_('New chat'), 'document-new', self.new), stretch_at=0))
        self.status_line = self.sub()
        v.addLayout(self.row(self.pick, self.status_line, stretch_at=1))
        self.history = [m for m in nd.load('chat', []) if isinstance(m, dict) and m.get('role') in ('user', 'assistant')][-20:]
        self.streamer = Streamer(); self.streamer.piece.connect(self.add_piece); self.partial = ''

    @staticmethod
    def notch_providers():
        from eduka_notch import PROVIDERS
        return PROVIDERS

    def focus(self):
        self.edit.setFocus()

    def apply_config(self):
        self.pick.blockSignals(True)
        self.pick.setCurrentIndex(max(0, self.pick.findData(self.cfg['ai_provider'])))
        self.pick.blockSignals(False)

    def choose(self, _i=0):
        """Another AI chosen in the tab: kept in the settings of Eduka-Norra."""
        key = self.pick.currentData()
        if not key or key == self.cfg['ai_provider']:
            return
        self.cfg['ai_provider'] = key
        try:
            from eduka_common import read_panel_config, save_panel_config
            n = dict(read_panel_config().get('notch') or {}); n['ai_provider'] = key
            save_panel_config({'notch': n})
        except Exception:
            pass
        self.refresh()

    def refresh(self):
        cfg = self.cfg
        self.apply_config()
        web = ai_in_browser(cfg)
        self.send_btn.setText(' ' + (_('In the browser') if web else _('Send')))
        self.send_btn.setIcon(icon('internet-web-browser' if web else 'document-send'))
        provider = cfg['ai_provider']
        if web:
            name = AI_NAMES.get(provider, provider)
            self.status_line.setText(
                (_('Microsoft Copilot answers in the web browser (copilot.microsoft.com).') if provider == 'copilot' else
                 _('No key for {name}: the question opens in its chat page in the web browser. With a key '
                   '(Eduka-Settings → Eduka-Norra → Features → AI) the answers come here.').replace('{name}', name))
                + '  ·  ' + _('Answers can be wrong: check what matters.'))
        else:
            model = {'claude': cfg['ai_model'], 'ollama': cfg['ollama_model'] or _('first model')}.get(
                provider, cfg.get(provider + '_model') or '')
            where = (cfg.get('compatible_url') or _('server')) if provider == 'compatible' else ''
            self.status_line.setText(' · '.join(x for x in (where, model) if x) + '  ·  ' +
                                     _('Answers can be wrong: check what matters.'))
        self.render()

    def ask_in_browser(self, text):
        """The question goes to the chat page of the AI (and the clipboard)."""
        provider = self.cfg['ai_provider']
        QApplication.clipboard().setText(text)
        self.edit.clear(); self.notch.close_notch()
        open_path(ai_web_address(provider, text))
        self.status_line.setText(_('{name} opens in the web browser; the question is also in the clipboard (Ctrl+V).')
                                 .replace('{name}', AI_NAMES.get(provider, provider)))

    def render(self):
        accent = self.notch.palette_colors()[3].name()
        parts = []
        for m in self.history + ([{'role': 'assistant', 'content': self.partial}] if self.partial else []):
            who = _('You') if m['role'] == 'user' else 'Eduka'
            color = accent if m['role'] == 'user' else '#2fb171'
            parts.append(f"<p><b style='color:{color}'>{h(who)}</b><br>{h(m['content']).replace(chr(10), '<br>')}</p>")
        self.view.setHtml(''.join(parts) or f"<p>{h(_('Ask about a lesson, a word, a sum or a text to write.'))}</p>")
        self.view.verticalScrollBar().setValue(self.view.verticalScrollBar().maximum())

    def add_piece(self, piece):
        self.partial += piece; self.render()

    def system(self):
        import eduka_notch_claude as cl
        today = dt.datetime.now().strftime('%A %d %B %Y, %H:%M')
        todos = [t['text'] for t in self.notch.todos if not t['done']][:5]
        return cl.CHAT_SYSTEM + f'\nToday is {today}.' + (f" The person's open to-dos: {'; '.join(todos)}." if todos else '')

    def send(self):
        text = self.edit.text().strip()
        if not text or not self.send_btn.isEnabled():
            return
        if ai_in_browser(self.cfg):
            self.ask_in_browser(text)
            return
        self.history.append({'role': 'user', 'content': text}); self.edit.clear(); self.partial = ''
        self.send_btn.setEnabled(False); self.status_line.setText(_('Thinking…')); self.render()
        messages = [{'role': m['role'], 'content': m['content']} for m in self.history[-16:]]
        system = self.system()

        def work():
            return ai_ask(self.notch, messages, system, self.streamer.piece.emit)

        def done(res):
            self.send_btn.setEnabled(True)
            answer, err = res if isinstance(res, tuple) else ('', str(res))
            self.partial = ''
            if err:
                self.status_line.setText(ai_error_text(err))
                if answer:
                    self.history.append({'role': 'assistant', 'content': answer})
            else:
                self.history.append({'role': 'assistant', 'content': answer}); self.refresh()
            nd.save('chat', self.history[-30:]); self.render()
        run_in_thread(self, work, done)

    def new(self):
        self.history = []; nd.save('chat', []); self.render()


class TranslatePage(Page):
    """1.2.8: a translation service the person chooses (Google Translate,
    Microsoft Bing Translator, DeepL, LibreTranslate), not an AI
    (eduka_translate). The choice and the language are remembered."""

    def build(self):
        import eduka_translate as tr
        self.tr = tr
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        left = QVBoxLayout(); left.setSpacing(self.s(6))
        self.src = QPlainTextEdit(); self.src.setPlaceholderText(_('Text to translate (Ctrl+Enter translates)'))
        from PyQt5.QtGui import QKeySequence
        from PyQt5.QtWidgets import QShortcut
        for keys in ('Ctrl+Return', 'Ctrl+Enter'):        # 1.2.7
            sc = QShortcut(QKeySequence(keys), self.src); sc.setContext(Qt.WidgetShortcut); sc.activated.connect(self.translate)
        saved = nd.load('translate', {}) or {}
        self.provider = QComboBox(); self.provider.setAccessibleName(_('Translator'))
        for key, name in tr.PROVIDERS:
            self.provider.addItem(_(name), key)
        self.provider.setCurrentIndex(max(0, self.provider.findData(saved.get('provider', 'google'))))
        self.provider.currentIndexChanged.connect(lambda _i: (self.remember(), self.status_line.setText(self.hint())))
        left.addWidget(self.provider); left.addWidget(self.src, 1)
        right = QVBoxLayout(); right.setSpacing(self.s(6))
        self.target = QComboBox(); self.target.setAccessibleName(_('Translate into'))
        for code, name in tr.LANGUAGES:
            self.target.addItem(_(name), code)
        self.target.setCurrentIndex(max(0, self.target.findData(saved.get('target') or self.cfg['translate_to'])))
        self.target.currentIndexChanged.connect(lambda _i: self.remember())
        self.go = self.button(_('Translate'), 'preferences-desktop-locale', self.translate, primary=True)
        self.go.setToolTip(_('Translate') + '  (Ctrl+Enter)')
        right.addLayout(self.row(self.target, self.go, stretch_at=0))
        self.out = QPlainTextEdit(); self.out.setReadOnly(True); right.addWidget(self.out, 1)
        self.status_line = self.sub(); self.status_line.setWordWrap(True)
        right.addWidget(self.status_line)
        right.addLayout(self.row(None, self.button(_('In the browser'), 'internet-web-browser', self.web),
                                 self.button(_('Copy'), 'edit-copy', lambda: QApplication.clipboard().setText(self.out.toPlainText())),
                                 stretch_at=0))
        row.addLayout(left, 1); row.addLayout(right, 1)
        self.status_line.setText(self.hint())

    def hint(self):
        name = self.tr.NAMES.get(self.provider.currentData(), 'Google Translate')
        return _('The text goes to {name}.').replace('{name}', name)

    def remember(self):
        nd.save('translate', {'provider': self.provider.currentData(), 'target': self.target.currentData()})

    def focus(self):
        self.src.setFocus()

    def web(self):
        text = self.src.toPlainText().strip()
        self.notch.close_notch()
        from eduka_notch import open_path
        open_path(self.tr.web_page(text, self.target.currentData(), self.provider.currentData(),
                                   server=self.cfg.get('libre_url', '')))

    def translate(self):
        text = self.src.toPlainText().strip()
        if not text or not self.go.isEnabled():
            return
        provider, target = self.provider.currentData(), self.target.currentData()
        self.out.clear(); self.go.setEnabled(False); self.status_line.setText(_('Translating…'))
        server = self.cfg.get('libre_url', '')
        tr = self.tr

        def work():
            try:
                return tr.translate(text, target, provider=provider, server=server)
            except tr.TranslateError as e:
                return str(e)

        def done(res):
            self.go.setEnabled(True)
            name = tr.NAMES.get(provider, provider)
            if isinstance(res, tuple):
                out, lang = res
                self.out.setPlainText(out)
                src = tr.LANGUAGE_NAMES.get(str(lang or '').split('-')[0].lower(), '')
                self.status_line.setText(name + (' · ' + _('from {language}').replace('{language}', _(src)) if src else ''))
                return
            reasons = {'offline': _('No connection to {name}. Is the internet on?'),
                       'busy': _('{name} is busy or asks for a pause. Try again in a minute, or "In the browser".'),
                       'key': _('{name} needs a key: Eduka-Settings → Eduka-Norra → Features → Translation.'),
                       'language': _('{name} does not know this language. Google Translate knows Tetun.'),
                       'server': _('{name} did not answer as expected. Try "In the browser" or another translator.')}
            self.status_line.setText(reasons.get(res, _('{name}: {error}').replace('{error}', str(res))).replace('{name}', name))
        run_in_thread(self, work, done)


# ---------------------------------------------------------------- Shelf & drop
class ShelfList(QListWidget):
    """Files of the shelf; they can be dragged into a program."""
    def mimeData(self, items):
        data = QMimeData(); data.setUrls([QUrl.fromLocalFile(i.data(Qt.UserRole)) for i in items])
        return data

    def mimeTypes(self):
        return ['text/uri-list']


IMAGE_EXT = ('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.gif', '.tif', '.tiff')
VIDEO_EXT = ('.mp4', '.mkv', '.webm', '.avi', '.mov', '.m4v', '.3gp')


def unique_path(path):
    path = Path(path)
    if not path.exists():
        return path
    for i in range(2, 1000):
        cand = path.with_name(f'{path.stem} ({i}){path.suffix}')
        if not cand.exists():
            return cand
    return path


def shrink_picture(path, longest=1600, quality=82):
    reader = QImageReader(path); reader.setAutoTransform(True)
    img = reader.read()
    if img.isNull():
        return None
    if max(img.width(), img.height()) > longest:
        img = img.scaled(longest, longest, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    out = unique_path(Path(path).with_name(Path(path).stem + '-small.jpg'))
    return str(out) if img.convertToFormat(img.Format_RGB32).save(str(out), 'JPG', quality) else None


def convert_picture(path, fmt):
    reader = QImageReader(path); reader.setAutoTransform(True)
    img = reader.read()
    if img.isNull():
        return None
    out = unique_path(Path(path).with_suffix('.' + fmt.lower()))
    if fmt == 'JPG':
        img = img.convertToFormat(img.Format_RGB32)
    return str(out) if img.save(str(out), fmt, 90) else None


def shrink_video(path):
    if not shutil.which('ffmpeg'):
        return None
    out = unique_path(Path(path).with_name(Path(path).stem + '-small.mp4'))
    r = subprocess.run(['ffmpeg', '-nostdin', '-loglevel', 'error', '-i', path, '-vf', "scale='min(1280,iw)':-2",
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', '-c:a', 'aac', '-b:a', '96k', str(out)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return str(out) if r.returncode == 0 and out.exists() else None


def shrink_pdf(path):
    if not shutil.which('gs'):
        return None
    out = unique_path(Path(path).with_name(Path(path).stem + '-small.pdf'))
    r = subprocess.run(['gs', '-sDEVICE=pdfwrite', '-dCompatibilityLevel=1.4', '-dPDFSETTINGS=/ebook', '-dNOPAUSE', '-dQUIET',
                        '-dBATCH', f'-sOutputFile={out}', path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return str(out) if r.returncode == 0 and out.exists() else None


def ocr_text(path):
    if not shutil.which('tesseract'):
        return None
    langs = quiet_run(['tesseract', '--list-langs'])
    pick = '+'.join(x for x in ('eng', 'por', 'ind') if re.search(rf'^{x}$', langs, re.M)) or 'eng'
    return quiet_run(['tesseract', path, '-', '-l', pick], 120).strip()


def zip_files(paths):
    import zipfile
    first = Path(paths[0])
    out = unique_path(first.parent/((first.stem if len(paths) == 1 else first.parent.name or 'files') + '.zip'))
    with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
        for p in paths:
            p = Path(p)
            if p.is_dir():
                for f in p.rglob('*'):
                    if f.is_file():
                        z.write(f, p.name + '/' + str(f.relative_to(p)))
            elif p.is_file():
                z.write(p, p.name)
    return str(out)


def extract_archive(path):
    p = Path(path)
    out = unique_path(p.parent/re.sub(r'\.(tar\.gz|tar\.bz2|tar\.xz|tgz|zip|tar)$', '', p.name))
    out.mkdir(parents=True)
    shutil.unpack_archive(str(p), str(out))
    return str(out)


class ShelfPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.list = ShelfList(); self.list.setViewMode(QListWidget.IconMode)
        self.list.setIconSize(QSize(self.s(40), self.s(40))); self.list.setGridSize(QSize(self.s(104), self.s(80)))
        self.list.setResizeMode(QListWidget.Adjust); self.list.setMovement(QListWidget.Static); self.list.setWordWrap(True)
        self.list.setSelectionMode(QAbstractItemView.ExtendedSelection)
        self.list.setDragEnabled(True); self.list.setDragDropMode(QAbstractItemView.DragOnly)
        self.list.itemActivated.connect(lambda it: open_path(it.data(Qt.UserRole)))
        self.list.setContextMenuPolicy(Qt.CustomContextMenu); self.list.customContextMenuRequested.connect(self.menu)
        v.addWidget(self.list, 1)
        self.status_line = self.sub()
        v.addLayout(self.row(self.status_line, self.button(_('Actions'), 'system-run', lambda: self.menu(None)),
                             self.button(_('Empty the shelf'), 'edit-clear', self.clear), stretch_at=0))

    def paths(self):
        return [p for p in nd.load('shelf', []) if isinstance(p, str) and os.path.exists(p)]

    def refresh(self):
        provider = QFileIconProvider(); self.list.clear()
        paths = self.paths()
        for path in paths:
            it = QListWidgetItem(provider.icon(QFileInfo(path)), os.path.basename(path.rstrip('/')) or path)
            it.setData(Qt.UserRole, path); it.setToolTip(path); self.list.addItem(it)
        self.status_line.setText(_('Drop files on Eduka-Norra to keep them here; drag them into a program, or double-click to open.')
                                 if not paths else _('{n} files · the files stay where they are.').replace('{n}', str(len(paths))))

    def selected(self):
        return [it.data(Qt.UserRole) for it in self.list.selectedItems()] or \
               ([self.list.currentItem().data(Qt.UserRole)] if self.list.currentItem() else [])

    def menu(self, pos):
        paths = self.selected()
        if not paths:
            self.status_line.setText(_('Choose one or more files first.')); return
        m = QMenu(self)
        m.addAction(icon('document-open'), _('Open'), lambda: [open_path(p) for p in paths])
        m.addAction(icon('folder-open'), _('Show in its folder'), lambda: open_path(os.path.dirname(paths[0]) or '/'))
        m.addAction(icon('edit-copy'), _('Copy the place'), lambda: QApplication.clipboard().setText('\n'.join(paths)))
        m.addSeparator()
        m.addAction(icon('package-x-generic', 'archive-insert'), _('Zip'), lambda: self.work(_('Zip'), lambda: [zip_files(paths)]))
        archives = [p for p in paths if re.search(r'\.(zip|tar|tgz|tar\.gz|tar\.bz2|tar\.xz)$', p.lower())]
        if archives:
            m.addAction(icon('archive-extract'), _('Extract'), lambda: self.work(_('Extract'), lambda: [extract_archive(p) for p in archives]))
        pics = [p for p in paths if p.lower().endswith(IMAGE_EXT)]
        if pics:
            m.addAction(icon('image-x-generic'), _('Make the photos smaller'), lambda: self.work(_('Smaller photos'), lambda: [shrink_picture(p) for p in pics]))
            m.addAction(icon('image-x-generic'), _('Convert to PNG'), lambda: self.work('PNG', lambda: [convert_picture(p, 'PNG') for p in pics]))
            m.addAction(icon('image-x-generic'), _('Convert to JPG'), lambda: self.work('JPG', lambda: [convert_picture(p, 'JPG') for p in pics]))
            if shutil.which('tesseract'):
                m.addAction(icon('edit-select-text', 'edit-copy'), _('Copy the text in the picture'), lambda: self.ocr(pics[0]))
        vids = [p for p in paths if p.lower().endswith(VIDEO_EXT)]
        if vids:
            a = m.addAction(icon('video-x-generic'), _('Make the videos smaller'), lambda: self.work(_('Smaller videos'), lambda: [shrink_video(p) for p in vids]))
            a.setEnabled(bool(shutil.which('ffmpeg')))
        pdfs = [p for p in paths if p.lower().endswith('.pdf')]
        if pdfs:
            a = m.addAction(icon('application-pdf'), _('Make the PDFs smaller'), lambda: self.work(_('Smaller PDFs'), lambda: [shrink_pdf(p) for p in pdfs]))
            a.setEnabled(bool(shutil.which('gs')))
        m.addSeparator()
        m.addAction(icon('user-trash'), _('Move to the trash'), lambda: self.trash(paths))
        m.addAction(icon('list-remove'), _('Take off the shelf'), lambda: self.take_off(paths))
        m.exec_(self.list.mapToGlobal(pos) if pos is not None else self.mapToGlobal(self.rect().center()))

    def work(self, what, fn):
        self.status_line.setText(what + ' …')

        def done(res):
            made = [x for x in (res if isinstance(res, list) else []) if x]
            if made:
                self.notch.add_to_shelf(made)
                self.status_line.setText(what + ': ' + _('done') + f' ({len(made)})')
            else:
                self.status_line.setText(what + ': ' + _('not possible for these files'))
        run_in_thread(self, fn, done)

    def ocr(self, path):
        self.status_line.setText(_('Reading the text…'))

        def done(text):
            if isinstance(text, str) and text:
                QApplication.clipboard().setText(text); self.status_line.setText(_('The text is copied.'))
            else:
                self.status_line.setText(_('No text found.'))
        run_in_thread(self, lambda: ocr_text(path), done)

    def trash(self, paths):
        for p in paths:
            run_detached(['gio', 'trash', p])
        QTimer.singleShot(600, lambda: self.take_off(paths))

    def take_off(self, paths):
        nd.save('shelf', [p for p in nd.load('shelf', []) if p not in paths]); self.refresh()

    def clear(self):
        nd.save('shelf', []); self.refresh()


# ---------------------------------------------------------------- Files from a phone
class PhonePage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        qr, ql = self.card()
        self.qr = QLabel(); self.qr.setAlignment(Qt.AlignCenter); self.qr.setMinimumSize(self.s(180), self.s(180)); ql.addWidget(self.qr, 1)
        self.url = QLabel(); self.url.setObjectName('notchAccent'); self.url.setAlignment(Qt.AlignCenter)
        self.url.setTextInteractionFlags(Qt.TextSelectableByMouse); ql.addWidget(self.url)
        row.addWidget(qr, 4)
        side, sl = self.card(_('Files from a phone'))
        sl.addWidget(self.sub(_('The phone must be on the same Wi-Fi. Scan the code (or type the address), choose files or '
                                'text and send. They arrive on the shelf.')))
        self.toggle_btn = self.button(_('Receive'), 'network-receive', self.toggle, primary=True); sl.addWidget(self.toggle_btn)
        self.got = QListWidget(); sl.addWidget(self.got, 1)
        self.status_line = self.sub(); sl.addWidget(self.status_line)
        row.addWidget(side, 5)

    def server(self):
        return self.notch.extras.get('phone')

    def refresh(self):
        srv = self.server()
        on = srv is not None and srv.running()
        self.toggle_btn.setText(_('Stop receiving') if on else _('Receive'))
        if on:
            self.url.setText(srv.url); self.qr.setPixmap(srv.qr_pixmap(self.s(176)))
            self.status_line.setText(_('Waiting for files… (stops by itself after 15 minutes)'))
        else:
            self.url.setText(''); self.qr.setPixmap(icon('phone').pixmap(QSize(self.s(96), self.s(96))))
            self.status_line.setText(_('Off. Nothing on this computer can be reached from the network.'))

    def toggle(self):
        import eduka_notch_extras as ex
        srv = self.server()
        if srv is not None and srv.running():
            srv.stop(); self.notch.extras.pop('phone', None)
        else:
            folder = self.cfg['phone_folder'] or str(Path.home()/'Downloads'/'Eduka-Norra')
            srv = ex.PhoneServer(self.notch, folder, self.received)
            if srv.start():
                self.notch.extras['phone'] = srv
            else:
                self.status_line.setText(_('No network address found (is the Wi-Fi on?).')); return
        self.refresh()

    def received(self, paths, text):
        for p in paths:
            self.got.insertItem(0, QListWidgetItem(icon('document-save'), os.path.basename(p)))
        if paths:
            self.notch.add_to_shelf(paths)
        if text:
            QApplication.clipboard().setText(text); self.got.insertItem(0, QListWidgetItem(icon('edit-paste'), _('Text copied: ') + text[:60]))
        self.notch.take_notification(_('From the phone'), ', '.join(os.path.basename(p) for p in paths) or text[:80], 'phone', force=True)


# ---------------------------------------------------------------- Text from the screen
class GrabPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.grab_btn = self.button(_('Draw a box over text on the screen'), 'edit-select-text', self.grab, primary=True)
        v.addWidget(self.grab_btn)
        self.list = QListWidget(); self.list.itemDoubleClicked.connect(lambda it: (QApplication.clipboard().setText(it.data(Qt.UserRole)),
                                                                                    self.status_line.setText(_('Copied again.'))))
        v.addWidget(self.list, 1)
        self.status_line = self.sub(); v.addWidget(self.status_line)

    def refresh(self):
        ok = bool(shutil.which('tesseract'))
        self.grab_btn.setEnabled(ok)
        self.status_line.setText(_('The text is read on this computer and copied; double-click a line to copy it again.') if ok else
                                 _('Needs the tesseract-ocr package (and tesseract-ocr-por, -ind for Portuguese and Indonesian).'))
        self.list.clear()
        for t in nd.load('grabbed', [])[:20]:
            if isinstance(t, str):
                it = QListWidgetItem(' '.join(t.split())[:120]); it.setData(Qt.UserRole, t); self.list.addItem(it)

    def grab(self):
        import eduka_notch_extras as ex
        self.notch.close_notch()
        QTimer.singleShot(350, lambda: ex.grab_screen_text(self.notch, self.done))

    def done(self, text):
        if text:
            QApplication.clipboard().setText(text)
            items = [text] + [t for t in nd.load('grabbed', []) if isinstance(t, str) and t != text]
            nd.save('grabbed', items[:20])
            self.notch.take_notification(_('Text copied'), ' '.join(text.split())[:100], 'edit-copy', force=True)
        else:
            self.notch.take_notification(_('No text found'), '', 'dialog-information', force=True)


# ---------------------------------------------------------------- Bookmarks
class BookmarksPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.filter = QComboBox(); self.filter.currentIndexChanged.connect(lambda *_a: self.fill())
        v.addLayout(self.row(self.filter, self.button(_('Save the copied link'), 'edit-paste', self.paste), None, stretch_at=0))
        self.list = QListWidget(); self.list.itemDoubleClicked.connect(lambda it: open_path(it.data(Qt.UserRole)['url']))
        self.list.setContextMenuPolicy(Qt.CustomContextMenu); self.list.customContextMenuRequested.connect(self.menu)
        v.addWidget(self.list, 1)
        self.url = QLineEdit(); self.url.setPlaceholderText('https://…')
        self.title = QLineEdit(); self.title.setPlaceholderText(_('Name'))
        self.cat = QLineEdit(); self.cat.setPlaceholderText(_('Group, e.g. School')); self.cat.setFixedWidth(self.s(130))
        v.addLayout(self.row(self.url, self.title, self.cat, self.button('+', None, self.add), stretch_at=0))
        self.status_line = self.sub(); v.addWidget(self.status_line)

    def items(self):
        return [b for b in nd.load('bookmarks', []) if isinstance(b, dict) and str(b.get('url', '')).startswith(('http://', 'https://'))]

    def refresh(self):
        cats = sorted({b.get('cat') or _('Links') for b in self.items()})
        cur = self.filter.currentData()
        self.filter.blockSignals(True); self.filter.clear(); self.filter.addItem(_('All groups'), '')
        for c in cats:
            self.filter.addItem(c, c)
        self.filter.setCurrentIndex(max(0, self.filter.findData(cur))); self.filter.blockSignals(False)
        self.fill()

    def fill(self):
        want = self.filter.currentData() or ''
        self.list.clear()
        for b in self.items():
            if want and (b.get('cat') or _('Links')) != want:
                continue
            it = QListWidgetItem(icon('internet-web-browser'), f"{b.get('title') or b['url']}   ·   {b.get('cat') or _('Links')}")
            it.setToolTip(b['url']); it.setData(Qt.UserRole, b); self.list.addItem(it)
        self.status_line.setText(_('Double-click to open in the web browser.'))

    def add(self, url=None, title=''):
        url = (url or self.url.text()).strip()
        if not url.startswith(('http://', 'https://')):
            self.status_line.setText(_('A link starts with http:// or https://')); return
        title = title or self.title.text().strip() or url.split('/')[2]
        items = [b for b in self.items() if b['url'] != url]
        items.insert(0, {'url': url, 'title': title[:80], 'cat': self.cat.text().strip()[:30]})
        nd.save('bookmarks', items[:300]); self.url.clear(); self.title.clear(); self.refresh()

    def paste(self):
        text = QApplication.clipboard().text().strip()
        if text.startswith(('http://', 'https://')) and ' ' not in text:
            self.add(text)
        else:
            self.status_line.setText(_('The clipboard holds no link.'))

    def menu(self, pos):
        it = self.list.itemAt(pos)
        if it is None:
            return
        b = it.data(Qt.UserRole)
        m = QMenu(self)
        m.addAction(icon('internet-web-browser'), _('Open'), lambda: open_path(b['url']))
        m.addAction(icon('edit-copy'), _('Copy the link'), lambda: QApplication.clipboard().setText(b['url']))
        m.addAction(icon('edit-delete'), _('Remove'), lambda: (nd.save('bookmarks', [x for x in self.items() if x['url'] != b['url']]), self.refresh()))
        m.exec_(self.list.mapToGlobal(pos))


# ---------------------------------------------------------------- Control
class ControlPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        sound, sl = self.card(_('Sound'))
        from eduka_common import volume_slider
        self.volume = volume_slider()                 # 1.2.3: louder than 100 %, a mark at 100 %
        self.volume.sliderReleased.connect(self.set_volume)
        self.mute = QToolButton(); self.mute.setObjectName('notchIcon'); self.mute.setCheckable(True)
        self.mute.setIcon(icon('audio-volume-muted')); self.mute.clicked.connect(self.set_mute)
        less, more = self.steps(self.volume, self.set_volume, _('Volume down'), _('Volume up'))
        sl.addLayout(self.row(self.mute, less, self.volume, more, stretch_at=2))
        self.output = QComboBox(); self.output.activated.connect(self.choose_output); sl.addWidget(self.output)
        self.mic = QComboBox(); self.mic.activated.connect(self.choose_mic); sl.addWidget(self.mic)
        sl.addWidget(self.button(_('Sound settings…'), 'audio-volume-high',
                                 lambda: (self.notch.close_notch(), self.notch.settings_requested.emit('sound'))))
        sl.addStretch(1)
        row.addWidget(sound, 5)
        screen, cl = self.card(_('Screen'))
        self.bright = QSlider(Qt.Horizontal); self.bright.setRange(10, 100); self.bright.sliderReleased.connect(self.set_bright)
        less, more = self.steps(self.bright, self.set_bright, _('Darker'), _('Brighter'))
        self.bright_steps = (less, more)
        cl.addLayout(self.row(QLabel('☀'), less, self.bright, more, stretch_at=2))
        self.night = QPushButton(icon('redshift-status-on', 'weather-clear-night'), ' ' + _('Night light')); self.night.setCheckable(True)
        self.night.clicked.connect(lambda on: set_night_light(on))
        cl.addWidget(self.night)
        cl.addWidget(self.button(_('Screens and projector…'), 'video-display', self.screens))
        if shutil.which('tesseract'):
            import eduka_notch_extras as ex
            cl.addWidget(self.button(_('Copy text from the screen'), 'edit-select-text',
                                     lambda: (self.notch.close_notch(), QTimer.singleShot(350, lambda: ex.grab_screen_text(
                                         self.notch, lambda t: (QApplication.clipboard().setText(t) if t else None))))))
        cl.addStretch(1)
        row.addWidget(screen, 4)

    def refresh(self):
        st = self.notch.status or {}
        self.volume.setValue(int(st.get('volume') or 0)); self.mute.setChecked(bool(st.get('muted')))
        self.night.setChecked(NIGHT['on'])
        read = self.notch.helpers.get('read_brightness')
        value, method = read() if read else (None, None)
        self.bright.setEnabled(value is not None); self.bright.setValue(int(value or 100)); self._bright_method = method
        for b in self.bright_steps:
            b.setEnabled(value is not None)

        def fill(devs):
            # 1.2.10: an error of the thread (no PulseAudio) no longer stops here.
            devs = devs if isinstance(devs, dict) else {}
            self.output.clear()
            for d in devs.get('sinks', []):
                if isinstance(d, dict) and d.get('name'):
                    self.output.addItem(icon('audio-speakers', 'audio-card'), str(d.get('description') or d['name']), d['name'])
            self.output.setCurrentIndex(max(0, self.output.findData(devs.get('default', ''))))
        outs = self.notch.helpers.get('output_devices')
        if outs:
            run_in_thread(self, outs, fill)
        self.mic.clear()
        default = quiet_run(['pactl', 'get-default-source'], 2).strip()
        for line in quiet_run(['pactl', 'list', 'short', 'sources'], 3).splitlines():
            parts = line.split('\t')
            if len(parts) > 1 and not parts[1].endswith('.monitor'):
                self.mic.addItem(icon('audio-input-microphone'), parts[1].split('.')[-1].replace('_', ' '), parts[1])
        self.mic.setCurrentIndex(max(0, self.mic.findData(default)))
        self.mic.setVisible(self.mic.count() > 0)

    def set_volume(self):
        sound_later('set_volume', self.volume.value())
        if self.notch.panel is not None:
            QTimer.singleShot(400, getattr(self.notch.panel, 'update_status_icons', lambda: None))

    def set_mute(self, on):
        sound_later('set_mute', bool(on))

    def choose_output(self, _i):
        fn = self.notch.helpers.get('choose_output')
        if fn and self.output.currentData():
            fn(self.output.currentData())

    def choose_mic(self, _i):
        if self.mic.currentData():
            run_detached(['pactl', 'set-default-source', self.mic.currentData()])

    def set_bright(self):
        fn = self.notch.helpers.get('set_brightness')
        if fn:
            fn(self.bright.value(), getattr(self, '_bright_method', None))

    def screens(self):
        self.notch.close_notch()
        if self.notch.panel is not None and hasattr(self.notch.panel, 'show_screen_chooser'):
            QTimer.singleShot(200, self.notch.panel.show_screen_chooser)


# ---------------------------------------------------------------- Wi-Fi & Bluetooth
def wifi_list():
    out = quiet_run(['nmcli', '-t', '-f', 'IN-USE,SSID,SIGNAL,SECURITY', 'device', 'wifi', 'list', '--rescan', 'auto'], 15)
    seen, nets = set(), []
    for line in out.splitlines():
        parts = re.split(r'(?<!\\):', line)
        if len(parts) < 4 or not parts[1] or parts[1] in seen:
            continue
        seen.add(parts[1])
        secure = bool(parts[3].strip() and parts[3].strip() != '--')
        nets.append({'active': parts[0] == '*', 'ssid': parts[1].replace('\\:', ':'), 'signal': int(parts[2] or 0),
                     'secure': secure, 'security': parts[3].strip() if secure else ''})
    saved = {l.split(':')[0] for l in quiet_run(['nmcli', '-t', '-f', 'NAME,TYPE', 'connection', 'show'], 5).splitlines()
             if l.endswith(':802-11-wireless')}
    for n in nets:
        n['saved'] = n['ssid'] in saved
    return sorted(nets, key=lambda n: (not n['active'], -n['signal']))


def bt_list():
    out = quiet_run(['bluetoothctl', 'devices', 'Paired'], 5) or quiet_run(['bluetoothctl', 'paired-devices'], 5)
    devs = []
    for line in out.splitlines():
        m = re.match(r'Device ([0-9A-F:]{17}) (.+)', line.strip())
        if m:
            info = quiet_run(['bluetoothctl', 'info', m.group(1)], 4)
            bat = re.search(r'Battery Percentage: \S+ \((\d+)\)', info)
            devs.append({'mac': m.group(1), 'name': m.group(2), 'connected': 'Connected: yes' in info,
                         'battery': int(bat.group(1)) if bat else None})
    return devs


STATUS_WORDS = {'connected': 'Connected', 'limited': 'Limited (no internet)', 'offline': 'Offline'}


def link_text(info):
    """Wi-Fi −56 dBm ▂▄▆█ · ↓ 1.2 MB/s · ↑ 85 kB/s · Connected (1.2.7)."""
    import eduka_network as en
    parts = []
    if info.get('wifi'):
        bars = '▂▄▆█'[:info['bars']] + '·' * (4 - info['bars'])
        parts.append(_('Wi-Fi') + (f" {info['dbm']} dBm {bars}" if info.get('dbm') is not None else ''))
    elif info.get('iface'):
        parts.append(_('Cable') if info['iface'].startswith(('en', 'eth')) else info['iface'])
    if info.get('iface'):
        parts.append(f"↓ {en.speed_text(info.get('down'))}  ↑ {en.speed_text(info.get('up'))}")
    parts.append(_(STATUS_WORDS.get(info.get('status'), 'Offline')))
    return '  ·  '.join(parts)


class NetworkPage(Page):
    def build(self):
        page = QVBoxLayout(self); page.setContentsMargins(0, 0, 0, 0); page.setSpacing(self.s(8))
        # 1.2.3: the country with its flag and the internet addresses.
        place = QFrame(); place.setObjectName('notchCard')
        pl = QHBoxLayout(place); pl.setContentsMargins(self.s(12), self.s(6), self.s(8), self.s(6)); pl.setSpacing(self.s(10))
        self.place_flag = QLabel(); self.place_flag.setFixedSize(self.s(34), self.s(24)); self.place_flag.setAlignment(Qt.AlignCenter)
        words = QVBoxLayout(); words.setSpacing(0)
        self.place_name = QLabel(); self.place_name.setObjectName('notchTitle')
        self.place_ips = self.sub(); self.place_ips.setWordWrap(False); self.place_ips.setTextInteractionFlags(Qt.TextSelectableByMouse)
        # 1.2.7: the connection right now (signal, speed, internet).
        self.link_line = self.sub(); self.link_line.setWordWrap(False)
        self.meter = None; self.asked = 0.0
        words.addWidget(self.place_name); words.addWidget(self.place_ips); words.addWidget(self.link_line)
        self.copy_ip = QToolButton(); self.copy_ip.setObjectName('notchIcon'); self.copy_ip.setIcon(icon('edit-copy'))
        self.copy_ip.setIconSize(QSize(self.s(16), self.s(16))); self.copy_ip.setFixedSize(self.s(30), self.s(30))
        self.copy_ip.setToolTip(_('Copy the internet address')); self.copy_ip.setAccessibleName(_('Copy the internet address'))
        self.copy_ip.setCursor(Qt.PointingHandCursor); self.copy_ip.clicked.connect(self.copy_address)
        again = QToolButton(); again.setObjectName('notchIcon'); again.setIcon(icon('view-refresh'))
        again.setIconSize(QSize(self.s(16), self.s(16))); again.setFixedSize(self.s(30), self.s(30))
        again.setToolTip(_('Ask again')); again.setAccessibleName(_('Ask again')); again.setCursor(Qt.PointingHandCursor)
        again.clicked.connect(lambda: (self.notch.refresh_place(force=True), self.notch.refresh_addresses(force=True)))
        pl.addWidget(self.place_flag); pl.addLayout(words, 1); pl.addWidget(self.copy_ip); pl.addWidget(again)
        page.addWidget(place)
        row = QHBoxLayout(); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        page.addLayout(row, 1)
        wifi, wl = self.card(_('Wi-Fi'))
        self.wifi_on = QPushButton(_('Wi-Fi on')); self.wifi_on.setCheckable(True)
        self.wifi_on.clicked.connect(lambda on: (run_detached(['nmcli', 'radio', 'wifi', 'on' if on else 'off']), QTimer.singleShot(1500, self.refresh)))
        scan = self.button('', 'camera-web', lambda: self.wifi_qr('scan'))
        scan.setToolTip(_('Scan the QR code of a Wi-Fi')); scan.setAccessibleName(_('Scan the QR code of a Wi-Fi'))
        share = self.button('', 'view-barcode-qr', lambda: self.wifi_qr('share'))
        share.setToolTip(_('Share this Wi-Fi with a phone')); share.setAccessibleName(_('Share this Wi-Fi with a phone'))
        wl.addLayout(self.row(self.wifi_on, None, scan, share, self.button('', 'view-refresh', self.refresh)))
        self.nets = QListWidget(); self.nets.itemDoubleClicked.connect(self.connect_wifi); wl.addWidget(self.nets, 1)
        self.password = QLineEdit(); self.password.setEchoMode(QLineEdit.Password); self.password.setPlaceholderText(_('Password of the network'))
        self.password.returnPressed.connect(lambda: self.connect_wifi(self.nets.currentItem())); self.password.hide()
        wl.addWidget(self.password)
        row.addWidget(wifi, 5)
        bt, bl = self.card(_('Bluetooth'))
        self.bt_on = QPushButton(_('Bluetooth on')); self.bt_on.setCheckable(True)
        self.bt_on.clicked.connect(lambda on: (run_detached(['bluetoothctl', 'power', 'on' if on else 'off']), QTimer.singleShot(1500, self.refresh)))
        bl.addWidget(self.bt_on)
        self.devs = QListWidget(); self.devs.itemDoubleClicked.connect(self.toggle_bt); bl.addWidget(self.devs, 1)
        bl.addWidget(self.button(_('Pair a new device…'), 'list-add',
                                 lambda: (self.notch.close_notch(), self.notch.settings_requested.emit('bluetooth'))))
        row.addWidget(bt, 4)
        self.status_line = self.sub(); bl.addWidget(self.status_line)

    def show_place(self):
        """Timor-Leste · Dili / Internet: 180.189.10.5 · This computer:
        192.168.1.23 (wlan0). The addresses are hidden when Eduka-Settings
        → Eduka-Norra → Look says so."""
        n = self.notch; info = n.place_info or {}
        cc = str(info.get('cc') or '')
        self.place_flag.setPixmap(n.flag_pixmap(self.s(20)) if cc else icon('network-workgroup').pixmap(QSize(self.s(22), self.s(22))))
        name = '  ·  '.join(x for x in (str(info.get('country') or ''), str(info.get('city') or '')) if x)
        self.place_name.setText(name or _('The country is not known yet'))
        how = {'internet': _('from the internet address'), 'timezone': _('from the time zone of this computer')}
        self.place_name.setToolTip(how.get(info.get('source'), ''))
        parts = []
        if n.cfg.get('ip'):
            if n.public_ip():
                parts.append(_('Internet: {ip}').replace('{ip}', n.public_ip()))
            for name_, ip in n.local_ips[:2]:
                parts.append(_('This computer: {ip}').replace('{ip}', ip) + (f' ({name_})' if name_ else ''))
            if not parts:
                parts.append(_('No network connection') if not n.online() else _('Looking for the addresses…'))
        text = '  ·  '.join(parts)
        width = max(self.s(120), self.place_ips.width() or self.s(420))
        self.place_ips.setText(QFontMetrics(self.place_ips.font()).elidedText(text, Qt.ElideRight, width))
        self.place_ips.setToolTip('\n'.join(parts)); self.place_ips.setVisible(bool(parts))
        self.copy_ip.setVisible(bool(n.address_text()))

    def wifi_qr(self, mode):
        """1.2.7: Wi-Fi with a QR code (eduka_wifi_qr, after wifi-qr by Kokoye)."""
        self.notch.close_notch()
        try:
            import eduka_wifi_qr                 # 1.2.10: a program of its own
            started = eduka_wifi_qr.launch(mode, corner=True)
        except Exception:
            started = False
        if not started:
            self.notch.settings_requested.emit('connection')

    def tick(self):
        """Every second while the page is open: the connection right now."""
        import eduka_network as en
        if self.meter is None:
            self.meter = en.Meter()
        info = self.meter.read(ask=False)
        if time.monotonic() - self.asked > 15:
            self.asked = time.monotonic()
            run_in_thread(self, en.connectivity,
                          lambda c: setattr(self.meter, 'state', (c if isinstance(c, str) else '', time.monotonic())))
        self.link_line.setText(link_text(info))

    def copy_address(self):
        ip = self.notch.address_text()
        if ip:
            QApplication.clipboard().setText(ip)
            self.status_line.setText(_('Copied: {ip}').replace('{ip}', ip))

    def refresh(self):
        self.show_place(); self.tick()
        st = self.notch.status or {}
        self.wifi_on.setChecked(bool(st.get('wifi_on'))); self.bt_on.setChecked(bool(st.get('bt_on')))
        self.bt_on.setEnabled(bool(st.get('bt_hw'))); self.status_line.setText(_('Searching…'))

        def fill(res):
            if not isinstance(res, tuple):
                return
            nets, devs = res
            self.nets.clear()
            for n in nets:
                bars = '▂▄▆█'[:max(1, min(4, n['signal'] // 25 + 1))]
                it = QListWidgetItem(icon('network-wireless'), f"{'✓ ' if n['active'] else ''}{n['ssid']}   {bars}{'  🔒' if n['secure'] else ''}")
                it.setData(Qt.UserRole, n); self.nets.addItem(it)
            self.devs.clear()
            for d in devs:
                text = d['name'] + ('  · ' + _('connected') if d['connected'] else '') + (f"  ·  {d['battery']} %" if d['battery'] is not None else '')
                it = QListWidgetItem(icon('bluetooth'), text); it.setData(Qt.UserRole, d); self.devs.addItem(it)
            self.status_line.setText(_('Double-click to connect or disconnect.'))
        run_in_thread(self, lambda: (wifi_list(), bt_list()), fill)

    def connect_wifi(self, it):
        n = it.data(Qt.UserRole) if it is not None else None
        if not isinstance(n, dict) or n['active']:
            return
        password = self.password.text() if n['secure'] else ''
        if n['secure'] and not n['saved'] and not password:
            self.password.show(); self.password.setFocus(); self.status_line.setText(_('Type the password, then Enter.')); return
        self.status_line.setText(_('Connecting…')); self.password.clear(); self.password.hide()

        def work():
            import eduka_network        # 1.2.1: retries and a clean state after a wrong password
            return eduka_network.connect(n['ssid'], password, n.get('security', ''))

        def done(res):
            ok, kind = (res[0], res[1]) if isinstance(res, tuple) else (False, 'other')
            if ok:
                self.status_line.setText(_('Connected.'))
            elif kind == 'password':
                self.status_line.setText(_('Wrong password, try again.'))
                n['saved'] = False; self.password.show(); self.password.setFocus(); return
            else:
                self.status_line.setText(_('Could not connect.'))
            self.refresh()
        run_in_thread(self, work, done)

    def toggle_bt(self, it):
        d = it.data(Qt.UserRole)
        if isinstance(d, dict):
            self.status_line.setText(_('Connecting…'))
            run_in_thread(self, lambda: subprocess.run(['bluetoothctl', 'disconnect' if d['connected'] else 'connect', d['mac']],
                                                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=25),
                          lambda _r: self.refresh())


# ---------------------------------------------------------------- Notifications
class NotificationsPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.dnd = QPushButton(icon('notifications-disabled'), ' ' + _('Do Not Disturb')); self.dnd.setCheckable(True)
        self.dnd.clicked.connect(self.set_dnd)
        v.addLayout(self.row(self.dnd, None, self.button(_('Clear all'), 'edit-clear-all', self.clear)))
        self.list = QListWidget(); self.list.setWordWrap(True); v.addWidget(self.list, 1)

    def center(self):
        return self.notch.helpers.get('notifications')

    def refresh(self):
        self.dnd.setChecked(bool(self.notch.helpers.get('dnd', lambda: False)()))
        self.list.clear()
        center = self.center()
        # 1.2.8: Eduka-Norra keeps the notifications while it is on (the bell
        # of Eduka-Panel steps aside): new ones show here at once and are read.
        if center is not None and hasattr(center, 'changed') and not getattr(self, '_watching', False):
            self._watching = True
            center.changed.connect(lambda: self.isVisible() and QTimer.singleShot(0, self.refresh))
        if center is not None and hasattr(center, 'mark_read') and self.isVisible():
            QTimer.singleShot(0, center.mark_read)
        items = list(getattr(center, 'items', []) or [])
        for n in items[:60]:
            when = time.strftime('%H:%M', time.localtime(float(n.get('time', 0) or 0)))
            ic = n.get('icon') or 'dialog-information'
            it = QListWidgetItem(QIcon(ic) if str(ic).startswith('/') else icon(ic, 'dialog-information'),
                                 f"{n.get('app', '')} · {when}\n{n.get('summary', '')}" + (f"\n{n.get('body', '')[:160]}" if n.get('body') else ''))
            self.list.addItem(it)
        if not items:
            self.list.addItem(QListWidgetItem(_('No notifications.')))

    def set_dnd(self, on):
        setter = self.notch.helpers.get('set_dnd')
        if setter:
            setter(on)

    def clear(self):
        center = self.center()
        if center is not None and hasattr(center, 'clear'):
            center.clear()
        self.refresh()


# ---------------------------------------------------------------- System
class SystemPage(Page):
    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        stats, sl = self.card()
        self.rows = {}
        # 1.2.8: no battery here; Eduka-Panel shows it.
        for key, title in (('cpu', _('Processor')), ('temp', _('Temperature')), ('mem', _('Memory')), ('disk', _('Disk')),
                           ('net', _('Network'))):
            name = QLabel(title); name.setMinimumWidth(self.s(92))
            bar = QProgressBar(); bar.setRange(0, 100); bar.setTextVisible(False)
            value = self.sub(); value.setMinimumWidth(self.s(120)); value.setWordWrap(False)
            sl.addLayout(self.row(name, bar, value, stretch_at=1)); self.rows[key] = (name, bar, value)
        self.extra = self.sub(); sl.addWidget(self.extra); sl.addStretch(1)
        row.addWidget(stats, 3)
        tools, tl = self.card()
        import eduka_notch_extras as ex
        for text, ic, action in ((_('Screenshot'), 'applets-screenshooter', lambda: run_detached(['eduka-shortcut', 'screenshot-region'])),
                                 (_('Screens and projector'), 'video-display', lambda: self.notch.panel and self.notch.panel.show_screen_chooser()),
                                 (_('Task manager'), 'utilities-system-monitor', lambda: run_detached(['eduka-shortcut', 'task-manager'])),
                                 (_('Pick a color on the screen'), 'color-picker', lambda: ex.pick_color(self.notch))):
            b = QPushButton(icon(ic), ' ' + text); b.setCursor(Qt.PointingHandCursor); b.setStyleSheet('text-align:left;')
            b.clicked.connect(lambda _c=False, a=action: (self.notch.close_notch(), QTimer.singleShot(300, a)))
            tl.addWidget(b)
        tl.addStretch(1)
        row.addWidget(tools, 2)

    def refresh(self):
        self.tick()

    def set_row(self, key, pct, text, visible=True):
        name, bar, value = self.rows[key]
        for w in (name, bar, value):
            w.setVisible(visible)
        bar.setValue(int(max(0, min(100, pct)))); value.setText(text)

    def tick(self):
        cpu = self.notch.cpu_percent(); self.set_row('cpu', cpu, f'{cpu:.0f} %')
        t = nd.cpu_temperature(); self.set_row('temp', (t or 0), f'{t:.0f} °C' if t else '—', t is not None)
        mem = nd.memory_use()
        if mem:
            self.set_row('mem', mem[0] * 100, _('{u} of {t} GB').replace('{u}', f'{mem[1]:.1f}').replace('{t}', f'{mem[2]:.1f}'))
        disk = nd.disk_use(str(Path.home()))
        if disk:
            self.set_row('disk', disk[0] * 100, _('{n} GB free').replace('{n}', f'{disk[1]:.0f}'))
        # 1.2.7: the speed of the connection, the bar is the Wi-Fi signal.
        import eduka_network as en
        if getattr(self, 'meter', None) is None:
            self.meter = en.Meter()
        info = self.meter.read(ask=False)
        # The row has room for the download; both speeds and the signal are in its tooltip.
        self.set_row('net', info['bars'] * 25 if info['wifi'] else (100 if info['iface'] else 0),
                     f"↓ {en.speed_text(info['down'])}" if info['iface'] else _('Offline'))
        for w in self.rows['net'][1:]:
            w.setToolTip(link_text(info))
        up = nd.uptime_seconds()
        day = nd.screen_time().get(dt.date.today().isoformat(), {})
        self.extra.setText(_('On for {t}').replace('{t}', nd.duration_text(up, _))
                           + (('  ·  ' + _('Screen time today: {t}').replace('{t}', nd.duration_text(day.get('total', 0), _))) if day else ''))


# ---------------------------------------------------------------- Weather
WEATHER_ICONS = {'clear': 'weather-clear', 'partly': 'weather-few-clouds', 'cloudy': 'weather-overcast', 'fog': 'weather-fog',
                 'drizzle': 'weather-showers-scattered', 'rain': 'weather-showers', 'snow': 'weather-snow',
                 'storm': 'weather-storm', 'showers': 'weather-showers'}


def _at(values, i):
    return values[i] if isinstance(values, list) and i < len(values) else None


def met_forecast(lat, lon, days):
    """1.2.20: the forecast of fetch_forecast() from MET Norway (api.met.no,
    CC BY 4.0) when Open-Meteo does not answer: its symbols become the
    weather codes, the hours and days are local time; MET Norway gives no
    chance of rain, so none is shown."""
    import json
    import urllib.request
    from eduka_common import met_symbol
    url = 'https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=%.3f&lon=%.3f' % (lat, lon)
    req = urllib.request.Request(url, headers={'User-Agent': nd.USER_AGENT})
    with urllib.request.urlopen(req, timeout=10) as r:
        d = json.loads(r.read(2_000_000).decode('utf-8'))
    worse = [95, 73, 66, 65, 63, 53, 45, 3, 2, 1, 0]
    hours, per_day, now = [], {}, time.time()
    for st in (d.get('properties') or {}).get('timeseries') or []:
        try:
            t = dt.datetime.fromisoformat(str(st.get('time')).replace('Z', '+00:00')).timestamp()
        except ValueError:
            continue
        data = st.get('data') or {}
        temp = ((data.get('instant') or {}).get('details') or {}).get('air_temperature')
        nxt = data.get('next_1_hours') or data.get('next_6_hours') or {}
        kind, code, is_day = met_symbol((nxt.get('summary') or {}).get('symbol_code'))
        local = time.localtime(t)
        if t >= now - 1800 and len(hours) < 24 and nxt:
            hours.append({'time': time.strftime('%H:%M', local), 'code': code, 'temp': temp, 'rain': None, 'day': is_day})
        day = per_day.setdefault(time.strftime('%Y-%m-%d', local), {'temps': [], 'code': 0})
        if temp is not None:
            day['temps'].append(float(temp))
        if nxt and worse.index(code) < worse.index(day['code']):
            day['code'] = code
    out = [{'day': k, 'code': v['code'], 'max': max(v['temps']) if v['temps'] else None,
            'min': min(v['temps']) if v['temps'] else None, 'rain': None}
           for k, v in sorted(per_day.items()) if k >= time.strftime('%Y-%m-%d')]
    nd.write_json(nd.CACHE_DIR/'forecast.json', {'time': time.time(), 'days': out[:days], 'hours': hours,
                                                 'source': 'MET Norway'})
    return {'days': out[:days], 'hours': hours}


def fetch_forecast(lat, lon, days):
    """The days and (1.2.7) the next 24 hours of Open-Meteo; kept in the
    cache: {'time', 'days', 'hours'}. 1.2.20: MET Norway when Open-Meteo
    does not answer."""
    import json
    import urllib.request
    url = ('https://api.open-meteo.com/v1/forecast?latitude=%.3f&longitude=%.3f&daily=weather_code,temperature_2m_max,'
           'temperature_2m_min,precipitation_probability_max&hourly=temperature_2m,weather_code,'
           'precipitation_probability,is_day&timezone=auto&forecast_days=%d' % (lat, lon, max(2, days)))
    req = urllib.request.Request(url, headers={'User-Agent': nd.USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=10) as r:
            d = json.loads(r.read(2_000_000).decode('utf-8'))
    except Exception:
        return met_forecast(lat, lon, days)
    daily = d.get('daily') or {}
    out = []
    for i, day in enumerate(daily.get('time') or []):
        out.append({'day': day, 'code': int(_at(daily.get('weather_code'), i) or 0),
                    'max': _at(daily.get('temperature_2m_max'), i), 'min': _at(daily.get('temperature_2m_min'), i),
                    'rain': _at(daily.get('precipitation_probability_max'), i)})
    hourly = d.get('hourly') or {}
    times = hourly.get('time') or []
    # The hours are the local time of the place: start at its hour now.
    now_there = dt.datetime.fromtimestamp(time.time() + int(d.get('utc_offset_seconds') or 0),
                                          dt.timezone.utc).strftime('%Y-%m-%dT%H:00')
    start = next((i for i, t in enumerate(times) if str(t) >= now_there), len(times))
    hours = [{'time': str(times[i])[11:16], 'code': int(_at(hourly.get('weather_code'), i) or 0),
              'temp': _at(hourly.get('temperature_2m'), i), 'rain': _at(hourly.get('precipitation_probability'), i),
              'day': _at(hourly.get('is_day'), i) != 0}
             for i in range(start, min(len(times), start + 24))]
    nd.write_json(nd.CACHE_DIR/'forecast.json', {'time': time.time(), 'days': out[:days], 'hours': hours})
    return {'days': out[:days], 'hours': hours}


def weather_icon(kind, day=True):
    """The icon of a kind of weather; at night the moon for a clear sky."""
    name = WEATHER_ICONS.get(kind, 'weather-overcast')
    if not day and name in ('weather-clear', 'weather-few-clouds'):
        name += '-night'
    return icon(name, 'weather-overcast')


class HourStrip(QWidget):
    """The next hours side by side: time, weather, temperature, rain (1.2.7)."""

    def __init__(self, page):
        super().__init__()
        self.page = page; self.hours = []; self.kinds = {}
        self.setMinimumHeight(page.s(92))

    def set_hours(self, hours, kinds):
        self.hours = list(hours or [])[:12]; self.kinds = kinds or {}
        self.update()

    def paintEvent(self, _e):
        if not self.hours:
            return
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        s = self.page.s
        text, sub = self.page.notch.palette_colors()[1], self.page.notch.palette_colors()[2]
        w = self.width() / len(self.hours)
        f = QFont(self.font())
        for i, h_ in enumerate(self.hours):
            x = i * w
            f.setPixelSize(s(11)); f.setBold(False); p.setFont(f); p.setPen(sub)
            p.drawText(QRectF(x, 0, w, s(16)), Qt.AlignCenter, _('Now') if i == 0 else h_['time'])
            pm = weather_icon(self.kinds.get(h_['code'], 'cloudy'), h_.get('day', True)).pixmap(QSize(s(26), s(26)))
            p.drawPixmap(int(x + (w - s(26)) / 2), s(18), pm)
            f.setPixelSize(s(13)); f.setBold(True); p.setFont(f); p.setPen(text)
            p.drawText(QRectF(x, s(46), w, s(18)), Qt.AlignCenter, f"{round(h_['temp'])}°" if h_.get('temp') is not None else '—')
            if h_.get('rain'):
                f.setPixelSize(s(10)); f.setBold(False); p.setFont(f); p.setPen(QColor('#3b82f6'))
                p.drawText(QRectF(x, s(66), w, s(16)), Qt.AlignCenter, f"{h_['rain']}%")
        p.end()


class WeatherPage(Page):
    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(8))
        # 1.2.3: the weather of now moves (eduka_weather_fx), with a warning
        # for this place on it as in the Action Center.
        now = SkyFrame(self.notch, chip=False, label_at='bottom', seed=11); self.now = now
        now.setMinimumHeight(self.s(96))
        nl = QVBoxLayout(now); nl.setContentsMargins(self.s(14), self.s(8), self.s(14), self.s(8)); self.now_layout = nl
        self.now_temp = QLabel(); self.now_temp.setObjectName('notchBig')
        self.now_text = QLabel(); self.now_text.setObjectName('notchTitle'); self.now_text.setWordWrap(True)
        words = QVBoxLayout(); words.addWidget(self.now_text); self.now_sub = self.sub(); words.addWidget(self.now_sub)
        nl.addLayout(self.row(self.now_temp, words, None))
        v.addWidget(now)
        # 1.2.7: the next hours or the days (up to 7).
        self.mode = 'hours'; self.data = {}; self.kinds = {}
        self.hours = HourStrip(self); v.addWidget(self.hours, 1)
        self.days_box = QWidget(); self.days = QHBoxLayout(self.days_box); self.days.setContentsMargins(0, 0, 0, 0)
        self.days.setSpacing(self.s(6)); v.addWidget(self.days_box, 1)
        self.status_line = self.sub()
        self.mode_buttons = {}
        for key, text in (('hours', _('Next hours')), ('days', _('Days'))):
            b = QPushButton(text); b.setObjectName('notchChip'); b.setCheckable(True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, k=key: self.set_mode(k)); self.mode_buttons[key] = b
        v.addLayout(self.row(self.status_line, None, self.mode_buttons['hours'], self.mode_buttons['days'], stretch_at=0))
        self.set_mode('hours')

    def set_mode(self, mode):
        self.mode = mode
        for k, b in self.mode_buttons.items():
            b.setChecked(k == mode)
        self.hours.setVisible(mode == 'hours'); self.days_box.setVisible(mode == 'days')

    def refresh(self):
        w = self.notch.helpers.get('weather', lambda: None)()
        try:
            from eduka_common import WEATHER_KINDS, WEATHER_TEXT, read_panel_config
            on = read_panel_config().get('weather', True) is not False
        except Exception:
            WEATHER_KINDS, WEATHER_TEXT, on = {}, {}, True
        self.show_sky()
        if not w:
            self.now_text.setText(_('No weather yet')); self.now_temp.setText('')
            self.now_sub.setText(_('The weather of Eduka-Panel (Open-Meteo) is used: Eduka-Settings → Clock & Weather.'))
            return
        self.now_temp.setText(f"{round(w['temp'])}°")
        self.now_text.setText(_(WEATHER_TEXT.get(w.get('kind'), 'Cloudy')) + ' · ' + str(w.get('city', '')))
        rng = f"{round(w['tmin'])}° – {round(w['tmax'])}°" if w.get('tmin') is not None and w.get('tmax') is not None else ''
        self.now_sub.setText(rng + (f"  ·  {_('wind')} {round(w.get('wind', 0))} km/h" if w.get('wind') else ''))
        cache = nd.read_json(nd.CACHE_DIR/'forecast.json', {})
        if cache.get('days') and 'hours' in cache and time.time() - float(cache.get('time', 0)) < 3600:
            self.show_days(cache, WEATHER_KINDS)
        elif on and w.get('lat') is not None:
            self.status_line.setText(_('Fetching the forecast…'))
            run_in_thread(self, lambda: fetch_forecast(w['lat'], w['lon'], self.cfg['weather_days']),
                          lambda res: self.show_days(res if isinstance(res, dict) else cache, WEATHER_KINDS))

    def show_sky(self):
        w = self.notch.helpers.get('weather', lambda: None)()
        self.now.set_state(w, self.notch.alert, self.notch.alert_text)
        alert = bool(self.notch.alert)
        self.now.setMinimumHeight(self.s(124) if alert else self.s(96))
        self.now_layout.setContentsMargins(self.s(14), self.s(8), self.s(60), self.s(8) + (self.s(34) if alert else 0))

    def show_days(self, data, kinds):
        data = data if isinstance(data, dict) else {'days': data or []}
        days, hours = data.get('days') or [], data.get('hours') or []
        if hours and hours[0].get('time'):
            # An hour of the cache that has passed is left out.
            now = dt.datetime.now().strftime('%H:00')
            while len(hours) > 1 and hours[0]['time'] < now and hours[1]['time'] <= now:
                hours = hours[1:]
        self.hours.set_hours(hours, kinds)
        while self.days.count():
            item = self.days.takeAt(0)
            if item.widget() is not None:
                item.widget().deleteLater()
        for d in days[:self.cfg['weather_days']]:
            c, cl = self.card()
            when = QDate.fromString(d['day'], 'yyyy-MM-dd')
            name = QLabel(QLocale().toString(when, 'ddd d')); name.setAlignment(Qt.AlignCenter); name.setObjectName('notchTitle')
            pic = QLabel(); pic.setAlignment(Qt.AlignCenter)
            pic.setPixmap(weather_icon(kinds.get(d['code'], 'cloudy')).pixmap(QSize(self.s(32), self.s(32))))
            t = QLabel(f"{round(d['max'])}° / {round(d['min'])}°" if d['max'] is not None else '—'); t.setAlignment(Qt.AlignCenter)
            r = self.sub(f"☔ {d['rain']}%" if d.get('rain') is not None else ''); r.setAlignment(Qt.AlignCenter)
            for w in (name, pic, t, r):
                cl.addWidget(w)
            self.days.addWidget(c)
        self.status_line.setText(_('Weather: Open-Meteo (open source)') if (days or hours) else _('No forecast (no internet).'))


PAGES = {'dashboard': DashboardPage, 'music': MusicPage, 'radio': RadioPage, 'calendar': CalendarPage, 'todo': TodoPage,
         'notes': NotesPage, 'world': WorldPage, 'teleprompter': TeleprompterPage, 'currency': CurrencyPage,
         'progress': ProgressPage, 'timer': TimerPage, 'health': HealthPage, 'screentime': ScreenTimePage, 'away': AwayPage,
         'ai': AiPage, 'translate': TranslatePage, 'shelf': ShelfPage, 'phone': PhonePage, 'grab': GrabPage,
         'bookmarks': BookmarksPage, 'control': ControlPage, 'network': NetworkPage, 'notifications': NotificationsPage,
         'system': SystemPage, 'weather': WeatherPage}


def create(key, notch):
    if key in PAGES:
        page = PAGES[key](notch)
    else:
        import eduka_norra_pages          # 1.2.7: the modules of Eduka-Norra
        page = eduka_norra_pages.PAGES[key](notch)
    page.setObjectName('notchPage-' + key)
    return page
