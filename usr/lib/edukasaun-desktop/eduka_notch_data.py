#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The data and the rules of Eduka-Norra's modules (no Qt here).

  * to-dos with due times typed in everyday words (English, Tetun,
    Portuguese and Indonesian), repeating to-dos and snoozing
  * notes and flashcards ("question :: answer" lines)
  * calendars: Eduka-Desktop's agenda (the one of the Action Center) and
    iCalendar (.ics) files or links, with weekly and daily repetitions
  * the world clock, the currency converter ("50rb", "1,5jt", "2k") with
    the daily rates of the European Central Bank (Frankfurter, only when
    switched on), synced lyrics (LRCLIB, only when switched on), radio
    stations (Radio Browser, only when searched)
  * screen time per day and per program, the idle time of the keyboard and
    the mouse, the temperature of the processor
  * a backup of everything Eduka-Norra keeps, and its restore

Everything stays in ~/.config/eduka-desktop/notch and
~/.cache/eduka-desktop/notch. The network is used only for the parts the
user switches on (lyrics, rates, radio, calendar links, AI).
"""
import calendar
import datetime as dt
import hashlib
import json
import os
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

try:
    from zoneinfo import ZoneInfo
except Exception:                       # pragma: no cover
    ZoneInfo = None

CONFIG_DIR = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'eduka-desktop'/'notch'
CACHE_DIR = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-desktop'/'notch'
USER_AGENT = 'Eduka-Norra/1.2.10 (Edukasaun Desktop Suite; https://www.edukasaunos.tl)'
FILES = {k: CONFIG_DIR/f'{k}.json' for k in ('todo', 'shelf', 'notes', 'bookmarks', 'radio', 'health', 'screentime',
                                              'grabbed', 'chat', 'buddy', 'radio_last', 'translate')}


def read_json(path, default):
    try:
        data = json.loads(Path(path).read_text(encoding='utf-8'))
        return data if isinstance(data, type(default)) else default
    except Exception:
        return default


def write_json(path, data):
    try:
        path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + '.tmp')
        tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        os.replace(tmp, path)
        return True
    except OSError:
        return False


KEY_FILE = CONFIG_DIR/'claude-api-key'


def read_key():
    """The Claude API key of this account ('' when none). It is kept in a
    file only the account can read, never in panel.json or in a backup."""
    try:
        return KEY_FILE.read_text(encoding='utf-8').strip()[:400]
    except OSError:
        return ''


def write_key(value):
    value = ''.join(str(value or '').split())[:400]
    try:
        if not value:
            KEY_FILE.unlink(missing_ok=True)
            return True
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        tmp = KEY_FILE.with_name(KEY_FILE.name + '.tmp')
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, 'O_NOFOLLOW', 0), 0o600)
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            f.write(value + '\n')
        os.chmod(tmp, 0o600)
        os.replace(tmp, KEY_FILE)
        return True
    except OSError:
        return False


def load(kind, default):
    if kind == 'notes':
        return read_notes()
    return read_json(FILES[kind], default)


def save(kind, data):
    if kind == 'notes':
        return save_notes(data)
    return write_json(FILES[kind], data)


# 1.2.7 (Eduka-Norra): the notes are files of their own, one Markdown file
# per note in ~/.config/eduka-norra/notes (they can be opened, copied and
# backed up with any program); the notes.json of Eduka-Notch moves there once.
NORRA_DIR = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home()/'.config')/'eduka-norra'
NOTES_DIR = NORRA_DIR/'notes'


def _note_file(note_id):
    safe = re.sub(r'[^A-Za-z0-9_-]', '', str(note_id))[:40]
    if not safe:
        safe = hashlib.sha1(str(note_id).encode('utf-8')).hexdigest()[:16]
    return NOTES_DIR/f'{safe}.md'


def _migrate_notes():
    old = FILES['notes']
    if NOTES_DIR.is_dir() or not old.is_file():
        return
    notes = [n for n in read_json(old, []) if isinstance(n, dict)]
    now = time.time()
    clean = [{'id': str(n.get('id') or f'n{int(now)}{i}'), 'text': str(n.get('text', '')),
              'time': float(n.get('time', 0) or 0) or now - i} for i, n in enumerate(notes)]
    if save_notes(clean):
        try:
            old.rename(old.with_name('notes.json.moved-to-eduka-norra'))
        except OSError:
            pass


def read_notes():
    """[{'id', 'text', 'time'}], the newest first."""
    _migrate_notes()
    out = []
    try:
        files = list(NOTES_DIR.glob('*.md'))
    except OSError:
        files = []
    for f in files:
        try:
            out.append({'id': f.stem, 'text': f.read_text(encoding='utf-8')[:20000], 'time': f.stat().st_mtime})
        except OSError:
            continue
    out.sort(key=lambda n: -n['time'])
    return out[:200]


def save_notes(notes):
    """Write the notes (one file each) and remove the files of deleted ones."""
    try:
        NOTES_DIR.mkdir(parents=True, exist_ok=True)
    except OSError:
        return False
    keep = set()
    ok = True
    for n in notes if isinstance(notes, list) else []:
        if not isinstance(n, dict):
            continue
        path = _note_file(n.get('id') or time.time())
        keep.add(path.name)
        text = str(n.get('text', ''))[:20000]
        try:
            if not path.is_file() or path.read_text(encoding='utf-8') != text:
                tmp = path.with_name(path.name + '.tmp')
                tmp.write_text(text, encoding='utf-8'); os.replace(tmp, path)
            stamp = float(n.get('time', 0) or 0)
            if stamp > 0:
                os.utime(path, (stamp, stamp))
        except OSError:
            ok = False
    try:
        for f in NOTES_DIR.glob('*.md'):
            if f.name not in keep:
                f.unlink()
    except OSError:
        ok = False
    return ok


def fold(text):
    """Lower case without accents ("amanhã" → "amanha")."""
    text = unicodedata.normalize('NFKD', str(text).lower())
    return ''.join(c for c in text if not unicodedata.combining(c))


def http_json(url, timeout=8, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=dict({'User-Agent': USER_AGENT, 'Accept': 'application/json'},
                                                              **(headers or {})))
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read(4 * 1024 * 1024).decode('utf-8', 'replace'))


# ---------------------------------------------------------------- to-dos
WEEKDAYS = {}
for _i, _names in enumerate((('monday', 'senin', 'segunda', 'segunda-feira'),
                             ('tuesday', 'selasa', 'terca', 'terca-feira', 'tersa'),
                             ('wednesday', 'rabu', 'quarta', 'quarta-feira', 'kuarta'),
                             ('thursday', 'kamis', 'quinta', 'quinta-feira', 'kinta'),
                             ('friday', 'jumat', "jum'at", 'sexta', 'sexta-feira', 'sesta'),
                             ('saturday', 'sabtu', 'sabado', 'sabadu'),
                             ('sunday', 'minggu', 'domingo', 'domingu'))):
    for _n in _names:
        WEEKDAYS[_n] = _i
_WD = '|'.join(sorted((re.escape(k) for k in WEEKDAYS), key=len, reverse=True))
DAY_WORDS = {0: ('today', 'tonight', 'hari ini', 'malam ini', 'hoje', 'esta noite', 'ohin', 'ohin kalan'),
             1: ('tomorrow', 'besok', 'amanha', 'aban'),
             2: ('day after tomorrow', 'lusa', 'depois de amanha', 'bainrua')}
NIGHT_WORDS = ('tonight', 'malam ini', 'esta noite', 'ohin kalan')
_DAYS = '|'.join(sorted((re.escape(w) for ws in DAY_WORDS.values() for w in ws), key=len, reverse=True))
EVENING = ('sore', 'malam', 'da tarde', 'da noite', 'lokraik', 'kalan')
MORNING = ('pagi', 'da manha', 'dader')
_EVERY = r'(?:every|setiap|tiap|todas? as?|toda|todos os|kada)'
REPEATS = (
    (r'\b' + _EVERY + r'\s+hari\s+(' + _WD + r')\b', 'weekday'),
    (r'\b(every week|weekly|setiap minggu|tiap minggu|todas as semanas|toda semana|semanalmente|kada semana)\b', 'week'),
    (r'\b(every ?day|daily|setiap hari|tiap hari|todos os dias|diariamente|kada loron|loron-loron)\b', 'day'),
    (r'\b(every weekday|on weekdays|hari kerja|dias uteis|loron servisu)\b', 'weekdays'),
    (r'\b' + _EVERY + r'\s+(' + _WD + r')s?\b', 'weekday'),
)
RELATIVE = (re.compile(r'\b(?:in|dalam|em|daqui a|iha)\s+(\d{1,3})\s*(min|mins|minutes?|menit|minutos?|minutu|h|hrs?|hours?'
                       r'|jam|horas?|oras)\b'),
            re.compile(r'\b(\d{1,3})\s*(menit|jam)\s+lagi\b'),
            re.compile(r'\b(minutu|oras)\s+(\d{1,3})\s+tan\b'))
TIME_RE = re.compile(r'\b(?:(at|jam|pukul|as|a|tuku|oras)\s+)?(\d{1,2})(?:[:.h](\d{2}))?(?!\d)(?:\s*(am|pm|h)\b)?'
                     r'(\s+(?:pagi|siang|sore|malam|da manha|da tarde|da noite|dader|lokraik|kalan)\b)?')


def _clean(text):
    return re.sub(r'\s{2,}', ' ', re.sub(r'\s+([,.;!?])', r'\1', text)).strip(' ,;-')


def parse_task(text, now=None):
    """('Maths homework', '2026-12-01 14:00', 'week') from
    'Maths homework tomorrow 2pm every week'. The due time is
    'YYYY-MM-DD HH:MM', 'YYYY-MM-DD' (all day) or ''."""
    now = now or dt.datetime.now()
    raw = ' '.join(str(text).split())
    low = fold(raw)
    spans = []

    def free(m):
        return not any(a < m.end() and m.start() < b for a, b in spans)

    repeat = ''
    for pattern, kind in REPEATS:
        m = re.search(pattern, low)
        if m:
            spans.append(m.span())
            repeat = kind if kind != 'weekday' else f'weekday:{WEEKDAYS[m.group(1)]}'
            break
    day = None; minute_of_day = None; relative = None
    for rx in RELATIVE:
        m = rx.search(low)
        if m and free(m):
            spans.append(m.span())
            number = int(next(g for g in m.groups() if g.isdigit()))
            unit = next(g for g in m.groups() if not g.isdigit())
            relative = dt.timedelta(hours=number) if unit.startswith(('h', 'jam', 'hora', 'oras')) else dt.timedelta(minutes=number)
            break
    for m in re.finditer(r'\b(' + _DAYS + r')\b', low):
        if free(m):
            spans.append(m.span())
            word = m.group(1)
            day = next(k for k, ws in DAY_WORDS.items() if word in ws)
            if word in NIGHT_WORDS:
                minute_of_day = 19 * 60
            break
    if day is None:
        for m in re.finditer(r'\b(?:(?:on|pada|hari|na|iha)\s+)?(' + _WD + r')\b', low):
            if free(m):
                spans.append(m.span())
                day = ((WEEKDAYS[m.group(1)] - now.weekday()) % 7) or 7
                break
    if day is None and repeat.startswith('weekday'):
        day = (int(repeat.split(':')[1]) - now.weekday()) % 7
    for m in TIME_RE.finditer(low):
        lead, hour, minute, suffix, part = m.groups()
        if not free(m) or not (lead or minute or suffix or part):
            continue                        # a number alone is not a time
        hour = int(hour); minute = int(minute or 0)
        part = (part or '').strip()
        if (suffix == 'pm' or part in EVENING) and hour < 12:
            hour += 12
        elif (suffix == 'am' or part in MORNING) and hour == 12:
            hour = 0
        if hour < 24 and minute < 60:
            spans.append(m.span())
            minute_of_day = hour * 60 + minute
            break
    keep = list(raw)
    for a, b in spans:
        for i in range(a, min(b, len(keep))):
            keep[i] = ' '
    words = _clean(''.join(keep)) or raw
    due = ''
    if relative is not None:
        due = (now + relative).strftime('%Y-%m-%d %H:%M')
    elif day is not None or minute_of_day is not None:
        date = now.date() + dt.timedelta(days=day or 0)
        if minute_of_day is not None:
            when = dt.datetime.combine(date, dt.time(minute_of_day // 60, minute_of_day % 60))
            if day is None and when <= now:
                when += dt.timedelta(days=1)
            due = when.strftime('%Y-%m-%d %H:%M')
        else:
            due = date.strftime('%Y-%m-%d')
    elif repeat in ('day', 'weekdays', 'week'):
        due = now.date().strftime('%Y-%m-%d')
    return words, due, repeat


def due_datetime(due):
    """The datetime of a due text (all-day to-dos: the end of that day)."""
    try:
        if len(due) == 10:
            return dt.datetime.strptime(due, '%Y-%m-%d') + dt.timedelta(hours=23, minutes=59)
        return dt.datetime.strptime(due, '%Y-%m-%d %H:%M')
    except (TypeError, ValueError):
        return None


def next_due(due, repeat):
    """The next due time of a repeating to-do after it was ticked off."""
    when = due_datetime(due)
    if when is None or not repeat:
        return ''
    step = {'day': 1, 'week': 7}.get(repeat)
    nxt = when + dt.timedelta(days=step or 1)
    if repeat == 'weekdays':
        while nxt.weekday() >= 5:
            nxt += dt.timedelta(days=1)
    elif repeat.startswith('weekday:'):
        nxt = when + dt.timedelta(days=7)
    return nxt.strftime('%Y-%m-%d' if len(due) == 10 else '%Y-%m-%d %H:%M')


def snooze(due, minutes, now=None):
    now = now or dt.datetime.now()
    base = max(now, due_datetime(due) or now)
    return (base + dt.timedelta(minutes=minutes)).strftime('%Y-%m-%d %H:%M')


def due_text(due, now=None, tr=lambda s: s, fmt_date=None):
    """'14:00', 'tomorrow 9:30', 'Mon 1 Dec' or '' for the list of to-dos;
    fmt_date(date) writes a later date in the language of the desktop."""
    when = due_datetime(due)
    if when is None:
        return ''
    now = now or dt.datetime.now()
    days = (when.date() - now.date()).days
    clock = '' if len(due) == 10 else when.strftime('%H:%M')
    if days == 0:
        return clock or tr('today')
    if days == 1:
        return (tr('tomorrow') + ' ' + clock).strip()
    if days < 0:
        return tr('late')
    day = fmt_date(when.date()) if fmt_date else when.strftime('%a %d %b')
    return (day + ' ' + clock).strip()


def read_todos():
    out = []
    for i in load('todo', []):
        if isinstance(i, dict) and str(i.get('text', '')).strip():
            out.append({'text': str(i['text'])[:200], 'done': bool(i.get('done')), 'due': str(i.get('due') or '')[:16],
                        'repeat': str(i.get('repeat') or '')[:12], 'fired': str(i.get('fired') or '')[:16]})
    return out[:150]


def save_todos(items):
    return save('todo', items[:150])


def next_todo(items, now=None):
    """The to-do that is due first (open ones), or None."""
    now = now or dt.datetime.now()
    timed = [(due_datetime(t['due']), t) for t in items if not t['done'] and t['due']]
    timed = [(w, t) for w, t in timed if w is not None]
    if timed:
        return min(timed, key=lambda x: x[0])[1]
    return next((t for t in items if not t['done']), None)


# ---------------------------------------------------------------- notes and flashcards
def note_title(text):
    line = next((l.strip() for l in str(text).splitlines() if l.strip()), '')
    return line[:60]


def parse_cards(text):
    """Flashcards from 'question :: answer' lines."""
    cards = []
    for line in str(text).splitlines():
        if '::' in line:
            q, a = line.split('::', 1)
            if q.strip() and a.strip():
                cards.append((q.strip(), a.strip()))
    return cards


# ---------------------------------------------------------------- calendars
def _ics_lines(text):
    out = []
    for line in str(text).replace('\r\n', '\n').replace('\r', '\n').split('\n'):
        if line[:1] in (' ', '\t') and out:
            out[-1] += line[1:]
        elif line:
            out.append(line)
    return out


def _ics_value(v):
    return v.replace('\\n', '\n').replace('\\N', '\n').replace('\\,', ',').replace('\\;', ';').replace('\\\\', '\\')


def _ics_time(value, params, local_zone):
    """A datetime in the local zone, or a date for all-day events."""
    value = value.strip()
    if 'VALUE=DATE' in params.upper() or re.fullmatch(r'\d{8}', value):
        return dt.date(int(value[:4]), int(value[4:6]), int(value[6:8]))
    m = re.fullmatch(r'(\d{8})T(\d{4})(\d{2})?(Z?)', value)
    if not m:
        return None
    d, hm, s, z = m.group(1), m.group(2), m.group(3) or '00', m.group(4)
    naive = dt.datetime(int(d[:4]), int(d[4:6]), int(d[6:8]), int(hm[:2]), int(hm[2:]), int(s))
    zone = None
    if z:
        zone = dt.timezone.utc
    else:
        tzid = re.search(r'TZID=([^;:]+)', params)
        if tzid and ZoneInfo is not None:
            try:
                zone = ZoneInfo(tzid.group(1).strip('"'))
            except Exception:
                zone = None
    if zone is None:
        return naive
    return naive.replace(tzinfo=zone).astimezone(local_zone).replace(tzinfo=None)


def parse_ics(text, local_zone=None):
    """Events of an iCalendar file: start, end, title, place, url, rule."""
    local_zone = local_zone or dt.datetime.now().astimezone().tzinfo
    events, cur = [], None
    for line in _ics_lines(text):
        if line.upper() == 'BEGIN:VEVENT':
            cur = {}
        elif line.upper() == 'END:VEVENT' and cur is not None:
            if cur.get('start') is not None:
                if cur.get('end') is None:
                    cur['end'] = cur['start'] + (dt.timedelta(days=1) if not isinstance(cur['start'], dt.datetime)
                                                 else dt.timedelta(hours=1))
                events.append(cur)
            cur = None
        elif cur is not None and ':' in line:
            head, value = line.split(':', 1)
            name, _, params = head.partition(';')
            name = name.upper()
            if name == 'DTSTART':
                cur['start'] = _ics_time(value, params, local_zone)
            elif name == 'DTEND':
                cur['end'] = _ics_time(value, params, local_zone)
            elif name == 'SUMMARY':
                cur['title'] = _ics_value(value)[:120]
            elif name == 'LOCATION':
                cur['place'] = _ics_value(value)[:120]
            elif name in ('URL',) or (name == 'DESCRIPTION' and 'url' not in cur):
                link = re.search(r'https?://\S+', _ics_value(value))
                if link:
                    cur['url'] = link.group(0).rstrip('>),.')
            elif name == 'RRULE':
                cur['rule'] = dict(p.split('=', 1) for p in value.split(';') if '=' in p)
    return events


def _day(value):
    return value.date() if isinstance(value, dt.datetime) else value


def occurrences(events, first, last):
    """(start, end, event) between two dates (inclusive), repetitions too."""
    out = []
    codes = {'MO': 0, 'TU': 1, 'WE': 2, 'TH': 3, 'FR': 4, 'SA': 5, 'SU': 6}
    for e in events:
        start, end = e['start'], e['end']
        length = end - start
        rule = e.get('rule') or {}
        freq = rule.get('FREQ', '').upper()
        if freq not in ('DAILY', 'WEEKLY'):
            if first <= _day(start) <= last:
                out.append((start, end, e))
            continue
        interval = max(1, int(rule.get('INTERVAL', '1') or 1))
        count = int(rule['COUNT']) if rule.get('COUNT', '').isdigit() else None
        until = None
        if rule.get('UNTIL'):
            u = re.match(r'(\d{8})', rule['UNTIL'])
            if u:
                until = dt.date(int(u.group(1)[:4]), int(u.group(1)[4:6]), int(u.group(1)[6:8]))
        days = [codes[d[-2:]] for d in rule.get('BYDAY', '').split(',') if d[-2:] in codes] if freq == 'WEEKLY' else []
        if freq == 'WEEKLY' and not days:
            days = [_day(start).weekday()]
        n = 0
        day = _day(start)
        while day <= last and (until is None or day <= until) and (count is None or n < count):
            if freq == 'DAILY':
                ok = (day - _day(start)).days % interval == 0
            else:
                ok = day.weekday() in days and ((day - _day(start)).days // 7) % interval == 0
            if ok:
                n += 1
                if day >= first:
                    s = dt.datetime.combine(day, start.time()) if isinstance(start, dt.datetime) else day
                    out.append((s, s + length, e))
            day += dt.timedelta(days=1)
    return sorted(out, key=lambda x: (_day(x[0]), x[0] if isinstance(x[0], dt.datetime) else dt.datetime.min))


def ics_cache(source):
    return CACHE_DIR/'calendars'/(hashlib.sha1(source.encode('utf-8')).hexdigest()[:16] + '.ics')


def fetch_ics(source, max_age=1800):
    """The text of a calendar file or link (links are fetched at most every
    30 minutes and kept for when the computer is offline)."""
    source = source.strip()
    if source.startswith('webcal://'):
        source = 'https://' + source[len('webcal://'):]
    if source.startswith('/'):
        try:
            return Path(source).read_text(encoding='utf-8', errors='replace')[:4_000_000]
        except OSError:
            return ''
    if not source.startswith(('https://', 'http://')):
        return ''
    cache = ics_cache(source)
    try:
        if time.time() - cache.stat().st_mtime < max_age:
            return cache.read_text(encoding='utf-8', errors='replace')
    except OSError:
        pass
    try:
        req = urllib.request.Request(source, headers={'User-Agent': USER_AGENT})
        with urllib.request.urlopen(req, timeout=12) as r:
            text = r.read(4_000_000).decode('utf-8', 'replace')
        if 'BEGIN:VCALENDAR' in text:
            cache.parent.mkdir(parents=True, exist_ok=True); cache.write_text(text, encoding='utf-8')
            return text
    except Exception:
        pass
    try:
        return cache.read_text(encoding='utf-8', errors='replace')
    except OSError:
        return ''


def agenda_events(items):
    """Eduka-Desktop's agenda (Action Center) as calendar events."""
    out = []
    for e in items:
        try:
            day = dt.datetime.strptime(e['date'], '%Y-%m-%d').date()
        except (KeyError, ValueError):
            continue
        if e.get('time'):
            h, m = map(int, e['time'].split(':'))
            start = dt.datetime.combine(day, dt.time(h, m))
            out.append({'start': start, 'end': start + dt.timedelta(minutes=45), 'title': e.get('text', ''),
                        'agenda': e.get('id', '')})
        else:
            out.append({'start': day, 'end': day + dt.timedelta(days=1), 'title': e.get('text', ''), 'agenda': e.get('id', '')})
    return out


