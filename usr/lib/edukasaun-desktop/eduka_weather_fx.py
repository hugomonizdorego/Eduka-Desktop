#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The animated weather and warnings of Eduka-Desktop (1.2.3), drawn the
same way in the clock card of the Action Center (Eduka-Panel, since 0.11)
and in Eduka-Norra: a small sky for the weather of today — a sun with
turning rays, a moon and twinkling stars at night, drifting clouds with a
friendly face, rain, drizzle, snow, fog or lightning — and, for an
earthquake, disaster or heavy weather warning (1.2.2), a pulsing red or
orange tint with rings like a seismograph wave and the words of the
warning.

Only QPainter is used: no pictures, no extra processes. A caller moves
`t` forward (25 frames a second while the card is shown) and calls
Sky.paint() in its paintEvent.
"""
import math
import random

from PyQt5.QtCore import QPointF, QRectF, Qt
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QLinearGradient, QPainterPath, QPen, QPolygonF

WEATHER_ICON = {'clear': '☀', 'partly': '⛅', 'cloudy': '☁', 'fog': '🌫', 'drizzle': '🌦', 'rain': '🌧', 'snow': '❄',
                'thunder': '⛈'}
FRAME_MS = 40


def chip_text(w):
    """'🌧 29°  Dili': the weather in a few letters."""
    if not w:
        return ''
    icon = WEATHER_ICON.get(w.get('kind'), '☁')
    if not w.get('is_day', True) and w.get('kind') in ('clear', 'partly'):
        icon = '☾'
    try:
        temp = round(float(w.get('temp', 0)))
    except (TypeError, ValueError):
        temp = 0
    return f"{icon} {temp}°  {w.get('city', '')}".strip()


def alert_colors(alert):
    """(base color, pulses a second) of a warning: red for danger, orange
    for a warning and (1.2.10) a calm blue for news of the world."""
    alert = alert or {}
    if alert.get('world'):
        return QColor(52, 120, 220), 1.6
    danger = alert.get('level') == 'danger'
    return (QColor(229, 72, 77) if danger else QColor(240, 140, 30)), (5.0 if danger else 3.0)


def alert_mark(alert):
    """The sign in the badge of a warning: "!", or "i" for news of the world."""
    return 'i' if (alert or {}).get('world') else '!'


class Sky:
    """One sky; the drops and stars stay where they are between frames."""

    def __init__(self, seed=7):
        rnd = random.Random(seed)
        self.drops = [(rnd.random(), rnd.random(), 0.7 + rnd.random() * 0.6) for _ in range(46)]
        self.stars = [(rnd.random(), rnd.random() * 0.6, rnd.random() * 6.28) for _ in range(18)]

    def paint(self, p, rect, w, t, dark=False, ink=None, radius=17, chip='', alert=None, alert_text='',
              label_at='top', chip_left='', chip_left_pixmap=None):
        """The weather `w` (eduka_common.fetch_weather) and the warning
        `alert` in `rect`, at the time `t` (seconds). `chip` is drawn at the
        bottom right, `chip_left` at the bottom left (1.2.3: the flag and the
        internet address in Eduka-Norra); the words of the warning at the
        top or the bottom (`label_at`)."""
        if not w and not alert and not chip_left and chip_left_pixmap is None:
            return
        p.save()
        p.translate(rect.x(), rect.y())
        W, H = rect.width(), rect.height()
        clip = QPainterPath(); clip.addRoundedRect(QRectF(1, 1, W - 2, H - 2), radius, radius); p.setClipPath(clip)
        ink = QColor(ink) if ink is not None else QColor('#5a6b75')
        if w:
            self.paint_weather(p, W, H, w, t, dark)
        if w and chip:
            self.paint_chip(p, W, H, chip, ink, dark, right=True)
        if chip_left or chip_left_pixmap is not None:
            self.paint_chip(p, W, H, chip_left, ink, dark, right=False, pixmap=chip_left_pixmap)
        if alert:
            self.paint_alert(p, W, H, alert, alert_text, t, label_at)
        p.restore()

    # ------------------------------------------------------------ weather
    def paint_weather(self, p, W, H, w, t, dark):
        kind = w.get('kind', 'clear'); day = bool(w.get('is_day', True))
        # A soft tint of the sky, so the clock stays easy to read.
        g = QLinearGradient(0, 0, 0, H)
        if not day:
            g.setColorAt(0, QColor(40, 52, 110, 70 if not dark else 120)); g.setColorAt(1, QColor(40, 52, 110, 10))
        elif kind in ('rain', 'drizzle', 'thunder', 'cloudy', 'fog'):
            g.setColorAt(0, QColor(120, 140, 160, 60)); g.setColorAt(1, QColor(120, 140, 160, 8))
        else:
            g.setColorAt(0, QColor(120, 200, 255, 60)); g.setColorAt(1, QColor(255, 236, 170, 25))
        p.fillRect(QRectF(0, 0, W, H), g)
        sx, sy = W - 24, 22          # the sun and the moon peek in at the top right corner
        if not day:
            p.setPen(Qt.NoPen)
            for x, y, ph in self.stars:
                a = int(90 + 80 * math.sin(t * 2 + ph))
                p.setBrush(QColor(255, 244, 200, max(0, a))); p.drawEllipse(QPointF(x * W, 6 + y * H * 0.6), 1.3, 1.3)
            p.setBrush(QColor(255, 236, 170, 230)); p.drawEllipse(QPointF(sx, sy), 15, 15)
            p.setBrush(QColor(60, 72, 130, 255) if dark else QColor(225, 230, 245, 255)); p.drawEllipse(QPointF(sx + 7, sy - 5), 13, 13)
        elif kind in ('clear', 'partly'):
            p.save(); p.translate(sx, sy); p.rotate(t * 12)
            p.setPen(QPen(QColor(255, 190, 40, 200), 3, Qt.SolidLine, Qt.RoundCap))
            for i in range(10):
                p.drawLine(QPointF(0, 21), QPointF(0, 27 + 2 * math.sin(t * 3 + i))); p.rotate(36)
            p.restore()
            p.setPen(Qt.NoPen); p.setBrush(QColor(255, 200, 50, 240)); p.drawEllipse(QPointF(sx, sy), 16, 16)
            # A little smile on the sun.
            p.setBrush(QColor(120, 70, 0, 200)); p.drawEllipse(QPointF(sx - 5, sy - 3), 1.8, 1.8)
            p.drawEllipse(QPointF(sx + 5, sy - 3), 1.8, 1.8)
            p.setPen(QPen(QColor(120, 70, 0, 200), 1.6, Qt.SolidLine, Qt.RoundCap)); p.setBrush(Qt.NoBrush)
            p.drawArc(QRectF(sx - 5, sy - 2, 10, 7), 200 * 16, 140 * 16)
        clouds = {'partly': 1, 'cloudy': 3, 'fog': 1, 'drizzle': 2, 'rain': 3, 'snow': 2, 'thunder': 3}.get(kind, 0)
        dark_cloud = kind in ('rain', 'thunder')
        for i in range(clouds):
            speed = 6 + i * 3; cw = 58 - i * 8
            x = ((t * speed + i * 137) % (W + cw * 2)) - cw; y = 10 + i * 16
            self.cloud(p, x, y, cw, dark_cloud, face=(i == 0))
        if kind in ('rain', 'thunder', 'drizzle'):
            small = kind == 'drizzle'; n = 22 if small else 46
            p.setPen(QPen(QColor(70, 140, 230, 170 if not small else 140), 1.3 if small else 1.8, Qt.SolidLine, Qt.RoundCap))
            for x, y, sp in self.drops[:n]:
                yy = ((y + t * sp * (0.45 if small else 0.9)) % 1.0) * (H - 24) + 24; xx = x * W - (yy - 24) * 0.18
                p.drawLine(QPointF(xx, yy), QPointF(xx - 1.5, yy + (3 if small else 7)))
        if kind == 'snow':
            p.setPen(Qt.NoPen); p.setBrush(QColor(255, 255, 255, 230) if dark else QColor(150, 180, 220, 220))
            for x, y, sp in self.drops[:30]:
                yy = ((y + t * sp * 0.18) % 1.0) * (H - 20) + 20; xx = x * W + 6 * math.sin(t * 1.5 + y * 9)
                p.drawEllipse(QPointF(xx, yy), 2.2, 2.2)
        if kind == 'fog':
            p.setPen(Qt.NoPen)
            for i in range(4):
                y = H * 0.35 + i * 14; off = math.sin(t * 0.6 + i) * 20
                p.setBrush(QColor(170, 180, 190, 70)); p.drawRoundedRect(QRectF(-20 + off + i * 15, y, W * 0.8, 7), 3.5, 3.5)
        if kind == 'thunder':
            phase = (t * 0.5) % 4.0
            if phase < 0.18:
                p.fillRect(QRectF(0, 0, W, H), QColor(255, 255, 230, int(120 * (1 - phase / 0.18))))
                bolt = QPolygonF([QPointF(W * 0.62, 30), QPointF(W * 0.56, 52), QPointF(W * 0.61, 52), QPointF(W * 0.55, 76),
                                  QPointF(W * 0.68, 46), QPointF(W * 0.63, 46), QPointF(W * 0.68, 30)])
                p.setPen(Qt.NoPen); p.setBrush(QColor(255, 210, 40, 230)); p.drawPolygon(bolt)

    @staticmethod
    def cloud(p, x, y, w, dark, face=False):
        c = QColor(150, 160, 175, 210) if dark else QColor(255, 255, 255, 235)
        edge = QColor(120, 130, 150, 120)
        path = QPainterPath(); h = w * 0.42
        path.addRoundedRect(QRectF(x, y + h * 0.45, w, h * 0.55), h * 0.27, h * 0.27)
        path.addEllipse(QRectF(x + w * 0.12, y + h * 0.12, w * 0.42, h * 0.75)); path.addEllipse(QRectF(x + w * 0.40, y, w * 0.45, h * 0.85))
        path = path.simplified()
        p.setPen(QPen(edge, 1)); p.setBrush(c); p.drawPath(path)
        if face:
            p.setPen(Qt.NoPen); p.setBrush(QColor(70, 80, 100, 200))
            p.drawEllipse(QPointF(x + w * 0.42, y + h * 0.62), 1.6, 1.6); p.drawEllipse(QPointF(x + w * 0.62, y + h * 0.62), 1.6, 1.6)
            p.setPen(QPen(QColor(70, 80, 100, 200), 1.3, Qt.SolidLine, Qt.RoundCap)); p.setBrush(Qt.NoBrush)
            p.drawArc(QRectF(x + w * 0.46, y + h * 0.62, w * 0.12, h * 0.22), 200 * 16, 140 * 16)
            p.setPen(Qt.NoPen); p.setBrush(QColor(255, 140, 160, 120))
            p.drawEllipse(QPointF(x + w * 0.34, y + h * 0.75), 2.4, 1.6); p.drawEllipse(QPointF(x + w * 0.70, y + h * 0.75), 2.4, 1.6)

    @staticmethod
    def paint_chip(p, W, H, text, ink, dark, right=True, pixmap=None):
        """A small rounded label at the bottom of the card (with a picture
        in front, like the flag)."""
        f = QFont(p.font()); f.setPixelSize(11); f.setBold(True); p.setFont(f); fm = QFontMetrics(f)
        pw = ph = 0.0
        if pixmap is not None and not pixmap.isNull():
            dpr = pixmap.devicePixelRatio() or 1.0
            ph = min(12.0, pixmap.height() / dpr); pw = pixmap.width() / dpr * ph / max(1.0, pixmap.height() / dpr)
        room = int(W * (0.62 if right else 0.5) - (pw + 4 if pw else 0))
        text = fm.elidedText(text or '', Qt.ElideRight, max(0, room))
        tw = fm.horizontalAdvance(text) + 16 + (pw + (4 if text else 0) if pw else 0)
        r = QRectF(W - tw - 8, H - 24, tw, 18) if right else QRectF(8, H - 24, tw, 18)
        p.setPen(Qt.NoPen); p.setBrush(QColor(255, 255, 255, 170) if not dark else QColor(0, 0, 0, 110)); p.drawRoundedRect(r, 9, 9)
        x = r.left() + 8
        if pw:
            p.drawPixmap(QRectF(x, r.center().y() - ph / 2, pw, ph), pixmap, QRectF(pixmap.rect()))
            x += pw + 4
        p.setPen(ink); p.drawText(QRectF(x, r.top(), r.right() - x, r.height()), Qt.AlignVCenter | Qt.AlignLeft, text)

    # ------------------------------------------------------------ warnings
    @staticmethod
    def paint_alert(p, W, H, alert, text, t, label_at='top'):
        """A pulsing red (danger) or orange tint, rings around a "!" and,
        for an earthquake, a small seismograph line; the first line of the
        warning in a red label. 1.2.10: blue with an "i" for news of the
        world."""
        base, speed = alert_colors(alert)
        pulse = 0.5 + 0.5 * math.sin(t * speed)
        tint = QColor(base); tint.setAlpha(int(40 + 50 * pulse)); p.fillRect(QRectF(0, 0, W, H), tint)
        top = label_at != 'bottom'
        cx, cy = 17, (14 if top else H - 40)
        for i in range(3):
            r = ((t * 22 + i * 12) % 36) + 6
            ring = QColor(base); ring.setAlpha(int(170 * (1 - r / 42))); p.setPen(QPen(ring, 2)); p.setBrush(Qt.NoBrush)
            p.drawEllipse(QPointF(cx, cy), r, r)
        if alert.get('kind') == 'earthquake':
            # Along the bottom (Action Center); with the words at the bottom,
            # just above them on a tall card (Eduka-Norra's dashboard), else
            # under them (its weather page).
            if top:
                base_y, most = H - 14, 16.0
            elif H > 170:
                base_y, most = cy - 24, 10.0
            else:
                base_y, most = H - 9, 7.0
            path = QPainterPath(); path.moveTo(0, base_y)
            for x in range(0, int(W) + 4, 4):
                amp = most * (0.375 + 0.625 * pulse) * math.exp(-((x - W * 0.55) / (W * 0.22)) ** 2)
                path.lineTo(x, base_y + amp * math.sin(x * 0.55 + t * 14))
            line = QColor(base); line.setAlpha(220); p.setPen(QPen(line, 1.6)); p.setBrush(Qt.NoBrush); p.drawPath(path)
        f = QFont(p.font()); f.setPixelSize(11); f.setBold(True); p.setFont(f); fm = QFontMetrics(f)
        words = fm.elidedText(str(text or '').split('\n')[0], Qt.ElideRight, int(W * (0.55 if top else 0.8)))
        tw = fm.horizontalAdvance(words) + 30; r = QRectF(6, cy - 9, tw, 18)
        p.setPen(Qt.NoPen); p.setBrush(QColor(base.red(), base.green(), base.blue(), 235)); p.drawRoundedRect(r, 9, 9)
        p.setBrush(QColor('#ffffff')); p.drawEllipse(QPointF(cx, cy), 7, 7)
        p.setPen(base); p.drawText(QRectF(cx - 7, cy - 7, 14, 14), Qt.AlignCenter, alert_mark(alert))
        p.setPen(QColor('#ffffff')); p.drawText(r.adjusted(22, 0, -6, 0), Qt.AlignVCenter | Qt.AlignLeft, words)
