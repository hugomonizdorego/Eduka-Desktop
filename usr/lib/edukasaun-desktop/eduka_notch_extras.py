#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The small tools around Eduka-Notch (Edukasaun Desktop Suite 1.1.29).

The countdown before Away or the shutdown time acts, confetti, the Buddy,
Snap Zones, the teleprompter strip, receiving files from a phone, copying
text from the screen and the color picker. Each one is made when it is
used and stops with Eduka-Notch.

Without a compositor nothing here paints a see-through window: the Buddy
sits on a round badge, the strips are opaque and cut to their rounded
shape, confetti becomes a notification (no black areas).
"""
import ctypes
import ctypes.util
import hmac
import html
import ipaddress
import json
import math
import os
import random
import re
import secrets
import shutil
import socket
import subprocess
import tempfile
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PyQt5.QtCore import QObject, QPoint, QPointF, QRect, QRectF, QSize, Qt, QTimer, pyqtSignal
from PyQt5.QtGui import (QColor, QCursor, QFont, QFontMetrics, QGuiApplication, QIcon, QImage, QPainter, QPainterPath,
                         QPen, QPixmap, QPolygonF, QRegion)
from PyQt5.QtWidgets import QApplication, QMenu, QWidget

import eduka_notch_data as nd
from eduka_notch import run_detached, run_in_thread

try:
    from eduka_common import _
except Exception:                       # stand-alone tests
    def _(text):
        return text

TOOL_FLAGS = Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint | Qt.NoDropShadowWindowHint


def _see_through(notch):
    """True when a window may have see-through parts (a compositor runs)."""
    return bool(getattr(notch, 'composited', False)) and not notch.low_theme()


def _rounded_region(rect, radius):
    path = QPainterPath(); path.addRoundedRect(QRectF(rect), radius, radius)
    return QRegion(path.toFillPolygon().toPolygon())


def _x11():
    app = QGuiApplication.instance()
    return app is not None and app.platformName() == 'xcb'


# ---------------------------------------------------------------- countdown
ACTION_TEXT = {'lock': ('Locking the screen in {n} s', 'system-lock-screen'),
               'suspend': ('Going to sleep in {n} s', 'system-suspend'),
               'hibernate': ('Hibernating in {n} s', 'system-suspend-hibernate'),
               'shutdown': ('Shutting down in {n} s', 'system-shutdown')}


class Countdown(QObject):
    """A minute of warning in the notch before Away or the shutdown time
    acts. A click on it stops it; for Away, so does coming back (a key or
    the mouse)."""

    def __init__(self, notch, action, seconds=60, away=False):
        super().__init__(notch)
        self.notch = notch; self.action = action if action in ACTION_TEXT else 'lock'
        self.total = max(5, int(seconds)); self.left = self.total; self.away = away
        self.item = None; self.stopped = False
        self.timer = QTimer(self); self.timer.setInterval(1000); self.timer.timeout.connect(self._tick)
        self._show(); self.timer.start()
        if notch.cfg.get('chime'):
            notch.chime(1)

    def _title(self):
        return _(ACTION_TEXT[self.action][0]).replace('{n}', str(self.left))

    def _show(self):
        if self.item is not None and self.item in self.notch.peeks:
            self.item['title'] = self._title(); self.item['until'] = time.monotonic() + 3
            self.notch.update(); return
        if self.notch.take_notification(self._title(), _('Click here to stop it.'), ACTION_TEXT[self.action][1],
                                        on_click=self.cancel, seconds=3, force=True):
            mine = [x for x in self.notch.peeks if x.get('on_click') == self.cancel]
            self.item = mine[-1] if mine else None

    def _tick(self):
        if self.stopped:
            return
        self.left -= 1
        if self.away and self.left % 2 == 0:
            idle = nd.idle_seconds()
            if idle is not None and idle < 3:
                self.stop()
                self.notch.take_notification(_('Welcome back'), _('Nothing happens.'), 'dialog-information', seconds=3, force=True)
                return
        if self.left <= 0:
            self.stop()
            run_detached(['eduka-session-action', '--now', self.action])
            return
        self._show()

    def cancel(self):
        self.stop()
        self.notch.take_notification(_('Stopped'), _('Nothing happens.'), 'dialog-information', seconds=3, force=True)

    def stop(self):
        self.stopped = True; self.timer.stop()
        if self.item is not None and self.item in self.notch.peeks:
            self.notch.peeks.remove(self.item); self.notch.place(); self.notch.update()
        if self.notch.extras.get('countdown') is self:
            self.notch.extras.pop('countdown', None)


# ---------------------------------------------------------------- confetti
class _Confetti(QWidget):
    COLORS = ('#f5b301', '#e5484d', '#30a46c', '#8e4ec6', '#0091ff', '#ff7a1a')

    def __init__(self, notch):
        super().__init__(None, TOOL_FLAGS | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_TranslucentBackground, True); self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.notch = notch
        g = notch.screen_rect(); w = min(g.width(), notch.s(820)); h = min(g.height() - notch.s(40), notch.s(460))
        self.setGeometry(g.x() + (g.width() - w) // 2, notch.top_y() + notch.pill_height(), w, h)
        accent = QColor((notch.colors or {}).get('accent', '#3b87d4')).name()
        self.bits = [{'x': random.uniform(w * 0.38, w * 0.62), 'y': random.uniform(-6, 6),
                      'vx': random.uniform(-300, 300), 'vy': random.uniform(-160, 40), 'rot': random.uniform(0, 360),
                      'vr': random.uniform(-540, 540), 'size': random.uniform(5, 10) * notch.s(10) / 10,
                      'color': QColor(random.choice(self.COLORS + (accent,)))} for _i in range(80)]
        self.t0 = self.last = time.monotonic()
        self.timer = QTimer(self); self.timer.setInterval(16); self.timer.timeout.connect(self._step); self.timer.start()
        self.show()

    def _step(self):
        now = time.monotonic(); dt = min(0.05, now - self.last); self.last = now
        for b in self.bits:
            b['vy'] += 620 * dt; b['vx'] *= 0.985; b['x'] += b['vx'] * dt; b['y'] += b['vy'] * dt; b['rot'] += b['vr'] * dt
        if now - self.t0 > 2.6:
            self.stop(); return
        self.update()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        age = time.monotonic() - self.t0
        fade = 1.0 if age < 2.0 else max(0.0, 1 - (age - 2.0) / 0.6)
        p.setPen(Qt.NoPen)
        for b in self.bits:
            c = QColor(b['color']); c.setAlphaF(fade); p.setBrush(c)
            p.save(); p.translate(b['x'], b['y']); p.rotate(b['rot'])
            p.drawRect(QRectF(-b['size'] / 2, -b['size'] / 4, b['size'], b['size'] / 2)); p.restore()

    def stop(self):
        self.timer.stop(); self.close(); self.deleteLater()
        if self.notch.extras.get('confetti') is self:
            self.notch.extras.pop('confetti', None)


def confetti(notch):
    """Every to-do ticked: confetti (a notification without a compositor)."""
    if not _see_through(notch):
        notch.take_notification(_('All done!'), _('Every to-do is ticked.'), 'emblem-default', seconds=4, force=True)
        return
    old = notch.extras.pop('confetti', None)
    if old is not None:
        old.stop()
    notch.extras['confetti'] = _Confetti(notch)


# ---------------------------------------------------------------- Buddy
BUDDY_BODY = {'orange': '#f0953a', 'grey': '#9aa4ae', 'black': '#2a2c31', 'white': '#f4f3ef', 'brown': '#8d5b3e'}
BUDDY_SIZE = {'small': 56, 'normal': 72, 'large': 96}


class Buddy(QWidget):
    """A small cat, dog or owl near the notch: its eyes follow the pointer,
    it bobs to the music, it dozes when the computer is left alone and it
    can be dragged anywhere (the place is remembered)."""

    def __init__(self, notch):
        super().__init__(None, TOOL_FLAGS)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True); self.setAttribute(Qt.WA_X11NetWmWindowTypeUtility, True)
        self.setWindowTitle('Eduka-Notch Buddy'); self.setCursor(Qt.OpenHandCursor)
        self.notch = notch
        self.look = QPointF(0, 0); self.last_cursor = QPoint(-1, -1)
        self.asleep = False; self.happy_until = 0.0; self.blink_at = time.monotonic() + 3; self.blink_until = 0.0
        self.drag_from = None; self.dragged = False; self.t0 = time.monotonic()
        self.clear = _see_through(notch)
        self.setAttribute(Qt.WA_TranslucentBackground, self.clear)
        self.timer = QTimer(self); self.timer.setInterval(100); self.timer.timeout.connect(self._tick)
        self.sleep_timer = QTimer(self); self.sleep_timer.setInterval(5000); self.sleep_timer.timeout.connect(self._check_sleep)
        self.apply_config()

    # -- settings and place
    def cfg(self):
        return self.notch.cfg

    def apply_config(self):
        side = BUDDY_SIZE.get(self.cfg().get('buddy_size'), 72)
        self.setFixedSize(side, side)
        if self.clear:
            self.clearMask()
        else:
            self.setMask(QRegion(self.rect(), QRegion.Ellipse))
        self.move(self.home())
        self.timer.start(); self.sleep_timer.start()
        self._visibility(); self.update()

    def needs_new(self):
        """The compositor started or stopped: a new window is needed."""
        return self.clear != _see_through(self.notch)

    def default_place(self):
        """Right of the closed pill, at the top: over the middle of a title
        bar like the notch itself, never over the buttons of a window."""
        g = self.notch.screen_rect()
        x = g.x() + g.width() // 2 + self.notch.s(222)       # beyond the widest closed pill and its song line
        return QPoint(min(x, g.right() - self.width() - 8), self.notch.top_y() + self.notch.s(2))

    def home(self):
        pos = nd.load('buddy', {}).get('pos')
        if isinstance(pos, list) and len(pos) == 2 and all(isinstance(v, int) for v in pos):
            p = QPoint(*pos)
            for scr in QGuiApplication.screens():
                if scr.geometry().adjusted(0, 0, -self.width() // 2, -self.height() // 2).contains(p):
                    return p
        return self.default_place()

    def _visibility(self):
        # It steps aside while the open notch (or a notification) covers it.
        want = bool(self.notch.cfg.get('enabled')) and not self.notch.covered and \
            not self.notch.geometry().intersects(self.geometry().adjusted(-4, -4, 4, 4))
        if want and not self.isVisible():
            self.show(); self.raise_()
        elif not want and self.isVisible():
            self.hide()

    # -- life
    def _check_sleep(self):
        idle = nd.idle_seconds()
        asleep = idle is not None and idle >= self.cfg().get('buddy_sleep', 2) * 60
        if asleep != self.asleep:
            self.asleep = asleep
            self.timer.setInterval(500 if asleep else 100); self.update()
        self._visibility()

    def _tick(self):
        self._visibility()
        if not self.isVisible():
            return
        now = time.monotonic(); changed = False
        if not self.asleep:
            cur = QCursor.pos()
            if cur != self.last_cursor:
                self.last_cursor = cur
                c = self.geometry().center()
                dx, dy = cur.x() - c.x(), cur.y() - c.y()
                dist = math.hypot(dx, dy) or 1.0
                pull = min(1.0, dist / 160.0)
                look = QPointF(dx / dist * pull, dy / dist * pull)
                if (look - self.look).manhattanLength() > 0.03:
                    self.look = look; changed = True
            if now >= self.blink_at:
                self.blink_until = now + 0.16; self.blink_at = now + random.uniform(2.5, 6.5); changed = True
            if self.blink_until and now > self.blink_until:
                self.blink_until = 0.0; changed = True
        if self.music() or self.asleep or now < self.happy_until + 0.3:
            changed = True
        if changed:
            self.update()

    def music(self):
        try:
            return self.notch.media.playing() is not None
        except Exception:
            return False

    # -- mouse
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.drag_from = e.globalPos() - self.frameGeometry().topLeft(); self.dragged = False
            self.setCursor(Qt.ClosedHandCursor)
        elif e.button() == Qt.RightButton:
            self._menu(e.globalPos())

    def mouseMoveEvent(self, e):
        if self.drag_from is not None and e.buttons() & Qt.LeftButton:
            target = e.globalPos() - self.drag_from
            if self.dragged or (target - self.pos()).manhattanLength() > 3:
                self.dragged = True; self.move(target)

    def mouseReleaseEvent(self, e):
        if e.button() != Qt.LeftButton:
            return
        self.setCursor(Qt.OpenHandCursor)
        if self.dragged:
            data = nd.load('buddy', {}); data['pos'] = [self.x(), self.y()]; nd.save('buddy', data)
        else:
            self.happy_until = time.monotonic() + 1.4; self.asleep = False; self.update()
        self.drag_from = None; self.dragged = False

    def mouseDoubleClickEvent(self, e):
        if e.button() == Qt.LeftButton:
            self.notch.open(focus=True)

    def _menu(self, pos):
        m = QMenu(self)
        m.addAction(QIcon.fromTheme('go-home'), _('Open Eduka-Notch'), lambda: self.notch.open(focus=True))
        m.addAction(QIcon.fromTheme('go-top'), _('Back next to the notch'), self.reset_place)
        m.addSeparator()
        m.addAction(QIcon.fromTheme('preferences-system'), _('Buddy settings…'),
                    lambda: self.notch.settings_requested.emit('notchbuddy'))
        m.addAction(QIcon.fromTheme('window-close'), _('Hide the buddy'), self.hide_for_good)
        m.exec_(pos)

    def reset_place(self):
        data = nd.load('buddy', {}); data.pop('pos', None); nd.save('buddy', data)
        self.move(self.default_place())

    def hide_for_good(self):
        try:
            from eduka_common import read_panel_config, save_panel_config
            n = dict(read_panel_config().get('notch') or {}); n['buddy'] = False
            save_panel_config({'notch': n})
        except Exception:
            pass
        self.stop()

    def stop(self):
        self.timer.stop(); self.sleep_timer.stop(); self.hide(); self.deleteLater()
        if self.notch.extras.get('buddy') is self:
            self.notch.extras.pop('buddy', None)

    # -- painting
    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect())
        if not self.clear:
            brush = self.notch.palette_colors()[0]
            p.setPen(Qt.NoPen); p.setBrush(brush); p.drawEllipse(r)
        now = time.monotonic()
        bob = math.sin((now - self.t0) * 2 * math.pi * 1.6) * r.height() * 0.035 if self.music() and not self.asleep else 0.0
        if now < self.happy_until:
            bob -= math.sin(min(1.0, (self.happy_until - now) / 1.4) * math.pi) * r.height() * 0.06
        p.translate(0, bob)
        paint_buddy(p, r, self.cfg().get('buddy_kind', 'cat'), self.cfg().get('buddy_color', 'orange'), self.look,
                    asleep=self.asleep, blink=bool(self.blink_until), happy=now < self.happy_until, t=now - self.t0)
        if self.music() and not self.asleep:
            self._float_text(p, r, '♪', (now - self.t0) % 1.8 / 1.8)
        elif self.asleep:
            self._float_text(p, r, 'z', (now - self.t0) % 2.4 / 2.4)
        elif now < self.happy_until:
            self._float_text(p, r, '♥', 1 - (self.happy_until - now) / 1.4, QColor('#e5484d'))

    def _float_text(self, p, r, text, phase, color=None):
        f = QFont(self.font()); f.setPixelSize(max(9, int(r.height() * (0.16 + 0.06 * phase)))); f.setBold(True)
        p.setFont(f)
        c = QColor(color or self.notch.palette_colors()[1]); c.setAlphaF(max(0.0, 1 - phase))
        p.setPen(c)
        p.drawText(QPointF(r.width() * (0.74 + 0.06 * phase), r.height() * (0.30 - 0.22 * phase)), text)


def _poly(*pts):
    return QPolygonF([QPointF(x, y) for x, y in pts])


def paint_buddy(p, r, kind, color, look, asleep=False, blink=False, happy=False, t=0.0):
    """Draw the Buddy in the square r; look is where its eyes turn (-1…1)."""
    u = r.width() / 100.0
    cx, cy = r.center().x(), r.center().y() + 4 * u
    body = QColor(BUDDY_BODY.get(color, '#f0953a'))
    edge = QColor(255, 255, 255, 120) if body.lightness() < 70 else body.darker(165)
    pen = QPen(edge, max(1.0, 1.6 * u)); pen.setJoinStyle(Qt.RoundJoin)
    light = body.lighter(125) if body.lightness() < 200 else QColor('#ffffff')
    dark = QColor('#1d1d22') if body.lightness() > 60 else QColor('#f2f2f2')
    closed = asleep or blink

    def eye(x, y, rx, ry, pupil=0.45, white=QColor('#ffffff')):
        if happy:
            p.setPen(QPen(dark, 2.2 * u, cap=Qt.RoundCap)); p.setBrush(Qt.NoBrush)
            path = QPainterPath(QPointF(x - rx, y + ry * 0.2)); path.quadTo(QPointF(x, y - ry * 1.1), QPointF(x + rx, y + ry * 0.2))
            p.drawPath(path); return
        if closed:
            p.setPen(QPen(dark, 2.0 * u, cap=Qt.RoundCap)); p.setBrush(Qt.NoBrush)
            path = QPainterPath(QPointF(x - rx, y)); path.quadTo(QPointF(x, y + ry * 0.8), QPointF(x + rx, y))
            p.drawPath(path); return
        p.setPen(Qt.NoPen); p.setBrush(white); p.drawEllipse(QPointF(x, y), rx, ry)
        px, py = x + look.x() * rx * 0.45, y + look.y() * ry * 0.4
        p.setBrush(QColor('#18181c')); p.drawEllipse(QPointF(px, py), rx * pupil, ry * (pupil + 0.18))
        p.setBrush(QColor(255, 255, 255, 230)); p.drawEllipse(QPointF(px - rx * 0.18, py - ry * 0.25), rx * 0.16, rx * 0.16)

    def paws(color_):
        p.setPen(pen); p.setBrush(color_)
        for side in (-1, 1):
            p.drawEllipse(QPointF(cx + side * 15 * u, cy + 33 * u), 9 * u, 6 * u)

    if kind == 'owl':
        p.setPen(pen); p.setBrush(body)
        p.drawPolygon(_poly((cx - 27 * u, cy - 22 * u), (cx - 30 * u, cy - 42 * u), (cx - 14 * u, cy - 30 * u)))
        p.drawPolygon(_poly((cx + 27 * u, cy - 22 * u), (cx + 30 * u, cy - 42 * u), (cx + 14 * u, cy - 30 * u)))
        p.drawEllipse(QPointF(cx, cy), 31 * u, 36 * u)
        p.setPen(Qt.NoPen); p.setBrush(light)
        p.drawEllipse(QPointF(cx, cy + 14 * u), 18 * u, 17 * u)
        for side in (-1, 1):
            p.drawEllipse(QPointF(cx + side * 12 * u, cy - 9 * u), 13 * u, 13 * u)
        p.setPen(QPen(body.darker(130), 1.4 * u)); p.setBrush(Qt.NoBrush)
        for row, n in ((8, 2), (15, 3), (22, 2)):
            for i in range(n):
                x = cx + (i - (n - 1) / 2) * 9 * u; y = cy + row * u
                path = QPainterPath(QPointF(x - 3 * u, y)); path.quadTo(QPointF(x, y + 3 * u), QPointF(x + 3 * u, y))
                p.drawPath(path)
        for side in (-1, 1):
            eye(cx + side * 12 * u, cy - 9 * u, 9 * u, 9 * u, pupil=0.5, white=QColor('#fff6d6'))
        p.setPen(Qt.NoPen); p.setBrush(QColor('#f2a33a'))
        p.drawPolygon(_poly((cx - 4 * u, cy - 1 * u), (cx + 4 * u, cy - 1 * u), (cx, cy + 7 * u)))
        for side in (-1, 1):
            for k in (-1, 0, 1):
                p.drawEllipse(QPointF(cx + side * 10 * u + k * 3 * u, cy + 36 * u), 1.8 * u, 2.6 * u)
        return
    if kind == 'dog':
        p.setPen(pen); p.setBrush(body.darker(135))
        for side in (-1, 1):
            p.save(); p.translate(cx + side * 30 * u, cy - 8 * u); p.rotate(side * -18)
            p.drawEllipse(QPointF(0, 6 * u), 9 * u, 19 * u); p.restore()
        p.setBrush(body); p.drawEllipse(QPointF(cx, cy - 4 * u), 31 * u, 28 * u)
        p.setPen(Qt.NoPen); p.setBrush(light); p.drawEllipse(QPointF(cx, cy + 9 * u), 15 * u, 11 * u)
        for side in (-1, 1):
            eye(cx + side * 12 * u, cy - 9 * u, 6 * u, 6.5 * u, pupil=0.62)
        p.setPen(Qt.NoPen); p.setBrush(QColor('#1d1d22')); p.drawEllipse(QPointF(cx, cy + 3 * u), 5.5 * u, 4 * u)
        p.setPen(QPen(QColor('#1d1d22'), 1.4 * u, cap=Qt.RoundCap)); p.setBrush(Qt.NoBrush)
        mouth = QPainterPath(QPointF(cx - 6 * u, cy + 10 * u)); mouth.quadTo(QPointF(cx, cy + 14 * u), QPointF(cx + 6 * u, cy + 10 * u))
        p.drawPath(mouth)
        if happy:
            p.setPen(Qt.NoPen); p.setBrush(QColor('#ef6f82')); p.drawEllipse(QPointF(cx, cy + 16 * u), 3.6 * u, 4.6 * u)
        paws(body)
        return
    # cat
    p.setPen(pen); p.setBrush(body)
    p.drawPolygon(_poly((cx - 30 * u, cy - 14 * u), (cx - 27 * u, cy - 44 * u), (cx - 6 * u, cy - 28 * u)))
    p.drawPolygon(_poly((cx + 30 * u, cy - 14 * u), (cx + 27 * u, cy - 44 * u), (cx + 6 * u, cy - 28 * u)))
    p.setPen(Qt.NoPen); p.setBrush(QColor('#f3a6b4'))
    p.drawPolygon(_poly((cx - 25 * u, cy - 20 * u), (cx - 24 * u, cy - 37 * u), (cx - 12 * u, cy - 28 * u)))
    p.drawPolygon(_poly((cx + 25 * u, cy - 20 * u), (cx + 24 * u, cy - 37 * u), (cx + 12 * u, cy - 28 * u)))
    p.setPen(pen); p.setBrush(body); p.drawEllipse(QPointF(cx, cy - 4 * u), 34 * u, 28 * u)
    for side in (-1, 1):
        eye(cx + side * 13 * u, cy - 8 * u, 7 * u, 8 * u, pupil=0.36, white=QColor('#e8f4c4'))
    p.setPen(Qt.NoPen); p.setBrush(QColor('#ee8a9c'))
    p.drawPolygon(_poly((cx - 3.5 * u, cy + 2 * u), (cx + 3.5 * u, cy + 2 * u), (cx, cy + 6 * u)))
    p.setPen(QPen(edge, 1.2 * u, cap=Qt.RoundCap)); p.setBrush(Qt.NoBrush)
    mouth = QPainterPath(QPointF(cx - 6 * u, cy + 8 * u)); mouth.quadTo(QPointF(cx - 3 * u, cy + 11 * u), QPointF(cx, cy + 7 * u))
    mouth.quadTo(QPointF(cx + 3 * u, cy + 11 * u), QPointF(cx + 6 * u, cy + 8 * u)); p.drawPath(mouth)
    for side in (-1, 1):
        for k, dy in enumerate((-2, 2, 6)):
            p.drawLine(QPointF(cx + side * 12 * u, cy + (4 + k * 1.5) * u),
                       QPointF(cx + side * 30 * u, cy + (dy + k * 0.5) * u))
    paws(body)


# ---------------------------------------------------------------- Snap Zones
class _Xcb:
    """The pointer and the window in front, read through XCB: a window that
    closed meanwhile is an empty answer here (an Xlib error would end the
    Eduka-Panel process)."""
    BUTTON1 = 0x100
    ATOM_WINDOW = 33

    def __init__(self):
        self.conn = None; self.root = 0; self.active_atom = 0
        c = ctypes
        try:
            lib = c.CDLL(ctypes.util.find_library('xcb') or 'libxcb.so.1')
            libc = c.CDLL(ctypes.util.find_library('c') or 'libc.so.6')
        except OSError:
            return
        self.lib, self.libc = lib, libc
        libc.free.argtypes = [c.c_void_p]; libc.free.restype = None

        class Cookie(c.Structure):
            _fields_ = [('sequence', c.c_uint)]

        class ScreenIter(c.Structure):
            _fields_ = [('data', c.POINTER(c.c_uint32)), ('rem', c.c_int), ('index', c.c_int)]

        class PointerReply(c.Structure):
            _fields_ = [('response_type', c.c_uint8), ('same_screen', c.c_uint8), ('sequence', c.c_uint16),
                        ('length', c.c_uint32), ('root', c.c_uint32), ('child', c.c_uint32), ('root_x', c.c_int16),
                        ('root_y', c.c_int16), ('win_x', c.c_int16), ('win_y', c.c_int16), ('mask', c.c_uint16),
                        ('pad0', c.c_uint8 * 2)]

        class TranslateReply(c.Structure):
            _fields_ = [('response_type', c.c_uint8), ('same_screen', c.c_uint8), ('sequence', c.c_uint16),
                        ('length', c.c_uint32), ('child', c.c_uint32), ('dst_x', c.c_int16), ('dst_y', c.c_int16)]

        class AtomReply(c.Structure):
            _fields_ = [('response_type', c.c_uint8), ('pad0', c.c_uint8), ('sequence', c.c_uint16),
                        ('length', c.c_uint32), ('atom', c.c_uint32)]

        class PropertyReply(c.Structure):
            _fields_ = [('response_type', c.c_uint8), ('format', c.c_uint8), ('sequence', c.c_uint16),
                        ('length', c.c_uint32), ('type', c.c_uint32), ('bytes_after', c.c_uint32),
                        ('value_len', c.c_uint32), ('pad0', c.c_uint8 * 12)]

        err = c.POINTER(c.c_void_p)
        try:
            lib.xcb_connect.restype = c.c_void_p; lib.xcb_connect.argtypes = [c.c_char_p, c.POINTER(c.c_int)]
            lib.xcb_connection_has_error.restype = c.c_int; lib.xcb_connection_has_error.argtypes = [c.c_void_p]
            lib.xcb_disconnect.restype = None; lib.xcb_disconnect.argtypes = [c.c_void_p]
            lib.xcb_get_setup.restype = c.c_void_p; lib.xcb_get_setup.argtypes = [c.c_void_p]
            lib.xcb_setup_roots_iterator.restype = ScreenIter; lib.xcb_setup_roots_iterator.argtypes = [c.c_void_p]
            lib.xcb_screen_next.restype = None; lib.xcb_screen_next.argtypes = [c.POINTER(ScreenIter)]
            lib.xcb_query_pointer.restype = Cookie; lib.xcb_query_pointer.argtypes = [c.c_void_p, c.c_uint32]
            lib.xcb_query_pointer_reply.restype = c.POINTER(PointerReply)
            lib.xcb_query_pointer_reply.argtypes = [c.c_void_p, Cookie, err]
            lib.xcb_translate_coordinates.restype = Cookie
            lib.xcb_translate_coordinates.argtypes = [c.c_void_p, c.c_uint32, c.c_uint32, c.c_int16, c.c_int16]
            lib.xcb_translate_coordinates_reply.restype = c.POINTER(TranslateReply)
            lib.xcb_translate_coordinates_reply.argtypes = [c.c_void_p, Cookie, err]
            lib.xcb_intern_atom.restype = Cookie
            lib.xcb_intern_atom.argtypes = [c.c_void_p, c.c_uint8, c.c_uint16, c.c_char_p]
            lib.xcb_intern_atom_reply.restype = c.POINTER(AtomReply)
            lib.xcb_intern_atom_reply.argtypes = [c.c_void_p, Cookie, err]
            lib.xcb_get_property.restype = Cookie
            lib.xcb_get_property.argtypes = [c.c_void_p, c.c_uint8, c.c_uint32, c.c_uint32, c.c_uint32, c.c_uint32,
                                             c.c_uint32]
            lib.xcb_get_property_reply.restype = c.POINTER(PropertyReply)
            lib.xcb_get_property_reply.argtypes = [c.c_void_p, Cookie, err]
            lib.xcb_get_property_value.restype = c.c_void_p
            lib.xcb_get_property_value.argtypes = [c.POINTER(PropertyReply)]
            lib.xcb_get_property_value_length.restype = c.c_int
            lib.xcb_get_property_value_length.argtypes = [c.POINTER(PropertyReply)]
        except AttributeError:
            return
        screen = c.c_int(0)
        conn = lib.xcb_connect(None, c.byref(screen))
        if not conn:
            return
        if lib.xcb_connection_has_error(conn):
            lib.xcb_disconnect(conn); return
        self.conn = conn
        it = lib.xcb_setup_roots_iterator(lib.xcb_get_setup(conn))
        for _i in range(max(0, screen.value)):
            lib.xcb_screen_next(c.byref(it))
        self.root = int(it.data[0]) if it.data else 0
        name = b'_NET_ACTIVE_WINDOW'
        atom = self._call(lib.xcb_intern_atom, lib.xcb_intern_atom_reply, 0, len(name), name)
        self.active_atom = atom.atom if atom is not None else 0

    @property
    def ok(self):
        return bool(self.conn and self.root and self.active_atom)

    def _free(self, pointer):
        if pointer:
            self.libc.free(ctypes.cast(pointer, ctypes.c_void_p).value)

    def _call(self, request, reply, *args):
        if not self.conn:
            return None
        e = ctypes.c_void_p()
        r = reply(self.conn, request(self.conn, *args), ctypes.byref(e))
        if e.value:
            self.libc.free(e.value)
        if not r:
            return None
        try:
            return type(r.contents).from_buffer_copy(r.contents)
        finally:
            self._free(r)

    def pointer(self):
        """(x, y, left button down) on the whole desktop, or None."""
        r = self._call(self.lib.xcb_query_pointer, self.lib.xcb_query_pointer_reply, self.root)
        return None if r is None else (r.root_x, r.root_y, bool(r.mask & self.BUTTON1))

    def active_window(self):
        if not self.conn:
            return 0
        e = ctypes.c_void_p()
        r = self.lib.xcb_get_property_reply(
            self.conn, self.lib.xcb_get_property(self.conn, 0, self.root, self.active_atom, self.ATOM_WINDOW, 0, 1),
            ctypes.byref(e))
        if e.value:
            self.libc.free(e.value)
        if not r:
            return 0
        try:
            if r.contents.format == 32 and self.lib.xcb_get_property_value_length(r) >= 4:
                return int(ctypes.cast(self.lib.xcb_get_property_value(r), ctypes.POINTER(ctypes.c_uint32))[0])
            return 0
        finally:
            self._free(r)

    def window_pos(self, wid):
        """Where the window is on the desktop (None when it is gone)."""
        if not wid:
            return None
        r = self._call(self.lib.xcb_translate_coordinates, self.lib.xcb_translate_coordinates_reply, wid, self.root, 0, 0)
        return None if r is None else (r.dst_x, r.dst_y)

    def close(self):
        if self.conn:
            self.lib.xcb_disconnect(self.conn); self.conn = None


# Zones as parts of the free area of the screen (x, y, width, height); None
# maximizes the window.
ZONE_GROUPS = (
    (('left', (0, 0, .5, 1)), ('right', (.5, 0, .5, 1))),
    (('left3', (0, 0, 1 / 3, 1)), ('center3', (1 / 3, 0, 1 / 3, 1)), ('right3', (2 / 3, 0, 1 / 3, 1))),
    (('left23', (0, 0, 2 / 3, 1)), ('right13', (2 / 3, 0, 1 / 3, 1))),
    (('tl', (0, 0, .5, .5)), ('tr', (.5, 0, .5, .5)), ('bl', (0, .5, .5, .5)), ('br', (.5, .5, .5, .5))),
    (('max', None),),
)


def tile_window(wid, frac, area):
    """Put the window on a part of the free area (or maximize it)."""
    def frame(w):
        try:
            out = subprocess.run(['xprop', '-id', str(w), '_NET_FRAME_EXTENTS'], stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, text=True, timeout=3).stdout
        except (OSError, subprocess.SubprocessError):
            return 0, 0, 0, 0
        nums = [int(n) for n in re.findall(r'\d+', out.split('=', 1)[1])] if '=' in out else []
        return tuple((nums + [0, 0, 0, 0])[:4])

    def work():
        if not shutil.which('wmctrl'):
            return
        try:
            if frac is None:
                subprocess.run(['wmctrl', '-i', '-r', str(wid), '-b', 'add,maximized_vert,maximized_horz'], timeout=5)
                return
            fx, fy, fw, fh = frac
            x = area.x() + int(round(area.width() * fx)); y = area.y() + int(round(area.height() * fy))
            w = int(round(area.width() * fw)); h = int(round(area.height() * fh))
            fl, fr, ft, fb = frame(wid)
            subprocess.run(['wmctrl', '-i', '-r', str(wid), '-b', 'remove,maximized_vert,maximized_horz'], timeout=5)
            subprocess.run(['wmctrl', '-i', '-r', str(wid), '-e',
                            f'1,{x},{y},{max(80, w - fl - fr)},{max(60, h - ft - fb)}'], timeout=5)
        except (OSError, subprocess.SubprocessError):
            pass
    threading.Thread(target=work, daemon=True).start()


class _ZonePicker(QWidget):
    """The layouts under the notch while a window is dragged to it."""

    def __init__(self, notch):
        super().__init__(None, TOOL_FLAGS | Qt.WindowTransparentForInput)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True)
        self.notch = notch; self.hot = None; self.cells = []
        s = notch.s
        self.thumb = QSize(s(92), s(58)); self.gap = s(12); self.pad = s(12); self.title_h = s(22)
        w = self.pad * 2 + len(ZONE_GROUPS) * self.thumb.width() + (len(ZONE_GROUPS) - 1) * self.gap
        h = self.pad * 2 + self.title_h + self.thumb.height()
        self.setFixedSize(w, h)
        self.clear = _see_through(notch)
        self.setAttribute(Qt.WA_TranslucentBackground, self.clear)
        if not self.clear:
            self.setMask(_rounded_region(self.rect(), s(18)))

    def place(self):
        g = self.notch.screen_rect()
        self.move(g.x() + (g.width() - self.width()) // 2, self.notch.top_y() + self.notch.pill_height() + self.notch.s(10))
        x = self.pad; self.cells = []
        for group in ZONE_GROUPS:
            box = QRectF(x, self.pad + self.title_h, self.thumb.width(), self.thumb.height())
            inner = box.adjusted(3, 3, -3, -3)
            for key, frac in group:
                fx, fy, fw, fh = frac or (0, 0, 1, 1)
                cell = QRectF(inner.x() + inner.width() * fx, inner.y() + inner.height() * fy,
                              inner.width() * fw, inner.height() * fh).adjusted(1.5, 1.5, -1.5, -1.5)
                self.cells.append((key, frac, cell))
            x += self.thumb.width() + self.gap

    def zone_at(self, gx, gy):
        local = QPointF(gx - self.x(), gy - self.y())
        for key, frac, cell in self.cells:
            if cell.adjusted(-2, -2, 2, 2).contains(local):
                return key, frac
        return None

    def hover(self, gx, gy):
        z = self.zone_at(gx, gy)
        key = z[0] if z else None
        if key != self.hot:
            self.hot = key; self.update()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        brush, text, sub, accent, line = self.notch.palette_colors()
        p.setPen(QPen(line, 1)); p.setBrush(brush)
        p.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), self.notch.s(18), self.notch.s(18))
        f = QFont(self.font()); f.setPixelSize(self.notch.s(12)); f.setBold(True); p.setFont(f); p.setPen(text)
        p.drawText(QRectF(self.pad, self.pad - 2, self.width() - 2 * self.pad, self.title_h),
                   Qt.AlignLeft | Qt.AlignVCenter, _('Drop the window on a place'))
        soft = QColor(sub); soft.setAlpha(70)
        for key, _frac, cell in self.cells:
            p.setPen(Qt.NoPen); p.setBrush(accent if key == self.hot else soft)
            p.drawRoundedRect(cell, 4, 4)


class SnapZones(QObject):
    """Drag a window to the notch: the layouts show and dropping it on one
    puts the window there (halves, thirds, quarters, full screen). Only
    the pointer is read, a few times a second; nothing runs while the
    option is off."""

    def __init__(self, notch):
        super().__init__(notch)
        self.notch = notch; self.picker = None
        self.pressed = False; self.press_at = (0, 0); self.win = 0; self.win_from = None; self.ptr_from = None
        self.moving = False
        self.x = _Xcb() if _x11() else None
        self.timer = QTimer(self); self.timer.timeout.connect(self._poll)
        if self.x is not None and self.x.ok:
            self.timer.start(120)

    def _reset(self):
        self.pressed = False; self.win = 0; self.moving = False; self.timer.setInterval(120)
        if self.picker is not None:
            self.picker.hide()

    def _poll(self):
        if self.notch.covered or not self.notch.cfg.get('enabled') or not self.notch.cfg.get('snap'):
            if self.pressed:
                self._reset()
            return
        ptr = self.x.pointer()
        if ptr is None:
            return
        x, y, down = ptr
        if down and not self.pressed:
            self.pressed = True; self.press_at = (x, y); self.win = 0; self.moving = False; self.timer.setInterval(40)
        elif down:
            if not self.moving:
                self._check_moving(x, y)
            if self.moving:
                self._drag(x, y)
        elif self.pressed:
            self._release(x, y)

    def _check_moving(self, x, y):
        if self.win == 0:
            if abs(x - self.press_at[0]) + abs(y - self.press_at[1]) < 6:
                return
            self.win = self.x.active_window() or -1
            self.win_from = self.x.window_pos(self.win) if self.win > 0 else None
            self.ptr_from = (x, y)
            if self.win_from is None:
                self.win = -1
            return
        if self.win < 0:
            return
        dx, dy = x - self.ptr_from[0], y - self.ptr_from[1]
        if abs(dx) + abs(dy) < 8:
            return
        pos = self.x.window_pos(self.win)
        if pos is None:
            self.win = -1; return
        wx, wy = pos[0] - self.win_from[0], pos[1] - self.win_from[1]
        if abs(wx - dx) <= 24 and abs(wy - dy) <= 24 and abs(wx) + abs(wy) >= 6:
            self.moving = True
        elif abs(dx) + abs(dy) > 60:
            self.win = -1                     # the pointer moves, the window does not

    def _drag(self, x, y):
        n = self.notch
        if self.picker is not None and self.picker.clear != _see_through(n) and not self.picker.isVisible():
            self.picker.close(); self.picker.deleteLater(); self.picker = None
        if self.picker is None:
            self.picker = _ZonePicker(n)
        if not self.picker.isVisible():
            g = n.screen_rect()
            near = y <= n.top_y() + n.pill_height() + n.s(26) and abs(x - (g.x() + g.width() // 2)) <= self.picker.width() // 2 + n.s(40)
            if near:
                if n.is_open and not n.pinned:
                    n.close_notch(animate=False)
                self.picker.place(); self.picker.hot = None; self.picker.show(); self.picker.raise_()
            return
        area = self.picker.geometry().adjusted(-n.s(60), -n.s(90), n.s(60), n.s(70))
        if not area.contains(x, y):
            self.picker.hide(); return
        self.picker.hover(x, y)

    def _release(self, x, y):
        zone = None
        if self.picker is not None and self.picker.isVisible() and self.moving:
            zone = self.picker.zone_at(x, y)
        wid = self.win
        self._reset()
        if zone and wid > 0:
            scr = QGuiApplication.screenAt(QPoint(x, y)) or QGuiApplication.primaryScreen()
            area = scr.availableGeometry()
            QTimer.singleShot(90, lambda: tile_window(wid, zone[1], area))

    def stop(self):
        self.timer.stop()
        if self.picker is not None:
            self.picker.close(); self.picker.deleteLater(); self.picker = None
        if self.x is not None:
            self.x.close()
        if self.notch.extras.get('snap') is self:
            self.notch.extras.pop('snap', None)


# ---------------------------------------------------------------- teleprompter
class Prompter(QWidget):
    """The text of the Teleprompter module scrolls slowly in a strip under
    the notch, near the camera. A click pauses it, the wheel scrolls it."""

    def __init__(self, notch, text, speed=4, size=26):
        super().__init__(None, TOOL_FLAGS)
        self.setAttribute(Qt.WA_ShowWithoutActivating, True); self.setAttribute(Qt.WA_X11NetWmWindowTypeUtility, True)
        self.setWindowTitle('Eduka-Notch Teleprompter'); self.setCursor(Qt.PointingHandCursor)
        self.notch = notch; self.text = str(text); self.speed = max(1, min(10, int(speed)))
        self.running = True; self.offset = 0.0; self.last = time.monotonic()
        self.font_ = QFont(self.font()); self.font_.setPixelSize(max(12, int(size))); self.font_.setBold(True)
        fm = QFontMetrics(self.font_)
        self.line_h = fm.lineSpacing() + 4
        self.pad = notch.s(14)
        g = notch.screen_rect()
        w = min(g.width() - notch.s(40), notch.s(760))
        self.rows = 2 if size >= 44 else 3
        h = self.pad * 2 + self.line_h * self.rows + notch.s(6)
        y = notch.top_y() + notch.pill_height() + notch.s(30)
        self.setGeometry(g.x() + (g.width() - w) // 2, y, w, h)
        # With three rows the text starts on the middle one: the reading line.
        self.lines = ([''] if self.rows == 3 else []) + self._wrap(w - self.pad * 2 - notch.s(30), fm)
        clear = _see_through(notch)
        self.setAttribute(Qt.WA_TranslucentBackground, clear)
        if not clear:
            self.setMask(_rounded_region(self.rect(), notch.s(18)))
        self.timer = QTimer(self); self.timer.setInterval(33); self.timer.timeout.connect(self._step)
        self.timer.start(); self.show(); self.raise_()

    def _wrap(self, width, fm):
        lines = []
        for para in self.text.splitlines():
            words = para.split()
            if not words:
                lines.append(''); continue
            cur = ''
            for word in words:
                trial = (cur + ' ' + word).strip()
                if fm.horizontalAdvance(trial) <= width or not cur:
                    cur = trial
                else:
                    lines.append(cur); cur = word
            lines.append(cur)
        return lines or ['']

    def end(self):
        """The last line stops on the reading line."""
        return max(0.0, (len(self.lines) - (2 if self.rows == 3 else 1)) * self.line_h)

    def _step(self):
        now = time.monotonic(); dt = min(0.1, now - self.last); self.last = now
        if not self.running:
            return
        self.offset += self.speed * 0.1 * self.line_h * dt
        if self.offset >= self.end():
            self.offset = self.end(); self.running = False
        self.update()

    def set_speed(self, value):
        self.speed = max(1, min(10, int(value))); self.update()

    def toggle(self):
        if not self.running and self.offset >= self.end():
            self.offset = 0.0
        self.running = not self.running; self.last = time.monotonic(); self.update()

    def back(self):
        self.offset = max(0.0, self.offset - self.line_h); self.update()

    def stop(self):
        self.timer.stop(); self.close(); self.deleteLater()
        if self.notch.extras.get('prompter') is self:
            self.notch.extras.pop('prompter', None)

    def close_rect(self):
        s = self.notch.s(22)
        return QRect(self.width() - s - self.notch.s(8), self.notch.s(8), s, s)

    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            if self.close_rect().contains(e.pos()):
                self.stop()
            else:
                self.toggle()
        elif e.button() == Qt.RightButton:
            m = QMenu(self)
            m.addAction(_('Go on') if not self.running else _('Pause'), self.toggle)
            m.addAction(_('Faster'), lambda: self.set_speed(self.speed + 1))
            m.addAction(_('Slower'), lambda: self.set_speed(self.speed - 1))
            m.addAction(_('One line back'), self.back)
            m.addAction(_('From the start'), lambda: (setattr(self, 'offset', 0.0), self.update()))
            m.addSeparator(); m.addAction(QIcon.fromTheme('media-playback-stop'), _('Stop'), self.stop)
            m.exec_(e.globalPos())

    def wheelEvent(self, e):
        self.offset = max(0.0, min(self.end(), self.offset - e.angleDelta().y() / 120 * self.line_h / 2)); self.update()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
        brush, text, sub, accent, line = self.notch.palette_colors()
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        p.setPen(QPen(line, 1)); p.setBrush(brush); p.drawRoundedRect(r, self.notch.s(18), self.notch.s(18))
        inner = QRectF(self.pad, self.pad, self.width() - self.pad * 2 - self.notch.s(26), self.height() - self.pad * 2)
        p.save(); p.setClipRect(inner); p.setFont(self.font_)
        first = int(self.offset // self.line_h)
        y0 = inner.top() - (self.offset - first * self.line_h)
        focus = inner.top() + self.line_h * (1.5 if self.rows == 3 else 0.5)
        for i in range(first, min(len(self.lines), first + int(inner.height() // self.line_h) + 2)):
            y = y0 + (i - first) * self.line_h
            current = y <= focus < y + self.line_h
            c = QColor(text if current else sub)
            if not current:
                c.setAlpha(170)
            p.setPen(c)
            p.drawText(QRectF(inner.left(), y, inner.width(), self.line_h), Qt.AlignLeft | Qt.AlignVCenter, self.lines[i])
        p.restore()
        bar = QRectF(self.pad, self.height() - self.notch.s(6), self.width() - self.pad * 2, self.notch.s(3))
        soft = QColor(sub); soft.setAlpha(60)
        p.setPen(Qt.NoPen); p.setBrush(soft); p.drawRoundedRect(bar, 1.5, 1.5)
        frac = self.offset / self.end() if self.end() else 1.0
        p.setBrush(accent); p.drawRoundedRect(QRectF(bar.x(), bar.y(), bar.width() * frac, bar.height()), 1.5, 1.5)
        cr = QRectF(self.close_rect())
        p.setPen(QPen(sub, max(1.5, self.notch.s(2)), cap=Qt.RoundCap))
        m = cr.width() * 0.3
        p.drawLine(QPointF(cr.left() + m, cr.top() + m), QPointF(cr.right() - m, cr.bottom() - m))
        p.drawLine(QPointF(cr.right() - m, cr.top() + m), QPointF(cr.left() + m, cr.bottom() - m))
        if not self.running:
            pr = QRectF(cr.left(), cr.bottom() + self.notch.s(8), cr.width(), cr.height())
            p.setPen(Qt.NoPen); p.setBrush(accent)
            if self.offset >= self.end():
                p.drawEllipse(pr.center(), pr.width() * 0.18, pr.width() * 0.18)
            else:
                bw = pr.width() * 0.16
                p.drawRoundedRect(QRectF(pr.center().x() - bw * 1.6, pr.top() + pr.height() * 0.22, bw, pr.height() * 0.56), 1, 1)
                p.drawRoundedRect(QRectF(pr.center().x() + bw * 0.6, pr.top() + pr.height() * 0.22, bw, pr.height() * 0.56), 1, 1)


# ---------------------------------------------------------------- files from a phone
MAX_FILE = 4 * 1024 ** 3                   # 4 GB per file
MAX_TEXT = 64 * 1024
IDLE_STOP = 15 * 60
DISK_MARGIN = 300 * 1024 ** 2


def lan_address():
    """This computer's address in the school network (private addresses
    only), or ''."""
    found = []
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(('10.255.255.255', 9)); found.append(s.getsockname()[0])     # no packet is sent
        finally:
            s.close()
    except OSError:
        pass
    if shutil.which('hostname'):
        try:
            found += subprocess.run(['hostname', '-I'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                    timeout=3).stdout.split()
        except (OSError, subprocess.SubprocessError):
            pass
    for a in found:
        try:
            ip = ipaddress.ip_address(a)
        except ValueError:
            continue
        if ip.version == 4 and ip.is_private and not ip.is_loopback and not str(ip).startswith('172.17.'):
            return str(ip)
    return ''


def safe_name(name):
    name = os.path.basename(str(name).replace('\\', '/'))
    name = ''.join(ch for ch in name if ch.isprintable() and ch not in '/\\:*?"<>|')
    name = name.strip().lstrip('.').strip() or 'file'
    stem, ext = os.path.splitext(name)
    return (stem[:100] or 'file') + ext[:12]


def _open_new(folder, name):
    """A new file in the folder (never an existing one, never a link)."""
    stem, ext = os.path.splitext(safe_name(name))
    for i in range(1, 1000):
        path = folder/(stem + (f' ({i})' if i > 1 else '') + ext)
        try:
            return path, open(path, 'xb')
        except FileExistsError:
            continue
    raise OSError('no free name')


PAGE = """<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Eduka-Notch</title><style>
body{{font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;margin:0;background:#eef3f8;color:#14202b}}
main{{max-width:520px;margin:0 auto;padding:20px}}h1{{font-size:22px;margin:8px 0}}p{{color:#46525e}}
.card{{background:#fff;border-radius:16px;padding:16px;margin:14px 0;box-shadow:0 1px 3px rgba(0,0,0,.08)}}
button,.pick{{display:block;width:100%;box-sizing:border-box;padding:14px;border:0;border-radius:12px;
background:#3b87d4;color:#fff;font-size:16px;font-weight:700;text-align:center;cursor:pointer}}
textarea{{width:100%;box-sizing:border-box;min-height:96px;border-radius:12px;border:1px solid #c9d4df;padding:10px;
font-size:15px;margin-bottom:10px}}progress{{width:100%;margin-top:10px}}ul{{padding-left:20px}}li{{margin:4px 0}}
</style></head><body><main><h1>{title}</h1><p>{intro}</p>
<div class="card"><label class="pick">{choose}<input id="f" type="file" multiple hidden></label>
<progress id="p" value="0" max="1" hidden></progress><ul id="done"></ul></div>
<div class="card"><textarea id="t" placeholder="{placeholder}"></textarea><button id="s">{send}</button></div>
</main><script>
const base=location.pathname.replace(/\\/?$/,'/'),f=document.getElementById('f'),p=document.getElementById('p'),
done=document.getElementById('done'),T={texts};
function note(ok,t){{const li=document.createElement('li');li.textContent=(ok?'\\u2713 ':'\\u2717 ')+t;done.prepend(li);}}
function send(file){{return new Promise(ok=>{{const x=new XMLHttpRequest();x.open('POST',base+'file');
x.setRequestHeader('X-File-Name',encodeURIComponent(file.name));
x.upload.onprogress=e=>{{if(e.lengthComputable)p.value=e.loaded/e.total;}};
x.onload=()=>{{note(x.status==200,file.name);ok();}};x.onerror=()=>{{note(false,file.name+' ('+T.failed+')');ok();}};
x.send(file);}});}}
f.onchange=async()=>{{p.hidden=false;for(const file of f.files){{p.value=0;await send(file);}}p.hidden=true;f.value='';}};
document.getElementById('s').onclick=()=>{{const t=document.getElementById('t');if(!t.value)return;
fetch(base+'text',{{method:'POST',body:t.value}}).then(r=>{{note(r.ok,T.sent);if(r.ok)t.value='';}})
.catch(()=>note(false,T.failed));}};
</script></body></html>"""


class _Handler(BaseHTTPRequestHandler):
    server_version = 'Eduka-Notch'
    sys_version = ''
    timeout = 60

    def log_message(self, *_a):
        pass

    def _reply(self, code, body=b'', kind='text/plain; charset=utf-8'):
        self.send_response(code)
        self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store'); self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('X-Content-Type-Options', 'nosniff'); self.send_header('X-Frame-Options', 'DENY')
        self.end_headers()
        if body and self.command != 'HEAD':
            self.wfile.write(body)

    def _route(self):
        """The part after the secret token, or None (wrong token, client
        outside the school network)."""
        try:
            if not ipaddress.ip_address(self.client_address[0]).is_private:
                return None
        except ValueError:
            return None
        parts = urllib.parse.urlsplit(self.path).path.split('/')
        if len(parts) < 2 or not hmac.compare_digest(parts[1].encode(), self.server.token.encode()):
            return None
        self.server.owner.touch()
        return '/'.join(parts[2:])

    def do_GET(self):
        route = self._route()
        if route is None or route != '':
            return self._reply(404)
        self._reply(200, self.server.page, 'text/html; charset=utf-8')

    def do_POST(self):
        route = self._route()
        if route is None or route not in ('file', 'text'):
            return self._reply(404)
        if self.headers.get('Transfer-Encoding'):
            return self._reply(411)
        try:
            length = int(self.headers.get('Content-Length', '-1'))
        except ValueError:
            length = -1
        if length < 0:
            return self._reply(411)
        owner = self.server.owner
        if route == 'text':
            if length > MAX_TEXT:
                return self._reply(413)
            text = self.rfile.read(length).decode('utf-8', 'replace')
            owner.got.emit([], text[:MAX_TEXT])
            return self._reply(200, b'ok')
        if length > MAX_FILE:
            return self._reply(413)
        folder = owner.folder
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if shutil.disk_usage(folder).free < length + DISK_MARGIN:
                return self._reply(507)
            path, f = _open_new(folder, urllib.parse.unquote(self.headers.get('X-File-Name', 'file')))
        except OSError:
            return self._reply(500)
        left = length
        try:
            with f:
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk); left -= len(chunk); owner.touch()
        except OSError:
            left = left or 1
        if left:
            try:
                path.unlink()
            except OSError:
                pass
            return self._reply(400)
        owner.got.emit([str(path)], '')
        self._reply(200, b'ok')


class PhoneServer(QObject):
    """"Send files from a phone": a small web page in the school network.
    The address holds a secret word, only private network addresses are
    answered, files never replace a file and it stops by itself after 15
    minutes without use."""
    got = pyqtSignal(list, str)

    def __init__(self, notch, folder, callback):
        super().__init__(notch)
        self.notch = notch; self.folder = Path(folder).expanduser(); self.url = ''
        self.httpd = None; self.thread = None; self.last = time.monotonic(); self._qr = (None, None)
        self.got.connect(callback)
        self.idle = QTimer(self); self.idle.setInterval(30000); self.idle.timeout.connect(self._check_idle)

    def touch(self):
        self.last = time.monotonic()

    def running(self):
        return self.httpd is not None

    def _page(self):
        lang = 'en'
        try:
            from eduka_common import ui_language
            lang = ui_language()
        except Exception:
            pass
        e = html.escape
        texts = json.dumps({'sent': _('Text sent'), 'failed': _('not sent')}).replace('<', '\\u003c')
        return PAGE.format(lang=e(lang), title=e(_('Send to this computer')),
                           intro=e(_('The files go to the computer at once; the text is copied there.')),
                           choose=e(_('Choose photos, videos or files')), placeholder=e(_('Text to copy on the computer')),
                           send=e(_('Send the text')), texts=texts).encode('utf-8')

    def start(self):
        addr = lan_address()
        if not addr:
            return False
        try:
            self.httpd = ThreadingHTTPServer((addr, 0), _Handler)
        except OSError:
            self.httpd = None; return False
        self.httpd.daemon_threads = True
        self.httpd.owner = self; self.httpd.token = secrets.token_urlsafe(9); self.httpd.page = self._page()
        self.url = f'http://{addr}:{self.httpd.server_address[1]}/{self.httpd.token}/'
        self.thread = threading.Thread(target=self.httpd.serve_forever, kwargs={'poll_interval': 0.5}, daemon=True)
        self.thread.start(); self.touch(); self.idle.start()
        return True

    def _check_idle(self):
        if self.running() and time.monotonic() - self.last > IDLE_STOP:
            self.stop()
            self.notch.take_notification(_('Phone transfer stopped'), _('15 minutes without use.'), 'phone', force=True)
            page = self.notch.pages.get('phone')
            if page is not None:
                page.refresh()

    def stop(self):
        self.idle.stop()
        httpd, self.httpd = self.httpd, None
        if httpd is not None:
            threading.Thread(target=lambda: (httpd.shutdown(), httpd.server_close()), daemon=True).start()
        if self.notch.extras.get('phone') is self:
            self.notch.extras.pop('phone', None)

    def qr_pixmap(self, size):
        if self._qr[0] == (self.url, size) and self._qr[1] is not None:
            return self._qr[1]
        pm = _qr_pixmap(self.url, size)
        if pm is None:
            pm = QIcon.fromTheme('phone', QIcon.fromTheme('network-wireless')).pixmap(QSize(size // 2, size // 2))
        self._qr = ((self.url, size), pm)
        return pm


def _qr_pixmap(text, size):
    """A QR code (python3-qrcode or qrencode), or None."""
    try:
        import qrcode
        q = qrcode.QRCode(border=2); q.add_data(text); q.make(fit=True)
        matrix = q.get_matrix()
        n = len(matrix); cell = max(1, size // n)
        img = QImage(n * cell, n * cell, QImage.Format_RGB32); img.fill(QColor('#ffffff'))
        p = QPainter(img); p.setPen(Qt.NoPen); p.setBrush(QColor('#000000'))
        for y, row in enumerate(matrix):
            for x, on in enumerate(row):
                if on:
                    p.drawRect(x * cell, y * cell, cell, cell)
        p.end()
        return QPixmap.fromImage(img)
    except Exception:
        pass
    if shutil.which('qrencode'):
        try:
            out = subprocess.run(['qrencode', '-o', '-', '-t', 'PNG', '-s', '6', '-m', '2', text], stdout=subprocess.PIPE,
                                 stderr=subprocess.DEVNULL, timeout=5).stdout
            pm = QPixmap()
            if out and pm.loadFromData(out, 'PNG'):
                return pm.scaled(size, size, Qt.KeepAspectRatio, Qt.FastTransformation)
        except (OSError, subprocess.SubprocessError):
            pass
    return None


# ---------------------------------------------------------------- the screen: text and colors
class _ScreenOverlay(QWidget):
    """A still picture of the screen to draw a box on (text) or to click
    a color on. Esc or a right click cancels."""

    def __init__(self, notch, mode, done):
        super().__init__(None, Qt.Window | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_DeleteOnClose, True); self.setWindowTitle('Eduka-Notch')
        self.notch = notch; self.mode = mode; self.done = done
        scr = QGuiApplication.screenAt(QCursor.pos()) or QGuiApplication.primaryScreen()
        g = scr.geometry()
        self.shot = scr.grabWindow(0, g.x(), g.y(), g.width(), g.height())
        self.image = self.shot.toImage() if mode == 'color' else None
        self.dpr = self.shot.devicePixelRatio() or 1.0
        self.start = self.end = None; self.cursor_at = self.mapFromGlobal(QCursor.pos())
        self.setGeometry(g); self.setMouseTracking(True)
        self.setCursor(Qt.CrossCursor)
        self.safety = QTimer(self); self.safety.setSingleShot(True); self.safety.timeout.connect(self.cancel)
        self.safety.start(90000)
        self.show(); self.raise_(); self.activateWindow(); self.setFocus()
        self.grabKeyboard()

    def closeEvent(self, e):
        self.releaseKeyboard(); self.safety.stop()
        if self.notch.extras.get('overlay') is self:
            self.notch.extras.pop('overlay', None)
        super().closeEvent(e)

    def cancel(self):
        self.close()

    def stop(self):
        self.close()

    def keyPressEvent(self, e):
        if e.key() == Qt.Key_Escape:
            self.cancel()

    def selection(self):
        if self.start is None or self.end is None:
            return QRect()
        return QRect(self.start, self.end).normalized()

    def mousePressEvent(self, e):
        if e.button() == Qt.RightButton:
            self.cancel(); return
        if e.button() != Qt.LeftButton:
            return
        if self.mode == 'color':
            self.pick(e.pos()); return
        self.start = self.end = e.pos(); self.update()

    def mouseMoveEvent(self, e):
        self.cursor_at = e.pos()
        if self.mode == 'text' and self.start is not None:
            self.end = e.pos()
        self.update()

    def mouseReleaseEvent(self, e):
        if self.mode != 'text' or e.button() != Qt.LeftButton or self.start is None:
            return
        self.end = e.pos(); sel = self.selection()
        if sel.width() < 8 or sel.height() < 8:
            self.start = self.end = None; self.update(); return
        crop = self.shot.copy(QRect(int(sel.x() * self.dpr), int(sel.y() * self.dpr),
                                    int(sel.width() * self.dpr), int(sel.height() * self.dpr)))
        notch, done = self.notch, self.done
        self.close()
        _read_text(notch, crop.toImage(), done)

    def pick(self, pos):
        c = self.image.pixelColor(int(pos.x() * self.dpr), int(pos.y() * self.dpr)) if self.image is not None else QColor()
        notch, done = self.notch, self.done
        self.close()
        if not c.isValid():
            return
        code = c.name()
        QApplication.clipboard().setText(code)
        swatch = QPixmap(notch.s(30), notch.s(30)); swatch.fill(Qt.transparent)
        p = QPainter(swatch); p.setRenderHint(QPainter.Antialiasing); p.setPen(QPen(QColor(0, 0, 0, 60), 1)); p.setBrush(c)
        p.drawRoundedRect(QRectF(swatch.rect()).adjusted(1, 1, -1, -1), 7, 7); p.end()
        notch.take_notification(_('Color copied') + ': ' + code, f'rgb({c.red()}, {c.green()}, {c.blue()})', swatch, force=True)
        if done is not None:
            done(code)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.drawPixmap(self.rect(), self.shot)
        accent = QColor((self.notch.colors or {}).get('accent', '#3b87d4'))
        if self.mode == 'text':
            p.fillRect(self.rect(), QColor(0, 0, 0, 110))
            sel = self.selection()
            if not sel.isEmpty():
                src = QRect(int(sel.x() * self.dpr), int(sel.y() * self.dpr), int(sel.width() * self.dpr),
                            int(sel.height() * self.dpr))
                p.drawPixmap(sel, self.shot, src)
                p.setPen(QPen(accent, 2)); p.setBrush(Qt.NoBrush); p.drawRect(sel)
            self._hint(p, _('Draw a box over the text · Esc cancels'))
            return
        self._hint(p, _('Click a color · Esc cancels'))
        if self.image is None:
            return
        pos = self.cursor_at; zoom = 9; half = 7
        size = (half * 2 + 1) * zoom
        box = QRect(pos.x() + 18, pos.y() + 18, size, size)
        if box.right() > self.width() - 4:
            box.moveRight(pos.x() - 18)
        if box.bottom() > self.height() - 40:
            box.moveBottom(pos.y() - 18)
        src = QRect(int((pos.x() - half) * self.dpr), int((pos.y() - half) * self.dpr), int((half * 2 + 1) * self.dpr),
                    int((half * 2 + 1) * self.dpr))
        p.setRenderHint(QPainter.Antialiasing)
        clip = QPainterPath(); clip.addEllipse(QRectF(box))
        p.save(); p.setClipPath(clip); p.drawPixmap(box, self.shot, src); p.restore()
        p.setPen(QPen(QColor('#ffffff'), 3)); p.setBrush(Qt.NoBrush); p.drawEllipse(QRectF(box))
        p.setPen(QPen(QColor('#000000'), 1)); p.drawRect(QRectF(box.center().x() - zoom / 2, box.center().y() - zoom / 2, zoom, zoom))
        c = self.image.pixelColor(max(0, min(self.image.width() - 1, int(pos.x() * self.dpr))),
                                  max(0, min(self.image.height() - 1, int(pos.y() * self.dpr))))
        label = QRectF(box.left(), box.bottom() + 6, box.width(), 24)
        p.setPen(Qt.NoPen); p.setBrush(QColor(20, 24, 30, 220)); p.drawRoundedRect(label, 8, 8)
        p.setBrush(c); p.drawRoundedRect(QRectF(label.left() + 5, label.top() + 5, 14, 14), 4, 4)
        f = QFont(self.font()); f.setBold(True); f.setPixelSize(12); p.setFont(f); p.setPen(QColor('#ffffff'))
        p.drawText(label.adjusted(24, 0, -4, 0), Qt.AlignVCenter | Qt.AlignLeft, c.name())

    def _hint(self, p, text):
        f = QFont(self.font()); f.setPixelSize(15); f.setBold(True); p.setFont(f)
        fm = QFontMetrics(f); w = fm.horizontalAdvance(text) + 36
        r = QRectF((self.width() - w) / 2, 24, w, 38)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen); p.setBrush(QColor(20, 24, 30, 225)); p.drawRoundedRect(r, 19, 19)
        p.setPen(QColor('#ffffff')); p.drawText(r, Qt.AlignCenter, text)


def tesseract_languages():
    """The OCR languages to use: English, Portuguese and Indonesian when
    installed (Tetun has none; it reads well with them)."""
    try:
        out = subprocess.run(['tesseract', '--list-langs'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                             timeout=10).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    have = set(out.split())
    return [lang for lang in ('eng', 'por', 'ind') if lang in have]


def ocr_image(image):
    """Text of a QImage (tesseract), '' when none."""
    if not shutil.which('tesseract'):
        return ''
    if image.height() < 320:
        image = image.scaled(image.width() * 2, image.height() * 2, Qt.KeepAspectRatio, Qt.SmoothTransformation)
    fd, path = tempfile.mkstemp(prefix='eduka-notch-', suffix='.png')
    os.close(fd)
    try:
        if not image.save(path, 'PNG'):
            return ''
        langs = tesseract_languages()
        cmd = ['tesseract', path, 'stdout'] + (['-l', '+'.join(langs)] if langs else [])
        out = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=90).stdout or ''
    except (OSError, subprocess.SubprocessError):
        out = ''
    finally:
        try:
            os.unlink(path)
        except OSError:
            pass
    lines = [ln.rstrip() for ln in out.replace('\x0c', '').splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return '\n'.join(re.sub(r'[ \t]+', ' ', ln) for ln in lines).strip()


def _read_text(notch, image, done):
    notch.take_notification(_('Reading the text…'), '', 'edit-select-text', seconds=3, force=True)
    run_in_thread(notch, lambda: ocr_image(image), lambda text: done(text if isinstance(text, str) else ''))


def grab_screen_text(notch, callback):
    """Draw a box over text on the screen; callback(text) gets what was
    read (nothing is called when it is cancelled)."""
    old = notch.extras.pop('overlay', None)
    if old is not None:
        try:
            old.close()
        except RuntimeError:
            pass
    notch.extras['overlay'] = _ScreenOverlay(notch, 'text', callback)


def pick_color(notch, callback=None):
    """Click anywhere on the screen: the color is copied as #rrggbb."""
    old = notch.extras.pop('overlay', None)
    if old is not None:
        try:
            old.close()
        except RuntimeError:
            pass
    notch.extras['overlay'] = _ScreenOverlay(notch, 'color', callback)