# ---------------------------------------------------------------- world clock
CITIES = (('Dili', 'Asia/Dili'), ('Baucau', 'Asia/Dili'), ('Jakarta', 'Asia/Jakarta'), ('Kupang', 'Asia/Makassar'),
          ('Denpasar', 'Asia/Makassar'), ('Darwin', 'Australia/Darwin'), ('Sydney', 'Australia/Sydney'),
          ('Melbourne', 'Australia/Melbourne'), ('Perth', 'Australia/Perth'), ('Auckland', 'Pacific/Auckland'),
          ('Manila', 'Asia/Manila'), ('Singapore', 'Asia/Singapore'), ('Kuala Lumpur', 'Asia/Kuala_Lumpur'),
          ('Bangkok', 'Asia/Bangkok'), ('Hanoi', 'Asia/Ho_Chi_Minh'), ('Beijing', 'Asia/Shanghai'),
          ('Hong Kong', 'Asia/Hong_Kong'), ('Macau', 'Asia/Macau'), ('Seoul', 'Asia/Seoul'), ('Tokyo', 'Asia/Tokyo'),
          ('New Delhi', 'Asia/Kolkata'), ('Dubai', 'Asia/Dubai'), ('Nairobi', 'Africa/Nairobi'),
          ('Maputo', 'Africa/Maputo'), ('Luanda', 'Africa/Luanda'), ('Praia', 'Atlantic/Cape_Verde'),
          ('Bissau', 'Africa/Bissau'), ('São Tomé', 'Africa/Sao_Tome'), ('Lisbon', 'Europe/Lisbon'),
          ('London', 'Europe/London'), ('Paris', 'Europe/Paris'), ('Berlin', 'Europe/Berlin'),
          ('Rome', 'Europe/Rome'), ('Madrid', 'Europe/Madrid'), ('Brasília', 'America/Sao_Paulo'),
          ('New York', 'America/New_York'), ('Washington', 'America/New_York'), ('Los Angeles', 'America/Los_Angeles'),
          ('Havana', 'America/Havana'), ('UTC', 'UTC'))
