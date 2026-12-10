#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Where this computer is (1.2.2): the country for the small flag of
Eduka-Norra and its national holidays, the place for earthquake and
disaster alerts.

With internet: GeoJS (get.geojs.io, open source, no account) tells country,
town and position from the internet address, at most every six hours.
Without internet, or when GeoJS does not answer: the time zone of the
computer (Asia/Dili → Timor-Leste) from the tables of tzdata
(zone1970.tab, zone.tab, iso3166.tab). Nothing else is sent anywhere.

1.2.3: the internet address GeoJS saw (shown beside the flag in Eduka-Norra)
and the addresses of this computer in its own network (iproute2, nothing
is sent for them).
"""
import ipaddress, json, os, re, shutil, socket, subprocess, time, urllib.request
from pathlib import Path

CACHE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-desktop'/'place.json'
ZONEINFO = Path('/usr/share/zoneinfo')
MAX_AGE = 6 * 3600
USER_AGENT = 'Eduka-Desktop/1.2.10 (Edukasaun OS)'
_CC = re.compile(r'^[A-Z]{2}$')


def flag(cc):
    """The flag emoji of a country code ('TL' → 🇹🇱), '' when invalid."""
    cc = str(cc or '').upper()
    if not _CC.match(cc):
        return ''
    return ''.join(chr(0x1F1E6 + ord(c) - ord('A')) for c in cc)


def _read(path):
    try:
        return Path(path).read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return ''


def timezone_name():
    """The time zone of the computer ('Asia/Dili'), '' when unknown."""
    tz = os.environ.get('TZ', '').lstrip(':')
    if tz and '/' in tz and not tz.startswith('/'):
        return tz
    try:
        target = os.path.realpath('/etc/localtime')
        if '/zoneinfo/' in target:
            return target.split('/zoneinfo/', 1)[1]
    except OSError:
        pass
    return _read('/etc/timezone').strip()


NAMES = {'TL': 'Timor-Leste'}       # the official name (tzdata says "East Timor")


def country_names():
    out = dict(NAMES)
    for line in _read(ZONEINFO/'iso3166.tab').splitlines():
        if line and not line.startswith('#') and '\t' in line:
            cc, name = line.split('\t', 1)
            out.setdefault(cc.strip(), name.strip())
    return out


def _coord(text):
    """ISO 6709 '-0833+12535' → (-8.55, 125.58)."""
    m = re.match(r'^([+-])(\d{2})(\d{2})(\d{2})?([+-])(\d{3})(\d{2})(\d{2})?$', text)
    if not m:
        return None
    lat = int(m.group(2)) + int(m.group(3)) / 60 + int(m.group(4) or 0) / 3600
    lon = int(m.group(6)) + int(m.group(7)) / 60 + int(m.group(8) or 0) / 3600
    return (-lat if m.group(1) == '-' else lat), (-lon if m.group(5) == '-' else lon)


def from_timezone(zone=None):
    """The country and the place of the time zone, without internet."""
    zone = zone or timezone_name()
    if not zone:
        return None
    for table in ('zone.tab', 'zone1970.tab'):          # zone.tab: one country per zone
        for line in _read(ZONEINFO/table).splitlines():
            if line.startswith('#'):
                continue
            parts = line.split('\t')
            if len(parts) >= 3 and parts[2] == zone:
                cc = parts[0].split(',')[0]
                pos = _coord(parts[1]) or (None, None)
                return {'cc': cc, 'country': country_names().get(cc, cc), 'city': zone.split('/')[-1].replace('_', ' '),
                        'lat': pos[0], 'lon': pos[1], 'timezone': zone, 'source': 'timezone', 'time': time.time()}
    return None


def from_internet(timeout=6):
    req = urllib.request.Request('https://get.geojs.io/v1/ip/geo.json', headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        d = json.loads(r.read(100000).decode('utf-8', 'replace'))
    cc = str(d.get('country_code') or '').upper()
    if not _CC.match(cc):
        return None
    try:
        lat, lon = float(d.get('latitude')), float(d.get('longitude'))
    except (TypeError, ValueError):
        lat = lon = None
    return {'cc': cc, 'country': str(NAMES.get(cc) or d.get('country') or country_names().get(cc, cc))[:60],
            'city': str(d.get('city') or '')[:60], 'lat': lat, 'lon': lon,
            'timezone': str(d.get('timezone') or '')[:60], 'ip': clean_ip(d.get('ip')),
            'source': 'internet', 'time': time.time()}


def clean_ip(value):
    """An IPv4 or IPv6 address as text, '' for anything else."""
    try:
        return str(ipaddress.ip_address(str(value or '').strip()))
    except ValueError:
        return ''


def local_addresses():
    """[(interface, address)] of this computer in its own networks (IPv4,
    not the loopback): `ip -j -4 addr`, else the address the system would
    use for the internet (a UDP socket, nothing is sent)."""
    found = []
    if shutil.which('ip'):
        try:
            out = subprocess.run(['ip', '-j', '-4', 'addr', 'show', 'scope', 'global'], capture_output=True, text=True,
                                 timeout=3).stdout
            for link in json.loads(out or '[]'):
                name = str(link.get('ifname') or '')[:24]
                if not name or 'UP' not in (link.get('flags') or []):
                    continue
                for a in link.get('addr_info') or []:
                    ip = clean_ip(a.get('local'))
                    if ip and not ip.startswith('127.'):
                        found.append((name, ip))
        except (OSError, ValueError, subprocess.SubprocessError, AttributeError):
            found = []
    if not found:
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as so:
                so.connect(('192.0.2.1', 9))         # TEST-NET-1: no packet leaves for a UDP connect
                ip = clean_ip(so.getsockname()[0])
                if ip and not ip.startswith('127.') and ip != '0.0.0.0':
                    found.append(('', ip))
        except OSError:
            pass
    # Virtual bridges of containers and virtual machines come last.
    found.sort(key=lambda f: (f[0].startswith(('docker', 'virbr', 'br-', 'veth', 'lxc', 'vmnet', 'tun', 'tap')), f[0]))
    return found


def cached():
    try:
        d = json.loads(CACHE.read_text(encoding='utf-8'))
        return d if isinstance(d, dict) and _CC.match(str(d.get('cc', ''))) else None
    except (OSError, ValueError):
        return None


def lookup(online=True):
    """{'cc', 'country', 'city', 'lat', 'lon', 'timezone', 'source'}: the
    last answer of GeoJS for six hours, a new one when online, else the
    time zone. None only when nothing at all is known."""
    have = cached()
    # (An answer kept by 1.2.2 has no internet address yet: asked again.)
    if have and have.get('source') == 'internet' and time.time() - float(have.get('time', 0)) < MAX_AGE \
            and ('ip' in have or not online):
        return have
    if online:
        try:
            new = from_internet()
        except Exception:
            new = None
        if new:
            try:
                CACHE.parent.mkdir(parents=True, exist_ok=True)
                tmp = CACHE.with_name(CACHE.name + f'.{os.getpid()}.tmp')
                tmp.write_text(json.dumps(new), encoding='utf-8'); os.replace(tmp, CACHE)
            except OSError:
                pass
            return new
    if have and have.get('source') == 'internet' and time.time() - float(have.get('time', 0)) < 7 * 86400:
        return have                     # a week-old answer beats the time zone
    return from_timezone()


if __name__ == '__main__':
    print(from_timezone(), flag((from_timezone() or {}).get('cc')), local_addresses())
