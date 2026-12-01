#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Wi-Fi for Eduka-Panel, Eduka-Notch and Eduka-Settings (1.2.1).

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

Only the standard library is used. nmcli answers in English here
(LC_ALL=C.UTF-8) so that its messages can be read. Network names are
passed as single arguments, never through a shell.
"""
import os, re, shutil, subprocess
from pathlib import Path

_ENV = {}
SUPPLICANT = ('/usr/sbin/wpa_supplicant', '/sbin/wpa_supplicant')
USABLE = ('connected', 'connecting', 'disconnected', 'deactivating', 'need-auth', 'prepare', 'config', 'ip-config',
          'ip-check', 'secondaries')


# Texts for the user, in English: Eduka-Panel, Eduka-Notch and Eduka-Settings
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


def connect(ssid, password='', security='', hidden=False):
    """Connect to a Wi-Fi network: (ok, kind, message). kind is '' when it
    worked, else one of kind_of(). A saved network without a password is
    started with its saved profile. Runs for up to a minute: call it from a
    thread."""
    ssid = str(ssid or '')[:32]
    if not ssid:
        return False, 'not-found', ''
    before = saved_wifi()
    if ssid in before and not password:
        ok, out = nm(['connection', 'up', 'id', ssid], timeout=90)
        return ok, ('' if ok else kind_of(out)), _last(out)
    if ssid in before and password:
        # A saved network with a new password: the profile keeps its other
        # settings (address, automatic connection).
        ok, out = nm(['connection', 'modify', 'id', ssid, 'wifi-sec.key-mgmt', _key_mgmt(security),
                      'wifi-sec.psk', password], timeout=20)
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
        args = ['connection', 'add', 'type', 'wifi', 'con-name', ssid, 'ifname', '*', 'ssid', ssid,
                'wifi-sec.key-mgmt', _key_mgmt(security), 'wifi-sec.psk', password]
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


if __name__ == '__main__':
    print(problem())