DEFAULT_PLACES = [['Dili', 'Asia/Dili'], ['Jakarta', 'Asia/Jakarta'], ['Lisbon', 'Europe/Lisbon'], ['Sydney', 'Australia/Sydney']]


def zone_now(zone, at=None):
    at = at or dt.datetime.now().astimezone()
    if ZoneInfo is None:
        return at
    try:
        return at.astimezone(ZoneInfo(zone))
    except Exception:
        return at


def zone_difference(zone, at=None):
    """Hours from here to there ('+0', '-8', '+5.5')."""
    at = at or dt.datetime.now().astimezone()
    there = zone_now(zone, at).utcoffset() or dt.timedelta()
    here = at.utcoffset() or dt.timedelta()
    hours = (there - here).total_seconds() / 3600
    return ('+' if hours >= 0 else '-') + (f'{abs(hours):g}')


def clean_places(places, fallback=True, most=8):
    """[[name, zone]] checked; an empty list gives the default places unless
    `fallback` is False (1.2.10: the Dashboard may show none)."""
    out = []
    for p in places if isinstance(places, list) else []:
        if isinstance(p, (list, tuple)) and len(p) == 2 and str(p[0]).strip() and str(p[1]).strip():
            place = [str(p[0]).strip()[:30], str(p[1]).strip()[:40]]
            if place not in out:
                out.append(place)
    out = out[:most]
    return out or ([list(p) for p in DEFAULT_PLACES] if fallback else [])


