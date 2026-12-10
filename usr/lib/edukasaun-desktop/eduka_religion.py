#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""The religions of Eduka-Norra (Edukasaun Desktop Suite 1.2.7).

A person chooses one religion or several in Eduka-Settings → Eduka-Norra →
Religion (none by default). Only the chosen ones show, in the Faith tab of
Eduka-Norra. Each has:

* a spiritual calendar: its holy days, computed on this computer
  (eduka_astro): the Christian year from Easter, the Islamic calendar, the
  Hebrew calendar, the Chinese lunar calendar, the Balinese Pawukon, the
  Badí' calendar, the phases of the moon. Days that depend on the sighting
  of the moon or on a local decision are marked as approximate;
* a worship schedule for the day: the five prayer times (Kemenag and other
  methods) and the qibla, the Angelus, the start of Shabbat, Puja
  Trisandhya, the times of the Bahá'í obligatory prayer …;
* a verse for the day and common prayers: built in, from public-domain
  translations (King James Version, Pickthall, JPS 1917, Müller's
  Dhammapada, Legge's Tao Te Ching …) or in the original language; when the
  computer is online and Eduka-Settings allows it, a translation in the
  language of the desktop is fetched (bible-api.com, alquran.cloud,
  vedicscriptures.github.io, BaniDB);
* reminders (on or off), and days of one's own: an iCalendar file or link
  and a list of days (Adat, the local customs).

Only the standard library is used (eduka_astro, eduka_holidays).
"""
import datetime as dt
import json
import math
import os
import re
import urllib.parse
import urllib.request
from pathlib import Path

import eduka_astro as astro
from eduka_holidays import easter

IDS = ('catholic', 'protestant', 'islam', 'hindu', 'buddhist', 'jewish', 'sikh', 'bahai', 'jain', 'shinto', 'taoist',
       'adat', 'secular')
# name, color (notifications and the tab), icon
INFO = {
    'catholic': ('Catholic', '#7e3ba8', 'emblem-favorite'),
    'protestant': ('Protestant', '#2f80c0', 'emblem-favorite'),
    'islam': ('Islam', '#11884a', 'weather-clear-night'),
    'hindu': ('Hindu', '#ff7a00', 'weather-clear'),
    'buddhist': ('Buddhist', '#d49a00', 'weather-clear'),
    'jewish': ('Jewish', '#1f3c88', 'starred'),
    'sikh': ('Sikh', '#e05a00', 'emblem-favorite'),
    'bahai': ("Bahá'í", '#8d6e63', 'starred'),
    'jain': ('Jain', '#c2185b', 'emblem-favorite'),
    'shinto': ('Shinto', '#d32f2f', 'emblem-favorite'),
    'taoist': ('Taoism', '#424242', 'emblem-favorite'),
    'adat': ('Local customs (Adat)', '#795548', 'emblem-favorite'),
    'secular': ('Non-religious', '#607d8b', 'x-office-calendar'),
}
PRAYER_METHODS = (('kemenag', 'Kemenag (Indonesia): Fajr 20°, Isha 18°'),
                  ('mwl', 'Muslim World League: Fajr 18°, Isha 17°'),
                  ('isna', 'ISNA (North America): Fajr 15°, Isha 15°'),
                  ('egypt', 'Egypt: Fajr 19.5°, Isha 17.5°'),
                  ('makkah', 'Umm al-Qura (Makkah): Fajr 18.5°, Isha 90 minutes'),
                  ('karachi', 'Karachi: Fajr 18°, Isha 18°'),
                  ('muis', 'MUIS (Singapore): Fajr 20°, Isha 18°'),
                  ('jakim', 'JAKIM (Malaysia): Fajr 20°, Isha 18°'),
                  ('diyanet', 'Diyanet (Türkiye): Fajr 18°, Isha 17°'))
# fajr angle, isha angle, isha minutes after maghrib, minutes of caution (ihtiyat), imsak
_METHOD = {'kemenag': (20.0, 18.0, 0, 2, True), 'mwl': (18.0, 17.0, 0, 0, False), 'isna': (15.0, 15.0, 0, 0, False),
           'egypt': (19.5, 17.5, 0, 0, False), 'makkah': (18.5, 0, 90, 0, False), 'karachi': (18.0, 18.0, 0, 0, False),
           'muis': (20.0, 18.0, 0, 2, True), 'jakim': (20.0, 18.0, 0, 2, True), 'diyanet': (18.0, 17.0, 0, 0, False)}
KAABA = (21.4225, 39.8262)
CACHE_DIR = Path(os.environ.get('XDG_CACHE_HOME') or Path.home()/'.cache')/'eduka-norra'/'faith'
USER_AGENT = 'Eduka-Norra/1.2.10 (Edukasaun Desktop Suite)'
# When the place of the weather is not known: the capital of the time zone.
TZ_PLACES = {'Asia/Dili': ('Dili', -8.5569, 125.5603), 'Asia/Jakarta': ('Jakarta', -6.2088, 106.8456),
             'Asia/Pontianak': ('Pontianak', -0.0263, 109.3425), 'Asia/Makassar': ('Makassar', -5.1477, 119.4327),
             'Asia/Jayapura': ('Jayapura', -2.5337, 140.7181), 'Asia/Kuala_Lumpur': ('Kuala Lumpur', 3.139, 101.6869),
             'Asia/Singapore': ('Singapore', 1.3521, 103.8198), 'Asia/Manila': ('Manila', 14.5995, 120.9842),
             'Asia/Bangkok': ('Bangkok', 13.7563, 100.5018), 'Asia/Kolkata': ('New Delhi', 28.6139, 77.209),
             'Asia/Tokyo': ('Tokyo', 35.6762, 139.6503), 'Asia/Shanghai': ('Beijing', 39.9042, 116.4074),
             'Asia/Jerusalem': ('Jerusalem', 31.7683, 35.2137), 'Asia/Riyadh': ('Riyadh', 24.7136, 46.6753),
             'Asia/Tehran': ('Tehran', 35.6892, 51.389), 'Asia/Karachi': ('Karachi', 24.8607, 67.0011),
             'Australia/Darwin': ('Darwin', -12.4634, 130.8456), 'Australia/Sydney': ('Sydney', -33.8688, 151.2093),
             'Europe/Lisbon': ('Lisbon', 38.7223, -9.1393), 'Europe/London': ('London', 51.5072, -0.1276),
             'Africa/Cairo': ('Cairo', 30.0444, 31.2357), 'Africa/Luanda': ('Luanda', -8.839, 13.2894),
             'Africa/Maputo': ('Maputo', -25.9692, 32.5732), 'America/Sao_Paulo': ('São Paulo', -23.5558, -46.6396),
             'America/New_York': ('New York', 40.7128, -74.006), 'UTC': ('Greenwich', 51.4779, 0.0),
             'Etc/UTC': ('Greenwich', 51.4779, 0.0)}
# Nyepi as the government of Indonesia set it (other years are computed).
NYEPI = {2016: (3, 9), 2017: (3, 28), 2018: (3, 17), 2019: (3, 7), 2020: (3, 25), 2021: (3, 14), 2022: (3, 3),
         2023: (3, 22), 2024: (3, 11), 2025: (3, 29), 2026: (3, 19)}


def name(rid):
    return INFO.get(rid, (rid,))[0]


def color(rid):
    return INFO.get(rid, ('', '#9aa5b1'))[1]


def icon(rid):
    return INFO.get(rid, ('', '', 'emblem-favorite'))[2]


# ---------------------------------------------------------------- the place
def _local_zone():
    zone = os.environ.get('TZ', '').lstrip(':')
    if not zone:
        try:
            zone = Path('/etc/timezone').read_text().strip()
        except OSError:
            zone = ''
    if not zone:
        try:
            zone = os.readlink('/etc/localtime').split('zoneinfo/', 1)[-1]
        except OSError:
            zone = ''
    return zone


def location(weather=None, place=None):
    """{'lat', 'lon', 'tz', 'city', 'source'}: the place of the weather of
    Eduka-Panel, else of the internet address, else the capital of the time
    zone of this computer. tz: hours from UT now."""
    tz = dt.datetime.now().astimezone().utcoffset().total_seconds() / 3600
    for info, source in ((weather, 'weather'), (place, 'internet')):
        if isinstance(info, dict):
            try:
                lat, lon = float(info.get('lat')), float(info.get('lon'))
            except (TypeError, ValueError):
                continue
            if -90 <= lat <= 90 and -180 <= lon <= 180:
                return {'lat': lat, 'lon': lon, 'tz': tz, 'city': str(info.get('city') or ''), 'source': source}
    zone = _local_zone()
    city, lat, lon = TZ_PLACES.get(zone) or TZ_PLACES['Asia/Dili']
    return {'lat': lat, 'lon': lon, 'tz': tz, 'city': city, 'source': 'zone' if zone in TZ_PLACES else 'default'}


def _at(d, hours):
    if hours is None:
        return None
    return dt.datetime.combine(d, dt.time()) + dt.timedelta(hours=hours)


def _minute(t, up=True):
    """Whole minutes: prayer times up (never too early), sunrise down."""
    if t is None:
        return None
    if t.second or t.microsecond:
        t = t.replace(second=0, microsecond=0) + (dt.timedelta(minutes=1) if up else dt.timedelta())
    return t


# ---------------------------------------------------------------- Islam: prayer times and qibla
def prayer_times(d, loc, method='kemenag', school='shafii'):
    """[(key, English name, datetime)] of the prayers of a day."""
    lat, lon, tz = loc['lat'], loc['lon'], loc['tz']
    fajr_a, isha_a, isha_min, caution, imsak = _METHOD.get(method, _METHOD['mwl'])
    sunrise = astro.sun_angle_time(d, lat, lon, tz, 0.833, -1)
    sunset = astro.sun_angle_time(d, lat, lon, tz, 0.833, 1)
    fajr = astro.sun_angle_time(d, lat, lon, tz, fajr_a, -1)
    isha = (sunset + isha_min / 60.0) if (isha_min and sunset is not None) else astro.sun_angle_time(d, lat, lon, tz, isha_a, 1)
    if sunrise is not None and sunset is not None:
        # Far from the equator the sun may not sink that low: a part of the night.
        night = 24 - (sunset - sunrise)
        if fajr is None or sunrise - fajr > night * fajr_a / 60.0 + 0.01:
            fajr = sunrise - night * fajr_a / 60.0
        if not isha_min and (isha is None or isha - sunset > night * isha_a / 60.0 + 0.01):
            isha = sunset + night * isha_a / 60.0
    noon = astro.sun_noon(d, lon, tz)
    asr = astro.asr_time(d, lat, lon, tz, 2 if school == 'hanafi' else 1)
    c = caution / 60.0
    out = []
    if imsak and fajr is not None:
        out.append(('imsak', 'Imsak', _minute(_at(d, fajr + c - 10 / 60.0))))
    for key, label, hours, up in (('fajr', 'Fajr', fajr, True), ('sunrise', 'Sunrise', sunrise, False),
                                  ('dhuhr', 'Dhuhr', noon, True), ('asr', 'Asr', asr, True),
                                  ('maghrib', 'Maghrib', sunset, True), ('isha', 'Isha', isha, True)):
        if hours is None:
            continue
        hours = hours - c if key == 'sunrise' else hours + c
        out.append((key, label, _minute(_at(d, hours), up)))
    return out


def qibla(lat, lon):
    """The direction of the Kaaba in degrees from north (clockwise)."""
    p1, p2 = math.radians(lat), math.radians(KAABA[0])
    dl = math.radians(KAABA[1] - lon)
    angle = math.degrees(math.atan2(math.sin(dl), math.cos(p1) * math.tan(p2) - math.sin(p1) * math.cos(dl)))
    return angle % 360


COMPASS = ('north', 'north-northeast', 'northeast', 'east-northeast', 'east', 'east-southeast', 'southeast',
           'south-southeast', 'south', 'south-southwest', 'southwest', 'west-southwest', 'west', 'west-northwest',
           'northwest', 'north-northwest')


def compass_word(deg):
    return COMPASS[int((deg % 360) / 22.5 + 0.5) % 16]


# ---------------------------------------------------------------- the holy days
def _day(d, label, kind='feast', remind=True, approx=False, note=''):
    return {'date': d, 'name': label, 'kind': kind, 'remind': remind, 'approx': approx, 'note': note}


def _advent(year):
    """The first Sunday of Advent (between 27 November and 3 December)."""
    d = dt.date(year, 11, 27)
    return d + dt.timedelta(days=(6 - d.weekday()) % 7)


def _christian(year, catholic):
    e = easter(year)
    E = lambda n: e + dt.timedelta(days=n)            # noqa: E731
    days = [_day(E(-46), 'Ash Wednesday', 'fast'), _day(E(-7), 'Palm Sunday'), _day(E(-3), 'Holy Thursday'),
            _day(E(-2), 'Good Friday', 'fast'), _day(E(0), 'Easter Sunday'), _day(E(39), 'Ascension of the Lord'),
            _day(E(49), 'Pentecost'), _day(E(56), 'Trinity Sunday', remind=False),
            _day(dt.date(year, 1, 6), 'Epiphany', remind=False), _day(dt.date(year, 12, 24), 'Christmas Eve'),
            _day(dt.date(year, 12, 25), 'Christmas Day'), _day(_advent(year), 'First Sunday of Advent')]
    if catholic:
        days += [_day(dt.date(year, 1, 1), 'Mary, Mother of God'), _day(E(7), 'Divine Mercy Sunday', remind=False),
                 _day(E(60), 'Corpus Christi'), _day(E(68), 'Sacred Heart of Jesus', remind=False),
                 _day(dt.date(year, 2, 2), 'Presentation of the Lord', remind=False),
                 _day(dt.date(year, 3, 19), 'Saint Joseph', remind=False),
                 _day(dt.date(year, 6, 29), 'Saints Peter and Paul', remind=False),
                 _day(dt.date(year, 8, 15), 'Assumption of Mary'),
                 _day(dt.date(year, 9, 8), 'Nativity of Mary', remind=False),
                 _day(dt.date(year, 11, 1), "All Saints' Day"), _day(dt.date(year, 11, 2), "All Souls' Day"),
                 _day(_advent(year) - dt.timedelta(days=7), 'Christ the King', remind=False)]
        # The Annunciation and the Immaculate Conception move off Holy Week,
        # the Easter octave and the Sundays of Advent.
        ann = dt.date(year, 3, 25)
        if E(-7) <= ann <= E(7):
            ann = E(8)
        imm = dt.date(year, 12, 8)
        if imm.weekday() == 6:
            imm += dt.timedelta(days=1)
        days += [_day(ann, 'Annunciation of the Lord', remind=False), _day(imm, 'Immaculate Conception')]
    else:
        days += [_day(dt.date(year, 10, 31), 'Reformation Day'),
                 _day(dt.date(year, 11, 1), "All Saints' Day", remind=False)]
    return days


def _islam(year, adjust):
    out = []
    for m, d, label, kind, remind in ((1, 1, 'Islamic New Year', 'feast', True), (1, 10, 'Day of Ashura', 'fast', True),
                                      (3, 12, 'Mawlid an-Nabi', 'feast', True), (7, 27, "Isra' and Mi'raj", 'feast', True),
                                      (8, 15, "Nisfu Sha'ban", 'feast', False), (9, 1, 'First day of Ramadan', 'fast', True),
                                      (9, 17, 'Nuzul al-Quran', 'feast', False), (9, 27, 'Laylat al-Qadr', 'feast', False),
                                      (10, 1, 'Eid al-Fitr', 'feast', True), (12, 9, 'Day of Arafah', 'fast', True),
                                      (12, 10, 'Eid al-Adha', 'feast', True)):
        for g in astro.hijri_in_year(year, m, d, adjust):
            out.append(_day(g, label, kind, remind, approx=True, note='The sighting of the moon decides; it can be a day off.'))
    return out


def _moon_days(year, phase, label, remind=False, tz=None):
    tz = tz if tz is not None else dt.datetime.now().astimezone().utcoffset().total_seconds() / 3600
    out = []
    for jd, _p in astro.phases_between(dt.date(year, 1, 1) - dt.timedelta(days=2), dt.date(year + 1, 1, 2), (phase,)):
        d = astro.datetime_from_jd(jd, tz).date()
        if d.year == year:
            out.append(_day(d, label, 'moon', remind, approx=False))
    return out


def _full_moon_in(start, end, tz):
    for jd, _p in astro.phases_between(start - dt.timedelta(days=1), end + dt.timedelta(days=1), (0.5,)):
        d = astro.datetime_from_jd(jd, tz)
        if start <= d.date() <= end:
            return jd, d
    return None, None


def _new_moon_in(start, end, tz):
    for jd, _p in astro.phases_between(start - dt.timedelta(days=1), end + dt.timedelta(days=1), (0,)):
        d = astro.datetime_from_jd(jd, tz)
        if start <= d.date() <= end:
            return jd, d
    return None, None


def diwali(year):
    """Diwali (Lakshmi Puja): the evening of the new moon of Kartika
    (Amavasya), in India; approximate."""
    _jd, nm = _diwali_moon(year)
    if nm is None:
        return None
    return nm.date() if nm.hour * 60 + nm.minute >= 18 * 60 + 30 else nm.date() - dt.timedelta(days=1)


# The Hindu lunar months (amanta) take the name of the sign the sun enters
# while they last: Phalguna has Meena (about 14 March), Chaitra Mesha,
# Bhadrapada Kanya, Ashvin Tula (about 17 October).
def _month_of(year, rashi):
    return astro.lunar_month_with(astro.sankranti(year, rashi))


def _full_in(start, end):
    for jd, _p in astro.phases_between(astro.datetime_from_jd(start).date(),
                                       astro.datetime_from_jd(end).date() + dt.timedelta(days=1), (0.5,)):
        if start <= jd <= end:
            return jd
    return None


def _diwali_moon(year):
    """The new moon that ends Ashvin: (Julian day, time in India)."""
    _start, end = _month_of(year, 6)
    return end, astro.datetime_from_jd(end, 5.5)


def _holi_moon(year):
    """The full moon of Phalguna: (Julian day, time in India)."""
    start, end = _month_of(year, 11)
    jd = _full_in(start, end)
    return (jd, astro.datetime_from_jd(jd, 5.5)) if jd else (None, None)


def holi(year):
    _jd, fm = _holi_moon(year)
    if fm is None:
        return None
    eve = fm.date() if fm.hour * 60 + fm.minute >= 18 * 60 + 30 else fm.date() - dt.timedelta(days=1)
    return eve + dt.timedelta(days=1)


def nyepi(year):
    """(date, approximate) of Nyepi, the Saka new year of Bali."""
    if year in NYEPI:
        return dt.date(year, *NYEPI[year]), False
    _jd, nm = _new_moon_in(dt.date(year, 3, 1), dt.date(year, 4, 5), 8.0)
    return (nm.date() if nm is not None else dt.date(year, 3, 20)), True


def _hindu(year):
    out = []
    ny, approx = nyepi(year)
    out.append(_day(ny, 'Nyepi (Day of Silence)', 'holy', True, approx,
                    'Saka new year; the day before: Tawur Kesanga and the ogoh-ogoh.'))
    for index, label, remind in ((73, 'Galungan', True), (83, 'Kuningan', True), (209, 'Saraswati', True),
                                 (0, 'Banyu Pinaruh', False), (3, 'Pagerwesi', True)):
        for d in astro.pawukon_days(year, index):
            out.append(_day(d, label, 'feast', remind))
    out += _moon_days(year, 0.5, 'Purnama (full moon)', False) + _moon_days(year, 0.0, 'Tilem (new moon)', False)
    for fn, label in ((diwali, 'Diwali'), (holi, 'Holi')):
        d = fn(year)
        if d:
            out.append(_day(d, label, 'feast', True, approx=True, note='Celebrated in India; the date can be a day off.'))
    return out


def vesak(year, tz):
    """Vesak/Waisak: the first full moon from 7 May on (local date)."""
    _jd, fm = _full_moon_in(dt.date(year, 5, 7), dt.date(year, 6, 10), tz)
    return _jd, fm


def _buddhist(year, tz):
    out = []
    jd, fm = vesak(year, tz)
    if jd is not None:
        out.append(_day(fm.date(), 'Vesak (Waisak)', 'holy', True, approx=True,
                        note='Birth, awakening and passing of the Buddha; the full moon of Vesakha.'))
        for months, label, remind in ((-3, 'Magha Puja', True), (2, 'Asalha Puja', True), (5, 'Pavarana (end of Vassa)', True)):
            d = astro.datetime_from_jd(jd + months * astro.SYNODIC, tz).date()
            # The phase is taken again near that day (the months differ in length).
            near = _full_moon_in(d - dt.timedelta(days=3), d + dt.timedelta(days=3), tz)[1]
            when = near.date() if near is not None else d
            out.append(_day(when, label, 'holy', remind, approx=True))
            if months == 2:
                out.append(_day(when + dt.timedelta(days=1), 'Start of Vassa', 'holy', False, True))
            if months == 5:
                out.append(_day(when + dt.timedelta(days=1), 'Kathina season begins', 'feast', True, True))
    for phase, label in ((0.0, 'Uposatha (new moon)'), (0.5, 'Uposatha (full moon)')):
        out += _moon_days(year, phase, label, False, tz)
    return out


def _jewish(year):
    out = []
    hy_autumn = year + 3761          # Tishri … Kislev of this Gregorian year
    hy_spring = year + 3760          # Tevet … Elul
    H = astro.hebrew_to_date
    note = 'Begins at sunset the evening before.'
    for hy, m, d, label, kind, remind in (
            (hy_autumn, 7, 1, 'Rosh Hashanah', 'holy', True), (hy_autumn, 7, 10, 'Yom Kippur', 'fast', True),
            (hy_autumn, 7, 15, 'Sukkot', 'holy', True), (hy_autumn, 7, 22, 'Shemini Atzeret', 'holy', True),
            (hy_autumn, 7, 23, 'Simchat Torah', 'feast', True), (hy_autumn, 9, 25, 'Hanukkah (first day)', 'feast', True),
            (hy_spring, 11, 15, "Tu BiShvat", 'feast', False), (hy_spring, 1, 15, 'Passover (Pesach)', 'holy', True),
            (hy_spring, 1, 27, 'Yom HaShoah', 'observance', False), (hy_spring, 2, 18, 'Lag BaOmer', 'feast', False),
            (hy_spring, 3, 6, 'Shavuot', 'holy', True)):
        g = H(hy, m, d)
        if g.year == year:
            out.append(_day(g, label, kind, remind, note=note))
    # Purim: 14 Adar, or 14 Adar II in a leap year.
    for hy in (hy_spring, hy_autumn):
        g = H(hy, 13 if astro.hebrew_leap(hy) else 12, 14)
        if g.year == year:
            out.append(_day(g, 'Purim', 'feast', True, note=note))
    # Tisha B'Av: 9 Av, the day after when it falls on Shabbat.
    g = H(hy_spring, 5, 9)
    if g.weekday() == 5:
        g += dt.timedelta(days=1)
    if g.year == year:
        out.append(_day(g, "Tisha B'Av", 'fast', True, note=note))
    # Hanukkah of the year before can also reach into January (nothing to add).
    return out


def _sikh(year, tz):
    out = [_day(dt.date(year, 1, 5), 'Guru Gobind Singh Ji Prakash Purab', 'feast', True,
                note='Nanakshahi calendar; many gurdwaras follow the moon.'),
           _day(dt.date(year, 3, 14), 'Sikh New Year (Nanakshahi)', 'feast', False),
           _day(dt.date(year, 4, 14), 'Vaisakhi (Khalsa Sajna Divas)', 'holy', True),
           _day(dt.date(year, 6, 16), 'Shaheedi Purab of Guru Arjan Dev Ji', 'observance', True,
                note='Nanakshahi calendar.'),
           _day(dt.date(year, 9, 1), 'First installation of Guru Granth Sahib', 'feast', False),
           _day(dt.date(year, 11, 24), 'Shaheedi Purab of Guru Tegh Bahadur Ji', 'observance', True,
                note='Nanakshahi calendar.')]
    fm = kartik_purnima(year)
    if fm is not None:
        out.append(_day(fm, 'Guru Nanak Dev Ji Gurpurab', 'holy', True, approx=True,
                        note='The full moon of Kartik.'))
    d = diwali(year)
    if d:
        out.append(_day(d, 'Bandi Chhor Divas', 'feast', True, approx=True))
    d = holi(year)
    if d:
        out.append(_day(d + dt.timedelta(days=1), 'Hola Mohalla', 'feast', False, approx=True))
    return out


TEHRAN = (35.6892, 51.389, 3.5)


def naw_ruz(year, close=None):
    """Naw-Rúz: the day of the March equinox when it comes before sunset
    in Tehran, else the day after. `close` (a list) gets True when the two
    are less than ten minutes apart (then the date can be a day off)."""
    eq = astro.solar_term(year, 0)
    d = astro.datetime_from_jd(eq, TEHRAN[2])
    sunset = astro.sun_angle_time(d.date(), TEHRAN[0], TEHRAN[1], TEHRAN[2], 0.833, 1) or 18.2
    at = d.hour + d.minute / 60.0 + d.second / 3600.0
    if close is not None:
        close.append(abs(at - sunset) < 10 / 60.0)
    return d.date() if at < sunset else d.date() + dt.timedelta(days=1)


def twin_birthdays(year):
    """The Birth of the Báb and of Bahá'u'lláh: the first and second day
    after the eighth new moon after Naw-Rúz (Tehran)."""
    nr = naw_ruz(year)
    moons = [jd for jd, _p in astro.phases_between(nr + dt.timedelta(days=1), dt.date(year + 1, 1, 31), (0,))]
    if len(moons) < 8:
        return None
    t = astro.datetime_from_jd(moons[7], TEHRAN[2])
    sunset = astro.sun_angle_time(t.date(), TEHRAN[0], TEHRAN[1], TEHRAN[2], 0.833, 1) or 17.5
    first = t.date() + dt.timedelta(days=1 if t.hour + t.minute / 60.0 < sunset else 2)
    return first, first + dt.timedelta(days=1)


BADI_MONTHS = ('Bahá', 'Jalál', 'Jamál', "'Aẓamat", 'Núr', 'Raḥmat', 'Kalimát', 'Kamál', "Asmá'", "'Izzat",
               'Mashíyyat', "'Ilm", 'Qudrat', 'Qawl', "Masá'il", 'Sharaf', 'Sulṭán', 'Mulk', "'Alá'")


def _bahai(year):
    close = []
    nr = naw_ruz(year, close)
    N = lambda n: nr + dt.timedelta(days=n)            # noqa: E731
    note = 'Begins at sunset the evening before.'
    out = [_day(nr, 'Naw-Rúz', 'holy', True, approx=bool(close and close[0]), note=note), _day(N(31), 'First Day of Riḍván', 'holy', True, note=note),
           _day(N(39), 'Ninth Day of Riḍván', 'holy', True, note=note), _day(N(42), 'Twelfth Day of Riḍván', 'holy', True, note=note),
           _day(N(64), 'Declaration of the Báb', 'holy', True, note=note),
           _day(N(69), "Ascension of Bahá'u'lláh", 'holy', True, note=note),
           _day(N(111), 'Martyrdom of the Báb', 'holy', True, note=note),
           _day(N(250), 'Day of the Covenant', 'feast', False), _day(N(252), "Ascension of 'Abdu'l-Bahá", 'observance', False)]
    twins = twin_birthdays(year)
    if twins:
        out += [_day(twins[0], 'Birth of the Báb', 'holy', True, note=note),
                _day(twins[1], "Birth of Bahá'u'lláh", 'holy', True, note=note)]
    nxt = naw_ruz(year + 1)
    fast = nxt - dt.timedelta(days=19)
    out.append(_day(fast, 'The Fast begins (19 days)', 'fast', True))
    for i in range(18):
        out.append(_day(N(19 * i), 'Feast of ' + BADI_MONTHS[i], 'feast', False))
    out.append(_day(fast, "Feast of 'Alá'", 'feast', False))
    return [x for x in out if x['date'].year == year]


def badi_date(d):
    """(day, month name, year B.E.) of the Badí' calendar, or Ayyám-i-Há."""
    nr = naw_ruz(d.year)
    if d < nr:
        nr = naw_ruz(d.year - 1)
    n = (d - nr).days
    year = nr.year - 1843
    if n < 18 * 19:
        return n % 19 + 1, BADI_MONTHS[n // 19], year
    fast = naw_ruz(nr.year + 1) - dt.timedelta(days=19)
    if d >= fast:
        return (d - fast).days + 1, BADI_MONTHS[18], year
    return n - 18 * 19 + 1, 'Ayyám-i-Há', year


def _jain(year):
    out = []
    start, end = _month_of(year, 0)                       # Chaitra
    jd = _full_in(start, end)
    if jd is not None:
        out.append(_day(astro.datetime_from_jd(jd, 5.5).date() - dt.timedelta(days=2), 'Mahavir Jayanti', 'holy', True,
                        approx=True))
    start, _end = _month_of(year, 5)                      # Bhadrapada
    if start:
        samv = astro.datetime_from_jd(start, 5.5).date() + dt.timedelta(days=4)
        out.append(_day(samv - dt.timedelta(days=7), 'Paryushana begins', 'fast', True, approx=True))
        out.append(_day(samv, 'Samvatsari (forgiveness day)', 'holy', True, approx=True))
    d = diwali(year)
    if d:
        out.append(_day(d, 'Diwali (Nirvana of Mahavira)', 'holy', True, approx=True))
        out.append(_day(d + dt.timedelta(days=1), 'Jain New Year', 'feast', False, approx=True))
    fm = kartik_purnima(year)
    if fm is not None:
        out.append(_day(fm, 'Kartik Purnima', 'feast', False, approx=True))
    return out


def kartik_purnima(year):
    """The full moon after Diwali (India)."""
    jd, _nm = _diwali_moon(year)
    if jd is None:
        return None
    for fjd, _p in astro.phases_between(astro.datetime_from_jd(jd).date(), astro.datetime_from_jd(jd + 20).date(), (0.5,)):
        return astro.datetime_from_jd(fjd, 5.5).date()
    return None


def _shinto(year):
    jst = 9.0
    setsubun = astro.datetime_from_jd(astro.solar_term(year, 315), jst).date() - dt.timedelta(days=1)
    spring = astro.datetime_from_jd(astro.solar_term(year, 0), jst).date()
    autumn = astro.datetime_from_jd(astro.solar_term(year, 180), jst).date()
    out = [_day(dt.date(year, 1, 1), 'Shōgatsu (New Year, Hatsumōde)'), _day(setsubun, 'Setsubun'),
           _day(dt.date(year, 3, 3), 'Hina Matsuri', remind=False), _day(spring, 'Shunbun no Hi (spring equinox)'),
           _day(dt.date(year, 5, 5), 'Tango no Sekku', remind=False), _day(dt.date(year, 6, 30), 'Nagoshi no Ōharae'),
           _day(dt.date(year, 7, 7), 'Tanabata', remind=False), _day(dt.date(year, 8, 13), 'Obon begins'),
           _day(autumn, 'Shūbun no Hi (autumn equinox)'), _day(dt.date(year, 11, 15), 'Shichi-Go-San', remind=False),
           _day(dt.date(year, 11, 23), 'Niiname-sai'), _day(dt.date(year, 12, 31), 'Toshikoshi no Ōharae')]
    return out


def _taoist(year):
    out = []
    for m, d, label, remind in ((1, 1, 'Chinese New Year', True), (1, 9, 'Birthday of the Jade Emperor', True),
                                (1, 15, 'Lantern Festival (Shangyuan)', True), (2, 15, 'Birthday of Laozi', True),
                                (5, 5, 'Dragon Boat Festival', True), (7, 7, 'Qixi', False),
                                (7, 15, 'Zhongyuan (Ghost Festival)', True), (8, 15, 'Mid-Autumn Festival', True),
                                (9, 9, 'Double Ninth Festival', True), (10, 15, 'Xiayuan Festival', False),
                                (12, 8, 'Laba Festival', False)):
        # The last lunar months reach into January of the next year.
        for lunar_year in (year - 1, year):
            g = astro.chinese_date(lunar_year, m, d)
            if g is not None and g.year == year:
                out.append(_day(g, label, 'feast', remind))
    out.append(_day(astro.datetime_from_jd(astro.solar_term(year, 15), astro.CHINA_TZ).date(), 'Qingming', 'feast', True))
    out.append(_day(astro.datetime_from_jd(astro.solar_term(year, 270), astro.CHINA_TZ).date(), 'Dongzhi (winter solstice)',
                    'feast', False))
    return out


UN_DAYS = ((2, 21, 'International Mother Language Day'), (3, 8, "International Women's Day"),
           (4, 7, 'World Health Day'), (4, 22, 'Earth Day'), (6, 5, 'World Environment Day'),
           (8, 12, 'International Youth Day'), (9, 8, 'International Literacy Day'),
           (9, 21, 'International Day of Peace'), (10, 5, "World Teachers' Day"), (10, 16, 'World Food Day'),
           (11, 20, "World Children's Day"), (12, 10, 'Human Rights Day'))


def _secular(year):
    out = [_day(dt.date(year, m, d), label, 'observance', False) for m, d, label in UN_DAYS]
    tz = dt.datetime.now().astimezone().utcoffset().total_seconds() / 3600
    for lon, label in ((0, 'March equinox'), (90, 'June solstice'), (180, 'September equinox'), (270, 'December solstice')):
        out.append(_day(astro.datetime_from_jd(astro.solar_term(year, lon), tz).date(), label, 'season', False))
    return out


def custom_days(cfg, year):
    """Days of one's own: lines 'MM-DD Name' (every year) or 'YYYY-MM-DD
    Name' (once) in Eduka-Settings, and an iCalendar file or link."""
    out = []
    for line in str(cfg.get('faith_custom') or '').splitlines():
        m = re.match(r'^\s*(?:(\d{4})-)?(\d{1,2})-(\d{1,2})\s+(.{1,80})$', line)
        if not m:
            continue
        y = int(m.group(1)) if m.group(1) else year
        try:
            d = dt.date(y, int(m.group(2)), int(m.group(3)))
        except ValueError:
            continue
        if d.year == year:
            out.append(_day(d, m.group(4).strip(), 'custom', True))
    source = str(cfg.get('faith_ical') or '').strip()
    if source:
        try:
            import eduka_notch_data as nd
            for e in nd.parse_ics(nd.fetch_ics(source, max_age=6 * 3600)):
                start = e.get('start')
                start = start.date() if isinstance(start, dt.datetime) else start
                if isinstance(start, dt.date) and start.year == year:
                    out.append(_day(start, e.get('title') or '—', 'custom', True))
        except Exception:
            pass
    return out


_CACHE = {}


def holy_days(rid, year, cfg=None):
    """The holy days of a religion in a year, sorted (cached)."""
    cfg = cfg or {}
    adjust = int(cfg.get('hijri_adjust', 0) or 0)
    tz = dt.datetime.now().astimezone().utcoffset().total_seconds() / 3600
    key = (rid, year, adjust, tz, str(cfg.get('faith_custom') or ''), str(cfg.get('faith_ical') or ''))
    if key in _CACHE:
        return _CACHE[key]
    try:
        days = {'catholic': lambda: _christian(year, True), 'protestant': lambda: _christian(year, False),
                'islam': lambda: _islam(year, adjust), 'hindu': lambda: _hindu(year), 'buddhist': lambda: _buddhist(year, tz),
                'jewish': lambda: _jewish(year), 'sikh': lambda: _sikh(year, tz), 'bahai': lambda: _bahai(year),
                'jain': lambda: _jain(year), 'shinto': lambda: _shinto(year), 'taoist': lambda: _taoist(year),
                'adat': lambda: [], 'secular': lambda: _secular(year)}[rid]()
    except KeyError:
        days = []
    days = sorted([x for x in days + custom_days(cfg, year) if x['date'].year == year],
                  key=lambda x: (x['date'], x['kind'] == 'moon'))
    for x in days:
        x['religion'] = rid
    if len(_CACHE) > 80:
        _CACHE.clear()
    _CACHE[key] = days
    return days


def days_on(cfg, date):
    """The holy days of the chosen religions on a date."""
    out = []
    for rid in cfg.get('religions') or []:
        out += [x for x in holy_days(rid, date.year, cfg) if x['date'] == date]
    return out


def upcoming(rid, cfg, today=None, count=12, moons=False):
    today = today or dt.date.today()
    out = []
    for y in (today.year, today.year + 1):
        out += [x for x in holy_days(rid, y, cfg) if x['date'] >= today and (moons or x['kind'] != 'moon')]
    return out[:count]


# ---------------------------------------------------------------- today in each calendar
def liturgical_season(d):
    """(season, week, color) of the Roman calendar."""
    e = easter(d.year)
    advent = _advent(d.year)
    baptism = dt.date(d.year, 1, 7) + dt.timedelta(days=(6 - dt.date(d.year, 1, 7).weekday()) % 7)
    ash = e - dt.timedelta(days=46)
    pentecost = e + dt.timedelta(days=49)
    sunday = d - dt.timedelta(days=(d.weekday() + 1) % 7)
    if d >= advent and d < dt.date(d.year, 12, 25):
        week = (sunday - advent).days // 7 + 1
        return 'Advent', week, 'rose' if (week == 3 and d.weekday() == 6) else 'purple'
    if d >= dt.date(d.year, 12, 25) or d < baptism:
        return 'Christmas', 0, 'white'
    if d < ash:
        return 'Ordinary Time', (d - baptism).days // 7 + 1, 'green'
    if d < e - dt.timedelta(days=3):
        week = (sunday - (ash + dt.timedelta(days=4))).days // 7 + 1 if d >= ash + dt.timedelta(days=4) else 0
        return 'Lent', week, 'rose' if (week == 4 and d.weekday() == 6) else ('red' if d == e - dt.timedelta(days=7) else 'purple')
    if d < e:
        return 'Easter Triduum', 0, 'red' if d == e - dt.timedelta(days=2) else 'white'
    if d <= pentecost:
        return 'Easter', (sunday - e).days // 7 + 1, 'red' if d == pentecost else 'white'
    king = advent - dt.timedelta(days=7)
    return 'Ordinary Time', 34 - (king - sunday).days // 7, 'green'


SEASON_COLORS = {'purple': '#7e3ba8', 'rose': '#d9739f', 'white': '#d4b45c', 'green': '#2e8b57', 'red': '#c0392b'}


def today_lines(rid, cfg, d=None, tr=None):
    """(title, detail, color) of today in the calendar of a religion; `tr`
    translates the words (eduka_common._). An empty title means: the date
    of the ordinary calendar (the caller writes it in the language of the
    desktop)."""
    d = d or dt.date.today()
    tr = tr or (lambda text: text)
    if rid in ('catholic', 'protestant'):
        season, week, col = liturgical_season(d)
        detail = tr('{season}, week {n}').replace('{season}', tr(season)).replace('{n}', str(week)) if week else tr(season)
        return '', detail, SEASON_COLORS.get(col, color(rid))
    if rid == 'islam':
        y, m, day = astro.hijri_from_date(d, int(cfg.get('hijri_adjust', 0) or 0))
        detail = tr('Ramadan, day {n}').replace('{n}', str(day)) if m == 9 else ''
        return f'{day} {tr(astro.HIJRI_MONTHS[m - 1])} {y} H', detail, color(rid)
    if rid == 'jewish':
        y, m, day = astro.hebrew_from_date(d)
        return f'{day} {astro.hebrew_month_name(m, y)} {y}', tr('Shabbat') if d.weekday() == 5 else '', color(rid)
    if rid == 'hindu':
        _n, wuku, sapta, panca = astro.pawukon(d)
        ny, _a = nyepi(d.year)
        saka = d.year - (78 if d >= ny else 79)
        return f'{sapta} {panca} {wuku}', tr('Saka year {n}').replace('{n}', str(saka)), color(rid)
    if rid == 'buddhist':
        tz = dt.datetime.now().astimezone().utcoffset().total_seconds() / 3600
        _jd, fm = vesak(d.year, tz)
        be = d.year + (544 if fm is not None and d >= fm.date() else 543)
        age = astro.moon_age(astro.jd_from_date(d, 12 - tz))
        return tr('Buddhist Era {n}').replace('{n}', str(be)), tr(_moon_word(age)), color(rid)
    if rid == 'bahai':
        day, month, y = badi_date(d)
        return f'{day} {month} {y} B.E.', '', color(rid)
    if rid == 'sikh':
        ns = d.year - (1468 if d >= dt.date(d.year, 3, 14) else 1469)
        return tr('Nanakshahi year {n}').replace('{n}', str(ns)), '', color(rid)
    if rid == 'taoist':
        cd = astro.chinese_from_date(d)
        if cd:
            m, day, leap = cd
            title = tr('Lunar month {m}, day {d}').replace('{m}', str(m) + (' (' + tr('leap') + ')' if leap else ''))
            return title.replace('{d}', str(day)), tr('Year of the {animal}').replace('{animal}', tr(_zodiac_animal(d))), color(rid)
    if rid == 'jain':
        vns = d.year + (527 if d > (diwali(d.year) or dt.date(d.year, 11, 1)) else 526)
        return tr('Vira Nirvana Samvat {n}').replace('{n}', str(vns)), '', color(rid)
    if rid == 'shinto':
        return '', tr('Tsukinami-sai') if d.day in (1, 15) else '', color(rid)
    return '', '', color(rid)


ZODIAC = ('Rat', 'Ox', 'Tiger', 'Rabbit', 'Dragon', 'Snake', 'Horse', 'Goat', 'Monkey', 'Rooster', 'Dog', 'Pig')


def _zodiac_animal(d):
    cny = astro.chinese_date(d.year, 1, 1) or dt.date(d.year, 2, 1)
    y = d.year if d >= cny else d.year - 1
    return ZODIAC[(y - 2020) % 12]


def _moon_word(age):
    if age < 1.0 or age > 28.5:
        return 'New moon'
    if 6.4 <= age <= 8.4:
        return 'First quarter'
    if 13.8 <= age <= 15.8:
        return 'Full moon'
    if 21.1 <= age <= 23.1:
        return 'Last quarter'
    return 'Waxing moon' if age < 14.8 else 'Waning moon'


# ---------------------------------------------------------------- the day's worship
def _item(d, hours_or_dt, key, label, remind=True, note=''):
    t = hours_or_dt if isinstance(hours_or_dt, dt.datetime) else _at(d, hours_or_dt)
    return {'time': t, 'key': key, 'name': label, 'remind': remind, 'note': note}


def _service_time(cfg):
    value = str(cfg.get('faith_service') or '')
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', value)
    return int(m.group(1)) + int(m.group(2)) / 60.0 if m else None


def schedule(rid, cfg, d, loc):
    """The worship of a day: [{'time', 'key', 'name', 'remind', 'note'}]."""
    lat, lon, tz = loc['lat'], loc['lon'], loc['tz']
    sun = astro.sun_times(d, lat, lon, tz)
    out = []
    service = _service_time(cfg)
    holy = [x for x in holy_days(rid, d.year, cfg) if x['date'] == d and x['kind'] != 'moon']
    if rid == 'islam':
        for key, label, t in prayer_times(d, loc, cfg.get('prayer_method', 'kemenag'), cfg.get('asr_school', 'shafii')):
            if key == 'dhuhr' and d.weekday() == 4:
                label = "Jumu'ah (Friday prayer)"
            out.append(_item(d, t, key, label, key not in ('imsak', 'sunrise')))
    elif rid == 'catholic':
        out += [_item(d, 6, 'angelus6', 'Angelus'), _item(d, 12, 'angelus12', 'Angelus'),
                _item(d, 15, 'mercy', 'Hour of Divine Mercy', False), _item(d, 18, 'angelus18', 'Angelus')]
        if service is not None and (d.weekday() == 6 or any(x['remind'] and x['kind'] != 'fast' for x in holy)):
            out.append(_item(d, service, 'mass', 'Holy Mass'))
    elif rid == 'protestant':
        if service is not None and (d.weekday() == 6 or any(x['remind'] for x in holy)):
            out.append(_item(d, service, 'service', 'Worship service'))
        out.append(_item(d, 6.5, 'devotion', 'Morning devotion', False))
    elif rid == 'hindu':
        out += [_item(d, 6, 'trisandhya6', 'Puja Trisandhya'), _item(d, 12, 'trisandhya12', 'Puja Trisandhya'),
                _item(d, 18, 'trisandhya18', 'Puja Trisandhya')]
    elif rid == 'buddhist':
        if sun['sunrise'] is not None:
            out.append(_item(d, sun['sunrise'], 'morning', 'Morning chanting', False))
        if sun['sunset'] is not None:
            out.append(_item(d, sun['sunset'] + 1, 'evening', 'Evening chanting and meditation', False))
        if any(x['kind'] == 'moon' for x in holy_days(rid, d.year, cfg) if x['date'] == d):
            out.append(_item(d, 8, 'uposatha', 'Uposatha: the eight precepts and the monastery'))
    elif rid == 'jewish':
        if sun['sunrise'] is not None:
            out.append(_item(d, sun['sunrise'], 'shacharit', 'Shacharit (morning prayer)', False))
        if sun['noon'] is not None:
            out.append(_item(d, sun['noon'] + 0.5, 'mincha', 'Mincha (afternoon prayer)', False))
        night = astro.sun_angle_time(d, lat, lon, tz, 8.5, 1)
        if night is not None:
            out.append(_item(d, night, 'maariv', 'Maariv (evening prayer)', False))
        if d.weekday() == 4 and sun['sunset'] is not None:
            out.append(_item(d, sun['sunset'] - 0.3, 'candles', 'Shabbat candle lighting'))
        if d.weekday() == 5 and night is not None:
            out.append(_item(d, night, 'havdalah', 'Havdalah (Shabbat ends)'))
    elif rid == 'sikh':
        if sun['sunrise'] is not None:
            out.append(_item(d, max(3.0, sun['sunrise'] - 2), 'amritvela', 'Amrit Vela and Nitnem', False))
        if sun['sunset'] is not None:
            out.append(_item(d, sun['sunset'], 'rehras', 'Rehras Sahib'))
        out.append(_item(d, 21, 'sohila', 'Kirtan Sohila', False))
    elif rid == 'bahai':
        if sun['noon'] is not None:
            out.append(_item(d, sun['noon'], 'obligatory', 'Short obligatory prayer (noon to sunset)'))
        nr = naw_ruz(d.year)
        if nr - dt.timedelta(days=19) <= d < nr and sun['sunrise'] is not None and sun['sunset'] is not None:
            out.append(_item(d, sun['sunrise'], 'fast', 'The Fast: from sunrise'))
            out.append(_item(d, sun['sunset'], 'fastend', 'The Fast: ends at sunset'))
    elif rid == 'jain':
        if sun['sunrise'] is not None:
            out.append(_item(d, sun['sunrise'] + 0.8, 'navkarsi', 'Navkarsi (48 minutes after sunrise)', False))
        if sun['sunset'] is not None:
            out.append(_item(d, sun['sunset'] - 0.5, 'chauvihar', 'Chauvihar: the last meal before sunset'))
            out.append(_item(d, sun['sunset'] + 0.25, 'pratikraman', 'Pratikraman (evening reflection)', False))
    elif rid == 'shinto':
        out.append(_item(d, 7, 'kamidana', 'Morning worship at the kamidana', False))
        if d.day in (1, 15):
            out.append(_item(d, 9, 'tsukinami', 'Tsukinami-sai: a visit to the shrine'))
    elif rid == 'taoist':
        out += [_item(d, 7, 'incense7', 'Morning incense', False), _item(d, 19, 'incense19', 'Evening incense', False)]
        cd = astro.chinese_from_date(d)
        if cd and cd[1] in (1, 15):
            out.append(_item(d, 9, 'offering', 'Offerings (1st and 15th of the lunar month)'))
    return sorted([x for x in out if x['time'] is not None], key=lambda x: x['time'])


# ---------------------------------------------------------------- verses
# (reference, original or '', English text, source) — public-domain
# translations, or the original language with a short meaning.
KJV = 'King James Version (public domain)'
VERSES = {
    'christian': (
        ('Psalm 23:1', '', 'The LORD is my shepherd; I shall not want.', KJV),
        ('John 3:16', '', 'For God so loved the world, that he gave his only begotten Son, that whosoever believeth '
                          'in him should not perish, but have everlasting life.', KJV),
        ('Philippians 4:13', '', 'I can do all things through Christ which strengtheneth me.', KJV),
        ('Matthew 5:9', '', 'Blessed are the peacemakers: for they shall be called the children of God.', KJV),
        ('Proverbs 3:5', '', 'Trust in the LORD with all thine heart; and lean not unto thine own understanding.', KJV),
        ('Psalm 46:1', '', 'God is our refuge and strength, a very present help in trouble.', KJV),
        ('Matthew 11:28', '', 'Come unto me, all ye that labour and are heavy laden, and I will give you rest.', KJV),
        ('Isaiah 40:31', '', 'But they that wait upon the LORD shall renew their strength; they shall mount up with '
                             'wings as eagles; they shall run, and not be weary; and they shall walk, and not faint.', KJV),
        ('Romans 8:28', '', 'And we know that all things work together for good to them that love God, to them who '
                            'are the called according to his purpose.', KJV),
        ('Psalm 119:105', '', 'Thy word is a lamp unto my feet, and a light unto my path.', KJV),
        ('Joshua 1:9', '', 'Have not I commanded thee? Be strong and of a good courage; be not afraid, neither be '
                           'thou dismayed: for the LORD thy God is with thee whithersoever thou goest.', KJV),
        ('Micah 6:8', '', 'He hath shewed thee, O man, what is good; and what doth the LORD require of thee, but to '
                          'do justly, and to love mercy, and to walk humbly with thy God?', KJV),
        ('Luke 6:31', '', 'And as ye would that men should do to you, do ye also to them likewise.', KJV),
        ('1 John 4:8', '', 'He that loveth not knoweth not God; for God is love.', KJV),
    ),
    'islam': (
        ('1:1', 'بسم الله الرحمن الرحيم', 'In the name of Allah, the Beneficent, the Merciful.', 'Pickthall (public domain)'),
        ('94:5-6', 'فإن مع العسر يسرا\nإن مع العسر يسرا', 'But lo! with hardship goeth ease, Lo! with hardship goeth ease.',
         'Pickthall (public domain)'),
        ('13:28', 'ألا بذكر الله تطمئن القلوب', 'Verily in the remembrance of Allah do hearts find rest!',
         'Pickthall (public domain)'),
        ('2:152', 'فاذكروني أذكركم واشكروا لي ولا تكفرون', 'Therefore remember Me, I will remember you. Give thanks to Me, '
                                                        'and reject not Me.', 'Pickthall (public domain)'),
        ('2:153', 'يا أيها الذين آمنوا استعينوا بالصبر والصلاة إن الله مع الصابرين',
         'O ye who believe! Seek help in steadfastness and prayer. Lo! Allah is with the steadfast.',
         'Pickthall (public domain)'),
        ('2:286', 'لا يكلف الله نفسا إلا وسعها', 'Allah tasketh not a soul beyond its scope.', 'Pickthall (public domain)'),
        ('20:114', 'رب زدني علما', 'My Lord! Increase me in knowledge.', 'Pickthall (public domain)'),
        ('65:3', 'ومن يتوكل على الله فهو حسبه', 'And whosoever putteth his trust in Allah, He will suffice him.',
         'Pickthall (public domain)'),
        ('112:1', 'قل هو الله أحد', 'Say: He is Allah, the One!', 'Pickthall (public domain)'),
    ),
    'jewish': (
        ('Deuteronomy 6:4', 'שְׁמַע יִשְׂרָאֵל יְהוָה אֱלֹהֵינוּ יְהוָה אֶחָד', 'Hear, O Israel: the LORD our God, the LORD is one.',
         'JPS 1917 (public domain)'),
        ('Psalms 23:1', '', 'The LORD is my shepherd; I shall not want.', 'JPS 1917 (public domain)'),
        ('Leviticus 19:18', '', 'Thou shalt love thy neighbour as thyself: I am the LORD.', 'JPS 1917 (public domain)'),
        ('Micah 6:8', '', 'It hath been told thee, O man, what is good, and what the LORD doth require of thee: only to '
                          'do justly, and to love mercy, and to walk humbly with thy God.', 'JPS 1917 (public domain)'),
        ('Psalms 121:1-2', '', 'I will lift up mine eyes unto the mountains: from whence shall my help come? My help '
                               'cometh from the LORD, who made heaven and earth.', 'JPS 1917 (public domain)'),
        ('Pirkei Avot 1:14', '', 'If I am not for myself, who will be for me? And if I am only for myself, what am I? '
                                 'And if not now, when?', 'Hillel'),
    ),
    'hindu': (
        ('Bhagavad Gita 2:47', 'कर्मण्येवाधिकारस्ते मा फलेषु कदाचन', 'In short: your part is the work itself, never its '
                                                                    'fruits; do not let the fruits be the reason you act.',
         'Sanskrit, with a short meaning'),
        ('Bhagavad Gita 6:5', 'उद्धरेदात्मनात्मानं नात्मानमवसादयेत्', 'In short: lift yourself up by yourself; do not let '
                                                                    'yourself sink.', 'Sanskrit, with a short meaning'),
        ('Brihadaranyaka Upanishad 1.3.28', 'असतो मा सद्गमय। तमसो मा ज्योतिर्गमय। मृत्योर्मा अमृतं गमय॥',
         'Lead me from the unreal to the real, from darkness to light, from death to immortality.',
         'Sanskrit, with its meaning'),
        ('Rig Veda 1.164.46', 'एकं सद्विप्रा बहुधा वदन्ति', 'Truth is one; the wise call it by many names.',
         'Sanskrit, with its meaning'),
        ('Tri Hita Karana', '', 'In short: live in harmony with God, with other people and with nature.',
         'Balinese Hindu teaching'),
    ),
    'buddhist': (
        ('Dhammapada 1', '', 'All that we are is the result of what we have thought: it is founded on our thoughts, it '
                             'is made up of our thoughts.', 'Max Müller (public domain)'),
        ('Dhammapada 5', '', 'For hatred does not cease by hatred at any time: hatred ceases by love—this is an old rule.',
         'Max Müller (public domain)'),
        ('Dhammapada 103', '', 'If one man conquer in battle a thousand times thousand men, and if another conquer '
                               'himself, he is the greatest of conquerors.', 'Max Müller (public domain)'),
        ('Dhammapada 183', '', "Not to commit any sin, to do good, and to purify one's mind, that is the teaching of "
                               "(all) the Awakened.", 'Max Müller (public domain)'),
        ('Dhammapada 204', '', 'Health is the greatest of gifts, contentedness the best riches; trust is the best of '
                               'relationships, Nirvana the highest happiness.', 'Max Müller (public domain)'),
        ('Dhammapada 223', '', 'Let a man overcome anger by love, let him overcome evil by good; let him overcome the '
                               'greedy by liberality, the liar by truth!', 'Max Müller (public domain)'),
    ),
    'sikh': (
        ('Mool Mantar', 'ੴ ਸਤਿ ਨਾਮੁ ਕਰਤਾ ਪੁਰਖੁ ਨਿਰਭਉ ਨਿਰਵੈਰੁ ਅਕਾਲ ਮੂਰਤਿ ਅਜੂਨੀ ਸੈਭੰ ਗੁਰ ਪ੍ਰਸਾਦਿ ॥',
         'One Creator; Truth is the Name; the Maker, without fear, without hate; timeless, unborn, self-existent; '
         "known by the Guru's grace.", 'Gurmukhi, with its meaning'),
        ('Ardas', 'ਨਾਨਕ ਨਾਮ ਚੜ੍ਹਦੀ ਕਲਾ ਤੇਰੇ ਭਾਣੇ ਸਰਬੱਤ ਦਾ ਭਲਾ', 'Nanak, with the Name comes ever-rising spirit; by Your '
                                                              'will, may all be well.', 'Gurmukhi, with its meaning'),
        ('Guru Nanak', '', 'In short: remember God (Naam Japo), earn honestly (Kirat Karo) and share with others '
                           '(Vand Chhako).', 'The three pillars of Sikhi'),
    ),
    'bahai': (
        ('The Hidden Words (Arabic 1)', '', 'O SON OF SPIRIT! My first counsel is this: Possess a pure, kindly and '
                                            'radiant heart, that thine may be a sovereignty ancient, imperishable and '
                                            'everlasting.', "Bahá'u'lláh"),
        ('Gleanings CXVII', '', 'The earth is but one country, and mankind its citizens.', "Bahá'u'lláh"),
        ('Epistle to the Son of the Wolf', '', 'So powerful is the light of unity that it can illuminate the whole earth.',
         "Bahá'u'lláh"),
    ),
    'jain': (
        ('Tattvartha Sutra 5.21', 'परस्परोपग्रहो जीवानाम्', 'Souls render service to one another.', 'Sanskrit, with its meaning'),
        ('Acharanga', 'अहिंसा परमो धर्मः', 'Non-violence is the highest duty.', 'With its meaning'),
        ('Khamemi', 'खामेमि सव्वे जीवा, सव्वे जीवा खमंतु मे', 'I forgive all living beings; may all living beings forgive me.',
         'Prakrit, with its meaning'),
    ),
    'shinto': (
        ('Makoto', '誠', 'Thought for today: sincerity of heart — act and speak with a true and honest heart.', 'Shinto value'),
        ('Harae', '祓', 'Thought for today: begin again with a clean heart; let go of what makes it heavy.', 'Shinto value'),
        ('Kansha', '感謝', 'Thought for today: give thanks for food, for nature and for the people around you.', 'Shinto value'),
    ),
    'taoist': (
        ('Tao Te Ching 1', '道可道，非常道', 'The Tao that can be trodden is not the enduring and unchanging Tao.',
         'James Legge (public domain)'),
        ('Tao Te Ching 8', '上善若水', 'The highest excellence is like (that of) water.', 'James Legge (public domain)'),
        ('Tao Te Ching 33', '知人者智，自知者明', 'He who knows other men is discerning; he who knows himself is intelligent.',
         'James Legge (public domain)'),
        ('Tao Te Ching 81', '信言不美，美言不信', 'Sincere words are not fine; fine words are not sincere.',
         'James Legge (public domain)'),
    ),
    'adat': (
        ('Thought for today', '', 'Remember the ancestors with gratitude, and keep the land and the community well.', ''),
        ('Thought for today', '', 'What is shared at the sacred house binds the family: give your time to it.', ''),
    ),
    'secular': (
        ('Universal Declaration of Human Rights, Article 1', '', 'All human beings are born free and equal in dignity '
                                                                 'and rights. They are endowed with reason and conscience '
                                                                 'and should act towards one another in a spirit of '
                                                                 'brotherhood.', 'United Nations'),
        ('Analects 15:24', '', 'What you do not want done to yourself, do not do to others.', 'Confucius, tr. James Legge'),
        ('Plato, Apology 38a', '', 'The unexamined life is not worth living.', 'Socrates'),
        ('Meditations 10.16', '', 'No longer talk at all about the kind of man that a good man ought to be, but be such.',
         'Marcus Aurelius, tr. George Long'),
    ),
}
VERSE_GROUP = {'catholic': 'christian', 'protestant': 'christian'}


def verse_of_day(rid, d=None):
    """{'ref', 'original', 'text', 'source'} of the day (the same all day)."""
    d = d or dt.date.today()
    items = VERSES.get(VERSE_GROUP.get(rid, rid)) or VERSES['secular']
    ref, original, text, source = items[(d.toordinal() + sum(map(ord, rid))) % len(items)]
    return {'ref': ref, 'original': original, 'text': text, 'source': source}


def _http_json(url, timeout=8):
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT, 'Accept': 'application/json'})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read(1_000_000).decode('utf-8', 'replace'))


