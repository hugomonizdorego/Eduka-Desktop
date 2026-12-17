# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Pages of Eduka-Settings that make it the one place for every setting
(1.1.28): Wi-Fi & Network, Bluetooth, Power & Battery, Printers and
Default Programs.

The pages are Qt only and talk to the system services directly:
NetworkManager (nmcli), BlueZ (bluetoothctl), power-profiles-daemon
(powerprofilesctl), UPower and /sys for the battery, the settings file of
LXQt Power Management (lid, idle and low battery actions), CUPS (lpstat,
lpoptions, lp) and xdg-mime. The tools of LXQt and GTK they replace stay
reachable under All Settings -> Advanced tools when they are installed.
Long commands run in QProcess, so the window never freezes.
"""
import ipaddress, os, re, shutil, subprocess
from pathlib import Path

from PyQt5.QtWidgets import (QCheckBox, QComboBox, QDialog, QDialogButtonBox, QFormLayout, QHBoxLayout, QInputDialog,
                             QLabel, QLineEdit, QListWidget, QListWidgetItem, QMessageBox, QProgressBar, QPushButton,
                             QRadioButton, QButtonGroup, QSpinBox, QVBoxLayout)
from PyQt5.QtCore import Qt, QProcess, QProcessEnvironment, QSize, QTimer, QTime, QSettings

from eduka_common import _, get_icon, safe_popen, open_website

UI = None          # eduka_settings_ext.UI (Page, form, hint_label), set by eduka-settings

C_ENV = dict(os.environ, LC_ALL='C.UTF-8')
C_ENV.pop('LANGUAGE', None)


def run_text(cmd, timeout=4):
    """Output of a quick status command in English (None when it fails)."""
    if not shutil.which(cmd[0]):
        return None
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout, env=C_ENV)
        return res.stdout if res.returncode == 0 else None
    except Exception:
        return None


def nm_split(line):
    """Fields of an `nmcli -t` line (escaped colons stay in the value)."""
    return [f.replace('\\:', ':').replace('\\\\', '\\') for f in re.split(r'(?<!\\):', line)]


def signal_icon(signal):
    s = int(signal or 0)
    level = 'excellent' if s >= 75 else 'good' if s >= 50 else 'ok' if s >= 25 else 'weak'
    return get_icon(f'network-wireless-signal-{level}', ['network-wireless', 'network-wireless-symbolic'])


class Job:
    """One command in a QProcess; done(code, output) is called at the end."""
    def __init__(self, owner, cmd, done=None, timeout=60, stdin=None):
        self.proc = QProcess(owner)
        env = QProcessEnvironment.systemEnvironment(); env.insert('LC_ALL', 'C.UTF-8'); env.remove('LANGUAGE')
        self.proc.setProcessEnvironment(env)
        self.proc.setProcessChannelMode(QProcess.MergedChannels)
        self.done = done; self._ended = False; self._stdin = stdin
        self.timer = QTimer(owner); self.timer.setSingleShot(True); self.timer.timeout.connect(self.kill)
        self.proc.finished.connect(lambda code, _st: self.finish(code))
        self.proc.errorOccurred.connect(lambda _e: self.finish(127) if self.proc.state() == QProcess.NotRunning else None)
        self.proc.start(cmd[0], cmd[1:])
        if stdin is not None:
            self.proc.write(stdin.encode('utf-8')); self.proc.closeWriteChannel()
        self.timer.start(int(timeout * 1000))

    def kill(self):
        if self.proc.state() != QProcess.NotRunning:
            self.proc.kill()

    def finish(self, code):
        if self._ended:
            return
        self._ended = True; self.timer.stop()
        out = bytes(self.proc.readAll()).decode('utf-8', 'replace')
        if self.done:
            self.done(code, out)
        self.proc.deleteLater()


def keep(jobs, job):
    """Keep a reference to a running job; forget the finished ones."""
    jobs[:] = [j for j in jobs if not j._ended]
    jobs.append(job)


def last_line(text, fallback):
    lines = [l.strip() for l in (text or '').splitlines() if l.strip()]
    return lines[-1] if lines else fallback


# ---------------------------------------------------------------- default programs
DEFAULT_KINDS = (
    ('browser', 'Web browser', 'web-browser', ('x-scheme-handler/http', 'x-scheme-handler/https', 'text/html')),
    ('email', 'Email', 'internet-mail', ('x-scheme-handler/mailto',)),
    ('files', 'File manager', 'system-file-manager', ('inode/directory',)),
    ('text', 'Text editor', 'accessories-text-editor', ('text/plain',)),
    ('image', 'Image viewer', 'image-x-generic', ('image/png', 'image/jpeg', 'image/gif', 'image/webp', 'image/bmp',
                                                  'image/tiff', 'image/svg+xml')),
    ('video', 'Video player', 'video-x-generic', ('video/mp4', 'video/x-matroska', 'video/webm', 'video/x-msvideo',
                                                  'video/quicktime', 'video/mpeg', 'video/ogg')),
    ('music', 'Music player', 'audio-x-generic', ('audio/mpeg', 'audio/ogg', 'audio/flac', 'audio/x-wav', 'audio/mp4',
                                                  'audio/x-vorbis+ogg', 'audio/aac')),
    ('pdf', 'PDF documents', 'application-pdf', ('application/pdf',)),
    # 1.2.20: Taca (SDE) or another archive manager.
    ('archive', 'Archives', 'package-x-generic', ('application/zip', 'application/x-7z-compressed', 'application/vnd.rar',
                                                  'application/x-tar', 'application/x-compressed-tar', 'application/gzip')),
)


def desktop_entries():
    """{desktop id: (name, icon, mime types, categories)} of the programs."""
    from eduka_common import DESKTOP_DIRS, ui_language
    lang = (ui_language() or 'en').split('_')[0]
    out = {}
    for d in DESKTOP_DIRS:
        try:
            files = sorted(Path(d).glob('*.desktop'))
        except OSError:
            continue
        for f in files:
            if f.name in out:
                continue                       # the first folder wins (XDG order)
            try:
                text = f.read_text(encoding='utf-8', errors='ignore')
            except OSError:
                continue
            body = text.split('[Desktop Entry]', 1)[-1].split('\n[', 1)[0]
            vals = {}
            for line in body.splitlines():
                if '=' in line and not line.lstrip().startswith('#'):
                    k, v = line.split('=', 1); vals.setdefault(k.strip(), v.strip())
            if vals.get('Type', 'Application') != 'Application' or vals.get('NoDisplay', '').lower() == 'true' \
                    or vals.get('Hidden', '').lower() == 'true':
                out[f.name] = None; continue
            name = vals.get(f'Name[{lang}]') or vals.get('Name') or f.stem
            mimes = {m for m in vals.get('MimeType', '').split(';') if m}
            cats = {c for c in vals.get('Categories', '').split(';') if c}
            out[f.name] = (name, vals.get('Icon', ''), mimes, cats)
    return {k: v for k, v in out.items() if v is not None}


def current_default(mime):
    """The desktop id chosen for a MIME type (1.2.8: read from the
    mimeapps.list files first; xdg-mime needs qtxdg-mat on LXQt)."""
    from eduka_common import mime_default_desktop
    entry = mime_default_desktop(mime, any_program=False)
    if entry is not None:
        return entry.name if entry.parent.name == 'applications' else f'{entry.parent.name}-{entry.name}'
    out = run_text(['xdg-mime', 'query', 'default', mime], timeout=4)
    return (out or '').strip()


# ---------------------------------------------------------------- power
# LXQt Power Management (~/.config/lxqt/lxqt-powermanagement.conf, [General]):
# the actions are those of its own settings dialog (LXQt::Power::Action).
POWER_ACTIONS = ((-1, 'Do nothing'), (-2, 'Lock the screen'), (5, 'Turn off the screen'), (4, 'Sleep (suspend)'),
                 (1, 'Hibernate'), (3, 'Shut down'))
POWER_KEY_ACTIONS = ((-1, 'Do nothing'), (6, 'Ask what to do'), (4, 'Sleep (suspend)'), (1, 'Hibernate'), (3, 'Shut down'))
IDLE_MINUTES = (1, 2, 3, 5, 10, 15, 20, 30, 45, 59)
PROFILES = (('power-saver', 'Power saver', 'Longer battery life, a little slower'),
            ('balanced', 'Balanced', 'The usual mode'),
            ('performance', 'Performance', 'Fastest, uses more energy'))


def power_settings():
    cfg = os.environ.get('XDG_CONFIG_HOME') or str(Path.home()/'.config')
    path = Path(cfg)/'lxqt'/'lxqt-powermanagement.conf'
    path.parent.mkdir(parents=True, exist_ok=True)
    return QSettings(str(path), QSettings.IniFormat)


def batteries():
    """Batteries that power the computer (not those of a mouse)."""
    out = []
    for b in sorted(Path('/sys/class/power_supply').glob('*')):
        try:
            if (b/'type').read_text().strip() != 'Battery':
                continue
            if (b/'scope').exists() and (b/'scope').read_text().strip().lower() == 'device':
                continue
            out.append(b)
        except OSError:
            continue
    return out


def battery_info():
    """(percent, status, health percent or None, minutes left or None)."""
    bats = batteries()
    if not bats:
        return None
    b = bats[0]

    def num(name):
        try:
            return int((b/name).read_text().strip())
        except (OSError, ValueError):
            return None
    try:
        status = (b/'status').read_text().strip()
    except OSError:
        status = 'Unknown'
    percent = num('capacity')
    full, design = num('energy_full') or num('charge_full'), num('energy_full_design') or num('charge_full_design')
    health = round(100 * full / design) if full and design else None
    now, rate = num('energy_now') or num('charge_now'), num('power_now') or num('current_now')
    minutes = None
    if now and rate and rate > 0 and status == 'Discharging':
        minutes = int(60 * now / rate)
    elif full and now and rate and rate > 0 and status == 'Charging':
        minutes = int(60 * (full - now) / rate)
    return percent, status, health, minutes


def has_lid():
    return any(Path('/proc/acpi/button/lid').glob('*/state')) if Path('/proc/acpi/button/lid').is_dir() else False


# ---------------------------------------------------------------- printers
def printers():
    """[(name, state text, default?)] from CUPS."""
    out = []
    default = ''
    d = run_text(['lpstat', '-d'], timeout=5) or ''
    m = re.search(r'destination: (\S+)', d)
    if m:
        default = m.group(1)
    user_default = ''
    try:
        for line in (Path.home()/'.cups'/'lpoptions').read_text(encoding='utf-8', errors='ignore').splitlines():
            if line.startswith('Default '):
                user_default = line.split()[1].split('/')[0]
    except OSError:
        pass
    default = user_default or default
    for line in (run_text(['lpstat', '-p'], timeout=5) or '').splitlines():
        m = re.match(r'printer (\S+) (.*)', line)
        if not m:
            continue
        state = m.group(2)
        text = ('printing' if 'printing' in state else 'stopped' if 'disabled' in state else 'ready')
        out.append((m.group(1), text, m.group(1) == default))
    return out


class GatewayPages:
    """Mixin of the Settings window (like eduka_settings_ext.ExtPages)."""

    # ============================================================ network
    def page_network(self):
        p = UI.Page('Wi-Fi & Network', 'Connect to Wi-Fi or a cable network, see the saved networks and switch '
                                       'airplane mode. Eduka-Settings talks to NetworkManager directly.')
        self._net_jobs = []
        if not shutil.which('nmcli'):
            p.v.addWidget(UI.hint_label('NetworkManager (nmcli) is not installed, so networks cannot be shown here.'))
            return p.finish()
        top = QHBoxLayout(); top.setSpacing(12)
        self.net_icon = QLabel(); top.addWidget(self.net_icon)
        col = QVBoxLayout(); col.setSpacing(2)
        self.net_state = QLabel(_('Looking…')); self.net_state.setObjectName('cardTitle'); col.addWidget(self.net_state)
        self.net_addr = QLabel(''); self.net_addr.setObjectName('fieldHint'); col.addWidget(self.net_addr)
        top.addLayout(col, 1)
        self.net_wifi = self._own(QCheckBox(_('Wi-Fi'))); self.net_wifi.clicked.connect(self.net_toggle_wifi); top.addWidget(self.net_wifi)
        self.net_plane = self._own(QCheckBox(_('Airplane mode'))); self.net_plane.clicked.connect(self.net_toggle_plane); top.addWidget(self.net_plane)
        p.v.addLayout(top)
        c = p.new_card(_('Wi-Fi networks'))
        self.net_list = QListWidget(); self.net_list.setObjectName('deviceList'); self.net_list.setMinimumHeight(190)
        self.net_list.setIconSize(QSize(22, 22)); self.net_list.itemDoubleClicked.connect(lambda _i: self.net_connect())
        self.net_list.currentRowChanged.connect(lambda _r: self.net_buttons())
        c.addWidget(self.net_list)
        row = QHBoxLayout(); row.setSpacing(8)
        self.net_scan = QPushButton(get_icon('view-refresh'), ' ' + _('Search again')); self.net_scan.clicked.connect(lambda: self.net_refresh(rescan=True))
        self.net_conn = QPushButton(get_icon('network-connect', ['network-wireless']), ' ' + _('Connect')); self.net_conn.setObjectName('primary')
        self.net_conn.clicked.connect(self.net_connect)
        self.net_disc = QPushButton(get_icon('network-disconnect', ['process-stop']), ' ' + _('Disconnect')); self.net_disc.clicked.connect(self.net_disconnect)
        hidden = QPushButton(get_icon('list-add'), ' ' + _('Hidden network…')); hidden.clicked.connect(self.net_hidden)
        for b in (self.net_scan, hidden): row.addWidget(b)
        row.addStretch(1); row.addWidget(self.net_disc); row.addWidget(self.net_conn)
        c.addLayout(row)
        self.net_note = UI.hint_label(''); c.addWidget(self.net_note)
        # 1.2.1: a repair for the reason no network is listed (switched off, unmanaged, driver).
        self.net_fix = QPushButton(); self.net_fix.hide(); self.net_fix.clicked.connect(self.net_fix_problem)
        r3 = QHBoxLayout(); r3.addWidget(self.net_fix); r3.addStretch(1); c.addLayout(r3)
        self._net_problem = ('', '')
        s = p.new_card(_('Saved networks'))
        self.net_saved = QListWidget(); self.net_saved.setObjectName('deviceList'); self.net_saved.setMinimumHeight(140)
        self.net_saved.setIconSize(QSize(20, 20)); self.net_saved.currentRowChanged.connect(lambda _r: self.net_buttons())
        s.addWidget(self.net_saved)
        row = QHBoxLayout(); row.setSpacing(8)
        self.net_auto = self._own(QCheckBox(_('Connect automatically'))); self.net_auto.clicked.connect(self.net_set_auto)
        self.net_addr_btn = QPushButton(get_icon('preferences-system-network'), ' ' + _('Address…')); self.net_addr_btn.clicked.connect(self.net_address)
        self.net_forget = QPushButton(get_icon('edit-delete', ['list-remove']), ' ' + _('Forget')); self.net_forget.clicked.connect(self.net_forget_saved)
        row.addWidget(self.net_auto); row.addStretch(1); row.addWidget(self.net_addr_btn); row.addWidget(self.net_forget)
        s.addLayout(row)
        if shutil.which('nm-connection-editor'):
            adv = QPushButton(get_icon('preferences-system-network'), ' ' + _('More options (VPN, proxy)…'))
            adv.clicked.connect(lambda: safe_popen(['nm-connection-editor']))
            r2 = QHBoxLayout(); r2.addWidget(adv); r2.addStretch(1); s.addLayout(r2)
        s.addWidget(UI.hint_label('Changing a saved network may ask for an administrator password.'))
        self._net = {'wifi': [], 'saved': [], 'busy': False}
        QTimer.singleShot(50, self.net_refresh)
        self.net_timer = QTimer(self); self.net_timer.setInterval(15000); self.net_timer.timeout.connect(self.net_refresh_if_shown)
        self.net_timer.start()
        return p.finish()

    # ============================================================ 1.2.7: connection
    def page_connection(self):
        """The connection right now (signal, speed, internet) and Wi-Fi with
        a QR code (eduka_wifi_qr, after wifi-qr by Kokoye)."""
        import eduka_network as en
        p = UI.Page('Connection', 'How good the connection is right now, and Wi-Fi with a QR code: scan the code '
                                  'of a router or a phone, or show the code of this Wi-Fi to a phone.')
        c = p.v                                    # the first card of the page
        head = QLabel(_('Right now')); head.setObjectName('cardTitle'); c.addWidget(head)
        top = QHBoxLayout(); top.setSpacing(12)
        self.cn_icon = QLabel(); top.addWidget(self.cn_icon)
        col = QVBoxLayout(); col.setSpacing(2)
        self.cn_state = QLabel(_('Looking…')); self.cn_state.setObjectName('cardTitle'); col.addWidget(self.cn_state)
        self.cn_where = QLabel(''); self.cn_where.setObjectName('fieldHint'); col.addWidget(self.cn_where)
        top.addLayout(col, 1); c.addLayout(top)
        form = QFormLayout(); form.setSpacing(6)
        self.cn_signal = QLabel('—'); self.cn_bar = QProgressBar(); self.cn_bar.setRange(0, 4); self.cn_bar.setTextVisible(False)
        self.cn_bar.setMaximumWidth(220); self.cn_bar.setMaximumHeight(10)
        sig = QHBoxLayout(); sig.setSpacing(10); sig.addWidget(self.cn_signal); sig.addWidget(self.cn_bar); sig.addStretch(1)
        self.cn_down = QLabel('—'); self.cn_up = QLabel('—')
        form.addRow(_('Signal'), sig); form.addRow(_('Download'), self.cn_down); form.addRow(_('Upload'), self.cn_up)
        c.addLayout(form)
        c.addWidget(UI.hint_label('The signal is shown in dBm: −50 is very good, −70 is fair, below −80 the '
                                  'connection gets slow. The speed is what this computer uses right now.'))
        q = p.new_card(_('Wi-Fi with a QR code'))
        row = QHBoxLayout(); row.setSpacing(8)
        for text, icon, mode in ((_('Scan a code'), 'camera-web', 'scan'), (_('Type it in…'), 'input-keyboard', 'manual'),
                                 (_('Show the code of this Wi-Fi'), 'view-barcode-qr', 'share')):
            b = QPushButton(get_icon(icon, ['network-wireless']), ' ' + text)
            b.clicked.connect(lambda _c=False, m=mode: self.cn_qr(m)); row.addWidget(b)
        row.addStretch(1); q.addLayout(row)
        import eduka_wifi_qr as wq
        q.addWidget(UI.hint_label(
            'Scanning uses the camera; the code is read by itself and you choose whether the network is remembered. '
            'A picture of a code works too. The idea comes from wifi-qr by Kokoye (GPL-3.0).'
            + ('' if wq.scanner_ready() else ' ' + 'Scanning with the camera needs the package zbar-tools.')))
        e = p.new_card(_('Eduka-Panel and Eduka-Norra'))
        e.addWidget(UI.hint_label('While Eduka-Norra is on, Wi-Fi and Bluetooth are in its Wi-Fi & Bluetooth tab and '
                                  'Eduka-Panel leaves out their icons. The settings of Eduka-Norra can keep them in '
                                  'the panel too.'))
        go = QPushButton(get_icon('eduka-norra', ['preferences-desktop']), ' ' + _('Eduka-Norra settings'))
        go.clicked.connect(lambda: self.open_page('notch'))
        r2 = QHBoxLayout(); r2.addWidget(go); r2.addStretch(1); e.addLayout(r2)
        self.cn_meter = en.Meter(); self.cn_jobs = []; self.cn_asked = 0.0
        self.cn_timer = QTimer(self); self.cn_timer.setInterval(1000); self.cn_timer.timeout.connect(self.cn_tick)
        self.cn_timer.start(); QTimer.singleShot(0, self.cn_tick)
        return p.finish()

    def cn_qr(self, mode):
        import eduka_wifi_qr as wq
        # 1.2.10: the camera runs in a program of its own (never Eduka-Settings).
        proc = wq.launch(mode, parent=self)
        if proc:
            proc.finished.connect(lambda *_a: QTimer.singleShot(500, self.cn_tick))
        else:
            dlg = wq.open_dialog(self, mode)
            dlg.finished.connect(lambda _r: QTimer.singleShot(500, self.cn_tick))

    def cn_tick(self):
        import time
        import eduka_network as en
        if not self.isVisible() or self.current_page_key() != 'connection':
            return
        info = self.cn_meter.read(ask=False)
        if time.monotonic() - self.cn_asked > 15 and shutil.which('nmcli'):
            self.cn_asked = time.monotonic()

            def answer(code, out):
                f = nm_split((out or '').splitlines()[0]) if code == 0 and out else []
                conn, state = (f + ['', ''])[:2]
                value = {'full': 'connected', 'limited': 'limited', 'portal': 'limited', 'none': 'offline'}.get(conn, '')
                if not value and state:
                    value = 'limited' if ('local' in state or 'site' in state) else \
                        'connected' if state.startswith('connected') else 'offline'
                self.cn_meter.state = (value, time.monotonic())
            keep(self.cn_jobs, Job(self, ['nmcli', '-t', '-f', 'CONNECTIVITY,STATE', 'general'], answer, timeout=8))
        status = info['status']
        words = {'connected': _('Connected to the internet'), 'limited': _('Connected, but without the internet'),
                 'offline': _('Offline')}
        self.cn_state.setText(words.get(status, words['offline']))
        icon = {'connected': 'network-wireless' if info['wifi'] else 'network-wired',
                'limited': 'network-wireless-acquiring' if info['wifi'] else 'network-wired-acquiring'}.get(status, 'network-offline')
        self.cn_icon.setPixmap(get_icon(icon, ['network-wireless', 'network-workgroup']).pixmap(36, 36))
        if info['iface']:
            kind = _('Wi-Fi') if info['wifi'] else _('Cable')
            name = (getattr(self, '_cn_ssid', ('', ''))[1] if getattr(self, '_cn_ssid', ('', ''))[0] == info['iface'] else '')
            self.cn_where.setText(f"{kind}{(': ' + name) if name else ''}  ·  {info['iface']}")
            if info['wifi'] and not name:
                out = run_text(['iw', 'dev', info['iface'], 'link'], timeout=2) or ''
                m = re.search(r'^\s*SSID:\s*(.+)$', out, re.M)
                self._cn_ssid = (info['iface'], m.group(1).strip() if m else '')
        else:
            self.cn_where.setText(_('No network connection'))
        if info['dbm'] is not None:
            self.cn_signal.setText(f"{info['dbm']} dBm  ·  " + _('{n} of 4 bars').replace('{n}', str(info['bars'])))
            self.cn_bar.setValue(info['bars']); self.cn_bar.setVisible(True)
        else:
            self.cn_signal.setText(_('Cable') if info['iface'] and not info['wifi'] else '—'); self.cn_bar.setVisible(False)
        self.cn_down.setText(en.speed_text(info['down']) if info['iface'] else '—')
        self.cn_up.setText(en.speed_text(info['up']) if info['iface'] else '—')

    def net_refresh_if_shown(self):
        if self.isVisible() and self.current_page_key() == 'network' and not self._net.get('busy'):
            self.net_refresh()

    def net_refresh(self, rescan=False):
        if self._net.get('busy'):
            return
        self._net['busy'] = True
        if rescan:
            self.net_note.setText(_('Searching for networks…'))
        cmds = [['nmcli', '-t', '-f', 'TYPE,STATE,CONNECTION,DEVICE', 'device'],
                ['nmcli', '-t', '-f', 'IN-USE,SSID,SIGNAL,SECURITY', 'device', 'wifi', 'list', '--rescan', 'yes' if rescan else 'auto'],
                ['nmcli', '-t', '-f', 'NAME,TYPE,AUTOCONNECT,DEVICE', 'connection', 'show'],
                ['nmcli', '-t', 'radio', 'wifi'], ['nmcli', '-t', 'radio', 'all']]
        results = []

        def step(code=None, out=None):
            if code is not None:
                results.append(out if code == 0 else '')
            if len(results) == len(cmds):
                self._net['busy'] = False; self.net_show(results); return
            keep(self._net_jobs, Job(self, cmds[len(results)], step, timeout=25))
        step()

    def net_show(self, results):
        devices, wifi, saved, radio_wifi, radio_all = results
        running = bool(devices.strip() or radio_all.strip())
        for w in (self.net_wifi, self.net_plane, self.net_scan):
            w.setEnabled(running)
        if not running:
            self.net_state.setText(_('NetworkManager is not running'))
            self.net_addr.setText(_('Networks cannot be shown or changed until it runs again.'))
            self.net_icon.setPixmap(get_icon('network-offline', ['network-wireless-offline', 'network-disconnect']).pixmap(36, 36))
            self.net_list.clear(); self.net_saved.clear(); self._net['wifi'] = []; self._net['saved'] = []
            self.net_buttons(); return
        active = None; ip_dev = ''
        for line in devices.splitlines():
            f = nm_split(line)
            if len(f) >= 4 and f[1] == 'connected' and f[0] in ('wifi', 'ethernet'):
                if active is None or f[0] == 'ethernet':
                    active = (f[0], f[2]); ip_dev = f[3]
        if active:
            kind = _('Wi-Fi') if active[0] == 'wifi' else _('Cable')
            self.net_state.setText(_('Connected to {n}').replace('{n}', active[1]) + f'  ·  {kind}')
            self.net_icon.setPixmap(get_icon('network-wireless' if active[0] == 'wifi' else 'network-wired', 'network-workgroup').pixmap(36, 36))
            addr = run_text(['nmcli', '-g', 'IP4.ADDRESS', 'device', 'show', ip_dev], timeout=3) or ''
            self.net_addr.setText(_('Address:') + ' ' + (addr.strip().split('|')[0].strip() or '—'))
        else:
            self.net_state.setText(_('Not connected'))
            self.net_icon.setPixmap(get_icon('network-offline', ['network-wireless-offline', 'network-disconnect']).pixmap(36, 36))
            self.net_addr.setText('')
        self.net_wifi.setChecked(radio_wifi.strip() == 'enabled')
        self.net_plane.setChecked('enabled' not in radio_all)
        nets = {}
        for line in wifi.splitlines():
            f = nm_split(line)
            if len(f) < 4 or not f[1]:
                continue
            ssid = f[1]; sig = int(f[2] or 0) if f[2].isdigit() else 0
            if ssid not in nets or sig > nets[ssid]['signal'] or f[0] == '*':
                secure = bool(f[3] and f[3] != '--')
                nets[ssid] = {'ssid': ssid, 'signal': sig, 'secure': secure, 'active': f[0] == '*',
                              'security': f[3] if secure else ''}
        self._net['wifi'] = sorted(nets.values(), key=lambda n: (not n['active'], -n['signal'], n['ssid'].casefold()))
        cur = self.net_list.currentItem().data(Qt.UserRole) if self.net_list.currentItem() else None
        self.net_list.clear()
        for n in self._net['wifi']:
            text = n['ssid'] + ('  🔒' if n['secure'] else '') + (('  ·  ' + _('connected')) if n['active'] else '')
            it = QListWidgetItem(signal_icon(n['signal']), text); it.setData(Qt.UserRole, n['ssid'])
            it.setToolTip(f"{n['signal']} %"); self.net_list.addItem(it)
            if n['ssid'] == cur:
                self.net_list.setCurrentItem(it)
        self.net_fix.hide()
        if not self._net['wifi']:
            it = QListWidgetItem(_('No Wi-Fi networks found.') if self.net_wifi.isChecked() else _('Wi-Fi is off.'))
            it.setFlags(Qt.NoItemFlags); self.net_list.addItem(it)
            if self.net_wifi.isChecked():
                self.net_why(it)
        self._net['saved'] = []
        cur = self.net_saved.currentItem().data(Qt.UserRole) if self.net_saved.currentItem() else None
        self.net_saved.clear()
        for line in saved.splitlines():
            f = nm_split(line)
            if len(f) < 4 or f[1] not in ('802-11-wireless', '802-3-ethernet', 'wifi', 'ethernet'):
                continue
            self._net['saved'].append({'name': f[0], 'type': f[1], 'auto': f[2] == 'yes', 'device': f[3]})
            icon = get_icon('network-wireless' if 'wireless' in f[1] or f[1] == 'wifi' else 'network-wired', 'network-workgroup')
            it = QListWidgetItem(icon, f[0] + (('  ·  ' + _('in use')) if f[3] else '')); it.setData(Qt.UserRole, f[0])
            self.net_saved.addItem(it)
            if f[0] == cur:
                self.net_saved.setCurrentItem(it)
        if not self.net_note.text().startswith('✓'):
            self.net_note.setText('')
        self.net_buttons()

    def net_selected(self):
        it = self.net_list.currentItem()
        ssid = it.data(Qt.UserRole) if it else None
        return next((n for n in self._net.get('wifi', []) if n['ssid'] == ssid), None)

    def net_saved_selected(self):
        it = self.net_saved.currentItem()
        name = it.data(Qt.UserRole) if it else None
        return next((s for s in self._net.get('saved', []) if s['name'] == name), None)

    def net_buttons(self):
        n = self.net_selected()
        self.net_conn.setEnabled(bool(n) and not n['active'])
        self.net_disc.setEnabled(bool(n) and n['active'])
        s = self.net_saved_selected()
        for w in (self.net_auto, self.net_addr_btn, self.net_forget):
            w.setEnabled(bool(s))
        if s:
            self.net_auto.setChecked(s['auto'])

    def net_run(self, cmd, success, stdin=None):
        self.net_note.setText(_('Working…'))

        def done(code, out):
            if code == 0:
                self.net_note.setText('✓ ' + success); self.show_status(success)
            else:
                msg = last_line(out, _('unknown error'))
                if 'Secrets were required' in out or 'password' in out.lower():
                    msg = _('Wrong password, try again.')
                self.net_note.setText(_('Could not do this: {m}').replace('{m}', msg))
                self.show_status(_('Could not do this: {m}').replace('{m}', msg), error=True)
            QTimer.singleShot(400, self.net_refresh)
        keep(self._net_jobs, Job(self, cmd, done, timeout=60, stdin=stdin))

    def net_why(self, item):
        """Why no Wi-Fi network is listed (eduka_network.problem(), 1.2.1)."""
        import eduka_network
        from eduka_settings_ext import run_in_background

        def done(res, _err):
            key, detail = res if isinstance(res, tuple) else ('', '')
            self._net_problem = (key, detail)
            if not key:
                return
            try:
                item.setText(_(eduka_network.PROBLEMS.get(key, 'No Wi-Fi networks found.')).replace('{d}', detail or '?'))
            except RuntimeError:
                return           # the list was filled again meanwhile
            label = eduka_network.FIXES.get(key)
            if label:
                self.net_fix.setText(_(label)); self.net_fix.show()
        run_in_background(self, eduka_network.problem, done)

    def net_fix_problem(self):
        key, detail = self._net_problem
        if key in ('no-driver', 'no-firmware'):
            self.open_page('maintenance'); return
        import eduka_network
        from eduka_settings_ext import run_in_background
        self.net_fix.setEnabled(False); self.net_note.setText(_('Working…'))

        def done(_res, _err):
            self.net_fix.setEnabled(True); self.net_note.setText('')
            QTimer.singleShot(1500, lambda: self.net_refresh(rescan=True))
        run_in_background(self, lambda: eduka_network.fix(key, detail), done)

    def net_join(self, ssid, password='', security='', hidden=False):
        """Connect through eduka_network (1.2.1): it works around the usual
        NetworkManager failures, and a wrong password leaves nothing behind,
        so the password is asked again."""
        import eduka_network
        from eduka_settings_ext import run_in_background
        self.net_note.setText(_('Connecting…'))

        def done(res, err):
            ok, kind, msg = res if isinstance(res, tuple) else (False, 'other', str(err or ''))
            if ok:
                text = _('Connected to {n}').replace('{n}', ssid)
                self.net_note.setText('✓ ' + text); self.show_status(text)
            else:
                why = _(eduka_network.ERRORS[kind]) if kind in eduka_network.ERRORS else (msg or _('unknown error'))
                text = _('Could not do this: {m}').replace('{m}', why)
                self.net_note.setText(text); self.show_status(text, error=True)
                if kind == 'password' and not hidden:
                    QTimer.singleShot(150, lambda: self.net_ask_password(ssid, security))
            QTimer.singleShot(400, self.net_refresh)
        run_in_background(self, lambda: eduka_network.connect(ssid, password, security, hidden=hidden), done)

    def net_ask_password(self, ssid, security=''):
        pw, ok = QInputDialog.getText(self, _('Wi-Fi password'), _('Password for {n}').replace('{n}', ssid), QLineEdit.Password)
        if ok and pw:
            self.net_join(ssid, pw, security)

    def net_connect(self):
        n = self.net_selected()
        if not n:
            return
        known = {s['name'] for s in self._net.get('saved', [])}
        if n['ssid'] in known or not n['secure']:
            return self.net_join(n['ssid'], '', n.get('security', ''))
        self.net_ask_password(n['ssid'], n.get('security', ''))

    def net_disconnect(self):
        n = self.net_selected()
        if n and n['active']:
            self.net_run(['nmcli', 'connection', 'down', 'id', n['ssid']], _('Disconnected from {n}.').replace('{n}', n['ssid']))

    def net_hidden(self):
        dlg = QDialog(self); dlg.setWindowTitle(_('Hidden network'))
        f = QFormLayout(dlg)
        ssid = QLineEdit(); pw = QLineEdit(); pw.setEchoMode(QLineEdit.Password)
        f.addRow(_('Network name (SSID)'), ssid); f.addRow(_('Password'), pw)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel); bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        f.addRow(bb)
        if dlg.exec_() != QDialog.Accepted or not ssid.text().strip():
            return
        name = ssid.text().strip()[:32]
        self.net_join(name, pw.text(), '', hidden=True)

    def net_toggle_wifi(self, on):
        self.net_run(['nmcli', 'radio', 'wifi', 'on' if on else 'off'], _('Wi-Fi on.') if on else _('Wi-Fi off.'))

    def net_toggle_plane(self, on):
        self.net_run(['nmcli', 'radio', 'all', 'off' if on else 'on'], _('Airplane mode on.') if on else _('Airplane mode off.'))
        if on and shutil.which('bluetoothctl'):
            safe_popen(['bluetoothctl', 'power', 'off'])

    def net_set_auto(self, on):
        s = self.net_saved_selected()
        if s:
            self.net_run(['nmcli', 'connection', 'modify', 'id', s['name'], 'connection.autoconnect', 'yes' if on else 'no'],
                         _('Saved.'))

    def net_forget_saved(self):
        s = self.net_saved_selected()
        if not s:
            return
        if QMessageBox.question(self, _('Forget'), _('Forget the network {n}? Its password is deleted too.').replace('{n}', s['name']),
                                QMessageBox.Yes | QMessageBox.No, QMessageBox.No) != QMessageBox.Yes:
            return
        self.net_run(['nmcli', 'connection', 'delete', 'id', s['name']], _('{n} was forgotten.').replace('{n}', s['name']))

    def net_address(self):
        """Automatic (DHCP) or a fixed IPv4 address for a saved network."""
        s = self.net_saved_selected()
        if not s:
            return
        info = run_text(['nmcli', '-g', 'ipv4.method,ipv4.addresses,ipv4.gateway,ipv4.dns', 'connection', 'show', 'id', s['name']]) or ''
        vals = (info.splitlines() + ['', '', '', ''])[:4]
        dlg = QDialog(self); dlg.setWindowTitle(_('Address of {n}').replace('{n}', s['name']))
        f = QFormLayout(dlg)
        auto = QRadioButton(_('Automatic (DHCP)')); manual = QRadioButton(_('Fixed address'))
        grp = QButtonGroup(dlg); grp.addButton(auto); grp.addButton(manual)
        (manual if vals[0].strip() == 'manual' else auto).setChecked(True)
        addr = QLineEdit(vals[1].split(',')[0].strip()); addr.setPlaceholderText('192.168.1.50/24')
        gw = QLineEdit(vals[2].strip()); gw.setPlaceholderText('192.168.1.1')
        dns = QLineEdit(vals[3].strip().replace(',', ' ')); dns.setPlaceholderText('1.1.1.1 8.8.8.8')
        f.addRow(auto); f.addRow(manual); f.addRow(_('Address/prefix'), addr); f.addRow(_('Gateway'), gw); f.addRow(_('DNS servers'), dns)
        for w in (addr, gw, dns):
            w.setEnabled(manual.isChecked()); manual.toggled.connect(w.setEnabled)
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel); bb.accepted.connect(dlg.accept); bb.rejected.connect(dlg.reject)
        f.addRow(bb)
        if dlg.exec_() != QDialog.Accepted:
            return
        if auto.isChecked():
            cmd = ['nmcli', 'connection', 'modify', 'id', s['name'], 'ipv4.method', 'auto', 'ipv4.addresses', '',
                   'ipv4.gateway', '', 'ipv4.dns', '']
        else:
            try:
                iface = ipaddress.ip_interface(addr.text().strip())
                if iface.version != 4 or iface.network.prefixlen in (0, 32):
                    raise ValueError
                gateway = str(ipaddress.ip_address(gw.text().strip())) if gw.text().strip() else ''
                servers = [str(ipaddress.ip_address(x)) for x in re.split(r'[\s,]+', dns.text().strip()) if x]
            except ValueError:
                QMessageBox.warning(self, _('Address'), _('Please write the address like 192.168.1.50/24 and the others like 192.168.1.1.'))
                return
            cmd = ['nmcli', 'connection', 'modify', 'id', s['name'], 'ipv4.method', 'manual', 'ipv4.addresses', str(iface),
                   'ipv4.gateway', gateway, 'ipv4.dns', ' '.join(servers)]
        self.net_run(cmd, _('Saved. It is used the next time {n} connects.').replace('{n}', s['name']))

    # ============================================================ bluetooth
    def page_bluetooth(self):
        p = UI.Page('Bluetooth', 'Pair and connect headphones, speakers, mice, keyboards and phones.')
        self._bt_jobs = []; self._bt = {'busy': False, 'devices': []}
        if not shutil.which('bluetoothctl'):
            p.v.addWidget(UI.hint_label('BlueZ (bluetoothctl) is not installed, so Bluetooth cannot be used here.'))
            return p.finish()
        top = QHBoxLayout(); top.setSpacing(12)
        self.bt_icon = QLabel(); self.bt_icon.setPixmap(get_icon('preferences-system-bluetooth', ['bluetooth']).pixmap(36, 36)); top.addWidget(self.bt_icon)
        self.bt_state = QLabel(_('Looking…')); self.bt_state.setObjectName('cardTitle'); top.addWidget(self.bt_state, 1)
        self.bt_power = self._own(QCheckBox(_('Bluetooth on'))); self.bt_power.clicked.connect(self.bt_toggle); top.addWidget(self.bt_power)
        p.v.addLayout(top)
        c = p.new_card(_('Devices'))
        self.bt_list = QListWidget(); self.bt_list.setObjectName('deviceList'); self.bt_list.setMinimumHeight(220)
        self.bt_list.setIconSize(QSize(24, 24)); self.bt_list.currentRowChanged.connect(lambda _r: self.bt_buttons())
        self.bt_list.itemDoubleClicked.connect(lambda _i: self.bt_connect())
        c.addWidget(self.bt_list)
        row = QHBoxLayout(); row.setSpacing(8)
        self.bt_scan = QPushButton(get_icon('edit-find', ['view-refresh']), ' ' + _('Search for devices')); self.bt_scan.clicked.connect(lambda: self.bt_refresh(scan=True))
        self.bt_conn = QPushButton(get_icon('network-connect', ['bluetooth']), ' ' + _('Connect')); self.bt_conn.setObjectName('primary'); self.bt_conn.clicked.connect(self.bt_connect)
        self.bt_disc = QPushButton(get_icon('network-disconnect', ['process-stop']), ' ' + _('Disconnect')); self.bt_disc.clicked.connect(self.bt_disconnect)
        self.bt_remove = QPushButton(get_icon('edit-delete', ['list-remove']), ' ' + _('Remove')); self.bt_remove.clicked.connect(self.bt_forget)
        row.addWidget(self.bt_scan); row.addStretch(1); row.addWidget(self.bt_remove); row.addWidget(self.bt_disc); row.addWidget(self.bt_conn)
        c.addLayout(row)
        self.bt_note = UI.hint_label(''); c.addWidget(self.bt_note)
        c.addWidget(UI.hint_label('Put the device in pairing mode (see its manual), press Search for devices, choose it and press Connect.'))
        if shutil.which('blueman-manager'):
            adv = QPushButton(get_icon('preferences-system-bluetooth', ['bluetooth']), ' ' + _('Devices that show a code…'))
            adv.clicked.connect(lambda: safe_popen(['blueman-manager']))
            r2 = QHBoxLayout(); r2.addWidget(adv); r2.addStretch(1); c.addLayout(r2)
        QTimer.singleShot(60, self.bt_refresh)
        return p.finish()

    def bt_refresh(self, scan=False):
        if self._bt.get('busy'):
            return
        self._bt['busy'] = True
        self.bt_scan.setEnabled(False)
        self._bt['scanning'] = bool(scan)
        if scan:
            self.bt_note.setText(_('Searching for devices (10 seconds)…'))

        def after_scan(_code=None, _out=None):
            keep(self._bt_jobs, Job(self, ['bluetoothctl', 'show'], got_show, timeout=8))

        def got_show(code, out):
            self._bt['show'] = out if code == 0 else ''
            keep(self._bt_jobs, Job(self, ['bluetoothctl', 'devices'], got_devices, timeout=8))

        def got_devices(code, out):
            devices = []
            for line in (out if code == 0 else '').splitlines():
                m = re.match(r'\s*Device ([0-9A-F:]{17}) (.*)', line)
                if m:
                    devices.append({'mac': m.group(1), 'name': m.group(2).strip(), 'paired': False, 'connected': False, 'icon': 'bluetooth'})
            devices = devices[:24]
            pending = list(devices)

            def info(_c=None, _o=None, d=None):
                if d is not None and _c == 0:
                    d['paired'] = 'Paired: yes' in _o; d['connected'] = 'Connected: yes' in _o
                    m = re.search(r'Icon: (\S+)', _o)
                    if m: d['icon'] = m.group(1)
                    m = re.search(r'Alias: (.+)', _o)
                    if m: d['name'] = m.group(1).strip()
                if not pending:
                    return self.bt_show(devices)
                nxt = pending.pop(0)
                keep(self._bt_jobs, Job(self, ['bluetoothctl', 'info', nxt['mac']], lambda c, o, d=nxt: info(c, o, d), timeout=6))
            info()
        if scan:
            if shutil.which('rfkill'):
                safe_popen(['rfkill', 'unblock', 'bluetooth'])
            keep(self._bt_jobs, Job(self, ['bluetoothctl', '--timeout', '10', 'scan', 'on'], after_scan, timeout=16))
        else:
            after_scan()

    def bt_show(self, devices):
        self._bt['busy'] = False; self.bt_scan.setEnabled(True)
        show = self._bt.get('show', '')
        if not show.strip():
            self.bt_state.setText(_('No Bluetooth adapter found (or the Bluetooth service is not running).'))
            self.bt_power.setEnabled(False)
        else:
            on = 'Powered: yes' in show
            self.bt_power.setEnabled(True); self.bt_power.setChecked(on)
            self.bt_state.setText(_('Bluetooth is on') if on else _('Bluetooth is off'))
        self._bt['devices'] = sorted(devices, key=lambda d: (not d['connected'], not d['paired'], d['name'].casefold()))
        cur = self.bt_list.currentItem().data(Qt.UserRole) if self.bt_list.currentItem() else None
        self.bt_list.clear()
        for d in self._bt['devices']:
            state = _('connected') if d['connected'] else _('paired') if d['paired'] else _('found')
            it = QListWidgetItem(get_icon(d['icon'], ['bluetooth', 'preferences-system-bluetooth']), f"{d['name']}  ·  {state}")
            it.setData(Qt.UserRole, d['mac']); self.bt_list.addItem(it)
            if d['mac'] == cur:
                self.bt_list.setCurrentItem(it)
        if not devices:
            it = QListWidgetItem(_('No devices yet. Press Search for devices.')); it.setFlags(Qt.NoItemFlags); self.bt_list.addItem(it)
        if self._bt.pop('scanning', False):
            self.bt_note.setText('')
        self.bt_buttons()

    def bt_selected(self):
        it = self.bt_list.currentItem()
        mac = it.data(Qt.UserRole) if it else None
        return next((d for d in self._bt.get('devices', []) if d['mac'] == mac), None)

    def bt_buttons(self):
        d = self.bt_selected()
        self.bt_conn.setEnabled(bool(d) and not d['connected'])
        self.bt_disc.setEnabled(bool(d) and d['connected'])
        self.bt_remove.setEnabled(bool(d) and (d['paired'] or d['connected']))

    def bt_steps(self, steps, success):
        steps = list(steps)
        self.bt_note.setText(_('Working…'))

        def nxt(code=None, out=''):
            if code is not None:
                bad = code != 0 or re.search(r'Failed|not available|Error', out or '')
                if bad and last_step[0][0] != 'trust':
                    self.bt_note.setText(_('Could not do this: {m}').replace('{m}', last_line(out, _('unknown error'))) +
                                         ('\n' + _('Devices that show a code need the Bluetooth Manager.') if last_step[0][0] == 'pair' else ''))
                    QTimer.singleShot(500, self.bt_refresh); return
            if not steps:
                self.bt_note.setText('✓ ' + success); self.show_status(success)
                QTimer.singleShot(600, self.bt_refresh); return
            args = steps.pop(0); last_step[0] = args
            cmd = ['bluetoothctl', '--agent', 'NoInputNoOutput', '--timeout', '20'] + args if args[0] == 'pair' else ['bluetoothctl'] + args
            keep(self._bt_jobs, Job(self, cmd, nxt, timeout=40))
        last_step = [['']]
        nxt()

    def bt_connect(self):
        d = self.bt_selected()
        if not d:
            return
        steps = [] if d['paired'] else [['pair', d['mac']], ['trust', d['mac']]]
        self.bt_steps(steps + [['connect', d['mac']]], _('Connected to {n}').replace('{n}', d['name']))

    def bt_disconnect(self):
        d = self.bt_selected()
        if d:
            self.bt_steps([['disconnect', d['mac']]], _('Disconnected from {n}.').replace('{n}', d['name']))

    def bt_forget(self):
        d = self.bt_selected()
        if d and QMessageBox.question(self, _('Remove'), _('Remove {n}? Pair it again to use it.').replace('{n}', d['name']),
                                      QMessageBox.Yes | QMessageBox.No, QMessageBox.No) == QMessageBox.Yes:
            self.bt_steps([['remove', d['mac']]], _('{n} was removed.').replace('{n}', d['name']))

    def bt_toggle(self, on):
        if on and shutil.which('rfkill'):
            safe_popen(['rfkill', 'unblock', 'bluetooth'])
        QTimer.singleShot(300 if on else 0, lambda: self.bt_steps([['power', 'on' if on else 'off']],
                                                                   _('Bluetooth on.') if on else _('Bluetooth off.')))

    # ============================================================ power
    def page_power(self):
        p = UI.Page('Power & Battery', 'The battery, the power mode, and what happens when the computer is not used, '
                                       'the lid is closed or the battery is almost empty.')
        info = battery_info()
        if info:
            percent, status, health, minutes = info
            row = QHBoxLayout(); row.setSpacing(12)
            ic = QLabel(); ic.setPixmap(get_icon('battery-good-charging' if status == 'Charging' else 'battery-good', ['battery']).pixmap(36, 36))
            row.addWidget(ic)
            col = QVBoxLayout(); col.setSpacing(4)
            words = {'Charging': _('charging'), 'Discharging': _('on battery'), 'Full': _('full'), 'Not charging': _('plugged in'), 'Unknown': _('unknown')}
            t = QLabel(f"{percent if percent is not None else '?'} %  ·  {words.get(status, status)}"); t.setObjectName('cardTitle'); col.addWidget(t)
            bar = QProgressBar(); bar.setRange(0, 100); bar.setValue(int(percent or 0)); bar.setTextVisible(False); bar.setFixedHeight(10); col.addWidget(bar)
            extra = []
            if minutes:
                extra.append((_('{h} h {m} min left') if status == 'Discharging' else _('full in {h} h {m} min'))
                             .replace('{h}', str(minutes // 60)).replace('{m}', str(minutes % 60)))
            if health:
                extra.append(_('Battery health: {p} %').replace('{p}', str(min(100, health))))
            if extra:
                col.addWidget(UI.hint_label('  ·  '.join(extra)))
            row.addLayout(col, 1); p.v.addLayout(row)
        else:
            p.v.addWidget(UI.hint_label('This computer has no battery: it always runs on mains power.'))
        # Power mode (power-profiles-daemon)
        self.pw_profile_buttons = {}
        if shutil.which('powerprofilesctl'):
            c = p.new_card(_('Power mode'))
            listed = run_text(['powerprofilesctl', 'list'], timeout=4) or ''
            current = (run_text(['powerprofilesctl', 'get'], timeout=4) or '').strip()
            grp = QButtonGroup(self); grp.setExclusive(True)
            row = QHBoxLayout(); row.setSpacing(8)
            for key, name, hint in PROFILES:
                if listed and key not in listed:
                    continue
                b = self._own(QPushButton(_(name))); b.setObjectName('chip'); b.setCheckable(True); b.setToolTip(_(hint))
                b.setChecked(key == current); grp.addButton(b); row.addWidget(b); self.pw_profile_buttons[key] = b
                b.clicked.connect(lambda _c=False, k=key: self.pw_set_profile(k))
            row.addStretch(1); c.addLayout(row)
            if not listed:
                c.addWidget(UI.hint_label('The power mode service (power-profiles-daemon) is not running.'))
        # LXQt Power Management
        s = power_settings()
        f = UI.form()

        def combo(choices, value):
            cb = self._own(QComboBox())
            for v, name in choices:
                cb.addItem(_(name), v)
            i = cb.findData(int(value)); cb.setCurrentIndex(max(0, i))
            return cb

        def minutes_combo(value):
            cb = self._own(QComboBox())
            for m in IDLE_MINUTES:
                cb.addItem(_('{n} minutes').replace('{n}', str(m)) if m != 1 else _('1 minute'), m)
            i = cb.findData(int(value)); cb.setCurrentIndex(i if i >= 0 else IDLE_MINUTES.index(15))
            return cb

        def qtime_minutes(key, default):
            v = s.value(key)
            if isinstance(v, QTime) and v.isValid():
                return max(1, min(59, v.minute() + 60 * v.hour()))
            return default
        self.pw_idle_on = self._own(QCheckBox(_('When the computer is not used')))
        self.pw_idle_on.setChecked(str(s.value('enableIdlenessWatcher', 'false')).lower() == 'true')
        self.pw_idle_ac = combo(POWER_ACTIONS, s.value('idlenessACAction', 5))
        self.pw_idle_ac_t = minutes_combo(qtime_minutes('idlenessACTime', 15))
        self.pw_idle_bat = combo(POWER_ACTIONS, s.value('idlenessBatteryAction', 4))
        self.pw_idle_bat_t = minutes_combo(qtime_minutes('idlenessBatteryTime', 10))
        box = QVBoxLayout(); box.setSpacing(6); box.addWidget(self.pw_idle_on)
        r = QHBoxLayout(); r.addWidget(QLabel(_('Plugged in:'))); r.addWidget(self.pw_idle_ac, 1); r.addWidget(QLabel(_('after'))); r.addWidget(self.pw_idle_ac_t); box.addLayout(r)
        if info:
            r = QHBoxLayout(); r.addWidget(QLabel(_('On battery:'))); r.addWidget(self.pw_idle_bat, 1); r.addWidget(QLabel(_('after'))); r.addWidget(self.pw_idle_bat_t); box.addLayout(r)
        f.addRow('Idle', box)
        self.pw_fullscreen = self._own(QCheckBox(_('Not while a video or presentation fills the screen')))
        self.pw_fullscreen.setChecked(str(s.value('disableIdlenessWhenFullscreen', 'true')).lower() == 'true')
        f.addRow('', self.pw_fullscreen)
        self.pw_lid = self.pw_lid_ac = None
        if has_lid() or os.environ.get('EDUKA_TEST_LID'):
            self.pw_lid = combo(POWER_ACTIONS, s.value('lidClosedAction', 4))
            self.pw_lid_ac = combo(POWER_ACTIONS, s.value('lidClosedAcAction', 4))
            box = QFormLayout(); box.addRow(_('On battery'), self.pw_lid); box.addRow(_('Plugged in'), self.pw_lid_ac)
            f.addRow('Closing the lid', box)
        self.pw_key = combo(POWER_KEY_ACTIONS, s.value('powerKeyAction', 6))
        f.addRow('Power button', self.pw_key)
        self.pw_low = self.pw_low_level = None
        if info:
            self.pw_low = combo(((-1, 'Do nothing'), (4, 'Sleep (suspend)'), (1, 'Hibernate'), (3, 'Shut down')), s.value('powerLowAction', 4))
            self.pw_low_level = self._own(QSpinBox()); self.pw_low_level.setRange(2, 30); self.pw_low_level.setSuffix(' %')
            self.pw_low_level.setValue(int(s.value('powerLowLevel', 5)))
            r = QHBoxLayout(); r.addWidget(QLabel(_('At'))); r.addWidget(self.pw_low_level); r.addWidget(self.pw_low, 1)
            f.addRow('Almost empty battery', r)
        actions = p.new_card(_('Idle, lid and buttons'))
        actions.addLayout(f)
        for w in (self.pw_idle_on, self.pw_fullscreen):
            w.toggled.connect(self.pw_save)
        for w in (self.pw_idle_ac, self.pw_idle_ac_t, self.pw_idle_bat, self.pw_idle_bat_t, self.pw_key, self.pw_lid, self.pw_lid_ac, self.pw_low):
            if w is not None:
                w.currentIndexChanged.connect(self.pw_save)
        if self.pw_low_level is not None:
            self.pw_low_level.valueChanged.connect(self.pw_save)
        actions.addWidget(UI.hint_label('LXQt Power Management carries these out; Eduka-Settings starts it when it is '
                                        'not running.'))
        return p.finish()

    def pw_set_profile(self, key):
        def done(code, out):
            if code == 0:
                self.show_status(_('Power mode: {m}').replace('{m}', _(dict((k, n) for k, n, _h in PROFILES)[key])))
            else:
                self.show_status(_('Could not do this: {m}').replace('{m}', last_line(out, _('unknown error'))), error=True)
        self._pw_job = Job(self, ['powerprofilesctl', 'set', key], done, timeout=15)

    def pw_save(self, *_a):
        s = power_settings()
        s.setValue('enableIdlenessWatcher', self.pw_idle_on.isChecked())
        s.setValue('idlenessACAction', int(self.pw_idle_ac.currentData()))
        s.setValue('idlenessACTime', QTime(0, int(self.pw_idle_ac_t.currentData()), 0))
        s.setValue('idlenessBatteryAction', int(self.pw_idle_bat.currentData()))
        s.setValue('idlenessBatteryTime', QTime(0, int(self.pw_idle_bat_t.currentData()), 0))
        s.setValue('disableIdlenessWhenFullscreen', self.pw_fullscreen.isChecked())
        s.setValue('powerKeyAction', int(self.pw_key.currentData()))
        if self.pw_lid is not None:
            s.setValue('enableLidWatcher', True)
            s.setValue('lidClosedAction', int(self.pw_lid.currentData()))
            s.setValue('lidClosedAcAction', int(self.pw_lid_ac.currentData()))
        if self.pw_low is not None:
            s.setValue('enableBatteryWatcher', True)
            s.setValue('powerLowAction', int(self.pw_low.currentData()))
            s.setValue('powerLowLevel', int(self.pw_low_level.value()))
        s.sync()
        running = subprocess.run(['pgrep', '-u', str(os.getuid()), '-x', 'lxqt-powermanag'], stdout=subprocess.DEVNULL,
                                 stderr=subprocess.DEVNULL).returncode == 0
        if not running and shutil.which('lxqt-powermanagement'):
            safe_popen(['lxqt-powermanagement'])
        self.show_status(_('Power settings saved.'))

    # ============================================================ printers
    def page_printers(self):
        p = UI.Page('Printers', 'The printers of this computer and of the network, the test page and print jobs.')
        if not shutil.which('lpstat'):
            p.v.addWidget(UI.hint_label('Printing (CUPS) is not installed on this computer.'))
            return p.finish()
        self.pr_list = QListWidget(); self.pr_list.setObjectName('deviceList'); self.pr_list.setMinimumHeight(180)
        self.pr_list.setIconSize(QSize(26, 26)); self.pr_list.currentRowChanged.connect(lambda _r: self.pr_buttons())
        p.v.addWidget(self.pr_list)
        row = QHBoxLayout(); row.setSpacing(8)
        refresh = QPushButton(get_icon('view-refresh'), ' ' + _('Refresh')); refresh.clicked.connect(self.pr_refresh)
        add = QPushButton(get_icon('list-add'), ' ' + _('Add a printer…')); add.clicked.connect(self.pr_add)
        self.pr_default = QPushButton(get_icon('emblem-default', ['emblem-favorite']), ' ' + _('Use as default')); self.pr_default.clicked.connect(self.pr_set_default)
        self.pr_test = QPushButton(get_icon('document-print', ['printer']), ' ' + _('Print a test page')); self.pr_test.clicked.connect(self.pr_test_page)
        self.pr_cancel = QPushButton(get_icon('edit-delete', ['process-stop']), ' ' + _('Cancel all jobs')); self.pr_cancel.clicked.connect(self.pr_cancel_jobs)
        for b in (refresh, add):
            row.addWidget(b)
        row.addStretch(1)
        for b in (self.pr_cancel, self.pr_default, self.pr_test):
            row.addWidget(b)
        p.v.addLayout(row)
        self.pr_jobs = UI.hint_label(''); p.v.addWidget(self.pr_jobs)
        p.v.addWidget(UI.hint_label('Most network and USB printers appear by themselves. Adding one by hand opens the '
                                    'printer setup (or the CUPS page in the web browser).'))
        QTimer.singleShot(60, self.pr_refresh)
        return p.finish()

    def pr_refresh(self):
        cur = self.pr_list.currentItem().data(Qt.UserRole) if self.pr_list.currentItem() else None
        self.pr_list.clear()
        found = printers()
        for name, state, default in found:
            text = name + '  ·  ' + _(state) + (('  ·  ' + _('default')) if default else '')
            it = QListWidgetItem(get_icon('printer', ['document-print']), text); it.setData(Qt.UserRole, name)
            self.pr_list.addItem(it)
            if name == cur or (cur is None and default):
                self.pr_list.setCurrentItem(it)
        if not found:
            it = QListWidgetItem(_('No printers yet.')); it.setFlags(Qt.NoItemFlags); self.pr_list.addItem(it)
        jobs = [l for l in (run_text(['lpstat', '-o'], timeout=5) or '').splitlines() if l.strip()]
        self.pr_jobs.setText(_('Print jobs waiting: {n}').replace('{n}', str(len(jobs))) if jobs else _('No print jobs are waiting.'))
        self.pr_buttons()

    def pr_selected(self):
        it = self.pr_list.currentItem()
        return it.data(Qt.UserRole) if it else None

    def pr_buttons(self):
        on = bool(self.pr_selected())
        for b in (self.pr_default, self.pr_test, self.pr_cancel):
            b.setEnabled(on)

    def pr_set_default(self):
        name = self.pr_selected()
        if name and re.match(r'^[A-Za-z0-9_.@-]+$', name):
            ok = subprocess.run(['lpoptions', '-d', name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
            self.show_status(_('{n} is the default printer.').replace('{n}', name) if ok else _('Could not do this.'), error=not ok)
            self.pr_refresh()

    def pr_test_page(self):
        name = self.pr_selected()
        if not name or not re.match(r'^[A-Za-z0-9_.@-]+$', name):
            return
        test = '/usr/share/cups/data/testprint'
        if os.path.exists(test):
            cmd, stdin = ['lp', '-d', name, '-t', 'Edukasaun test page', test], None
        else:
            cmd, stdin = ['lp', '-d', name, '-t', 'Edukasaun test page', '-'], 'Edukasaun OS - test page\n\nThis printer works.\n'

        def done(code, out):
            if code == 0:
                self.show_status(_('The test page was sent to {n}.').replace('{n}', name))
            else:
                self.show_status(last_line(out, _('Could not do this.')), error=True)
            QTimer.singleShot(800, self.pr_refresh)
        self._pr_job = Job(self, cmd, done, timeout=30, stdin=stdin)

    def pr_cancel_jobs(self):
        name = self.pr_selected()
        if name and re.match(r'^[A-Za-z0-9_.@-]+$', name):
            subprocess.run(['cancel', '-a', name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            self.show_status(_('The print jobs of {n} were canceled.').replace('{n}', name)); self.pr_refresh()

    def pr_add(self):
        if shutil.which('system-config-printer'):
            safe_popen(['system-config-printer'])
        else:
            open_website('http://localhost:631/admin')

    # ============================================================ default programs
    def page_apps(self):
        p = UI.Page('Default Programs', 'Which program opens web pages, documents, pictures, music and videos. Any '
                                       'installed program can be chosen, so programs can be removed or replaced freely.')
        entries = desktop_entries(); self._apps_entries = entries
        f = UI.form(); self.apps_combos = {}
        for key, name, icon, mimes in DEFAULT_KINDS:
            cb = self._own(QComboBox()); cb.setMinimumWidth(280)
            cands = sorted(((n, i, did) for did, (n, i, ms, _c) in entries.items() if ms & set(mimes)), key=lambda x: x[0].casefold())
            current = current_default(mimes[0])
            if not cands:
                cb.addItem(_('No program for this is installed'), ''); cb.setEnabled(False)
            for n, i, did in cands:
                cb.addItem(get_icon(i, 'application-x-executable'), n, did)
            idx = cb.findData(current)
            if idx < 0 and cands:
                cb.insertItem(0, _('Not chosen'), ''); idx = 0
            cb.setCurrentIndex(max(0, idx))
            cb.currentIndexChanged.connect(lambda _i, k=key, c=cb, m=mimes: self.apps_set(k, c, m))
            self.apps_combos[key] = cb
            f.addRow(name, cb)
        # Terminal: Eduka's own choice (and the file manager's "Open in terminal").
        from eduka_common import read_desktop_config, default_terminal
        term = self._own(QComboBox()); term.setMinimumWidth(280)
        terms = sorted(((n, i, did) for did, (n, i, _m, cats) in entries.items() if 'TerminalEmulator' in cats), key=lambda x: x[0].casefold())
        chosen = str(read_desktop_config().get('terminal') or '')
        for n, i, did in terms:
            term.addItem(get_icon(i, 'utilities-terminal'), n, did)
        if not terms:
            term.addItem(os.path.basename(default_terminal()) or _('No terminal is installed'), ''); term.setEnabled(False)
        idx = term.findData(chosen)
        term.setCurrentIndex(max(0, idx))
        term.currentIndexChanged.connect(lambda _i, c=term: self.apps_set_terminal(c))
        f.addRow('Terminal', term)
        p.v.addLayout(f)
        p.v.addWidget(UI.hint_label('A program installed later can be chosen here too; when a chosen program is '
                                    'uninstalled, the next one that can open the file is used.'))
        return p.finish()

    def apps_set(self, key, combo, mimes):
        did = combo.currentData()
        if not did or not re.match(r'^[A-Za-z0-9_.+-]+\.desktop$', did):
            return
        # 1.2.8: written by Eduka itself as well; xdg-mime alone failed on LXQt without qtxdg-tools.
        from eduka_common import set_mime_default
        ok = set_mime_default(did, list(mimes))
        ok = subprocess.run(['xdg-mime', 'default', did] + list(mimes), stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL).returncode == 0 or ok
        if key == 'browser' and shutil.which('xdg-settings'):
            subprocess.run(['xdg-settings', 'set', 'default-web-browser', did], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.show_status(_('{p} is used from now on.').replace('{p}', combo.currentText()) if ok else _('Could not do this.'), error=not ok)

    def apps_set_terminal(self, combo):
        did = combo.currentData()
        if not did:
            return
        from eduka_common import save_desktop_config, _set_ini_value
        save_desktop_config({'terminal': did})
        exe = ''
        try:
            from eduka_common import DESKTOP_DIRS
            for d in DESKTOP_DIRS:
                fp = Path(d)/did
                if fp.is_file():
                    line = next((l for l in fp.read_text(encoding='utf-8', errors='ignore').splitlines() if l.startswith('Exec=')), '')
                    exe = os.path.basename(line[5:].split()[0]) if line[5:].split() else ''
                    break
        except OSError:
            pass
        if exe and re.match(r'^[A-Za-z0-9_.+-]+$', exe):
            conf = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'pcmanfm-qt'/'lxqt'/'settings.conf'
            try:
                _set_ini_value(conf, 'System', 'Terminal', exe)
            except Exception:
                pass
        try:
            import eduka_shortcuts
            eduka_shortcuts.apply_now()       # Ctrl+Alt+T opens the chosen terminal
        except Exception:
            pass
        self.show_status(_('{p} is used from now on.').replace('{p}', combo.currentText()))