# ---------------------------------------------------------------- currency
CURRENCIES = (('USD', 'US dollar'), ('IDR', 'Indonesian rupiah'), ('AUD', 'Australian dollar'), ('EUR', 'Euro'),
              ('SGD', 'Singapore dollar'), ('CNY', 'Chinese yuan'), ('JPY', 'Japanese yen'), ('PHP', 'Philippine peso'),
              ('MYR', 'Malaysian ringgit'), ('THB', 'Thai baht'), ('NZD', 'New Zealand dollar'), ('GBP', 'British pound'),
              ('KRW', 'South Korean won'), ('INR', 'Indian rupee'), ('HKD', 'Hong Kong dollar'), ('BRL', 'Brazilian real'),
              ('CHF', 'Swiss franc'), ('CAD', 'Canadian dollar'))
MULTIPLIERS = (('miliar', 1e9), ('milyar', 1e9), ('bn', 1e9), ('billion', 1e9), ('juta', 1e6), ('jt', 1e6),
               ('million', 1e6), ('milhoes', 1e6), ('milhao', 1e6), ('mio', 1e6), ('mn', 1e6), ('m', 1e6),
               ('ribu', 1e3), ('rebu', 1e3), ('rb', 1e3), ('mil', 1e3), ('k', 1e3), ('rihun', 1e3))
