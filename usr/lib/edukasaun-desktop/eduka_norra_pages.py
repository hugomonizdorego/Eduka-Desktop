#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The modules that came with Eduka-Norra (Edukasaun Desktop Suite 1.2.7).

Eduka-Notch is called Eduka-Norra from 1.2.7 on (Notch Overlay for
Responsive Regions & Activities). These pages are its new tabs:

    apps        the programs added to Eduka-Norra and the favorites of
                Eduka-Desktop (changed from here too, both ways)
    folder      the home folder and its folders, and the USB drives
    edukasaun   the learning programs of Eduka-Desktop, by class level
    aiusage     what the AI tools used: Claude Code and Codex (from their
                own files on this computer) and the AI chat of Eduka-Norra
    claudecode  questions, permission requests and finished work of Claude
                Code (through its hooks), as notifications
    github      pull requests that wait for a review (read-only token)
    buddy       the Buddy to talk with (the AI chat with its voice)
    faith       the religion chosen in Eduka-Settings (eduka_religion)

The older tabs are in eduka_notch_modules; eduka_notch builds them all.
"""
import math
import os
import re
import time
from pathlib import Path

from PyQt5.QtCore import QPointF, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QIcon, QPainter, QRadialGradient
from PyQt5.QtWidgets import (QAbstractItemView, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget,
                             QListWidgetItem, QMenu, QProgressBar, QPushButton, QScrollArea, QStackedWidget,
                             QTextBrowser, QToolButton, QVBoxLayout, QWidget)

import eduka_norra_apps as na
from eduka_notch import open_path, run_detached, run_in_thread
from eduka_notch_modules import Page, h, icon

try:
    from eduka_common import _
except Exception:                                  # pragma: no cover
    def _(text):
        return text

NORRA_DIR = na.NORRA_DIR
CACHE_DIR = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-norra'


def _apps():
    try:
        from eduka_common import load_apps
        return [a for a in load_apps() if a.get('desktop_id') and not a.get('nodisplay')]
    except Exception:
        return []


def _app_by_key(key, apps=None):
    for a in apps if apps is not None else _apps():
        if key in (a.get('desktop_id'), a.get('path'), a.get('name')):
            return a
    return None


def _launch(app):
    try:
        from eduka_common import launch_entry
        launch_entry(app)
        return True
    except Exception:
        return run_detached(['gtk-launch', str(app.get('desktop_id', '')).replace('.desktop', '')])


def favorites():
    """The favorites of Eduka-Desktop (keys)."""
    try:
        from eduka_common import read_favorites
        return list(read_favorites())
    except Exception:
        return []


def set_favorite(app, on):
    """Favorite of Eduka-Desktop or not (both ways, 1.2.7); False when the
    five places of the favorites are taken."""
    try:
        from eduka_common import favorite_app, unfavorite_app
        return favorite_app(app) if on else unfavorite_app(app)
    except Exception:
        return False


def is_favorite(app):
    try:
        from eduka_common import pin_app_key
        return pin_app_key(app) in favorites()
    except Exception:
        return False


# ---------------------------------------------------------------- program tiles
def tile_label(widget, name, width):
    """The name of a tile in one or two lines that fit its width, in the
    bold 10 px letters of the tiles ("LibreOffice" over "Writer" instead of
    "LibreO…"); a word longer than the tile ends with "…"."""
    f = QFont(widget.font()); f.setPixelSize(10); f.setBold(True)
    fm = QFontMetrics(f)
    name = ' '.join(str(name or '').split())
    if fm.horizontalAdvance(name) <= width:
        return name
    words = name.split(' ')
    first, i = words[0], 1
    while i < len(words) and fm.horizontalAdvance(first + ' ' + words[i]) <= width:
        first += ' ' + words[i]; i += 1
    rest = ' '.join(words[i:])
    first = fm.elidedText(first, Qt.ElideRight, width)
    return first + ('\n' + fm.elidedText(rest, Qt.ElideRight, width) if rest else '')


class AppTile(QToolButton):
    """A program: its picture and name; a click starts it, a right click
    shows what can be done with it."""
    menu_wanted = pyqtSignal(object, object)

    def __init__(self, page, app, star=False):
        super().__init__()
        self.page, self.app, self.star = page, app, star
        s = page.s
        self.setObjectName('notchToggle'); self.setCursor(Qt.PointingHandCursor)
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setIcon(_app_icon(app)); self.setIconSize(QSize(s(30), s(30)))
        name = str(app.get('name') or app.get('desktop_id') or '')
        self.setText(tile_label(self, name, s(84) - 18))
        self.setToolTip(name + ('  ★' if star else '') + (('\n' + app['comment']) if app.get('comment') else ''))
        self.setAccessibleName(name)
        self.setFixedSize(s(84), s(74))
        self.clicked.connect(lambda: (page.notch.close_notch(), _launch(app)))
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(lambda pos: self.menu_wanted.emit(self, pos))

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.star:                           # a favorite of Eduka-Desktop: a small star
            s = self.page.s
            p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
            f = QFont(self.font()); f.setPixelSize(max(9, s(11))); p.setFont(f)
            p.setPen(QColor('#f5a623'))
            p.drawText(QRectF(0, s(3), self.width() - s(7), s(14)), Qt.AlignRight | Qt.AlignTop, '★')
            p.end()


def _app_icon(app):
    name = str(app.get('icon') or '')
    if name.startswith('/'):
        ic = QIcon(name)
        if not ic.isNull():
            return ic
    return icon(name or 'application-x-executable', 'application-x-executable')


class AppPicker(QWidget):
    """Choose an installed program (search by name)."""
    chosen = pyqtSignal(object)
    closed = pyqtSignal()

    def __init__(self, page):
        super().__init__()
        self.page = page
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(page.s(6))
        self.search = QLineEdit(); self.search.setPlaceholderText(_('Search a program…')); self.search.setClearButtonEnabled(True)
        back = page.button(_('Back'), 'go-previous', self.closed.emit)
        v.addLayout(page.row(self.search, back, stretch_at=0))
        self.list = QListWidget(); self.list.setIconSize(QSize(page.s(22), page.s(22)))
        self.list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.list.itemActivated.connect(lambda it: self.chosen.emit(it.data(Qt.UserRole)))
        self.list.itemClicked.connect(lambda it: self.chosen.emit(it.data(Qt.UserRole)))
        v.addWidget(self.list, 1)
        self.search.textChanged.connect(self.fill)
        self.search.returnPressed.connect(lambda: self.list.count() and self.chosen.emit(self.list.item(0).data(Qt.UserRole)))

    def start(self):
        self.apps = sorted(_apps(), key=lambda a: str(a.get('name', '')).casefold())
        self.search.clear(); self.fill(''); self.search.setFocus()

    def fill(self, text):
        q = str(text or '').casefold().strip()
        self.list.clear()
        for a in self.apps:
            blob = ' '.join(str(a.get(k, '')) for k in ('name', 'name_en', 'generic', 'comment', 'keywords')).casefold()
            if q and q not in blob:
                continue
            it = QListWidgetItem(_app_icon(a), str(a.get('name', '')))
            it.setData(Qt.UserRole, a); self.list.addItem(it)
            if self.list.count() >= 200:
                break


class _Grid(QScrollArea):
    """Tiles in rows, scrolled when there are many. With the width of a
    tile, as many columns as fit the notch (at most `columns`); the tiles
    move to the next row when the notch is narrower (Size: Small)."""

    def __init__(self, page, columns=6, tile=0):
        super().__init__()
        self.page, self.most, self.tile = page, columns, tile
        self.columns = columns
        self.items = []                         # (widget, span) in order
        self._row, self._col = 0, 0
        self.setWidgetResizable(True); self.setFrameShape(QFrame.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.inner = QWidget(); self.inner.setObjectName('notchClear')
        box = QVBoxLayout(self.inner); box.setContentsMargins(0, 0, 0, 0); box.setSpacing(page.s(6))
        self.grid = QGridLayout(); self.grid.setContentsMargins(0, 0, 0, 0); self.grid.setSpacing(page.s(6))
        self.grid.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        # Wide widgets (a message, the card of a drive) go below the tiles,
        # across the whole width.
        self.wide = QVBoxLayout(); self.wide.setContentsMargins(0, 0, 0, 0); self.wide.setSpacing(page.s(6))
        box.addLayout(self.grid); box.addLayout(self.wide); box.addStretch(1)
        self.setWidget(self.inner)

    def fitting(self):
        if not self.tile:
            return self.most
        gap = self.grid.spacing()
        bar = self.verticalScrollBar()
        width = self.viewport().width() - (0 if bar.isVisible() else bar.sizeHint().width())
        return max(1, min(self.most, (width + gap) // (self.tile + gap)))

    def clear(self):
        for lay in (self.grid, self.wide):
            while lay.count():
                w = lay.takeAt(0).widget()
                if w is not None:
                    w.deleteLater()
        self.items = []
        self._row, self._col = 0, 0
        self.columns = self.fitting()

    def add(self, widget, span=1):
        """The next free cell; a widget with a span gets a whole row below
        the tiles."""
        if span > 1:
            self.wide.addWidget(widget)
            return
        self.items.append((widget, span))
        self._place(widget, span)

    def _place(self, widget, span):
        self.grid.addWidget(widget, self._row, self._col)
        self._col += 1
        if self._col >= self.columns:
            self._row += 1; self._col = 0

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if self.tile and self.items and self.fitting() != self.columns:
            self.columns = self.fitting()
            for w, _span in self.items:
                self.grid.removeWidget(w)
            self._row, self._col = 0, 0
            for w, span in self.items:
                self._place(w, span)


# ---------------------------------------------------------------- Apps
class AppsPage(Page):
    """The programs of Eduka-Norra: the favorites of Eduka-Desktop (★)
    first, then the ones added here or with "Add app to Eduka-Norra"."""

    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.status_line = self.sub()
        add = self.button(_('Add an app'), 'list-add', self.pick, primary=True)
        v.addLayout(self.row(self.status_line, add, stretch_at=0))
        self.stack = QStackedWidget(); v.addWidget(self.stack, 1)
        self.tiles = _Grid(self, 7, self.s(84)); self.stack.addWidget(self.tiles)
        self.picker = AppPicker(self); self.stack.addWidget(self.picker)
        self.picker.chosen.connect(self.add_app); self.picker.closed.connect(lambda: self.stack.setCurrentIndex(0))
        self._mtime = None

    def refresh(self):
        if self.stack.currentIndex() != 0:
            return
        apps = _apps()
        favs = [_app_by_key(k, apps) for k in favorites()]
        favs = [a for a in favs if a is not None]
        added = [_app_by_key(k, apps) for k in na.read_apps()]
        added = [a for a in added if a is not None and a not in favs]
        self.tiles.clear()
        for a in favs:
            t = AppTile(self, a, star=True); t.menu_wanted.connect(self.menu); self.tiles.add(t)
        for a in added:
            t = AppTile(self, a); t.menu_wanted.connect(self.menu); self.tiles.add(t)
        if not favs and not added:
            self.tiles.add(self.sub(_('No programs yet. "Add an app", or right-click a program in Eduka-Desktop or a '
                                      '.desktop file in the file manager: "Add app to Eduka-Norra".')), span=7)
        self.status_line.setText(_('★ favorites of Eduka-Desktop: {n} of 5').replace('{n}', str(len(favs))))

    def pick(self, favorite=False):
        """Choose a program to add (favorite: as a favorite of Eduka-Desktop,
        from the + of the Dashboard)."""
        self._as_favorite = bool(favorite)
        self.stack.setCurrentIndex(1); self.picker.start()

    def add_app(self, app):
        favorite = getattr(self, '_as_favorite', False); self._as_favorite = False
        self.stack.setCurrentIndex(0)
        if isinstance(app, dict) and app.get('desktop_id'):
            if favorite:
                if not set_favorite(app, True):
                    self.refresh()
                    self.status_line.setText(_('Eduka-Desktop has five favorites already: remove one first.'))
                    return
                self.notch.show_tab('dashboard'); return
            na.add_app(app['desktop_id'])
        self.refresh()

    def menu(self, tile, pos):
        app = tile.app
        m = QMenu(self)
        m.addAction(icon('system-run'), _('Open'), lambda: (self.notch.close_notch(), _launch(app)))
        if is_favorite(app):
            m.addAction(icon('list-remove'), _('Remove from the favorites of Eduka-Desktop'),
                        lambda: (set_favorite(app, False), self.refresh()))
        else:
            m.addAction(icon('emblem-favorite', 'starred'), _('Favorite in Eduka-Desktop'), lambda: self.favorite(app))
        if na.has_app(app.get('desktop_id')):
            m.addAction(icon('edit-delete', 'list-remove'), _('Remove from Eduka-Norra'),
                        lambda: (na.remove_app(app.get('desktop_id')), self.refresh()))
        m.exec_(tile.mapToGlobal(pos))

    def favorite(self, app):
        if not set_favorite(app, True):
            self.status_line.setText(_('Eduka-Desktop has five favorites already: remove one first.'))
            return
        self.refresh()


# ---------------------------------------------------------------- Folders
def user_dir(name):
    """A folder of the account (XDG user dirs; 1.2.3 makes them at login)."""
    home = Path.home()
    conf = Path(os.environ.get('XDG_CONFIG_HOME') or home/'.config')/'user-dirs.dirs'
    try:
        for line in conf.read_text(encoding='utf-8').splitlines():
            m = re.match(r'^XDG_' + name + r'_DIR="(.*)"$', line.strip())
            if m:
                return Path(m.group(1).replace('$HOME', str(home)))
    except OSError:
        pass
    return home/{'DESKTOP': 'Desktop', 'DOCUMENTS': 'Documents', 'DOWNLOAD': 'Downloads', 'PICTURES': 'Pictures',
                 'MUSIC': 'Music', 'VIDEOS': 'Videos'}.get(name, '')


FOLDERS = (('HOME', 'Home', 'user-home'), ('DESKTOP', 'Desktop', 'user-desktop'),
           ('DOCUMENTS', 'Documents', 'folder-documents'), ('DOWNLOAD', 'Downloads', 'folder-download'),
           ('PICTURES', 'Pictures', 'folder-pictures'), ('MUSIC', 'Music', 'folder-music'),
           ('VIDEOS', 'Videos', 'folder-videos'), ('TRASH', 'Trash', 'user-trash'))
# Mount points of the system and of the live system are never shown.
_SYSTEM = re.compile(r'^/(run/live|lib/live|cdrom|boot|usr|var|snap|proc|sys|dev|run/user/\d+/doc)(/|$)')


def drives():
    """USB drives, memory cards and other disks the person mounted (in
    /media and /run/media, as the file manager mounts them; never the disks
    of the system or of the live system):
    [(mount point, label, free bytes, total bytes)]."""
    out = []
    try:
        lines = Path('/proc/self/mounts').read_text(encoding='utf-8', errors='replace').splitlines()
    except OSError:
        return out
    seen = set()
    for line in lines:
        parts = line.split()
        if len(parts) < 3:
            continue
        mp = parts[1].replace('\\040', ' ').replace('\\011', '\t')
        if not re.match(r'^/(media|run/media)/', mp) or _SYSTEM.match(mp) or mp in seen:
            continue
        seen.add(mp)
        try:
            st = os.statvfs(mp)
        except OSError:
            continue
        out.append((mp, os.path.basename(mp.rstrip('/')) or mp, st.f_bavail * st.f_frsize, st.f_blocks * st.f_frsize))
    return out[:8]


def _size(n):
    for unit in ('B', 'KB', 'MB', 'GB', 'TB'):
        if n < 1024 or unit == 'TB':
            return f'{n:.0f} {unit}' if unit in ('B', 'KB') else f'{n:.1f} {unit}'
        n /= 1024.0


class FolderPage(Page):
    """The home folder first, then Documents, Downloads, Pictures, Music,
    Videos and the Trash, then the drives that are plugged in."""

    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.tiles = _Grid(self, 8, self.s(72)); v.addWidget(self.tiles, 1)
        self.status_line = self.sub(); v.addWidget(self.status_line)

    def refresh(self):
        self.tiles.clear()
        for key, name, ic in FOLDERS:
            path = 'trash:///' if key == 'TRASH' else str(Path.home() if key == 'HOME' else user_dir(key))
            if key not in ('HOME', 'TRASH') and not Path(path).is_dir():
                continue
            b = QToolButton(); b.setObjectName('notchToggle'); b.setCursor(Qt.PointingHandCursor)
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon); b.setIcon(icon(ic, 'folder'))
            b.setIconSize(QSize(self.s(30), self.s(30))); b.setText(tile_label(b, _(name), self.s(72) - 14))
            b.setToolTip(path if key != 'TRASH' else _(name))
            b.setAccessibleName(_(name)); b.setFixedSize(self.s(72), self.s(70))
            b.clicked.connect(lambda _c=False, p=path: (self.notch.close_notch(), open_path(p)))
            self.tiles.add(b)
        found = drives()
        for mp, label, free, total in found:
            card = QPushButton(); card.setObjectName('notchToggle'); card.setCursor(Qt.PointingHandCursor)
            card.setIcon(icon('drive-removable-media-usb', 'drive-removable-media')); card.setIconSize(QSize(self.s(26), self.s(26)))
            used = 0 if not total else int(100 * (total - free) / total)
            card.setText(f' {label}\n {_("{free} free of {total}").replace("{free}", _size(free)).replace("{total}", _size(total))}'
                         f'  ({used} %)')
            card.setToolTip(mp); card.setMinimumHeight(self.s(54))
            card.clicked.connect(lambda _c=False, p=mp: (self.notch.close_notch(), open_path(p)))
            self.tiles.add(card, span=8)
        self.status_line.setText(_('No USB drive is plugged in.') if not found else
                                 _('Before pulling out a USB drive, eject it in Eduka-Panel.'))


# ---------------------------------------------------------------- Edukasaun
class EdukasaunPage(Page):
    """The learning, science and game programs of Eduka-Desktop, by class
    level (Eduka-Desktop: right click → Class level)."""

    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.levels = QHBoxLayout(); self.levels.setSpacing(self.s(4)); v.addLayout(self.levels)
        self.tiles = _Grid(self, 7, self.s(84)); v.addWidget(self.tiles, 1)
        self.level = ''

    def refresh(self):
        try:
            from eduka_common import filter_apps
            import eduka_levels as lv
        except Exception:
            return
        apps = filter_apps(_apps(), 'Edukasaun')
        groups = lv.group_by_level(apps)
        while self.levels.count():
            w = self.levels.takeAt(0).widget()
            if w is not None:
                w.deleteLater()
        keys = [k for k, _a in groups]
        if self.level not in keys:
            self.level = ''
        for key, title in [('', 'All')] + [(k, lv.short_name(k)) for k in keys]:
            b = QPushButton(_(title)); b.setObjectName('notchChip'); b.setCheckable(True); b.setChecked(key == self.level)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, k=key: (setattr(self, 'level', k), self.refresh()))
            self.levels.addWidget(b)
        self.levels.addStretch(1)
        self.tiles.clear()
        shown = [a for k, items in groups if self.level in ('', k) for a in items]
        for a in shown[:84]:
            self.tiles.add(AppTile(self, a))
        if not shown:
            self.tiles.add(self.sub(_('No learning programs are installed yet.')), span=7)


# ---------------------------------------------------------------- AI usage
def _tokens(n):
    n = int(n or 0)
    if n >= 1_000_000:
        return f'{n / 1_000_000:.1f} M'
    if n >= 1000:
        return f'{n / 1000:.1f} k'
    return str(n)


def _clock(ts):
    return time.strftime('%H:%M', time.localtime(ts)) if ts else '—'


class _Meter(QWidget):
    """A label above a bar: what is used of a limit."""

    def __init__(self, page, title):
        super().__init__()
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(page.s(3))
        self.title = QLabel(title); self.title.setObjectName('notchSub'); v.addWidget(self.title)
        self.bar = QProgressBar(); self.bar.setRange(0, 100); self.bar.setTextVisible(False); v.addWidget(self.bar)

    def set(self, text, percent=None):
        self.title.setText(text)
        self.bar.setVisible(percent is not None)
        if percent is not None:
            self.bar.setValue(int(max(0, min(100, percent))))


class AiUsagePage(Page):
    """What the AI tools of this computer used: Claude Code and Codex (their
    own files) and the AI chat of Eduka-Norra (counted when it answers)."""

    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        self.claude_card, cl = self.card('Claude Code')
        self.claude = [self.sub() for _i in range(3)]
        for w in self.claude:
            cl.addWidget(w)
        self.claude_meter = _Meter(self, ''); cl.addWidget(self.claude_meter); cl.addStretch(1)
        self.codex_card, cx = self.card('Codex')
        self.codex_primary = _Meter(self, ''); self.codex_secondary = _Meter(self, '')
        self.codex_note = self.sub()
        for w in (self.codex_primary, self.codex_secondary, self.codex_note):
            cx.addWidget(w)
        cx.addStretch(1)
        self.chat_card, ch = self.card(_('AI chat of Eduka-Norra'))
        self.chat = self.sub(); ch.addWidget(self.chat); ch.addStretch(1)
        for c in (self.claude_card, self.codex_card, self.chat_card):
            row.addWidget(c, 1)
        self._busy = False; self._last = 0.0

    def tick(self):
        if time.time() - self._last > 60:
            self.refresh()

    def refresh(self):
        if self._busy:
            return
        self._busy = True; self._last = time.time()

        def work():
            import eduka_norra_dev as dev
            import eduka_norra_ai as nai
            return dev.claude_usage(), dev.codex_usage(), nai.read_usage()

        def done(res):
            self._busy = False
            if isinstance(res, tuple):
                self.show_usage(*res)
        run_in_thread(self, work, done)

    def show_usage(self, claude, codex, chat):
        if not claude.get('found'):
            self.claude[0].setText(_('Claude Code is not used on this computer.'))
            self.claude[1].setText(''); self.claude[2].setText(''); self.claude_meter.set('', None)
        else:
            if claude.get('block_end'):
                self.claude[0].setText(_('This 5-hour window: {tokens} tokens in {n} answers')
                                       .replace('{tokens}', _tokens(claude['block_tokens'])).replace('{n}', str(claude['block_answers'])))
                left = max(0.0, claude['block_end'] - time.time())
                self.claude_meter.set(_('Starts again at {time}').replace('{time}', _clock(claude['block_end'])),
                                      100 * (1 - left / (5 * 3600)))
            else:
                self.claude[0].setText(_('No 5-hour window is running.')); self.claude_meter.set('', None)
            self.claude[1].setText(_('Today: {tokens} tokens').replace('{tokens}', _tokens(claude.get('today'))))
            self.claude[2].setText(_('Last 7 days: {tokens} tokens').replace('{tokens}', _tokens(claude.get('week'))))
        if not codex.get('found'):
            self.codex_primary.set(_('Codex is not used on this computer.'), None); self.codex_secondary.set('', None)
            self.codex_note.setText('')
        else:
            for meter, lim, name in ((self.codex_primary, codex.get('primary'), _('5-hour limit')),
                                     (self.codex_secondary, codex.get('secondary'), _('Weekly limit'))):
                if lim:
                    meter.set(_('{name}: {used} % used, {left} % left · starts again {time}')
                              .replace('{name}', name).replace('{used}', f"{lim['used']:.0f}")
                              .replace('{left}', f"{100 - lim['used']:.0f}")
                              .replace('{time}', time.strftime('%a %H:%M', time.localtime(lim['resets'])) if lim.get('resets') else '—'),
                              lim['used'])
                else:
                    meter.set(name + ': —', None)
            self.codex_note.setText(_('As Codex wrote it at {time}.').replace('{time}', _clock(codex.get('time'))) if codex.get('time') else '')
        day = (chat.get('days') or {}).get(time.strftime('%Y-%m-%d'), {})
        lines = []
        names = {'claude': 'Claude', 'openai': 'ChatGPT', 'gemini': 'Gemini', 'deepseek': 'DeepSeek', 'grok': 'Grok',
                 'compatible': _('Server')}
        for service, entry in sorted(day.items()):
            lines.append(f"{names.get(service, service)}: " + _('{tokens} tokens in {n} answers today')
                         .replace('{tokens}', _tokens(int(entry.get('in', 0)) + int(entry.get('out', 0))))
                         .replace('{n}', str(entry.get('answers', 0))))
        lim = (chat.get('limits') or {}).get('openai')
        if lim and lim.get('remaining-tokens'):
            lines.append(_('ChatGPT: {n} tokens left this minute').replace('{n}', str(lim['remaining-tokens'])))
        self.chat.setText('\n'.join(lines) or _('The AI chat has not answered today.'))


# ---------------------------------------------------------------- Claude Code
class ClaudeCodePage(Page):
    """Claude Code asks for permission, asks a question or is done: with
    its hooks, Eduka-Norra shows it at once (and lists it here)."""

    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.state = self.sub()
        self.connect_btn = self.button(_('Connect Claude Code'), 'list-add', self.toggle_hooks, primary=True)
        v.addLayout(self.row(self.state, self.connect_btn, stretch_at=0))
        self.list = QListWidget(); v.addWidget(self.list, 1)
        self.status_line = self.sub(); v.addWidget(self.status_line)

    def tick(self):
        if int(time.time()) % 5 == 0:
            self.fill()

    def refresh(self):
        import eduka_norra_dev as dev
        on = dev.hooks_installed()
        found = dev.claude_installed()
        self.connect_btn.setText(' ' + (_('Disconnect') if on else _('Connect Claude Code')))
        self.connect_btn.setEnabled(found or on)
        self.state.setText(_('Connected: permission requests, questions and finished work of Claude Code show in '
                             'Eduka-Norra.') if on else
                           (_('Claude Code is not installed on this computer.') if not found else
                            _('Not connected yet. "Connect Claude Code" adds its hooks to ~/.claude/settings.json '
                              '(a copy of the file is kept).')))
        self.fill()

    def fill(self):
        import eduka_norra_dev as dev
        events = dev.claude_events()
        self.list.clear()
        icons = {'permission': 'dialog-password', 'question': 'dialog-question', 'done': 'emblem-default'}
        for e in events:
            when = time.strftime('%H:%M', time.localtime(float(e.get('time') or 0)))
            it = QListWidgetItem(icon(icons.get(e.get('kind'), 'utilities-terminal'), 'utilities-terminal'),
                                 f"{when}  {e.get('project', '')} — {e.get('message', '')}")
            self.list.addItem(it)
        if not events:
            self.list.addItem(QListWidgetItem(_('Nothing yet.')))

    def toggle_hooks(self):
        import eduka_norra_dev as dev
        on = not dev.hooks_installed()
        if dev.set_hooks(on):
            self.status_line.setText(_('Claude Code is connected. It uses the hooks from its next start.') if on
                                     else _('The hooks of Eduka-Norra were removed from Claude Code.'))
        else:
            self.status_line.setText(_('The settings of Claude Code could not be changed (is the file valid JSON?).'))
        self.refresh()


# ---------------------------------------------------------------- GitHub
class GitHubPage(Page):
    """Pull requests that wait for your review (a read-only token)."""

    def build(self):
        v = QVBoxLayout(self); v.setContentsMargins(0, 0, 0, 0); v.setSpacing(self.s(6))
        self.token = QLineEdit(); self.token.setEchoMode(QLineEdit.Password)
        self.token.setPlaceholderText(_('A GitHub token that may only read (fine-grained, "Pull requests: read")'))
        self.save_btn = self.button(_('Save'), 'document-save', self.save_token, primary=True)
        self.token_row = QWidget(); tr = QHBoxLayout(self.token_row); tr.setContentsMargins(0, 0, 0, 0)
        tr.addWidget(self.token, 1); tr.addWidget(self.save_btn)
        v.addWidget(self.token_row)
        self.list = QListWidget(); self.list.itemActivated.connect(self.open_item); self.list.itemClicked.connect(self.open_item)
        v.addWidget(self.list, 1)
        self.status_line = self.sub()
        v.addLayout(self.row(self.status_line, self.button(_('Refresh'), 'view-refresh', lambda: self.refresh(force=True)),
                             self.button(_('Token…'), 'dialog-password', lambda: self.token_row.setVisible(True)),
                             stretch_at=0))
        self._busy = False; self._last = 0.0

    def tick(self):
        if time.time() - self._last > 300:
            self.refresh()

    def refresh(self, force=False):
        import eduka_norra_ai as nai
        key = nai.read_key('github')
        self.token_row.setVisible(not key)
        if not key:
            self.list.clear(); self.status_line.setText(_('Paste a read-only token to see the pull requests that wait '
                                                          'for your review.'))
            return
        if self._busy or (not force and time.time() - self._last < 60):
            return
        self._busy = True; self._last = time.time(); self.status_line.setText(_('Looking…'))

        def work():
            import eduka_norra_dev as dev
            return dev.github_reviews(key)

        def done(res):
            self._busy = False
            items, err = res if isinstance(res, tuple) else ([], 'offline')
            self.list.clear()
            for pr in items:
                it = QListWidgetItem(icon('vcs-pull-request', 'mail-mark-unread'),
                                     f"{pr['repo']}#{pr['number']}  {pr['title']}\n{pr['author']} · "
                                     f"{time.strftime('%d %b %H:%M', time.localtime(pr['updated']))}"
                                     + ('  · ' + _('draft') if pr.get('draft') else ''))
                it.setData(Qt.UserRole, pr['url']); self.list.addItem(it)
            if err == 'key':
                self.status_line.setText(_('GitHub did not accept the token.')); self.token_row.setVisible(True)
            elif err:
                self.status_line.setText(_('GitHub cannot be reached now.'))
            else:
                self.status_line.setText(_('{n} pull requests wait for your review.').replace('{n}', str(len(items)))
                                         if items else _('No pull request waits for your review.'))
        run_in_thread(self, work, done)

    def save_token(self):
        import eduka_norra_ai as nai
        nai.write_key('github', self.token.text()); self.token.clear()
        self.refresh(force=True)

    def open_item(self, it):
        url = it.data(Qt.UserRole) if it is not None else ''
        if isinstance(url, str) and url.startswith('https://github.com/'):
            self.notch.close_notch(); open_path(url)


# ---------------------------------------------------------------- Buddy
class BuddyView(QWidget):
    """The Buddy, drawn round with light and shadow (it looks solid), that
    breathes and looks at the pointer."""

    def __init__(self, page):
        super().__init__()
        self.page = page; self.t = 0.0; self.happy = False
        self.setMinimumSize(page.s(150), page.s(150))
        self.timer = QTimer(self); self.timer.setInterval(50); self.timer.timeout.connect(self._tick)

    def _tick(self):
        self.t += 0.05; self.update()

    def paintEvent(self, _e):
        import eduka_notch_extras as ex
        cfg = self.page.cfg
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        side = min(self.width(), self.height()) - self.page.s(10)
        bob = math.sin(self.t * 2.2) * self.page.s(3) if self.page.notch.animations() else 0.0
        r = QRectF((self.width() - side) / 2, (self.height() - side) / 2 + bob, side, side)
        # A soft shadow on the ground.
        shadow = QRadialGradient(QPointF(r.center().x(), r.bottom() - side * 0.06), side * 0.4)
        shadow.setColorAt(0, QColor(0, 0, 0, 70)); shadow.setColorAt(1, QColor(0, 0, 0, 0))
        p.setPen(Qt.NoPen); p.setBrush(shadow)
        p.drawEllipse(QRectF(r.center().x() - side * 0.36, r.bottom() - side * 0.12, side * 0.72, side * 0.12))
        from PyQt5.QtGui import QCursor
        pos = self.mapFromGlobal(QCursor.pos())
        look = QPointF(max(-1.0, min(1.0, (pos.x() - r.center().x()) / side)), max(-1.0, min(1.0, (pos.y() - r.center().y()) / side)))
        ex.paint_buddy(p, r, cfg.get('buddy_kind', 'cat'), cfg.get('buddy_color', 'orange'), look,
                       happy=self.happy, t=self.t)
        # Light from the top left and shade at the bottom right: a round body.
        light = QRadialGradient(QPointF(r.left() + side * 0.35, r.top() + side * 0.3), side * 0.75)
        light.setColorAt(0, QColor(255, 255, 255, 70)); light.setColorAt(0.5, QColor(255, 255, 255, 0))
        light.setColorAt(1, QColor(0, 0, 0, 45))
        p.setCompositionMode(QPainter.CompositionMode_SourceAtop)
        p.setBrush(light); p.drawEllipse(r.adjusted(side * 0.08, side * 0.12, -side * 0.08, -side * 0.02))
        p.end()


class BuddyPage(Page):
    """Talk with the Buddy: the AI chat of Eduka-Norra, short and friendly,
    as the cat, dog or owl of Eduka-Settings → Eduka-Norra → Buddy & more."""

    def build(self):
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        self.view = BuddyView(self); row.addWidget(self.view)
        right = QVBoxLayout(); right.setSpacing(self.s(6))
        self.chat = QTextBrowser(); right.addWidget(self.chat, 1)
        self.edit = QLineEdit(); self.edit.setPlaceholderText(_('Say something to your Buddy…'))
        self.edit.returnPressed.connect(self.send)
        self.send_btn = self.button(_('Send'), 'document-send', self.send, primary=True)
        right.addLayout(self.row(self.edit, self.send_btn, stretch_at=0))
        self.status_line = self.sub(); right.addWidget(self.status_line)
        row.addLayout(right, 1)
        self.history = []

    def refresh(self):
        self.view.timer.start()
        kind = {'cat': _('Cat'), 'dog': _('Dog'), 'owl': _('Owl')}.get(self.cfg.get('buddy_kind'), _('Cat'))
        self.status_line.setText(kind + ' · ' + _('Answers can be wrong: check what matters.'))
        self.render()

    def hidden(self):
        self.view.timer.stop()

    def focus(self):
        self.edit.setFocus()

    def render(self):
        accent = self.notch.palette_colors()[3].name()
        parts = []
        for m in self.history[-12:]:
            who = _('You') if m['role'] == 'user' else _('Buddy')
            parts.append(f"<p><b style='color:{accent if m['role'] == 'user' else '#e8902f'}'>{h(who)}</b><br>"
                         f"{h(m['content']).replace(chr(10), '<br>')}</p>")
        self.chat.setHtml(''.join(parts) or f"<p>{h(_('Hello! Ask me something or tell me about your day.'))}</p>")
        self.chat.verticalScrollBar().setValue(self.chat.verticalScrollBar().maximum())

    def send(self):
        text = self.edit.text().strip()
        if not text or not self.send_btn.isEnabled():
            return
        from eduka_notch_modules import ai_ask, ai_error_text
        kind = {'cat': 'cat', 'dog': 'dog', 'owl': 'owl'}.get(self.cfg.get('buddy_kind'), 'cat')
        system = (f'You are the Buddy of Eduka-Norra, a friendly {kind} that lives at the top of the screen of a school '
                  'computer in Timor-Leste. Answer in the language the person writes in, in one to three short, kind '
                  'sentences suitable for children; you may make a small sound of your animal. For lessons, encourage '
                  'and give hints rather than full answers.')
        self.history.append({'role': 'user', 'content': text}); self.edit.clear(); self.render()
        self.send_btn.setEnabled(False); self.view.happy = True
        messages = [{'role': m['role'], 'content': m['content']} for m in self.history[-10:]]

        def work():
            return ai_ask(self.notch, messages, system, lambda _p: None)

        def done(res):
            self.send_btn.setEnabled(True); self.view.happy = False
            answer, err = res if isinstance(res, tuple) else ('', str(res))
            if answer:
                self.history.append({'role': 'assistant', 'content': answer})
            if err:
                self.status_line.setText(ai_error_text(err))
            self.render()
        run_in_thread(self, work, done)


def _faith_page(notch):
    import eduka_faith_page
    return eduka_faith_page.FaithPage(notch)


PAGES = {'apps': AppsPage, 'folder': FolderPage, 'edukasaun': EdukasaunPage, 'aiusage': AiUsagePage,
         'claudecode': ClaudeCodePage, 'github': GitHubPage, 'buddy': BuddyPage, 'faith': _faith_page}
