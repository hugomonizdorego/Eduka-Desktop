#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Synced lyrics of the song that plays (Eduka-Notch, 1.2.2).

Where the lyrics come from, in this order:

1. Lyrica (https://github.com/Wilooper/Lyrica, MIT License, by Wilooper and
   thinkely), a lyrics server a school or a user runs: the address chosen in
   Eduka-Settings → Eduka-Notch, else one found on this computer
   (http://127.0.0.1:9999 with "python run.py", http://127.0.0.1:7860 with
   Docker). Lyrica asks LRCLIB, Lrcmux, Genius, YouTube Music, NetEase and
   more, and answers with lines timed in milliseconds
   (GET /lyrics/?artist=…&song=…&timestamps=true).
2. LRCLIB (https://lrclib.net), open and free: the exact song first, then a
   search, the version whose length fits the song best.

Before 1.2.2 the lyrics often did not follow the music: a browser names a
YouTube video "Artist - Title (Official Video)", which matched nothing; a
new song while the last one was still being looked up was skipped; a late
answer could show the lyrics of the song before. Now the title is cleaned
(several readings are tried), every answer is checked against the song that
plays, songs without lyrics are remembered for twelve hours, and the lines
can be moved earlier or later by half seconds (videos often start with an
intro), remembered per song.

Only the standard library is used. Every request has a short time limit
and runs beside the window (Eduka-Notch calls this in a thread).
"""
import hashlib, json, os, re, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path

LRCLIB = 'https://lrclib.net/api'
LYRICA_LOCAL = ('http://127.0.0.1:9999', 'http://127.0.0.1:7860')
CACHE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-desktop'/'lyrics'
NOT_FOUND_HOURS = 12
USER_AGENT = 'Eduka-Notch/1.2.2 (Edukasaun Desktop Suite; https://www.edukasaunos.tl)'
_PROBE = {}            # Lyrica address → (until, answers)

# Words in brackets that are not part of the song's name.
_NOISE = re.compile(r'\s*[\(\[\{【]([^\)\]\}】]*)[\)\]\}】]')
_NOISE_WORDS = re.compile(r'official|video|audio|lyric|lyrics|letra|lirik|visuali[sz]er|music video|\bmv\b|\bhd\b|\bhq\b|'
                          r'\b4k\b|remaster|live|explicit|clean|version|\bedit\b|\bmix\b|karaoke|cover|full song|'
                          r'with lyrics|subtitulado|legendado|terjemahan|tradução|traducao|official audio|color coded',
                          re.I)
_CHANNEL = re.compile(r'(\s*-\s*topic$|vevo$|\bofficial\b|\brecords?\b|\bmusic\b|\btv\b|\bchannel\b|\bentertainment\b)', re.I)
_FEAT = re.compile(r'\s+(?:ft\.?|feat\.?|featuring|with)\s+.*$', re.I)
_SEPARATORS = (' - ', ' – ', ' — ', ' | ', ' ~ ')


def _fold(text):
    text = unicodedata.normalize('NFKD', str(text or '').lower())
    return re.sub(r'[^a-z0-9]+', ' ', ''.join(c for c in text if not unicodedata.combining(c))).strip()


def _strip_noise(title):
    def keep(m):
        return '' if _NOISE_WORDS.search(m.group(1)) else m.group(0)
    before = None
    while before != title:
        before = title
        title = _NOISE.sub(keep, title).strip()
    title = re.sub(r'\s*[-|]\s*(official\s+)?(music\s+)?(video|audio|lyrics?|mv)\s*$', '', title, flags=re.I)
    return title.strip(' "\'“”‘’«»').strip()


def clean_artist(artist):
    artist = re.sub(r'\s*-\s*topic$', '', str(artist or '').strip(), flags=re.I)
    artist = re.sub(r'vevo$', '', artist, flags=re.I).strip()
    return artist


def readings(artist, title):
    """The ways to look the song up, the likeliest first: [(artist, title)]."""
    artist = str(artist or '').strip(); title = str(title or '').strip()
    out = []

    def add(a, t):
        a = clean_artist(a); t = t.strip()
        if t and (a, t) not in out:
            out.append((a, t))

    cleaned = _strip_noise(title)
    for sep in _SEPARATORS:
        if sep in cleaned:
            left, right = (x.strip() for x in cleaned.split(sep, 1))
            right = _strip_noise(right)
            channel = not artist or bool(_CHANNEL.search(artist)) or _fold(clean_artist(artist)) == _fold(left)
            if _fold(artist) and _fold(artist) == _fold(right):
                add(right, left)                      # "Title - Artist"
            if channel or _fold(left) in _fold(artist) or _fold(artist) in _fold(left):
                add(left, right)
                add(left, _FEAT.sub('', right))
            add(artist, cleaned)
            add(left, right)
            break
    add(artist, cleaned)
    add(artist, _FEAT.sub('', cleaned))
    if title != cleaned:
        add(artist, title)
    return out[:5]


def _http_json(url, timeout=6):
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read(3 * 1024 * 1024).decode('utf-8', 'replace'))


def parse_lrc(text):
    """[(seconds, line)] of LRC text ([mm:ss.xx] line)."""
    lines = []
    for raw in str(text or '').splitlines():
        tags = re.findall(r'\[(\d{1,3}):(\d{2})(?:[.:](\d{1,3}))?\]', raw)
        words = re.sub(r'\[[^\]]*\]', '', raw).strip()
        for mm, ss, frac in tags:
            lines.append((int(mm) * 60 + int(ss) + (int(frac) / (10 ** len(frac)) if frac else 0.0), words))
    return sorted(lines)


def line_at(lines, position):
    """Index of the line sung at `position` seconds (-1 before the first)."""
    lo, hi = 0, len(lines)
    while lo < hi:                        # binary search: the line list can be long
        mid = (lo + hi) // 2
        if lines[mid][0] <= position + 0.15:
            lo = mid + 1
        else:
            hi = mid
    return lo - 1


# ---------------------------------------------------------------- Lyrica
def lyrica_servers(chosen=''):
    """The Lyrica addresses to ask: the chosen one, else one that answers here."""
    chosen = str(chosen or '').strip().rstrip('/')
    if chosen:
        return [chosen] if re.match(r'^https?://[A-Za-z0-9.\-\[\]:]+(/[\w.\-/]*)?$', chosen) else []
    found = []
    now = time.monotonic()
    for base in LYRICA_LOCAL:
        until, ok = _PROBE.get(base, (0, False))
        if until < now:
            try:
                _http_json(base + '/', timeout=0.6); ok = True
            except Exception as e:
                ok = getattr(e, 'code', None) is not None      # an HTTP error still means a server answers
            _PROBE[base] = (now + 600, ok)
        if ok:
            found.append(base)
    return found


def from_lyrica(base, artist, title):
    params = {'artist': artist, 'song': title, 'timestamps': 'true', 'fast': 'true'}
    data = _http_json(f'{base}/lyrics/?' + urllib.parse.urlencode(params), timeout=10)
    if not isinstance(data, dict) or data.get('status') != 'success' or not isinstance(data.get('data'), dict):
        return None
    d = data['data']
    lines = []
    for item in d.get('timed_lyrics') or []:
        try:
            lines.append((max(0.0, float(item.get('start_time', 0)) / 1000.0), str(item.get('text') or '').strip()))
        except (TypeError, ValueError, AttributeError):
            continue
    plain = str(d.get('lyrics') or '')
    if not plain and lines:
        plain = '\n'.join(t for _s, t in lines)
    if not lines and not plain:
        return None
    return {'lines': sorted(lines), 'plain': plain, 'source': 'Lyrica · ' + str(d.get('source') or '').strip(' ·'),
            'artist': str(d.get('artist') or artist), 'title': str(d.get('title') or title)}


# ---------------------------------------------------------------- LRCLIB
def _lrclib_pick(found, duration):
    """The best search result: synced lyrics, a length that fits."""
    best, score = None, None
    for item in found if isinstance(found, list) else []:
        if not isinstance(item, dict) or item.get('instrumental'):
            continue
        synced = bool(item.get('syncedLyrics'))
        off = abs(float(item.get('duration') or 0) - duration) if duration else 0.0
        if duration and off > 8:
            continue
        s = (0 if synced else 1, off)
        if score is None or s < score:
            best, score = item, s
    return best


def from_lrclib(artist, title, album='', duration=0.0):
    item = None
    if artist:
        params = {'artist_name': artist, 'track_name': title}
        if album:
            params['album_name'] = album
        if duration:
            params['duration'] = int(round(duration))
        try:
            item = _http_json(f'{LRCLIB}/get?' + urllib.parse.urlencode(params), timeout=6)
        except Exception:
            item = None
    if not isinstance(item, dict) or not (item.get('syncedLyrics') or item.get('plainLyrics')):
        query = {'track_name': title, 'artist_name': artist} if artist else {'q': title}
        try:
            item = _lrclib_pick(_http_json(f'{LRCLIB}/search?' + urllib.parse.urlencode(query), timeout=6), duration)
        except Exception:
            item = None
    if not item:
        return None
    lines = parse_lrc(item.get('syncedLyrics') or '')
    plain = str(item.get('plainLyrics') or '')
    if not lines and not plain:
        return None
    return {'lines': lines, 'plain': plain, 'source': 'LRCLIB',
            'artist': str(item.get('artistName') or artist), 'title': str(item.get('trackName') or title)}


# ---------------------------------------------------------------- the interface
def song_key(artist, title):
    return hashlib.sha1(f'{_fold(clean_artist(artist))}|{_fold(_strip_noise(title))}'.encode('utf-8')).hexdigest()[:20]


def _cache_file(artist, title):
    return CACHE/f'{song_key(artist, title)}.json'


def _read(path):
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _write(path, data):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, path)
    except OSError:
        pass


def cached(artist, title):
    """Lyrics found before (or {'none': True} while "not found" counts)."""
    data = _read(_cache_file(artist, title))
    if not data:
        return None
    if data.get('none'):
        if time.time() - float(data.get('time', 0)) < NOT_FOUND_HOURS * 3600:
            return data
        return None
    data['lines'] = [(float(t), str(w)) for t, w in data.get('lines', []) if isinstance(t, (int, float))]
    return data


def fetch(artist, title, album='', duration=0.0, server=''):
    """{'lines': [(seconds, text)], 'plain', 'source', 'offset'} of the song,
    {} when nothing was found (also offline). Cached per song."""
    if not str(title or '').strip():
        return {}
    have = cached(artist, title)
    if have is not None:
        return {} if have.get('none') else have
    offset = 0.0
    found, reached = None, False
    tries = readings(artist, title)
    for base in lyrica_servers(server):
        for a, t in tries[:3]:
            try:
                found = from_lyrica(base, a, t); reached = True
            except Exception:
                found = None
            if found:
                break
        if found:
            break
    if not found:
        for a, t in tries:
            try:
                found = from_lrclib(a, t, album, duration); reached = True
            except Exception:
                found = None
            if found:
                break
    path = _cache_file(artist, title)
    if not found:
        if reached:
            _write(path, {'none': True, 'time': time.time()})
        return {}
    found['offset'] = offset
    found['time'] = time.time()
    _write(path, found)
    return found


def set_offset(artist, title, offset):
    """Move the lines of a song earlier (negative) or later, in seconds."""
    path = _cache_file(artist, title)
    data = _read(path)
    if not data or data.get('none'):
        return False
    data['offset'] = max(-30.0, min(30.0, round(float(offset) * 2) / 2))
    _write(path, data)
    return True


if __name__ == '__main__':
    import sys
    a, t = (sys.argv[1:3] + ['', ''])[:2]
    print(readings(a, t))
    print(fetch(a, t))