RATES_FILE = CACHE_DIR/'rates.json'


def parse_amount(text):
    """50rb → 50000, 1,5jt → 1500000, 2k → 2000, 1.500.000 → 1500000."""
    t = fold(text).replace(' ', '')
    t = re.sub(r'^(rp\.?|us\$|\$|usd|idr|aud|eur)', '', t)
    m = re.fullmatch(r'([0-9][0-9.,]*)([a-z]*)', t)
    if not m:
        return None
    num, word = m.groups()
    mult = 1.0
    if word:
        mult = dict(MULTIPLIERS).get(word)
        if mult is None:
            return None
    if re.fullmatch(r'\d{1,3}([.,]\d{3}){2,}', num):
        num = re.sub(r'[.,]', '', num)                       # 1.500.000 / 1,500,000
    elif re.fullmatch(r'\d{1,3}[.,]\d{3}', num) and mult == 1.0:
        num = num.replace('.', '').replace(',', '')         # 1.500 = 1500 (money)
    elif ',' in num and '.' in num:
        num = num.replace('.', '').replace(',', '.') if num.rfind(',') > num.rfind('.') else num.replace(',', '')
    else:
        num = num.replace(',', '.')
    try:
        return float(num) * mult
    except ValueError:
        return None


def read_rates():
    data = read_json(RATES_FILE, {})
    return data if isinstance(data.get('rates'), dict) and data.get('base') else {}


