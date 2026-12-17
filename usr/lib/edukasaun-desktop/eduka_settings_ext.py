# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Pages of Eduka-Settings added in 0.11 RC2 (users, fonts, date and time,
Eduka-Quick, the settings overview and the pages taken over from a full
desktop's system settings). 1.1.28: the login screen is SDDM only.

The pages are methods of the mixin ExtPages, which the Settings window of
/usr/bin/eduka-settings inherits. The small building blocks of the window
(Page, form rows, hints) live in eduka-settings and are handed over in UI
before the window is made, so the look stays the same everywhere.
"""
import os, re, json, shutil, subprocess, threading
from pathlib import Path
from types import SimpleNamespace

from PyQt5.QtWidgets import (QAbstractItemView, QAbstractSpinBox, QCheckBox, QComboBox, QDialog, QSpinBox, QWidget,
                             QDateTimeEdit, QDialogButtonBox, QDoubleSpinBox, QFileDialog, QFontDialog, QFrame,
                             QGridLayout, QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem, QMenu,
                             QMessageBox, QPushButton, QRadioButton, QSlider, QToolButton, QVBoxLayout, QSizePolicy,
                             QTreeWidget, QTreeWidgetItem, QHeaderView, QLayout, QApplication)
from PyQt5.QtCore import Qt, QSize, QTimer, QRectF, QDateTime, QLocale, QRect, QPoint
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QPainterPath, QColor, QFont, QImage, QImageReader

from eduka_common import (_, get_icon, theme_accent, safe_popen, CACHE_DIR, MULTI_COLORS, OS_AVATAR_DIR, os_pictures,
                          volume_slider)

# Filled in by eduka-settings: Page, form, hint_label.
UI = SimpleNamespace(Page=None, form=None, hint_label=None)

EMOJI_DIR = Path('/usr/share/edukasaun-desktop/emoji')


def round_pixmap(source, size):
    """A round picture (path or QImage) of size x size pixels."""
    img = QImage()
    if isinstance(source, QImage):
        img = source
    elif source and os.path.isfile(str(source)):
        reader = QImageReader(str(source)); reader.setAutoTransform(True); img = reader.read()
    out = QPixmap(size, size); out.fill(Qt.transparent)
    if img.isNull():
        return out
    side = min(img.width(), img.height())
    img = img.copy((img.width() - side) // 2, (img.height() - side) // 2, side, side)
    img = img.scaled(size, size, Qt.IgnoreAspectRatio, Qt.SmoothTransformation)
    p = QPainter(out); p.setRenderHint(QPainter.Antialiasing); p.setRenderHint(QPainter.SmoothPixmapTransform)
    path = QPainterPath(); path.addEllipse(QRectF(0, 0, size, size)); p.setClipPath(path)
    p.drawImage(0, 0, img); p.end()
    return out


def user_picture(user, size):
    """The account picture, or a circle with the initials."""
    import eduka_accounts as ea
    if user.get('avatar'):
        pix = round_pixmap(user['avatar'], size)
        if not pix.toImage().isNull():
            return pix
    color = MULTI_COLORS[sum(map(ord, user.get('name', 'x'))) % len(MULTI_COLORS)]
    return round_pixmap(ea.initials_avatar(user.get('full_name', ''), user.get('name', ''), color), size)


# The overview of Eduka-Settings: the pages and their search words are in
# eduka_settings_index.py (Eduka-Desktop searches them too).
from eduka_settings_index import SETTINGS_SECTIONS
TOOLS = {
    '@input': (['fcitx5-configtool', 'im-config', 'ibus-setup'], False),
    '@startup': (['lxqt-config-session'], False),
    '@defaults': (['lxqt-config-file-associations'], False),
    '@screensaver': (['xscreensaver-settings', 'xscreensaver-demo', 'lxqt-config-powermanagement'], False),
    '@windows': (['obconf-qt', 'xfwm4-settings'], False),
    '@bluetooth': (['blueman-manager'], False),
    '@disks': (['gnome-disks', 'partitionmanager', 'gparted'], False),
    '@display': (['lxqt-config-monitor', 'arandr'], False),
    '@network': (['nm-connection-editor'], False),
    '@power': (['lxqt-config-powermanagement', 'xfce4-power-manager-settings'], False),
    '@printers': (['system-config-printer'], False),
    '@sound': (['pavucontrol-qt', 'pavucontrol'], False),
    '@sysinfo': (['eduka-about'], False),
    '@firewall': (['gufw'], False),
    '@software': (['software-properties-qt', 'software-properties-gtk', 'synaptic-pkexec'], False),
    '@merkadu': (['merkadu'], False),        # 1.2.20: the software center of Edukasaun OS
}


class FlowLayout(QLayout):
    """Widgets in rows that wrap (the tiles of All Settings, 1.1.28)."""
    def __init__(self, parent=None, spacing=8):
        super().__init__(parent); self._items = []; self._gap = spacing
        self.setContentsMargins(0, 0, 0, 0)

    def addItem(self, item): self._items.append(item)
    def count(self): return len(self._items)
    def itemAt(self, i): return self._items[i] if 0 <= i < len(self._items) else None
    def takeAt(self, i): return self._items.pop(i) if 0 <= i < len(self._items) else None
    def expandingDirections(self): return Qt.Orientations(0)
    def hasHeightForWidth(self): return True
    def heightForWidth(self, width): return self._place(QRect(0, 0, width, 0), True)
    def sizeHint(self): return self.minimumSize()

    def setGeometry(self, rect):
        super().setGeometry(rect); self._place(rect, False)

    def minimumSize(self):
        size = QSize()
        for item in self._items:
            if not item.isEmpty():
                size = size.expandedTo(item.minimumSize())
        return size

    def _place(self, rect, test):
        x, y, line = rect.x(), rect.y(), 0
        for item in self._items:
            if item.isEmpty():
                continue                    # hidden tiles take no place
            hint = item.sizeHint()
            if x > rect.x() and x + hint.width() > rect.right() + 1:
                x = rect.x(); y += line + self._gap; line = 0
            if not test:
                item.setGeometry(QRect(QPoint(x, y), hint))
            x += hint.width() + self._gap; line = max(line, hint.height())
        return y + line - rect.y()


class SettingTile(QPushButton):
    """A tile of All Settings: icon, name and a short description."""
    def __init__(self, icon, title, desc):
        super().__init__()
        self.setObjectName('settingTile'); self.setCursor(Qt.PointingHandCursor); self.setFixedSize(240, 64)
        self.setAccessibleName(title); self.setAccessibleDescription(desc); self.setToolTip(desc)
        lay = QHBoxLayout(self); lay.setContentsMargins(12, 8, 10, 8); lay.setSpacing(12)
        ic = QLabel(); ic.setPixmap(icon.pixmap(30, 30)); ic.setFixedSize(32, 32); ic.setAttribute(Qt.WA_TransparentForMouseEvents)
        lay.addWidget(ic)
        col = QVBoxLayout(); col.setSpacing(1)
        t = QLabel(title); t.setObjectName('tileTitle'); t.setAttribute(Qt.WA_TransparentForMouseEvents)
        col.addWidget(t)
        if desc:
            d = QLabel(desc); d.setObjectName('tileDesc'); d.setWordWrap(True); d.setAttribute(Qt.WA_TransparentForMouseEvents)
            col.addWidget(d)
        col.addStretch(1); lay.addLayout(col, 1)


def tool_command(key):
    cmds, _x = TOOLS.get(key, ([], False))
    return next((c for c in cmds if shutil.which(c)), None)


def quick_icon(size=48, accent=None):
    """The Eduka-Quick icon (hicolor eduka-quick.svg; drawn when missing)."""
    svg = '/usr/share/icons/hicolor/scalable/apps/eduka-quick.svg'
    if os.path.exists(svg):
        return QIcon(svg)
    import math
    accent = QColor(accent or theme_accent() or '#3b87d4')
    pix = QPixmap(size, size); pix.fill(Qt.transparent)
    p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
    c = size / 2; r = size * 0.44
    p.setPen(Qt.NoPen); p.setBrush(QColor(accent.red(), accent.green(), accent.blue(), 60)); p.drawEllipse(QRectF(c - r, c - r, 2 * r, 2 * r))
    path = QPainterPath(); path.moveTo(c, c); path.arcTo(QRectF(c - r, c - r, 2 * r, 2 * r), 22.5, 45); path.closeSubpath()
    p.setBrush(accent); p.drawPath(path)
    for i in range(8):
        a = math.radians(-90 + 45 * i); d = r * 0.66
        p.setBrush(QColor('#ffffff') if i == 1 else accent.darker(115))
        p.drawEllipse(QRectF(c + math.cos(a) * d - size * 0.06, c + math.sin(a) * d - size * 0.06, size * 0.12, size * 0.12))
    p.setBrush(QColor('#ffffff')); p.drawEllipse(QRectF(c - size * 0.13, c - size * 0.13, size * 0.26, size * 0.26))
    p.end()
    return QIcon(pix)


class AppChooser(QDialog):
    """Choose an installed program (for an Eduka-Quick slice)."""
    def __init__(self, parent, apps):
        super().__init__(parent)
        self.setWindowTitle(_('Add a program')); self.setModal(True); self.resize(420, 520)
        v = QVBoxLayout(self); v.setContentsMargins(16, 14, 16, 12); v.setSpacing(8)
        self.search = QLineEdit(); self.search.setPlaceholderText(_('Search programs')); self.search.setClearButtonEnabled(True)
        self.search.setAccessibleName(_('Search programs'))
        self.list = QListWidget(); self.list.setIconSize(QSize(28, 28)); self.list.setAccessibleName(_('Programs'))
        v.addWidget(self.search); v.addWidget(self.list, 1)
        for app in sorted(apps, key=lambda a: a.get('name', '').casefold()):
            it = QListWidgetItem(get_icon(app.get('icon')), app.get('name', '')); it.setData(Qt.UserRole, app.get('desktop_id'))
            it.setToolTip(app.get('comment') or app.get('desktop_id', '')); self.list.addItem(it)
        self.search.textChanged.connect(self.filter)
        self.list.itemDoubleClicked.connect(lambda *_a: self.accept())
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel); box.accepted.connect(self.accept); box.rejected.connect(self.reject)
        v.addWidget(box)
        if self.list.count(): self.list.setCurrentRow(0)

    def filter(self, text):
        q = text.strip().casefold(); first = None
        for i in range(self.list.count()):
            it = self.list.item(i); hide = bool(q) and q not in it.text().casefold() and q not in str(it.data(Qt.UserRole)).casefold()
            it.setHidden(hide)
            if not hide and first is None: first = i
        if first is not None: self.list.setCurrentRow(first)

    def chosen(self):
        it = self.list.currentItem()
        return it.data(Qt.UserRole) if it and not it.isHidden() else None


class _StepSlider(QSlider):
    """A slider that moves one step per notch of the mouse wheel (and
    collects the small steps of a touchpad), 1.2.1. It takes the wheel once
    it was clicked (or reached with Tab), so scrolling the page over it does
    not change it by mistake."""
    def __init__(self, *args):
        super().__init__(*args); self._wheel = 0
        self.setFocusPolicy(Qt.StrongFocus)

    def wheelEvent(self, e):
        if not self.hasFocus():
            e.ignore(); return
        self._wheel += e.angleDelta().y() or e.angleDelta().x()
        while abs(self._wheel) >= 120:
            sign = 1 if self._wheel > 0 else -1
            self.setValue(self.value() + sign * self.singleStep()); self._wheel -= sign * 120
        e.accept()


def run_in_background(owner, func, done=None):
    """func() in a thread, done(result, error) back in the window's thread
    (Qt widgets are only touched there)."""
    box = {}
    def work():
        try: box['result'] = func()
        except Exception as exc: box['error'] = exc
    thread = threading.Thread(target=work, daemon=True); thread.start()
    timer = QTimer(owner); timer.setInterval(80)
    def check():
        if thread.is_alive(): return
        timer.stop(); timer.deleteLater()
        if done: done(box.get('result'), box.get('error'))
    timer.timeout.connect(check); timer.start()
    return thread


# ---------------------------------------------------------------- dialogs
class AvatarPicker(QDialog):
    """Choose an account picture: your own photo, the initials in a color,
    or one of the friendly pictures (Noto Emoji)."""
    def __init__(self, parent, user):
        super().__init__(parent)
        self.setWindowTitle(_('Account picture')); self.setModal(True)
        self.user = user; self.result_image = None
        v = QVBoxLayout(self); v.setContentsMargins(20, 18, 20, 14); v.setSpacing(10)
        v.addWidget(QLabel(_('Choose a picture for {n}.').replace('{n}', user.get('full_name') or user.get('name'))))
        grid = QGridLayout(); grid.setSpacing(8); v.addLayout(grid)
        import eduka_accounts as ea
        options = []
        for color in MULTI_COLORS[:6]:
            options.append(('initials', color, ea.initials_avatar(user.get('full_name', ''), user.get('name', ''), color)))
        # 1.1.29: the account pictures of /usr/share/EdukasaunOS/Avatar first.
        for path in os_pictures(OS_AVATAR_DIR, ('.png', '.jpg', '.jpeg', '.webp', '.bmp', '.svg')):
            reader = QImageReader(path); reader.setAutoTransform(True)
            size = reader.size()
            if size.isValid() and size.width() > 512:
                reader.setScaledSize(size.scaled(512, 512, Qt.KeepAspectRatioByExpanding))
            img = reader.read()
            if not img.isNull():
                options.append(('picture', path, img))
        for path in sorted(EMOJI_DIR.glob('emoji_u*.png')):
            img = QImage(str(path))
            if not img.isNull():
                canvas = QImage(256, 256, QImage.Format_ARGB32_Premultiplied); canvas.fill(QColor('#eaf2fb'))
                p = QPainter(canvas); p.setRenderHint(QPainter.SmoothPixmapTransform)
                p.drawImage(QRectF(40, 40, 176, 176), img); p.end()
                options.append(('emoji', str(path), canvas))
        for i, (_kind, _value, img) in enumerate(options):
            b = QToolButton(); b.setIcon(QIcon(round_pixmap(img, 64))); b.setIconSize(QSize(56, 56)); b.setFixedSize(66, 66)
            b.setAutoRaise(True); b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, im=img: self.choose(im))
            grid.addWidget(b, i // 6, i % 6)
        row = QHBoxLayout()
        own = QPushButton(get_icon('document-open', 'folder'), ' ' + _('Choose a photo…')); own.clicked.connect(self.choose_file)
        row.addWidget(own); row.addStretch(1)
        v.insertWidget(v.count(), UI.hint_label('Pictures of /usr/share/EdukasaunOS/Avatar come first.'))
        cancel = QPushButton(_('Cancel')); cancel.clicked.connect(self.reject); row.addWidget(cancel)
        v.addLayout(row)

    def choose(self, image):
        self.result_image = image; self.accept()

    def choose_file(self):
        f, _x = QFileDialog.getOpenFileName(self, _('Account picture'), str(Path.home()/'Pictures'),
                                            _('Pictures') + ' (*.png *.jpg *.jpeg *.webp *.bmp)')
        if f:
            reader = QImageReader(f); reader.setAutoTransform(True); img = reader.read()
            if img.isNull():
                QMessageBox.warning(self, _('Account picture'), _('This file is not a picture.')); return
            self.choose(img)


class PasswordDialog(QDialog):
    """New password (and the current one for your own account). With a
    fingerprint set up, a forgotten current password can be replaced: the
    finger confirms it is you (0.11 RC3)."""
    def __init__(self, parent, user, own, fingerprint=False, forgot=False):
        super().__init__(parent)
        self.setWindowTitle(_('Change password')); self.setModal(True); self.setMinimumWidth(380)
        self.own = own
        v = QVBoxLayout(self); v.setContentsMargins(20, 18, 20, 14); v.setSpacing(8)
        v.addWidget(QLabel(_('Password of {n}').replace('{n}', user.get('full_name') or user.get('name'))))
        self.old = QLineEdit(); self.old.setEchoMode(QLineEdit.Password); self.old.setPlaceholderText(_('Current password'))
        self.new = QLineEdit(); self.new.setEchoMode(QLineEdit.Password); self.new.setPlaceholderText(_('New password'))
        self.again = QLineEdit(); self.again.setEchoMode(QLineEdit.Password); self.again.setPlaceholderText(_('New password again'))
        self.forgot = QCheckBox(_('I forgot my current password: confirm with my fingerprint'))
        self.forgot.setVisible(bool(own and fingerprint)); self.forgot.setChecked(bool(own and fingerprint and forgot))
        if own:
            v.addWidget(self.forgot); v.addWidget(self.old)
        self.forgot.toggled.connect(lambda on: (self.old.setVisible(not on), self.update_hint()))
        self.old.setVisible(not self.forgot.isChecked())
        v.addWidget(self.new); v.addWidget(self.again)
        self.show_pw = QCheckBox(_('Show the passwords')); v.addWidget(self.show_pw)
        self.show_pw.toggled.connect(lambda on: [w.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password) for w in (self.old, self.new, self.again)])
        self.hint = QLabel(''); self.hint.setObjectName('fieldHint'); self.hint.setWordWrap(True); v.addWidget(self.hint)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.button(QDialogButtonBox.Ok).setText(_('Change password')); box.button(QDialogButtonBox.Cancel).setText(_('Cancel'))
        box.accepted.connect(self.check); box.rejected.connect(self.reject); v.addWidget(box)
        self.ok_button = box.button(QDialogButtonBox.Ok)
        for w in (self.old, self.new, self.again):
            w.textChanged.connect(self.update_hint)
        self.update_hint()

    def update_hint(self):
        import eduka_accounts as ea
        new, again = self.new.text(), self.again.text()
        if not new:
            text = ''
        elif again and new != again:
            text = _('The two new passwords are not the same.')
        else:
            text = _(ea.password_hint(new)) if ea.password_hint(new) else _('Good password.')
        self.hint.setText(text)
        self.ok_button.setEnabled(bool(new) and new == again and (not self.own or self.forgot.isChecked() or bool(self.old.text())))

    def check(self):
        if self.new.text() == self.again.text() and self.new.text():
            self.accept()


class AddUserDialog(QDialog):
    """A new account: name, login name, password, type and picture."""
    def __init__(self, parent):
        super().__init__(parent)
        self.setWindowTitle(_('Add account')); self.setModal(True); self.setMinimumWidth(420)
        self.image = None; self._name_edited = False
        v = QVBoxLayout(self); v.setContentsMargins(20, 18, 20, 14); v.setSpacing(8)
        top = QHBoxLayout(); top.setSpacing(12)
        self.pic = QToolButton(); self.pic.setFixedSize(76, 76); self.pic.setIconSize(QSize(68, 68)); self.pic.setAutoRaise(True)
        self.pic.setToolTip(_('Choose a picture')); self.pic.setCursor(Qt.PointingHandCursor); self.pic.clicked.connect(self.pick)
        top.addWidget(self.pic)
        names = QVBoxLayout(); names.setSpacing(6)
        self.full = QLineEdit(); self.full.setPlaceholderText(_('Full name (for example Maria da Costa)')); self.full.setMaxLength(64)
        self.login = QLineEdit(); self.login.setPlaceholderText(_('Login name (for example maria)')); self.login.setMaxLength(32)
        names.addWidget(self.full); names.addWidget(self.login); top.addLayout(names, 1); v.addLayout(top)
        self.type = QComboBox(); self.type.addItem(_('Standard account (for pupils and most people)'), False)
        self.type.addItem(_('Administrator (can install programs and change the computer)'), True)
        v.addWidget(self.type)
        self.pw = QLineEdit(); self.pw.setEchoMode(QLineEdit.Password); self.pw.setPlaceholderText(_('Password'))
        self.pw2 = QLineEdit(); self.pw2.setEchoMode(QLineEdit.Password); self.pw2.setPlaceholderText(_('Password again'))
        v.addWidget(self.pw); v.addWidget(self.pw2)
        self.visible = QCheckBox(_('Show this account on the login screen')); self.visible.setChecked(True); v.addWidget(self.visible)
        self.hint = QLabel(''); self.hint.setObjectName('fieldHint'); self.hint.setWordWrap(True); v.addWidget(self.hint)
        box = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        box.button(QDialogButtonBox.Ok).setText(_('Add account')); box.button(QDialogButtonBox.Cancel).setText(_('Cancel'))
        box.accepted.connect(self.accept); box.rejected.connect(self.reject); v.addWidget(box)
        self.ok_button = box.button(QDialogButtonBox.Ok)
        self.full.textChanged.connect(self.full_changed); self.login.textEdited.connect(lambda *_a: setattr(self, '_name_edited', True))
        for w in (self.full, self.login, self.pw, self.pw2):
            w.textChanged.connect(self.check)
        self.update_picture(); self.check()

    def full_changed(self, text):
        import eduka_accounts as ea
        if not self._name_edited:
            self.login.blockSignals(True); self.login.setText(ea.suggest_name(text)); self.login.blockSignals(False)
        self.update_picture()

    def update_picture(self):
        import eduka_accounts as ea
        img = self.image or ea.initials_avatar(self.full.text(), self.login.text(), theme_accent())
        self.pic.setIcon(QIcon(round_pixmap(img, 68)))

    def pick(self):
        d = AvatarPicker(self, {'full_name': self.full.text(), 'name': self.login.text()})
        if d.exec_() and d.result_image is not None:
            self.image = d.result_image; self.update_picture()

    def check(self, *_a):
        import eduka_accounts as ea
        name = self.login.text().strip(); reason = ''
        if self.full.text() and ea.check_full_name(self.full.text()):
            reason = ea.check_full_name(self.full.text())
        elif name and ea.check_name(name):
            reason = ea.check_name(name)
        elif self.pw.text() and self.pw2.text() and self.pw.text() != self.pw2.text():
            reason = 'The two passwords are not the same.'
        elif self.pw.text():
            reason = ea.password_hint(self.pw.text())
        self.hint.setText(_(reason) if reason else '')
        ok = bool(name) and not ea.check_name(name) and not ea.check_full_name(self.full.text()) \
            and bool(self.pw.text()) and self.pw.text() == self.pw2.text()
        self.ok_button.setEnabled(ok)

    def request(self):
        return {'action': 'create', 'name': self.login.text().strip(), 'full_name': self.full.text().strip(),
                'password': self.pw.text(), 'admin': bool(self.type.currentData()), 'hidden': not self.visible.isChecked()}


# ---------------------------------------------------------------- pages
def ini_values(path):
    out = {}
    try:
        for line in Path(path).read_text(encoding='utf-8', errors='ignore').splitlines():
            m = re.match(r'\s*([A-Za-z0-9_-]+)\s*=\s*(.*?)\s*$', line)
            if m: out[m.group(1)] = m.group(2)
    except Exception:
        pass
    return out


FONT_ROLES = (('default', 'Default font', 'Menus, buttons and windows of Eduka, LXQt and GTK programs.'),
              ('desktop', 'Desktop font', 'The names under the desktop icons.'),
              ('document', 'Document font', 'Programs that show documents and web pages.'),
              ('monospace', 'Monospace font', 'Terminal, code and tables; every letter has the same width.'),
              ('title', 'Window title font', 'The title bar of windows (Openbox and xfwm4).'))


class MemoryBar(QFrame):
    """Used memory as a wide rounded bar: green, orange when low, red when
    almost full."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.used = 0.0; self.total = 1.0; self.state = 'ok'
        self.setMinimumHeight(30); self.setAccessibleName(_('Memory in use'))

    def set_values(self, used, total, state):
        self.used, self.total, self.state = used, max(1.0, total), state
        self.setAccessibleDescription(f'{int(used * 100 / self.total)} %'); self.update()

    def paintEvent(self, _e):
        p = QPainter(self); p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1, 4, -1, -4)
        p.setPen(Qt.NoPen); p.setBrush(QColor('#dfeee9')); p.drawRoundedRect(r, r.height() / 2, r.height() / 2)
        frac = max(0.0, min(1.0, self.used / self.total))
        color = {'ok': '#3fa684', 'low': '#f08c2e', 'critical': '#e5484d'}.get(self.state, '#3fa684')
        if frac:
            p.setBrush(QColor(color)); p.drawRoundedRect(QRectF(r.x(), r.y(), max(r.height(), r.width() * frac), r.height()), r.height() / 2, r.height() / 2)
        p.setPen(QColor('#ffffff' if frac > 0.12 else '#1f3d36')); f = p.font(); f.setBold(True); p.setFont(f)
        p.drawText(r.adjusted(12, 0, -12, 0), Qt.AlignVCenter | Qt.AlignLeft, f'{int(frac * 100)} %')


