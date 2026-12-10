#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Music and video players (MPRIS) for Eduka-Panel and Eduka-Norra (1.2.2).

Every player that speaks MPRIS is found: VLC, Rhythmbox, Audacious (its
MPRIS plugin), Clementine, Strawberry, Lollypop, Elisa, Celluloid, SMPlayer,
Haruna, Parole, mpv (mpv-mpris), Spotify, and Firefox or Chromium playing
YouTube. One D-Bus call per player reads everything (state, song, album
art, length, position, rate); before 1.2.2 five programs were started per
player, and the position was read only when the song changed, so the
lyrics ran away from the music. The name, program and icon of a player do
not change while it runs and are kept for a minute.

1.2.3: the moment a position was read is the middle of the D-Bus call
(before, the time after reading the player's name and program as well, so
the lyrics came late), and a player that does not say where it is (no
Position) is marked, so Eduka-Norra counts the time itself.

1.2.10: scan() names the players on the bus as well, so a player that is
busy for a moment (a browser with a heavy page) and does not answer in time
is not taken for gone (Eduka-Norra lost its lyrics until the next song).

Only dbus-send (dbus, always installed) is used, in the caller's thread;
Eduka-Panel calls this beside its window.
"""
import os, re, shutil, subprocess, time
from pathlib import Path

BUS = 'org.freedesktop.DBus'
PLAYER = 'org.mpris.MediaPlayer2.Player'
ROOT = 'org.mpris.MediaPlayer2'
PATH = '/org/mpris/MediaPlayer2'
_INFO = {}          # bus name → (until, identity, desktop entry, pid)
_NAME = re.compile(r'^org\.mpris\.MediaPlayer2\.[A-Za-z0-9_.\-]{1,120}$')

# Programs that play music or videos, for "Open a player" when none runs.
KNOWN_PLAYERS = ('vlc', 'org.gnome.Rhythmbox3', 'rhythmbox', 'audacious', 'org.clementine_player.Clementine',
                 'clementine', 'org.strawberrymusicplayer.strawberry', 'strawberry', 'org.gnome.Lollypop',
                 'org.kde.elisa', 'io.github.celluloid_player.Celluloid', 'smplayer', 'org.kde.haruna',
                 'parole', 'org.xfce.Parole', 'mpv', 'spotify', 'com.spotify.Client', 'io.bassi.Amberol',
                 'qmmp', 'deadbeef', 'quodlibet', 'io.github.quodlibet.QuodLibet', 'org.gnome.Music',
                 'org.gnome.Totem', 'sayonara', 'exaile', 'museeks', 'tauon')


def _send(dest, path, method, *args, timeout=1.0):
    if shutil.which('dbus-send') is None:
        return ''
    try:
        r = subprocess.run(['dbus-send', '--session', '--print-reply', f'--reply-timeout={int(timeout * 1000)}',
                            f'--dest={dest}', path, method, *args],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, timeout=timeout + 0.5)
    except (OSError, subprocess.SubprocessError):
        return ''
    return r.stdout if r.returncode == 0 else ''


def _string(text, key):
    m = re.search(r'string "' + re.escape(key) + r'"\s+variant\s+string "(.*)"', text)
    return m.group(1) if m else ''


def _number(text, key):
    m = re.search(r'string "' + re.escape(key) + r'"\s+variant\s+(?:u?int(?:16|32|64)|double|byte)\s+(-?[\d.eE+]+)', text)
    try:
        return float(m.group(1)) if m else None
    except ValueError:
        return None


def _boolean(text, key):
    m = re.search(r'string "' + re.escape(key) + r'"\s+variant\s+boolean (true|false)', text)
    return None if not m else m.group(1) == 'true'


def _strings(text, key):
    """The strings of an array value (xesam:artist can name several)."""
    m = re.search(r'string "' + re.escape(key) + r'"\s+variant\s+array \[(.*?)\]', text, re.S)
    return re.findall(r'string "(.*)"', m.group(1)) if m else []


def names(strict=False):
    """The player names on the bus; with `strict`, None when the bus did
    not answer (an empty list means no player)."""
    out = _send(BUS, '/org/freedesktop/DBus', 'org.freedesktop.DBus.ListNames')
    if not out and strict:
        return None
    return [n for n in re.findall(r'string "(org\.mpris\.MediaPlayer2\.[^"]+)"', out) if _NAME.match(n)]


def _info(name):
    """(identity, desktop entry, pid) of a player, kept for a minute."""
    now = time.monotonic()
    cached = _INFO.get(name)
    if cached and cached[0] > now:
        return cached[1:]
    props = _send(name, PATH, 'org.freedesktop.DBus.Properties.GetAll', f'string:{ROOT}')
    identity = _string(props, 'Identity')
    desktop = _string(props, 'DesktopEntry')
    m = re.search(r'uint32 (\d+)', _send(BUS, '/org/freedesktop/DBus', 'org.freedesktop.DBus.GetConnectionUnixProcessID',
                                         f'string:{name}'))
    pid = m.group(1) if m else ''
    _INFO[name] = (now + 60, identity, desktop, pid)
    return identity, desktop, pid


def forget(name=None):
    """A player started or ended (NameOwnerChanged): read it afresh."""
    if name is None:
        _INFO.clear()
    else:
        _INFO.pop(name, None)


def sampled_at(t0, t1):
    """When a player read its position during a call from t0 to t1
    (time.monotonic()): the middle of a quick call; near the end of a slow
    one, as a busy player answers when it gets to it (1.2.10: the middle of
    a slow call put the lyrics up to a second early)."""
    return t1 - min((t1 - t0) / 2, 0.05)


def read(name):
    """One player, or None when it does not answer."""
    t0 = time.monotonic()
    # 1.2.10: two seconds (a browser with a heavy page can be slow to answer).
    props = _send(name, PATH, 'org.freedesktop.DBus.Properties.GetAll', f'string:{PLAYER}', timeout=2.0)
    sampled = sampled_at(t0, time.monotonic())
    if not props:
        return None
    identity, desktop, pid = _info(name)
    artists = _strings(props, 'xesam:artist')
    length = _number(props, 'mpris:length')
    position = _number(props, 'Position')
    rate = _number(props, 'Rate')
    status = re.search(r'string "PlaybackStatus"\s+variant\s+string "(\w+)"', props)
    return {'name': name, 'status': status.group(1) if status else 'Stopped',
            'title': _string(props, 'xesam:title'), 'artist': ', '.join(a for a in artists if a),
            'album': _string(props, 'xesam:album'), 'art': _string(props, 'mpris:artUrl'),
            'url': _string(props, 'xesam:url'),
            'trackid': (re.search(r'string "mpris:trackid"\s+variant\s+(?:object path|string) "([^"]*)"', props) or [None, ''])[1],
            'length': (length or 0) / 1e6, 'position': max(0.0, (position or 0) / 1e6), 'position_at': sampled,
            'position_known': position is not None,
            'rate': rate if rate and rate > 0 else 1.0, 'volume': _number(props, 'Volume'),
            'can_seek': bool(_boolean(props, 'CanSeek')), 'can_next': _boolean(props, 'CanGoNext') is not False,
            'can_prev': _boolean(props, 'CanGoPrevious') is not False,
            'identity': identity or name.split('.')[3], 'desktop': desktop, 'pid': pid}


def scan(limit=8):
    """(players, names): every player that answers (as players()) and the
    names of all players on the bus (None when the bus did not answer)."""
    listed = names(strict=True)
    out = []
    for name in (listed or [])[:limit]:
        p = read(name)
        if p is not None:
            out.append(p)
    return out, listed


def players(limit=8):
    """Every player that answers: [{name, status, title, artist, album, art,
    length, position, position_at, rate, identity, desktop, pid, …}]."""
    return scan(limit)[0]


def position(name):
    """The position in seconds right now (for the lyrics), or None."""
    got = position_sample(name)
    return got[0] if got else None


def position_sample(name):
    """(position in seconds, time.monotonic() when the player read it) or
    None (1.2.3; 1.2.10: sampled_at)."""
    t0 = time.monotonic()
    out = _send(name, PATH, 'org.freedesktop.DBus.Properties.Get', f'string:{PLAYER}', 'string:Position', timeout=0.6)
    sampled = sampled_at(t0, time.monotonic())
    m = re.search(r'variant\s+(?:u?int(?:32|64)|double)\s+(-?[\d.]+)', out)
    return (max(0.0, float(m.group(1)) / 1e6), sampled) if m else None


def command(name, method):
    """Play, Pause, PlayPause, Next, Previous or Stop (without waiting)."""
    if not _NAME.match(str(name)) or method not in ('Play', 'Pause', 'PlayPause', 'Next', 'Previous', 'Stop'):
        return False
    try:
        subprocess.Popen(['dbus-send', '--session', '--type=method_call', f'--dest={name}', PATH, f'{PLAYER}.{method}'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except OSError:
        return False


def seek_to(name, trackid, seconds):
    """Jump to a place of the song (SetPosition needs the track id)."""
    if not _NAME.match(str(name)) or not trackid or not str(trackid).startswith('/'):
        return False
    try:
        subprocess.Popen(['dbus-send', '--session', '--type=method_call', f'--dest={name}', PATH, f'{PLAYER}.SetPosition',
                          f'objpath:{trackid}', f'int64:{int(max(0, seconds) * 1e6)}'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except OSError:
        return False


def raise_player(name):
    """Bring the window of the player to the front (Raise of MPRIS)."""
    if not _NAME.match(str(name)):
        return False
    try:
        subprocess.Popen(['dbus-send', '--session', '--type=method_call', f'--dest={name}', PATH, f'{ROOT}.Raise'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        return True
    except OSError:
        return False


def installed_players(apps):
    """The players among the installed programs (the app list of Eduka),
    known ones first: [app dict]."""
    found, seen = [], set()
    order = {k.lower(): i for i, k in enumerate(KNOWN_PLAYERS)}
    for app in apps or []:
        ident = Path(str(app.get('desktop_file') or app.get('path') or app.get('id') or '')).stem.lower()
        cats = str(app.get('categories') or '')
        exe = os.path.basename((str(app.get('exec') or '').split() or [''])[0]).lower()
        known = ident in order or exe in order
        player = ('Player' in cats and ('Audio' in cats or 'Video' in cats)) or known
        if not player or ident in seen or app.get('nodisplay'):
            continue
        seen.add(ident)
        found.append((order.get(ident, order.get(exe, 99)), str(app.get('name') or ident).lower(), app))
    return [a for _o, _n, a in sorted(found, key=lambda x: (x[0], x[1]))]


if __name__ == '__main__':
    for p in players():
        print(p)
