#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Warnings for the place of this computer (1.2.2): earthquakes, tsunamis,
tropical cyclones, floods, volcanoes and heavy weather. Eduka-Notch shows
them; with Eduka-Notch off, the clock of the Action Center shows them and a
notification stays until it is read.

Sources (public, no account; only the position is sent to Open-Meteo):

* USGS earthquake feeds (earthquake.usgs.gov, public domain), worldwide,
  the last day, updated every minute;
* BMKG (data.bmkg.go.id), the agency of Indonesia, for Indonesia and
  Timor-Leste: the newest earthquake with its tsunami potential and the
  earthquakes people felt;
* GDACS (gdacs.org, United Nations and European Commission): cyclones,
  floods, volcanoes, droughts and tsunamis, with an alert level;
* Open-Meteo (open-meteo.com, CC BY 4.0): thunderstorms, very heavy rain,
  strong gusts and great heat in the next twelve hours.

What counts: an earthquake that people can feel here (its magnitude against
the distance), any with a tsunami warning in the region, an orange or red
GDACS alert in this country or near it, and heavy weather here. Only events
of the last hours count; an event reported by two sources is one warning.
Every warning names its source and time. Only the standard library is
used; Eduka-Panel calls this beside its window every five minutes.
"""
import datetime as dt, email.utils, json, math, os, re, time, urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

USGS = 'https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/{feed}.geojson'
BMKG = 'https://data.bmkg.go.id/DataMKG/TEWS/{name}.json'
GDACS = 'https://www.gdacs.org/xml/rss.xml'
OPEN_METEO = ('https://api.open-meteo.com/v1/forecast?latitude={lat:.3f}&longitude={lon:.3f}'
              '&hourly=weather_code,precipitation,wind_gusts_10m,temperature_2m&forecast_days=2&timezone=UTC')
STATE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-desktop'/'alerts.json'
USER_AGENT = 'Eduka-Desktop/1.2.2 (Edukasaun OS)'
QUAKE_HOURS = 6           # an earthquake older than this is not new any more
LEVELS = {'info': 0, 'warning': 1, 'danger': 2}
# BMKG covers Indonesia and its neighbours.
BMKG_AREA = (-12.5, 7.5, 93.0, 142.0)
ISO3 = {'TL': 'TLS', 'ID': 'IDN', 'PT': 'PRT', 'AU': 'AUS', 'PH': 'PHL', 'MY': 'MYS', 'PG': 'PNG', 'SG': 'SGP',
        'BR': 'BRA', 'AO': 'AGO', 'MZ': 'MOZ', 'CV': 'CPV', 'GW': 'GNB', 'ST': 'STP', 'JP': 'JPN', 'CN': 'CHN',
        'IN': 'IND', 'US': 'USA', 'NZ': 'NZL', 'TH': 'THA', 'VN': 'VNM', 'KH': 'KHM', 'LA': 'LAO', 'MM': 'MMR',
        'BD': 'BGD', 'LK': 'LKA', 'FJ': 'FJI', 'SB': 'SLB', 'VU': 'VUT', 'TW': 'TWN', 'KR': 'KOR', 'MX': 'MEX',
        'CL': 'CHL', 'PE': 'PER', 'EC': 'ECU', 'CO': 'COL', 'TR': 'TUR', 'IT': 'ITA', 'GR': 'GRC', 'ES': 'ESP'}


def _http(url, timeout=8):
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(6 * 1024 * 1024)


def _json(url, timeout=8):
    return json.loads(_http(url, timeout).decode('utf-8', 'replace'))


def distance_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(min(1.0, math.sqrt(a)))


def felt_km(mag):
    """How far an earthquake of this magnitude is usually felt (km)."""
    return max(40.0, 10 ** (0.42 * mag - 0.45))


def quake_level(mag, dist, tsunami=False):
    """None (not for here), 'info', 'warning' or 'danger'."""
    if tsunami and dist <= 1500:
        return 'danger'
    if mag >= 6.0 and dist <= 300 or mag >= 7.0 and dist <= 800:
        return 'danger'
    if mag >= 5.0 and dist <= 450 or mag >= 4.5 and dist <= 150 or mag >= 6.5 and dist <= 1500:
        return 'warning'
    if dist <= felt_km(mag):
        return 'info'
    return None


# ---------------------------------------------------------------- earthquakes
def usgs_quakes(place, now=None, feed='2.5_day'):
    now = now or time.time()
    out = []
    data = _json(USGS.format(feed=feed))
    for f in data.get('features') or []:
        try:
            pr = f['properties']; lon, lat, depth = f['geometry']['coordinates'][:3]
            mag = float(pr.get('mag')); when = float(pr.get('time')) / 1000.0
        except (KeyError, TypeError, ValueError):
            continue
        if pr.get('type') not in (None, 'earthquake') or now - when > QUAKE_HOURS * 3600 or when > now + 300:
            continue
        dist = distance_km(place['lat'], place['lon'], float(lat), float(lon))
        tsunami = bool(pr.get('tsunami'))
        level = quake_level(mag, dist, tsunami)
        if level is None:
            continue
        out.append({'id': 'usgs:' + str(f.get('id') or pr.get('code') or when), 'kind': 'earthquake', 'level': level,
                    'mag': round(mag, 1), 'depth': round(float(depth or 0)), 'where': str(pr.get('place') or ''),
                    'time': when, 'lat': float(lat), 'lon': float(lon), 'distance': round(dist), 'tsunami': tsunami,
                    'source': 'USGS', 'url': str(pr.get('url') or '')})
    return out


def _bmkg_time(g):
    text = str(g.get('DateTime') or '')
    try:
        return dt.datetime.fromisoformat(text.replace('Z', '+00:00')).timestamp()
    except ValueError:
        return None


def bmkg_quakes(place, now=None):
    """The newest earthquake and those people felt (Indonesia, Timor-Leste)."""
    now = now or time.time()
    lat0, lat1, lon0, lon1 = BMKG_AREA
    if not (lat0 <= place['lat'] <= lat1 and lon0 <= place['lon'] <= lon1):
        return []
    found = []
    for name in ('autogempa', 'gempadirasakan'):
        try:
            g = _json(BMKG.format(name=name)).get('Infogempa', {}).get('gempa')
        except Exception:
            continue
        found += g if isinstance(g, list) else [g] if isinstance(g, dict) else []
    out, seen = [], set()
    for g in found:
        when = _bmkg_time(g)
        try:
            lat, lon = (float(x) for x in str(g.get('Coordinates') or '').split(','))
            mag = float(str(g.get('Magnitude') or '0').replace(',', '.'))
        except ValueError:
            continue
        if when is None or now - when > QUAKE_HOURS * 3600 or (when, lat, lon) in seen:
            continue
        seen.add((when, lat, lon))
        potensi = str(g.get('Potensi') or '')
        tsunami = bool(re.search(r'\bberpotensi tsunami\b', potensi, re.I)) and not re.search(r'tidak berpotensi', potensi, re.I)
        dist = distance_km(place['lat'], place['lon'], lat, lon)
        felt_here = bool(place.get('city')) and str(place['city']).lower() in str(g.get('Dirasakan') or '').lower()
        level = quake_level(mag, dist, tsunami) or ('info' if felt_here else None)
        if level is None:
            continue
        depth = re.match(r'\s*(\d+)', str(g.get('Kedalaman') or ''))
        out.append({'id': f'bmkg:{int(when)}:{lat:.2f}:{lon:.2f}', 'kind': 'earthquake', 'level': level, 'mag': round(mag, 1),
                    'depth': int(depth.group(1)) if depth else 0, 'where': str(g.get('Wilayah') or ''), 'time': when,
                    'lat': lat, 'lon': lon, 'distance': round(dist), 'tsunami': tsunami, 'source': 'BMKG',
                    'url': 'https://www.bmkg.go.id/gempabumi/', 'note': potensi, 'felt': str(g.get('Dirasakan') or '')})
    return out


def merge_quakes(items):
    """One warning per earthquake: two sources within two minutes and
    100 km are the same one (BMKG's tsunami note is kept)."""
    out = []
    for q in sorted(items, key=lambda x: (x['source'] != 'BMKG', -x['time'])):
        twin = next((o for o in out if abs(o['time'] - q['time']) < 120
                     and distance_km(o['lat'], o['lon'], q['lat'], q['lon']) < 100), None)
        if twin is None:
            out.append(dict(q))
        else:
            twin['tsunami'] = twin['tsunami'] or q['tsunami']
            if LEVELS[q['level']] > LEVELS[twin['level']]:
                twin['level'] = q['level']
            twin.setdefault('also', []).append(q['source'])
    return out


# ---------------------------------------------------------------- GDACS
NS = {'gdacs': 'http://www.gdacs.org', 'geo': 'http://www.w3.org/2003/01/geo/wgs84_pos#',
      'georss': 'http://www.georss.org/georss'}
GDACS_KINDS = {'TC': 'cyclone', 'FL': 'flood', 'VO': 'volcano', 'DR': 'drought', 'WF': 'wildfire', 'TS': 'tsunami'}


def gdacs_events(place, now=None, text=None):
    now = now or time.time()
    root = ET.fromstring(text if text is not None else _http(GDACS))
    iso3 = ISO3.get(str(place.get('cc') or '').upper(), '')
    out = []
    for item in root.iter('item'):
        kind = GDACS_KINDS.get((item.findtext('gdacs:eventtype', '', NS) or '').upper())
        if not kind:
            continue                       # earthquakes come from USGS and BMKG
        level = (item.findtext('gdacs:alertlevel', '', NS) or '').strip().lower()
        try:
            lat = float(item.findtext('geo:Point/geo:lat', '', NS) or item.findtext('geo:lat', '', NS))
            lon = float(item.findtext('geo:Point/geo:long', '', NS) or item.findtext('geo:long', '', NS))
        except ValueError:
            point = (item.findtext('georss:point', '', NS) or '').split()
            try:
                lat, lon = float(point[0]), float(point[1])
            except (IndexError, ValueError):
                continue
        countries = (item.findtext('gdacs:iso3', '', NS) or '').upper()
        here = bool(iso3) and iso3 in re.split(r'[,;\s]+', countries)
        dist = distance_km(place['lat'], place['lon'], lat, lon)
        todate = item.findtext('gdacs:todate', '', NS) or item.findtext('pubDate', '')
        try:
            # RFC 822 dates, read without the locale (Qt sets it: "Des" in Indonesian).
            end = email.utils.parsedate_to_datetime(todate.strip()).timestamp()
        except (TypeError, ValueError, IndexError):
            end = now
        if now - end > 36 * 3600:
            continue                       # over for more than a day and a half
        # "This country" alone is too wide for big countries (Indonesia is
        # 5000 km long): the distance counts as well.
        if level == 'red' and (dist <= 1500 or here and dist <= 3000):
            lv = 'danger'
        elif level == 'orange' and (dist <= 1000 or here and dist <= 1500):
            lv = 'warning'
        elif level == 'green' and dist <= 250:
            lv = 'info'
        else:
            continue
        ident = (item.findtext('gdacs:eventid', '', NS) or '') + ':' + (item.findtext('gdacs:episodeid', '', NS) or '')
        out.append({'id': f'gdacs:{kind}:{ident}', 'kind': kind, 'level': lv, 'time': end,
                    'where': (item.findtext('gdacs:country', '', NS) or '').strip(),
                    'name': (item.findtext('title') or '').strip()[:160],
                    'severity': (item.findtext('gdacs:severity', '', NS) or '').strip()[:160],
                    'lat': lat, 'lon': lon, 'distance': round(dist), 'source': 'GDACS',
                    'url': (item.findtext('link') or '').strip()})
    return out


# ---------------------------------------------------------------- weather
def weather_warnings(place, now=None, data=None):
    """Heavy weather here within twelve hours (one warning, the worst)."""
    now = now or time.time()
    d = data if data is not None else _json(OPEN_METEO.format(lat=place['lat'], lon=place['lon']))
    h = d.get('hourly') or {}
    times = h.get('time') or []
    worst = None
    for i, stamp in enumerate(times):
        try:
            t = dt.datetime.fromisoformat(stamp).replace(tzinfo=dt.timezone.utc).timestamp()
        except ValueError:
            continue
        if t < now - 3600 or t > now + 12 * 3600:
            continue
        code = int((h.get('weather_code') or [0] * len(times))[i] or 0)
        rain = float((h.get('precipitation') or [0] * len(times))[i] or 0)
        gust = float((h.get('wind_gusts_10m') or [0] * len(times))[i] or 0)
        temp = float((h.get('temperature_2m') or [0] * len(times))[i] or 0)
        found = []
        if code in (96, 99):
            found.append(('danger', 'hail'))
        elif code == 95:
            found.append(('warning', 'thunderstorm'))
        if rain >= 20:
            found.append(('danger', 'rain'))
        elif rain >= 10:
            found.append(('warning', 'rain'))
        if gust >= 90:
            found.append(('danger', 'wind'))
        elif gust >= 70:
            found.append(('warning', 'wind'))
        if temp >= 40:
            found.append(('danger', 'heat'))
        elif temp >= 37:
            found.append(('warning', 'heat'))
        for level, what in found:
            if worst is None or LEVELS[level] > LEVELS[worst['level']]:
                worst = {'id': f'weather:{what}:{stamp[:13]}', 'kind': 'weather', 'what': what, 'level': level,
                         'time': t, 'rain': rain, 'gust': round(gust), 'temp': round(temp), 'code': code,
                         'lat': place['lat'], 'lon': place['lon'], 'distance': 0, 'source': 'Open-Meteo',
                         'url': 'https://open-meteo.com/'}
    return [worst] if worst else []


# ---------------------------------------------------------------- texts
def texts(a, tr=lambda s: s, clock=None):
    """(title, body) of a warning in the language of Eduka-Desktop."""
    when = clock(a['time']) if clock else time.strftime('%H:%M', time.localtime(a['time']))
    if a['kind'] == 'earthquake':
        title = tr('Earthquake M{mag}').replace('{mag}', f"{a['mag']:.1f}")
        if a.get('tsunami'):
            title = tr('Tsunami warning') + ' · ' + title
        bits = [a.get('where') or '', tr('{km} km from here').replace('{km}', str(a['distance'])),
                tr('depth {km} km').replace('{km}', str(a.get('depth', 0))), when]
        if a.get('note'):
            bits.append(a['note'])
    elif a['kind'] == 'weather':
        names = {'hail': 'Thunderstorm with hail', 'thunderstorm': 'Thunderstorm', 'rain': 'Very heavy rain',
                 'wind': 'Strong wind gusts', 'heat': 'Great heat'}
        title = tr(names.get(a.get('what'), 'Heavy weather'))
        detail = {'rain': f"{a.get('rain', 0):.0f} mm/h", 'wind': f"{a.get('gust', 0)} km/h",
                  'heat': f"{a.get('temp', 0)} °C"}.get(a.get('what'), '')
        bits = [tr('Expected here from {time}').replace('{time}', when), detail]
    else:
        names = {'cyclone': 'Tropical cyclone', 'flood': 'Flood', 'volcano': 'Volcano', 'drought': 'Drought',
                 'wildfire': 'Forest fire', 'tsunami': 'Tsunami'}
        title = tr(names.get(a['kind'], 'Disaster'))
        bits = [a.get('name') or a.get('where') or '', a.get('severity') or '',
                tr('{km} km from here').replace('{km}', str(a['distance'])) if a.get('distance') else '']
    source = a['source'] + (' + ' + ', '.join(a['also']) if a.get('also') else '')
    return title, ' · '.join(b for b in bits if b) + f'  ({source})'


# ---------------------------------------------------------------- the interface
def _read_state():
    try:
        d = json.loads(STATE.read_text(encoding='utf-8'))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def _write_state(d):
    try:
        STATE.parent.mkdir(parents=True, exist_ok=True)
        tmp = STATE.with_name(STATE.name + f'.{os.getpid()}.tmp')
        tmp.write_text(json.dumps(d), encoding='utf-8'); os.replace(tmp, STATE)
    except OSError:
        pass


def check(place, now=None, sources=None):
    """(new, active): the warnings for this place. `new` are those not seen
    before (to announce), `active` all of the last hours that were not read
    (for the Action Center). A source that does not answer is skipped."""
    now = now or time.time()
    if not place or place.get('lat') is None or place.get('lon') is None:
        return [], []
    sources = sources or {'usgs': usgs_quakes, 'bmkg': bmkg_quakes, 'gdacs': gdacs_events, 'weather': weather_warnings}
    quakes, others = [], []
    for key, func in sources.items():
        try:
            found = func(place, now)
        except Exception:
            continue
        (quakes if key in ('usgs', 'bmkg') else others).extend(found or [])
    found = merge_quakes(quakes) + others
    st = _read_state()
    seen = {k: v for k, v in (st.get('seen') or {}).items() if now - float(v) < 3 * 86400}
    read = set(st.get('read') or [])
    new = [a for a in found if a['id'] not in seen]
    for a in new:
        seen[a['id']] = now
    keep = QUAKE_HOURS * 3600
    active = [a for a in found if a['id'] not in read and now - a['time'] < keep + (12 * 3600 if a['kind'] == 'weather' else 0)]
    st['seen'] = seen
    st['read'] = [i for i in read if i in seen]
    st['active'] = active
    _write_state(st)
    order = lambda a: (-LEVELS[a['level']], -a['time'])
    return sorted(new, key=order), sorted(active, key=order)


def mark_read(ids=None):
    """The warnings were seen in the Action Center (all when ids is None)."""
    st = _read_state()
    read = set(st.get('read') or [])
    read.update(ids if ids is not None else [a['id'] for a in st.get('active') or []])
    st['read'] = sorted(read)
    st['active'] = [a for a in st.get('active') or [] if a['id'] not in read]
    _write_state(st)


def active():
    """The unread warnings of the last check."""
    return list(_read_state().get('active') or [])


if __name__ == '__main__':
    import eduka_place
    p = eduka_place.lookup()
    print(p)
    for a in check(p)[1]:
        print(texts(a))
