#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Synced lyrics of the song that plays (Eduka-Norra, 1.2.2).

Where the lyrics come from, in this order:

1. Lyrica (https://github.com/Wilooper/Lyrica, MIT License, by Wilooper and
   thinkely), a lyrics server a school or a user runs: the address chosen in
   Eduka-Settings → Eduka-Norra, else one found on this computer
   (http://127.0.0.1:9999 with "python run.py", http://127.0.0.1:7860 with
   Docker). Lyrica asks LRCLIB, Lrcmux, Genius, YouTube Music, NetEase and
   more, and answers with lines timed in milliseconds
   (GET /lyrics/?artist=…&song=…&timestamps=true).
2. LRCLIB (https://lrclib.net), open and free: the exact song first, then a
   search, the version whose length fits the song best.
3. 1.2.7: NetEase Cloud Music (music.163.com), when the others have
   nothing (Eduka-Settings → Eduka-Norra can switch it off): it knows many
   Asian songs. A search (cloudsearch/pc), the answers scored like the ones
   of LRCLIB, then the timed lyrics of the best ones (song/lyric); the
   lines with the credits ("作词 : …", "Composer: …") and "pure music"
   markers are left out.

Before 1.2.2 the lyrics often did not follow the music: a browser names a
YouTube video "Artist - Title (Official Video)", which matched nothing; a
new song while the last one was still being looked up was skipped; a late
answer could show the lyrics of the song before. Now the title is cleaned
(several readings are tried), every answer is checked against the song that
plays, songs without lyrics are remembered for twelve hours, and the lines
can be moved earlier or later by half seconds (videos often start with an
intro), remembered per song.

1.2.3 (ideas of LyricsMPRIS-Rust by BEST8OY, MIT License): more songs are
found. LRCLIB is asked without the album first (players and browsers often
name another album, or none), then with it, then searched by title and
artist, then by words; every answer is scored by its title, its artist and
its length (within 2 s best, up to 15 s good, a music video with a long
intro up to two minutes when the title is the same). File names ("03 -
Artist - Title.mp3"), "Lirik"/"Lyrics" and "| channel" parts are cleaned
and the first of several artists is tried alone. When no server answers
(no internet yet), Eduka-Norra asks again later; songs that were not found
before 1.2.3 are looked up again.

1.2.10: a lookup takes 25 seconds at most, and a song is remembered as
"not found" only when every server answered: a request that got no answer
(a slow or broken connection) makes Eduka-Norra ask again later (before,
one lost answer hid the lyrics of the song for twelve hours).

Only the standard library is used. Every request has a short time limit
and runs beside the window (Eduka-Norra calls this in a thread).
"""
import difflib, hashlib, json, os, re, time, unicodedata, urllib.parse, urllib.request
from pathlib import Path

LRCLIB = 'https://lrclib.net/api'
LYRICA_LOCAL = ('http://127.0.0.1:9999', 'http://127.0.0.1:7860')
CACHE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-desktop'/'lyrics'
NOT_FOUND_HOURS = 12
CACHE_VERSION = 3          # 1.2.3, 1.2.7: "not found" of older versions is looked up again
LEAD = 0.15                # a line shows this much earlier (seconds)
FETCH_SECONDS = 25         # 1.2.10: one lookup takes this long at most
HOLD = 8.0                 # 1.2.10: a pause this short keeps the line before it
USER_AGENT = 'Eduka-Norra/1.2.10 (Edukasaun Desktop Suite; https://www.edukasaunos.tl)'
NETEASE = 'https://music.163.com/api'
# Lines of NetEase that are credits, not lyrics.
_CREDIT = re.compile(r'^\s*(?:作词|作詞|作曲|编曲|編曲|制作人|製作人|制作|混音|母带|母帶|和声|和聲|吉他|贝斯|貝斯|鼓|录音|錄音|'
                     r'监制|監製|出品|发行|發行|统筹|統籌|OP|SP|ISRC|Lyricist|Lyrics\s+by|Composer|Composed\s+by|'
                     r'Arranger|Arranged\s+by|Producer|Produced\s+by|Mixing|Mixed\s+by|Mastering|Recording)'
                     r'\s*[:：]', re.I)
_PURE_MUSIC = re.compile(r'纯音乐|純音樂|此歌曲为没有填词的纯音乐|instrumental', re.I)
_PROBE = {}            # Lyrica address → (until, answers)

# Words in brackets that are not part of the song's name.
_NOISE = re.compile(r'\s*[\(\[\{【]([^\)\]\}】]*)[\)\]\}】]')
_NOISE_WORDS = re.compile(r'official|video|audio|lyric|lyrics|letra|lirik|visuali[sz]er|music video|\bmv\b|\bhd\b|\bhq\b|'
                          r'\b4k\b|remaster|live|explicit|clean|version|\bedit\b|\bmix\b|karaoke|cover|full song|'
                          r'with lyrics|subtitulado|legendado|terjemahan|tradução|traducao|official audio|color coded',
                          re.I)
_CHANNEL = re.compile(r'(\s*-\s*topic$|vevo$|\bofficial\b|\brecords?\b|\bmusic\b|\btv\b|\bchannel\b|\bentertainment\b|'
                      r'\blirik\b|\blagu\b|\blyrics?\b|\bletras?\b|\bkaraoke\b)', re.I)
_FEAT = re.compile(r'\s+(?:ft\.?|feat\.?|featuring|with)\s+.*$', re.I)
_SEPARATORS = (' - ', ' – ', ' — ', ' | ', ' ~ ')
# 1.2.3: a file name as title ("03 - Title.mp3", "03. Title"), words around
# the title of a lyrics video, and the separators between several artists.
_TRACK_NO = re.compile(r'^\s*(?:\d{1,3}|[A-D]\d{1,2})\s*(?:[-._)]|\s)\s*(?=\D)')
_EXTENSION = re.compile(r'\.(?:mp3|m4a|aac|ogg|oga|opus|flac|wav|wma|mp4|mkv|webm|avi)$', re.I)
_LYRIC_WORDS = re.compile(r'^(?:lirik(?:\s+lagu)?|letra(?:\s+de)?|lyrics?(?:\s+of)?)\s+|\s+(?:lirik|lyrics?|letra)$', re.I)
_ARTISTS = re.compile(r'\s*(?:,|&|\+|/|×|\bx\b|\band\b|\be\b|\bdan\b|\bho\b|\bfeat\.?|\bft\.?)\s*', re.I)


def _fold(text):
    """Lower case, without accents and punctuation. 1.2.7: the letters of
    every script are kept (before, Chinese, Japanese, Korean, Thai or Hindi
    titles became empty: they never matched and shared one cache entry)."""
    text = unicodedata.normalize('NFKD', str(text or '').lower())
    return re.sub(r'[\W_]+', ' ', ''.join(c for c in text if not unicodedata.combining(c))).strip()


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


def first_artist(artist):
    """The first of several artists ("A & B", "A, B", "A x B", "A feat. B")."""
    parts = [x for x in _ARTISTS.split(clean_artist(artist)) if x.strip()]
    return parts[0].strip() if parts else clean_artist(artist)


def clean_title(title):
    """A title without a file name's number and extension, "Lirik"/"Lyrics"
    words and a "| channel" tail (1.2.3)."""
    title = _EXTENSION.sub('', str(title or '').strip()).replace('_', ' ')
    title = _TRACK_NO.sub('', title).strip()
    title = _strip_noise(title)
    if ' | ' in title:
        title = title.split(' | ')[0].strip()
    before = None
    while before != title:
        before = title
        title = _LYRIC_WORDS.sub('', title).strip()
    return title or str(title).strip()


def readings(artist, title):
    """The ways to look the song up, the likeliest first: [(artist, title)]."""
    artist = str(artist or '').strip(); title = str(title or '').strip()
    out = []

    def add(a, t):
        a = clean_artist(a); t = t.strip()
        if t and (a, t) not in out:
            out.append((a, t))

    cleaned = clean_title(title) or _strip_noise(title)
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
    if first_artist(artist) != clean_artist(artist):
        add(first_artist(artist), _FEAT.sub('', cleaned))     # "A & B": A alone
    if title != cleaned:
        add(artist, title)
    return out[:6]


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
        if lines[mid][0] <= position + LEAD:
            lo = mid + 1
        else:
            hi = mid
    return lo - 1


def _words_at(lines, i, step):
    """The index of the first line with words from `i` on (`step` 1) or
    back (-1); -1 when there is none."""
    while 0 <= i < len(lines):
        if str(lines[i][1]).strip():
            return i
        i += step
    return -1


def around(lines, position):
    """(the line before, the line shown, the next line) at `position`, empty
    lines left out (1.2.10). An empty line ends the line before it: in a
    pause up to HOLD seconds that line stays; in a longer one "♪" shows.
    Before the first line nothing shows."""
    i = line_at(lines, position)
    if i < 0:
        n = _words_at(lines, 0, 1)
        return '', '', lines[n][1] if n >= 0 else ''
    j = i if str(lines[i][1]).strip() else -1
    if j < 0:
        n = _words_at(lines, i + 1, 1)
        if n >= 0 and lines[n][0] - lines[i][0] <= HOLD:
            j = _words_at(lines, i - 1, -1)
    if j < 0:
        b, n = _words_at(lines, i - 1, -1), _words_at(lines, i + 1, 1)
        return lines[b][1] if b >= 0 else '', '♪', lines[n][1] if n >= 0 else ''
    b, n = _words_at(lines, j - 1, -1), _words_at(lines, max(i, j) + 1, 1)
    return lines[b][1] if b >= 0 else '', lines[j][1], lines[n][1] if n >= 0 else ''


def line_shown(lines, position):
    """The line for the closed pill: '' before the first line and in a long
    pause (the title of the song shows then)."""
    now = around(lines, position)[1]
    return '' if now == '♪' else now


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
def _similar(a, b):
    a, b = _fold(a), _fold(b)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    if a in b or b in a:
        return 0.9
    return difflib.SequenceMatcher(None, a, b).ratio()


def _score(item, artist, title, duration):
    """How well an answer of LRCLIB fits the song (None: it does not).
    The length decides most (as LyricsMPRIS-Rust): within 2 s best, 5 s
    good, 15 s still; a music video with an intro up to 120 s only when the
    title is the same."""
    if not isinstance(item, dict) or item.get('instrumental'):
        return None
    if not (item.get('syncedLyrics') or item.get('plainLyrics')):
        return None
    t = _similar(item.get('trackName'), title)
    if t < 0.6:
        return None
    a = _similar(item.get('artistName'), artist) if artist else 0.5
    score = t * 2 + a + (2 if item.get('syncedLyrics') else 0)
    if duration:
        off = abs(float(item.get('duration') or 0) - duration)
        if off <= 2:
            score += 2
        elif off <= 5:
            score += 1
        elif off > 15 and not (t >= 0.9 and off <= 120 and item.get('syncedLyrics')):
            return None
        elif off > 15:
            score -= 1                        # a video: probably an intro
    return score


def _lrclib_pick(found, artist, title, duration):
    """The best search result, or None."""
    best, best_score = None, None
    for item in found if isinstance(found, list) else []:
        sc = _score(item, artist, title, duration)
        if sc is not None and (best_score is None or sc > best_score):
            best, best_score = item, sc
    return best


def _answer(url):
    """The JSON answer of LRCLIB; None for an error answer (404: not
    found); without any answer (offline) the error goes up."""
    try:
        return _http_json(url, timeout=6)
    except Exception as e:
        if getattr(e, 'code', None) is None:
            raise
        return None


def from_lrclib(artist, title, album='', duration=0.0):
    """The exact song (without the album first: players and browsers often
    name another one), then a search by title and artist, then by words."""
    item = None
    tries = []
    if artist:
        base = {'artist_name': artist, 'track_name': title}
        if duration:
            base['duration'] = int(round(duration))
        tries.append(dict(base))
        if album:
            tries.append(dict(base, album_name=album))
    for params in tries:
        got = _answer(f'{LRCLIB}/get?' + urllib.parse.urlencode(params))
        if _score(got, artist, title, duration) is not None:
            item = got
            break
    if item is None:
        queries = ([{'track_name': title, 'artist_name': artist}] if artist else []) + \
            [{'q': (artist + ' ' + title).strip()}]
        for query in queries:
            item = _lrclib_pick(_answer(f'{LRCLIB}/search?' + urllib.parse.urlencode(query)), artist, title, duration)
            if item:
                break
    if not item:
        return None
    lines = parse_lrc(item.get('syncedLyrics') or '')
    plain = str(item.get('plainLyrics') or '')
    if not lines and not plain:
        return None
    return {'lines': lines, 'plain': plain, 'source': 'LRCLIB',
            'artist': str(item.get('artistName') or artist), 'title': str(item.get('trackName') or title)}


# ---------------------------------------------------------------- NetEase Cloud Music (1.2.7)
def _netease_json(url, timeout=6):
    """The JSON answer of NetEase; None for an error answer; without any
    answer (offline) the error goes up."""
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) ' + USER_AGENT,
                                               'Referer': 'https://music.163.com/', 'Cookie': 'os=pc',
                                               'Accept': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = json.loads(r.read(3 * 1024 * 1024).decode('utf-8', 'replace'))
    except ValueError:
        return None
    except Exception as e:
        if getattr(e, 'code', None) is None:
            raise
        return None
    return data if isinstance(data, dict) and data.get('code', 200) == 200 else None


def _netease_score(song, artist, title, duration):
    """How well a song of a NetEase search fits (None: it does not)."""
    if not isinstance(song, dict) or not song.get('id'):
        return None
    names = song.get('ar') or song.get('artists') or []
    who = ', '.join(str(a.get('name') or '') for a in names if isinstance(a, dict))
    t = _similar(song.get('name'), title)
    if t < 0.6:
        return None
    a = max([_similar(a.get('name'), artist) for a in names if isinstance(a, dict)] + [_similar(who, artist)]) \
        if artist else 0.5
    score = t * 2 + a
    length = float(song.get('dt') or song.get('duration') or 0) / 1000.0
    if duration and length:
        off = abs(length - duration)
        if off <= 2:
            score += 2
        elif off <= 5:
            score += 1
        elif off > 15 and not (t >= 0.9 and off <= 120):
            return None
        elif off > 15:
            score -= 1
    return score


def netease_lines(text):
    """The timed lines of a NetEase LRC without credits and markers."""
    lines = []
    for t, words in parse_lrc(text):
        if not words or words.startswith('{') or _CREDIT.match(words):
            continue
        lines.append((t, words))
    if len(lines) <= 2 and any(_PURE_MUSIC.search(w) for _t, w in lines):
        return []
    return lines


def from_netease(artist, title, duration=0.0):
    """Search NetEase, then the lyrics of the best answers (at most 3)."""
    query = (title + ' ' + artist).strip()
    data = _netease_json(f'{NETEASE}/cloudsearch/pc?' + urllib.parse.urlencode({'s': query, 'type': 1, 'limit': 12,
                                                                                'offset': 0}))
    songs = ((data or {}).get('result') or {}).get('songs') or []
    ranked = []
    for song in songs:
        sc = _netease_score(song, artist, title, duration)
        if sc is not None:
            ranked.append((sc, song))
    ranked.sort(key=lambda x: -x[0])
    for _sc, song in ranked[:3]:
        got = _netease_json(f'{NETEASE}/song/lyric?' + urllib.parse.urlencode({'id': int(song['id']), 'lv': 1, 'kv': 1,
                                                                               'tv': -1}))
        text = str(((got or {}).get('lrc') or {}).get('lyric') or '')
        lines = netease_lines(text)
        if len(lines) >= 3:
            names = song.get('ar') or song.get('artists') or []
            return {'lines': lines, 'plain': '', 'source': 'NetEase Cloud Music',
                    'artist': ', '.join(str(a.get('name') or '') for a in names if isinstance(a, dict)) or artist,
                    'title': str(song.get('name') or title)}
    return None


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
        hours = float(data.get('hours', NOT_FOUND_HOURS) or NOT_FOUND_HOURS)
        if int(data.get('v', 0) or 0) >= CACHE_VERSION and time.time() - float(data.get('time', 0)) < hours * 3600:
            return data
        return None
    data['lines'] = [(float(t), str(w)) for t, w in data.get('lines', []) if isinstance(t, (int, float))]
    return data


def fetch(artist, title, album='', duration=0.0, server='', netease=True):
    """{'lines': [(seconds, text)], 'plain', 'source', 'offset'} of the song,
    {} when nothing was found, {'retry': True} when no server answered
    (offline: Eduka-Norra asks again later). Cached per song. 1.2.7:
    `netease` asks NetEase Cloud Music last."""
    if not str(title or '').strip():
        return {}
    have = cached(artist, title)
    if have is not None:
        return {} if have.get('none') else have
    offset = 0.0
    found = None
    state = {'reached': False, 'failed': False, 'failed_netease': False}
    deadline = time.monotonic() + FETCH_SECONDS

    def ask(fn, *args):
        """One lookup; an answer of the server counts as reached, no answer
        (or no time left) as failed."""
        miss = 'failed_netease' if fn is from_netease else 'failed'
        if time.monotonic() > deadline:
            state[miss] = True
            return None
        try:
            got = fn(*args)
            state['reached'] = True
            return got
        except Exception as e:
            if getattr(e, 'code', None) is None:
                state[miss] = True             # no answer: offline, slow or broken
            else:
                state['reached'] = True        # an error answer (404): the server is there
            return None

    tries = readings(artist, title)
    for base in lyrica_servers(server):
        for a, t in tries[:3]:
            found = ask(from_lyrica, base, a, t)
            if found:
                break
        if found:
            break
    if not found:
        for a, t in tries:
            found = ask(from_lrclib, a, t, album, duration)
            if found:
                break
    # Plain lyrics of LRCLIB do not run with the music: NetEase may have them timed.
    if netease and (not found or not found.get('lines')):
        for a, t in tries[:3]:
            timed = ask(from_netease, a, t, duration)
            if timed:
                found = timed
                break
    path = _cache_file(artist, title)
    if not found:
        if state['reached'] and not state['failed']:
            # Only NetEase did not answer (it is far, or closed on some
            # networks): "not found" for an hour, not twelve.
            _write(path, {'none': True, 'time': time.time(), 'v': CACHE_VERSION,
                          'hours': 1 if state['failed_netease'] else NOT_FOUND_HOURS})
            return {}
        return {'retry': True}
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