def _clean(text):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', str(text or ''))).strip()


def fetch_verse(rid, verse, lang):
    """The verse in the language of the desktop from an open service
    ({'text', 'original', 'source'}), or None. Run it in a thread; the
    answer is kept for the day."""
    group = VERSE_GROUP.get(rid, rid)
    lang = (lang or 'en').split('_')[0]
    day = dt.date.today().isoformat()
    cache = CACHE_DIR/f'{rid}-{day}-{lang}.json'
    try:
        data = json.loads(cache.read_text(encoding='utf-8'))
        if isinstance(data, dict) and data.get('ref') == verse['ref']:
            return data
    except (OSError, ValueError):
        pass
    out = None
    try:
        if group == 'christian' and lang in ('pt', 'tet'):
            data = _http_json('https://bible-api.com/' + urllib.parse.quote(verse['ref']) + '?translation=almeida')
            if data.get('text'):
                out = {'text': _clean(data['text']), 'source': str(data.get('translation_name') or 'Almeida') + ' · bible-api.com'}
        elif group == 'islam' and lang in ('id', 'pt', 'tet'):
            edition = 'id.indonesian' if lang == 'id' else 'pt.elhayek'
            ref = verse['ref'].split('-')[0]
            data = _http_json(f'https://api.alquran.cloud/v1/ayah/{urllib.parse.quote(ref)}/editions/quran-simple,{edition}')
            items = data.get('data') if isinstance(data.get('data'), list) else []
            if len(items) >= 2 and items[1].get('text'):
                out = {'text': _clean(items[1]['text']), 'original': _clean(items[0].get('text')),
                       'source': str((items[1].get('edition') or {}).get('name') or edition) + ' · alquran.cloud'}
        elif group == 'hindu' and verse['ref'].startswith('Bhagavad Gita '):
            ch, v = verse['ref'].split(' ')[-1].split(':')
            data = _http_json(f'https://vedicscriptures.github.io/slok/{int(ch)}/{int(v)}')
            for key in ('siva', 'purohit', 'gambir', 'adi'):
                part = data.get(key) if isinstance(data.get(key), dict) else {}
                if part.get('et'):
                    out = {'text': _clean(part['et']), 'original': _clean(data.get('slok')),
                           'source': str(part.get('author') or key) + ' · vedicscriptures.github.io'}
                    break
        elif group == 'sikh':
            data = _http_json('https://api.banidb.com/v2/random/G')
            lines = [v for v in data.get('verses') or [] if isinstance(v, dict)][:2]
            gur = ' '.join(_clean((v.get('verse') or {}).get('unicode')) for v in lines)
            en = ' '.join(_clean((((v.get('translation') or {}).get('en') or {}).get('bdb'))) for v in lines)
            if gur and en:
                out = {'text': en, 'original': gur, 'source': 'Sri Guru Granth Sahib · BaniDB', 'ref': 'Hukam'}
    except Exception:
        out = None
    if out:
        out.setdefault('ref', verse['ref'])
        try:
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            cache.write_text(json.dumps(out, ensure_ascii=False), encoding='utf-8')
        except OSError:
            pass
    return out