def fetch_rates(base='USD'):
    """Daily reference rates of the European Central Bank (Frankfurter);
    kept for the days without internet."""
    for url in ('https://api.frankfurter.dev/v1/latest?base=' + base, 'https://api.frankfurter.app/latest?from=' + base):
        try:
            data = http_json(url, timeout=8)
        except Exception:
            continue
        if isinstance(data.get('rates'), dict):
            out = {'base': data.get('base', base), 'date': str(data.get('date', '')), 'rates': data['rates'],
                   'fetched': time.time()}
            out['rates'][out['base']] = 1.0
            write_json(RATES_FILE, out)
            return out
    return read_rates()


def convert(amount, src, dst, rates):
    r = (rates or {}).get('rates') or {}
    if src == dst:
        return amount
    if src not in r or dst not in r or not r[src]:
        return None
    return amount / float(r[src]) * float(r[dst])


def money(value, code, lang='en'):
    digits = 0 if code in ('IDR', 'JPY', 'KRW') else 2
    text = f'{value:,.{digits}f}'
    if lang in ('id', 'pt', 'tet', 'pt_BR'):
        text = text.replace(',', '\x00').replace('.', ',').replace('\x00', '.')
    return f'{text} {code}'


# ---------------------------------------------------------------- lyrics
def parse_lrc(text):
    lines = []
    for raw in str(text).splitlines():
        tags = re.findall(r'\[(\d{1,3}):(\d{2})(?:[.:](\d{1,3}))?\]', raw)
        words = re.sub(r'\[[^\]]*\]', '', raw).strip()
        for mm, ss, frac in tags:
            t = int(mm) * 60 + int(ss) + (int(frac) / (10 ** len(frac)) if frac else 0)
            lines.append((t, words))
    return sorted(lines)


