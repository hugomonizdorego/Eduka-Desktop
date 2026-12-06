#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The Faith tab of Eduka-Norra (1.2.7): the religion (or religions)
chosen in Eduka-Settings → Eduka-Norra → Religion (eduka_religion).

Left: today in the calendar of the religion, the next holy day and the
worship of the day (the five prayers and the qibla for Islam). Right: the
verse of the day, prayers, and the holy days ahead.
"""
import datetime as dt
import math

from PyQt5.QtCore import QDate, QLocale, QPointF, QRectF, QSize, Qt
from PyQt5.QtGui import QColor, QFont, QPainter, QPen, QPolygonF
from PyQt5.QtWidgets import (QComboBox, QHBoxLayout, QLabel, QListWidget, QListWidgetItem, QPushButton, QStackedWidget,
                             QTextBrowser, QVBoxLayout, QWidget)

import eduka_religion as rel
from eduka_common import _, ui_language
from eduka_notch import run_in_thread
from eduka_notch_modules import Page, h, icon


class QiblaDial(QWidget):
    """A small compass: north at the top, the arrow points to the Kaaba."""

    def __init__(self, page):
        super().__init__()
        self.page = page; self.angle = None
        self.setFixedSize(page.s(48), page.s(48))

    def set_angle(self, angle):
        self.angle = angle
        self.setToolTip(_('Qibla: {deg}° from north').replace('{deg}', f'{angle:.0f}') if angle is not None else '')
        self.update()

    def paintEvent(self, _e):
        if self.angle is None:
            return
        _bg, text, sub, _accent, _line = self.page.notch.palette_colors()
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = self.rect().adjusted(3, 3, -3, -3); c = QRectF(r).center(); rad = r.width() / 2
        ring = QColor(sub); ring.setAlpha(120)
        p.setPen(QPen(ring, 1.4)); p.setBrush(Qt.NoBrush); p.drawEllipse(c, rad, rad)
        f = QFont(self.font()); f.setPixelSize(self.page.s(9)); f.setBold(True); p.setFont(f); p.setPen(sub)
        p.drawText(QRectF(c.x() - 6, c.y() - rad + 1, 12, 11), Qt.AlignCenter, 'N')
        a = math.radians(self.angle)
        tip = QPointF(c.x() + math.sin(a) * (rad - 4), c.y() - math.cos(a) * (rad - 4))
        tail = QPointF(c.x() - math.sin(a) * (rad * 0.35), c.y() + math.cos(a) * (rad * 0.35))
        green = QColor(rel.color('islam'))
        p.setPen(QPen(green, 2.2, Qt.SolidLine, Qt.RoundCap)); p.drawLine(tail, tip)
        left = QPointF(tip.x() - math.sin(a - 0.45) * 7, tip.y() + math.cos(a - 0.45) * 7)
        right = QPointF(tip.x() - math.sin(a + 0.45) * 7, tip.y() + math.cos(a + 0.45) * 7)
        p.setPen(Qt.NoPen); p.setBrush(green); p.drawPolygon(QPolygonF([tip, left, right]))
        p.setBrush(text); p.drawEllipse(c, 2, 2)
        p.end()


class FaithPage(Page):
    def build(self):
        self.current = ''; self.verse_key = None; self.minute = None
        row = QHBoxLayout(self); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(self.s(10))
        left, ll = self.card()
        ll.setSpacing(self.s(4))
        self.chips = QHBoxLayout(); self.chips.setSpacing(self.s(4)); ll.addLayout(self.chips)
        self.chip_buttons = {}
        head = QHBoxLayout(); head.setSpacing(self.s(8))
        words = QVBoxLayout(); words.setSpacing(0)
        self.title = QLabel(); self.title.setObjectName('notchTitle'); self.title.setWordWrap(True)
        self.detail = self.sub(); self.next_line = self.sub()
        words.addWidget(self.title); words.addWidget(self.detail); words.addWidget(self.next_line)
        self.dial = QiblaDial(self)
        head.addLayout(words, 1); head.addWidget(self.dial, 0, Qt.AlignTop)
        ll.addLayout(head)
        self.times = QListWidget(); self.times.setFocusPolicy(Qt.NoFocus)
        self.times.setSelectionMode(QListWidget.NoSelection)
        ll.addWidget(self.times, 1)
        self.place_line = self.sub(); self.place_line.setWordWrap(False); ll.addWidget(self.place_line)
        row.addWidget(left, 5)

        right, rl = self.card()
        rl.setSpacing(self.s(4))
        tabs = QHBoxLayout(); tabs.setSpacing(self.s(4))
        self.tab_buttons = {}
        for key, text in (('verse', _('Verse of the day')), ('prayers', _('Prayers')), ('days', _('Holy days'))):
            b = QPushButton(text); b.setObjectName('notchChip'); b.setCheckable(True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _c=False, k=key: self.show_part(k)); tabs.addWidget(b); self.tab_buttons[key] = b
        tabs.addStretch(1); rl.addLayout(tabs)
        self.stack = QStackedWidget(); rl.addWidget(self.stack, 1)
        # The verse.
        verse = QWidget(); vv = QVBoxLayout(verse); vv.setContentsMargins(0, 0, 0, 0); vv.setSpacing(self.s(4))
        self.v_original = QLabel(); self.v_original.setWordWrap(True); self.v_original.setTextFormat(Qt.PlainText)
        self.v_original.setStyleSheet(f'font-size:{self.s(17)}px;')
        self.v_text = QLabel(); self.v_text.setWordWrap(True); self.v_text.setTextFormat(Qt.PlainText)
        self.v_text.setStyleSheet(f'font-size:{self.s(14)}px;')
        self.v_text.setTextInteractionFlags(Qt.TextSelectableByMouse)
        self.v_ref = self.sub()
        vv.addWidget(self.v_original); vv.addWidget(self.v_text); vv.addStretch(1); vv.addWidget(self.v_ref)
        self.stack.addWidget(verse)
        # The prayers.
        prayers = QWidget(); pv = QVBoxLayout(prayers); pv.setContentsMargins(0, 0, 0, 0); pv.setSpacing(self.s(4))
        self.p_choice = QComboBox(); self.p_choice.currentIndexChanged.connect(self.show_prayer)
        self.p_text = QTextBrowser(); self.p_text.setOpenLinks(False)
        pv.addWidget(self.p_choice); pv.addWidget(self.p_text, 1)
        self.stack.addWidget(prayers)
        # The holy days ahead.
        self.days = QListWidget(); self.days.setFocusPolicy(Qt.NoFocus); self.days.setSelectionMode(QListWidget.NoSelection)
        self.days.setWordWrap(True); self.days.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.stack.addWidget(self.days)
        row.addWidget(right, 6)
        self.show_part('verse')

    # ------------------------------------------------------------ helpers
    def religions(self):
        return [r for r in self.cfg.get('religions') or [] if r in rel.IDS]

    def location(self):
        weather = self.notch.helpers.get('weather', lambda: None)()
        return rel.location(weather, self.notch.place_info)

    def show_part(self, key):
        for k, b in self.tab_buttons.items():
            b.setChecked(k == key)
        self.stack.setCurrentIndex(('verse', 'prayers', 'days').index(key))

    def choose(self, rid):
        self.current = rid
        for k, b in self.chip_buttons.items():
            b.setChecked(k == rid)
        self.fill()

    # ------------------------------------------------------------ filling
    def refresh(self):
        chosen = self.religions()
        if list(self.chip_buttons) != chosen:
            while self.chips.count():
                item = self.chips.takeAt(0)
                if item.widget() is not None:
                    item.widget().deleteLater()
            self.chip_buttons = {}
            if len(chosen) > 1:
                for rid in chosen:
                    b = QPushButton(_(rel.name(rid))); b.setObjectName('notchChip'); b.setCheckable(True)
                    b.setCursor(Qt.PointingHandCursor)
                    b.setStyleSheet(f'QPushButton:checked{{background:{rel.color(rid)};color:#ffffff;}}')
                    b.clicked.connect(lambda _c=False, r=rid: self.choose(r))
                    self.chips.addWidget(b); self.chip_buttons[rid] = b
                self.chips.addStretch(1)
        if self.current not in chosen:
            self.current = chosen[0] if chosen else ''
        for k, b in self.chip_buttons.items():
            b.setChecked(k == self.current)
        self.fill()

    def fill(self):
        rid = self.current
        if not rid:
            self.title.setText(_('No religion is chosen'))
            self.detail.setText(_('Choose one or more in Eduka-Settings → Eduka-Norra → Religion.'))
            self.next_line.setText(''); self.times.clear(); self.dial.set_angle(None); self.dial.hide()
            return
        today = dt.date.today()
        title, detail, col = rel.today_lines(rid, self.cfg, today, _)
        self.title.setText(title or QLocale().toString(QDate(today), QLocale.LongFormat))
        self.title.setStyleSheet(f'color:{col};')
        holy = [x for x in rel.days_on({**self.cfg, 'religions': [rid]}, today) if x['kind'] != 'moon']
        parts = [detail] if detail else []
        parts += [_(x['name']) for x in holy]
        self.detail.setText('  ·  '.join(parts))
        ahead = [x for x in rel.upcoming(rid, self.cfg, today + dt.timedelta(days=1), 1)]
        if ahead:
            x = ahead[0]; n = (x['date'] - today).days
            when = _('tomorrow') if n == 1 else _('in {n} days').replace('{n}', str(n))
            self.next_line.setText(_('Next: {name}, {when}').replace('{name}', _(x['name'])).replace('{when}', when)
                                   + (' ≈' if x['approx'] else ''))
        else:
            self.next_line.setText('')
        loc = self.location()
        if rid == 'islam':
            self.dial.set_angle(rel.qibla(loc['lat'], loc['lon'])); self.dial.show()
        else:
            self.dial.set_angle(None); self.dial.hide()
        self.fill_times(rid, today, loc)
        calendar, service = rel.describe_sources(rid, self.cfg.get('faith_online', True))
        where = loc['city'] or f"{loc['lat']:.2f}, {loc['lon']:.2f}"
        self.place_line.setText(_(calendar) + ('  ·  ' + where if rel.has_sun_times(rid) else ''))
        self.place_line.setToolTip({'weather': _('The place of the weather (Eduka-Settings → Clock & Weather).'),
                                    'internet': _('The place of the internet address.'),
                                    'zone': _('The capital of the time zone of this computer.')}.get(loc['source'], ''))
        self.fill_verse(rid, today, service)
        self.fill_prayers(rid)
        self.fill_days(rid, today)

    def fill_times(self, rid, today, loc):
        self.times.clear()
        now = dt.datetime.now()
        items = rel.schedule(rid, self.cfg, today, loc)
        upcoming = next((x for x in items if x['time'] >= now), None)
        accent = QColor(rel.color(rid))
        for x in items:
            text = f"{x['time']:%H:%M}   {_(x['name'])}"
            it = QListWidgetItem(text)
            f = it.font(); f.setPixelSize(self.s(13))
            if x is upcoming:
                f.setBold(True); it.setForeground(accent)
                left = int((x['time'] - now).total_seconds() // 60)
                it.setText(text + ('   ' + _('in {n} min').replace('{n}', str(left)) if left < 120 else ''))
            elif x['time'] < now:
                c = QColor(self.notch.palette_colors()[2]); c.setAlpha(150); it.setForeground(c)
            it.setFont(f); self.times.addItem(it)
            if x is upcoming:
                self.times.scrollToItem(it, QListWidget.PositionAtCenter)
        if not items:
            it = QListWidgetItem(_('Days of your own: Eduka-Settings → Eduka-Norra → Religion.') if rid == 'adat'
                                 else _('No set times today.'))
            self.times.addItem(it)
        if rid == 'islam':
            deg = rel.qibla(loc['lat'], loc['lon'])
            it = QListWidgetItem(_('Qibla: {deg}° ({way})').replace('{deg}', f'{deg:.0f}')
                                 .replace('{way}', _(rel.compass_word(deg))))
            c = QColor(self.notch.palette_colors()[2]); it.setForeground(c); self.times.addItem(it)
        self.minute = now.replace(second=0, microsecond=0)

    def fill_verse(self, rid, today, service):
        verse = rel.verse_of_day(rid, today)
        key = (rid, today, verse['ref'])
        self.v_original.setText(verse['original']); self.v_original.setVisible(bool(verse['original']))
        rtl = any('֐' <= ch <= 'ۿ' for ch in verse['original'])
        self.v_original.setAlignment(Qt.AlignRight if rtl else Qt.AlignLeft)
        self.v_original.setLayoutDirection(Qt.RightToLeft if rtl else Qt.LeftToRight)
        self.v_text.setText(verse['text'])
        self.v_ref.setText(verse['ref'] + (' · ' + verse['source'] if verse['source'] else ''))
        if service and self.verse_key != key:
            self.verse_key = key
            lang = ui_language()

            def done(res, k=key):
                if isinstance(res, dict) and res.get('text') and self.verse_key == k and self.current == k[0]:
                    if res.get('original'):
                        self.v_original.setText(res['original']); self.v_original.show()
                    self.v_text.setText(res['text'])
                    self.v_ref.setText(str(res.get('ref') or verse['ref']) + ' · ' + str(res.get('source') or ''))
            run_in_thread(self, lambda: rel.fetch_verse(rid, verse, lang), done)

    def fill_prayers(self, rid):
        self.prayer_items = rel.prayers(rid, ui_language())
        self.p_choice.blockSignals(True); self.p_choice.clear()
        for title, _o, _t in self.prayer_items:
            self.p_choice.addItem(_(title))
        self.p_choice.blockSignals(False)
        self.show_prayer(0)

    def show_prayer(self, index):
        if not getattr(self, 'prayer_items', None) or not 0 <= index < len(self.prayer_items):
            self.p_text.clear(); return
        _title, original, text = self.prayer_items[index]
        rtl = any('֐' <= ch <= 'ۿ' for ch in original)
        size = self.s(18)
        block = (f"<p dir='{'rtl' if rtl else 'ltr'}' style='font-size:{size}px'>{h(original).replace(chr(10), '<br>')}</p>"
                 if original else '')
        self.p_text.setHtml(block + f"<p style='font-size:{self.s(14)}px'>{h(text)}</p>")

    def fill_days(self, rid, today):
        self.days.clear()
        for x in rel.upcoming(rid, self.cfg, today, 14):
            n = (x['date'] - today).days
            when = _('today') if n == 0 else _('tomorrow') if n == 1 else _('in {n} days').replace('{n}', str(n))
            it = QListWidgetItem(f"{x['date']:%d.%m}  {_(x['name'])}{' ≈' if x['approx'] else ''}  ·  {when}")
            f = it.font(); f.setPixelSize(self.s(13)); it.setFont(f)
            tips = [_(x['note'])] if x.get('note') else []
            if x['approx']:
                tips.append(_('Approximate: the date can differ by a day.'))
            it.setToolTip('\n'.join(tips))
            if x['kind'] == 'fast':
                it.setIcon(icon('weather-clear-night', 'x-office-calendar'))
            self.days.addItem(it)
        if not self.days.count():
            self.days.addItem(QListWidgetItem(_('No holy days ahead.')))

    def tick(self):
        now = dt.datetime.now().replace(second=0, microsecond=0)
        if self.current and now != self.minute:
            if self.minute is not None and now.date() != self.minute.date():
                self.fill()
            else:
                self.fill_times(self.current, now.date(), self.location())

    def sizeHint(self):
        return QSize(self.s(640), self.s(250))