class ExtPages:
    """New pages of Eduka-Settings (0.11 RC2)."""

    # ------------------------------------------------------------ memory (0.11 RC3)
    def page_memory(self):
        import eduka_memory as em
        self._em = em
        p = UI.Page('Performance', 'What this computer can carry, how much memory is free, and what keeps it '
                                   'running smoothly when the memory is almost full.')
        # 1.1.28: the hardware tier (eduka_common.hardware_info).
        from eduka_common import hardware_info
        info = hardware_info()
        gpu = ', '.join(sorted(set(d for d in info['graphics'] if d))) or _('unknown')
        tier_row = QHBoxLayout(); tier_row.setSpacing(12)
        ic = QLabel(); ic.setPixmap(get_icon('computer', 'utilities-system-monitor').pixmap(34, 34)); tier_row.addWidget(ic)
        col = QVBoxLayout(); col.setSpacing(2)
        self.tier_title = QLabel(''); self.tier_title.setObjectName('cardTitle'); self.tier_title.setWordWrap(True); col.addWidget(self.tier_title)
        col.addWidget(UI.hint_label(_('Memory: {m} GB · CPU threads: {t} · Graphics driver: {g}')
                                    .replace('{m}', f"{info['memory']:.1f}").replace('{t}', str(info['threads'])).replace('{g}', gpu)))
        tier_row.addLayout(col, 1)
        self.tier_choice = self._own(QComboBox())
        for key, text in (('auto', 'Automatic (recommended)'), ('light', 'Light: fastest, no transparency or effects'),
                          ('full', 'Full: transparency and effects allowed')):
            self.tier_choice.addItem(_(text), key)
        self.tier_choice.setCurrentIndex(max(0, self.tier_choice.findData(info['choice'])))
        self.tier_choice.currentIndexChanged.connect(self.tier_changed)
        tier_row.addWidget(self.tier_choice)
        p.v.addLayout(tier_row)
        p.v.addWidget(UI.hint_label('Edukasaun Desktop Suite runs smoothly with 2 GB of memory. Transparency, glass and '
                                    'animated effects need 4 GB or more, two CPU threads and a graphics chip with its own '
                                    'driver; on lighter computers the desktop stays opaque and calm.'))
        self.tier_show(info)
        self.mem_bar = MemoryBar(); p.v.addWidget(self.mem_bar)
        self.mem_text = UI.hint_label(''); p.v.addWidget(self.mem_text)
        t = p.new_card('Programs using the most memory')
        self.mem_list = QListWidget(); self.mem_list.setObjectName('layoutList'); self.mem_list.setFixedHeight(190)
        t.addWidget(self.mem_list)
        self.mem_list.currentItemChanged.connect(lambda cur, _prev: self.mem_close.setEnabled(bool(cur) and not cur.data(Qt.UserRole + 2)))
        trow = QHBoxLayout(); trow.setSpacing(8)
        self.mem_close = QPushButton(get_icon('process-stop', 'window-close'), ' ' + _('Close program'))
        self.mem_close.clicked.connect(self.memory_close_program)
        self.mem_free = QPushButton(get_icon('edit-clear', 'view-refresh'), ' ' + _('Free memory of Eduka-Desktop'))
        self.mem_free.clicked.connect(self.memory_free_now)
        trow.addWidget(self.mem_close); trow.addStretch(1); trow.addWidget(self.mem_free); t.addLayout(trow)
        t.addWidget(UI.hint_label('All windows and helpers of a program are counted together. Programs of the desktop '
                                  'itself cannot be closed here. Save your work before closing a program.'))
        o = p.new_card('Keep the computer smooth')
        prefs = em.read_prefs()
        self.mem_saver = QCheckBox('Memory saver: Eduka-Desktop and Eduka-Panel give memory back when they are not used')
        self.mem_warn = QCheckBox('Warn me when the memory is almost full')
        self.mem_saver.setChecked(prefs['saver']); self.mem_warn.setChecked(prefs['warn'])
        for w in (self.mem_saver, self.mem_warn):
            o.addWidget(w); w.toggled.connect(self.memory_prefs_changed)
        self.mem_zram = QCheckBox('Compressed memory (zram): about half again as much memory, without a disk')
        self.mem_oom = QCheckBox('earlyoom: when the memory is full, close the biggest program instead of freezing')
        o.addWidget(self.mem_zram); o.addWidget(self.mem_oom)
        self.mem_zram.clicked.connect(lambda on: self.memory_helper('--zram', 'on' if on else 'off'))
        self.mem_oom.clicked.connect(lambda on: self.memory_helper('--earlyoom', 'on' if on else 'off'))
        self.mem_tools_hint = UI.hint_label(''); o.addWidget(self.mem_tools_hint)
        irow = QHBoxLayout(); irow.addStretch(1)
        self.mem_install = QPushButton(get_icon('system-software-install', 'list-add'), ' ' + _('Install zram-tools and earlyoom…'))
        self.mem_install.clicked.connect(self.memory_install); irow.addWidget(self.mem_install); o.addLayout(irow)
        self.mem_timer = QTimer(self); self.mem_timer.setInterval(2500); self.mem_timer.timeout.connect(self.memory_refresh)
        self.mem_timer.start()
        self.memory_refresh(full=True)
        return p.finish()

    def tier_show(self, info):
        if info['tier'] == 'full':
            text = _('Full: this computer can show transparency, glass and effects.')
        else:
            text = _('Light: this computer stays fast without transparency and animations.')
        if info['choice'] != 'auto':
            text += ' ' + _('(chosen by hand)')
        self.tier_title.setText(text)

    def tier_changed(self, _i):
        from eduka_common import hardware_info, save_desktop_config, send_menu_command
        save_desktop_config({'hardware_tier': self.tier_choice.currentData()})
        info = hardware_info(); self.tier_show(info)
        try:
            from eduka_common import stop_own_picom, ensure_compositor
            stop_own_picom(); ensure_compositor()
        except Exception:
            pass
        send_menu_command('reload-style')
        self.show_status(_('Saved: Eduka-Desktop and Eduka-Panel follow it at once.'))

    def memory_refresh(self, full=False):
        em = self._em
        if not full and not self.mem_bar.isVisible():
            return
        s = em.summary(); state = em.pressure(s)
        self.mem_bar.set_values(s['used'], s['total'], state)
        gb = lambda mb: f'{mb / 1024:.1f} GB' if mb >= 1024 else f'{int(mb)} MB'
        text = _('{used} of {total} in use, {free} free.').replace('{used}', gb(s['used'])).replace('{total}', gb(s['total'])).replace('{free}', gb(s['available']))
        if s['swap_total']:
            text += ' ' + (_('Compressed memory: {used} of {total} used.') if s['zram'] else _('Swap: {used} of {total} used.')).replace('{used}', gb(s['swap_used'])).replace('{total}', gb(s['swap_total']))
        text += ' ' + {'ok': _('Memory is fine.'), 'low': _('Memory is getting low.'), 'critical': _('Memory is almost full: close programs you do not use.')}[state]
        self.mem_text.setText(text)
        current = self.mem_list.currentItem().data(Qt.UserRole + 1) if self.mem_list.currentItem() else None
        self.mem_list.clear()
        for g in em.top_programs(10):
            it = QListWidgetItem(get_icon(g['name'], 'application-x-executable'), f"{g['name']}  —  {gb(g['mb'])}" + ('  ' + _('(desktop)') if g['protected'] else ''))
            it.setData(Qt.UserRole, g['pids']); it.setData(Qt.UserRole + 1, g['name']); it.setData(Qt.UserRole + 2, g['protected'])
            self.mem_list.addItem(it)
            if g['name'] == current:
                self.mem_list.setCurrentItem(it)
        item = self.mem_list.currentItem()
        self.mem_close.setEnabled(bool(item) and not item.data(Qt.UserRole + 2))
        if full:
            zi, ei = em.zram_installed(), em.earlyoom_installed()
            admin = shutil.which('pkexec') is not None
            for box, inst, on in ((self.mem_zram, zi, em.zram_active()), (self.mem_oom, ei, em.earlyoom_active())):
                box.blockSignals(True); box.setChecked(on); box.setEnabled(inst and admin); box.blockSignals(False)
            missing = [n for n, ok in (('zram-tools', zi), ('earlyoom', ei)) if not ok]
            self.mem_install.setVisible(bool(missing))
            self.mem_tools_hint.setText(_('Not installed: {list}.').replace('{list}', ', '.join(missing)) if missing else
                                        _('These two change the whole computer and ask for an administrator password.'))

    def memory_prefs_changed(self, *_a):
        self._em.save_prefs({'saver': self.mem_saver.isChecked(), 'warn': self.mem_warn.isChecked()})
        self.show_status(_('Saved.'))

    def memory_close_program(self):
        item = self.mem_list.currentItem()
        if item is None or item.data(Qt.UserRole + 2):
            return
        name = item.data(Qt.UserRole + 1)
        if QMessageBox.question(self, _('Close program'), _('Close {name}? Work that is not saved is lost.').replace('{name}', name),
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        n = self._em.close_program(item.data(Qt.UserRole) or [])
        self.show_status(_('{name} was asked to close.').replace('{name}', name) if n else _('Nothing was closed.'), error=not n)
        QTimer.singleShot(1500, self.memory_refresh)

    def memory_free_now(self):
        from eduka_common import send_menu_command
        import socket
        before = self._em.summary()['available']
        send_menu_command('trim')
        try:
            from eduka_common import RUNTIME_DIR
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as sk:
                sk.settimeout(1.0); sk.connect(str(RUNTIME_DIR/'panel.sock')); sk.sendall(b'trim\n')
        except OSError:
            pass
        freed = self._em.trim(qt=True)
        def report():
            gained = max(0, self._em.summary()['available'] - before) + freed
            self.show_status(_('Eduka-Desktop gave back {n} MB of memory.').replace('{n}', str(int(gained))))
            self.memory_refresh()
        QTimer.singleShot(1200, report)

    def memory_helper(self, flag, value):
        def done(result, error):
            ok, msg = result if result and not error else (False, str(error))
            self.memory_refresh(full=True)
            self.show_status(_(msg) if ok else _('Not changed: ') + _(msg), error=not ok)
        run_in_background(self, lambda: self._em.run_helper(flag, value), done)

    def memory_install(self):
        from eduka_common import terminal_command
        if not shutil.which('apt-get'):
            self.show_status(_('Install zram-tools and earlyoom with the package manager of this system.'), error=True); return
        try:
            proc = subprocess.Popen(terminal_command(self._em.install_command()), stdout=subprocess.DEVNULL,
                                    stderr=subprocess.DEVNULL, start_new_session=True)
        except Exception as e:
            self.show_status(_('Could not open a terminal: ') + str(e), error=True); return
        timer = QTimer(self); timer.setInterval(1500)
        def check():
            if proc.poll() is None: return
            timer.stop(); timer.deleteLater(); self.memory_refresh(full=True)
        timer.timeout.connect(check); timer.start()

    # ------------------------------------------------------------ display (0.11 RC3)
    @staticmethod
    def scale_preview(scale, accent='#3b87d4', w=92, h=58):
        """A window and a panel drawn at this scale (on 100 % they fill the
        same share of the picture as on a normal screen)."""
        pix = QPixmap(w, h); pix.fill(Qt.transparent)
        p = QPainter(pix); p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QColor('#a7b6c8')); p.setBrush(QColor('#eef3fa')); p.drawRoundedRect(QRectF(1, 1, w - 2, h - 2), 7, 7)
        k = scale
        bar = 6 * k
        p.setPen(Qt.NoPen); p.setBrush(QColor('#ffffff')); p.drawRoundedRect(QRectF(4, h - 4 - bar, w - 8, bar), bar / 2, bar / 2)
        p.setBrush(QColor(accent)); p.drawEllipse(QRectF(6, h - 4 - bar + 1, bar - 2, bar - 2))
        ww, wh = 46 * k, 28 * k
        win = QRectF(8, 6, min(ww, w - 14), min(wh, h - 14 - bar))
        p.setBrush(QColor('#ffffff')); p.setPen(QColor('#bac8da')); p.drawRoundedRect(win, 3 * k, 3 * k)
        p.setPen(Qt.NoPen); p.setBrush(QColor(accent)); p.drawRoundedRect(QRectF(win.x(), win.y(), win.width(), 5 * k), 2, 2)
        p.setBrush(QColor('#a7b6c8'))
        y = win.y() + 8 * k
        while y + 2 * k < win.bottom() - 2:
            p.drawRoundedRect(QRectF(win.x() + 3 * k, y, win.width() * 0.6, 2 * k), 1, 1); y += 5 * k
        p.end()
        return pix

    def page_display(self):
        import eduka_device as edev
        self._edev = edev
        p = UI.Page('Display', 'Screens, projectors and TVs; the size of everything on the screen; the kind of computer '
                    'Eduka-Desktop found.')
        # 1.1.29: duplicate, extend or one screen only, for every projector,
        # TV or monitor connected with a cable (eduka_settings_screens.py).
        if hasattr(self, 'display_screens_card'):
            self.display_screens_card(p.v)
            c = p.new_card('This computer')
        else:
            c = p.v
        try:
            prof = edev.profile()
        except Exception:
            prof = {'kind': 'desktop', 'kind_name': 'Desktop computer', 'icon': 'computer', 'vendor': '', 'model': '',
                    'batteries': [], 'keyboards': [], 'touchpads': [], 'touchscreens': [], 'screens': [], 'recommended_scale': 1.0, 'vm': ''}
        self._display_profile = prof
        row = QHBoxLayout(); row.setSpacing(14)
        pic = QLabel(); pic.setPixmap(get_icon(prof['icon'], 'computer').pixmap(56, 56)); row.addWidget(pic, 0, Qt.AlignTop)
        info = QVBoxLayout(); info.setSpacing(3)
        title = QLabel(_(prof['kind_name'])); title.setObjectName('sectionTitle'); info.addWidget(title)
        model = ' '.join(x for x in (prof.get('vendor', ''), prof.get('model', '')) if x and x.lower() not in ('to be filled by o.e.m.', 'default string'))
        facts = []
        if prof.get('vm'):
            facts.append(_('Runs in a virtual machine ({name}).').replace('{name}', prof['vm']))
        if model:
            facts.append(model)
        facts += [_(k.split(': ', 1)[0]) + (': ' + k.split(': ', 1)[1] if ': ' in k else '') for k in edev.keyboard_text(prof)]
        if prof['touchpads']:
            facts.append(_('Touchpad: ') + prof['touchpads'][0])
        if prof['touchscreens']:
            facts.append(_('Touch screen: ') + prof['touchscreens'][0])
        if prof['batteries']:
            facts.append(_('Battery: ') + ', '.join(prof['batteries']))
        for scr in prof['screens']:
            inches, dpi = edev.screen_facts(scr)
            line = f"{scr['name']}: {scr['width']} × {scr['height']}"
            if inches:
                line += ' · ' + _('{n} inches').replace('{n}', f'{inches:g}') + ' · ' + _('{n} dots per inch').replace('{n}', str(int(dpi)))
            if scr['built_in']:
                line += ' · ' + _('built in')
            facts.append(line)
        for fact in facts or [_('No details found.')]:
            lab = QLabel(fact); lab.setWordWrap(True); lab.setTextInteractionFlags(Qt.TextSelectableByMouse); info.addWidget(lab)
        row.addLayout(info, 1); c.addLayout(row)
        c.addWidget(UI.hint_label('Eduka-Desktop uses this to set Num Lock, the touchpad key and the recommended scale.'))

        sc = p.new_card('Scale')
        sc.addWidget(UI.hint_label('Makes text, icons, panels and windows bigger together. 100 % is the normal size.'))
        # 1.2.2: used at once, without logging out.
        # 1.2.10: every program and the window buttons follow (eduka_device, eduka_wm_scale).
        sc.addWidget(UI.hint_label('A new size is used at once: Eduka-Panel, Eduka-Desktop, the desktop icons, the '
                                   'title bars and buttons of the windows and Eduka-Settings start again in it. '
                                   'Programs that are open keep their size until they are started again; after '
                                   'logging out every program follows (also Firefox, Chromium and GTK programs).'))
        cur = edev.read_display() or {'scale': 1.0, 'auto': False}
        rec = prof.get('recommended_scale', 1.0)
        from PyQt5.QtWidgets import QButtonGroup
        grid = QGridLayout(); grid.setSpacing(8); self.scale_cards = {}; group = QButtonGroup(self); self.scale_group = group
        accent = theme_accent() if callable(theme_accent) else '#3b87d4'
        # 1.2.3: 100 to 200 %, three in a row (Qt 5 cuts windows below 100 %).
        for i, value in enumerate(edev.SCALES):
            text = f'{round(value * 100)} %' + ('\n' + _('Recommended') if value == rec else '')
            card = QToolButton(); card.setObjectName('posCard'); card.setCheckable(True); card.setText(text)
            card.setIcon(QIcon(self.scale_preview(value, accent, 80, 50))); card.setIconSize(QSize(80, 50))
            card.setToolButtonStyle(Qt.ToolButtonTextUnderIcon); card.setCursor(Qt.PointingHandCursor)
            card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed); card.setMinimumHeight(100)
            card.setAccessibleName(_('Scale {n} percent').replace('{n}', str(round(value * 100))))
            card.setChecked(abs(value - cur['scale']) < 0.01)
            card.clicked.connect(lambda _c=False, v=value: (self.set_display_scale(v), self.show_scale_value(v)))
            group.addButton(card); grid.addWidget(card, i // 3, i % 3); self.scale_cards[value] = card
        sc.addLayout(grid)
        # Any size by hand (1.2.1): the slider, − and + (5 % a click) or the mouse wheel.
        row = QHBoxLayout(); row.setSpacing(8)
        row.addWidget(QLabel(_('Custom size')))
        self.scale_slider = _StepSlider(Qt.Horizontal); self.scale_slider.setRange(round(edev.SCALE_MIN * 100), round(edev.SCALE_MAX * 100))
        self.scale_slider.setSingleStep(5); self.scale_slider.setPageStep(25)
        self.scale_slider.setAccessibleName(_('Custom size')); self.scale_slider.setMinimumWidth(180)
        steps = []
        for text, delta, name in (('−', -5, _('Smaller')), ('+', 5, _('Bigger'))):
            b = QToolButton(); b.setText(text); b.setFixedSize(34, 34); b.setAutoRepeat(True)
            b.setAutoRepeatDelay(400); b.setAutoRepeatInterval(160); b.setCursor(Qt.PointingHandCursor)
            b.setStyleSheet('font-size:16px;font-weight:800;'); b.setToolTip(name); b.setAccessibleName(name)
            b.clicked.connect(lambda _c=False, d=delta: self.scale_slider.setValue(self.scale_slider.value() + d))
            steps.append(b)
        self.scale_value = QLabel(''); self.scale_value.setMinimumWidth(56); self.scale_value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row.addWidget(steps[0]); row.addWidget(self.scale_slider, 1); row.addWidget(steps[1]); row.addWidget(self.scale_value)
        sc.addLayout(row)
        # The custom size is used when the slider is let go, or a moment after
        # the last − / + click or wheel step (1.2.2: everything starts again).
        self._scale_timer = QTimer(self); self._scale_timer.setSingleShot(True); self._scale_timer.setInterval(1200)
        self._scale_timer.timeout.connect(self.scale_slider_done)
        self.scale_slider.valueChanged.connect(self.scale_slider_moved)
        self.scale_slider.sliderReleased.connect(lambda: self._scale_timer.start(300))
        self.show_scale_value(cur['scale'])
        self.scale_state = UI.hint_label(''); sc.addWidget(self.scale_state)
        # 1.2.3: smaller than 100 % is no longer offered; smaller letters are.
        sc.addWidget(UI.hint_label('Smaller than 100 % cuts windows off, so it is not offered. Smaller letters: '
                                   'Fonts → Text scaling factor.'))
        actions = QHBoxLayout(); actions.addStretch(1)
        out = QPushButton(get_icon('system-log-out'), ' ' + _('Log out now')); out.clicked.connect(self.logout_for_scale)
        actions.addWidget(out); sc.addLayout(actions)
        self.update_scale_state(cur['scale'], applied=True)
        self.display_graphics_card(p)
        return p.finish()

    def display_graphics_card(self, p):
        """Graphics cards and their drivers; hybrid graphics (since 0.11)."""
        try:
            import eduka_gpu as eg
            cards = eg.gpus()
        except Exception:
            return
        g = p.new_card('Graphics')
        if not cards:
            g.addWidget(UI.hint_label('No graphics card was found (or this is a virtual machine without one).'))
        for c in cards:
            text = f"{c['vendor']}" + (f" — {_('driver')} {c['driver']}" if c['driver'] else ' — ' + _('no driver'))
            if c['boot'] and len(cards) > 1:
                text += ' (' + _('built in, shows the screen') + ')'
            lab = QLabel(text); lab.setTextFormat(Qt.PlainText); g.addWidget(lab)
        for _level, hint in eg.hints(cards, _):
            g.addWidget(UI.hint_label(hint))
        dedicated = eg.dedicated(cards)
        if dedicated:
            box = QCheckBox(_('Games and programs that ask for it start on the dedicated {vendor} card').replace('{vendor}', dedicated['vendor']))
            box.setProperty('eduka_no_live', True); box.setChecked(eg.read_prefs()['auto'])
            box.toggled.connect(lambda on: (eg.save_prefs({'auto': on}), self.show_status(_('Saved.'))))
            g.addWidget(box)
            g.addWidget(UI.hint_label('Any program: right-click it in Eduka-Desktop → "Run with the dedicated graphics card". '
                                      'The built-in card saves battery for everything else.'))
        if any(c['virtual'] for c in cards):
            g.addWidget(UI.hint_label('This is a virtual machine: 3D graphics are drawn by the processor; the Eduka-Low-Theme is the fastest here.'))

    def show_scale_value(self, value):
        """The custom-size slider and its number follow a chosen size."""
        slider = getattr(self, 'scale_slider', None)
        if slider is None:
            return
        slider.blockSignals(True); slider.setValue(round(value * 100)); slider.blockSignals(False)
        self.scale_value.setText(f'{round(value * 100)} %')

    def scale_slider_moved(self, v):
        snapped = int(round(v / 5.0) * 5)
        if snapped != v:
            self.scale_slider.blockSignals(True); self.scale_slider.setValue(snapped); self.scale_slider.blockSignals(False)
        self.scale_value.setText(f'{snapped} %')
        # The ready-made size with this value is marked, or none.
        self.scale_group.setExclusive(False)
        for value, card in self.scale_cards.items():
            card.setChecked(round(value * 100) == snapped)
        self.scale_group.setExclusive(True)
        self._scale_timer.start()

    def scale_slider_done(self):
        if self.scale_slider.isSliderDown():
            self._scale_timer.start(); return       # still dragged
        value = self.scale_slider.value() / 100
        cur = self._edev.read_display() or {'scale': 1.0}
        if abs(value - cur['scale']) > 0.001:
            self.set_display_scale(value)

    def update_scale_state(self, value, applied=False):
        rec = self._display_profile.get('recommended_scale', 1.0)
        self.scale_state.setText(_('Recommended for this screen: {n} %.').replace('{n}', str(round(rec * 100))))

    def set_display_scale(self, value):
        cur = self._edev.read_display() or {'scale': 1.0}
        try:
            self._edev.apply_scale(value)
            if value >= 1.5:
                # A bigger pointer with a big scale (the Accessibility choice wins when it is bigger).
                import eduka_a11y as ea
                if ea.pointer_size() < round(24 * value):
                    ea.set_pointer_size(min(64, round(24 * value)))
        except Exception as e:
            self.show_status(_('Not changed: ') + str(e), error=True); return
        self.update_scale_state(value)
        if abs(value - cur['scale']) < 0.001:
            return
        self.show_status(_('Scale {n} %: Eduka-Desktop starts again in the new size.').replace('{n}', str(round(value * 100))))
        self.apply_scale_now()

    def apply_scale_now(self):
        """1.2.2: the new scale at once, without logging out. Qt reads the
        scale only when a program starts, so Eduka-Panel (with Eduka-Norra),
        Eduka-Desktop (with Eduka-Quick) and Eduka-Settings start again; the
        desktop icons follow when no file manager window is open
        (eduka_device.restart_desktop_icons)."""
        from eduka_common import request_panel_restart, send_menu_command
        import sys
        request_panel_restart()
        send_menu_command('restart')
        safe_popen([sys.executable, str(Path(self._edev.__file__).resolve()), '--restart-desktop'])
        self.setEnabled(False)
        QTimer.singleShot(450, self.restart_for_scale)

    def restart_for_scale(self):
        from eduka_common import restart_self
        try:
            restart_self(args=['--page', 'display', '--show', 'scale'])
        except OSError:
            self.setEnabled(True)

    def show_scale_card(self):
        """After starting again in the new size: the Scale card in view."""
        from PyQt5.QtWidgets import QScrollArea
        target = next((c for c in getattr(self, 'scale_cards', {}).values() if c.isChecked()), None) \
            or getattr(self, 'scale_slider', None)
        area = target.parentWidget() if target is not None else None
        while area is not None and not isinstance(area, QScrollArea):
            area = area.parentWidget()
        if area is not None:
            area.ensureWidgetVisible(target, 0, int(area.viewport().height() * 0.4))

    def logout_for_scale(self):
        if QMessageBox.question(self, _('Log out'), _('Log out now? Save your work in other programs first.'),
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes:
            safe_popen(['eduka-session-action', '--now', 'logout'])

    # ------------------------------------------------------------ shortcuts (0.11 RC3)
    SHORTCUT_STATES = {'on': 'On', 'custom': 'Your own key', 'off': 'Off', 'taken': 'Used by: {what}',
                       'wm': 'Used by the window manager', 'missing': 'No program for it on this computer'}

    def page_shortcuts(self):
        import eduka_shortcuts as es
        self._es = es
        p = UI.Page('Shortcuts', 'The shortcuts of LXQt and the Windows shortcuts people know, in one list. A key that '
                                 'LXQt, you or the window manager already use is never given a second job.')
        top = QHBoxLayout(); top.setSpacing(10)
        self.sc_enabled = QCheckBox('Use the Windows shortcuts and the sound and media keys')
        self.sc_enabled.setAccessibleDescription(_('Super+E, Super+D, Super+L, Super+arrows, Super+Shift+S and more'))
        top.addWidget(self.sc_enabled, 1)
        self.sc_apply = QPushButton(get_icon('view-refresh'), ' ' + _('Apply now'))
        self.sc_apply.setToolTip(_('Restarts the LXQt shortcut service so the keys work at once'))
        top.addWidget(self.sc_apply)
        p.v.addLayout(top)
        self.sc_state = UI.hint_label(''); p.v.addWidget(self.sc_state)
        self.sc_tree = QTreeWidget(); self.sc_tree.setObjectName('shortcutTree')
        self.sc_tree.setColumnCount(3); self.sc_tree.setHeaderLabels([_('Keys'), _('What it does'), _('State')])
        self.sc_tree.setRootIsDecorated(False); self.sc_tree.setUniformRowHeights(True); self.sc_tree.setAlternatingRowColors(True)
        self.sc_tree.setSelectionMode(QAbstractItemView.NoSelection); self.sc_tree.setFocusPolicy(Qt.StrongFocus)
        self.sc_tree.setMinimumHeight(380)
        hdr = self.sc_tree.header(); hdr.setSectionResizeMode(0, QHeaderView.ResizeToContents)
        hdr.setSectionResizeMode(1, QHeaderView.Stretch); hdr.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        p.v.addWidget(self.sc_tree, 1)
        p.v.addWidget(UI.hint_label('Untick a line to free its key. Keys you changed with LXQt\'s shortcut editor '
                                    '(lxqt-config-globalkeyshortcuts) are kept. Super alone opens Eduka-Desktop.'))
        self.sc_enabled.toggled.connect(self.shortcuts_changed)
        self.sc_apply.clicked.connect(lambda: self.apply_shortcuts(force=True))
        self.sc_tree.itemChanged.connect(self.shortcut_item_changed)
        self.load_shortcuts()
        return p.finish()

    def load_shortcuts(self):
        es = self._es
        prefs = es.read_prefs()
        self._sc_loading = True
        self.sc_enabled.blockSignals(True); self.sc_enabled.setChecked(prefs['enabled']); self.sc_enabled.blockSignals(False)
        try:
            rows = es.plan(prefs=prefs)
        except Exception:
            rows = []
        self.sc_tree.clear()
        bold = QFont(); bold.setBold(True)
        active = 0
        for g in es.GROUPS:
            head = QTreeWidgetItem([_(g), '', '']); head.setFont(0, bold); head.setFlags(Qt.ItemIsEnabled)
            self.sc_tree.addTopLevelItem(head); head.setFirstColumnSpanned(True)
            for keys, label, group in es.BUILT_IN:
                if group == g:
                    it = QTreeWidgetItem(['   ' + _(keys), _(label), _('Built in')]); it.setFlags(Qt.ItemIsEnabled)
                    self.sc_tree.addTopLevelItem(it)
            for action, keys, label, group, state, detail in rows:
                if group != g:
                    continue
                text = self.SHORTCUT_STATES.get(state, state)
                it = QTreeWidgetItem([' ' + ', '.join(_(es.human(k)) for k in keys), _(label),
                                      _(text).replace('{what}', detail or '?')])
                it.setData(0, Qt.UserRole, action)
                it.setFlags(Qt.ItemIsEnabled | Qt.ItemIsUserCheckable)
                it.setCheckState(0, Qt.Unchecked if state == 'off' else Qt.Checked)
                if state in ('taken', 'wm', 'missing'):
                    for col in range(3):
                        it.setForeground(col, QColor('#8a9a95'))
                if state in ('on', 'custom'):
                    active += 1
                self.sc_tree.addTopLevelItem(it)
        wm = es.running_wm()
        self.sc_state.setText(_('{n} Eduka shortcuts are active.').replace('{n}', str(active)) + ' ' +
                              (_('Window manager: {wm}.').replace('{wm}', wm) if wm else ''))
        self.sc_tree.setEnabled(prefs['enabled'])
        self._sc_loading = False

    def shortcut_item_changed(self, item, column):
        if getattr(self, '_sc_loading', False) or column != 0 or item.data(0, Qt.UserRole) is None:
            return
        prefs = self._es.read_prefs()
        action = item.data(0, Qt.UserRole)
        off = set(prefs['off'])
        (off.discard if item.checkState(0) == Qt.Checked else off.add)(action)
        prefs['off'] = sorted(off)
        self._es.save_prefs(prefs)
        self.apply_shortcuts()

    def shortcuts_changed(self, on):
        prefs = self._es.read_prefs(); prefs['enabled'] = bool(on)
        self._es.save_prefs(prefs)
        self.apply_shortcuts()

    def apply_shortcuts(self, force=False):
        es = self._es
        self.sc_apply.setEnabled(False)
        def done(result, error):
            self.sc_apply.setEnabled(True)
            self.load_shortcuts()
            if error:
                self.show_status(_('Shortcuts not changed: ') + str(error), error=True)
            else:
                self.show_status(_('Shortcuts saved; the keys work now.') if es.daemon_running()
                                 else _('Shortcuts saved; they work from the next login.'))
        run_in_background(self, lambda: es.apply_now(), done)

    # ------------------------------------------------------------ date and time
    def page_datetime(self):
        import eduka_datetime as ed
        self._ed = ed
        p = UI.Page('Date & Time', 'The clock and the time zone of this computer. With network time the clock is '
                                   'always right; Sync now also finds the time zone of the place you are.')
        top = QHBoxLayout(); top.setSpacing(14)
        clock = QVBoxLayout(); clock.setSpacing(0)
        self.dt_time = QLabel(''); self.dt_time.setObjectName('bigClock'); self.dt_time.setAccessibleName('Time now')
        self.dt_time.setStyleSheet('font-size:30px;font-weight:800;')
        self.dt_date = QLabel(''); self.dt_date.setObjectName('cardTitle')
        self.dt_zone = QLabel(''); self.dt_zone.setObjectName('fieldHint')
        for w in (self.dt_time, self.dt_date, self.dt_zone): clock.addWidget(w)
        top.addLayout(clock, 1)
        self.dt_sync = QPushButton(get_icon('emblem-synchronizing', ['view-refresh', 'preferences-system-time']), ' ' + _('Sync now'))
        self.dt_sync.setObjectName('primaryButton'); self.dt_sync.setMinimumHeight(38); self.dt_sync.clicked.connect(self.sync_time_now)
        self.dt_sync.setToolTip(_('Set the clock from network time and follow the time zone of this place'))
        top.addWidget(self.dt_sync, 0, Qt.AlignTop)
        p.v.addLayout(top)
        f = UI.form()
        self.dt_ntp = QCheckBox('Set the clock automatically from the internet (network time)')
        self.dt_ntp.clicked.connect(self.change_ntp)
        self.dt_ntp_state = UI.hint_label('')
        box = QVBoxLayout(); box.setSpacing(3); box.addWidget(self.dt_ntp); box.addWidget(self.dt_ntp_state)
        f.addRow('Network time', box)
        zone = QHBoxLayout(); zone.setSpacing(8)
        self.dt_region = QComboBox(); self.dt_region.setAccessibleName('Region'); self.dt_region.setMinimumWidth(130)
        self.dt_city = QComboBox(); self.dt_city.setAccessibleName('City'); self.dt_city.setMinimumWidth(220)
        self.dt_city.setMaxVisibleItems(18)
        zone.addWidget(self.dt_region); zone.addWidget(self.dt_city, 1)
        self.dt_detect = QPushButton(get_icon('find-location', ['mark-location', 'applications-internet']), ' ' + _('Find'))
        self.dt_detect.setToolTip(_('Find the time zone of this place on the internet')); self.dt_detect.clicked.connect(self.detect_time_zone)
        zone.addWidget(self.dt_detect)
        self.dt_auto_zone = QCheckBox('Follow the time zone of the place when the clock is synced')
        self.dt_auto_zone.clicked.connect(lambda on: self._ed.save_config({'auto_timezone': bool(on)}))
        zbox = QVBoxLayout(); zbox.setSpacing(6); zbox.addLayout(zone); zbox.addWidget(self.dt_auto_zone)
        f.addRow('Time zone', zbox)
        p.v.addLayout(f)

        c = p.new_card('Set the clock by hand')
        g = UI.form()
        manual = QHBoxLayout(); manual.setSpacing(8)
        self.dt_edit = QDateTimeEdit(); self.dt_edit.setCalendarPopup(True); self.dt_edit.setDisplayFormat('yyyy-MM-dd  HH:mm')
        self.dt_edit.setAccessibleName('Date and time'); self.dt_edit.setMinimumWidth(190)
        self.dt_set = QPushButton(_('Set the clock')); self.dt_set.clicked.connect(self.set_clock_by_hand)
        manual.addWidget(self.dt_edit); manual.addWidget(self.dt_set); manual.addStretch(1)
        g.addRow('Date and time', manual)
        g.addRow('', UI.hint_label('Switch network time off first. Setting the clock asks for an administrator password.'))
        self.dt_rtc = QCheckBox('The hardware clock keeps local time (Windows is also on this computer)')
        self.dt_rtc.clicked.connect(self.change_local_rtc)
        g.addRow('Hardware clock', self.dt_rtc)
        c.addLayout(g)
        row = QHBoxLayout()
        row.addWidget(UI.hint_label('The look of the clock (24 hours, seconds, LED face, weather) is in Eduka-Panel → Clock.'), 1)
        look = QPushButton(get_icon('preferences-system-time'), ' ' + _('Clock settings')); look.clicked.connect(lambda: self.open_page('clock'))
        row.addWidget(look)
        p.outer.addLayout(row)
        self._dt_status = {}; self._dt_busy = False
        self.dt_region.currentIndexChanged.connect(self.fill_cities)
        self.dt_city.activated.connect(self.choose_time_zone)
        self._dt_timer = QTimer(self); self._dt_timer.timeout.connect(self.tick_datetime); self._dt_timer.start(1000)
        self.tick_datetime()
        QTimer.singleShot(0, self.load_datetime)
        return p.finish()

    def tick_datetime(self):
        if not self.dt_time.isVisible() and self.dt_time.text():
            return
        now = QDateTime.currentDateTime(); loc = QLocale()
        self.dt_time.setText(now.toString('HH:mm:ss'))
        self.dt_date.setText(loc.toString(now.date(), QLocale.LongFormat))
        zone = self._dt_status.get('timezone') or self._ed.local_zone()
        self.dt_zone.setText(zone.replace('_', ' ') + '  ·  ' + self._ed.zone_offset_text(zone))

    def load_datetime(self):
        def done(st, error):
            if error or not st: st = {'timezone': self._ed.local_zone(), 'available': False}
            self._dt_status = st
            zone = st.get('timezone') or 'UTC'
            regions = sorted({z.split('/', 1)[0] for z in self._ed.zones() if '/' in z}) + ['UTC']
            self.dt_region.blockSignals(True); self.dt_region.clear()
            for r in regions: self.dt_region.addItem(_(r), r)
            region = zone.split('/', 1)[0] if '/' in zone and zone in self._ed.zones() else 'UTC'
            self.dt_region.setCurrentIndex(max(0, self.dt_region.findData(region)))
            self.dt_region.blockSignals(False)
            self.fill_cities(select=zone)
            self.dt_auto_zone.setChecked(bool(self._ed.read_config().get('auto_timezone', True)))
            self.update_datetime_state()
        run_in_background(self, self._ed.status, done)

    def update_datetime_state(self):
        st = self._dt_status
        self.dt_ntp.setChecked(bool(st.get('ntp')))
        self.dt_ntp.setEnabled(bool(st.get('can_ntp')) and not self._dt_busy)
        if not st.get('available'):
            text = _('The clock service (systemd-timedated) is not running here, so the clock cannot be changed.')
        elif not st.get('can_ntp'):
            text = _('No network time service is installed; install systemd-timesyncd. Sync now then reads the time from a web server.')
        elif st.get('ntp') and st.get('synced'):
            text = _('The clock follows network time and is synchronized.')
        elif st.get('ntp'):
            text = _('The clock follows network time; it is not synchronized yet (no internet?).')
        else:
            text = _('Network time is off: the clock only keeps its own time.')
        self.dt_ntp_state.setText(text)
        manual = bool(st.get('available')) and not st.get('ntp') and not self._dt_busy
        self.dt_edit.setEnabled(manual); self.dt_set.setEnabled(manual)
        if not self.dt_edit.hasFocus(): self.dt_edit.setDateTime(QDateTime.currentDateTime())
        self.dt_rtc.setChecked(bool(st.get('local_rtc'))); self.dt_rtc.setEnabled(bool(st.get('available')) and not self._dt_busy)
        for w in (self.dt_sync, self.dt_detect, self.dt_city, self.dt_region):
            w.setEnabled(bool(st.get('available')) and not self._dt_busy)

    def fill_cities(self, *_a, select=None):
        region = self.dt_region.currentData() or 'UTC'
        self.dt_city.blockSignals(True); self.dt_city.clear()
        names = ['UTC'] if region == 'UTC' else [z for z in self._ed.zones() if z.startswith(region + '/')]
        for z in names:
            label = z.split('/', 1)[1].replace('_', ' ').replace('/', ' / ') if '/' in z else z
            self.dt_city.addItem(f'{label}   ({self._ed.zone_offset_text(z)})', z)
        current = select or self._dt_status.get('timezone')
        if current in ('Etc/UTC', 'Etc/UCT', 'UCT', 'Universal', 'Zulu', 'Etc/Zulu', 'Etc/Universal', 'GMT', 'Etc/GMT'):
            current = 'UTC'
        idx = self.dt_city.findData(current)
        self.dt_city.setCurrentIndex(idx if idx >= 0 else 0)
        self.dt_city.blockSignals(False)

    def _dt_run(self, work, message, after=None):
        self._dt_busy = True; self.update_datetime_state()
        def done(result, error):
            self._dt_busy = False
            ok, text = (result if isinstance(result, tuple) else (bool(result), '')) if not error else (False, str(error))
            if after: after(ok, text)
            if message:
                self.show_status(_(message) if ok else (_(text) if text else _('The clock could not be changed.')), error=not ok)
            self.load_datetime()
        run_in_background(self, work, done)

    def choose_time_zone(self, *_a):
        zone = self.dt_city.currentData()
        if zone and zone != self._dt_status.get('timezone'):
            self._dt_run(lambda: self._ed.set_zone(zone), 'Time zone changed.')

    def change_ntp(self, on):
        self._dt_run(lambda: self._ed.set_ntp(bool(on)), 'Network time switched on.' if on else 'Network time switched off.')

    def change_local_rtc(self, on):
        self._dt_run(lambda: self._ed.set_local_rtc(bool(on)), 'Hardware clock mode changed.')

    def set_clock_by_hand(self):
        stamp = self.dt_edit.dateTime().toSecsSinceEpoch()
        self._dt_run(lambda: self._ed.set_time(stamp), 'The clock is set.')

    def detect_time_zone(self):
        def work():
            zone = self._ed.detect_zone()
            if not zone:
                return False, 'The time zone could not be found on the internet.'
            if zone == self._ed.local_zone():
                return True, ''
            return self._ed.set_zone(zone)
        self._dt_run(work, 'The time zone follows this place.')

    def sync_time_now(self):
        self.dt_sync.setText(' ' + _('Syncing…'))
        def work():
            res = self._ed.sync_now(follow_zone=self.dt_auto_zone.isChecked())
            return res['ok'], res['message']
        def after(ok, text):
            self.dt_sync.setText(' ' + _('Sync now'))
            if ok and text: QTimer.singleShot(0, lambda: self.show_status(_(text)))
        self._dt_run(work, None, after)

    # ------------------------------------------------------------ overview
    def page_overview(self):
        """All Settings (1.1.28): one card per group of the side bar, a tile with
        a short description for every page, and the search over all of them."""
        p = UI.Page('All Settings', 'Every setting of Edukasaun Desktop Suite in one place. Type to search, or choose a tile.')
        self.ov_search = QLineEdit(); self.ov_search.setPlaceholderText(_('Search settings')); self.ov_search.setClearButtonEnabled(True)
        self.ov_search.setAccessibleName(_('Search settings')); self.ov_search.setMinimumHeight(36); self.ov_search.setObjectName('ovSearch')
        self.ov_search.addAction(get_icon('edit-find', 'system-search'), QLineEdit.LeadingPosition)
        self.ov_search.textChanged.connect(self.filter_overview)
        p.v.addWidget(self.ov_search)
        # One search box only (1.1.28): "Find a setting" in the side bar
        # filters these tiles; this field stays hidden and in step with it.
        self.ov_search.hide()
        index = {}
        for title, entries in SETTINGS_SECTIONS:
            for key, name, icon, words, *desc in entries:
                index[key] = (name, icon, words, desc[0] if desc else '', title)
        # 1.2.2: this computer at a glance, first.
        self.overview_computer(p.v)
        self.pc_card = p.v.parentWidget()
        titles = {'PERSONALIZE': 'Personalize', 'EDUKA DESKTOP': 'Eduka Desktop', 'NETWORK & DEVICES': 'Network & Devices',
                  'SYSTEM': 'System'}
        self.ov_sections = []
        groups = [(titles.get(g, g.title()), [(k, n, i) for _nk, _nn, _ni, subs in e for k, n, i, _b in subs])
                  for g, e in getattr(self, 'nav_groups', []) if g]
        tools = [(k, index[k][0], index[k][1]) for t, es in SETTINGS_SECTIONS if t == 'Advanced tools'
                 for k, *_r in es if tool_command(k)]
        if tools:
            groups.append(('Advanced tools', tools))
        for gi, (title, items) in enumerate(groups):
            card = p.new_card()
            head = QLabel(_(title)); head.setObjectName('overviewGroup'); card.addWidget(head)
            box = QWidget(); box.setObjectName('tileBox'); flow = FlowLayout(box, 10)
            tiles = []
            for key, name, icon in items:
                _n, icon2, words, desc, _t = index.get(key, (name, icon, '', '', title))
                if key == 'quick':
                    ic = quick_icon(32)
                elif hasattr(self, 'sub_icon') and not key.startswith('@'):
                    ic = self.sub_icon(key, icon or icon2)
                else:
                    ic = get_icon(icon or icon2, 'preferences-system')
                text = _(desc) if desc else ''
                if key.startswith('@'):
                    text = text + ' (' + str(tool_command(key)) + ')'
                tile = SettingTile(ic, _(name), text)
                tile.clicked.connect(lambda _c=False, k=key: self.open_overview_key(k))
                tile.words = ' '.join([name, _(name), words, desc, _(desc) if desc else '', title, _(title)]).casefold()
                flow.addWidget(tile); tiles.append(tile)
            card.addWidget(box)
            self.ov_sections.append((head, box, tiles, card))
        self.ov_empty = UI.hint_label('No setting was found. Try another word.'); self.ov_empty.hide(); p.v.addWidget(self.ov_empty)
        return p.finish()

    def filter_overview(self, text):
        q = text.strip().casefold()
        words = [w for w in re.split(r'\s+', q) if w]
        found = 0
        if getattr(self, 'pc_card', None) is not None:
            self.pc_card.setVisible(not words)
        for head, box, tiles, _card in self.ov_sections:
            shown = 0
            for tile in tiles:
                ok = all(w in tile.words for w in words)
                tile.setVisible(ok); shown += ok
            head.setVisible(shown > 0); box.setVisible(shown > 0)
            parent = box.parentWidget()
            if parent is not None and parent.objectName() == 'card':
                parent.setVisible(shown > 0)
            found += shown
        self.ov_empty.setVisible(bool(words) and not found)
        if hasattr(self, 'nav_search') and self.nav_search.text() != text:
            self.nav_search.blockSignals(True); self.nav_search.setText(text); self.nav_search.blockSignals(False)

    # ------------------------------------------------------------ this computer (1.2.2)
    def overview_computer(self, lay):
        """The maker and model, processor, memory, storage, graphics, screen,
        battery and system at the top of All Settings (eduka_sysinfo). It is
        read beside the window, so Eduka-Settings opens as fast as before."""
        head = QHBoxLayout(); head.setSpacing(14)
        self.pc_icon = QLabel(); self.pc_icon.setFixedSize(56, 56); self.pc_icon.setAlignment(Qt.AlignCenter)
        self.pc_icon.setPixmap(get_icon('computer', 'video-display').pixmap(48, 48))
        head.addWidget(self.pc_icon, 0, Qt.AlignTop)
        texts = QVBoxLayout(); texts.setSpacing(2)
        self.pc_title = QLabel(_('This computer')); self.pc_title.setObjectName('tileTitle')
        font = self.pc_title.font(); font.setPointSizeF(font.pointSizeF() * 1.3); self.pc_title.setFont(font)
        self.pc_title.setTextInteractionFlags(Qt.TextSelectableByMouse); self.pc_title.setWordWrap(True)
        self.pc_sub = QLabel(_('Reading the details of this computer…')); self.pc_sub.setObjectName('fieldHint')
        self.pc_sub.setWordWrap(True)
        texts.addWidget(self.pc_title); texts.addWidget(self.pc_sub)
        head.addLayout(texts, 1)
        self.pc_copy = QPushButton(get_icon('edit-copy'), ' ' + _('Copy details'))
        self.pc_copy.setToolTip(_('Copies these details, for a teacher, a repair shop or a forum.'))
        self.pc_copy.setEnabled(False); self.pc_copy.clicked.connect(self.copy_computer_details)
        head.addWidget(self.pc_copy, 0, Qt.AlignTop)
        lay.addLayout(head)
        self.pc_grid = QGridLayout(); self.pc_grid.setHorizontalSpacing(22); self.pc_grid.setVerticalSpacing(10)
        self.pc_grid.setColumnStretch(0, 1); self.pc_grid.setColumnStretch(1, 1)
        lay.addLayout(self.pc_grid)
        self.pc_info = None
        run_in_background(self, self.read_computer, self.show_computer)

    @staticmethod
    def read_computer():
        import eduka_sysinfo as esi
        info = esi.summary()
        try:
            import eduka_device as edev
            scr = edev.main_screen()
            info['_screen'] = (scr, edev.screen_facts(scr)) if scr else None
        except Exception:
            info['_screen'] = None
        return info

    def show_computer(self, info, error=None):
        import eduka_sysinfo as esi
        from eduka_common import VERSION
        if error is not None or not info:
            self.pc_sub.setText(_('The details of this computer could not be read.')); return
        screen = QApplication.primaryScreen()
        ratio = screen.devicePixelRatio() if screen is not None else 1.0
        scr = info.pop('_screen', None)
        if scr:
            s, (inches, _dpi) = scr
            text = f"{s['width']} × {s['height']}"
        elif screen is not None:
            inches, size = None, screen.size()
            text = f'{round(size.width() * ratio)} × {round(size.height() * ratio)}'
        else:
            inches, text = None, ''
        if text:
            if inches:
                text += ' · ' + _('{n} inches').replace('{n}', f'{inches:g}')
            if abs(ratio - 1.0) > 0.01:
                text += ' · ' + _('scale {n} %').replace('{n}', str(round(ratio * 100)))
            info['screen'] = text
        info['desktop'] = f'Edukasaun Desktop Suite {VERSION} · LXQt'
        self.pc_info = info
        self.pc_title.setText(esi.title(info, _))
        kind = _(esi.KIND_TEXT.get(info.get('kind'), 'Computer'))
        self.pc_sub.setText(' · '.join(b for b in (kind if info.get('model') and info.get('kind') != 'vm' else '',
                                                    info.get('system') or '') if b))
        self.pc_icon.setPixmap(get_icon(*esi.kind_icon(info.get('kind'))).pixmap(48, 48))
        for i, (key, label, value, icon) in enumerate(esi.facts(info, _)):
            cell = QHBoxLayout(); cell.setSpacing(10)
            ic = QLabel(); ic.setFixedSize(22, 22); ic.setPixmap(get_icon(icon, 'preferences-system').pixmap(20, 20))
            cell.addWidget(ic, 0, Qt.AlignTop)
            col = QVBoxLayout(); col.setSpacing(0)
            name = QLabel(label); name.setObjectName('fieldHint')
            val = QLabel(value); val.setWordWrap(True); val.setTextInteractionFlags(Qt.TextSelectableByMouse)
            val.setAccessibleName(f'{label}: {value}')
            col.addWidget(name); col.addWidget(val)
            cell.addLayout(col, 1)
            self.pc_grid.addLayout(cell, i // 2, i % 2, Qt.AlignTop)
        self.pc_copy.setEnabled(True)

    def copy_computer_details(self):
        import eduka_sysinfo as esi
        if not self.pc_info:
            return
        QApplication.clipboard().setText(esi.text(self.pc_info, _))
        if hasattr(self, 'show_status'):
            self.show_status(_('The details of this computer were copied.'))

    def open_overview_key(self, key):
        if key.startswith('@'):
            cmd = tool_command(key)
            if cmd and safe_popen([cmd]):
                self.show_status(_('{tool} opened.').replace('{tool}', cmd))
            else:
                self.show_status(_('This tool is not installed.'), error=True)
        else:
            self.open_page(key)

    # ------------------------------------------------------------ privacy
    def page_privacy(self):
        p = UI.Page('Privacy', 'What this computer remembers about your work: recent files, small pictures of '
                               'files and the trash. Edukasaun sends nothing about you anywhere.')
        f = UI.form()
        self.priv_recent = self._own(QCheckBox('Remember the files I opened (recent files)'))
        self.priv_recent.clicked.connect(self.change_recent_files)
        clear = QPushButton(get_icon('edit-clear-history', ['edit-clear']), ' ' + _('Clear the list now')); clear.clicked.connect(lambda: self.clear_recent_files())
        box = QVBoxLayout(); box.setSpacing(6); box.addWidget(self.priv_recent)
        row = QHBoxLayout(); row.addWidget(clear); row.addStretch(1); box.addLayout(row)
        f.addRow('Recent files', box)
        thumbs = QPushButton(get_icon('edit-delete', ['user-trash']), ' ' + _('Delete the small pictures of files')); thumbs.clicked.connect(self.clear_thumbnails)
        row = QHBoxLayout(); row.addWidget(thumbs); row.addStretch(1); f.addRow('Thumbnails', row)
        f.addRow('', UI.hint_label('The file manager makes them again when needed.'))
        trash = QPushButton(get_icon('user-trash-full', ['user-trash']), ' ' + _('Empty the trash')); trash.clicked.connect(self.empty_trash)
        row = QHBoxLayout(); row.addWidget(trash); row.addStretch(1); f.addRow('Trash', row)
        weather = QPushButton(get_icon('weather-few-clouds', ['preferences-system-time']), ' ' + _('Weather and location…'))
        weather.clicked.connect(lambda: self.open_page('clock'))
        row = QHBoxLayout(); row.addWidget(weather); row.addStretch(1); f.addRow('Internet', row)
        f.addRow('', UI.hint_label('Only the weather (GeoJS, Open-Meteo) and Sync time use the internet; both can be switched off.'))
        p.v.addLayout(f)
        from eduka_common import _get_ini_value
        value = (_get_ini_value(Path.home()/'.config/gtk-3.0/settings.ini', 'Settings', 'gtk-recent-files-enabled') or 'true').lower()
        self.priv_recent.setChecked(value not in ('false', '0'))
        return p.finish()

    def change_recent_files(self, on):
        from eduka_common import _set_ini_value
        for gtk in ('gtk-3.0', 'gtk-4.0'):
            try: _set_ini_value(Path.home()/'.config'/gtk/'settings.ini', 'Settings', 'gtk-recent-files-enabled', 'true' if on else 'false')
            except Exception: pass
        if shutil.which('gsettings'):
            safe_popen(['gsettings', 'set', 'org.gnome.desktop.privacy', 'remember-recent-files', 'true' if on else 'false'])
        if not on: self.clear_recent_files(quiet=True)
        self.show_status(_('Recent files are remembered.') if on else _('Recent files are not remembered any more.'))

    def clear_recent_files(self, quiet=False):
        path = Path.home()/'.local/share/recently-used.xbel'
        try:
            if path.exists():
                path.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<xbel version="1.0"\n      xmlns:bookmark="http://www.freedesktop.org/standards/desktop-bookmarks"\n'
                                '      xmlns:mime="http://www.freedesktop.org/standards/shared-mime-info"\n></xbel>\n', encoding='utf-8')
            ok = True
        except Exception:
            ok = False
        if not quiet:
            self.show_status(_('The list of recent files is empty.') if ok else _('The list could not be cleared.'), error=not ok)

    def clear_thumbnails(self):
        folder = Path.home()/'.cache/thumbnails'
        try:
            if folder.is_dir() and not folder.is_symlink(): shutil.rmtree(folder)
            self.show_status(_('The small pictures of files were deleted.'))
        except Exception:
            self.show_status(_('The small pictures could not be deleted.'), error=True)

    def empty_trash(self):
        if QMessageBox.question(self, _('Empty the trash'), _('Delete everything in the trash for good?'),
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        ok = shutil.which('gio') is not None and subprocess.run(['gio', 'trash', '--empty'], capture_output=True, timeout=120).returncode == 0
        if not ok:
            base = Path.home()/'.local/share/Trash'
            try:
                for sub in ('files', 'info', 'expunged'):
                    d = base/sub
                    if d.is_dir() and not d.is_symlink(): shutil.rmtree(d)
                ok = True
            except Exception:
                ok = False
        self.show_status(_('The trash is empty.') if ok else _('The trash could not be emptied.'), error=not ok)

    # ------------------------------------------------------------ Eduka-Quick
    def page_quick(self):
        import eduka_quick as eq
        self._eq = eq
        self._quick = eq.read_config()
        p = UI.Page('Eduka-Quick', 'A round quick launcher: press the key, point in a direction and click. '
                                   'Choose the programs, actions and groups it shows.')
        top = QHBoxLayout(); top.setSpacing(16)
        self.quick_preview = QLabel(); self.quick_preview.setFixedSize(210, 210); self.quick_preview.setAlignment(Qt.AlignCenter)
        self.quick_preview.setAccessibleName(_('Preview of Eduka-Quick'))
        top.addWidget(self.quick_preview, 0, Qt.AlignTop)
        opts = QVBoxLayout(); opts.setSpacing(8)
        self.quick_on = self._own(QCheckBox('Use Eduka-Quick')); opts.addWidget(self.quick_on)
        self.quick_on.setStyleSheet('font-weight:800;font-size:15px;')
        self.quick_state = UI.hint_label(''); opts.addWidget(self.quick_state)
        grid = QGridLayout(); grid.setHorizontalSpacing(8); grid.setVerticalSpacing(6)
        def combo(name, items):
            c = self._own(QComboBox()); c.setAccessibleName(_(name))
            for key, label in items: c.addItem(_(label), key)
            return c
        self.quick_key = combo('Key for Eduka-Quick', eq.HOTKEYS)
        self.quick_pos = combo('Where Eduka-Quick opens', eq.POSITIONS)
        self.quick_look = combo('Look of Eduka-Quick', eq.LOOKS)
        self.quick_count = self._own(QSpinBox()); self.quick_count.setRange(eq.MIN_SLICES, eq.MAX_SLICES)
        self.quick_count.setAccessibleName(_('Number of slices')); self.quick_count.setSuffix(' ' + _('slices'))
        for r, (title, w) in enumerate((('Key:', self.quick_key), ('Opens:', self.quick_pos), ('Look:', self.quick_look),
                                         ('Size:', self.quick_count))):
            grid.addWidget(QLabel(_(title)), r, 0); grid.addWidget(w, r, 1)
        grid.setColumnStretch(2, 1); opts.addLayout(grid)
        self.quick_auto = self._own(QCheckBox('Fill free slices with the programs I use most')); opts.addWidget(self.quick_auto)
        self.quick_numbers = self._own(QCheckBox('Show numbers for the keyboard (1–9)')); opts.addWidget(self.quick_numbers)
        trow = QHBoxLayout()
        test = QPushButton(quick_icon(20), ' ' + _('Try it now')); test.clicked.connect(lambda: self._eq.send_menu_command('quick'))
        trow.addWidget(test); trow.addStretch(1); opts.addLayout(trow)
        opts.addStretch(1)
        top.addLayout(opts, 1)
        p.v.addLayout(top)
        p.v.addWidget(UI.hint_label('Point at a slice and click. Hold the mouse button (or drag the clear center) to move '
                                    'Eduka-Quick anywhere; it opens there again. Keys: arrows, 1–9, Enter; Esc closes. '
                                    'Dots mark a group: it opens a smaller circle, Esc goes back. In Eduka-Desktop, '
                                    'right-click a program → Add to Eduka-Quick.'))
        c = p.new_card('Slices')
        body = QHBoxLayout(); body.setSpacing(12)
        self.quick_list = QListWidget(); self.quick_list.setIconSize(QSize(28, 28)); self.quick_list.setMinimumHeight(260)
        self.quick_list.setDragDropMode(QAbstractItemView.InternalMove); self.quick_list.setAccessibleName(_('Slices of Eduka-Quick'))
        self.quick_list.model().rowsMoved.connect(lambda *_a: self.quick_from_list())
        body.addWidget(self.quick_list, 1)
        side = QVBoxLayout(); side.setSpacing(6)
        add_app = QPushButton(get_icon('list-add'), ' ' + _('Program…')); add_app.clicked.connect(self.quick_add_app)
        add_action = QPushButton(get_icon('system-run', ['list-add']), ' ' + _('Action')); amenu = QMenu(add_action)
        for key, (name, icon, hint) in eq.ACTIONS.items():
            act = amenu.addAction(get_icon(icon), _(name)); act.setToolTip(_(hint))
            act.triggered.connect(lambda _c=False, k=key: self.quick_add({'type': 'action', 'action': k}))
        add_action.setMenu(amenu)
        add_group = QPushButton(get_icon('folder', ['list-add']), ' ' + _('Group')); gmenu = QMenu(add_group)
        for name, icon in eq.categories():
            act = gmenu.addAction(get_icon(icon), _(name))
            act.triggered.connect(lambda _c=False, n=name, i=icon: self.quick_add({'type': 'category', 'category': n, 'name': n, 'icon': i}))
        add_group.setMenu(gmenu)
        up = QPushButton(get_icon('go-up'), ' ' + _('Up')); up.clicked.connect(lambda: self.quick_move(-1))
        down = QPushButton(get_icon('go-down'), ' ' + _('Down')); down.clicked.connect(lambda: self.quick_move(1))
        rem = QPushButton(get_icon('list-remove'), ' ' + _('Remove')); rem.clicked.connect(self.quick_remove)
        reset = QPushButton(get_icon('edit-undo'), ' ' + _('Default slices')); reset.clicked.connect(self.quick_reset)
        for b in (add_app, add_action, add_group, up, down, rem): side.addWidget(b)
        side.addStretch(1); side.addWidget(reset)
        body.addLayout(side)
        c.addLayout(body)
        c.addWidget(UI.hint_label(_('At most {n} slices; programs that are not installed are skipped. Changes are used at once.').replace('{n}', str(eq.MAX_SLICES))
                                  + ' ' + _('Free slices show the programs you use most when that option is on.')))
        self.quick_on.setChecked(bool(self._quick.get('enabled', True)))
        self.quick_key.setCurrentIndex(max(0, self.quick_key.findData(self._quick.get('hotkey'))))
        self.quick_pos.setCurrentIndex(max(0, self.quick_pos.findData(self._quick.get('position', 'mouse'))))
        self.quick_look.setCurrentIndex(max(0, self.quick_look.findData(self._quick.get('look', 'glass'))))
        self.quick_count.setValue(int(self._quick.get('count', 8)))
        self.quick_auto.setChecked(bool(self._quick.get('auto_fill', True)))
        self.quick_numbers.setChecked(bool(self._quick.get('numbers', True)))
        self.quick_on.clicked.connect(lambda *_a: self.quick_save(hotkey=True))
        self.quick_key.activated.connect(lambda *_a: self.quick_save(hotkey=True))
        for w in (self.quick_pos, self.quick_look):
            w.activated.connect(lambda *_a: self.quick_save())
        self.quick_count.valueChanged.connect(lambda *_a: self.quick_save())
        self.quick_auto.clicked.connect(lambda *_a: self.quick_save())
        self.quick_numbers.clicked.connect(lambda *_a: self.quick_save())
        self.quick_show_state()
        self.quick_list.currentRowChanged.connect(lambda *_a: self.quick_update_preview())
        QTimer.singleShot(0, self.quick_fill)
        return p.finish()

    def quick_fill(self, select=0):
        eq = self._eq
        self.quick_list.blockSignals(True); self.quick_list.clear()
        for sl in self._quick['slices']:
            name, icon, ok = eq.describe_slice(sl)
            kind = {'app': _('program'), 'action': _('action'), 'category': _('group'), 'group': _('group')}.get(sl.get('type'), '')
            text = f'{name}  ·  {kind}' + ('' if ok else '  ' + _('(not installed)'))
            it = QListWidgetItem(get_icon(icon), text); it.setData(Qt.UserRole, json.dumps(sl))
            if not ok: it.setForeground(QColor('#8a8f8d'))
            self.quick_list.addItem(it)
        self.quick_list.blockSignals(False)
        if self.quick_list.count(): self.quick_list.setCurrentRow(max(0, min(select, self.quick_list.count() - 1)))
        self.quick_update_preview()

    def quick_show_state(self):
        on = self.quick_on.isChecked()
        for w in (self.quick_key, self.quick_pos, self.quick_look, self.quick_count, self.quick_auto, self.quick_numbers):
            w.setEnabled(on)
        self.quick_state.setText(_('On: {k} opens it.').replace('{k}', self.quick_key.currentText()) if on
                                 else _('Off: the key does nothing and Eduka-Quick never opens.'))

    def quick_update_preview(self):
        try:
            active = sum(1 for sl in self._quick['slices'][:max(0, self.quick_list.currentRow())] if self._eq.resolve(sl))
            shown = self._eq.effective_slices(self._quick)
            self.quick_preview.setPixmap(self._eq.preview_pixmap(shown, 210, active=min(active, max(0, len(shown) - 1))))
        except Exception:
            self.quick_preview.setPixmap(quick_icon(160).pixmap(160, 160))

    def quick_from_list(self):
        self._quick['slices'] = [json.loads(self.quick_list.item(i).data(Qt.UserRole)) for i in range(self.quick_list.count())]
        self.quick_save()

    def quick_save(self, hotkey=False):
        q = self._quick
        q.update(enabled=self.quick_on.isChecked(), hotkey=self.quick_key.currentData(),
                 position=self.quick_pos.currentData(), look=self.quick_look.currentData(),
                 count=self.quick_count.value(), auto_fill=self.quick_auto.isChecked(),
                 numbers=self.quick_numbers.isChecked())
        self._quick = self._eq.save_config(q)
        self.quick_update_preview(); self.quick_show_state()
        if hotkey:
            ok = self._eq.apply_hotkey(q['enabled'], q['hotkey'])
            key = self.quick_key.currentText()
            if not ok:
                self.show_status(_('The key could not be set; it is used after the next login.'), error=True)
            else:
                self.show_status(_('Eduka-Quick opens with {k}.').replace('{k}', key) if q['enabled'] else _('Eduka-Quick is off.'))

    def quick_add(self, sl):
        if len(self._quick['slices']) >= self._eq.MAX_SLICES:
            self.show_status(_('Eduka-Quick has the most slices already; remove one first.'), error=True); return
        row = self.quick_list.currentRow() + 1 if self.quick_list.currentRow() >= 0 else len(self._quick['slices'])
        self._quick['slices'].insert(row, sl); self.quick_save(); self.quick_fill(select=row)

    def quick_add_app(self):
        dlg = AppChooser(self, list(self._eq.apps_by_id().values()))
        if dlg.exec_() == QDialog.Accepted and dlg.chosen():
            self.quick_add({'type': 'app', 'ids': [dlg.chosen()]})

    def quick_move(self, step):
        row = self.quick_list.currentRow(); new = row + step
        sl = self._quick['slices']
        if 0 <= row < len(sl) and 0 <= new < len(sl):
            sl[row], sl[new] = sl[new], sl[row]; self.quick_save(); self.quick_fill(select=new)

    def quick_remove(self):
        row = self.quick_list.currentRow()
        if 0 <= row < len(self._quick['slices']):
            del self._quick['slices'][row]; self.quick_save(); self.quick_fill(select=row)

    def quick_reset(self):
        self._quick['slices'] = self._eq.default_slices(); self.quick_save(); self.quick_fill()

    # ------------------------------------------------------------ accessibility
    @staticmethod
    def _own(*widgets):
        """Controls that apply themselves: not part of the window's Apply."""
        for w in widgets:
            w.setProperty('eduka_no_live', True)
        return widgets[0] if len(widgets) == 1 else widgets

    def page_a11y_vision(self):
        import eduka_a11y as ea
        self._a11y = ea
        p = UI.Page('Vision', 'See the screen better: strong contrast, bigger letters and mouse pointer, less movement, '
                              'a magnifier and an on-screen keyboard.')
        f = UI.form()
        self.visual_access = QCheckBox('Strong contrast in Eduka-Desktop, Eduka-Panel and menus')
        f.addRow('High contrast', self.visual_access)
        f.addRow('', UI.hint_label('Opaque surfaces, clear borders and larger text in the Eduka programs.'))
        self.a11y_large = self._own(QCheckBox('Large text (125 %) in every program'))
        self.a11y_large.clicked.connect(self.change_large_text)
        f.addRow('Large text', self.a11y_large)
        f.addRow('', UI.hint_label('The exact size is the text scaling factor in Appearance → Fonts.'))
        self.a11y_pointer = self._own(QComboBox()); self.a11y_pointer.setAccessibleName('Mouse pointer size')
        self.a11y_pointer.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed); self.a11y_pointer.setMinimumWidth(200)
        for size, name in ea.POINTER_SIZES:
            self.a11y_pointer.addItem(f'{_(name)} ({size} px)', size)
        self.a11y_pointer.activated.connect(self.change_pointer_size)
        prow = QHBoxLayout(); prow.addWidget(self.a11y_pointer); prow.addStretch(1)
        f.addRow('Mouse pointer', prow)
        self.a11y_motion = self._own(QCheckBox('Reduce motion: no animations or effects'))
        self.a11y_motion.clicked.connect(self.change_reduce_motion)
        f.addRow('Motion', self.a11y_motion)
        p.v.addLayout(f)
        tools = p.new_card('Tools')
        row = QHBoxLayout(); row.setSpacing(8)
        mag = QPushButton(get_icon('zoom-in', ['system-search']), ' ' + _('Magnifier'))
        mag.clicked.connect(lambda: ea.open_magnifier() or self.show_status(_('Install the magnifier first: sudo apt install magnus'), error=True))
        osk = QPushButton(get_icon('input-keyboard', ['preferences-desktop-keyboard']), ' ' + _('On-screen keyboard'))
        osk.clicked.connect(lambda: ea.open_onscreen_keyboard() or self.show_status(_('Install the on-screen keyboard first: sudo apt install onboard'), error=True))
        for b in (mag, osk): row.addWidget(b)
        row.addStretch(1); tools.addLayout(row)
        have = [n for n in ('magnus', 'kmag', 'onboard') if shutil.which(n)]
        tools.addWidget(UI.hint_label(_('The magnifier follows the mouse (magnus). The on-screen keyboard (Onboard) can '
                                        'start at every login: Mouse & Touch → Touch Screen.') +
                                      ('' if have else ' ' + _('Neither is installed yet.'))))
        QTimer.singleShot(0, self.load_a11y_vision)
        return p.finish()

    def load_a11y_vision(self):
        ea = self._a11y
        self.a11y_large.setChecked(ea.large_text_on())
        size = ea.pointer_size()
        idx = self.a11y_pointer.findData(size)
        if idx < 0:
            idx = min(range(self.a11y_pointer.count()), key=lambda i: abs(self.a11y_pointer.itemData(i) - size))
        self.a11y_pointer.setCurrentIndex(idx)
        effects = getattr(self, 'effects_on', None)
        self.a11y_motion.setChecked(effects is not None and not effects.isChecked())

    def change_large_text(self, on):
        ea = self._a11y
        def done(ok, error):
            self.show_status(_('Large text is on; programs that are open use it when they start again.') if on else _('Large text is off.'),
                             error=bool(error) or not ok)
        run_in_background(self, lambda: ea.set_large_text(bool(on)), done)

    def change_pointer_size(self, *_a):
        size = self.a11y_pointer.currentData()
        ok = self._a11y.set_pointer_size(size)
        self.show_status(_('Mouse pointer size: {n} px. New windows use it at once.').replace('{n}', str(size)) if ok
                         else _('The mouse pointer could not be changed (no cursor theme found).'), error=not ok)

    def change_reduce_motion(self, on):
        effects = getattr(self, 'effects_on', None)
        if effects is not None:
            effects.setChecked(not on)      # saved by the window with the Effects page
        self.show_status(_('Animations and effects are off.') if on else _('Animations and effects can be used again (Appearance → Effects).'))

    # ------------------------------------------------------------ windows and workspaces (since 0.11)
    def _tell_panel(self, command):
        try:
            import eduka_ipc
            eduka_ipc.panel_command(command)
        except Exception:
            pass

    def page_windows(self):
        import eduka_windows as ew
        self._ew = ew
        prefs = ew.read_prefs()
        p = UI.Page('Windows', 'How windows get the keyboard, what the middle mouse button does, the clipboard '
                               'history and programs that stop answering.')
        p.v.addWidget(self._snd_title('Focus'))
        self.win_focus_click = QRadioButton(_('Click a window to work in it (like Windows)'))
        self.win_focus_mouse = QRadioButton(_('The window under the pointer gets the keyboard (focus follows the mouse)'))
        for rb in (self.win_focus_click, self.win_focus_mouse):
            rb.setProperty('eduka_no_live', True); p.v.addWidget(rb)
        mode = ew.focus_mode()
        (self.win_focus_mouse if mode == 'mouse' else self.win_focus_click).setChecked(True)
        self.win_focus_mouse.toggled.connect(self.windows_focus_changed)
        p.v.addWidget(UI.hint_label('With focus following the mouse a window is not raised: it stays where it is. '
                                    'Works with xfwm4, Openbox, KWin, Compiz and labwc.'))
        m = p.new_card('Mouse and clipboard')
        self.win_paste = QCheckBox(_('Middle-click pastes the selected text (Linux style; GTK programs)'))
        self.win_paste.setProperty('eduka_no_live', True); self.win_paste.setChecked(ew.middle_paste())
        self.win_paste.toggled.connect(lambda on: (ew.set_middle_paste(on), self.show_status(_('Saved. Programs use it when they start again.'))))
        m.addWidget(self.win_paste)
        self.win_clip = QCheckBox(_('Clipboard history: Super+V shows what you copied (text only, never saved on the disk)'))
        self.win_clip.setProperty('eduka_no_live', True); self.win_clip.setChecked(prefs['clipboard_history'])
        self.win_clip.toggled.connect(lambda on: self.windows_pref('clipboard_history', on))
        m.addWidget(self.win_clip)
        m.addWidget(UI.hint_label('Passwords copied from a password manager are not kept. The history is empty after logging out.'))
        f = p.new_card('Programs that do not answer')
        self.win_hang = QCheckBox(_('Offer to force close a program that does not answer'))
        self.win_hang.setProperty('eduka_no_live', True); self.win_hang.setChecked(prefs['force_close'])
        self.win_hang.toggled.connect(lambda on: self.windows_pref('force_close', on))
        f.addWidget(self.win_hang)
        row = QHBoxLayout(); row.setSpacing(10)
        lab = QLabel(_('Ask after')); self.win_hang_time = QComboBox()
        for secs, text in ((60, '1 minute'), (120, '2 minutes'), (300, '5 minutes')):
            self.win_hang_time.addItem(_(text), secs)
        self.win_hang_time.setCurrentIndex(max(0, self.win_hang_time.findData(prefs['hang_seconds'])))
        self.win_hang_time.activated.connect(lambda i: self.windows_pref('hang_seconds', self.win_hang_time.itemData(i)))
        row.addWidget(lab); row.addWidget(self.win_hang_time); row.addStretch(1); f.addLayout(row)
        f.addWidget(UI.hint_label('Ctrl+Alt+Esc closes the program of the active window at once (after a question); the '
                                  'taskbar menu of a window has "Force Close" too.'))
        self.windows_manager_card(p)
        return p.finish()

    def windows_manager_card(self, p):
        """The window manager of the session; Compiz when installed (since 0.11)."""
        import eduka_compiz as ecz
        self._ecz = ecz
        w = p.new_card('Window manager')
        current = ecz.configured() or self._ew.window_manager()
        self.win_wm = QComboBox(); self.win_wm.setAccessibleName(_('Window manager'))
        for cmd, name, hint in ecz.installed():
            self.win_wm.addItem(name + ' — ' + _(hint), cmd)
        if self.win_wm.findData(current) < 0 and current:
            self.win_wm.addItem(current, current)
        self.win_wm.setCurrentIndex(max(0, self.win_wm.findData(current)))
        self.win_wm.activated.connect(self.windows_manager_changed)
        w.addWidget(self.win_wm)
        self.win_wm_hint = UI.hint_label(''); w.addWidget(self.win_wm_hint)
        row = QHBoxLayout(); row.setSpacing(8)
        if not shutil.which('compiz'):
            inst = QPushButton(get_icon('system-software-install', 'list-add'), ' ' + _('Install Compiz (3D effects)…'))
            inst.clicked.connect(lambda: self._snd_terminal(ecz.install_command(), lambda: self.show_status(_('Open this page again to choose Compiz.'))))
            row.addWidget(inst)
        elif shutil.which('ccsm'):
            ccsm = QPushButton(get_icon('preferences-system-windows', 'preferences-system'), ' ' + _('Compiz effects…'))
            ccsm.clicked.connect(lambda: safe_popen(['ccsm'])); row.addWidget(ccsm)
        row.addStretch(1); w.addLayout(row)
        self.windows_manager_hint()

    def windows_manager_hint(self):
        ecz = self._ecz
        cmd = self.win_wm.currentData() or ''
        text = _('Used from the next login.')
        if cmd == 'compiz':
            ok, why = ecz.can_run()
            text += ' ' + (_('Super+W shows all windows side by side; CompizConfig (ccsm) chooses the effects. If Compiz '
                             'cannot start, xfwm4 or Openbox takes over by itself.') if ok else _(why))
        self.win_wm_hint.setText(text)

    def windows_manager_changed(self, index):
        cmd = self.win_wm.itemData(index)
        ok = bool(cmd) and self._ecz.set_window_manager(cmd)
        self.windows_manager_hint()
        self.show_status(_('Saved. Log out and in again to use it.') if ok else _('Could not save the window manager.'), error=not ok)

    def windows_focus_changed(self, mouse):
        ok = self._ew.set_focus_mode('mouse' if mouse else 'click')
        self.show_status(_('Saved.') if ok else _('This window manager cannot be changed here.'), error=not ok)

    def windows_pref(self, key, value):
        prefs = self._ew.read_prefs(); prefs[key] = value; self._ew.save_prefs(prefs)
        self._tell_panel('reload-windows'); self.show_status(_('Saved.'))

    def page_workspaces(self):
        import eduka_windows as ew
        self._ew = ew
        prefs = ew.read_prefs()
        p = UI.Page('Workspaces & Corners', 'Several desktops for different tasks, and actions in the corners of the screen.')
        p.v.addWidget(self._snd_title('Workspaces'))
        row = QHBoxLayout(); row.setSpacing(10)
        row.addWidget(QLabel(_('Number of workspaces')))
        self.ws_count = QSpinBox(); self.ws_count.setRange(1, 8); self.ws_count.setValue(ew.configured_workspace_count())
        self.ws_count.setAccessibleName(_('Number of workspaces'))
        apply = QPushButton(_('Apply')); apply.clicked.connect(lambda: (ew.set_workspace_count(self.ws_count.value()),
                                                                         self._tell_panel('reload-windows'), self.show_status(_('Saved.'))))
        row.addWidget(self.ws_count); row.addWidget(apply); row.addStretch(1); p.v.addLayout(row)
        self.ws_switcher = QCheckBox(_('Show the workspaces on Eduka-Panel (1 2 3 4)'))
        self.ws_switcher.setChecked(prefs['workspace_switcher'])
        self.ws_tasks = QCheckBox(_('The taskbar shows the windows of the current workspace only'))
        self.ws_tasks.setChecked(prefs['tasks_current_workspace'])
        for box, key in ((self.ws_switcher, 'workspace_switcher'), (self.ws_tasks, 'tasks_current_workspace')):
            box.setProperty('eduka_no_live', True); p.v.addWidget(box)
            box.toggled.connect(lambda on, k=key: self.windows_pref(k, on))
        p.v.addWidget(UI.hint_label('Ctrl+Super+Left/Right or Ctrl+Alt+Left/Right change the workspace; scrolling over '
                                    'the numbers on the panel does too. Four fingers left or right on a touchpad (Touchégg).'))
        c = p.new_card('Hot corners')
        c.addWidget(UI.hint_label('Push the pointer into a corner of the screen. Nothing happens while a mouse button is held.'))
        grid = QGridLayout(); grid.setHorizontalSpacing(12); grid.setVerticalSpacing(8)
        self.ws_corners = {}
        for i, (corner, label) in enumerate((('top-left', 'Top left'), ('top-right', 'Top right'),
                                             ('bottom-left', 'Bottom left'), ('bottom-right', 'Bottom right'))):
            combo = QComboBox(); combo.setAccessibleName(_(label))
            for key, text in ew.CORNER_ACTIONS:
                combo.addItem(_(text), key)
            combo.setCurrentIndex(max(0, combo.findData(prefs['corners'].get(corner, ''))))
            combo.activated.connect(lambda _i, k=corner, cb=combo: self.workspace_corner(k, cb.currentData()))
            grid.addWidget(QLabel(_(label)), i // 2, (i % 2) * 2); grid.addWidget(combo, i // 2, (i % 2) * 2 + 1)
            self.ws_corners[corner] = combo
        c.addLayout(grid)
        if os.environ.get('XDG_SESSION_TYPE') == 'wayland':
            c.addWidget(UI.hint_label('Hot corners work in the X11 session only.'))
        return p.finish()

    def workspace_corner(self, corner, action):
        prefs = self._ew.read_prefs(); prefs['corners'][corner] = action; self._ew.save_prefs(prefs)
        self._tell_panel('reload-windows'); self.show_status(_('Saved.'))

    def page_capture(self):
        import eduka_capture as ec
        self._ec = ec
        prefs = ec.read_prefs()
        p = UI.Page('Screenshots & Recording', 'Take pictures of the screen and record videos of it with sound, for lessons and help.')
        p.v.addWidget(self._snd_title('Screenshots'))
        p.v.addWidget(UI.hint_label('Print: the whole screen • Alt+Print: the active window • Super+Shift+S: a part of the '
                                    'screen • Super+Print: saved at once in Pictures/Screenshots.'))
        r = p.new_card('Screen recording')
        r.addWidget(UI.hint_label('Super+Alt+R starts the recording and stops it again (or click the red REC button on '
                                  'Eduka-Panel). Videos are saved in {folder} as MP4, which plays on every computer and phone.'
                                  .replace('{folder}', str(ec.videos_dir()).replace(str(Path.home()), '~', 1))))
        self.cap_sound = QCheckBox(_('Record the sound of the computer'))
        self.cap_mic = QCheckBox(_('Record the microphone too (your voice)'))
        self.cap_pointer = QCheckBox(_('Show the mouse pointer'))
        for box, key in ((self.cap_sound, 'sound'), (self.cap_mic, 'mic'), (self.cap_pointer, 'pointer')):
            box.setProperty('eduka_no_live', True); box.setChecked(prefs[key]); r.addWidget(box)
            box.toggled.connect(lambda on, k=key: self.capture_pref(k, on))
        row = QHBoxLayout(); row.setSpacing(10)
        row.addWidget(QLabel(_('Smoothness')))
        self.cap_fps = QComboBox()
        for fps, text in ((15, '15 pictures a second (old computers)'), (25, '25 pictures a second'), (30, '30 pictures a second')):
            self.cap_fps.addItem(_(text), fps)
        self.cap_fps.setCurrentIndex(max(0, self.cap_fps.findData(prefs['fps'])))
        self.cap_fps.activated.connect(lambda i: self.capture_pref('fps', self.cap_fps.itemData(i)))
        row.addWidget(self.cap_fps); row.addSpacing(12); row.addWidget(QLabel(_('Size')))
        self.cap_quality = QComboBox()
        for key, text in (('small', 'Small file'), ('normal', 'Normal'), ('best', 'Best picture')):
            self.cap_quality.addItem(_(text), key)
        self.cap_quality.setCurrentIndex(max(0, self.cap_quality.findData(prefs['quality'])))
        self.cap_quality.activated.connect(lambda i: self.capture_pref('quality', self.cap_quality.itemData(i)))
        row.addWidget(self.cap_quality); row.addStretch(1); r.addLayout(row)
        brow = QHBoxLayout(); brow.setSpacing(8)
        self.cap_start = QPushButton(get_icon('media-record', 'camera-video'), ' ' + _('Start recording'))
        self.cap_start.clicked.connect(self.capture_toggle)
        folder = QPushButton(get_icon('folder-videos', 'folder'), ' ' + _('Open the folder'))
        folder.clicked.connect(lambda: (ec.videos_dir().mkdir(parents=True, exist_ok=True), ec.open_folder(str(ec.videos_dir()))))
        brow.addWidget(self.cap_start); brow.addWidget(folder); brow.addStretch(1); r.addLayout(brow)
        self.cap_state = UI.hint_label(''); r.addWidget(self.cap_state)
        self.capture_state()
        return p.finish()

    def capture_pref(self, key, value):
        prefs = self._ec.read_prefs(); prefs[key] = value; self._ec.save_prefs(prefs); self.show_status(_('Saved.'))

    def capture_state(self):
        ec = self._ec
        rec = ec.recording()
        self.cap_start.setText(' ' + (_('Stop recording') if rec else _('Start recording')))
        if not ec.tool():
            self.cap_state.setText(_('Recording needs ffmpeg (on Wayland: wf-recorder). Install it with the package manager.'))
            self.cap_start.setEnabled(False)
        else:
            self.cap_state.setText(_('Recording now: {file}').replace('{file}', rec['file']) if rec else '')

    def capture_toggle(self):
        ec = self._ec
        def done(result, error):
            ok, msg = result if result and not error else (False, str(error))
            if not ok: self.show_status(_(msg), error=True)
            self.capture_state()
        run_in_background(self, ec.toggle, done)

    # ------------------------------------------------------------ sound (since 0.11)
    def page_sound(self):
        import eduka_audio as au
        self._au = au; self._snd = {'sinks': [], 'sources': [], 'cards': [], 'info': {}}; self._snd_busy = False
        p = UI.Page('Sound', 'Choose the speakers or headphones and the microphone, set the volume and test each side.')
        self.snd_state = UI.hint_label(''); p.v.addWidget(self.snd_state)
        p.v.addWidget(self._snd_title('Speakers and headphones'))
        self.snd_out = QComboBox(); self.snd_out.setAccessibleName(_('Output device'))
        self.snd_out.activated.connect(lambda i: self.sound_choose('sink', self.snd_out.itemData(i)))
        p.v.addWidget(self.snd_out)
        self.snd_out_mute, self.snd_out_vol, self.snd_out_val = self._snd_volume_row(p.v, 'sink')
        trow = QHBoxLayout(); trow.setSpacing(8)
        for side, label in (('left', 'Test left'), ('both', 'Test both'), ('right', 'Test right')):
            b = QPushButton(get_icon('audio-speakers', 'audio-volume-high'), ' ' + _(label))
            b.clicked.connect(lambda _c=False, s=side: self.sound_test(s)); trow.addWidget(b)
        trow.addStretch(1); p.v.addLayout(trow)
        self.snd_out_port = QComboBox(); self.snd_out_port.setAccessibleName(_('Connector'))
        self.snd_out_port.activated.connect(lambda i: self.sound_port('sink', self.snd_out_port.itemData(i)))
        self.snd_out_port_row = self._snd_labeled(p.v, 'Connector', self.snd_out_port)
        # 1.2.3: the highest volume (replaces "Allow louder than 100%").
        self.snd_max = QComboBox(); self.snd_max.setAccessibleName(_('Highest volume'))
        for value, text in au.VOLUME_CHOICES:
            self.snd_max.addItem(_(text), value)
        self.snd_max.activated.connect(lambda n: self.sound_max(self.snd_max.itemData(n)))
        self._snd_labeled(p.v, 'Highest volume', self.snd_max)
        p.v.addWidget(UI.hint_label('Above 100 % the computer makes the sound louder itself, as pavucontrol does: for quiet '
                                    'laptop speakers and quiet videos. The mark on the slider is 100 %. If very loud parts '
                                    'crackle, turn it down a little. The volume keys and Eduka-Panel go as high.'))
        g = p.new_card('Programs')
        g.addWidget(UI.hint_label('The volume of each program that plays sound now (as in pavucontrol): a quiet video '
                                  'can be louder than the rest, and a program can play on other speakers.'))
        self.snd_prog_lay = QVBoxLayout(); self.snd_prog_lay.setSpacing(8); g.addLayout(self.snd_prog_lay)
        self.snd_prog_none = UI.hint_label('No program plays sound now.'); g.addWidget(self.snd_prog_none)
        self._snd_rows = {}
        i = p.new_card('Microphone')
        self.snd_in = QComboBox(); self.snd_in.setAccessibleName(_('Input device'))
        self.snd_in.activated.connect(lambda n: self.sound_choose('source', self.snd_in.itemData(n)))
        i.addWidget(self.snd_in)
        self.snd_in_mute, self.snd_in_vol, self.snd_in_val = self._snd_volume_row(i, 'source')
        self.snd_in_port = QComboBox(); self.snd_in_port.setAccessibleName(_('Microphone connector'))
        self.snd_in_port.activated.connect(lambda n: self.sound_port('source', self.snd_in_port.itemData(n)))
        self.snd_in_port_row = self._snd_labeled(i, 'Connector', self.snd_in_port)
        c = p.new_card('Sound card')
        self.snd_card = QComboBox(); self.snd_card.setAccessibleName(_('Sound card'))
        self.snd_card.activated.connect(lambda _n: self.sound_fill_profiles())
        self.snd_profile = QComboBox(); self.snd_profile.setAccessibleName(_('Profile'))
        self.snd_profile.activated.connect(self.sound_profile)
        self._snd_labeled(c, 'Card', self.snd_card); self._snd_labeled(c, 'Profile', self.snd_profile)
        c.addWidget(UI.hint_label('A profile with HDMI sends the sound to a projector or TV. For Bluetooth headphones '
                                  '"High Fidelity Playback (A2DP)" sounds best; "Headset" is for calls with the microphone.'))
        m = p.new_card('More')
        row = QHBoxLayout(); row.setSpacing(8)
        for key, label, icon in (('soundfx', 'Clear sound…', 'audio-x-generic'), ('soundfix', 'Quality and fixes…', 'preferences-desktop-sound'),
                                 ('hearing', 'Mono sound…', 'audio-volume-high')):
            b = QPushButton(get_icon(icon, 'preferences-desktop-sound'), ' ' + _(label))
            b.clicked.connect(lambda _c=False, k=key: self.open_page(k)); row.addWidget(b)
        mixer = next((t for t in ('pavucontrol-qt', 'pavucontrol') if shutil.which(t)), '')
        if mixer:
            b = QPushButton(get_icon('preferences-desktop-sound', 'audio-card'), ' ' + _('Volume of each program…'))
            b.clicked.connect(lambda _c=False, t=mixer: safe_popen([t])); row.addWidget(b)
        row.addStretch(1); m.addLayout(row)
        self._snd_vol_timer = {}
        self.snd_timer = QTimer(self); self.snd_timer.setInterval(3000); self.snd_timer.timeout.connect(self.sound_refresh)
        self.snd_timer.start(); QTimer.singleShot(0, lambda: self.sound_refresh(force=True))
        top = au.max_volume()
        self.snd_max.setCurrentIndex(max(0, self.snd_max.findData(top)))
        self.sound_max(top, save=False)
        return p.finish()

    def _snd_title(self, text):
        t = QLabel(_(text)); t.setObjectName('cardTitle'); return t

    def _snd_labeled(self, lay, label, widget):
        w = QWidget(); r = QHBoxLayout(w); r.setContentsMargins(0, 0, 0, 0); r.setSpacing(10)
        lab = QLabel(_(label)); lab.setMinimumWidth(90); r.addWidget(lab); r.addWidget(widget, 1)
        lay.addWidget(w); return w

    def _snd_volume_row(self, lay, kind):
        row = QHBoxLayout(); row.setSpacing(10)
        mute = QToolButton(); mute.setCheckable(True); mute.setIconSize(QSize(20, 20)); mute.setFixedSize(34, 34)
        mute.setAccessibleName(_('Mute')); mute.setToolTip(_('Mute / unmute'))
        vol = volume_slider(maximum=100); vol.setAccessibleName(_('Volume'))   # 1.2.3: a mark at 100 %
        val = QLabel('—'); val.setFixedWidth(46); val.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        mute.toggled.connect(lambda on, k=kind: self.sound_mute(k, on))
        vol.valueChanged.connect(lambda v, k=kind, lab=val: (lab.setText(f'{v}%'), self._snd_volume_later(k, v)))
        row.addWidget(mute); row.addWidget(vol, 1); row.addWidget(val); lay.addLayout(row)
        return mute, vol, val

    def _snd_volume_later(self, kind, value):
        t = self._snd_vol_timer.get(kind)
        if t is None:
            t = QTimer(self); t.setSingleShot(True); t.setInterval(70)
            t.timeout.connect(lambda k=kind: self.sound_apply_volume(k)); self._snd_vol_timer[kind] = t
        t.start()

    def _snd_current(self, kind):
        combo = self.snd_out if kind == 'sink' else self.snd_in
        return combo.currentData()

    def sound_refresh(self, force=False):
        if self._snd_busy or (not force and not self.snd_out.isVisible()):
            return
        self._snd_busy = True
        def done(result, error):
            self._snd_busy = False
            if result and not error:
                self.sound_fill(result)
        run_in_background(self, self._au.snapshot, done)

    def sound_fill(self, snap):
        # The sink and source of EasyEffects are not devices: EasyEffects
        # follows the device chosen here.
        snap = dict(snap, sinks=[d for d in snap['sinks'] if d['kind'] != 'effects'],
                    sources=[d for d in snap['sources'] if d['kind'] != 'effects'])
        self._snd = snap; info = snap['info']
        if not info.get('server'):
            self.snd_state.setText(_('No sound system answers. Open "Quality and fixes" and press "Check my sound".'))
        else:
            self.snd_state.setText(_('Sound system: {name}.').replace('{name}', info.get('name', '')))
        icons = self._au.KIND_ICONS
        for kind, combo, devs, mute, vol, val, port_combo, port_row in (
                ('sink', self.snd_out, snap['sinks'], self.snd_out_mute, self.snd_out_vol, self.snd_out_val, self.snd_out_port, self.snd_out_port_row),
                ('source', self.snd_in, snap['sources'], self.snd_in_mute, self.snd_in_vol, self.snd_in_val, self.snd_in_port, self.snd_in_port_row)):
            if combo.view().isVisible():
                continue          # the list is open: do not change it under the pointer
            names = [combo.itemData(n) for n in range(combo.count())]
            if names != [d['name'] for d in devs] or any(combo.itemText(n) != devs[n]['description'] for n in range(len(devs))):
                combo.blockSignals(True); combo.clear()
                for d in devs:
                    combo.addItem(get_icon(icons.get(d['kind'], 'audio-card'), 'audio-card'), d['description'], d['name'])
                combo.blockSignals(False)
            cur = next((d for d in devs if d['default']), devs[0] if devs else None)
            combo.setEnabled(bool(devs))
            if not devs:
                combo.blockSignals(True); combo.clear(); combo.addItem(_('No device found'), ''); combo.blockSignals(False)
            if cur:
                combo.blockSignals(True); combo.setCurrentIndex(max(0, combo.findData(cur['name']))); combo.blockSignals(False)
                timer = self._snd_vol_timer.get(kind)
                if not vol.isSliderDown() and not (timer and timer.isActive()) and cur['volume'] is not None:
                    vol.blockSignals(True); vol.setValue(min(vol.maximum(), cur['volume'])); vol.blockSignals(False)
                    val.setText(f"{cur['volume']}%")
                mute.blockSignals(True); mute.setChecked(cur['mute']); mute.blockSignals(False)
                mute.setIcon(get_icon(('audio-volume-muted' if cur['mute'] else 'audio-volume-high') if kind == 'sink' else
                                      ('microphone-sensitivity-muted' if cur['mute'] else 'audio-input-microphone'), 'audio-volume-high'))
                ports = [pt for pt in cur['ports'] if pt['available'] or pt['name'] == cur['active_port']]
                port_row.setVisible(len(ports) > 1)
                port_combo.blockSignals(True); port_combo.clear()
                for pt in ports:
                    port_combo.addItem(pt['description'], pt['name'])
                port_combo.setCurrentIndex(max(0, port_combo.findData(cur['active_port']))); port_combo.blockSignals(False)
            else:
                port_row.setVisible(False)
                mute.setIcon(get_icon('audio-volume-muted' if kind == 'sink' else 'microphone-sensitivity-muted', 'audio-volume-muted'))
                val.setText('—')
            for w in (mute, vol):
                w.setEnabled(bool(cur))
        self.sound_fill_programs(snap.get('streams') or [], snap['sinks'])
        if not self.snd_card.view().isVisible() and not self.snd_profile.view().isVisible():
            current = self.snd_card.currentData()
            self.snd_card.blockSignals(True); self.snd_card.clear()
            for c in snap['cards']:
                self.snd_card.addItem(get_icon('audio-headset' if c['bluetooth'] else 'audio-card', 'audio-card'), c['description'], c['name'])
            if current:
                self.snd_card.setCurrentIndex(max(0, self.snd_card.findData(current)))
            if not snap['cards']:
                self.snd_card.addItem(_('No sound card found'), '')
            self.snd_card.blockSignals(False)
            self.sound_fill_profiles()

    def sound_fill_profiles(self):
        card = next((c for c in self._snd['cards'] if c['name'] == self.snd_card.currentData()), None)
        self.snd_profile.blockSignals(True); self.snd_profile.clear()
        for pr in (card or {}).get('profiles', []):
            if pr['available'] or pr['name'] == card['active']:
                self.snd_profile.addItem(pr['description'], pr['name'])
        if card:
            self.snd_profile.setCurrentIndex(max(0, self.snd_profile.findData(card['active'])))
        self.snd_profile.setEnabled(self.snd_profile.count() > 0); self.snd_card.setEnabled(self.snd_card.count() > 0)
        if not card:
            self.snd_profile.addItem('—', '')
        self.snd_card.setEnabled(bool(card)); self.snd_profile.setEnabled(bool(card) and self.snd_profile.count() > 1)
        self.snd_profile.blockSignals(False)

    def _snd_do(self, func, message=''):
        def done(result, error):
            if error or result is False:
                self.show_status(_('The sound system did not take the change.'), error=True)
            elif message:
                self.show_status(_(message))
            self.sound_refresh(force=True)
        run_in_background(self, func, done)

    def sound_choose(self, kind, name):
        if name:
            self._snd_do(lambda: self._au.set_default(kind, name), 'Saved.')

    def sound_port(self, kind, port):
        name = self._snd_current(kind)
        if name and port:
            self._snd_do(lambda: self._au.set_port(kind, name, port))

    def sound_profile(self, index):
        card, profile = self.snd_card.currentData(), self.snd_profile.itemData(index)
        if card and profile:
            self._snd_do(lambda: self._au.set_profile(card, profile), 'Saved.')

    def sound_mute(self, kind, on):
        name = self._snd_current(kind)
        if name:
            self._snd_do(lambda: self._au.set_mute(kind, name, on))

    def sound_apply_volume(self, kind):
        name = self._snd_current(kind)
        vol = self.snd_out_vol if kind == 'sink' else self.snd_in_vol
        if name:
            value = vol.value()
            run_in_background(self, lambda: self._au.set_volume(kind, name, value))

    def sound_test(self, side):
        name = self._snd_current('sink') or ''
        if self._au.play_test(name, side) is None:
            self.show_status(_('No sound player was found (paplay, pw-play or aplay).'), error=True)
        else:
            self.show_status({'left': _('Playing on the left side…'), 'right': _('Playing on the right side…')}.get(side, _('Playing on both sides…')))

    def sound_max(self, top, save=True):
        """The highest volume of the sliders here, of Eduka-Panel and of the
        volume keys (1.2.3); the microphone up to 150 %."""
        top = self._au.volume_choice(top)
        self.snd_out_vol.setMaximum(top); self.snd_in_vol.setMaximum(min(150, top))
        for row in self._snd_rows.values():
            row['slider'].setMaximum(top)
        if save:
            prefs = self._au.read_prefs(); prefs['max_volume'] = top; self._au.save_prefs(prefs)
            self.show_status(_('Saved.'))

    # 1.2.3: the volume of each program (pavucontrol's "Playback").
    def sound_fill_programs(self, streams, sinks):
        lay = self.snd_prog_lay
        alive = set()
        outputs = [(d['name'], d['description']) for d in sinks if d.get('kind') not in ('effects',)]
        for st in streams:
            idx = st['index']; alive.add(idx)
            row = self._snd_rows.get(idx)
            if row is None:
                row = self._snd_program_row(st); self._snd_rows[idx] = row; lay.addWidget(row['widget'])
            text = st['app'] + (' — ' + st['title'] if st.get('title') else '')
            row['name'].setText(text); row['name'].setToolTip(text)
            sl, timer = row['slider'], row['timer']
            if not sl.isSliderDown() and not timer.isActive() and st.get('volume') is not None:
                sl.blockSignals(True); sl.setValue(min(sl.maximum(), int(st['volume']))); sl.blockSignals(False)
                row['value'].setText(f"{st['volume']}%"); sl._tip(st['volume'])
            row['mute'].blockSignals(True); row['mute'].setChecked(bool(st.get('mute'))); row['mute'].blockSignals(False)
            row['mute'].setIcon(get_icon('audio-volume-muted' if st.get('mute') else 'audio-volume-high', 'audio-volume-high'))
            out = row['output']
            if not out.view().isVisible():
                out.blockSignals(True); out.clear()
                for name, desc in outputs:
                    out.addItem(desc, name)
                out.setCurrentIndex(max(0, out.findData(st.get('sink', ''))))
                out.setVisible(len(outputs) > 1); out.blockSignals(False)
        for idx in [i for i in self._snd_rows if i not in alive]:
            row = self._snd_rows.pop(idx); row['widget'].hide(); row['widget'].deleteLater()
        self.snd_prog_none.setVisible(not self._snd_rows)

    def _snd_program_row(self, st):
        au = self._au
        w = QWidget(); grid = QVBoxLayout(w); grid.setContentsMargins(0, 0, 0, 0); grid.setSpacing(2)
        top = QHBoxLayout(); top.setSpacing(8)
        pic = QLabel(); pic.setPixmap(get_icon(st.get('icon') or st.get('binary') or '', 'multimedia-player').pixmap(QSize(22, 22)))
        name = QLabel(); name.setMinimumWidth(80); name.setTextInteractionFlags(Qt.NoTextInteraction)
        from PyQt5.QtWidgets import QSizePolicy
        name.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Preferred)
        out = QComboBox(); out.setAccessibleName(_('Plays on')); out.setMaximumWidth(220)
        top.addWidget(pic); top.addWidget(name, 1); top.addWidget(out)
        row = QHBoxLayout(); row.setSpacing(10)
        mute = QToolButton(); mute.setCheckable(True); mute.setIconSize(QSize(18, 18)); mute.setFixedSize(30, 30)
        mute.setAccessibleName(_('Mute / unmute')); mute.setToolTip(_('Mute / unmute'))
        slider = volume_slider(maximum=au.max_volume())
        slider.setAccessibleName(_('Volume of {name}').replace('{name}', st['app']))
        value = QLabel('—'); value.setFixedWidth(46); value.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        row.addWidget(mute); row.addWidget(slider, 1); row.addWidget(value)
        grid.addLayout(top); grid.addLayout(row)
        timer = QTimer(w); timer.setSingleShot(True); timer.setInterval(70)
        idx = int(st['index'])
        timer.timeout.connect(lambda i=idx, sl=slider: self._snd_program_do('volume', i, sl.value()))
        slider.valueChanged.connect(lambda v, lab=value, t=timer: (lab.setText(f'{v}%'), t.start()))
        mute.toggled.connect(lambda on, i=idx: self._snd_program_do('mute', i, bool(on)))
        out.activated.connect(lambda n, i=idx, c=out: self._snd_program_do('move', i, c.itemData(n)))
        return {'widget': w, 'name': name, 'slider': slider, 'value': value, 'mute': mute, 'output': out, 'timer': timer}

    def _snd_program_do(self, kind, index, value):
        """A change of one program, sent in a thread (the values are read
        here, in the window's thread)."""
        au = self._au
        if kind == 'move' and not value:
            return
        func = {'volume': au.set_stream_volume, 'mute': au.set_stream_mute, 'move': au.move_stream}[kind]
        run_in_background(self, lambda: func(index, value),
                          (lambda _r, _e: self.sound_refresh(force=True)) if kind == 'move' else None)

    # ------------------------------------------------------------ clear sound (EasyEffects)
    def page_sound_clear(self):
        import eduka_audio as au
        self._au = au
        p = UI.Page('Clear Sound', 'EasyEffects improves the sound of every program: clearer voices for lessons and videos, '
                                   'fuller music, an even volume, and a microphone with less noise.')
        self.ee_state = UI.hint_label(''); p.v.addWidget(self.ee_state)
        brow = QHBoxLayout(); brow.setSpacing(8)
        self.ee_install = QPushButton(get_icon('system-software-install', 'list-add'), ' ' + _('Install EasyEffects…'))
        self.ee_install.clicked.connect(self.sound_install_ee)
        self.ee_open = QPushButton(get_icon('easyeffects', 'preferences-desktop-sound'), ' ' + _('Open EasyEffects'))
        self.ee_open.clicked.connect(lambda: safe_popen((au.easyeffects_command() or ['easyeffects'])))
        brow.addWidget(self.ee_install); brow.addWidget(self.ee_open); brow.addStretch(1); p.v.addLayout(brow)
        prefs = au.read_prefs()
        self.ee_groups = {}
        for side, title, presets in (('output_preset', 'Speakers and headphones', au.OUTPUT_PRESETS),
                                     ('input_preset', 'Microphone', au.INPUT_PRESETS)):
            card = p.new_card(title)
            group = []
            for name, label, hint in presets:
                rb = QRadioButton(_(label)); rb.setProperty('eduka_no_live', True); rb.setChecked(prefs.get(side, '') == name)
                rb.setToolTip(_(hint)); rb.setAccessibleDescription(_(hint))
                rb.toggled.connect(lambda on, s=side, n=name: on and self.sound_preset(s, n))
                card.addWidget(rb); h = UI.hint_label(hint); h.setContentsMargins(26, 0, 0, 4); card.addWidget(h)
                group.append((name, rb))
            self.ee_groups[side] = group
        cr = p.new_card('About')
        cr.addWidget(UI.hint_label('Clear sound uses a little processor time while sound plays; "Off" stops EasyEffects '
                                   'completely. EasyEffects is made by Wellington Wallace and others (GPL-3.0). The presets '
                                   '"Laptop speakers", "Loudness", "Headphones" and "Bass" are by JackHack96 '
                                   '(EasyEffects-Presets, MIT License).'))
        self.sound_clear_state()
        return p.finish()

    def sound_clear_state(self):
        au = self._au
        inst = au.easyeffects_installed()
        self.ee_install.setVisible(not inst); self.ee_open.setVisible(inst)
        for group in self.ee_groups.values():
            for name, rb in group:
                rb.setEnabled(inst or not name)
        if not inst:
            self.ee_state.setText(_('EasyEffects is not installed yet. It is a separate program: install it once, then choose a sound.'))
        else:
            running, ver = au.easyeffects_running(), au.easyeffects_version()
            text = _('EasyEffects {v} is installed.').replace('{v}', ver) if ver else _('EasyEffects is installed.')
            self.ee_state.setText(text + ' ' + (_('It is on.') if running else _('It is off.')))

    def sound_preset(self, side, name):
        au = self._au
        prefs = au.read_prefs(); prefs[side] = name; au.save_prefs(prefs)
        self.show_status(_('Applying…'))
        def done(result, error):
            ok, text = result if result and not error else (False, str(error))
            self.show_status(_(text), error=not ok); self.sound_clear_state()
        run_in_background(self, lambda: au.apply_presets(prefs['output_preset'], prefs['input_preset']), done)

    def sound_install_ee(self):
        self._snd_terminal(self._au.easyeffects_install_command(), self.sound_clear_state)

    def _snd_terminal(self, command, after=None):
        from eduka_common import terminal_command
        if not command or not shutil.which('apt-get'):
            self.show_status(_('Install it with the package manager of this system.'), error=True); return
        try:
            proc = subprocess.Popen(terminal_command(command), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                    start_new_session=True)
        except Exception as e:
            self.show_status(_('Could not open a terminal: ') + str(e), error=True); return
        timer = QTimer(self); timer.setInterval(1500)
        def check():
            if proc.poll() is None: return
            timer.stop(); timer.deleteLater()
            if after: after()
        timer.timeout.connect(check); timer.start()

    # ------------------------------------------------------------ quality and fixes
    QUALITY = (('rates', 'Play music at its own rate (44.1 or 48 kHz) instead of converting it'),
               ('no_suspend', 'Keep the sound card awake: no cut-off first second, no pop, projectors keep their sound'),
               ('buffer', 'Bigger sound buffer: no crackling on older or busy computers (a little delay)'),
               ('resampler', 'Best converting quality (uses more processor time)'))

    def page_sound_quality(self):
        import eduka_audio as au
        self._au = au
        p = UI.Page('Quality & Fixes', 'Settings that fix the most common sound problems on Linux, and a check of this computer.')
        prefs = au.read_prefs()
        self.snd_quality = {}
        for key, label in self.QUALITY:
            box = QCheckBox(_(label)); box.setProperty('eduka_no_live', True); box.setChecked(prefs['quality'].get(key, False))
            p.v.addWidget(box); self.snd_quality[key] = box
        qrow = QHBoxLayout(); qrow.setSpacing(8)
        apply = QPushButton(get_icon('dialog-ok-apply', 'view-refresh'), ' ' + _('Apply and restart the sound'))
        apply.setObjectName('primary'); apply.clicked.connect(self.sound_apply_quality)
        qrow.addWidget(apply); qrow.addStretch(1); p.v.addLayout(qrow)
        p.v.addWidget(UI.hint_label('These settings belong to your account (PipeWire, WirePlumber or PulseAudio). Playing '
                                    'sound stops for a moment while the sound system restarts.'))
        c = p.new_card('Check my sound')
        self.snd_checks = QVBoxLayout(); self.snd_checks.setSpacing(6); c.addLayout(self.snd_checks)
        crow = QHBoxLayout(); crow.setSpacing(8)
        check = QPushButton(get_icon('dialog-information', 'help-about'), ' ' + _('Check my sound')); check.clicked.connect(self.sound_check)
        restart = QPushButton(get_icon('view-refresh'), ' ' + _('Restart the sound system')); restart.clicked.connect(lambda: self.sound_fix('restart'))
        reset = QPushButton(get_icon('edit-undo', 'view-refresh'), ' ' + _('Reset sound settings')); reset.clicked.connect(self.sound_reset)
        for b in (check, restart, reset):
            crow.addWidget(b)
        crow.addStretch(1); c.addLayout(crow)
        return p.finish()

    def sound_apply_quality(self):
        au = self._au
        prefs = au.read_prefs()
        for key, box in self.snd_quality.items():
            prefs['quality'][key] = box.isChecked()
        au.save_prefs(prefs)
        self.show_status(_('Restarting the sound…'))
        def work():
            au.apply_quality(prefs['quality'])
            return au.restart_sound()
        def done(result, error):
            ok, text = result if result and not error else (False, str(error))
            self.show_status(_(text), error=not ok)
        run_in_background(self, work, done)

    def sound_reset(self):
        au = self._au
        for key, box in self.snd_quality.items():
            box.setChecked(au.DEFAULT_PREFS['quality'].get(key, False))
        prefs = au.read_prefs(); prefs['output_preset'] = ''; prefs['input_preset'] = ''; au.save_prefs(prefs)
        for group in getattr(self, 'ee_groups', {}).values():
            for name, rb in group:
                rb.blockSignals(True); rb.setChecked(not name); rb.blockSignals(False)
        run_in_background(self, lambda: au.apply_presets('', ''))
        self.sound_apply_quality()

    def sound_check(self):
        while self.snd_checks.count():
            item = self.snd_checks.takeAt(0)
            if item.widget(): item.widget().hide(); item.widget().deleteLater()
        wait = QLabel(_('Checking…')); self.snd_checks.addWidget(wait)
        def done(result, error):
            wait.hide(); wait.deleteLater()
            for level, text, fix in (result or [('error', str(error), '')]):
                row = QWidget(); r = QHBoxLayout(row); r.setContentsMargins(0, 0, 0, 0); r.setSpacing(8)
                ic = QLabel(); ic.setPixmap(get_icon({'ok': 'emblem-ok', 'warn': 'dialog-warning', 'error': 'dialog-error'}[level],
                                                     'dialog-information').pixmap(20, 20))
                lab = QLabel(text); lab.setWordWrap(True); lab.setTextFormat(Qt.PlainText)
                r.addWidget(ic); r.addWidget(lab, 1)
                if fix:
                    label = {'restart': 'Restart', 'unmute': 'Unmute', 'volume': 'Set 60%', 'profile': 'Choose…',
                             'install-pactl': 'Install…', 'install-firmware': 'Install…'}.get(fix.split(':')[0], 'Fix')
                    b = QPushButton(_(label)); b.clicked.connect(lambda _c=False, f=fix: self.sound_fix(f)); r.addWidget(b)
                self.snd_checks.addWidget(row)
        run_in_background(self, lambda: self._au.diagnose(_), done)

    def sound_fix(self, key):
        au = self._au
        if key.startswith('install-'):
            self._snd_terminal(au.install_command(key), self.sound_check); return
        if key == 'profile':
            self.open_page('sound'); return
        self.show_status(_('Working…'))
        def done(result, error):
            ok, text = result if result and not error else (False, str(error))
            self.show_status(_(text or 'Done.'), error=not ok)
            QTimer.singleShot(400, self.sound_check)
        run_in_background(self, lambda: au.fix_problem(key), done)

    def page_a11y_hearing(self):
        import eduka_a11y as ea
        self._a11y = ea
        p = UI.Page('Hearing', 'See what you cannot hear and hear everything with one ear: sound and network status as '
                               'text, mono sound and longer notifications.')
        f = UI.form()
        self.hearing_access = QCheckBox('Show network, sound and alert status as text on Eduka-Panel')
        f.addRow('Status as text', self.hearing_access)
        self.a11y_mono = self._own(QCheckBox('Mono sound: both ears and both speakers play everything'))
        self.a11y_mono.clicked.connect(self.change_mono_sound)
        f.addRow('Mono sound', self.a11y_mono)
        f.addRow('', UI.hint_label('Good with one earphone, one speaker or hearing on one side. It stays on after logging in again.'))
        row = QHBoxLayout(); row.setSpacing(8)
        snd = QPushButton(get_icon('audio-volume-high', ['preferences-desktop-sound']), ' ' + _('Sound settings…'))
        snd.clicked.connect(lambda: self.open_page('sound'))
        notes = QPushButton(get_icon('preferences-system-notifications'), ' ' + _('Notifications…'))
        notes.clicked.connect(lambda: self.open_page('notifications'))
        row.addWidget(snd); row.addWidget(notes); row.addStretch(1)
        f.addRow('More', row)
        p.v.addLayout(f)
        self.a11y_mono.setChecked(ea.mono_sound_on())
        return p.finish()

    def change_mono_sound(self, on):
        ea = self._a11y
        def done(result, error):
            ok, text = result if result and not error else (False, str(error))
            if not ok: self.a11y_mono.setChecked(ea.mono_sound_on())
            self.show_status(_(text), error=not ok)
        run_in_background(self, lambda: ea.apply_mono_sound(bool(on)), done)

    def page_a11y_speech(self):
        import eduka_a11y as ea
        from eduka_common import orca_available
        self._a11y = ea
        p = UI.Page('Screen Reader', 'Orca reads aloud what is on the screen: Eduka-Desktop, Eduka-Panel, Eduka-Settings '
                                     'and the programs. Set a voice that is easy to follow.')
        f = UI.form()
        self.orca = QCheckBox('Orca screen reader — speaks focused applications and menus')
        f.addRow('Screen reader', self.orca)
        f.addRow('', UI.hint_label(('Orca is ready.' if orca_available() else
                                    'Orca is not installed: sudo apt install orca speech-dispatcher-espeak-ng.') +
                                   ' Pointer announcements use a short dwell so speech stays smooth.'))
        p.v.addLayout(f)
        v = p.new_card('Voice')
        g = UI.form()
        self.a11y_lang = self._own(QComboBox()); self.a11y_lang.setAccessibleName('Voice language')
        for i, (code, name) in enumerate(ea.VOICE_LANGUAGES):
            self.a11y_lang.addItem(_(name), (code, i == len(ea.VOICE_LANGUAGES) - 1))
        g.addRow('Language', self.a11y_lang)
        def slider(lo, hi, name, low, high):
            s = self._own(QSlider(Qt.Horizontal)); s.setRange(lo, hi); s.setAccessibleName(name); s.setMinimumWidth(220)
            s.setPageStep(max(1, (hi - lo) // 10))
            box = QHBoxLayout(); box.setSpacing(8)
            a = QLabel(_(low)); a.setObjectName('fieldHint'); b = QLabel(_(high)); b.setObjectName('fieldHint')
            box.addWidget(a); box.addWidget(s, 1); box.addWidget(b)
            return s, box
        self.a11y_rate, box = slider(0, 99, 'Speed', 'Slow', 'Fast'); g.addRow('Speed', box)
        self.a11y_pitch, box = slider(0, 9, 'Pitch', 'Low', 'High'); g.addRow('Pitch', box)
        self.a11y_volume, box = slider(0, 9, 'Volume', 'Quiet', 'Loud'); g.addRow('Volume', box)
        v.addLayout(g)
        row = QHBoxLayout(); row.setSpacing(8)
        test = QPushButton(get_icon('media-playback-start'), ' ' + _('Try the voice')); test.clicked.connect(self.try_voice)
        save = QPushButton(get_icon('document-save'), ' ' + _('Use this voice')); save.setObjectName('primary'); save.clicked.connect(self.save_voice)
        more = QPushButton(get_icon('preferences-desktop-accessibility'), ' ' + _('Orca settings…')); more.clicked.connect(self.open_orca_voice_settings)
        for b in (test, more): row.addWidget(b)
        row.addStretch(1); row.addWidget(save); v.addLayout(row)
        keys = p.new_card('Keys to know')
        lines = [('Insert + H', 'Orca help (Insert is the Orca key; on laptops Caps Lock)'),
                 ('Super', 'open Eduka-Desktop; type to search, arrows move between the tiles, Enter opens'),
                 ('Tab / Shift+Tab', 'next or previous control in Eduka-Settings and in programs'),
                 ('Alt+Tab', 'switch between windows'),
                 ('Ctrl+Alt+T', 'terminal'), ('Alt+F2', 'run a command'), ('Ctrl+Alt+L', 'lock the screen'),
                 ('Esc', 'close Eduka-Desktop, menus and dialogs')]
        grid = QGridLayout(); grid.setHorizontalSpacing(14); grid.setVerticalSpacing(4)
        for i, (k, what) in enumerate(lines):
            a = QLabel(k); a.setObjectName('rowTitle'); b = QLabel(_(what)); b.setWordWrap(True)
            a.setAccessibleName(k); b.setAccessibleName(_(what))
            grid.addWidget(a, i, 0, Qt.AlignTop); grid.addWidget(b, i, 1)
        grid.setColumnStretch(1, 1); keys.addLayout(grid)
        voice = ea.orca_voice()
        self.a11y_rate.setValue(voice['rate']); self.a11y_pitch.setValue(voice['pitch']); self.a11y_volume.setValue(voice['volume'])
        want = (voice.get('lang', ''), bool(voice.get('tetun')))
        idx = next((i for i in range(self.a11y_lang.count()) if tuple(self.a11y_lang.itemData(i)) == want), 0)
        self.a11y_lang.setCurrentIndex(idx)
        return p.finish()

    def _voice_values(self):
        code, tetun = self.a11y_lang.currentData()
        return self.a11y_rate.value(), self.a11y_pitch.value(), self.a11y_volume.value(), code, tetun

    def try_voice(self):
        if not self._a11y.test_voice(*self._voice_values()):
            self.show_status(_('No voice: install speech-dispatcher and espeak-ng.'), error=True)

    def save_voice(self):
        if self._a11y.set_orca_voice(*self._voice_values()):
            again = self._a11y.restart_orca_if_running()
            self.show_status(_('Orca uses this voice now.') if again else _('Orca uses this voice when it starts.'))
        else:
            self.show_status(_('The voice could not be saved.'), error=True)

    # ------------------------------------------------------------ fonts
    def page_fonts(self):
        import eduka_fonts as ef
        self._ef = ef
        p = UI.Page('Fonts', 'The letters of the whole desktop: Eduka, LXQt and GTK programs, the desktop icons '
                             'and the window titles. A change is used at once.')
        f = UI.form(); self.font_buttons = {}
        for role, name, hint in FONT_ROLES:
            b = QPushButton(); b.setObjectName('fontButton'); b.setMinimumWidth(270); b.setMinimumHeight(34)
            b.setCursor(Qt.PointingHandCursor); b.setAccessibleName(name); b.setAccessibleDescription(hint)
            b.clicked.connect(lambda _c=False, r=role: self.choose_font(r))
            box = QVBoxLayout(); box.setSpacing(3); box.addWidget(b, 0, Qt.AlignLeft); box.addWidget(UI.hint_label(hint))
            f.addRow(name, box); self.font_buttons[role] = b
        p.v.addLayout(f)

        c = p.new_card('Font Settings')
        g = UI.form()
        scale = QHBoxLayout(); scale.setSpacing(6)
        minus = QToolButton(); minus.setText('−'); minus.setObjectName('stepButton'); minus.setFixedSize(34, 32)
        plus = QToolButton(); plus.setText('+'); plus.setObjectName('stepButton'); plus.setFixedSize(34, 32)
        minus.setAccessibleName('Smaller text'); plus.setAccessibleName('Bigger text')
        self.font_scale = QDoubleSpinBox(); self.font_scale.setRange(ef.SCALE_MIN, ef.SCALE_MAX); self.font_scale.setSingleStep(0.05)
        self.font_scale.setDecimals(2); self.font_scale.setButtonSymbols(QAbstractSpinBox.NoButtons); self.font_scale.setAlignment(Qt.AlignCenter)
        self.font_scale.setFixedWidth(76); self.font_scale.setAccessibleName('Text scaling factor')
        minus.clicked.connect(self.font_scale.stepDown); plus.clicked.connect(self.font_scale.stepUp)
        minus.setAutoRepeat(True); plus.setAutoRepeat(True)
        scale.addWidget(minus); scale.addWidget(self.font_scale); scale.addWidget(plus); scale.addStretch(1)
        g.addRow('Text scaling factor', scale)
        g.addRow('', UI.hint_label('Bigger or smaller letters everywhere; programs that are open use it when they start again.'))
        self.font_hinting = QComboBox(); self.font_hinting.setAccessibleName('Hinting')
        for key, text in (('none', 'None'), ('slight', 'Slight'), ('medium', 'Medium'), ('full', 'Full')):
            self.font_hinting.addItem(_(text), key)
        g.addRow('Hinting', self.font_hinting)
        self.font_aa = QComboBox(); self.font_aa.setAccessibleName('Antialiasing')
        for key, text in (('none', 'None (sharp edges)'), ('grayscale', 'Grayscale (projectors and all screens)'),
                          ('rgba', 'Subpixel (flat LCD screens)')):
            self.font_aa.addItem(_(text), key)
        g.addRow('Antialiasing', self.font_aa)
        self.font_rgba = QComboBox(); self.font_rgba.setAccessibleName('RGBA order')
        for key, text in (('rgb', 'RGB'), ('bgr', 'BGR'), ('vrgb', 'Vertical RGB'), ('vbgr', 'Vertical BGR')):
            self.font_rgba.addItem(_(text), key)
        g.addRow('RGBA order', self.font_rgba)
        c.addLayout(g)
        self.font_preview = QLabel('Edukasaun ba ema hotu — Pendidikan untuk semua — Education for everyone. 0123456789')
        self.font_preview.setObjectName('fontPreview'); self.font_preview.setWordWrap(True)
        self.font_preview.setAccessibleName('Font preview')
        c.addWidget(self.font_preview)
        row = QHBoxLayout(); row.addStretch(1)
        reset = QPushButton(get_icon('edit-undo', 'document-revert'), ' ' + _('Reset to defaults')); reset.clicked.connect(self.reset_fonts)
        row.addWidget(reset); c.addLayout(row)
        p.v.addWidget(UI.hint_label('Fonts are written for Qt (LXQt), GTK 2, 3 and 4, the X resources, fontconfig, '
                                    'the desktop icons (pcmanfm-qt), Openbox and xfwm4.'))
        self._font_timer = QTimer(self); self._font_timer.setSingleShot(True); self._font_timer.setInterval(650)
        self._font_timer.timeout.connect(self.save_font_rendering)
        self.load_fonts()
        self.font_scale.valueChanged.connect(lambda *_a: self._font_timer.start())
        for combo in (self.font_hinting, self.font_aa, self.font_rgba):
            combo.activated.connect(lambda *_a: self._font_timer.start())
        self.font_aa.currentIndexChanged.connect(lambda *_a: self.font_rgba.setEnabled(self.font_aa.currentData() == 'rgba'))
        return p.finish()

    def load_fonts(self):
        ef = self._ef
        self._fonts = ef.current_fonts()
        for role, b in self.font_buttons.items():
            font = self._fonts[role]
            self.show_font_on(b, font)
            b.setToolTip(_('Choose the font…'))
        render = ef.current_rendering()
        for combo, key in ((self.font_hinting, 'hinting'), (self.font_aa, 'antialias'), (self.font_rgba, 'rgba')):
            combo.blockSignals(True); combo.setCurrentIndex(max(0, combo.findData(render[key]))); combo.blockSignals(False)
        self.font_rgba.setEnabled(render['antialias'] == 'rgba')
        self.font_scale.blockSignals(True); self.font_scale.setValue(render['scale']); self.font_scale.blockSignals(False)
        self.font_preview.setFont(self.qfont(self._fonts['default'], limit=18))

    def show_font_on(self, button, font):
        """The button names the font and is written in it (at most 13 pt)."""
        family = font['family'].replace('"', '')
        button.setText(self._ef.describe(font))
        button.setStyleSheet('font-family:"%s";font-size:%gpt;font-weight:%d;font-style:%s;padding:4px 18px;'
                             % (family, min(font['size'], 13), font['weight'], 'italic' if font.get('italic') else 'normal'))

    def qfont(self, font, limit=None):
        q = QFont(font['family']); size = font['size']
        q.setPointSizeF(min(size, limit) if limit else size)
        q.setWeight(self._ef.qt_weight(font['weight'])); q.setItalic(bool(font.get('italic')))
        return q

    def choose_font(self, role):
        ef = self._ef
        name = dict((r, n) for r, n, _h in FONT_ROLES)[role]
        options = QFontDialog.FontDialogOptions()
        if role == 'monospace':
            options |= QFontDialog.MonospacedFonts
        font, ok = QFontDialog.getFont(self.qfont(self._fonts[role]), self, _(name), options)
        if not ok:
            return
        new = ef.make_font(font.family(), font.pointSizeF() if font.pointSizeF() > 0 else self._fonts[role]['size'],
                           ef.css_weight(font.weight()), font.italic())
        self._fonts[role] = new
        b = self.font_buttons[role]; self.show_font_on(b, new); b.setEnabled(False)
        if role == 'default':
            self.font_preview.setFont(self.qfont(new, limit=18))
        def done(ok, error):
            b.setEnabled(True)
            if ok and not error:
                self.show_status(_('{name}: {font}').replace('{name}', _(name)).replace('{font}', ef.describe(new)))
            else:
                self.show_status(_('The font could not be saved.'), error=True)
        run_in_background(self, lambda: ef.apply_font(role, new), done)

    def save_font_rendering(self):
        ef = self._ef
        render = {'hinting': self.font_hinting.currentData(), 'antialias': self.font_aa.currentData(),
                  'rgba': self.font_rgba.currentData(), 'scale': round(self.font_scale.value(), 2)}
        def done(ok, error):
            if ok and not error:
                self.show_status(_('Font settings saved. Programs that are open use them when they start again.'))
            else:
                self.show_status(_('The font settings could not be saved.'), error=True)
        run_in_background(self, lambda: ef.apply_rendering(render), done)

    def reset_fonts(self):
        if QMessageBox.question(self, _('Reset fonts'), _('Use the Edukasaun fonts and font settings again?'),
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        ef = self._ef
        for b in self.font_buttons.values(): b.setEnabled(False)
        def done(_ok, error):
            for b in self.font_buttons.values(): b.setEnabled(True)
            self.load_fonts()
            self.show_status(_('The fonts are the Edukasaun fonts again.') if not error else _('The fonts could not be reset.'), error=bool(error))
        run_in_background(self, ef.reset_fonts, done)

    # ------------------------------------------------------------ users
    def page_users(self):
        import eduka_accounts as ea
        self._ea = ea
        p = UI.Page('Users', 'The accounts of the people who use this computer: add and remove accounts, '
                             'change names, pictures, passwords and who is an administrator.')
        body = QHBoxLayout(); body.setSpacing(14)
        left = QVBoxLayout(); left.setSpacing(8)
        self.users_list = QListWidget(); self.users_list.setObjectName('layoutList'); self.users_list.setIconSize(QSize(40, 40))
        self.users_list.setFixedWidth(232); self.users_list.setMinimumHeight(300); self.users_list.setSpacing(2)
        self.users_list.setAccessibleName(_('User accounts'))
        left.addWidget(self.users_list, 1)
        add = QPushButton(get_icon('list-add'), ' ' + _('Add account…')); add.clicked.connect(self.add_user)
        left.addWidget(add)
        body.addLayout(left)

        det = QVBoxLayout(); det.setSpacing(8)
        head = QHBoxLayout(); head.setSpacing(12)
        self.user_pic = QToolButton(); self.user_pic.setFixedSize(92, 92); self.user_pic.setIconSize(QSize(84, 84)); self.user_pic.setAutoRaise(True)
        self.user_pic.setCursor(Qt.PointingHandCursor); self.user_pic.setToolTip(_('Change the picture')); self.user_pic.clicked.connect(self.change_user_picture)
        self.user_pic.setAccessibleName(_('Account picture'))
        head.addWidget(self.user_pic)
        names = QVBoxLayout(); names.setSpacing(2)
        self.user_title = QLabel(''); self.user_title.setObjectName('cardTitle'); self.user_title.setWordWrap(True)
        self.user_sub = QLabel(''); self.user_sub.setObjectName('fieldHint'); self.user_sub.setWordWrap(True)
        names.addWidget(self.user_title); names.addWidget(self.user_sub); names.addStretch(1)
        head.addLayout(names, 1); det.addLayout(head)
        # A compact grid (short titles) leaves the fields room next to the list.
        f = QGridLayout(); f.setHorizontalSpacing(10); f.setVerticalSpacing(8); f.setColumnStretch(1, 1)
        def title(text):
            t = QLabel(text); t.setObjectName('rowTitle'); return t
        self.user_full = QLineEdit(); self.user_full.setMaxLength(64)
        save_name = QPushButton(_('Save')); save_name.clicked.connect(self.save_user_full_name)
        self.user_full.returnPressed.connect(self.save_user_full_name)
        f.addWidget(title('Full name'), 0, 0); f.addWidget(self.user_full, 0, 1); f.addWidget(save_name, 0, 2)
        self.user_login = QLabel(''); rename = QPushButton(_('Rename…')); rename.clicked.connect(self.rename_user)
        f.addWidget(title('Login name'), 1, 0); f.addWidget(self.user_login, 1, 1); f.addWidget(rename, 1, 2)
        self.user_type = QComboBox(); self.user_type.addItem(_('Standard'), False); self.user_type.addItem(_('Administrator'), True)
        self.user_type.activated.connect(self.change_user_type)
        f.addWidget(title('Account type'), 2, 0); f.addWidget(self.user_type, 2, 1, 1, 2)
        pw = QPushButton(get_icon('dialog-password', 'document-encrypt'), ' ' + _('Change password…')); pw.clicked.connect(self.change_user_password)
        f.addWidget(title('Password'), 3, 0); f.addWidget(pw, 3, 1, 1, 2, Qt.AlignLeft)
        self.user_visible = QCheckBox(_('Show on the login screen')); self.user_visible.clicked.connect(self.change_user_hidden)
        f.addWidget(self.user_visible, 4, 0, 1, 3)
        self.user_enabled = QCheckBox(_('This account can log in')); self.user_enabled.clicked.connect(self.change_user_lock)
        f.addWidget(self.user_enabled, 5, 0, 1, 3)
        det.addLayout(f)
        self.user_note = UI.hint_label(''); det.addWidget(self.user_note)
        drow = QHBoxLayout(); drow.addStretch(1)
        self.user_delete = QPushButton(get_icon('list-remove', 'edit-delete'), ' ' + _('Delete account…')); self.user_delete.clicked.connect(self.delete_user)
        drow.addWidget(self.user_delete); det.addLayout(drow)
        det.addStretch(1)
        body.addLayout(det, 1)
        p.v.addLayout(body)
        p.v.addWidget(UI.hint_label('Changing another account asks for an administrator password. Your own picture, '
                                    'name and password can be changed without one. Pictures are used by the login '
                                    'screen (SDDM) and by Eduka-Desktop.'))
        self.users_list.currentRowChanged.connect(self.show_user)
        self._users = []
        QTimer.singleShot(0, self.reload_users)
        return p.finish()

    def reload_users(self, select=None):
        ea = self._ea
        current = select or (self._users[self.users_list.currentRow()]['name'] if 0 <= self.users_list.currentRow() < len(self._users) else None)
        self._users = ea.list_users()
        self.users_list.blockSignals(True); self.users_list.clear()
        row = 0
        for i, u in enumerate(self._users):
            kind = _('Administrator') if u['admin'] else _('Standard')
            extra = []
            if u['current']: extra.append(_('you'))
            if u['hidden']: extra.append(_('hidden'))
            if u.get('locked'): extra.append(_('locked'))
            text = (u['full_name'] or u['name']) + '\n' + u['name'] + ' · ' + kind + (' · ' + ', '.join(extra) if extra else '')
            it = QListWidgetItem(QIcon(user_picture(u, 40)), text); it.setSizeHint(QSize(212, 52))
            it.setToolTip(u['home']); self.users_list.addItem(it)
            if u['name'] == current:
                row = i
        self.users_list.blockSignals(False)
        if self._users:
            self.users_list.setCurrentRow(row); self.show_user(row)

    def selected_user(self):
        row = self.users_list.currentRow()
        return self._users[row] if 0 <= row < len(self._users) else None

    def show_user(self, row):
        u = self.selected_user()
        if not u:
            return
        self.user_pic.setIcon(QIcon(user_picture(u, 84)))
        self.user_title.setText(u['full_name'] or u['name'])
        bits = [_('Administrator') if u['admin'] else _('Standard account')]
        if u['current']: bits.append(_('this is you'))
        if u['logged_in'] and not u['current']: bits.append(_('logged in now'))
        self.user_sub.setText(' · '.join(bits) + '\n' + u['home'])
        self.user_full.setText(u['full_name']); self.user_login.setText(u['name'])
        self.user_type.setCurrentIndex(1 if u['admin'] else 0)
        self.user_visible.setChecked(not u['hidden'])
        self.user_enabled.setChecked(u.get('locked') is not True)
        self.user_enabled.setEnabled(not u['current'])
        self.user_delete.setEnabled(not u['current'])
        notes = []
        if u['current']:
            notes.append(_('Your own account: it cannot be deleted, locked or renamed from here.'))
        if u['logged_in'] and not u['current']:
            notes.append(_('This account is logged in; log it out before you rename or delete it.'))
        self.user_note.setText(' '.join(notes))

    def users_done(self, ok, message, select=None):
        self.show_status(_(message) if ok else _('Not changed: {e}').replace('{e}', _(message)), error=not ok)
        self.reload_users(select)

    def add_user(self):
        d = AddUserDialog(self)
        if not d.exec_():
            return
        req = d.request()
        ok, msg = self._ea.run_helper(req)
        if ok:
            img = d.image or self._ea.initials_avatar(req['full_name'], req['name'], theme_accent())
            self.set_picture_for({'name': req['name'], 'current': False}, img, quiet=True)
        self.users_done(ok, msg, req['name'])

    def set_picture_for(self, user, image, quiet=False):
        ea = self._ea
        target = CACHE_DIR/'ui'/f'avatar-{user["name"]}.png'
        if not ea.make_avatar(image, target):
            return False, 'The picture could not be prepared.'
        os.chmod(target, 0o600)
        if user.get('current'):
            ok, msg = ea.set_own_avatar(str(target))
        else:
            ok, msg = ea.run_helper({'action': 'avatar', 'name': user['name'], 'image': str(target)})
        if not quiet:
            self.users_done(ok, msg, user['name'])
        return ok, msg

    def change_user_picture(self):
        u = self.selected_user()
        if not u:
            return
        d = AvatarPicker(self, u)
        if d.exec_() and d.result_image is not None:
            self.set_picture_for(u, d.result_image)

    def save_user_full_name(self):
        u = self.selected_user()
        if not u:
            return
        text = self.user_full.text().strip()
        if text == u['full_name']:
            return
        if u['current']:
            ok, msg = self._ea.set_own_full_name(text)
        else:
            ok, msg = self._ea.run_helper({'action': 'full_name', 'name': u['name'], 'full_name': text})
        self.users_done(ok, msg, u['name'])

    def rename_user(self):
        u = self.selected_user()
        if not u:
            return
        if u['current']:
            self.show_status(_('Your own login name can only be changed from another administrator account.'), error=True); return
        from PyQt5.QtWidgets import QInputDialog
        new, ok = QInputDialog.getText(self, _('Rename login name'), _('New login name for {n}:').replace('{n}', u['name']), text=u['name'])
        new = (new or '').strip()
        if not ok or not new or new == u['name']:
            return
        reason = self._ea.check_name(new)
        if reason:
            self.show_status(_(reason), error=True); return
        ok, msg = self._ea.run_helper({'action': 'rename', 'name': u['name'], 'new_name': new})
        self.users_done(ok, msg, new if ok else u['name'])

    def change_user_type(self, *_a):
        u = self.selected_user()
        if not u:
            return
        want = bool(self.user_type.currentData())
        if want == u['admin']:
            return
        if not want and u['current'] and QMessageBox.question(self, _('Account type'),
                _('You will no longer be an administrator. Continue?')) != QMessageBox.Yes:
            self.user_type.setCurrentIndex(1); return
        ok, msg = self._ea.run_helper({'action': 'admin', 'name': u['name'], 'admin': want})
        self.users_done(ok, msg, u['name'])

    def change_user_password(self):
        u = self.selected_user()
        if not u:
            return
        import eduka_fingerprint as efp
        d = PasswordDialog(self, u, own=u['current'], fingerprint=efp.pam_mode() != 'off')
        if not d.exec_():
            return
        if u['current'] and d.forgot.isChecked():
            ok, msg = self._ea.reset_own_password(d.new.text())
        elif u['current']:
            ok, msg = self._ea.change_own_password(d.old.text(), d.new.text())
        else:
            ok, msg = self._ea.run_helper({'action': 'password', 'name': u['name'], 'password': d.new.text()})
        self.users_done(ok, msg, u['name'])

    def change_user_hidden(self, visible):
        u = self.selected_user()
        if not u:
            return
        ok, msg = self._ea.run_helper({'action': 'hidden', 'name': u['name'], 'hidden': not visible})
        self.users_done(ok, msg, u['name'])

    def change_user_lock(self, enabled):
        u = self.selected_user()
        if not u:
            return
        ok, msg = self._ea.run_helper({'action': 'lock', 'name': u['name'], 'locked': not enabled})
        if not ok:
            self.user_enabled.setChecked(not enabled)
        self.users_done(ok, msg, u['name'])

    def delete_user(self):
        u = self.selected_user()
        if not u or u['current']:
            return
        box = QMessageBox(self); box.setWindowTitle(_('Delete account')); box.setIcon(QMessageBox.Warning)
        box.setText(_('Delete the account {n}?').replace('{n}', u['full_name'] or u['name']))
        box.setInformativeText(_('Its files in {h} can be kept or deleted.').replace('{h}', u['home']))
        delete_all = box.addButton(_('Delete account and files'), QMessageBox.DestructiveRole)
        keep = box.addButton(_('Delete account, keep files'), QMessageBox.AcceptRole)
        box.addButton(_('Cancel'), QMessageBox.RejectRole)
        box.exec_()
        if box.clickedButton() not in (delete_all, keep):
            return
        ok, msg = self._ea.run_helper({'action': 'delete', 'name': u['name'], 'keep_files': box.clickedButton() is keep})
        self.users_done(ok, msg)
