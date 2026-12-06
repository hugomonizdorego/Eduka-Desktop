#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Volume and mute of the default output and microphone (1.2.1).

Eduka-Panel, Eduka-Notch and the volume keys use these functions. Three
tools are tried, the first that answers is used and remembered for a minute:

    pactl   PulseAudio, and PipeWire through pipewire-pulse
    wpctl   PipeWire through WirePlumber (when pactl or pipewire-pulse is
            missing or does not answer)
    amixer  ALSA alone, without a sound server

Before 1.2.1 only pactl was asked: without pulseaudio-utils (or without
pipewire-pulse) the volume showed "—" and "No output device" although the
sound itself could work. The texts of the tools are read in English
(LC_ALL=C.UTF-8). Only the standard library is used; nothing here needs
administrator rights.
"""
import os, re, shutil, subprocess, time

TOOLS = ('pactl', 'wpctl', 'amixer')
_LAST = {'tool': '', 'until': 0.0}
_ENV = {}


def _env():
    if not _ENV:
        _ENV.update(os.environ)
        _ENV['LC_ALL'] = 'C.UTF-8'
        _ENV.pop('LANGUAGE', None)
    return _ENV


def _run(cmd, timeout=2.5):
    """(returncode, stdout); (None, '') when the tool is missing or too slow."""
    if shutil.which(cmd[0]) is None:
        return None, ''
    try:
        r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                           timeout=timeout, env=_env())
    except (OSError, subprocess.SubprocessError):
        return None, ''
    return r.returncode, r.stdout or ''


def _order():
    """The tool that answered last first, then the others."""
    last = _LAST['tool'] if _LAST['until'] > time.monotonic() else ''
    return ((last,) if last else ()) + tuple(t for t in TOOLS if t != last)


def _remember(tool):
    _LAST['tool'] = tool
    _LAST['until'] = time.monotonic() + 60


# ---------------------------------------------------------------- read
def _pactl_read(mic):
    kind, target = ('source', '@DEFAULT_SOURCE@') if mic else ('sink', '@DEFAULT_SINK@')
    code, out = _run(['pactl', f'get-{kind}-volume', target])
    m = re.search(r'(\d+)%', out) if code == 0 else None
    if not m:
        return None
    _code, mute = _run(['pactl', f'get-{kind}-mute', target])
    return int(m.group(1)), 'yes' in mute.lower()


def _wpctl_read(mic):
    code, out = _run(['wpctl', 'get-volume', '@DEFAULT_AUDIO_SOURCE@' if mic else '@DEFAULT_AUDIO_SINK@'])
    m = re.search(r'Volume:\s*([\d.]+)', out) if code == 0 else None
    if not m:
        return None
    return int(round(float(m.group(1)) * 100)), 'MUTED' in out


def _amixer_read(mic):
    code, out = _run(['amixer', 'get', 'Capture' if mic else 'Master'])
    m = re.search(r'\[(\d+)%\]', out) if code == 0 else None
    if not m:
        return None
    return int(m.group(1)), '[off]' in out


_READERS = {'pactl': _pactl_read, 'wpctl': _wpctl_read, 'amixer': _amixer_read}


def read(mic=False):
    """(percent, muted, tool) of the default output (or of the microphone);
    (None, False, '') when no sound system answers."""
    for tool in _order():
        got = _READERS[tool](mic)
        if got is not None:
            _remember(tool)
            return got[0], got[1], tool
    return None, False, ''


# ---------------------------------------------------------------- change
def _commands(tool, mic, percent=None, mute=None):
    flag = None if mute is None else ('toggle' if mute == 'toggle' else bool(mute))
    if tool == 'pactl':
        kind, target = ('source', '@DEFAULT_SOURCE@') if mic else ('sink', '@DEFAULT_SINK@')
        if flag is not None:
            return [['pactl', f'set-{kind}-mute', target, 'toggle' if flag == 'toggle' else ('1' if flag else '0')]]
        return [['pactl', f'set-{kind}-volume', target, f'{percent}%']]
    if tool == 'wpctl':
        target = '@DEFAULT_AUDIO_SOURCE@' if mic else '@DEFAULT_AUDIO_SINK@'
        if flag is not None:
            return [['wpctl', 'set-mute', target, 'toggle' if flag == 'toggle' else ('1' if flag else '0')]]
        return [['wpctl', 'set-volume', target, f'{percent}%']]
    control = 'Capture' if mic else 'Master'
    if flag is not None:
        on, off = ('nocap', 'cap') if mic else ('mute', 'unmute')
        return [['amixer', '-q', 'set', control, 'toggle' if flag == 'toggle' else (on if flag else off)]]
    return [['amixer', '-q', 'set', control, f'{percent}%']]


def _apply(mic, percent=None, mute=None):
    for tool in _order():
        if all(_run(cmd)[0] == 0 for cmd in _commands(tool, mic, percent, mute)):
            _remember(tool)
            return True
    return False


def set_volume(percent, mic=False):
    """Set the volume (0-200 %; 1.2.3: the highest volume of the Sound page
    can be 200 %); True when a tool did it."""
    return _apply(mic, percent=max(0, min(200, int(percent))))


def set_mute(mute, mic=False):
    """mute True, False or 'toggle'; True when a tool did it."""
    return _apply(mic, mute=mute)


def change(step, limit=100, mic=False):
    """Louder or quieter by `step` percent; a muted sound is switched on.
    The new percent, or None when no sound system answers."""
    current, muted, _tool = read(mic)
    if current is None:
        return None
    target = max(0, min(int(limit), current + int(step)))
    if muted:
        set_mute(False, mic)
    set_volume(target, mic)
    return target


# ---------------------------------------------------------------- outputs (wpctl)
_TREE = re.compile(r'^[\s│├└─]*')
_NODE = re.compile(r'^(\*)?\s*(\d+)\.\s+(.+?)\s*(\[vol:\s*([\d.]+)(\s+MUTED)?\])?\s*$')


def wpctl_sinks():
    """The outputs that `wpctl status` lists, for when pactl cannot list
    them: [{'name': '56', 'description': ..., 'default': bool, 'kind': ...}];
    the name is WirePlumber's id (set_default_sink takes it). None when
    WirePlumber does not answer."""
    code, out = _run(['wpctl', 'status'], timeout=4)
    if code != 0:
        return None
    found, section, top = [], '', ''
    for line in out.splitlines():
        if line and not line[0].isspace():
            top = line.strip()
            section = ''
            continue
        text = _TREE.sub('', line).strip()
        if text.endswith(':'):
            section = text[:-1]
            continue
        if top != 'Audio' or section != 'Sinks' or not text:
            continue
        m = _NODE.match(text)
        if m:
            desc = m.group(3).strip()
            found.append({'name': m.group(2), 'description': desc, 'default': bool(m.group(1)),
                          'kind': 'virtual' if 'dummy' in desc.lower() else 'device'})
    return found


def set_default_sink(name):
    """Default output by WirePlumber id (a number) or by pactl name."""
    name = str(name)
    if name.isdigit():
        return _run(['wpctl', 'set-default', name])[0] == 0
    return _run(['pactl', 'set-default-sink', name])[0] == 0


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == 'sinks':
        for s in wpctl_sinks() or []:
            print(s)
    else:
        print(read(), read(mic=True))
