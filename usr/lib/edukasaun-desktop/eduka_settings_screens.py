#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Eduka-Settings → Display → Screens (Edukasaun Desktop Suite 1.1.29).

The screens, projectors and TVs that are connected, with their names; the
four ways to use two screens (only this screen, duplicate, extend, only the
second screen); for each screen its resolution, refresh rate and turn, and
which one holds Eduka-Panel; what happens when a projector is plugged in.
Changes are shown at once and kept only after "Keep" (eduka_screens_ui).
"""
from PyQt5.QtCore import Qt, QRectF, QSize, QTimer
from PyQt5.QtGui import QColor, QPainter, QPen
from PyQt5.QtWidgets import (QButtonGroup, QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                             QRadioButton, QSizePolicy, QToolButton, QVBoxLayout, QWidget)

from eduka_common import _, get_icon

UI = None          # eduka_settings_ext.UI, set by eduka-settings

ROTATION_TEXT = (('normal', 'Normal'), ('left', 'Turned left'), ('right', 'Turned right'), ('inverted', 'Upside down'))
DIRECTION_TEXT = (('right', 'Right of this screen'), ('left', 'Left of this screen'), ('above', 'Above this screen'),
                  ('below', 'Below this screen'))
ON_CONNECT_TEXT = (('ask', 'Ask what to show (recommended)'), ('mirror', 'Duplicate at once'), ('extend', 'Extend at once'),
                   ('nothing', 'Do nothing'))


class ScreenLayoutView(QWidget):
    """The screens as they stand: numbered rectangles, the dark ones off."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.outputs = []
        self.accent = '#3b87d4'
        self.setMinimumHeight(150)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

    def set_outputs(self, outputs, accent):
        import eduka_screens as es
        self.outputs = es.connected(outputs)
        self.accent = accent
        self.update()

    def paintEvent(self, _e):
        import eduka_screens as es
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        outs = self.outputs
        if not outs:
            p.setPen(QColor('#7a8a9c')); p.drawText(self.rect(), Qt.AlignCenter, _('No screen found.'))
            return
        # Active screens where they stand (duplicated ones share one box);
        # switched-off ones after them.
        number = {o['id']: i for i, o in enumerate(outs, 1)}
        boxes = []
        x_end = 0
        for o in outs:
            if o['active'] and o['geometry']:
                w, h, x, y = o['geometry']
                same = next((b for b in boxes if b[1:5] == (x, y, w, h)), None)
                if same:
                    same[0].append(o)
                else:
                    boxes.append(([o], x, y, w, h, True))
                x_end = max(x_end, x + w)
        for o in outs:
            if not (o['active'] and o['geometry']):
                m = es.preferred_mode(o)
                w, h = (m['width'], m['height']) if m else (1024, 768)
                boxes.append(([o], x_end + 120, 0, w, h, False)); x_end += 120 + w
        min_x = min(b[1] for b in boxes); min_y = min(b[2] for b in boxes)
        max_x = max(b[1] + b[3] for b in boxes); max_y = max(b[2] + b[4] for b in boxes)
        span_w, span_h = max(1, max_x - min_x), max(1, max_y - min_y)
        avail = QRectF(self.rect()).adjusted(12, 10, -12, -10)
        k = min(avail.width() / span_w, avail.height() / span_h)
        ox = avail.x() + (avail.width() - span_w * k) / 2
        oy = avail.y() + (avail.height() - span_h * k) / 2
        acc = QColor(self.accent)
        for group, x, y, w, h, on in boxes:
            r = QRectF(ox + (x - min_x) * k, oy + (y - min_y) * k, w * k, h * k).adjusted(3, 3, -3, -3)
            fill = QColor(acc) if on else QColor('#2b3138')
            if on and len(boxes) > 1 and not any(o['primary'] for o in group):
                fill.setAlpha(170)
            p.setPen(QPen(QColor('#5d7390'), 2)); p.setBrush(fill); p.drawRoundedRect(r, 6, 6)
            p.setPen(QColor('#ffffff'))
            f = p.font(); f.setBold(True); f.setPixelSize(max(11, int(min(r.height() * 0.28, 28)))); p.setFont(f)
            p.drawText(QRectF(r.x(), r.y(), r.width(), r.height() * 0.62), Qt.AlignHCenter | Qt.AlignBottom,
                       ' = '.join(str(number[o['id']]) for o in group))
            f.setPixelSize(11); f.setBold(False); p.setFont(f)
            text = ' = '.join(es.title(o, _).split(' (')[0] for o in group) + ('' if on else ' · ' + _('off'))
            p.drawText(QRectF(r.x() + 4, r.y() + r.height() * 0.66, r.width() - 8, r.height() * 0.34 - 2),
                       Qt.AlignHCenter | Qt.AlignTop | Qt.TextWordWrap, text)


