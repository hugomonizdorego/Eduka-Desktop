#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""National holidays of the country this computer is in (1.2.2), for the
calendar of Eduka-Norra: the days are marked, the day view names them, the
dashboard counts down to the next one and the notch says so in the morning.

Most countries: Nager.Date (date.nager.at, MIT License, no account), one
request per country and year, kept for a month and used offline after that.
Timor-Leste is not in Nager.Date, so its holidays are part of Eduka
(Lei n.º 10/2005 with its changes): fixed days, Good Friday and Corpus
Christi from the date of Easter, and Idul Fitri and Idul Adha from the
Islamic calendar. The government fixes those two each year; the date
shown can be one day off, and it says so.
"""
import datetime as dt, json, math, os, time, urllib.request
from pathlib import Path

NAGER = 'https://date.nager.at/api/v3'
CACHE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-desktop'/'holidays'
MAX_AGE = 30 * 86400
USER_AGENT = 'Eduka-Desktop/1.2.10 (Edukasaun OS)'

# Timor-Leste: (month, day, English, Portuguese, Tetum, kind)
TL_FIXED = (
    (1, 1, "New Year's Day", 'Dia do Ano Novo', 'Loron Tinan Foun', 'holiday'),
    (3, 3, 'Veterans Day', 'Dia dos Veteranos', 'Loron Veteranu', 'holiday'),
    (5, 1, 'Labour Day', 'Dia do Trabalhador', 'Loron Traballador', 'holiday'),
    (5, 20, 'Restoration of Independence Day', 'Dia da Restauração da Independência',
     'Loron Restaurasaun Independénsia', 'holiday'),
    (6, 1, "International Children's Day", 'Dia Internacional da Criança', 'Loron Internasionál Labarik', 'observance'),
    (8, 20, 'FALINTIL Day', 'Dia das FALINTIL', 'Loron FALINTIL', 'observance'),
    (8, 30, 'Popular Consultation Day', 'Dia da Consulta Popular', 'Loron Konsulta Populár', 'holiday'),
    (11, 1, "All Saints' Day", 'Dia de Todos os Santos', 'Loron Santu Hotu', 'holiday'),
    (11, 2, "All Souls' Day", 'Dia de Todos os Fiéis Defuntos', 'Loron Matebian', 'holiday'),
    (11, 3, "National Women's Day", 'Dia Nacional da Mulher', 'Loron Nasionál Feto', 'observance'),
    (11, 12, 'National Youth Day', 'Dia Nacional da Juventude', 'Loron Nasionál Foin-sa\'e', 'holiday'),
    (11, 28, 'Proclamation of Independence Day', 'Dia da Proclamação da Independência',
     'Loron Proklamasaun Independénsia', 'holiday'),
    (12, 7, 'Day of Remembrance', 'Dia da Memória', 'Loron Memória', 'holiday'),
    (12, 8, 'Immaculate Conception', 'Dia da Imaculada Conceição', 'Loron Imakulada Konseisaun', 'holiday'),
    (12, 25, 'Christmas Day', 'Dia de Natal', 'Loron Natál', 'holiday'),
    (12, 31, 'National Heroes Day', 'Dia dos Heróis Nacionais', 'Loron Eroi Nasionál', 'holiday'),
)


def easter(year):
    """Easter Sunday (Gregorian computus)."""
    a = year % 19; b, c = divmod(year, 100); d, e = divmod(b, 4)
    f = (b + 8) // 25; g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month, day = divmod(h + l - 7 * m + 114, 31)
    return dt.date(year, month, day + 1)


def _jd_to_date(jd):
    jd += 0.5; z = int(jd)
    al = int((z - 1867216.25) / 36524.25); a = z + 1 + al - al // 4
    b = a + 1524; c = int((b - 122.1) / 365.25); d = int(365.25 * c); e = int((b - d) / 30.6001)
    day = b - d - int(30.6001 * e); month = e - 1 if e < 14 else e - 13
    return dt.date(c - 4716 if month > 2 else c - 4715, month, day)


def islamic_date(hyear, month, day):
    """A day of the (tabular) Islamic calendar in the Gregorian calendar."""
    return _jd_to_date(day + math.ceil(29.5 * (month - 1)) + (hyear - 1) * 354 + (3 + 11 * hyear) // 30 + 1948438.5)


def _islamic_in(year, month, day):
    out = []
    for hy in range(int((year - 622) * 1.0307) - 1, int((year - 622) * 1.0307) + 3):
        d = islamic_date(hy, month, day)
        if d.year == year:
            out.append(d)
    return out


def timor_leste(year):
    """The holidays and remembrance days of Timor-Leste in a year."""
    out = []
    for month, day, en, pt, tet, kind in TL_FIXED:
        out.append({'date': dt.date(year, month, day).isoformat(), 'en': en, 'pt': pt, 'tet': tet, 'kind': kind})
    e = easter(year)
    out.append({'date': (e - dt.timedelta(days=2)).isoformat(), 'en': 'Good Friday', 'pt': 'Sexta-Feira Santa',
                'tet': 'Sesta-Feira Santa', 'kind': 'holiday'})
    out.append({'date': (e + dt.timedelta(days=60)).isoformat(), 'en': 'Corpus Christi', 'pt': 'Corpo de Deus',
                'tet': 'Korpu de Deus', 'kind': 'holiday'})
    for d in _islamic_in(year, 10, 1):
        out.append({'date': d.isoformat(), 'en': 'Idul Fitri', 'pt': 'Idul Fitri', 'tet': 'Idul Fitri', 'kind': 'holiday',
                    'approx': True})
    for d in _islamic_in(year, 12, 10):
        out.append({'date': d.isoformat(), 'en': 'Idul Adha', 'pt': 'Idul Adha', 'tet': 'Idul Adha', 'kind': 'holiday',
                    'approx': True})
    return sorted(out, key=lambda h: h['date'])


def _http_json(url, timeout=8):
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        if r.status == 204:
            return None
        return json.loads(r.read(1024 * 1024).decode('utf-8', 'replace'))


def from_nager(year, cc):
    data = _http_json(f'{NAGER}/PublicHolidays/{int(year)}/{cc}')
    out = []
    for h in data if isinstance(data, list) else []:
        try:
            day = dt.date.fromisoformat(str(h.get('date')))
        except (TypeError, ValueError):
            continue
        types = [str(x) for x in (h.get('types') or [])]
        regional = h.get('global') is False
        out.append({'date': day.isoformat(), 'en': str(h.get('name') or '')[:120], 'local': str(h.get('localName') or '')[:120],
                    'kind': 'holiday' if ('Public' in types and not regional) else 'observance',
                    'regional': regional})
    return out


def holidays(year, cc, online=True):
    """[{'date', 'en', 'local'/'pt'/'tet', 'kind', 'approx'?}] of a country
    and year, [] when unknown. Offline: what was fetched before."""
    cc = str(cc or '').upper()
    if len(cc) != 2 or not cc.isalpha():
        return []
    if cc == 'TL':
        return timor_leste(int(year))
    path = CACHE/f'{cc}-{int(year)}.json'
    try:
        have = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        have = None
    fresh = isinstance(have, dict) and time.time() - float(have.get('time', 0)) < MAX_AGE
    if fresh or not online:
        return list(have.get('days') or []) if isinstance(have, dict) else []
    try:
        days = from_nager(year, cc)
    except Exception:
        return list(have.get('days') or []) if isinstance(have, dict) else []
    try:
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(path.name + f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps({'time': time.time(), 'days': days}, ensure_ascii=False), encoding='utf-8')
        os.replace(tmp, path)
    except OSError:
        pass
    return days


LOCAL_LANG = {'ID': 'id', 'PT': 'pt', 'BR': 'pt', 'AO': 'pt', 'MZ': 'pt', 'CV': 'pt', 'GW': 'pt', 'ST': 'pt'}


def name_of(h, lang, cc=''):
    """The name of a holiday in the language of Eduka-Desktop where known."""
    lang = str(lang or 'en').split('_')[0]
    if lang in ('pt', 'tet') and h.get(lang):
        return h[lang]
    if h.get('local') and LOCAL_LANG.get(str(cc).upper()) == lang:
        return h['local']
    return h.get('en') or h.get('local') or ''


def by_date(days):
    out = {}
    for h in days:
        out.setdefault(h['date'], []).append(h)
    return out


def upcoming(cc, today=None, within=400, online=False):
    """The next holiday (not a remembrance day) from today: (date, holiday)."""
    today = today or dt.date.today()
    for year in (today.year, today.year + 1):
        for h in sorted(holidays(year, cc, online=online), key=lambda x: x['date']):
            d = dt.date.fromisoformat(h['date'])
            if d >= today and h.get('kind') == 'holiday' and not h.get('regional') and (d - today).days <= within:
                return d, h
    return None


if __name__ == '__main__':
    import sys
    cc = sys.argv[1] if len(sys.argv) > 1 else 'TL'
    for h in holidays(dt.date.today().year, cc, online=False):
        print(h['date'], h['kind'], name_of(h, 'en', cc), '(±1 day)' if h.get('approx') else '')
    print('next:', upcoming(cc))
