#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Eduka-Settings → Eduka-Norra (Edukasaun Desktop Suite 1.1.29).

Five tabs: Eduka-Norra (on or off, the look, opening and hiding, the closed
notch, notifications, a backup), Modules (the tabs and the quick switches of
the Dashboard), Features (the settings of each module), Religion (1.2.7)
and Buddy & more (the Buddy, Snap Zones and the Dock). The controls are made
from eduka_notch.OPTIONS; every change is saved at once in panel.json
("notch") and Eduka-Panel follows it without a restart. The Claude API key
is kept apart, in a file only the account can read.
"""
import os
import shutil
from pathlib import Path

from PyQt5.QtCore import QProcess, QRectF, QSize, Qt, QTime, QTimer
from PyQt5.QtGui import QColor, QFont, QFontMetrics, QIcon, QLinearGradient, QPainter, QPainterPath, QPalette, QPen, QPixmap
from PyQt5.QtWidgets import (QCheckBox, QColorDialog, QComboBox, QFileDialog, QGridLayout, QHBoxLayout, QLabel,
                             QLineEdit, QListWidget, QListWidgetItem, QPlainTextEdit, QPushButton, QSpinBox, QTimeEdit,
                             QSlider, QVBoxLayout, QWidget)

from eduka_common import _, get_icon, hardware_tier, read_panel_config, save_panel_config

UI = None          # eduka_settings_ext.UI, set by eduka-settings

MODULE_HINTS = {
    'dashboard': 'The time, quick switches and the favorites of Eduka-Desktop',
    'music': 'The song playing, its picture and synced lyrics',
    'radio': 'Internet radio stations',
    'calendar': 'The agenda of the Action Center and school calendars',
    'todo': 'To-dos in everyday words, with reminders',
    'notes': 'Notes and flashcards for studying',
    'world': 'Clocks of other places and a meeting planner',
    'teleprompter': 'A script that scrolls under the notch',
    'currency': 'Money in another currency (50rb, 1,5jt)',
    'progress': 'How much of the day, week, month and year has passed',
    'timer': 'Class timer, Pomodoro and stopwatch',
    'health': 'Water, breaks, eye rests and breathing',
    'screentime': 'Time at the computer, per program',
    'away': 'Lock, sleep or shut down when nobody uses the computer',
    'ai': 'Ask Claude or a model of the school (Ollama)',
    'translate': 'Translate texts into Tetun and other languages',
    'shelf': 'Files dropped on the notch; smaller photos, videos and PDFs',
    'phone': 'Files and text from a phone in the same Wi-Fi (a QR code)',
    'grab': 'Copy the text of anything on the screen',
    'bookmarks': 'Web links in groups',
    'control': 'Opens Eduka-Settings',
    'network': 'Wi-Fi networks and Bluetooth devices',
    'notifications': 'The notifications and Do Not Disturb',
    'system': 'Processor, temperature, memory, disk and battery',
    'weather': 'The weather now and the next days',
    # 1.2.7 (Eduka-Norra)
    'apps': 'The programs you choose for Eduka-Norra',
    'folder': 'The home folder, its folders and USB drives',
    'faith': 'The religion chosen in the Religion tab',
    'aiusage': 'What Claude Code, Codex and the AI chat used',
    'claudecode': 'Permission requests and finished work of Claude Code',
    'github': 'Pull requests that wait for your review',
    'edukasaun': 'The learning programs, by class level',
    'buddy': 'Talk with the Buddy',
}

TEXT = {
    'style': 'Style', 'color': 'Color', 'position': 'Place', 'size': 'Size',
    'animations': 'Animations (opening, tabs, notifications, the moving weather and warnings, confetti)',
    'open_on': 'Opens', 'autohide': 'Hides by itself', 'autohide_programs': 'Hidden in front of',
    'hide_fullscreen': 'Step aside while a program fills the screen (videos, presentations)',
    'left': 'Left side', 'right': 'Right side', 'show_music': 'A small wave while music plays',
    'song_under': 'The song playing runs inside the notch',
    'ticker': 'When nothing plays: warnings, new notifications, the next event, to-do and holiday, the weather '
              'and a greeting run inside the notch',
    'lyrics_closed': 'The line of the lyrics instead of the name of the song',
    'show_timer': 'The countdown of a running timer (instead of the right side)',
    'notifications': 'Show new notifications in Eduka-Norra for a moment (instead of the corner)',
    'notify_seconds': 'Shown for', 'notify_stack': 'At most',
    'hud': 'Volume, microphone and touchpad changes show in the notch',
    'flag': 'A small flag of the country of the internet connection',
    'ip': 'The internet address beside the flag (dashboard, Wi-Fi page and the menu of the notch)',
    'greetings': 'Good morning, good day, good afternoon and good evening, with the date and the weather',
    'holidays': 'The national holidays of the country in the calendar',
    'edu_news': 'Education news once a day: discoveries, inventors, climate and the days of the world',
    'lyrics': 'Synced lyrics that follow the song (Lyrica or LRCLIB, internet)', 'visualizer': 'A moving visualizer',
    'art_glow': 'A glow in the colors of the album picture', 'radio_country': 'Stations of (country code)',
    'calendars': 'Calendars (ICS)', 'event_remind': 'Remind before an event',
    'todo_remind': 'Remind when a to-do is due', 'todo_autotick': 'Tick a to-do by itself when its time has passed',
    'hourly_chime': 'A soft chime every hour',
    'currency_from': 'From', 'currency_to': 'To', 'currency_auto': 'Fetch the rates once a day by itself',
    'prompter_speed': 'Speed', 'prompter_size': 'Letter size',
    'timer_minutes': 'Class timer', 'pomodoro_work': 'Pomodoro work', 'pomodoro_break': 'Pomodoro break',
    'chime': 'Ring a chime when a timer ends',
    'water_every': 'Drink water every', 'water_goal': 'Glasses a day', 'break_every': 'Stand up every',
    'eyes': 'Rest the eyes every 20 minutes (20-20-20)',
    'away_minutes': 'After', 'away_action': 'Then', 'shutdown_time': 'Every day at', 'shutdown_action': 'Then',
    'ai_provider': 'AI', 'ai_model': 'Claude model', 'ollama_url': 'Ollama address', 'ollama_model': 'Ollama model',
    'translate_to': 'Translate into', 'phone_folder': 'Files from a phone go to',
    'weather_days': 'Days of forecast', 'system_summary': 'A summary of the computer every',
    'snap': 'Snap Zones: drag a window to the notch to arrange it',
    'buddy': 'Show the Buddy near the notch', 'buddy_kind': 'Animal', 'buddy_color': 'Color', 'buddy_size': 'Size',
    'buddy_sleep': 'Dozes after',
    # 1.2.7
    'lyrics_netease': 'Also NetEase Cloud Music when Lyrica and LRCLIB have no lyrics (many Asian songs)',
    'panel_network': 'Wi-Fi and Bluetooth also in Eduka-Panel (they are in Eduka-Norra)',
    'notify_colors': 'Notifications in the color of their program (WhatsApp green, Gmail red …)',
    'calendar_desktop': 'Reminders also as notifications of the desktop',
    'holiday_remind': 'Remind a day before a holiday or holy day',
    'github_remind': 'Tell me when a pull request waits for my review',
    'claude_notify': 'Show what Claude Code asks or finished',
    'bedtime': 'Bedtime',
    'openai_model': 'ChatGPT model', 'gemini_model': 'Gemini model', 'compatible_url': 'Server address',
    'compatible_model': 'Model',
    'faith_remind': 'Remind me of the prayer and worship times',
    'faith_sound': 'With a sound (the chime, or the call to prayer chosen below)',
    'faith_online': 'The verse of the day in the language of the desktop, from open services when online',
    'prayer_method': 'Way of reckoning', 'asr_school': 'Asr', 'hijri_adjust': 'Hijri calendar correction',
    'faith_remind_minutes': 'Remind before', 'faith_service': 'Sunday Mass or service',
}

SLOT_SAMPLES = {'clock': '09:41', 'date': 'Mon 30', 'weather': '29°', 'event': '08:00',
                'task': '☐ 2', 'temperature': '48°C', 'cpu': '12%', 'memory': '41%', 'disk': '28 GB', 'wifi': 'Wi-Fi',
                'progress': '62%', 'world': 'Dili 09:41', 'screentime': '2 h', 'none': ''}


def notch_preview(cfg, accent='#3b87d4', w=300, h=170):
    """A screen with Eduka-Norra at the top as `cfg` sets it."""
    pix = QPixmap(w, h); pix.fill(Qt.transparent)
    p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    screen = QRectF(4, 4, w - 8, h - 8)
    g = QLinearGradient(0, 0, w, h); g.setColorAt(0, QColor('#cfe3f5')); g.setColorAt(1, QColor('#8fb7de'))
    p.setPen(QPen(QColor('#5d7390'), 2)); p.setBrush(g); p.drawRoundedRect(screen, 12, 12)
    p.setPen(Qt.NoPen); p.setBrush(QColor(255, 255, 255, 220)); p.drawRoundedRect(QRectF(26, 58, w * 0.5, h * 0.40), 8, 8)
    p.setBrush(QColor(255, 255, 255, 235)); p.drawRoundedRect(QRectF(18, h - 30, w - 36, 16), 8, 8)
    if not cfg.get('enabled'):
        p.setPen(QColor('#34495e')); f = QFont(); f.setPixelSize(13); f.setBold(True); p.setFont(f)
        p.drawText(QRectF(screen.x(), screen.y() + 8, screen.width(), 24), Qt.AlignCenter, _('Off'))
        p.end()
        return pix
    k = {'small': 0.86, 'normal': 1.0, 'large': 1.18}.get(cfg.get('size'), 1.0)
    running = cfg.get('song_under') or cfg.get('ticker')
    nw, nh = (196 if running else 124) * k, 21 * k          # 1.2.3: the running text is inside
    attached = cfg.get('position') == 'attached'
    x = screen.center().x() - nw / 2; y = screen.top() + (0 if attached else 5)
    style = cfg.get('style')
    bg = {'black': QColor('#0b0b0c'), 'color': QColor(cfg.get('color') or '#1f2937'), 'glass': QColor(18, 22, 28, 215),
          'frosted': QColor(238, 243, 249, 230), 'liquid': QColor(250, 252, 255, 225)}.get(style, QColor('#fcfdff'))
    try:
        bg.setAlpha(int(bg.alpha() * max(30, min(100, int(cfg.get('opacity', 100)))) / 100))   # 1.2.2
    except (TypeError, ValueError):
        pass
    text = QColor('#f2f2f2') if bg.lightness() < 140 else QColor('#1c2b33')
    path = QPainterPath(); r = QRectF(x, y, nw, nh); rad = nh / 2
    if attached:
        path.moveTo(r.left(), r.top()); path.lineTo(r.right(), r.top()); path.lineTo(r.right(), r.bottom() - rad)
        path.quadTo(r.right(), r.bottom(), r.right() - rad, r.bottom()); path.lineTo(r.left() + rad, r.bottom())
        path.quadTo(r.left(), r.bottom(), r.left(), r.bottom() - rad); path.closeSubpath()
    else:
        path.addRoundedRect(r, rad, rad)
    p.fillPath(path, bg)
    if style != 'black':
        p.setPen(QPen(QColor(255, 255, 255, 150) if style in ('liquid', 'frosted') else QColor(0, 0, 0, 40), 1)); p.drawPath(path)
    f = QFont(); f.setPixelSize(int(9 * k) + 1); f.setBold(True); p.setFont(f); p.setPen(text)
    left = _(SLOT_SAMPLES.get(cfg.get('left'), '09:41'))
    right = _(SLOT_SAMPLES.get(cfg.get('right'), ''))
    p.drawText(QRectF(x + 9 * k, y, nw / 2, nh), Qt.AlignVCenter | Qt.AlignLeft, left)
    if cfg.get('show_timer'):
        right = '04:59'; p.setPen(QColor(accent))
    p.drawText(QRectF(x + nw / 2, y, nw / 2 - 9 * k, nh), Qt.AlignVCenter | Qt.AlignRight, right)
    if cfg.get('show_music'):
        p.setPen(Qt.NoPen); p.setBrush(QColor(accent))
        bx = x + 9 * k + p.fontMetrics().horizontalAdvance(left) + 6 * k
        for i, lv in enumerate((0.5, 0.9, 0.65, 0.35)):
            bh = nh * 0.45 * lv
            p.drawRoundedRect(QRectF(bx + i * 3.4 * k, y + nh * 0.72 - bh, 2.2 * k, bh), 1, 1)
    if running:
        # 1.2.3: the song (or the line of its lyrics) or the news of the day
        # run between the left and the right side.
        sample = ('Ita nia liras…' if cfg.get('lyrics_closed') else 'Kantiga — Lafa') if cfg.get('song_under') \
            else 'Dili: 29 °C, ' + _('Partly cloudy').lower()
        f.setPixelSize(int(8 * k) + 1); f.setBold(True); p.setFont(f); p.setPen(text)
        mr = QRectF(x + nw * 0.30, y, nw * 0.44, nh)
        p.drawText(mr, Qt.AlignCenter, p.fontMetrics().elidedText(sample, Qt.ElideRight, int(mr.width())))
    p.end()
    return pix


def buddy_preview(kind, color, size=92):
    pix = QPixmap(size, size); pix.fill(Qt.transparent)
    try:
        from PyQt5.QtCore import QPointF
        import eduka_notch_extras as ex
        p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
        ex.paint_buddy(p, QRectF(0, 0, size, size), kind, color, QPointF(0.4, 0.3))
        p.end()
    except Exception:
        pass
    return pix


class OnOffSwitch(QCheckBox):
    """The On/Off switch of Eduka-Norra (1.2.1): a track with a knob and
    "On" or "Off" in it, the text beside it. It is a check box underneath
    (keyboard, screen readers, the toggled signal)."""
    TRACK_H = 32

    def __init__(self, text, parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandCursor)
        f = QFont(self.font()); f.setBold(True); f.setPointSizeF(max(10.0, f.pointSizeF() * 1.12)); self.setFont(f)

    def _word_font(self):
        f = QFont(self.font()); f.setPixelSize(12); f.setBold(True)
        return f

    def track_width(self):
        """Wide enough for "On" and "Off" in every language (Desligado)."""
        fm = QFontMetrics(self._word_font())
        word = max(fm.horizontalAdvance(_('On')), fm.horizontalAdvance(_('Off')))
        return max(78, word + (self.TRACK_H - 6) + 22)

    def sizeHint(self):
        fm = QFontMetrics(self.font())
        return QSize(self.track_width() + 14 + fm.horizontalAdvance(self.text()) + 6,
                     max(self.TRACK_H + 8, fm.height() + 10))

    def minimumSizeHint(self):
        return QSize(self.track_width() + 20, self.TRACK_H + 8)

    def hitButton(self, pos):
        return self.rect().contains(pos)

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.TextAntialiasing)
        on = self.isChecked()
        try:
            from eduka_common import theme_accent
            accent = QColor(theme_accent() or '#3b87d4')
        except Exception:
            accent = QColor('#3b87d4')
        track = QRectF(1, (self.height() - self.TRACK_H) / 2, self.track_width(), self.TRACK_H)
        color = QColor(accent) if on else QColor('#98a2ae')
        if not self.isEnabled():
            color.setAlpha(110)
        p.setPen(Qt.NoPen); p.setBrush(color)
        p.drawRoundedRect(track, track.height() / 2, track.height() / 2)
        if self.hasFocus():
            p.setPen(QPen(accent.darker(130), 2)); p.setBrush(Qt.NoBrush)
            p.drawRoundedRect(track.adjusted(-2, -2, 2, 2), track.height() / 2 + 2, track.height() / 2 + 2)
        d = track.height() - 6
        knob = QRectF(track.right() - d - 3 if on else track.left() + 3, track.top() + 3, d, d)
        p.setPen(Qt.NoPen); p.setBrush(QColor('#ffffff')); p.drawEllipse(knob)
        p.setFont(self._word_font()); p.setPen(QColor('#ffffff'))
        word = QRectF(track.left() + 6, track.top(), knob.left() - track.left() - 6, track.height()) if on else \
            QRectF(knob.right(), track.top(), track.right() - knob.right() - 4, track.height())
        p.drawText(word, Qt.AlignCenter, _('On') if on else _('Off'))
        p.setFont(self.font()); p.setPen(self.palette().color(QPalette.WindowText))
        p.drawText(QRectF(track.right() + 14, 0, self.width() - track.right() - 14, self.height()),
                   Qt.AlignVCenter | Qt.AlignLeft, self.text())


class NotchPages:
    """Mixin of the Settings window: the four tabs of Eduka-Norra."""

    # ------------------------------------------------------------ the controls
    def _nt_setup(self):
        if getattr(self, '_nt_widgets', None) is not None:
            return
        import eduka_notch as en
        import eduka_notch_data as nd
        self._en, self._nd = en, nd
        self._nt_widgets = {}; self._nt_refs = {}; self._nt_loading = False
        self._nt_cfg = self._nt_current()
        self._nt_timer = QTimer(self); self._nt_timer.setSingleShot(True); self._nt_timer.timeout.connect(self._nt_save)

    def _nt_current(self):
        return self._en.notch_config(read_panel_config().get('notch'), light=hardware_tier() == 'light')

    def _nt_register(self, key, get, put, signal):
        self._nt_widgets[key] = (get, put)
        self._nt_loading = True
        try:
            put(self._nt_cfg[key])
        finally:
            self._nt_loading = False
        signal.connect(self._nt_changed)

    def _nt_check(self, key, text=None):
        box = QCheckBox(text or TEXT[key]); box.setProperty('eduka_no_live', True)
        self._nt_register(key, box.isChecked, box.setChecked, box.toggled)
        self._nt_refs[key] = box
        return box

    def _nt_switch(self):
        """The On/Off switch of Eduka-Norra at the top of each tab (1.2.1);
        every switch shows the same state."""
        sw = OnOffSwitch(_('Show Eduka-Norra at the top of the screen')); sw.setProperty('eduka_no_live', True)
        switches = self._nt_refs.setdefault('switches', [])
        switches.append(sw)
        if 'enabled' not in self._nt_widgets:
            self._nt_on = bool(self._nt_cfg['enabled'])

            def put(value):
                self._nt_on = bool(value)
                for other in list(self._nt_refs.get('switches', [])):
                    try:
                        other.blockSignals(True); other.setChecked(self._nt_on); other.blockSignals(False)
                    except RuntimeError:                 # its page is gone
                        self._nt_refs['switches'].remove(other)
            self._nt_widgets['enabled'] = (lambda: self._nt_on, put)
        sw.setChecked(self._nt_on)

        def toggled(value):
            self._nt_widgets['enabled'][1](value)
            self._nt_changed()
        sw.toggled.connect(toggled)
        return sw

    def _nt_combo(self, key, choices=None):
        box = QComboBox(); box.setProperty('eduka_no_live', True)
        for k, text in (choices if choices is not None else self._en.OPTIONS[key][2]):
            box.addItem(_(text), k)
        self._nt_register(key, box.currentData, lambda v, b=box: b.setCurrentIndex(max(0, b.findData(v))),
                          box.currentIndexChanged)
        self._nt_refs[key] = box
        return box

    def _nt_spin(self, key, suffix='min', off=False):
        lo, hi = self._en.OPTIONS[key][2]
        s = QSpinBox(); s.setRange(lo, hi); s.setSuffix(' ' + _(suffix) if suffix else ''); s.setFixedWidth(150)
        s.setProperty('eduka_no_live', True)
        if off and lo == 0:
            s.setSpecialValueText(_('Off'))
        self._nt_register(key, s.value, s.setValue, s.valueChanged)
        self._nt_refs[key] = s
        return s

    def _nt_opacity(self):
        """How solid the notch is, 30-100 % (1.2.2); text stays readable."""
        box = QWidget(); row = QHBoxLayout(box); row.setContentsMargins(0, 0, 0, 0); row.setSpacing(8)
        s = QSlider(Qt.Horizontal); s.setRange(30, 100); s.setSingleStep(5); s.setPageStep(10)
        s.setProperty('eduka_no_live', True); s.setAccessibleName(_('See-through')); s.setMinimumWidth(160)
        value = QLabel('100 %'); value.setMinimumWidth(48)
        s.valueChanged.connect(lambda v: value.setText(f'{v} %'))
        row.addWidget(s, 1); row.addWidget(value)
        hint = UI.hint_label('100 % is solid. Without the compositor (Eduka-Low-Theme) it is always solid.')
        wrap = QWidget(); col = QVBoxLayout(wrap); col.setContentsMargins(0, 0, 0, 0); col.setSpacing(2)
        col.addWidget(box); col.addWidget(hint)
        self._nt_register('opacity', s.value, s.setValue, s.valueChanged)
        self._nt_refs['opacity'] = s
        return wrap

    def _nt_time(self, key):
        """A time of day that can be off (1.2.7: bedtime)."""
        row = QWidget(); lay = QHBoxLayout(row); lay.setContentsMargins(0, 0, 0, 0)
        on = QCheckBox(_('On')); at = QTimeEdit(); at.setDisplayFormat('HH:mm'); at.setFixedWidth(100)
        for w in (on, at):
            w.setProperty('eduka_no_live', True)

        def get():
            return at.time().toString('HH:mm') if on.isChecked() else ''

        def put(value):
            on.setChecked(bool(value)); at.setEnabled(bool(value))
            if value:
                at.setTime(QTime.fromString(value, 'HH:mm'))
        self._nt_register(key, get, put, _Many([on], 'toggled'))
        at.timeChanged.connect(self._nt_changed); on.toggled.connect(at.setEnabled)
        lay.addWidget(on); lay.addWidget(at); lay.addStretch(1)
        return row

    def _nt_line(self, key, placeholder=''):
        e = QLineEdit(); e.setProperty('eduka_no_live', True)
        if placeholder:
            e.setPlaceholderText(placeholder)
        self._nt_register(key, lambda: e.text().strip(), e.setText, e.editingFinished)
        self._nt_refs[key] = e
        return e

    def _nt_changed(self, *_a):
        if self._nt_loading:
            return
        self._nt_timer.start(350)

    def _nt_values(self):
        raw = dict(read_panel_config().get('notch') or {})
        for key, (get, _put) in list(self._nt_widgets.items()):
            try:
                raw[key] = get()
            except RuntimeError:                       # its page is gone
                self._nt_widgets.pop(key, None)
        # 1.2.8: these controls show the settings after the changes of a new
        # version (fewer tabs on), so what is saved needs no change again.
        raw['modules_version'] = self._en.OPTIONS['modules_version'][0]
        return raw

    def _nt_save(self):
        raw = self._nt_values()
        cfg = self._en.notch_config(raw, light=hardware_tier() == 'light')
        if not cfg['modules']:
            cfg['modules'] = ['dashboard']
            box = self._nt_refs.get('mod:dashboard')
            if box is not None:
                self._nt_loading = True; box.setChecked(True); self._nt_loading = False
        save_panel_config({'notch': cfg})
        self._nt_cfg = cfg
        self._nt_follow(cfg)
        self.show_status(_('Saved: Eduka-Norra changes at once.') if cfg['enabled'] else _('Saved: Eduka-Norra is off.'))

    def _nt_load(self, cfg):
        """Show these settings in every control made so far."""
        self._nt_cfg = cfg
        self._nt_loading = True
        try:
            for key, (_get, put) in list(self._nt_widgets.items()):
                try:
                    put(cfg[key])
                except RuntimeError:
                    self._nt_widgets.pop(key, None)
        finally:
            self._nt_loading = False
        self._nt_follow(cfg)

    def _nt_follow(self, cfg):
        """Controls that depend on others; the pictures."""
        def alive(key):
            w = self._nt_refs.get(key)
            try:
                return w if w is not None and w.objectName() is not None else None
            except RuntimeError:
                return None
        on = cfg['enabled']
        for key in ('style', 'position', 'size', 'open_on', 'autohide', 'left', 'right', 'try', 'layer', 'opacity'):
            w = alive(key)
            if w is not None:
                w.setEnabled(on)
        w = alive('color_button')
        if w is not None:
            w.setEnabled(on and cfg['style'] == 'color'); self._nt_paint_color(cfg['color'])
        w = alive('autohide_programs')
        if w is not None:
            w.setEnabled(cfg['autohide'] == 'programs')
        w = alive('lyrics_closed')
        if w is not None:
            w.setEnabled(cfg['song_under'])
        for key in ('notify_seconds', 'notify_stack'):
            w = alive(key)
            if w is not None:
                w.setEnabled(cfg['notifications'])
        for service in ('claude', 'ollama', 'openai', 'gemini', 'compatible', 'copilot', 'deepseek', 'grok'):
            for w in self._nt_refs.get(service + '_rows', []):
                w.setVisible(cfg['ai_provider'] == service)
        for key in ('buddy_kind', 'buddy_color', 'buddy_size', 'buddy_sleep'):
            w = alive(key)
            if w is not None:
                w.setEnabled(cfg['buddy'])
        w = alive('buddy_pic')
        if w is not None:
            w.setPixmap(buddy_preview(cfg['buddy_kind'], cfg['buddy_color']))
        w = alive('pic')
        if w is not None:
            w.setPixmap(notch_preview(cfg, self._nt_accent(), w.width(), w.height()))

    def _nt_accent(self):
        try:
            from eduka_common import theme_accent
            return theme_accent() or '#3b87d4'
        except Exception:
            return '#3b87d4'

    # ------------------------------------------------------------ tab 1: Eduka-Norra
    def page_notch(self):
        self._nt_setup()
        p = UI.Page('Eduka-Norra', 'A small pill at the top of the screen: the time, a class timer, the music, '
                    'notifications and more than 30 tabs at hand. Point at it or click it; Super+Alt+N opens it.')
        c = p.v
        # 1.2.1: the On/Off switch first, across the card.
        c.addWidget(self._nt_switch())
        top = QHBoxLayout(); top.setSpacing(18)
        pic = QLabel(); pic.setFixedSize(250, 142); top.addWidget(pic, 0, Qt.AlignTop); self._nt_refs['pic'] = pic
        side = QVBoxLayout(); side.setSpacing(8)
        side.addWidget(UI.hint_label('It follows the theme of Eduka-Desktop and works with the Action Center '
                                     '(its button there shows or hides it), the agenda, Do Not Disturb, the sound, '
                                     'the brightness and the notifications of Eduka-Panel.'))
        side.addWidget(UI.hint_label('Eduka-Norra starts switched off. Switch it on here when it is needed; '
                                     'the Eduka-Norra button of the Action Center does the same.'))
        buttons = QHBoxLayout()
        try_btn = QPushButton(get_icon('eduka-norra', 'video-display'), ' ' + _('Open Eduka-Norra'))
        try_btn.clicked.connect(self._nt_open); self._nt_refs['try'] = try_btn
        reset = QPushButton(get_icon('edit-undo', 'view-refresh'), ' ' + _('Default settings'))
        reset.clicked.connect(self._nt_reset)
        buttons.addWidget(try_btn); buttons.addWidget(reset); buttons.addStretch(1)
        side.addLayout(buttons); side.addStretch(1)
        top.addLayout(side, 1); c.addLayout(top)

        look = p.new_card('Look')
        f = UI.form()
        f.addRow('Style:', self._nt_combo('style'))
        color_row = QHBoxLayout()
        color_btn = QPushButton(); color_btn.setFixedSize(46, 26); color_btn.clicked.connect(self._nt_pick_color)
        self._nt_refs['color_button'] = color_btn
        self._nt_widgets['color'] = (lambda: self._nt_cfg.get('color', '#1f2937'), lambda v: self._nt_paint_color(v))
        color_row.addWidget(color_btn); color_row.addWidget(UI.hint_label('For the style "An own color".')); color_row.addStretch(1)
        f.addRow('Color:', color_row)
        f.addRow('Place:', self._nt_combo('position'))
        f.addRow('Size:', self._nt_combo('size'))
        f.addRow('See-through:', self._nt_opacity())
        look.addLayout(f)
        look.addWidget(self._nt_check('animations'))
        look.addWidget(self._nt_check('flag'))
        look.addWidget(self._nt_check('ip'))
        look.addWidget(UI.hint_label('"The theme of Eduka-Desktop" follows Appearance: light, dark, Liquid Glass or '
                                     'Transparan. Without the compositor (Eduka-Low-Theme) every style is drawn solid.'))

        opening = p.new_card('Opening and hiding')
        f = UI.form()
        f.addRow('Opens:', self._nt_combo('open_on'))
        f.addRow('Programs:', self._nt_combo('layer'))
        f.addRow('Hides by itself:', self._nt_combo('autohide'))
        f.addRow('Hidden in front of:', self._nt_line('autohide_programs', 'vlc, libreoffice-impress'))
        f.addRow('', UI.hint_label('Names of programs, separated by commas (with "While chosen programs are in front").'))
        opening.addLayout(f)
        opening.addWidget(self._nt_check('hide_fullscreen'))
        opening.addWidget(UI.hint_label('A class timer that ends still shows over a presentation, so the class sees '
                                        'it. A double right-click tucks the notch away; a click brings it back.'))

        closed = p.new_card('Closed notch')
        f = UI.form()
        f.addRow('Left side:', self._nt_combo('left'))
        f.addRow('Right side:', self._nt_combo('right'))
        closed.addLayout(f)
        for key in ('show_music', 'song_under', 'lyrics_closed', 'ticker', 'show_timer'):
            closed.addWidget(self._nt_check(key))

        notes = p.new_card('Notifications and keys')
        notes.addWidget(self._nt_check('notifications'))
        f = UI.form()
        f.addRow('Shown for:', _left(self._nt_spin('notify_seconds', 's')))
        f.addRow('At most:', _left(self._nt_spin('notify_stack', '')))
        f.addRow('', UI.hint_label('Notifications below each other. While Eduka-Norra shows them, the corner of '
                                   'Eduka-Panel stays empty (never twice); all of them stay in the history of '
                                   'Eduka-Panel.'))
        notes.addLayout(f)
        notes.addWidget(self._nt_check('notify_colors'))
        notes.addWidget(self._nt_check('hud'))
        notes.addWidget(self._nt_check('panel_network'))
        notes.addWidget(UI.hint_label('While Eduka-Norra is on, Wi-Fi and Bluetooth are in its Wi-Fi & Bluetooth tab and '
                                      'Eduka-Panel leaves out their icons (unless this is on).'))

        keep = p.new_card('Backup')
        row = QHBoxLayout()
        save = QPushButton(get_icon('document-save', 'document-save-as'), ' ' + _('Save a backup…'))
        save.clicked.connect(self._nt_backup)
        load = QPushButton(get_icon('document-open', 'folder-open'), ' ' + _('Restore a backup…'))
        load.clicked.connect(self._nt_restore)
        row.addWidget(save); row.addWidget(load); row.addStretch(1)
        keep.addLayout(row)
        keep.addWidget(UI.hint_label('One file with the settings, the to-dos, notes, bookmarks, radio stations and '
                                     'the shelf; the Claude key is never in it.'))
        keep.addWidget(UI.hint_label('The idea comes from Poni by Alim AJ (poni.web.id), a notch for Windows. '
                                     'Eduka-Norra is written for Eduka-Desktop and runs inside Eduka-Panel.'))
        self._nt_follow(self._nt_cfg)
        return p.finish()

    def _nt_paint_color(self, value):
        btn = self._nt_refs.get('color_button')
        if btn is None:
            return
        try:
            c = QColor(value)
            btn.setStyleSheet(f'QPushButton{{background:{c.name()};border:1px solid rgba(0,0,0,60);border-radius:8px;}}')
            btn.setToolTip(c.name())
        except RuntimeError:
            pass

    def _nt_pick_color(self):
        c = QColorDialog.getColor(QColor(self._nt_cfg.get('color', '#1f2937')), self, _('Color of Eduka-Norra'))
        if c.isValid():
            self._nt_cfg['color'] = c.name(); self._nt_paint_color(c.name()); self._nt_changed()

    def _nt_open(self):
        import subprocess
        if shutil.which('eduka-shortcut'):
            subprocess.Popen(['eduka-shortcut', 'notch'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def _nt_reset(self):
        # The other settings go back to their defaults; on or off stays.
        cfg = self._en.notch_config({'enabled': bool(self._nt_cfg.get('enabled'))}, light=hardware_tier() == 'light')
        save_panel_config({'notch': cfg})
        self._nt_load(cfg)
        self.show_status(_('Eduka-Norra has its default settings again.'))

    def _nt_backup(self):
        path, _f = QFileDialog.getSaveFileName(self, _('Save a backup of Eduka-Norra'),
                                               str(Path.home()/'Eduka-Norra-backup.json'), 'JSON (*.json)')
        if not path:
            return
        ok = self._nd.write_json(path, self._nd.backup(self._nt_current()))
        self.show_status(_('Backup saved.') if ok else _('The backup could not be saved.'), error=not ok)

    def _nt_restore(self):
        path, _f = QFileDialog.getOpenFileName(self, _('Restore a backup of Eduka-Norra'), str(Path.home()), 'JSON (*.json)')
        if not path:
            return
        try:
            too_big = os.path.getsize(path) > 8 * 1024 * 1024
        except OSError:
            too_big = True
        settings = None if too_big else self._nd.restore(self._nd.read_json(path, {}))
        if settings is None:
            self.show_status(_('This file is no backup of Eduka-Norra.'), error=True); return
        cfg = self._en.notch_config(settings, light=hardware_tier() == 'light')
        save_panel_config({'notch': cfg})
        self._nt_load(cfg)
        self.show_status(_('The backup is back.'))

    # ------------------------------------------------------------ tab 2: modules
    def page_notch_modules(self):
        self._nt_setup()
        en = self._en
        p = UI.Page('Modules', 'Each module is a tab of the open notch. Switch on what you need; the others stay '
                    'hidden and use nothing.')
        c = p.v
        c.addWidget(self._nt_switch())
        boxes = {}

        def get():
            return [k for k, *_r in en.MODULES if boxes[k].isChecked()]

        def put(value):
            for k, box in boxes.items():
                box.setChecked(k in value)
        first = True
        for group in en.GROUPS:
            lay = c if first else p.new_card(group)
            if first:
                t = QLabel(group); t.setObjectName('cardTitle'); lay.addWidget(t); first = False
            grid = QGridLayout(); grid.setHorizontalSpacing(18); grid.setVerticalSpacing(8)
            mods = [m for m in en.MODULES if m[3] == group]
            for i, (key, title, icon, _g, _on) in enumerate(mods):
                box = QCheckBox(_(title).replace('&', '&&')); box.setIcon(get_icon(icon, 'applications-other'))
                box.setProperty('eduka_no_live', True)
                box.setToolTip(MODULE_HINTS.get(key, ''))
                cell = QVBoxLayout(); cell.setSpacing(0); cell.addWidget(box)
                cell.addWidget(UI.hint_label(MODULE_HINTS.get(key, '')))
                grid.addLayout(cell, i // 2, i % 2)
                boxes[key] = box; self._nt_refs['mod:' + key] = box
            lay.addLayout(grid)
        self._nt_widgets['modules'] = (get, put)
        self._nt_loading = True; put(self._nt_cfg['modules']); self._nt_loading = False
        for box in boxes.values():
            box.toggled.connect(self._nt_changed)

        quick = p.new_card('Quick switches of the Dashboard')
        toggles = {}
        grid = QGridLayout(); grid.setHorizontalSpacing(18); grid.setVerticalSpacing(6)
        for i, (key, title) in enumerate(en.TOGGLES):
            box = QCheckBox(title); box.setProperty('eduka_no_live', True); toggles[key] = box
            grid.addWidget(box, i // 4, i % 4)
        quick.addLayout(grid)
        self._nt_register('dash_toggles', lambda: [k for k, _t in en.TOGGLES if toggles[k].isChecked()],
                          lambda v: [b.setChecked(k in v) for k, b in toggles.items()], _Many(toggles.values()))
        quick.addWidget(UI.hint_label('The same switches as the Action Center: they change the same settings.'))
        return p.finish()

    # ------------------------------------------------------------ tab 3: features
    def page_notch_features(self):
        self._nt_setup()
        nd = self._nd
        p = UI.Page('Features', 'The settings of the modules. A module that is off keeps its settings.')
        c = p.v
        c.addWidget(self._nt_switch())
        t = QLabel(_('Music')); t.setObjectName('cardTitle'); c.addWidget(t)
        for key in ('lyrics', 'lyrics_netease', 'visualizer', 'art_glow'):
            c.addWidget(self._nt_check(key))
        f = UI.form()
        f.addRow('Lyrica server:', self._nt_line('lyrics_server', 'http://127.0.0.1:9999'))
        f.addRow('', UI.hint_label('Optional: the address of a Lyrica lyrics server (github.com/Wilooper/Lyrica) of '
                                   'the school or this computer. Empty: one on this computer is used when it runs, '
                                   'otherwise LRCLIB. The song name and artist are sent; nothing else.'))
        country = self._nt_line('radio_country', 'TL'); country.setMaxLength(2); country.setFixedWidth(80)
        f.addRow('Radio stations of:', _left(country))
        f.addRow('', UI.hint_label('Two letters: TL Timor-Leste, ID Indonesia, PT Portugal, AU Australia … '
                                   '(Radio Browser, internet).'))
        c.addLayout(f)

        cal = p.new_card('Calendar and to-do')
        f = UI.form()
        links = QPlainTextEdit(); links.setFixedHeight(76); links.setProperty('eduka_no_live', True)
        links.setPlaceholderText('https://calendar.google.com/calendar/ical/…/basic.ics')
        self._nt_register('calendars', lambda: links.toPlainText().strip(), links.setPlainText, links.textChanged)
        f.addRow('Calendars (ICS):', links)
        f.addRow('', UI.hint_label('One link per line (Google, Outlook or the school). They are read again every 30 '
                                   'minutes; the agenda of the Action Center is always there.'))
        f.addRow('Remind before an event:', _left(self._nt_spin('event_remind', 'min', off=True)))
        cal.addLayout(f)
        cal.addWidget(self._nt_check('todo_remind')); cal.addWidget(self._nt_check('todo_autotick'))
        cal.addWidget(self._nt_check('holiday_remind')); cal.addWidget(self._nt_check('calendar_desktop'))

        # 1.2.2: the day, the country and warnings.
        day = p.new_card('Day, country and warnings')
        day.addWidget(self._nt_check('greetings'))
        day.addWidget(self._nt_check('holidays'))
        # 1.2.10: the education news (eduka_edu_facts): a notification once a day and the running text.
        day.addWidget(self._nt_check('edu_news'))
        day.addWidget(UI.hint_label('Written in Eduka for schools, in English, Portuguese, Indonesian and Tetun; no '
                                    'internet is needed. A click on the news looks it up on Wikipedia.'))
        f = UI.form()
        cc = self._nt_line('holiday_country', _('automatic')); cc.setMaxLength(2); cc.setFixedWidth(110)
        f.addRow('Holidays of:', _left(cc))
        f.addRow('', UI.hint_label('Two letters (TL, ID, PT, AU …); empty: the country of the internet connection, '
                                   'or of the time zone without internet. Timor-Leste is built in; other countries '
                                   'come from Nager.Date (internet, once a month).'))
        day.addLayout(f)
        day.addWidget(UI.hint_label('Earthquake, tsunami, storm and heavy weather warnings show here as well '
                                    '(Eduka-Settings → Clock & Weather switches them).'))

        world = p.new_card('World clock')
        places = QListWidget(); places.setFixedHeight(118); places.setProperty('eduka_no_live', True)

        def get_places():
            return [places.item(i).data(Qt.UserRole) for i in range(places.count())]

        def put_places(value):
            places.clear()
            for name, zone in value:
                it = QListWidgetItem(f'{name} — {zone}'); it.setData(Qt.UserRole, [name, zone]); places.addItem(it)
        self._nt_widgets['places'] = (get_places, put_places)
        self._nt_loading = True; put_places(self._nt_cfg['places']); self._nt_loading = False
        world.addWidget(places)
        row = QHBoxLayout()
        city = QComboBox()
        for name, zone in nd.CITIES:
            city.addItem(f'{name} ({zone})', [name, zone])
        add = QPushButton(get_icon('list-add'), ' ' + _('Add'))
        remove = QPushButton(get_icon('list-remove'), ' ' + _('Remove'))

        def add_place():
            v = city.currentData()
            if v and v not in get_places() and places.count() < 8:
                put_places(get_places() + [v]); self._nt_changed()

        def remove_place():
            for it in places.selectedItems():
                places.takeItem(places.row(it))
            self._nt_changed()
        add.clicked.connect(add_place); remove.clicked.connect(remove_place)
        row.addWidget(city, 1); row.addWidget(add); row.addWidget(remove)
        world.addLayout(row)
        world.addWidget(self._nt_check('hourly_chime'))

        money = p.new_card('Currency and teleprompter')
        f = UI.form()
        f.addRow('Currency from:', self._nt_combo('currency_from', [(k, f'{k} · {n}') for k, n in nd.CURRENCIES]))
        f.addRow('Currency to:', self._nt_combo('currency_to', [(k, f'{k} · {n}') for k, n in nd.CURRENCIES]))
        f.addRow('Teleprompter speed:', _left(self._nt_spin('prompter_speed', '')))
        f.addRow('Teleprompter letters:', _left(self._nt_spin('prompter_size', 'px')))
        money.addLayout(f)
        money.addWidget(self._nt_check('currency_auto'))
        money.addWidget(UI.hint_label('The rates come from the European Central Bank (frankfurter.dev, internet).'))

        focus = p.new_card('Timer and health')
        f = UI.form()
        f.addRow('Class timer:', _left(self._nt_spin('timer_minutes')))
        f.addRow('Pomodoro work:', _left(self._nt_spin('pomodoro_work')))
        f.addRow('Pomodoro break:', _left(self._nt_spin('pomodoro_break')))
        f.addRow('Drink water every:', _left(self._nt_spin('water_every', 'min', off=True)))
        f.addRow('Glasses a day:', _left(self._nt_spin('water_goal', '')))
        f.addRow('Stand up every:', _left(self._nt_spin('break_every', 'min', off=True)))
        focus.addLayout(f)
        focus.addWidget(self._nt_check('chime')); focus.addWidget(self._nt_check('eyes'))
        bed = UI.form(); bed.addRow('Bedtime:', self._nt_time('bedtime')); focus.addLayout(bed)
        focus.addWidget(UI.hint_label('Day progress shows the time left until bedtime and reminds half an hour before.'))

        away = p.new_card('When the computer is left alone')
        f = UI.form()
        f.addRow('After:', _left(self._nt_spin('away_minutes', 'min', off=True)))
        f.addRow('Then:', self._nt_combo('away_action'))
        at_row = QHBoxLayout()
        at_on = QCheckBox(_('On')); at = QTimeEdit(); at.setDisplayFormat('HH:mm'); at.setFixedWidth(100)
        for w in (at_on, at):
            w.setProperty('eduka_no_live', True)

        def get_at():
            return at.time().toString('HH:mm') if at_on.isChecked() else ''

        def put_at(value):
            at_on.setChecked(bool(value)); at.setEnabled(bool(value))
            if value:
                at.setTime(QTime.fromString(value, 'HH:mm'))
        self._nt_register('shutdown_time', get_at, put_at, _Many([at_on], 'toggled'))
        at.timeChanged.connect(self._nt_changed); at_on.toggled.connect(at.setEnabled)
        at_row.addWidget(at_on); at_row.addWidget(at); at_row.addStretch(1)
        f.addRow('Every day at:', at_row)
        f.addRow('Then:', self._nt_combo('shutdown_action'))
        away.addLayout(f)
        away.addWidget(UI.hint_label('Eduka-Norra shows a minute of warning first; a click on it stops the action. '
                                     'A film on the whole screen or music playing is no absence.'))

        self._nt_ai_card(p)
        # 1.2.7: GitHub and Claude Code.
        dev = p.new_card('GitHub and Claude Code')
        import eduka_norra_ai as nai
        gh = QLineEdit(); gh.setEchoMode(QLineEdit.Password); gh.setProperty('eduka_no_live', True)
        gh.setPlaceholderText('github_pat_…'); gh.setText(nai.read_key('github'))

        def save_gh():
            ok = nai.write_key('github', gh.text())
            self.show_status(_('The key is kept in a file only this account can read.') if ok else
                             _('The key could not be saved.'), error=not ok)
        gh.editingFinished.connect(save_gh)
        f = UI.form(); f.addRow('GitHub token:', gh); dev.addLayout(f)
        dev.addWidget(UI.hint_label('A fine-grained token of github.com that may only read pull requests. Eduka-Norra '
                                    'asks GitHub every ten minutes which pull requests wait for your review.'))
        dev.addWidget(self._nt_check('github_remind')); dev.addWidget(self._nt_check('claude_notify'))
        dev.addWidget(UI.hint_label('Claude Code: the Claude Code tab of Eduka-Norra connects it (its hooks).'))

        files = p.new_card('Files from a phone and text from the screen')
        f = UI.form()
        folder_row = QHBoxLayout()
        folder = self._nt_line('phone_folder', str(Path.home()/'Downloads'/'Eduka-Norra'))
        browse = QPushButton(get_icon('folder-open'), ' ' + _('Browse…'))

        def choose():
            d = QFileDialog.getExistingDirectory(self, _('Folder for files from a phone'), folder.text() or str(Path.home()))
            if d:
                folder.setText(d); self._nt_changed()
        browse.clicked.connect(choose)
        folder_row.addWidget(folder, 1); folder_row.addWidget(browse)
        f.addRow('Files from a phone go to:', folder_row)
        files.addLayout(f)
        files.addWidget(UI.hint_label('Receiving runs only while it is switched on in the module, only for phones in '
                                      'the school network, with a secret address, and stops after 15 minutes.'))
        ocr = shutil.which('tesseract')
        files.addWidget(UI.hint_label('Text from the screen: ready (tesseract).' if ocr else
                                      'Text from the screen needs the tesseract-ocr package (and tesseract-ocr-por, '
                                      'tesseract-ocr-ind).'))

        more = p.new_card('Weather and system')
        f = UI.form()
        f.addRow('Days of forecast:', _left(self._nt_spin('weather_days', '')))
        f.addRow('A summary of the computer every:', _left(self._nt_spin('system_summary', 'min', off=True)))
        more.addLayout(f)
        more.addWidget(UI.hint_label('The weather of Eduka-Panel is used (Eduka-Settings → Clock & Weather).'))
        self._nt_follow(self._nt_cfg)
        return p.finish()

    def _nt_ai_card(self, p):
        import eduka_notch_claude as cl
        ai = p.new_card('AI chat')
        f = UI.form()
        f.addRow('AI:', self._nt_combo('ai_provider'))
        claude_rows, ollama_rows = [], []
        model = QComboBox(); model.setEditable(True); model.setProperty('eduka_no_live', True)
        for k, text in cl.MODELS:
            model.addItem(_(text), k)

        def get_model():
            i = model.currentIndex()
            text = model.currentText().strip()
            return model.itemData(i) if i >= 0 and model.itemText(i) == text else text

        def put_model(v):
            i = model.findData(v)
            if i >= 0:
                model.setCurrentIndex(i)
            else:
                model.setEditText(v)
        self._nt_register('ai_model', get_model, put_model, model.currentIndexChanged)
        key = QLineEdit(); key.setEchoMode(QLineEdit.Password); key.setPlaceholderText('sk-ant-…')
        key.setProperty('eduka_no_live', True); key.setText(self._nd.read_key())

        def save_key():
            ok = self._nd.write_key(key.text())
            self.show_status(_('The key is kept in a file only this account can read.') if ok else
                             _('The key could not be saved.'), error=not ok)
        key.editingFinished.connect(save_key)
        sdk = QLabel(); sdk.setWordWrap(True); sdk.setObjectName('fieldHint')
        install = QPushButton(get_icon('download', 'system-software-install'), ' ' + _('Install the Claude library'))
        self._nt_refs['sdk_label'] = sdk; self._nt_refs['sdk_button'] = install
        install.clicked.connect(self._nt_install_sdk)
        sdk_row = QHBoxLayout(); sdk_row.addWidget(sdk, 1); sdk_row.addWidget(install)
        model.lineEdit().editingFinished.connect(self._nt_changed)
        for label, field in (('Claude model:', model), ('API key:', key), ('Library:', sdk_row)):
            f.addRow(label, field)
            claude_rows.extend(_last_row(f))
        ol_url = self._nt_line('ollama_url', 'http://localhost:11434')
        ol_model = QComboBox(); ol_model.setEditable(True); ol_model.setProperty('eduka_no_live', True)
        self._nt_register('ollama_model', lambda: ol_model.currentText().strip(), ol_model.setEditText,
                          ol_model.currentTextChanged)
        find = QPushButton(get_icon('edit-find', 'system-search'), ' ' + _('Find models'))

        def found(names):
            current = ol_model.currentText()
            ol_model.blockSignals(True); ol_model.clear(); ol_model.addItems(names or []); ol_model.setEditText(current)
            ol_model.blockSignals(False)
            self.show_status(_('{n} models found.').replace('{n}', str(len(names))) if names else
                             _('No Ollama at this address (is it running?).'), error=not names)

        def find_models():
            import eduka_notch_ollama as ol
            from eduka_notch import run_in_thread
            url = ol_url.text().strip() or ol.DEFAULT_URL
            run_in_thread(self, lambda: ol.models(url), lambda r: found(r if isinstance(r, list) else []))
        find.clicked.connect(find_models)
        model_row = QHBoxLayout(); model_row.addWidget(ol_model, 1); model_row.addWidget(find)
        for label, field in (('Ollama address:', ol_url), ('Ollama model:', model_row)):
            f.addRow(label, field)
            ollama_rows.extend(_last_row(f))
        # 1.2.7: ChatGPT, Gemini and servers that speak the OpenAI API;
        # 1.2.8: Copilot (web browser), DeepSeek and Grok.
        import eduka_norra_ai as nai
        rows = {'openai': [], 'gemini': [], 'compatible': [], 'copilot': [], 'deepseek': [], 'grok': []}

        def key_field(service, placeholder):
            field = QLineEdit(); field.setEchoMode(QLineEdit.Password); field.setPlaceholderText(placeholder)
            field.setProperty('eduka_no_live', True); field.setText(nai.read_key(service))

            def save():
                ok = nai.write_key(service, field.text())
                self.show_status(_('The key is kept in a file only this account can read.') if ok else
                                 _('The key could not be saved.'), error=not ok)
            field.editingFinished.connect(save)
            return field
        for service, items in (('openai', (('ChatGPT model:', self._nt_line('openai_model', 'gpt-4o-mini')),
                                            ('API key:', key_field('openai', 'sk-…')))),
                               ('gemini', (('Gemini model:', self._nt_line('gemini_model', 'gemini-2.0-flash')),
                                           ('API key:', key_field('gemini', 'AIza…')))),
                               ('compatible', (('Server address:', self._nt_line('compatible_url', 'http://server:8000/v1')),
                                               ('Model:', self._nt_line('compatible_model', '')),
                                               ('API key:', key_field('compatible', _('(when the server wants one)'))))),
                               ('copilot', (('Copilot:', _wrapped(_('Microsoft Copilot has no key for programs: the '
                                                                     'question opens on copilot.microsoft.com in the web '
                                                                     'browser.'))),)),
                               ('deepseek', (('DeepSeek model:', self._nt_line('deepseek_model', 'deepseek-chat')),
                                             ('API key:', key_field('deepseek', 'sk-…')))),
                               ('grok', (('Grok model:', self._nt_line('grok_model', 'grok-4')),
                                         ('API key:', key_field('grok', 'xai-…'))))):
            for label, field in items:
                f.addRow(label, field)
                rows[service].extend(_last_row(f))
        for service, widgets in rows.items():
            self._nt_refs[service + '_rows'] = widgets
        ai.addLayout(f)
        ai.addWidget(UI.hint_label('Without a key, Claude, ChatGPT, Gemini, DeepSeek and Grok open their own chat page '
                                   'in the web browser with the question (sign in there when the page asks). With an '
                                   'API key of the school the answers come into Eduka-Norra: Claude '
                                   '(console.anthropic.com, Claude Opus 5.5 gives the best answers), ChatGPT '
                                   '(platform.openai.com), Gemini (aistudio.google.com), DeepSeek '
                                   '(platform.deepseek.com) and Grok (console.x.ai). Ollama, or a server that speaks '
                                   'the OpenAI API, runs models on this computer or a school server, without the '
                                   'internet. Only what is typed in the AI chat or to the Buddy is sent.'))
        self._nt_refs['claude_rows'] = claude_rows; self._nt_refs['ollama_rows'] = ollama_rows
        self._nt_sdk_status()
        # 1.2.8: the Translation tab uses translation services, not an AI.
        trc = p.new_card('Translation')
        tf = UI.form()
        for label, service, placeholder in (('Google Translate key:', 'google_translate', _('(not needed) AIza…')),
                                            ('Microsoft Translator key:', 'microsoft_translator',
                                             _('(not needed) key:region')),
                                            ('DeepL key:', 'deepl', _('…:fx for the free plan'))):
            tf.addRow(label, key_field(service, placeholder))
        tf.addRow('LibreTranslate server:', self._nt_line('libre_url', 'http://server:5000'))
        tf.addRow('LibreTranslate key:', key_field('libretranslate', _('(when the server wants one)')))
        trc.addLayout(tf)
        trc.addWidget(UI.hint_label('The Translation tab of Eduka-Norra sends the text to the translator chosen there '
                                    '(Google Translate, Microsoft Bing Translator, DeepL or LibreTranslate), not to an '
                                    'AI. Google Translate and Bing work without a key; a key of the school (Google '
                                    'Cloud Translation, Microsoft Translator of Azure) is used when it is given. DeepL '
                                    'needs a key (deepl.com, the free plan too). LibreTranslate runs on a server of '
                                    'the school. Google Translate knows Tetun.'))

    def _nt_sdk_status(self):
        import eduka_notch_claude as cl
        label, button = self._nt_refs.get('sdk_label'), self._nt_refs.get('sdk_button')
        if label is None:
            return
        ok = cl.sdk_available()
        label.setText(_('The official Claude library (anthropic) is ready.') if ok else
                      _('The official Claude library (anthropic) is not installed for this account.'))
        button.setVisible(not ok)

    def _nt_install_sdk(self):
        import eduka_notch_claude as cl
        if getattr(self, '_nt_proc', None) is not None:
            return
        if shutil.which('python3') is None:
            return
        button, label = self._nt_refs['sdk_button'], self._nt_refs['sdk_label']
        button.setEnabled(False); label.setText(_('Installing the Claude library (internet)…'))
        proc = QProcess(self); self._nt_proc = proc
        cmd = cl.install_command()
        proc.setProcessChannelMode(QProcess.MergedChannels)

        def done(code, _status=None):
            out = bytes(proc.readAll()).decode('utf-8', 'replace')
            self._nt_proc = None; button.setEnabled(True)
            self._nt_sdk_status()
            if code != 0:
                hint = _('Needs the python3-venv package.') if 'venv' in out or 'ensurepip' in out else _('No internet?')
                label.setText(_('The Claude library could not be installed.') + ' ' + hint)
        proc.finished.connect(done)
        proc.start(cmd[0], cmd[1:])

    # ------------------------------------------------------------ tab 4: Buddy & more
    def page_notch_buddy(self):
        self._nt_setup()
        p = UI.Page('Buddy & more', 'A small friend near the notch, Snap Zones for windows and the Dock.')
        c = p.v
        c.addWidget(self._nt_switch())
        t = QLabel(_('Buddy')); t.setObjectName('cardTitle'); c.addWidget(t)
        top = QHBoxLayout(); top.setSpacing(18)
        pic = QLabel(); pic.setFixedSize(96, 96); self._nt_refs['buddy_pic'] = pic; top.addWidget(pic, 0, Qt.AlignTop)
        side = QVBoxLayout()
        side.addWidget(self._nt_check('buddy'))
        f = UI.form()
        f.addRow('Animal:', self._nt_combo('buddy_kind'))
        f.addRow('Color:', self._nt_combo('buddy_color'))
        f.addRow('Size:', self._nt_combo('buddy_size'))
        f.addRow('Dozes after:', _left(self._nt_spin('buddy_sleep')))
        side.addLayout(f)
        side.addWidget(UI.hint_label('Its eyes follow the pointer, it bobs to the music and dozes when the computer '
                                     'is left alone. Drag it anywhere; a double-click opens Eduka-Norra.'))
        top.addLayout(side, 1); c.addLayout(top)

        snap = p.new_card('Snap Zones')
        snap.addWidget(self._nt_check('snap'))
        snap.addWidget(UI.hint_label('Drag a window by its title to the notch: halves, thirds, quarters and the whole '
                                     'screen show; drop it on one. Super+Left and Super+Right still work.'))

        dock = p.new_card('Dock')
        dock.addWidget(UI.hint_label('Eduka-Panel can be a Dock: a short bar that grows and shrinks with its icons, '
                                     'with the running programs and the favorites.'))
        row = QHBoxLayout()
        use = QPushButton(get_icon('preferences-desktop', 'view-app-grid'), ' ' + _('Use the Dock style'))
        use.clicked.connect(self._nt_dock)
        panel = QPushButton(get_icon('preferences-desktop'), ' ' + _('Panel settings…'))
        panel.clicked.connect(lambda: self.open_page('panel'))
        row.addWidget(use); row.addWidget(panel); row.addStretch(1)
        dock.addLayout(row)

        look = p.new_card('Animations and liquid glass')
        look.addWidget(UI.hint_label('The open notch grows out of the pill, notifications glow and to-dos end with '
                                     'confetti (Eduka-Norra → Look → Animations). With the theme Liquid Glass and the '
                                     'compositor, the style "Liquid glass" is see-through.'))
        self._nt_follow(self._nt_cfg)
        return p.finish()

    # ------------------------------------------------------------ 1.2.7: religion
    def page_notch_faith(self):
        """Eduka-Settings → Eduka-Norra → Religion: one or several religions
        (none by default); only the chosen ones show in Eduka-Norra."""
        self._nt_setup()
        import eduka_religion as rel
        p = UI.Page('Religion', 'Choose one religion or several. Only the chosen ones show in Eduka-Norra, in their '
                                'own tab, with their calendar, times of prayer, verse of the day and prayers. '
                                'Nothing is chosen at first.')
        c = p.v
        c.addWidget(self._nt_switch())
        t = QLabel(_('Religions')); t.setObjectName('cardTitle'); c.addWidget(t)
        grid = QGridLayout(); grid.setHorizontalSpacing(18); grid.setVerticalSpacing(6)
        boxes = {}
        for i, rid in enumerate(rel.IDS):
            box = QCheckBox(_(rel.name(rid))); box.setProperty('eduka_no_live', True)
            pix = QPixmap(14, 14); pix.fill(Qt.transparent)
            painter = QPainter(pix); painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen); painter.setBrush(QColor(rel.color(rid))); painter.drawEllipse(1, 1, 12, 12); painter.end()
            box.setIcon(QIcon(pix))
            grid.addWidget(box, i // 3, i % 3); boxes[rid] = box
        c.addLayout(grid)

        def get():
            return [rid for rid in rel.IDS if boxes[rid].isChecked()]

        def put(value):
            for rid, box in boxes.items():
                box.setChecked(rid in (value or []))
        self._nt_register('religions', get, put, _Many(boxes.values(), 'toggled'))
        c.addWidget(UI.hint_label('The holy days that follow the moon (Islam, Hindu, Buddhist, Jain and others) are '
                                  'computed on this computer and can differ by a day from the date that is announced. '
                                  'Several religions together: the tab shows a button for each.'))

        pr = p.new_card('Prayer times (Islam)')
        f = UI.form()
        f.addRow('Way of reckoning:', self._nt_combo('prayer_method', rel.PRAYER_METHODS))
        f.addRow('Asr:', self._nt_combo('asr_school'))
        f.addRow('Hijri calendar correction:', _left(self._nt_spin('hijri_adjust', 'days')))
        audio = QWidget(); al = QHBoxLayout(audio); al.setContentsMargins(0, 0, 0, 0)
        line = self._nt_line('faith_audio', _('A sound file of your own (none: the chime)'))
        pick = QPushButton(get_icon('document-open', 'folder-open'), ' ' + _('Choose…'))

        def choose():
            path, _f = QFileDialog.getOpenFileName(self, _('Call to prayer'), str(Path.home()/'Music'),
                                                   _('Sound files') + ' (*.ogg *.oga *.mp3 *.wav *.flac *.opus)')
            if path:
                line.setText(path); self._nt_changed()
        pick.clicked.connect(choose)
        al.addWidget(line, 1); al.addWidget(pick)
        f.addRow('Call to prayer:', audio)
        pr.addLayout(f)
        preview = QLabel(''); preview.setWordWrap(True); preview.setObjectName('fieldHint'); pr.addWidget(preview)
        self._nt_refs['faith_preview'] = preview
        pr.addWidget(UI.hint_label('The times are reckoned for the place of the weather (Eduka-Settings → Clock & '
                                   'Weather), else the capital of the time zone. Kemenag adds two minutes of caution '
                                   'and shows Imsak ten minutes before Fajr.'))

        rm = p.new_card('Reminders')
        rm.addWidget(self._nt_check('faith_remind'))
        f = UI.form()
        f.addRow('Remind before:', _left(self._nt_spin('faith_remind_minutes', 'min', off=True)))
        f.addRow('Sunday Mass or service:', self._nt_time('faith_service'))
        rm.addLayout(f)
        rm.addWidget(self._nt_check('faith_sound'))
        rm.addWidget(self._nt_check('holiday_remind'))

        own = p.new_card('Days of your own and sources')
        own.addWidget(UI.hint_label('One day a line: "08-15 Name" every year, or "2027-05-20 Name" once. For local '
                                    'customs (Adat), the feast of the patron saint, family days …'))
        days = QPlainTextEdit(); days.setProperty('eduka_no_live', True); days.setFixedHeight(84)
        days.setPlaceholderText('12-07 ' + _('Remembrance at the sacred house'))
        self._nt_register('faith_custom', lambda: days.toPlainText().strip(), days.setPlainText, days.textChanged)
        own.addWidget(days)
        f = UI.form()
        f.addRow('Calendar of your community:', self._nt_line('faith_ical', _('An iCalendar link or file (.ics)')))
        own.addLayout(f)
        own.addWidget(self._nt_check('faith_online'))
        own.addWidget(UI.hint_label('Built in: public-domain translations (King James Version, Pickthall, JPS 1917, '
                                    'Max Müller, James Legge) and the original languages. Online: bible-api.com '
                                    '(Portuguese), alquran.cloud (Indonesian, Portuguese), vedicscriptures.github.io '
                                    'and BaniDB.'))
        self._nt_faith_preview()
        for key in ('prayer_method', 'asr_school', 'hijri_adjust'):
            w = self._nt_refs.get(key)
            if w is not None:
                (w.currentIndexChanged if isinstance(w, QComboBox) else w.valueChanged).connect(
                    lambda *_a: QTimer.singleShot(400, self._nt_faith_preview))
        self._nt_follow(self._nt_cfg)
        return p.finish()

    def _nt_faith_preview(self):
        label = self._nt_refs.get('faith_preview')
        if label is None:
            return
        try:
            import datetime as dt
            import eduka_religion as rel
            from eduka_common import cached_weather
            cfg = self._en.notch_config(self._nt_values(), light=hardware_tier() == 'light')
            loc = rel.location(cached_weather())
            times = rel.prayer_times(dt.date.today(), loc, cfg['prayer_method'], cfg['asr_school'])
            y, m, d = rel.astro.hijri_from_date(dt.date.today(), cfg['hijri_adjust'])
            label.setText(_('Today in {place}:').replace('{place}', loc['city'] or '—') + '  '
                          + '  ·  '.join(f"{_(name)} {t:%H:%M}" for _k, name, t in times)
                          + f"\n{d} {_(rel.astro.HIJRI_MONTHS[m - 1])} {y} H  ·  "
                          + _('Qibla: {deg}° ({way})').replace('{deg}', f"{rel.qibla(loc['lat'], loc['lon']):.0f}")
                          .replace('{way}', _(rel.compass_word(rel.qibla(loc['lat'], loc['lon'])))))
        except Exception as e:                      # never stops the page
            label.setText(str(e)[:200])

    def _nt_dock(self):
        save_panel_config({'panel_style': 'dock'})
        cards = getattr(self, 'shape_cards', None) or {}
        if 'dock' in cards:
            try:
                cards['dock'].setChecked(True)
            except RuntimeError:
                pass
        self.show_status(_('Eduka-Panel is a Dock now.'))


def _left(widget):
    """A control of a fixed width on the left of its row."""
    row = QHBoxLayout(); row.setContentsMargins(0, 0, 0, 0); row.addWidget(widget); row.addStretch(1)
    return row


def _wrapped(text):
    """A plain text field that wraps (1.2.8)."""
    lab = QLabel(text); lab.setWordWrap(True)
    return lab


def _last_row(form):
    """The last row of a RowForm and the line above it (to hide both)."""
    items = [form.itemAt(form.count() - 1).widget()]
    if form.count() > 1:
        items.append(form.itemAt(form.count() - 2).widget())
    return [w for w in items if w is not None]


class _Many:
    """Several signals as one (for _nt_register)."""

    def __init__(self, widgets, signal='toggled'):
        self.widgets = list(widgets); self.signal = signal

    def connect(self, slot):
        for w in self.widgets:
            getattr(w, self.signal).connect(slot)


__all__ = ['NotchPages', 'notch_preview', 'buddy_preview', 'MODULE_HINTS']