def line_at(lines, position):
    """Index of the line sung at `position` seconds (-1 before the first)."""
    idx = -1
    for i, (t, _w) in enumerate(lines):
        if t <= position + 0.15:
            idx = i
        else:
            break
    return idx


def fetch_lyrics(artist, title, album='', duration=0):
    """Synced lyrics from LRCLIB (only when switched on); cached."""
    key = hashlib.sha1(f'{artist}|{title}'.lower().encode('utf-8')).hexdigest()[:16]
    cache = CACHE_DIR/'lyrics'/f'{key}.json'
    data = read_json(cache, {})
    if data:
        return data
    params = {'artist_name': artist, 'track_name': title}
    if album:
        params['album_name'] = album
    if duration:
        params['duration'] = int(duration)
    found = {}
    try:
        found = http_json('https://lrclib.net/api/get?' + urllib.parse.urlencode(params), timeout=8)
    except Exception:
        try:
            res = http_json('https://lrclib.net/api/search?' + urllib.parse.urlencode({'artist_name': artist,
                                                                                       'track_name': title}), timeout=8)
            found = res[0] if isinstance(res, list) and res else {}
        except Exception:
            found = {}
    out = {'synced': str(found.get('syncedLyrics') or ''), 'plain': str(found.get('plainLyrics') or '')}
    if out['synced'] or out['plain']:
        write_json(cache, out)
    return out


# ---------------------------------------------------------------- radio
def search_stations(words='', country='', limit=40):
    """Stations of Radio Browser (radio-browser.info)."""
    params = {'limit': limit, 'hidebroken': 'true', 'order': 'clickcount', 'reverse': 'true'}
    if words:
        params['name'] = words
    if country:
        params['countrycode'] = country
    data = http_json('https://all.api.radio-browser.info/json/stations/search?' + urllib.parse.urlencode(params), timeout=10)
    out = []
    for s in data if isinstance(data, list) else []:
        url = str(s.get('url_resolved') or s.get('url') or '')
        if url.startswith(('http://', 'https://')):
            out.append({'name': str(s.get('name', '')).strip()[:80] or url, 'url': url,
                        'country': str(s.get('countrycode', ''))[:4], 'tags': str(s.get('tags', ''))[:80]})
    return out


def radio_player():
    """A program that plays a stream without a window."""
    import shutil
    for cmd in (['mpv', '--no-video', '--really-quiet', '--volume=80'], ['cvlc', '--intf', 'dummy', '--quiet'],
                ['ffplay', '-nodisp', '-loglevel', 'quiet'], ['mplayer', '-really-quiet', '-novideo']):
        if shutil.which(cmd[0]):
            return cmd
    return None


# ---------------------------------------------------------------- screen time
def screen_time():
    data = load('screentime', {})
    return data if isinstance(data, dict) else {}


def add_screen_time(seconds, program='', when=None):
    when = when or dt.date.today()
    data = screen_time()
    day = data.setdefault(when.isoformat(), {'total': 0, 'apps': {}})
    day['total'] = int(day.get('total', 0)) + int(seconds)
    if program:
        apps = day.setdefault('apps', {})
        apps[program[:40]] = int(apps.get(program[:40], 0)) + int(seconds)
    for key in sorted(data)[:-30]:
        data.pop(key, None)
    save('screentime', data)
    return data


