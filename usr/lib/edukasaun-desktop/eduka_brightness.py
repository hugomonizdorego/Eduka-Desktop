#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Screen brightness for Eduka-Panel, Eduka-Norra, Eduka-Settings and the
brightness keys (1.2.2).

Laptops: the backlight in /sys/class/backlight. Of several devices the one
the kernel documentation recommends is used (firmware, then platform, then
raw). It is changed through systemd-logind
(org.freedesktop.login1.Session.SetBrightness), which needs neither an
administrator password nor membership of the "video" group; before 1.2.2
brightnessctl failed silently without that group, so the slider of the
Action Center and the brightness keys did nothing on many computers.
brightnessctl and a direct write follow when logind cannot help.

Screens without a backlight (monitors, projectors, virtual machines):
xrandr --brightness, a software dimming that is applied again at login.

Only the standard library is used; no call waits longer than three seconds.
"""
import json, os, re, shutil, subprocess
from pathlib import Path

SYS = Path('/sys/class/backlight')
PRIORITY = {'firmware': 0, 'platform': 1, 'raw': 2}
BACKLIGHT_MIN = 5      # percent: darker turns some screens black
SOFTWARE_MIN = 30      # percent: xrandr makes darker screens unreadable
STATE = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'eduka-desktop'/'panel'/'brightness.json'
_NAME = re.compile(r'^[A-Za-z0-9_.:-]{1,64}$')


def _read_int(path):
    try:
        return int(Path(path).read_text().strip())
    except (OSError, ValueError):
        return None


def _run(cmd, timeout=3):
    """(returncode, stdout); (None, '') when the tool is missing or slow."""
    if shutil.which(cmd[0]) is None:
        return None, ''
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        return None, ''
    return r.returncode, r.stdout or ''


# ---------------------------------------------------------------- backlight
def devices():
    """Backlight devices, the recommended one first:
    [{'name', 'path', 'type', 'max', 'value'}]."""
    out = []
    try:
        entries = sorted(SYS.iterdir())
    except OSError:
        return out
    for d in entries:
        if not _NAME.match(d.name):
            continue
        mx = _read_int(d/'max_brightness'); cur = _read_int(d/'brightness')
        if not mx or cur is None:
            continue
        try:
            kind = (d/'type').read_text().strip()
        except OSError:
            kind = 'raw'
        out.append({'name': d.name, 'path': d, 'type': kind, 'max': mx, 'value': cur})
    out.sort(key=lambda x: (PRIORITY.get(x['type'], 3), -x['max']))
    return out


def device():
    found = devices()
    return found[0] if found else None


def _logind(dev, value):
    """SetBrightness of this login session (systemd 243 and newer)."""
    args = ['backlight', dev['name'], str(int(value))]
    code, _out = _run(['busctl', 'call', 'org.freedesktop.login1', '/org/freedesktop/login1/session/auto',
                       'org.freedesktop.login1.Session', 'SetBrightness', 'ssu', *args])
    if code == 0:
        return True
    if code is None:
        code, _out = _run(['gdbus', 'call', '--system', '--dest', 'org.freedesktop.login1',
                           '--object-path', '/org/freedesktop/login1/session/auto',
                           '--method', 'org.freedesktop.login1.Session.SetBrightness', *args])
    return code == 0


def _brightnessctl(dev, value):
    code, _out = _run(['brightnessctl', '-q', '-d', dev['name'], 'set', str(int(value))])
    return code == 0


def _write(dev, value):
    path = dev['path']/'brightness'
    if not os.access(path, os.W_OK):
        return False
    try:
        path.write_text(str(int(value)))
        return True
    except OSError:
        return False


# ---------------------------------------------------------------- software (xrandr)
def xrandr_outputs():
    """Connected outputs with their software brightness (1.0 = normal)."""
    if not os.environ.get('DISPLAY'):
        return []
    code, out = _run(['xrandr', '--verbose', '--current'])
    outputs, current = [], None
    for line in out.splitlines() if code == 0 else []:
        m = re.match(r'^(\S+) connected', line)
        if m:
            current = {'name': m.group(1), 'brightness': 1.0}; outputs.append(current); continue
        if line and not line[0].isspace():
            current = None; continue
        b = re.match(r'\s+Brightness:\s*([0-9.]+)', line)
        if current is not None and b:
            # Some drivers report 0.0 before anything was set: that is 100 %.
            current['brightness'] = float(b.group(1)) or 1.0
    return outputs


def _software(percent):
    ok = False
    for out in xrandr_outputs():
        if _NAME.match(out['name']):
            ok = _run(['xrandr', '--output', out['name'], '--brightness', f'{percent / 100:.2f}'])[0] == 0 or ok
    try:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        STATE.write_text(json.dumps({'software': int(percent)}) + '\n')
    except OSError:
        pass
    return ok


def restore_software():
    """xrandr brightness is lost at logout: the last value comes back."""
    try:
        value = int(json.loads(STATE.read_text()).get('software', 100))
    except (OSError, ValueError, TypeError, AttributeError):
        return False
    if value < 100 and device() is None:
        return _software(max(SOFTWARE_MIN, min(100, value)))
    return False


# ---------------------------------------------------------------- the interface
def read():
    """(percent, method): method 'backlight', 'software' or None."""
    dev = device()
    if dev is not None:
        return max(0, min(100, int(round(dev['value'] * 100 / dev['max'])))), 'backlight'
    outputs = xrandr_outputs()
    if outputs:
        return max(SOFTWARE_MIN, min(100, int(round(outputs[0]['brightness'] * 100)))), 'software'
    return None, None


def minimum(method):
    return SOFTWARE_MIN if method == 'software' else BACKLIGHT_MIN


def set_percent(percent, method=None):
    """Set the brightness; True when it was done."""
    try:
        p = max(1, min(100, int(round(float(percent)))))
    except (TypeError, ValueError):
        return False
    dev = device() if method in (None, 'backlight') else None
    if dev is not None:
        value = max(1, int(round(max(BACKLIGHT_MIN, p) * dev['max'] / 100)))
        if _logind(dev, value) or _brightnessctl(dev, value) or _write(dev, value):
            return True
        if method == 'backlight':
            return False
    return _software(max(SOFTWARE_MIN, p))


def change(step):
    """Brighter (step > 0) or darker by `step` percent, to the next multiple
    of the step; the new percent, or None without any brightness control."""
    cur, method = read()
    if cur is None:
        return None
    step = int(step)
    target = (cur // abs(step) + 1) * abs(step) if step > 0 else (-(-cur // abs(step)) - 1) * abs(step)
    target = max(minimum(method), min(100, target))
    set_percent(target, method)
    return target


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] in ('up', 'down'):
        print(change(5 if sys.argv[1] == 'up' else -5))
    else:
        print(read(), [(d['name'], d['type'], d['max']) for d in devices()])