# ---------------------------------------------------------------- prayers
# {religion: [(title, {language: text})]}: English, and Portuguese and
# Indonesian where they are well known; the original language when it is
# prayed in it.
PRAYERS = {
    'catholic': (
        ('Sign of the Cross', {'en': 'In the name of the Father, and of the Son, and of the Holy Spirit. Amen.',
                               'pt': 'Em nome do Pai, e do Filho, e do Espírito Santo. Amém.',
                               'id': 'Dalam nama Bapa, dan Putra, dan Roh Kudus. Amin.'}),
        ('Our Father', {'en': 'Our Father, who art in heaven, hallowed be thy name; thy kingdom come; thy will be done '
                              'on earth as it is in heaven. Give us this day our daily bread; and forgive us our '
                              'trespasses, as we forgive those who trespass against us; and lead us not into '
                              'temptation, but deliver us from evil. Amen.',
                        'pt': 'Pai nosso, que estais nos céus, santificado seja o vosso nome; venha a nós o vosso reino; '
                              'seja feita a vossa vontade, assim na terra como no céu. O pão nosso de cada dia nos dai '
                              'hoje; perdoai-nos as nossas ofensas, assim como nós perdoamos a quem nos tem ofendido; '
                              'e não nos deixeis cair em tentação, mas livrai-nos do mal. Amém.',
                        'id': 'Bapa kami yang ada di surga, dimuliakanlah nama-Mu. Datanglah kerajaan-Mu. Jadilah '
                              'kehendak-Mu di atas bumi seperti di dalam surga. Berilah kami rezeki pada hari ini, dan '
                              'ampunilah kesalahan kami, seperti kami pun mengampuni yang bersalah kepada kami. Dan '
                              'janganlah masukkan kami ke dalam pencobaan, tetapi bebaskanlah kami dari yang jahat. Amin.'}),
        ('Hail Mary', {'en': 'Hail Mary, full of grace, the Lord is with thee; blessed art thou among women, and blessed '
                             'is the fruit of thy womb, Jesus. Holy Mary, Mother of God, pray for us sinners, now and '
                             'at the hour of our death. Amen.',
                       'pt': 'Ave Maria, cheia de graça, o Senhor é convosco; bendita sois vós entre as mulheres, e '
                             'bendito é o fruto do vosso ventre, Jesus. Santa Maria, Mãe de Deus, rogai por nós, '
                             'pecadores, agora e na hora da nossa morte. Amém.',
                       'id': 'Salam Maria, penuh rahmat, Tuhan sertamu, terpujilah engkau di antara wanita, dan '
                             'terpujilah buah tubuhmu, Yesus. Santa Maria, bunda Allah, doakanlah kami yang berdosa '
                             'ini, sekarang dan waktu kami mati. Amin.'}),
        ('Glory Be', {'en': 'Glory be to the Father, and to the Son, and to the Holy Spirit; as it was in the beginning, '
                            'is now, and ever shall be, world without end. Amen.',
                      'pt': 'Glória ao Pai e ao Filho e ao Espírito Santo. Como era no princípio, agora e sempre. Amém.',
                      'id': 'Kemuliaan kepada Bapa dan Putra dan Roh Kudus, seperti pada permulaan, sekarang, selalu, '
                            'dan sepanjang segala abad. Amin.'}),
        ('The Angelus', {'en': 'V. The Angel of the Lord declared unto Mary. R. And she conceived of the Holy Spirit. '
                               'Hail Mary… V. Behold the handmaid of the Lord. R. Be it done unto me according to thy '
                               'word. Hail Mary… V. And the Word was made flesh. R. And dwelt among us. Hail Mary… '
                               'V. Pray for us, O holy Mother of God. R. That we may be made worthy of the promises of '
                               'Christ. Let us pray: Pour forth, we beseech thee, O Lord, thy grace into our hearts; '
                               'that as we have known the incarnation of Christ, thy Son, by the message of an angel, '
                               'so by his passion and cross we may be brought to the glory of his resurrection. '
                               'Through the same Christ our Lord. Amen.'}),
        ("Apostles' Creed", {'en': 'I believe in God, the Father almighty, Creator of heaven and earth, and in Jesus '
                                   'Christ, his only Son, our Lord, who was conceived by the Holy Spirit, born of the '
                                   'Virgin Mary, suffered under Pontius Pilate, was crucified, died and was buried; he '
                                   'descended into hell; on the third day he rose again from the dead; he ascended into '
                                   'heaven, and is seated at the right hand of God the Father almighty; from there he '
                                   'will come to judge the living and the dead. I believe in the Holy Spirit, the holy '
                                   'catholic Church, the communion of saints, the forgiveness of sins, the resurrection '
                                   'of the body, and life everlasting. Amen.'}),
    ),
    'protestant': (
        ("The Lord's Prayer", {'en': 'Our Father, which art in heaven, hallowed be thy name. Thy kingdom come. Thy will be '
                                     'done in earth, as it is in heaven. Give us this day our daily bread. And forgive us '
                                     'our trespasses, as we forgive them that trespass against us. And lead us not into '
                                     'temptation; but deliver us from evil: for thine is the kingdom, and the power, and '
                                     'the glory, for ever and ever. Amen.',
                               'id': 'Bapa kami yang di sorga, dikuduskanlah nama-Mu, datanglah Kerajaan-Mu, jadilah '
                                     'kehendak-Mu di bumi seperti di sorga. Berikanlah kami pada hari ini makanan kami '
                                     'yang secukupnya dan ampunilah kami akan kesalahan kami, seperti kami juga '
                                     'mengampuni orang yang bersalah kepada kami; dan janganlah membawa kami ke dalam '
                                     'pencobaan, tetapi lepaskanlah kami dari pada yang jahat. Karena Engkaulah yang '
                                     'empunya Kerajaan dan kuasa dan kemuliaan sampai selama-lamanya. Amin.',
                               'pt': 'Pai nosso, que estais nos céus, santificado seja o vosso nome; venha a nós o '
                                     'vosso reino; seja feita a vossa vontade, assim na terra como no céu. O pão nosso '
                                     'de cada dia nos dai hoje; perdoai-nos as nossas ofensas, assim como nós perdoamos '
                                     'a quem nos tem ofendido; e não nos deixeis cair em tentação, mas livrai-nos do mal. '
                                     'Pois vosso é o reino, o poder e a glória para sempre. Amém.'}),
        ('The Doxology', {'en': 'Praise God, from whom all blessings flow; praise him, all creatures here below; praise '
                                'him above, ye heavenly host; praise Father, Son, and Holy Ghost. Amen.'}),
        ('The Blessing (Numbers 6:24-26)', {'en': 'The LORD bless thee, and keep thee: the LORD make his face shine upon '
                                                  'thee, and be gracious unto thee: the LORD lift up his countenance '
                                                  'upon thee, and give thee peace.'}),
    ),
    'islam': (
        ('Al-Fatiha', {'ar': 'بسم الله الرحمن الرحيم\nالحمد لله رب العالمين\nالرحمن الرحيم\nمالك يوم الدين\nإياك نعبد '
                             'وإياك نستعين\nاهدنا الصراط المستقيم\nصراط الذين أنعمت عليهم غير المغضوب عليهم ولا الضالين',
                       'en': 'In the name of Allah, the Beneficent, the Merciful. Praise be to Allah, Lord of the Worlds, '
                             'the Beneficent, the Merciful, Owner of the Day of Judgment. Thee (alone) we worship; Thee '
                             '(alone) we ask for help. Show us the straight path, the path of those whom Thou hast '
                             'favoured; not (the path) of those who earn Thine anger nor of those who go astray. '
                             '(Pickthall)',
                       'id': 'Dengan nama Allah Yang Maha Pengasih, Maha Penyayang. Segala puji bagi Allah, Tuhan '
                             'seluruh alam, Yang Maha Pengasih, Maha Penyayang, Pemilik hari pembalasan. Hanya kepada '
                             'Engkaulah kami menyembah dan hanya kepada Engkaulah kami mohon pertolongan. Tunjukilah '
                             'kami jalan yang lurus, (yaitu) jalan orang-orang yang telah Engkau beri nikmat kepadanya; '
                             'bukan (jalan) mereka yang dimurkai, dan bukan (pula jalan) mereka yang sesat.'}),
        ('Shahada', {'ar': 'أشهد أن لا إله إلا الله وأشهد أن محمدا رسول الله',
                     'en': 'I bear witness that there is no god but Allah, and I bear witness that Muhammad is the '
                           'messenger of Allah.'}),
        ('Rabbana atina (2:201)', {'ar': 'ربنا آتنا في الدنيا حسنة وفي الآخرة حسنة وقنا عذاب النار',
                                   'en': 'Our Lord! Give unto us in the world that which is good and in the Hereafter '
                                         'that which is good, and guard us from the doom of Fire. (Pickthall)'}),
        ('For knowledge (20:114)', {'ar': 'رب زدني علما', 'en': 'My Lord! Increase me in knowledge. (Pickthall)'}),
        ('Istighfar', {'ar': 'أستغفر الله', 'en': 'I seek the forgiveness of Allah.'}),
    ),
    'hindu': (
        ('Gayatri Mantra', {'sa': 'ॐ भूर्भुवः स्वः तत्सवितुर्वरेण्यं भर्गो देवस्य धीमहि धियो यो नः प्रचोदयात्',
                            'en': 'Om bhūr bhuvaḥ svaḥ, tat savitur vareṇyaṃ, bhargo devasya dhīmahi, dhiyo yo naḥ '
                                  'pracodayāt. — We meditate on the radiant light of the Creator; may it inspire our '
                                  'minds. (The first verse of Puja Trisandhya.)'}),
        ('Asato ma', {'sa': 'असतो मा सद्गमय। तमसो मा ज्योतिर्गमय। मृत्योर्मा अमृतं गमय॥',
                      'en': 'Lead me from the unreal to the real, from darkness to light, from death to immortality.'}),
        ('Om Shanti', {'en': 'Om Shanti Shanti Shanti Om — peace in the body, in the mind and in the world. '
                             'Greeting: Om Swastyastu.'}),
    ),
    'buddhist': (
        ('Homage (Namo tassa)', {'pi': 'Namo tassa bhagavato arahato sammāsambuddhassa (3×)',
                                 'en': 'Homage to the Blessed One, the Worthy One, the Fully Awakened One.'}),
        ('The Three Refuges', {'pi': 'Buddhaṃ saraṇaṃ gacchāmi. Dhammaṃ saraṇaṃ gacchāmi. Saṅghaṃ saraṇaṃ gacchāmi.',
                               'en': 'I go to the Buddha for refuge. I go to the Dhamma for refuge. I go to the Sangha '
                                     'for refuge.'}),
        ('The Five Precepts', {'pi': 'Pāṇātipātā veramaṇī sikkhāpadaṃ samādiyāmi. Adinnādānā veramaṇī sikkhāpadaṃ '
                                     'samādiyāmi. Kāmesu micchācārā veramaṇī sikkhāpadaṃ samādiyāmi. Musāvādā veramaṇī '
                                     'sikkhāpadaṃ samādiyāmi. Surāmerayamajjapamādaṭṭhānā veramaṇī sikkhāpadaṃ samādiyāmi.',
                               'en': 'I undertake to refrain from harming living beings, from taking what is not '
                                     'given, from sexual misconduct, from false speech, and from intoxicants that cloud '
                                     'the mind.'}),
        ('Loving-kindness (Metta)', {'pi': 'Sabbe sattā bhavantu sukhitattā.', 'en': 'May all beings be happy.'}),
    ),
    'jewish': (
        ('Shema', {'he': 'שְׁמַע יִשְׂרָאֵל יְהוָה אֱלֹהֵינוּ יְהוָה אֶחָד',
                   'en': 'Hear, O Israel: the LORD our God, the LORD is one. (Deuteronomy 6:4)'}),
        ('Modeh Ani', {'he': 'מוֹדֶה אֲנִי לְפָנֶיךָ מֶלֶךְ חַי וְקַיָּם, שֶׁהֶחֱזַרְתָּ בִּי נִשְׁמָתִי בְּחֶמְלָה, רַבָּה אֱמוּנָתֶךָ',
                       'en': 'I give thanks before You, living and eternal King, for You have returned my soul to me '
                             'with compassion; great is Your faithfulness. (On waking.)'}),
        ('Shabbat candles', {'he': 'בָּרוּךְ אַתָּה ה׳ אֱלֹהֵינוּ מֶלֶךְ הָעוֹלָם אֲשֶׁר קִדְּשָׁנוּ בְּמִצְוֹתָיו וְצִוָּנוּ לְהַדְלִיק נֵר שֶׁל שַׁבָּת',
                             'en': 'Blessed are You, LORD our God, King of the universe, who has made us holy with '
                                   'His commandments and commanded us to light the Shabbat candles.'}),
        ('Shehecheyanu', {'he': 'בָּרוּךְ אַתָּה ה׳ אֱלֹהֵינוּ מֶלֶךְ הָעוֹלָם שֶׁהֶחֱיָנוּ וְקִיְּמָנוּ וְהִגִּיעָנוּ לַזְּמַן הַזֶּה',
                          'en': 'Blessed are You, LORD our God, King of the universe, who has kept us alive, sustained '
                                'us and brought us to this season.'}),
    ),
    'sikh': (
        ('Mool Mantar', {'pa': 'ੴ ਸਤਿ ਨਾਮੁ ਕਰਤਾ ਪੁਰਖੁ ਨਿਰਭਉ ਨਿਰਵੈਰੁ ਅਕਾਲ ਮੂਰਤਿ ਅਜੂਨੀ ਸੈਭੰ ਗੁਰ ਪ੍ਰਸਾਦਿ ॥',
                         'en': 'Ik Onkar, Sat Naam, Karta Purakh, Nirbhau, Nirvair, Akaal Moorat, Ajooni, Saibhang, '
                               "Gur Prasaad. — One Creator; Truth is the Name; the Maker, without fear, without hate; "
                               "timeless, unborn, self-existent; known by the Guru's grace."}),
        ('Fateh', {'pa': 'ਵਾਹਿਗੁਰੂ ਜੀ ਕਾ ਖ਼ਾਲਸਾ, ਵਾਹਿਗੁਰੂ ਜੀ ਕੀ ਫ਼ਤਿਹ',
                   'en': 'Waheguru Ji Ka Khalsa, Waheguru Ji Ki Fateh — the Khalsa belongs to God; victory belongs to God.'}),
        ('End of the Ardas', {'pa': 'ਨਾਨਕ ਨਾਮ ਚੜ੍ਹਦੀ ਕਲਾ ਤੇਰੇ ਭਾਣੇ ਸਰਬੱਤ ਦਾ ਭਲਾ',
                              'en': 'Nanak, with the Name comes ever-rising spirit; by Your will, may all be well.'}),
    ),
    'bahai': (
        ('Short obligatory prayer', {'en': 'I bear witness, O my God, that Thou hast created me to know Thee and to '
                                           'worship Thee. I testify, at this moment, to my powerlessness and to Thy '
                                           'might, to my poverty and to Thy wealth. There is none other God but Thee, '
                                           'the Help in Peril, the Self-Subsisting. (Between noon and sunset.)'}),
        ('Remover of difficulties', {'en': 'Is there any Remover of difficulties save God? Say: Praised be God! He is '
                                           'God! All are His servants, and all abide by His bidding! (The Báb)'}),
        ('A prayer for children', {'en': 'O God! Guide me, protect me, make of me a shining lamp and a brilliant star. '
                                         "Thou art the Mighty and the Powerful. ('Abdu'l-Bahá)"}),
    ),
    'jain': (
        ('Navkar Mantra', {'pr': 'Ṇamo arihantāṇaṃ. Ṇamo siddhāṇaṃ. Ṇamo āyariyāṇaṃ. Ṇamo uvajjhāyāṇaṃ. Ṇamo loe '
                                 'savva-sāhūṇaṃ.',
                           'en': 'I bow to the Arihants, to the Siddhas, to the teachers, to the preceptors and to all '
                                 'the holy ones in the world.'}),
        ('Khamemi savve jiva', {'pr': 'Khāmemi savve jīvā, savve jīvā khamantu me, mittī me savva bhūesu, veraṃ majjha '
                                      'na keṇai.',
                                'en': 'I forgive all living beings; may all living beings forgive me. I am a friend '
                                      'to all; I have enmity with none.'}),
        ('Micchami Dukkadam', {'en': 'Micchāmi dukkaḍaṃ — if I have hurt you in any way, by thought, word or deed, I ask '
                                     'your forgiveness.'}),
    ),
    'shinto': (
        ('At the shrine', {'en': 'Bow twice, clap twice, bow once (nirei, nihakushu, ichirei). Before that, wash the '
                                 'hands and the mouth at the temizuya.'}),
        ('Harae-tamae', {'ja': '祓え給い、清め給え、守り給い、幸え給え',
                         'en': 'Harae-tamae, kiyome-tamae, mamori-tamae, sakihae-tamae — purify us, cleanse us, protect '
                               'us, bless us.'}),
    ),
    'taoist': (
        ('Greeting', {'zh': '福生無量天尊', 'en': 'Fu sheng wu liang tian zun — blessings without measure.'}),
        ('Quiet sitting', {'en': 'Sit still, let the breath become slow and long, and let thoughts come and go like '
                                 'clouds. Five minutes are enough to begin.'}),
    ),
    'adat': (
        ('Gratitude', {'en': 'A moment of gratitude for the ancestors, for the land and for the community that carries '
                             'us. Write your own words in Eduka-Settings → Eduka-Norra → Religion.'}),
    ),
    'secular': (
        ('A quiet minute', {'en': 'Breathe in for four counts and out for six, ten times. Think of one thing that went '
                                  'well today and of one person you can help tomorrow.'}),
    ),
}
LANG_FIRST = {'tet': ('pt', 'en'), 'pt': ('pt', 'en'), 'id': ('id', 'en')}
ORIGINAL = ('ar', 'he', 'sa', 'pi', 'pa', 'pr', 'ja', 'zh')