def _shrinkable(combo):
    """A combo box that may get narrower than its longest entry (a small
    Eduka-Settings window never cuts the row off)."""
    combo.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    combo.setMinimumContentsLength(6)
    combo.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)


class CardRow(QWidget):
    """The four choices in one row, or two rows of two in a narrow window."""

    def __init__(self, cards, wide=180, spacing=10):
        super().__init__()
        self.cards = list(cards); self.wide = wide; self.cols = 0
        self.grid = QGridLayout(self); self.grid.setContentsMargins(0, 0, 0, 0); self.grid.setSpacing(spacing)
        self._place(len(self.cards))

    def _place(self, cols):
        if cols == self.cols:
            return
        self.cols = cols
        for c in self.cards:
            self.grid.removeWidget(c)
        for i, c in enumerate(self.cards):
            self.grid.addWidget(c, i // cols, i % cols)
        for col in range(len(self.cards)):
            self.grid.setColumnStretch(col, 1 if col < cols else 0)

    def resizeEvent(self, e):
        super().resizeEvent(e)
        n = len(self.cards)
        need = n * self.wide + (n - 1) * self.grid.spacing()
        self._place(n if self.width() >= need else 2)


class ScreensPages:
    """Mixin of the Settings window: the Screens card of the Display page."""

    def display_screens_card(self, card):
        import eduka_screens as es
        import eduka_screens_ui as esu
        self._es, self._esu = es, esu
        self._scr = {'outputs': [], 'rows': {}, 'loading': False}
        head = QHBoxLayout()
        title = QLabel(_('Screens, projectors and TVs')); title.setObjectName('cardTitle'); head.addWidget(title, 1)
        self.scr_detect = QPushButton(get_icon('view-refresh'), ' ' + _('Detect screens'))
        self.scr_detect.setToolTip(_('Looks again for screens connected with a cable'))
        self.scr_detect.clicked.connect(lambda: self.screens_refresh(probe=True))
        head.addWidget(self.scr_detect)
        card.addLayout(head)
        if not es.available():
            card.addWidget(UI.hint_label('Arranging the screens works in the X11 session (the normal session of Edukasaun OS). '
                                         'In a Wayland session, use the screen settings of its compositor.'))
            return
        self.scr_view = ScreenLayoutView(); card.addWidget(self.scr_view)
        self.scr_state = UI.hint_label(''); card.addWidget(self.scr_state)
        self.scr_cards = {}
        accent = self._scr_accent()
        dark = False
        try:
            from eduka_common import is_dark_theme
            dark = is_dark_theme()
        except Exception:
            pass
        group = QButtonGroup(self); group.setExclusive(True)
        for mode in es.MODES:
            text, hint = esu.MODE_TEXT[mode]
            b = QToolButton(); b.setObjectName('posCard'); b.setCheckable(True); b.setText(_(text)); b.setToolTip(_(hint))
            b.setAccessibleName(_(text)); b.setAccessibleDescription(_(hint))
            b.setIcon(esu.QIcon_from(esu.mode_pixmap(mode, accent, 96, 56, dark))); b.setIconSize(QSize(96, 56))
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon); b.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Fixed)
            b.setMinimumSize(120, 104); b.setCursor(Qt.PointingHandCursor); b.setProperty('eduka_no_live', True)
            b.clicked.connect(lambda _c=False, m=mode: self.screens_mode(m))
            group.addButton(b); self.scr_cards[mode] = b
        card.addWidget(CardRow([self.scr_cards[m] for m in es.MODES]))
        drow = QHBoxLayout()
        self.scr_dir_label = QLabel(_('The second screen stands:')); drow.addWidget(self.scr_dir_label)
        self.scr_dir = QComboBox(); self.scr_dir.setProperty('eduka_no_live', True)
        for key, text in DIRECTION_TEXT:
            self.scr_dir.addItem(_(text), key)
        self.scr_dir.currentIndexChanged.connect(lambda _i: self.screens_mode('extend') if not self._scr['loading'] else None)
        drow.addWidget(self.scr_dir); drow.addStretch(1)
        card.addLayout(drow)
        self.scr_rows_box = QVBoxLayout(); self.scr_rows_box.setSpacing(8); card.addLayout(self.scr_rows_box)
        arow = QHBoxLayout()
        arow.addWidget(UI.hint_label('A new picture is kept only when you press "Keep" within 15 seconds, so a screen that '
                                     'cannot show it never stays dark.'), 1)
        self.scr_apply = QPushButton(get_icon('dialog-ok-apply', 'emblem-ok'), ' ' + _('Apply resolution and turn'))
        self.scr_apply.setProperty('eduka_no_live', True); self.scr_apply.clicked.connect(self.screens_apply_rows)
        arow.addWidget(self.scr_apply)
        card.addLayout(arow)
        crow = QHBoxLayout()
        crow.addWidget(QLabel(_('When a projector, TV or monitor is plugged in:')))
        self.scr_on_connect = QComboBox(); self.scr_on_connect.setProperty('eduka_no_live', True)
        for key, text in ON_CONNECT_TEXT:
            self.scr_on_connect.addItem(_(text), key)
        self.scr_on_connect.currentIndexChanged.connect(self.screens_on_connect_changed)
        crow.addWidget(self.scr_on_connect); crow.addStretch(1)
        card.addLayout(crow)
        srow = QHBoxLayout()
        srow.addWidget(UI.hint_label('Super+P (or the projector key of a laptop) shows these choices at any time. '
                                     'For the sound of a TV or projector, choose its HDMI output in Sound.'), 1)
        sound = QPushButton(get_icon('audio-volume-high'), ' ' + _('Sound…'))
        sound.clicked.connect(lambda: self.open_page('sound') if hasattr(self, 'open_page') else None)
        srow.addWidget(sound)
        card.addLayout(srow)
        self._scr_timer = QTimer(self); self._scr_timer.timeout.connect(lambda: self.screens_refresh(quiet=True))
        self._scr_timer.start(4000)
        QTimer.singleShot(0, lambda: self.screens_refresh())

    def _scr_accent(self):
        try:
            from eduka_common import theme_accent
            return theme_accent()
        except Exception:
            return '#3b87d4'

    def screens_refresh(self, probe=False, quiet=False):
        es = self._es
        if quiet and not self.scr_view.isVisible():
            return
        outs = es.query(probe=probe)
        key = [(o['id'], o['active'], o['geometry'], o['rotation'], o['primary']) for o in es.connected(outs)]
        if quiet and key == self._scr.get('key'):
            return
        self._scr['key'] = key
        self._scr['outputs'] = outs
        con = es.connected(outs)
        self._scr['loading'] = True
        self.scr_view.set_outputs(outs, self._scr_accent())
        two = len(con) >= 2
        cur = es.current_mode_name(outs)
        for mode, b in self.scr_cards.items():
            b.setEnabled(two or mode == 'internal')
            b.setChecked(mode == cur)
        self.scr_dir.setCurrentIndex(max(0, self.scr_dir.findData(es.direction_of(outs))))
        show_dir = two and cur == 'extend'
        self.scr_dir.setVisible(show_dir); self.scr_dir_label.setVisible(show_dir)
        names = [es.label(o, _) for o in con]
        if two:
            self.scr_state.setText(_('Connected: {list}.').replace('{list}', ', '.join(names)))
        else:
            self.scr_state.setText(_('Connected: {list}.').replace('{list}', ', '.join(names) or '—') + ' '
                                   + _('Connect a projector, TV or monitor with a cable; it appears here by itself.'))
        self.scr_on_connect.setCurrentIndex(max(0, self.scr_on_connect.findData(es.read_config()['on_connect'])))
        self.screens_build_rows(con)
        # Duplicate shows the largest picture both screens can show; own
        # resolutions belong to the other three ways.
        mirror = cur == 'mirror'
        for ident, (o, res, rate, rot, main) in self._scr['rows'].items():
            for w in (res, rate, rot):
                w.setEnabled(not mirror and o['active'])
            main.setEnabled(not mirror and o['active'] and cur in ('extend', 'external') and two)
        self.scr_apply.setEnabled(not mirror and bool(self._scr['rows']))
        self.scr_apply.setToolTip(_('In "Duplicate", both screens show the largest picture they both can show.')
                                  if mirror else '')
        self._scr['loading'] = False
        if probe and not quiet:
            self.show_status(_('Found {n} screens.').replace('{n}', str(len(con))) if len(con) != 1 else _('Found 1 screen.'))

    def screens_build_rows(self, con):
        es = self._es
        while self.scr_rows_box.count():
            item = self.scr_rows_box.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        self._scr['rows'] = {}
        if not hasattr(self, '_scr_primary_group'):
            self._scr_primary_group = QButtonGroup(self)
        for b in list(self._scr_primary_group.buttons()):
            self._scr_primary_group.removeButton(b)
        for i, o in enumerate(con, 1):
            row = QFrame(); row.setObjectName('screenRow')
            lay = QGridLayout(row); lay.setContentsMargins(10, 8, 10, 8); lay.setHorizontalSpacing(10); lay.setVerticalSpacing(4)
            icon = QLabel(); icon.setPixmap(get_icon('computer-laptop' if o['built_in'] else 'video-display',
                                                     'video-display').pixmap(30, 30))
            lay.addWidget(icon, 0, 0, 2, 1, Qt.AlignTop)
            extra = o.get('product') if o['built_in'] else (_(es.kind(o)) if o.get('product') else '')
            name = QLabel(f"<b>{i} · {self._html(es.title(o, _))}</b>  "
                          f"<span style='color:#7a8a9c'>{self._html(' · '.join(x for x in (o['name'], extra) if x))}"
                          + ('' if o['active'] else ' · ' + self._html(_('off'))) + '</span>')
            name.setTextFormat(Qt.RichText)
            lay.addWidget(name, 0, 1, 1, 6)
            res = QComboBox(); res.setProperty('eduka_no_live', True); _shrinkable(res)
            cur = es.current_mode(o) or es.preferred_mode(o)
            for m in o['modes']:
                text = f"{m['width']} × {m['height']}" + (' ' + _('(interlaced)') if m['interlaced'] else '')
                if m['preferred']:
                    text += ' ' + _('(recommended)')
                res.addItem(text, m['name'])
            res.setCurrentIndex(max(0, res.findData(cur['name'] if cur else '')))
            rate = QComboBox(); rate.setProperty('eduka_no_live', True); _shrinkable(rate)
            rot = QComboBox(); rot.setProperty('eduka_no_live', True); _shrinkable(rot)
            for key, text in ROTATION_TEXT:
                rot.addItem(_(text), key)
            rot.setCurrentIndex(max(0, rot.findData(o['rotation'])))
            main = QRadioButton(_('Main screen (Eduka-Panel)')); main.setProperty('eduka_no_live', True)
            main.setChecked(o['primary']); self._scr_primary_group.addButton(main)

            def fill_rates(_i=None, o=o, res=res, rate=rate):
                rate.clear()
                m = es.find_mode(o, res.currentData())
                for r, current, pref in (m['rates'] if m else []):
                    text = f"{float(r):.0f} Hz" if float(r) >= 1 else _('Automatic')
                    rate.addItem(text + (' ' + _('(recommended)') if pref else ''), r)
                    if current:
                        rate.setCurrentIndex(rate.count() - 1)
            fill_rates()
            res.currentIndexChanged.connect(fill_rates)
            lay.addWidget(QLabel(_('Resolution')), 1, 1); lay.addWidget(res, 1, 2)
            lay.addWidget(QLabel(_('Refresh')), 1, 3); lay.addWidget(rate, 1, 4)
            lay.addWidget(QLabel(_('Turn')), 1, 5); lay.addWidget(rot, 1, 6)
            lay.addWidget(main, 2, 1, 1, 6)
            main.setVisible(len(con) >= 2)       # one screen is always the main one
            lay.setColumnStretch(2, 2); lay.setColumnStretch(4, 1); lay.setColumnStretch(6, 1)
            self.scr_rows_box.addWidget(row)
            self._scr['rows'][o['id']] = (o, res, rate, rot, main)

    @staticmethod
    def _html(text):
        import html
        return html.escape(str(text))

    def screens_choices(self):
        choices = {}; primary = None
        for ident, (o, res, rate, rot, main) in self._scr['rows'].items():
            choices[ident] = {'mode': res.currentData(), 'rate': rate.currentData(), 'rotate': rot.currentData()}
            if main.isChecked():
                primary = ident
        return choices, primary

    def screens_mode(self, mode):
        es, esu = self._es, self._esu
        if self._scr['loading']:
            return
        outs = es.query()
        direction = self.scr_dir.currentData() or 'right'
        # A mode card gives the recommended picture of each screen; the rows
        # below ("Apply resolution and turn") are for own choices.
        self.show_status(_('Changing the screens…'))

        def done(ok, msg):
            if ok:
                self.show_status(_('Saved: these screens get this picture every time.'))
            elif msg == 'undone':
                self.show_status(_('The screens are back as they were.'))
            else:
                self.show_status(_('The screens could not be changed: {m}').replace('{m}', msg[:160]), error=True)
            QTimer.singleShot(400, lambda: self.screens_refresh())
        esu.apply_mode(mode, direction, None, None, confirm=None, parent=self, outputs=outs, done=done)
        QTimer.singleShot(1500, lambda: self.screens_refresh())

    def screens_apply_rows(self):
        es = self._es
        outs = es.query()
        mode = es.current_mode_name(outs) or ('extend' if len(es.connected(outs)) >= 2 else 'internal')
        if mode == 'mirror':
            return
        choices, primary = self.screens_choices()
        direction = self.scr_dir.currentData() or 'right'

        def done(ok, msg):
            if ok:
                self.show_status(_('Saved: these screens get this picture every time.'))
            elif msg == 'undone':
                self.show_status(_('The screens are back as they were.'))
            else:
                self.show_status(_('The screens could not be changed: {m}').replace('{m}', msg[:160]), error=True)
            QTimer.singleShot(400, lambda: self.screens_refresh())
        self._esu.apply_mode(mode, direction, choices, primary, confirm=True, parent=self, outputs=outs, done=done)

    def screens_on_connect_changed(self, _i):
        if self._scr['loading']:
            return
        es = self._es
        data = es.read_config(); data['on_connect'] = self.scr_on_connect.currentData() or 'ask'
        es.save_config(data)
        self.show_status(_('Saved.'))
