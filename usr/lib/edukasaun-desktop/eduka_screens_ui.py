#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Qt parts of the screen arrangement (1.1.29), shared by Eduka-Panel and
Eduka-Settings:

* mode_pixmap(): small pictures of the four ways to use two screens;
* ScreenChooser: the choice that appears when a projector, TV or monitor is
  plugged in, and on Super+P (like Windows): only this screen, duplicate,
  extend, only the second screen;
* KeepDialog: "Keep this picture?" with a countdown; without an answer the
  old arrangement comes back, so a projector that cannot show the chosen
  picture never leaves a dark screen;
* ScreenWatcher: notices a cable being plugged in or out (RandR events of
  the X server through xev, or a light check every few seconds), turns the
  computer's own screen on again when the projector is unplugged, and puts
  back the arrangement remembered for these screens.
"""
import ctypes, os, shutil, signal, subprocess

from PyQt5.QtCore import Qt, QObject, QRectF, QSize, QSocketNotifier, QTimer, pyqtSignal
from PyQt5.QtGui import QColor, QGuiApplication, QPainter, QPen, QPixmap
from PyQt5.QtWidgets import (QApplication, QDialog, QFrame, QHBoxLayout, QLabel, QPushButton, QToolButton,
                             QVBoxLayout, QWidget)

import eduka_screens as es

try:
    from eduka_common import _, get_icon
except Exception:          # pragma: no cover - used outside the suite
    def _(text):
        return text
    get_icon = None

MODE_TEXT = {
    'internal': ('Only this screen', 'The computer\'s own screen; the second screen stays dark.'),
    'mirror': ('Duplicate', 'The same picture on both screens: lessons with a projector or TV.'),
    'extend': ('Extend', 'One large desktop over both screens.'),
    'external': ('Only the second screen', 'Only the projector, TV or monitor; the computer\'s screen goes dark.'),
}


def mode_pixmap(mode, accent='#3b87d4', w=96, h=56, dark=False):
    """Two screens: the computer (left) and the second screen (right)."""
    pix = QPixmap(w, h); pix.fill(Qt.transparent)
    p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    frame = QColor('#8ea3bb' if not dark else '#9aa7b6')
    off = QColor('#20262e' if not dark else '#11161c')
    acc = QColor(accent)
    light = QColor(accent); light.setAlpha(110)
    left = QRectF(4, 10, w * 0.46, h * 0.56)
    right = QRectF(w * 0.54, 6, w * 0.42, h * 0.64)

    def screen(r, fill, label=None, partial=None):
        p.setPen(QPen(frame, 1.6)); p.setBrush(fill); p.drawRoundedRect(r, 4, 4)
        if partial is not None:
            p.setPen(Qt.NoPen); p.setBrush(partial)
            p.drawRoundedRect(QRectF(r.x() + 3, r.bottom() - 7, r.width() - 6, 4), 2, 2)
        if label:
            p.setPen(QColor('#ffffff')); f = p.font(); f.setBold(True); f.setPixelSize(int(r.height() * 0.42)); p.setFont(f)
            p.drawText(r, Qt.AlignCenter, label)

    if mode == 'internal':
        screen(left, acc, '1'); screen(right, off)
    elif mode == 'mirror':
        screen(left, acc, '1'); screen(right, acc, '1')
    elif mode == 'extend':
        screen(left, acc, '1'); screen(right, light, '2', partial=acc)
    else:
        screen(left, off); screen(right, acc, '1')
    # The stand of the computer screen and of the monitor.
    p.setPen(QPen(frame, 2))
    p.drawLine(int(left.center().x()) - 8, int(left.bottom()) + 6, int(left.center().x()) + 8, int(left.bottom()) + 6)
    p.drawLine(int(right.center().x()), int(right.bottom()), int(right.center().x()), int(right.bottom()) + 5)
    p.drawLine(int(right.center().x()) - 7, int(right.bottom()) + 6, int(right.center().x()) + 7, int(right.bottom()) + 6)
    p.end()
    return pix


def _accent():
    try:
        from eduka_common import theme_accent
        return theme_accent()
    except Exception:
        return '#3b87d4'


class KeepDialog(QDialog):
    """Keep the new arrangement? Without an answer it goes back."""
    def __init__(self, seconds=15, parent=None, qss=''):
        super().__init__(parent, Qt.Dialog | Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)
        self.setObjectName('keepDialog')
        self.left = seconds
        box = QFrame(self); box.setObjectName('popupBox')
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0); outer.addWidget(box)
        lay = QVBoxLayout(box); lay.setContentsMargins(22, 18, 22, 16); lay.setSpacing(10)
        title = QLabel(_('Keep this picture?')); title.setObjectName('popTitle'); lay.addWidget(title)
        self.text = QLabel(); self.text.setWordWrap(True); self.text.setMinimumWidth(340); lay.addWidget(self.text)
        row = QHBoxLayout(); row.addStretch(1)
        undo = QPushButton(_('Undo')); undo.clicked.connect(self.reject); row.addWidget(undo)
        keep = QPushButton(_('Keep')); keep.setObjectName('primary'); keep.setDefault(True); keep.clicked.connect(self.accept)
        row.addWidget(keep); lay.addLayout(row)
        self.setStyleSheet(qss or 'QFrame#popupBox{background:#ffffff;border:1px solid #c9d6e6;border-radius:14px;}'
                                  'QLabel#popTitle{font-size:15px;font-weight:800;}'
                                  'QPushButton{padding:7px 16px;border-radius:9px;}'
                                  'QPushButton#primary{background:#3b87d4;color:white;border:0;font-weight:700;}')
        self.timer = QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(1000)
        self.tick(first=True)

    def tick(self, first=False):
        if not first:
            self.left -= 1
        if self.left <= 0:
            self.timer.stop(); self.reject(); return
        self.text.setText(_('The screens go back to how they were in {n} seconds.').replace('{n}', str(self.left)))

    def place(self):
        self.adjustSize()
        scr = QGuiApplication.primaryScreen()
        g = scr.geometry() if scr else None
        if g is not None:
            self.move(g.x() + (g.width() - self.width()) // 2, g.y() + (g.height() - self.height()) // 2)


def apply_mode(mode, direction='right', choices=None, primary_id=None, confirm=None, parent=None, qss='',
               outputs=None, done=None):
    """Arrange the screens, remember it for these screens and, when
    `confirm` (default: for 'external' and for own choices), ask to keep it.
    done(ok, message) is called at the end."""
    outputs = outputs if outputs is not None else es.query()
    before = es.state_args(outputs)
    args = es.plan(outputs, mode, direction, choices, primary_id)
    ok, msg = es.run(args)
    if not ok:
        if done:
            done(False, msg)
        return False
    if confirm is None:
        confirm = mode == 'external' or bool(choices)

    def keep():
        es.remember(outputs, mode, direction, choices, primary_id)
        if done:
            done(True, '')

    if not confirm:
        keep(); return True

    def ask():
        # Over the Settings window when it asked (one task bar button);
        # alone from Eduka-Panel's chooser, which is hidden by then.
        owner = parent if parent is not None and parent.isVisible() else None
        dlg = KeepDialog(15, owner, qss)
        dlg.place()
        if dlg.exec_() == QDialog.Accepted:
            keep()
        else:
            es.run(before)
            if done:
                done(False, 'undone')
    QTimer.singleShot(1300, ask)
    return True


class ScreenChooser(QWidget):
    """Only this screen · Duplicate · Extend · Only the second screen."""
    chosen = pyqtSignal(str)
    settings_requested = pyqtSignal()

    def __init__(self, qss='', dark=False):
        super().__init__(None, Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setObjectName('screenChooser')
        self.dark = dark
        box = QFrame(self); box.setObjectName('popupBox')
        outer = QVBoxLayout(self); outer.setContentsMargins(0, 0, 0, 0); outer.addWidget(box)
        lay = QVBoxLayout(box); lay.setContentsMargins(20, 16, 20, 14); lay.setSpacing(10)
        self.title = QLabel(); self.title.setObjectName('popTitle'); lay.addWidget(self.title)
        self.sub = QLabel(); self.sub.setObjectName('popSub'); self.sub.setWordWrap(True); lay.addWidget(self.sub)
        row = QHBoxLayout(); row.setSpacing(10)
        self.cards = {}
        accent = _accent()
        for i, mode in enumerate(es.MODES, 1):
            title, hint = MODE_TEXT[mode]
            b = QToolButton(); b.setObjectName('chooserCard'); b.setCheckable(True)
            b.setText(f'{i}  ' + _(title)); b.setToolTip(_(hint)); b.setAccessibleName(_(title)); b.setAccessibleDescription(_(hint))
            b.setIcon(QIcon_from(mode_pixmap(mode, accent, 112, 64, dark))); b.setIconSize(QSize(112, 64))
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon); b.setMinimumSize(150, 118); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, m=mode: self.pick(m))
            row.addWidget(b); self.cards[mode] = b
        wide = max(b.sizeHint().width() for b in self.cards.values())
        for b in self.cards.values():        # four cards of one size
            b.setMinimumWidth(wide)
        lay.addLayout(row)
        self.hint = QLabel(); self.hint.setObjectName('popSub'); self.hint.setWordWrap(True); lay.addWidget(self.hint)
        bottom = QHBoxLayout()
        more = QPushButton(_('Display settings…')); more.setObjectName('linkButton'); more.setCursor(Qt.PointingHandCursor)
        more.clicked.connect(lambda: (self.hide(), self.settings_requested.emit()))
        bottom.addWidget(more); bottom.addStretch(1)
        close = QPushButton(_('Close')); close.clicked.connect(self.hide); bottom.addWidget(close)
        lay.addLayout(bottom)
        base = ('QToolButton#chooserCard{border:1px solid rgba(120,140,170,90);border-radius:14px;padding:8px;font-weight:700;}'
                'QToolButton#chooserCard:hover{border:2px solid %s;}'
                'QToolButton#chooserCard:checked{border:2px solid %s;background:rgba(59,135,212,40);}'
                'QToolButton#chooserCard:disabled{color:rgba(120,130,140,150);}'
                'QPushButton#linkButton{border:0;background:transparent;text-decoration:underline;}') % (accent, accent)
        self.setStyleSheet((qss or 'QFrame#popupBox{background:#ffffff;border:1px solid #c9d6e6;border-radius:18px;}'
                                   'QLabel#popTitle{font-size:16px;font-weight:800;}') + base)

    def show_for(self, outputs, new=None):
        con = es.connected(outputs)
        two = len(con) >= 2
        cur = es.current_mode_name(outputs)
        if new:
            names = ', '.join(es.title(o, _) for o in new)
            self.title.setText(_('A second screen was connected'))
            self.sub.setText(names + ' — ' + _('how should the desktop be shown?'))
        else:
            self.title.setText(_('Screens'))
            self.sub.setText(', '.join(es.label(o, _) for o in con) or _('No screen found.'))
        for mode, b in self.cards.items():
            b.setEnabled(two or mode == 'internal')
            b.setChecked(mode == cur)
        self.hint.setText('' if two else _('Connect a projector, TV or monitor with a cable; it appears here by itself.'))
        self.hint.setVisible(not two)
        self.adjustSize()
        scr = QGuiApplication.primaryScreen()
        g = scr.availableGeometry() if scr else None
        if g is not None:
            self.move(g.x() + (g.width() - self.width()) // 2, g.y() + (g.height() - self.height()) // 3)
        self.show(); self.raise_(); self.activateWindow()
        if new and two:
            cur = 'mirror'       # a projector just came: Duplicate is the usual choice in a class
        target = self.cards.get(cur) if cur in self.cards and self.cards[cur].isEnabled() else self.cards['mirror' if two else 'internal']
        target.setFocus()

    def pick(self, mode):
        self.hide()
        self.chosen.emit(mode)

    def keyPressEvent(self, e):
        key = e.key()
        if key == Qt.Key_Escape:
            self.hide(); return
        if Qt.Key_1 <= key <= Qt.Key_4:
            mode = es.MODES[key - Qt.Key_1]
            if self.cards[mode].isEnabled():
                self.pick(mode)
            return
        if key in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            w = QApplication.focusWidget()
            for mode, b in self.cards.items():
                if b is w and b.isEnabled():
                    self.pick(mode); return
        if key in (Qt.Key_Left, Qt.Key_Right):
            order = [b for b in self.cards.values() if b.isEnabled()]
            w = QApplication.focusWidget()
            if w in order:
                i = order.index(w) + (1 if key == Qt.Key_Right else -1)
                order[i % len(order)].setFocus()
            return
        super().keyPressEvent(e)


def QIcon_from(pix):
    from PyQt5.QtGui import QIcon
    return QIcon(pix)


# ---------------------------------------------------------------- watching
def _die_with_parent():
    """The xev helper ends when Eduka-Panel ends (Linux PR_SET_PDEATHSIG)."""
    try:
        ctypes.CDLL('libc.so.6', use_errno=True).prctl(1, signal.SIGTERM, 0, 0, 0)
    except Exception:
        pass


class ScreenWatcher(QObject):
    """A cable plugged in or out: the right picture without any click."""
    connected_new = pyqtSignal(object, object)      # (outputs, new outputs)
    changed = pyqtSignal(str)                       # what happened, in words

    def __init__(self, parent=None, poll_ms=4000):
        super().__init__(parent)
        self.proc = None; self.notifier = None
        self.known = None
        self.timer = QTimer(self); self.timer.setSingleShot(True); self.timer.timeout.connect(self.check)
        self.poll = None
        if not es.available():
            return
        if shutil.which('xev'):
            try:
                self.proc = subprocess.Popen(['xev', '-root', '-event', 'randr', '-1'], stdout=subprocess.PIPE,
                                             stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, preexec_fn=_die_with_parent)
                os.set_blocking(self.proc.stdout.fileno(), False)
                self.notifier = QSocketNotifier(self.proc.stdout.fileno(), QSocketNotifier.Read, self)
                self.notifier.activated.connect(self.on_event)
            except Exception:
                self.proc = None
        if self.proc is None:
            self.poll = QTimer(self); self.poll.timeout.connect(self.check); self.poll.start(poll_ms)
        QTimer.singleShot(2500, self.startup)

    def startup(self):
        """At login: the arrangement remembered for these screens."""
        outs = es.query()
        self.known = {o['id'] for o in es.connected(outs)}
        if len(self.known) >= 2:
            args = es.plan_remembered(outs)
            if args and es.current_mode_name(outs) != (es.remembered(outs) or {}).get('mode'):
                es.run(args)

    def on_event(self, *_a):
        try:
            data = self.proc.stdout.read()
        except Exception:
            data = b''
        if data is None:
            return
        if not data:            # xev ended: fall back to a light check
            if self.notifier is not None:
                self.notifier.setEnabled(False)
            if self.poll is None:
                self.poll = QTimer(self); self.poll.timeout.connect(self.check); self.poll.start(4000)
            return
        self.timer.start(900)

    def check(self):
        outs = es.query()
        if not outs:
            return
        ids = {o['id'] for o in es.connected(outs)}
        if self.known is None:
            self.known = ids
            return
        fix = es.fix_stale(outs)
        if fix:
            es.run(fix)
            self.changed.emit('unplugged')
            outs = es.query()
        new_ids = ids - self.known
        self.known = ids
        if not new_ids or len(ids) < 2:
            return
        new = [o for o in es.connected(outs) if o['id'] in new_ids]
        args = es.plan_remembered(outs)
        if args:
            es.run(args); self.changed.emit('remembered'); return
        pref = es.read_config()['on_connect']
        if pref in ('mirror', 'extend'):
            es.run(es.plan(outs, pref)); es.remember(outs, pref)
            self.changed.emit(pref)
        elif pref == 'ask':
            self.connected_new.emit(outs, new)

    def stop(self):
        if self.proc is not None:
            try:
                self.proc.terminate()
            except Exception:
                pass
            self.proc = None