def prayers(rid, lang='en'):
    """[(title, original or '', text)] in the language of the desktop
    when there is one (else English)."""
    order = LANG_FIRST.get((lang or 'en').split('_')[0], ('en',))
    out = []
    for title, texts in PRAYERS.get(rid, ()):
        original = next((texts[k] for k in ORIGINAL if k in texts), '')
        text = next((texts[k] for k in order if k in texts), texts.get('en', ''))
        out.append((title, original, text))
    return out


def has_sun_times(rid):
    return rid not in ('adat', 'secular')


def describe_sources(rid, online):
    """A short line about where the calendar and the texts come from."""
    calendar = {'islam': 'Hijri calendar (tabular)', 'jewish': 'Hebrew calendar', 'hindu': 'Pawukon and Saka calendar',
                'buddhist': 'phases of the moon', 'bahai': "Badí' calendar", 'taoist': 'Chinese lunar calendar',
                'catholic': 'Easter and the Roman calendar', 'protestant': 'Easter and the church year'}.get(rid, 'this computer')
    service = {'christian': 'bible-api.com', 'islam': 'alquran.cloud', 'hindu': 'vedicscriptures.github.io',
               'sikh': 'BaniDB'}.get(VERSE_GROUP.get(rid, rid))
    return calendar, (service if online and service else '')


if __name__ == '__main__':
    today = dt.date.today()
    loc = location()
    for rid in IDS:
        title, detail, _c = today_lines(rid, {}, today)
        print(f'{name(rid):24} {title or today.isoformat()} {detail}')
    for key, label, t in prayer_times(today, loc):
        print(f'  {label:8} {t:%H:%M}')
    print('qibla', round(qibla(loc['lat'], loc['lon']), 1), loc['city'])