def duration_text(seconds, tr=lambda s: s):
    minutes = int(seconds) // 60
    if minutes < 60:
        return tr('{n} min').replace('{n}', str(minutes))
    return tr('{h} h {m} min').replace('{h}', str(minutes // 60)).replace('{m}', str(minutes % 60))


# ---------------------------------------------------------------- the computer
def idle_seconds():
    """Seconds since the last key press or mouse move (X11), or None."""
    try:
        import ctypes
        import ctypes.util

        class Info(ctypes.Structure):
            _fields_ = [('window', ctypes.c_ulong), ('state', ctypes.c_int), ('kind', ctypes.c_int),
                        ('til_or_since', ctypes.c_ulong), ('idle', ctypes.c_ulong), ('eventMask', ctypes.c_ulong)]
        x11 = ctypes.cdll.LoadLibrary(ctypes.util.find_library('X11') or 'libX11.so.6')
        xss = ctypes.cdll.LoadLibrary(ctypes.util.find_library('Xss') or 'libXss.so.1')
        x11.XOpenDisplay.restype = ctypes.c_void_p
        x11.XDefaultRootWindow.restype = ctypes.c_ulong
        x11.XDefaultRootWindow.argtypes = [ctypes.c_void_p]
        x11.XCloseDisplay.argtypes = [ctypes.c_void_p]
        xss.XScreenSaverAllocInfo.restype = ctypes.POINTER(Info)
        xss.XScreenSaverQueryInfo.argtypes = [ctypes.c_void_p, ctypes.c_ulong, ctypes.POINTER(Info)]
        display = x11.XOpenDisplay(None)
        if not display:
            return None
        try:
            info = xss.XScreenSaverAllocInfo()
            xss.XScreenSaverQueryInfo(display, x11.XDefaultRootWindow(display), info)
            idle = info.contents.idle / 1000.0
            x11.XFree(info)
            return idle
        finally:
            x11.XCloseDisplay(display)
    except Exception:
        return None


def cpu_temperature():
    """The processor temperature in °C, or None."""
    best = None
    try:
        for hw in Path('/sys/class/hwmon').iterdir():
            name = (hw/'name').read_text().strip() if (hw/'name').exists() else ''
            if name not in ('coretemp', 'k10temp', 'zenpower', 'cpu_thermal', 'acpitz', 'soc_thermal'):
                continue
            for f in hw.glob('temp*_input'):
                try:
                    v = int(f.read_text().strip()) / 1000
                except (OSError, ValueError):
                    continue
                if 0 < v < 130:
                    best = max(best or 0, v)
            if best:
                return best
    except OSError:
        pass
    try:
        for zone in Path('/sys/class/thermal').glob('thermal_zone*'):
            kind = (zone/'type').read_text().strip().lower()
            if any(k in kind for k in ('x86_pkg', 'cpu', 'soc', 'acpitz')):
                v = int((zone/'temp').read_text().strip()) / 1000
                if 0 < v < 130:
                    best = max(best or 0, v)
    except (OSError, ValueError):
        pass
    return best


def cpu_times():
    try:
        with open('/proc/stat', encoding='ascii') as f:
            vals = [int(v) for v in f.readline().split()[1:]]
        return sum(vals), vals[3] + (vals[4] if len(vals) > 4 else 0)
    except Exception:
        return None


def memory_use():
    info = {}
    try:
        with open('/proc/meminfo', encoding='ascii') as f:
            for line in f:
                k, v = line.split(':', 1)
                info[k] = int(v.split()[0])
    except Exception:
        return None
    total, avail = info.get('MemTotal'), info.get('MemAvailable')
    if not total or avail is None:
        return None
    return (total - avail) / total, (total - avail) / 1048576, total / 1048576


def disk_use(path):
    import shutil
    try:
        u = shutil.disk_usage(path)
        return u.used / u.total, u.free / 1073741824
    except OSError:
        return None


def uptime_seconds():
    try:
        return float(Path('/proc/uptime').read_text().split()[0])
    except (OSError, ValueError, IndexError):
        return 0.0


# ---------------------------------------------------------------- progress
def progress(now=None):
    """How much of the day, week, month and year is gone (0–1)."""
    now = now or dt.datetime.now()
    day = (now - now.replace(hour=0, minute=0, second=0, microsecond=0)).total_seconds() / 86400
    week = (now.weekday() + day) / 7
    days_in_month = calendar.monthrange(now.year, now.month)[1]
    month = (now.day - 1 + day) / days_in_month
    start = dt.datetime(now.year, 1, 1)
    year = (now - start).total_seconds() / ((dt.datetime(now.year + 1, 1, 1) - start).total_seconds())
    return {'day': day, 'week': week, 'month': month, 'year': year}


# ---------------------------------------------------------------- backup
BACKUP_KINDS = ('todo', 'shelf', 'notes', 'bookmarks', 'radio', 'health')


def backup(settings):
    return {'eduka_notch_backup': 1, 'made': dt.datetime.now().isoformat(timespec='seconds'), 'settings': settings,
            'data': {k: load(k, [] if k in ('todo', 'shelf', 'notes', 'bookmarks', 'radio') else {}) for k in BACKUP_KINDS}}


def restore(data):
    """Write the data of a backup; returns its settings (or None)."""
    if not isinstance(data, dict) or data.get('eduka_notch_backup') != 1:
        return None
    for k, v in (data.get('data') or {}).items():
        if k in BACKUP_KINDS and isinstance(v, (list, dict)):
            save(k, v)
    return data.get('settings') if isinstance(data.get('settings'), dict) else {}
