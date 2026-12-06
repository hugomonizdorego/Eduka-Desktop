#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Wi-Fi for Eduka-Panel, Eduka-Norra and Eduka-Settings (1.2.1).

connect()  connects to a Wi-Fi network through NetworkManager (nmcli) and
           works around its usual failures:
           * "802-11-wireless-security.key-mgmt: property is missing": the
             short form `nmcli device wifi connect` fails with some access
             points and NetworkManager versions; a full profile
             (`nmcli connection add ... wifi-sec.key-mgmt wpa-psk`) works.
           * A saved network whose password changed: the new password is
             written into the saved profile (its other settings stay).
           * A wrong password: the profile that the failed try left behind
             is removed again. Before 1.2.1 the network then counted as
             "saved", and clicking it only repeated the old password.
problem()  why no Wi-Fi network can be shown: no adapter, an adapter
           without driver or firmware, switched off by a key or a switch,
           switched off in software, not managed by NetworkManager, or
           wpa_supplicant missing; fix() repairs what a user may repair.
Meter      (1.2.7) the connection right now: the signal of the Wi-Fi in
           dBm and bars, the speed down and up, and whether the internet
           is reached (connected, limited or offline), for Eduka-Norra and
           Eduka-Settings → Connection.

Only the standard library is used. nmcli answers in English here
(LC_ALL=C.UTF-8) so that its messages can be read. Network names are
passed as single arguments, never through a shell.
"""
import os, re, shutil, subprocess, time
from pathlib import Path

_ENV = {}
SUPPLICANT = ('/usr/sbin/wpa_supplicant', '/sbin/wpa_supplicant')
USABLE = ('connected', 'connecting', 'disconnected', 'deactivating', 'need-auth', 'prepare', 'config', 'ip-config',
          'ip-check', 'secondaries')


# Texts for the user, in English: Eduka-Panel, Eduka-Norra and Eduka-Settings
# translate them with _(). {d} is the adapter, driver or package.
PROBLEMS = {
    'no-nm': 'NetworkManager is not installed, so Wi-Fi cannot be used.',
    'nm-stopped': 'NetworkManager is not running. Restart the computer.',
    'no-driver': 'The Wi-Fi adapter has no driver yet ({d}).',
    'no-firmware': 'The Wi-Fi driver ({d}) is loaded, but its firmware is missing. Install the firmware and restart the computer.',
    'no-adapter': 'No Wi-Fi adapter was found.',
    'hard-blocked': 'Wi-Fi is switched off with a key or a switch of the computer (often Fn and a key with an antenna). Switch it on there.',
    'soft-blocked': 'Wi-Fi is switched off.',
    'unmanaged': 'NetworkManager does not use the Wi-Fi adapter ({d}).',
    'no-supplicant': 'wpa_supplicant is missing (package wpasupplicant), so Wi-Fi cannot connect.',
    'unavailable': 'The Wi-Fi adapter ({d}) is not ready. Wait a moment and search again.',
}
FIXES = {'soft-blocked': 'Switch Wi-Fi on', 'unmanaged': 'Use this adapter', 'no-driver': 'Drivers…', 'no-firmware': 'Drivers…'}
ERRORS = {
    'password': 'Wrong password, try again.',
    'not-found': 'The network is out of reach. Move closer and search again.',
    'not-authorized': 'An administrator has to allow this.',
    'timeout': 'The network did not answer in time. Try again.',
}


def _env():
    if not _ENV:
        _ENV.update(os.environ)
        _ENV['LC_ALL'] = 'C.UTF-8'
        _ENV.pop('LANGUAGE', None)
    return _ENV


def nm(args, timeout=60):
    """(ok, output) of `nmcli args` (stdout and stderr together)."""
    if shutil.which('nmcli') is None:
        return False, 'nmcli is missing'
    try:
        r = subprocess.run(['nmcli', *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                           timeout=timeout, env=_env())
    except subprocess.TimeoutExpired:
        return False, 'Timeout expired'
    except OSError as e:
        return False, str(e)
    return r.returncode == 0, (r.stdout or '').strip()


def split(line):
    """Fields of an `nmcli -t` line; network names may contain escaped colons."""
    return [f.replace('\\:', ':').replace('\\\\', '\\') for f in re.split(r'(?<!\\):', line)]


def saved_wifi():
    """Names of the saved Wi-Fi profiles."""
    ok, out = nm(['-t', '-f', 'NAME,TYPE', 'connection', 'show'], timeout=10)
    if not ok:
        return set()
    return {f[0] for f in (split(line) for line in out.splitlines()) if len(f) >= 2 and 'wireless' in f[1]}


def _key_mgmt(security):
    """wpa-psk, or sae for a network that only offers WPA3 Personal."""
    sec = (security or '').upper()
    return 'sae' if 'WPA3' in sec and 'WPA2' not in sec and 'WPA1' not in sec else 'wpa-psk'


def kind_of(output):
    """'password', 'not-found', 'not-authorized', 'timeout' or 'other'."""
    text = output or ''
    low = text.lower()
    if 'secrets were required' in low or 'no secrets' in low or 'psk' in low or 'password' in low:
        return 'password'
    if 'no network with ssid' in low or 'could not be found' in low:
        return 'not-found'
    if 'not authorized' in low or 'insufficient privileges' in low or 'permission denied' in low:
        return 'not-authorized'
    if 'timeout' in low or 'timed out' in low:
        return 'timeout'
    return 'other'


def _last(output):
    lines = [line.strip() for line in (output or '').splitlines() if line.strip()]
    return re.sub(r'^Error:\s*', '', lines[-1]) if lines else ''


def _security_args(security, password):
    """The nmcli settings of a password: WPA2 or WPA3 Personal, or WEP
    (1.2.7, for a QR code of an old router)."""
    if not password:
        return []
    if (security or '').upper() == 'WEP':
        key = len(password) in (5, 13) or re.fullmatch(r'[0-9A-Fa-f]{10}|[0-9A-Fa-f]{26}', password)
        return ['wifi-sec.key-mgmt', 'none', 'wifi-sec.wep-key0', password, 'wifi-sec.wep-key-type', '1' if key else '2']
    return ['wifi-sec.key-mgmt', _key_mgmt(security), 'wifi-sec.psk', password]


def connect(ssid, password='', security='', hidden=False, remember=True):
    """Connect to a Wi-Fi network: (ok, kind, message). kind is '' when it
    worked, else one of kind_of(). A saved network without a password is
    started with its saved profile. Runs for up to a minute: call it from a
    thread. 1.2.7: remember=False keeps a new network only until the
    computer restarts (NetworkManager does not write it to the disk)."""
    ssid = str(ssid or '')[:32]
    if not ssid:
        return False, 'not-found', ''
    before = saved_wifi()
    if not remember and ssid not in before:
        args = ['connection', 'add', 'save', 'no', 'type', 'wifi', 'con-name', ssid, 'ifname', '*', 'ssid', ssid] + \
            _security_args(security, password) + (['802-11-wireless.hidden', 'yes'] if hidden else [])
        added, out = nm(args, timeout=20)
        if added:
            ok, out = nm(['connection', 'up', 'id', ssid], timeout=90)
            if ok:
                return True, '', _last(out)
        _forget_new(before)
        return False, kind_of(out), _last(out)
    if ssid in before and not password:
        ok, out = nm(['connection', 'up', 'id', ssid], timeout=90)
        return ok, ('' if ok else kind_of(out)), _last(out)
    if ssid in before and password:
        # A saved network with a new password: the profile keeps its other
        # settings (address, automatic connection).
        ok, out = nm(['connection', 'modify', 'id', ssid] + _security_args(security, password), timeout=20)
        if ok:
            ok, out = nm(['connection', 'up', 'id', ssid], timeout=90)
            return ok, ('' if ok else kind_of(out)), _last(out)
        nm(['connection', 'delete', 'id', ssid], timeout=20)
        before.discard(ssid)
    cmd = ['device', 'wifi', 'connect', ssid] + (['password', password] if password else []) + \
          (['hidden', 'yes'] if hidden else [])
    ok, out = nm(cmd, timeout=90)
    if ok:
        return True, '', _last(out)
    first = out
    if password and re.search(r'key-mgmt|property is missing|802-11-wireless-security', out, re.I):
        _forget_new(before)
        args = ['connection', 'add', 'type', 'wifi', 'con-name', ssid, 'ifname', '*', 'ssid', ssid] + \
            _security_args(security, password)
        if hidden:
            args += ['802-11-wireless.hidden', 'yes']
        added, out = nm(args, timeout=20)
        if added:
            ok, out = nm(['connection', 'up', 'id', ssid], timeout=90)
            if ok:
                return True, '', _last(out)
    _forget_new(before)
    kind = kind_of(out) if kind_of(out) != 'other' else kind_of(first)
    return False, kind, _last(out) or _last(first)


def _forget_new(before):
    """Remove the Wi-Fi profiles a failed try made, so that the next try
    starts clean (and asks for the password again)."""
    for name in saved_wifi() - set(before):
        nm(['connection', 'delete', 'id', name], timeout=20)


# ---------------------------------------------------------------- problems
def _read(path):
    try:
        return Path(path).read_text(encoding='utf-8', errors='ignore').strip()
    except OSError:
        return ''


def rfkill_wlan():
    """(soft, hard): Wi-Fi switched off in software, or by a key or switch."""
    soft = hard = False
    for d in Path('/sys/class/rfkill').glob('rfkill*'):
        if _read(d/'type') != 'wlan':
            continue
        soft = soft or _read(d/'soft') == '1'
        hard = hard or _read(d/'hard') == '1'
    return soft, hard


def chips_without_firmware():
    """Wi-Fi cards (PCI) whose driver is loaded but made no Wi-Fi device:
    the firmware is missing, as a rule. [driver names]"""
    out = []
    for d in Path('/sys/bus/pci/devices').glob('*'):
        if not _read(d/'class').startswith('0x0280'):
            continue
        try:
            driver = os.path.basename(os.readlink(d/'driver'))
        except OSError:
            continue
        net = d/'net'
        has_wifi = net.is_dir() and any((n/'wireless').exists() or (n/'phy80211').exists() for n in net.iterdir())
        if not has_wifi:
            out.append(driver)
    return out


def problem():
    """(key, detail) when Wi-Fi cannot be used, ('', '') when it can.
    keys: no-nm, nm-stopped, no-driver, no-firmware, no-adapter,
    hard-blocked, soft-blocked, unmanaged, no-supplicant, unavailable."""
    if shutil.which('nmcli') is None:
        return 'no-nm', ''
    ok, out = nm(['-t', '-f', 'DEVICE,TYPE,STATE', 'device'], timeout=8)
    if not ok:
        return 'nm-stopped', ''
    wifi = [f for f in (split(line) for line in out.splitlines()) if len(f) >= 3 and f[1] == 'wifi']
    if not wifi:
        try:
            import eduka_drivers
            missing = [p for p in eduka_drivers.problems() if p['kind'] == 'Wi-Fi']
        except Exception:
            missing = []
        if missing:
            return 'no-driver', (missing[0]['name'] + (' – ' + missing[0]['package'] if missing[0]['package'] else ''))
        firmware = chips_without_firmware()
        if firmware:
            return 'no-firmware', firmware[0]
        return 'no-adapter', ''
    states = [f[2].split(' ', 1)[0] for f in wifi]
    if any(s in USABLE for s in states):
        return '', ''
    soft, hard = rfkill_wlan()
    if hard:
        return 'hard-blocked', ''
    if soft:
        return 'soft-blocked', ''
    if all(s == 'unmanaged' for s in states):
        return 'unmanaged', wifi[0][0]
    if not any(Path(p).exists() for p in SUPPLICANT):
        return 'no-supplicant', ''
    return 'unavailable', wifi[0][0]


def fix(key, detail=''):
    """Repair what a user may repair without an administrator password:
    switch Wi-Fi on (rfkill and NetworkManager) or let NetworkManager manage
    the adapter. (ok, output)"""
    if key == 'soft-blocked':
        if shutil.which('rfkill'):
            try:
                subprocess.run(['rfkill', 'unblock', 'wifi'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10)
            except (OSError, subprocess.SubprocessError):
                pass
        return nm(['radio', 'wifi', 'on'], timeout=15)
    if key == 'unmanaged' and re.fullmatch(r'[A-Za-z0-9._-]{1,15}', detail or ''):
        return nm(['device', 'set', detail, 'managed', 'yes'], timeout=15)
    return False, ''


# ---------------------------------------------------------------- 1.2.7: the connection right now
def default_interface():
    """The interface of the default route (/proc/net/route), or ''."""
    try:
        lines = Path('/proc/net/route').read_text().splitlines()[1:]
    except OSError:
        return ''
    best = None
    for line in lines:
        f = line.split()
        try:
            if len(f) > 6 and f[1] == '00000000' and int(f[3], 16) & 1 and (best is None or int(f[6]) < best[1]):
                best = (f[0], int(f[6]))
        except ValueError:
            continue
    return best[0] if best else ''


def is_wireless(iface):
    base = Path('/sys/class/net')/iface
    return bool(iface) and ((base/'wireless').exists() or (base/'phy80211').exists())


def byte_counts(iface):
    """(received, sent) bytes of an interface, or None."""
    if not re.fullmatch(r'[A-Za-z0-9._@-]{1,15}', iface or ''):
        return None
    base = Path('/sys/class/net')/iface/'statistics'
    try:
        return int(_read(base/'rx_bytes')), int(_read(base/'tx_bytes'))
    except ValueError:
        return None


def wifi_signal(iface):
    """The signal of a Wi-Fi interface in dBm: /proc/net/wireless, else
    `iw dev IFACE link`; None when it is not known."""
    if not re.fullmatch(r'[A-Za-z0-9._@-]{1,15}', iface or ''):
        return None
    try:
        for line in Path('/proc/net/wireless').read_text().splitlines()[2:]:
            name, _sep, rest = line.partition(':')
            if name.strip() == iface:
                level = float(rest.split()[2].rstrip('.'))
                level = level - 256 if level > 0 else level      # old drivers: an unsigned byte
                if -120 < level < 0:
                    return int(level)
    except (OSError, ValueError, IndexError):
        pass
    if shutil.which('iw'):
        try:
            out = subprocess.run(['iw', 'dev', iface, 'link'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                                 text=True, timeout=3, env=_env()).stdout
            m = re.search(r'signal:\s*(-\d+)\s*dBm', out)
            if m:
                return int(m.group(1))
        except (OSError, subprocess.SubprocessError):
            pass
    return None


def signal_bars(dbm):
    """0 to 4 bars for a signal in dBm (4: −55 dBm or better)."""
    if dbm is None:
        return 0
    return 4 if dbm >= -55 else 3 if dbm >= -67 else 2 if dbm >= -75 else 1 if dbm >= -85 else 0


def connectivity():
    """'connected' (the internet answers), 'limited' (a network without the
    internet, or a sign-in page first), 'offline', or '' when
    NetworkManager does not say."""
    ok, out = nm(['-t', '-f', 'CONNECTIVITY,STATE', 'general'], timeout=6)
    if not ok or not out:
        return ''
    f = split(out.splitlines()[0])
    conn, state = (f + ['', ''])[:2]
    if conn == 'full':
        return 'connected'
    if conn in ('limited', 'portal'):
        return 'limited'
    if conn == 'none':
        return 'offline'
    if 'local' in state or 'site' in state:
        return 'limited'
    return 'connected' if state.startswith('connected') else 'offline' if state else ''


def speed_text(rate):
    """1.2 MB/s, 85 kB/s, 0 B/s (bytes a second, in steps of 1000)."""
    if rate is None:
        return '—'
    for unit, size in (('GB/s', 1e9), ('MB/s', 1e6), ('kB/s', 1e3)):
        if rate >= size:
            value = rate / size
            return f"{value:.1f} {unit}" if value < 100 else f"{value:.0f} {unit}"
    return f"{rate:.0f} B/s"


class Meter:
    """The connection right now; read() about once a second (it only reads
    files; NetworkManager is asked about the internet every 15 seconds)."""

    def __init__(self):
        self.last = None              # (time, interface, received, sent)
        self.state = ('', 0.0)        # (connectivity, when it was asked)

    def read(self, ask=True):
        iface = default_interface()
        counts = byte_counts(iface) if iface else None
        now = time.monotonic()
        down = up = None
        if counts and self.last and self.last[1] == iface and now - self.last[0] > 0.2:
            span = now - self.last[0]
            down = max(0, counts[0] - self.last[2]) / span
            up = max(0, counts[1] - self.last[3]) / span
        if counts and (down is not None or not self.last or self.last[1] != iface):
            self.last = (now, iface) + counts
        if ask and now - self.state[1] > 15:
            self.state = (connectivity(), now)
        wireless = is_wireless(iface)
        dbm = wifi_signal(iface) if wireless else None
        status = self.state[0] or ('connected' if iface else 'offline')
        if not iface:
            status = 'offline'
        return {'iface': iface, 'wifi': wireless, 'dbm': dbm, 'bars': max(1, signal_bars(dbm)) if dbm is not None else 0,
                'down': down, 'up': up, 'status': status}


if __name__ == '__main__':
    print(problem())
