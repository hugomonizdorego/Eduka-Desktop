#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Wi-Fi with a QR code, for Eduka-Norra and Eduka-Settings (1.2.7).

The idea comes from wifi-qr by Kokoye (GPL-3.0,
https://github.com/kokoye2007/wifi-qr): a phone or a router shows the
Wi-Fi as a QR code, the camera reads it and the computer connects; and
the other way round, the computer shows its own Wi-Fi as a code for a phone.

* Scan: zbarcam (package zbar-tools) reads the camera (V4L2) and shows
  what it sees in a window of its own; only QR codes are read. A code
  like WIFI:T:WPA;S:<name>;P:<password>;H:true;; is understood (WPA and
  WPA2, WPA3 (SAE), WEP and open networks, hidden networks too).
* From a picture: zbarimg reads a photo or a screenshot of a code.
* By hand: the name, the kind of security and the password typed in.
* Connect: NetworkManager (eduka_network.connect); the person chooses
  whether the network is remembered (else it is kept only until the
  computer restarts).
* Share: the Wi-Fi this computer uses as a code (qrencode, or
  python3-qrcode), with its password when NetworkManager gives it.

Every value is passed to the programs as one argument (never a shell);
the password goes to qrencode through its input, not its command line.
"""
import re
import shutil
import subprocess
from pathlib import Path

from PyQt5.QtCore import QProcess, QSize, Qt, QThread, QTimer, pyqtSignal
from PyQt5.QtGui import QColor, QIcon, QImage, QPainter, QPixmap
from PyQt5.QtWidgets import (QCheckBox, QComboBox, QDialog, QFileDialog, QFormLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QStackedWidget, QVBoxLayout, QWidget)

try:
    from eduka_common import _, dialog_qss
except Exception:                                  # tests outside the suite
    def _(text, lang=None):
        return text

    def dialog_qss(scoped=True):
        return ''

import eduka_network

SECURITY = (('WPA', 'WPA or WPA2 Personal'), ('SAE', 'WPA3 Personal'), ('WEP', 'WEP (old)'), ('', 'Open (no password)'))
_NM_SECURITY = {'WPA': 'WPA2', 'SAE': 'WPA3', 'WEP': 'WEP', '': ''}


# ---------------------------------------------------------------- the code itself
def _split(body):
    """The fields of a WIFI: code, split at ; that are not escaped (the
    escapes are kept)."""
    parts, cur, esc = [], [], False
    for ch in body:
        if esc:
            cur.append(ch); esc = False
        elif ch == '\\':
            cur.append(ch); esc = True
        elif ch == ';':
            parts.append(''.join(cur)); cur = []
        else:
            cur.append(ch)
    if cur:
        parts.append(''.join(cur))
    return parts


def _value(raw):
    """A field without its quotes (only quotes that are not escaped) and
    without its escapes."""
    if len(raw) >= 2 and raw[0] == '"' and raw[-1] == '"' and not re.search(r'(?<!\\)(\\\\)*\\"$', raw):
        raw = raw[1:-1]
    return re.sub(r'\\(.)', r'\1', raw)


def parse(text):
    """{'ssid', 'security' ('WPA', 'SAE', 'WEP' or ''), 'password', 'hidden'}
    of a Wi-Fi QR code, or None when the text is not one (or not valid)."""
    text = str(text or '').strip()
    if text[:5].upper() != 'WIFI:' or len(text) > 600:
        return None
    fields = {}
    for part in _split(text[5:]):
        key, sep, value = part.partition(':')
        if sep and key.strip():
            fields.setdefault(key.strip().upper(), value)
    ssid = _value(fields.get('S', ''))
    kind = _value(fields.get('T', '')).strip().upper()
    security = {'WPA': 'WPA', 'WPA2': 'WPA', 'WPA/WPA2': 'WPA', 'WPA2-PSK': 'WPA', 'SAE': 'SAE', 'WPA3': 'SAE',
                'WEP': 'WEP', 'NOPASS': '', 'NONE': '', 'OPEN': '', '': None}.get(kind, 'WPA')
    password = _value(fields.get('P', ''))
    if security is None:                           # no T: the password tells
        security = 'WPA' if password else ''
    if not security:
        password = ''
    if not ssid or len(ssid.encode('utf-8')) > 32 or len(password) > 64:
        return None
    if any(ord(c) < 32 or ord(c) == 127 for c in ssid + password):
        return None
    if security in ('WPA', 'SAE') and len(password) < 8:
        return None
    return {'ssid': ssid, 'security': security, 'password': password,
            'hidden': _value(fields.get('H', '')).strip().lower() in ('true', '1', 'yes')}


def qr_text(ssid, password='', security='WPA', hidden=False):
    """The text of a Wi-Fi QR code (special characters escaped)."""
    def esc(value):
        return re.sub(r'([\\;,:"])', r'\\\1', str(value))
    kind = {'': 'nopass', 'WEP': 'WEP', 'SAE': 'SAE'}.get(security, 'WPA')
    parts = [f'T:{kind}', f'S:{esc(ssid)}'] + ([f'P:{esc(password)}'] if kind != 'nopass' else []) + \
        (['H:true'] if hidden else [])
    return 'WIFI:' + ';'.join(parts) + ';;'


def qr_pixmap(text, size):
    """The QR code of a text as a picture (python3-qrcode, else qrencode
    reading its input), or None."""
    matrix = None
    try:
        import qrcode
        q = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
        q.add_data(text); q.make(fit=True); matrix = q.get_matrix()
    except Exception:
        matrix = None
    if matrix:
        n = len(matrix); cell = max(1, size // n)
        img = QImage(n * cell, n * cell, QImage.Format_RGB32); img.fill(QColor('#ffffff'))
        p = QPainter(img); p.setPen(Qt.NoPen); p.setBrush(QColor('#000000'))
        for y, row in enumerate(matrix):
            for x, on in enumerate(row):
                if on:
                    p.drawRect(x * cell, y * cell, cell, cell)
        p.end()
        return QPixmap.fromImage(img)
    if shutil.which('qrencode'):
        try:
            out = subprocess.run(['qrencode', '-o', '-', '-t', 'PNG', '-s', '8', '-m', '2', '-l', 'M'],
                                 input=text.encode('utf-8'), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 timeout=5).stdout
            pm = QPixmap()
            if out and pm.loadFromData(out, 'PNG'):
                return pm.scaled(size, size, Qt.KeepAspectRatio, Qt.FastTransformation)
        except (OSError, subprocess.SubprocessError):
            pass
    return None


# ---------------------------------------------------------------- the camera and pictures
def cameras():
    """[(device, name)] of the cameras (the first node of each)."""
    out = []
    for d in sorted(Path('/sys/class/video4linux').glob('video*'), key=lambda x: int(re.sub(r'\D', '', x.name) or 0)):
        try:
            if (d/'index').exists() and (d/'index').read_text().strip() not in ('', '0'):
                continue
            name = (d/'name').read_text().strip() if (d/'name').exists() else d.name
        except OSError:
            continue
        dev = Path('/dev')/d.name
        if dev.exists():
            out.append((str(dev), name[:60]))
    return out


def scanner_ready():
    return bool(shutil.which('zbarcam'))


def decode_picture(path):
    """The texts of the QR codes in a picture (zbarimg)."""
    if not shutil.which('zbarimg') or not Path(path).is_file():
        return []
    try:
        out = subprocess.run(['zbarimg', '--raw', '-q', '-Sdisable', '-Sqrcode.enable', '--', str(path)],
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=20).stdout
    except (OSError, subprocess.SubprocessError):
        return []
    return [line for line in out.decode('utf-8', 'replace').splitlines() if line.strip()]


# ---------------------------------------------------------------- this computer's Wi-Fi
def current_wifi():
    """The Wi-Fi in use: {'ssid', 'security', 'password', 'hidden'} (the
    password is '' when NetworkManager does not give it), or None."""
    ok, out = eduka_network.nm(['-t', '-f', 'NAME,TYPE', 'connection', 'show', '--active'], timeout=8)
    if not ok:
        return None
    name = next((f[0] for f in (eduka_network.split(l) for l in out.splitlines())
                 if len(f) >= 2 and 'wireless' in f[1]), '')
    if not name:
        return None
    fields = ('802-11-wireless.ssid', '802-11-wireless.hidden', '802-11-wireless-security.key-mgmt',
              '802-11-wireless-security.psk', '802-11-wireless-security.wep-key0')
    ok, out = eduka_network.nm(['-e', 'no', '-s', '-g', ','.join(fields), 'connection', 'show', 'id', name], timeout=10)
    if not ok:
        ok, out = eduka_network.nm(['-e', 'no', '-g', ','.join(fields[:3]), 'connection', 'show', 'id', name], timeout=10)
        if not ok:
            return {'ssid': name, 'security': 'WPA', 'password': '', 'hidden': False}
    values = (out.split('\n') + [''] * 5)[:5]
    mgmt = values[2].strip()
    if mgmt == 'wpa-eap':
        return {'ssid': values[0] or name, 'security': 'EAP', 'password': '', 'hidden': values[1].strip() == 'yes'}
    security = {'wpa-psk': 'WPA', 'sae': 'SAE', 'none': 'WEP', '': '', 'owe': ''}.get(mgmt, 'WPA')
    password = values[3] if security in ('WPA', 'SAE') else values[4] if security == 'WEP' else ''
    return {'ssid': values[0] or name, 'security': security, 'password': password.strip('\r'),
            'hidden': values[1].strip() == 'yes'}


def connect(info, remember=True):
    """(ok, message) of connecting to the network of a code."""
    ok, kind, detail = eduka_network.connect(info['ssid'], info.get('password', ''),
                                             _NM_SECURITY.get(info.get('security', 'WPA'), 'WPA2'),
                                             hidden=bool(info.get('hidden')), remember=remember)
    if ok:
        return True, _('Connected to {name}.').replace('{name}', info['ssid'])
    text = eduka_network.ERRORS.get(kind)
    return False, _(text) if text else (_('Could not connect.') + (f' ({detail})' if detail else ''))


# ---------------------------------------------------------------- the window
class _Job(QThread):
    done = pyqtSignal(object)

    def __init__(self, work, parent):
        super().__init__(parent)
        self.work = work

    def run(self):
        try:
            result = self.work()
        except Exception as e:                     # shown, never raised
            result = e
        self.done.emit(result)


class WifiQrDialog(QDialog):
    """Scan, type or share a Wi-Fi QR code. mode: 'scan' or 'share'.
    1.2.8: `auto_connect` (Eduka-Panel → Wi-Fi → "Scan QR code"): a code that
    was read connects at once, remembered, and the window closes when the
    internet works; `ssid`: the network that was chosen in the list (a code
    of another network is shown first)."""

    def __init__(self, parent=None, mode='scan', auto_connect=False, ssid=''):
        super().__init__(parent)
        self.auto_connect, self.wanted = bool(auto_connect), str(ssid or '')
        self.setWindowTitle(_('Wi-Fi with a QR code'))
        self.setWindowIcon(QIcon.fromTheme('network-wireless'))
        self.setObjectName('wifiQr'); self.setStyleSheet(dialog_qss(scoped=False))
        self.setMinimumWidth(420)
        self.proc = None; self.found = None; self.jobs = []; self.buffer = b''
        v = QVBoxLayout(self); v.setContentsMargins(18, 16, 18, 14); v.setSpacing(10)
        self.stack = QStackedWidget(); v.addWidget(self.stack, 1)
        self.status = QLabel(''); self.status.setWordWrap(True); self.status.setObjectName('wifiQrStatus')
        v.addWidget(self.status)
        self.pages = {}
        for key, build in (('scan', self._build_scan), ('confirm', self._build_confirm), ('manual', self._build_manual),
                           ('share', self._build_share)):
            w = QWidget(); build(w); self.pages[key] = w; self.stack.addWidget(w)
        bottom = QHBoxLayout(); bottom.addStretch(1)
        self.close_button = QPushButton(_('Close')); self.close_button.clicked.connect(self.reject)
        bottom.addWidget(self.close_button); v.addLayout(bottom)
        self.show_page(mode if mode in self.pages else 'scan')

    # -------------------------------------------------------- pages
    def _title(self, lay, text, icon_name):
        row = QHBoxLayout(); row.setSpacing(10)
        pic = QLabel(); pic.setPixmap(QIcon.fromTheme(icon_name, QIcon.fromTheme('network-wireless')).pixmap(QSize(32, 32)))
        words = QLabel(text); words.setWordWrap(True); words.setStyleSheet('font-size:15px;font-weight:700;')
        row.addWidget(pic); row.addWidget(words, 1); lay.addLayout(row)

    def _build_scan(self, w):
        lay = QVBoxLayout(w); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(8)
        self._title(lay, _('Scan the QR code of a Wi-Fi'), 'camera-web')
        self.scan_hint = QLabel(_('Hold the code of the router or of a phone in front of the camera. The camera picture '
                                  'opens in its own window; the code is read by itself.'))
        self.scan_hint.setWordWrap(True); lay.addWidget(self.scan_hint)
        self.camera = QComboBox(); self.camera.setAccessibleName(_('Camera')); lay.addWidget(self.camera)
        self.camera.activated.connect(lambda _i: self.start_scan())
        row = QHBoxLayout(); row.setSpacing(8)
        self.scan_button = QPushButton(QIcon.fromTheme('camera-web'), ' ' + _('Scan again'))
        self.scan_button.clicked.connect(self.start_scan)
        picture = QPushButton(QIcon.fromTheme('image-x-generic'), ' ' + _('From a picture…'))
        picture.clicked.connect(self.from_picture)
        manual = QPushButton(QIcon.fromTheme('input-keyboard'), ' ' + _('Type it in…'))
        manual.clicked.connect(lambda: self.show_page('manual'))
        row.addWidget(self.scan_button); row.addWidget(picture); row.addWidget(manual); row.addStretch(1)
        lay.addLayout(row)
        big = QLabel(); big.setAlignment(Qt.AlignCenter)
        big.setPixmap(QIcon.fromTheme('view-barcode-qr', QIcon.fromTheme('camera-web')).pixmap(QSize(96, 96)))
        lay.addStretch(1); lay.addWidget(big); lay.addStretch(1)

    def _build_confirm(self, w):
        lay = QVBoxLayout(w); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(8)
        self._title(lay, _('Connect to this Wi-Fi?'), 'network-wireless')
        form = QFormLayout(); form.setSpacing(6)
        self.c_name = QLabel(); self.c_name.setStyleSheet('font-weight:700;')
        self.c_kind = QLabel(); self.c_password = QLineEdit(); self.c_password.setReadOnly(True)
        self.c_password.setEchoMode(QLineEdit.Password)
        show = QCheckBox(_('Show the password'))
        show.toggled.connect(lambda on: self.c_password.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password))
        form.addRow(_('Network'), self.c_name); form.addRow(_('Security'), self.c_kind)
        form.addRow(_('Password'), self.c_password); form.addRow('', show)
        lay.addLayout(form)
        self.c_remember = QCheckBox(_('Remember this network (connect by itself next time)'))
        self.c_remember.setChecked(True); lay.addWidget(self.c_remember)
        row = QHBoxLayout(); row.setSpacing(8)
        self.c_connect = QPushButton(QIcon.fromTheme('network-connect', QIcon.fromTheme('network-wireless')), ' ' + _('Connect'))
        self.c_connect.setDefault(True); self.c_connect.clicked.connect(lambda: self.do_connect(self.found, self.c_remember.isChecked()))
        again = QPushButton(_('Scan again')); again.clicked.connect(lambda: self.show_page('scan'))
        row.addWidget(self.c_connect); row.addWidget(again); row.addStretch(1); lay.addLayout(row); lay.addStretch(1)

    def _build_manual(self, w):
        lay = QVBoxLayout(w); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(8)
        self._title(lay, _('Type in the Wi-Fi'), 'input-keyboard')
        form = QFormLayout(); form.setSpacing(6)
        self.m_name = QLineEdit(); self.m_name.setMaxLength(32); self.m_name.setPlaceholderText(_('The name of the network'))
        self.m_kind = QComboBox()
        for key, text in SECURITY:
            self.m_kind.addItem(_(text), key)
        self.m_password = QLineEdit(); self.m_password.setMaxLength(64); self.m_password.setEchoMode(QLineEdit.Password)
        self.m_hidden = QCheckBox(_('The network is hidden'))
        self.m_remember = QCheckBox(_('Remember this network (connect by itself next time)')); self.m_remember.setChecked(True)
        self.m_kind.currentIndexChanged.connect(lambda _i: self.m_password.setEnabled(bool(self.m_kind.currentData())))
        form.addRow(_('Network'), self.m_name); form.addRow(_('Security'), self.m_kind)
        form.addRow(_('Password'), self.m_password); form.addRow('', self.m_hidden); form.addRow('', self.m_remember)
        lay.addLayout(form)
        row = QHBoxLayout(); row.setSpacing(8)
        go = QPushButton(_('Connect')); go.setDefault(True); go.clicked.connect(self.manual_connect)
        code = QPushButton(QIcon.fromTheme('view-barcode-qr', QIcon.fromTheme('insert-image')), ' ' + _('Show as a code'))
        code.clicked.connect(self.manual_code)
        row.addWidget(go); row.addWidget(code); row.addStretch(1); lay.addLayout(row); lay.addStretch(1)

    def _build_share(self, w):
        lay = QVBoxLayout(w); lay.setContentsMargins(0, 0, 0, 0); lay.setSpacing(8)
        self._title(lay, _('Share this Wi-Fi with a phone'), 'network-wireless')
        self.s_hint = QLabel(_('Open the camera of the phone and point it at the code.')); self.s_hint.setWordWrap(True)
        lay.addWidget(self.s_hint)
        self.s_code = QLabel(); self.s_code.setAlignment(Qt.AlignCenter); self.s_code.setMinimumSize(260, 260)
        self.s_code.setStyleSheet('background:#ffffff;border-radius:12px;padding:8px;')
        lay.addWidget(self.s_code, 0, Qt.AlignHCenter)
        self.s_name = QLabel(); self.s_name.setAlignment(Qt.AlignCenter); self.s_name.setStyleSheet('font-weight:700;')
        lay.addWidget(self.s_name)
        row = QHBoxLayout(); row.setSpacing(8)
        self.s_password = QLineEdit(); self.s_password.setMaxLength(64); self.s_password.setEchoMode(QLineEdit.Password)
        self.s_password.setPlaceholderText(_('The password of the network'))
        show = QCheckBox(_('Show'))
        show.toggled.connect(lambda on: self.s_password.setEchoMode(QLineEdit.Normal if on else QLineEdit.Password))
        make = QPushButton(_('Make the code')); make.clicked.connect(self.share_typed)
        row.addWidget(self.s_password, 1); row.addWidget(show); row.addWidget(make); lay.addLayout(row)
        self.share_info = None

    # -------------------------------------------------------- flow
    def show_page(self, key):
        if key != 'scan':
            self.stop_scan()
        self.stack.setCurrentWidget(self.pages[key]); self.status.setText('')
        if key == 'scan':
            self.camera.clear()
            for dev, name in cameras():
                self.camera.addItem(QIcon.fromTheme('camera-web'), f'{name} ({dev})', dev)
            self.camera.setVisible(self.camera.count() > 1)
            QTimer.singleShot(0, self.start_scan)
        elif key == 'share':
            self.load_share()
        elif key == 'manual':
            self.m_name.setFocus()

    def start_scan(self):
        self.stop_scan()
        if not scanner_ready():
            self.status.setText(_('Scanning with the camera needs the package zbar-tools. A picture of the code or '
                                  'typing it in works without it.'))
            self.scan_button.setEnabled(False); return
        if self.camera.count() == 0:
            self.status.setText(_('No camera was found. Choose a picture of the code, or type the network in.'))
            self.scan_button.setEnabled(False); return
        self.scan_button.setEnabled(True)
        self.buffer = b''; self.errors = b''
        self.proc = QProcess(self)
        self.proc.readyReadStandardOutput.connect(self._read)
        self.proc.readyReadStandardError.connect(lambda: setattr(self, 'errors', (self.errors + bytes(self.proc.readAllStandardError()))[-2000:]) if self.proc else None)
        self.proc.finished.connect(self._ended)
        self.proc.start('zbarcam', ['--raw', '-Sdisable', '-Sqrcode.enable', str(self.camera.currentData())])
        self.status.setText(_('Looking for a code…'))

    def stop_scan(self):
        proc, self.proc = self.proc, None
        if proc is not None and proc.state() != QProcess.NotRunning:
            try:
                proc.finished.disconnect()
            except TypeError:
                pass
            proc.terminate()
            if not proc.waitForFinished(1200):
                proc.kill(); proc.waitForFinished(800)

    def _read(self):
        if self.proc is None:
            return
        self.buffer += bytes(self.proc.readAllStandardOutput())
        *lines, self.buffer = self.buffer.split(b'\n')
        for raw in lines:
            text = raw.decode('utf-8', 'replace').strip()
            if not text:
                continue
            info = parse(text)
            if info:
                self.stop_scan(); self.offer(info); return
            self.status.setText(_('This QR code is not for a Wi-Fi network.'))

    def _ended(self, code, _status):
        if self.proc is None:
            return
        self.proc = None
        last = [line for line in self.errors.decode('utf-8', 'replace').splitlines() if line.strip()]
        self.status.setText(_('The camera could not be opened.') + (f' ({last[-1][:120]})' if code and last else ''))

    def offer(self, info):
        self.found = info
        self.stack.setCurrentWidget(self.pages['confirm'])
        self.c_name.setText(info['ssid'] + ('  ' + _('(hidden)') if info.get('hidden') else ''))
        self.c_kind.setText(_(dict(SECURITY).get(info['security'], 'WPA or WPA2 Personal')))
        self.c_password.setText(info['password']); self.c_password.setEnabled(bool(info['password']))
        self.c_connect.setEnabled(True); self.c_connect.setFocus(); self.status.setText('')
        if self.auto_connect:
            if self.wanted and info['ssid'] != self.wanted:
                self.status.setText(_('This code is for {name}, not for {wanted}. Connect to it anyway?')
                                    .replace('{name}', info['ssid']).replace('{wanted}', self.wanted))
            else:
                self.do_connect(info, self.c_remember.isChecked())

    def from_picture(self):
        self.stop_scan()
        if not shutil.which('zbarimg'):
            self.status.setText(_('Reading a picture needs the package zbar-tools.')); return
        path, _f = QFileDialog.getOpenFileName(self, _('A picture of the QR code'), str(Path.home()/'Pictures'),
                                               _('Pictures') + ' (*.png *.jpg *.jpeg *.bmp *.gif *.webp)')
        if not path:
            return
        found = [x for x in (parse(t) for t in decode_picture(path)) if x]
        if found:
            self.offer(found[0])
        else:
            self.status.setText(_('No Wi-Fi code was found in this picture.'))

    def manual_info(self):
        name = self.m_name.text().strip()
        kind = self.m_kind.currentData() or ''
        password = self.m_password.text() if kind else ''
        if not name:
            self.status.setText(_('Type the name of the network.')); return None
        if kind in ('WPA', 'SAE') and not 8 <= len(password) <= 64:
            self.status.setText(_('A WPA password has 8 to 63 characters.')); return None
        if kind == 'WEP' and not password:
            self.status.setText(_('Type the password of the network.')); return None
        return {'ssid': name[:32], 'security': kind, 'password': password, 'hidden': self.m_hidden.isChecked()}

    def manual_connect(self):
        info = self.manual_info()
        if info:
            self.do_connect(info, self.m_remember.isChecked())

    def manual_code(self):
        info = self.manual_info()
        if info:
            self.share_info = info; self.stack.setCurrentWidget(self.pages['share']); self.draw_share(info)

    def do_connect(self, info, remember):
        if not info:
            return
        self.status.setText(_('Connecting…')); self.c_connect.setEnabled(False)
        self.run(lambda: connect(info, remember), self._connected)

    def _connected(self, result):
        self.c_connect.setEnabled(True)
        if isinstance(result, tuple):
            ok, text = result
            self.status.setText(text)
            if ok:
                self.close_button.setText(_('Done')); self.close_button.setDefault(True)
                if self.auto_connect:
                    QTimer.singleShot(2500, self.accept)
        else:
            self.status.setText(_('Could not connect.'))

    def load_share(self):
        self.s_code.clear(); self.s_name.setText(''); self.status.setText(_('Reading the Wi-Fi of this computer…'))
        self.run(current_wifi, self._share_loaded)

    def _share_loaded(self, info):
        if not isinstance(info, dict):
            self.status.setText(_('This computer is not connected to a Wi-Fi network.'))
            self.s_code.setText(_('No Wi-Fi')); return
        if info.get('security') == 'EAP':
            self.status.setText(_('This network asks every person for an own login (WPA Enterprise); it cannot be '
                                  'shared as a code.')); self.s_name.setText(info['ssid']); return
        self.share_info = info
        self.s_password.setText(info.get('password', ''))
        self.draw_share(info)
        if info.get('security') and not info.get('password'):
            self.status.setText(_('The password could not be read. Type it in and press "Make the code".'))

    def share_typed(self):
        info = dict(self.share_info or {})
        if not info.get('ssid'):
            return
        info['password'] = self.s_password.text()
        self.share_info = info; self.draw_share(info)

    def draw_share(self, info):
        self.s_name.setText(info['ssid'])
        pm = qr_pixmap(qr_text(info['ssid'], info.get('password', ''), info.get('security', 'WPA'), info.get('hidden')), 240)
        if pm is None:
            self.s_code.setText(_('The code needs the package qrencode.')); return
        self.s_code.setPixmap(pm); self.status.setText('')
        self.s_password.setText(info.get('password', ''))

    def run(self, work, done):
        job = _Job(work, self); self.jobs.append(job)
        job.done.connect(lambda result, j=job: (self.jobs.remove(j) if j in self.jobs else None, done(result)))
        job.start()

    def done(self, code):
        self.stop_scan()
        for job in list(self.jobs):
            job.wait(200)
        super().done(code)


def open_dialog(parent=None, mode='scan', auto_connect=False, ssid=''):
    """Show the window (not modal; it closes by itself with its parent)."""
    dlg = WifiQrDialog(parent, mode, auto_connect, ssid)
    dlg.setAttribute(Qt.WA_DeleteOnClose, True)
    dlg.show(); dlg.raise_(); dlg.activateWindow()
    return dlg


if __name__ == '__main__':
    import sys
    from PyQt5.QtWidgets import QApplication
    app = QApplication(sys.argv)
    d = WifiQrDialog(None, sys.argv[1] if len(sys.argv) > 1 else 'scan')
    d.show()
    sys.exit(app.exec_())
