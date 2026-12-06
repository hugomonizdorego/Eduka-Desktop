#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Hugo Moniz do Rego and the Edukasaun OS contributors
"""Sun, moon and calendars for the religion modules of Eduka-Norra (1.2.7).

Everything is computed on this computer, without the internet:

* the sun: its position, sunrise, sunset, noon and the times when it
  stands at a given angle (prayer times, the start of Shabbat);
* the phases of the moon (J. Meeus, Astronomical Algorithms, ch. 49; a
  few minutes exact);
* the longitude of the sun (equinoxes, solstices, solar terms);
* the Hebrew calendar (E. M. Reingold and N. Dershowitz, Calendrical
  Calculations), exact;
* the Islamic calendar in its tabular form (it can differ by a day or two
  from the sighting of the moon: Eduka-Settings has a correction);
* the Chinese lunisolar calendar (new moons and solar terms in Beijing
  time, leap months included);
* the Balinese Pawukon cycle of 210 days, exact.

Only the standard library is used.
"""
import datetime as dt
import math

SYNODIC = 29.530588861
DELTA_T = 70.0 / 86400            # terrestrial time - universal time, 2020s (days)


def _r(x):
    return math.radians(x)


def jd_from_date(d, hours=0.0):
    """Julian day of a date (proleptic Gregorian) at `hours` UT."""
    return d.toordinal() + 1721424.5 + hours / 24.0


def datetime_from_jd(jd, offset_hours=0.0):
    """A naive datetime (local time with `offset_hours` from UT)."""
    jd += offset_hours / 24.0
    days = jd - 1721424.5
    base = dt.datetime.fromordinal(1) + dt.timedelta(days=days - 1)
    return base.replace(microsecond=0)


# ---------------------------------------------------------------- the sun
def sun_position(jd):
    """(declination in degrees, equation of time in hours) of the sun."""
    d = jd - 2451545.0
    g = (357.529 + 0.98560028 * d) % 360
    q = (280.459 + 0.98564736 * d) % 360
    lam = (q + 1.915 * math.sin(_r(g)) + 0.020 * math.sin(_r(2 * g))) % 360
    e = 23.439 - 0.00000036 * d
    ra = math.degrees(math.atan2(math.cos(_r(e)) * math.sin(_r(lam)), math.cos(_r(lam)))) / 15.0
    ra %= 24
    decl = math.degrees(math.asin(math.sin(_r(e)) * math.sin(_r(lam))))
    eqt = q / 15.0 - ra
    eqt = (eqt + 12) % 24 - 12
    return decl, eqt


def solar_longitude(jd):
    """The apparent longitude of the sun in degrees (Meeus ch. 25, about
    0.01 degrees)."""
    t = (jd + DELTA_T - 2451545.0) / 36525.0
    l0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t
    m = 357.52911 + 35999.05029 * t - 0.0001537 * t * t
    c = ((1.914602 - 0.004817 * t - 0.000014 * t * t) * math.sin(_r(m))
         + (0.019993 - 0.000101 * t) * math.sin(_r(2 * m)) + 0.000289 * math.sin(_r(3 * m)))
    omega = 125.04 - 1934.136 * t
    return (l0 + c - 0.00569 - 0.00478 * math.sin(_r(omega))) % 360


_EQ_A = (485, 203, 199, 182, 156, 136, 77, 74, 70, 58, 52, 50, 45, 44, 29, 18, 17, 16, 14, 12, 12, 12, 9, 8)
_EQ_B = (324.96, 337.23, 342.08, 27.85, 73.14, 171.52, 222.54, 296.72, 243.58, 119.81, 297.17, 21.02, 247.54, 325.15,
         60.93, 155.12, 288.79, 198.04, 199.76, 95.39, 287.11, 320.81, 227.73, 15.45)
_EQ_C = (1934.136, 32964.467, 20.186, 445267.112, 45036.886, 22518.443, 65928.934, 3034.906, 9037.513, 33718.147,
         150.678, 2281.226, 29929.562, 31555.956, 4443.417, 67555.328, 4562.452, 62894.029, 31436.921, 14577.848,
         31931.756, 34777.259, 1222.114, 16859.074)
_EQ_MEAN = {0: (2451623.80984, 365242.37404, 0.05169, -0.00411, -0.00057),
            90: (2451716.56767, 365241.62603, 0.00325, 0.00888, -0.00030),
            180: (2451810.21715, 365242.01767, -0.11575, 0.00337, 0.00078),
            270: (2451900.05952, 365242.74049, -0.06223, -0.00823, 0.00032)}


def equinox(year, longitude):
    """An equinox or solstice (longitude 0, 90, 180 or 270) as a Julian day
    (UT), about a minute exact (Meeus ch. 27, years 1000 to 3000)."""
    y = (year - 2000) / 1000.0
    a, b, c, d, e = _EQ_MEAN[longitude]
    jde0 = a + b * y + c * y * y + d * y ** 3 + e * y ** 4
    t = (jde0 - 2451545.0) / 36525
    w = _r(35999.373 * t - 2.47)
    dl = 1 + 0.0334 * math.cos(w) + 0.0007 * math.cos(2 * w)
    s = sum(a_ * math.cos(_r(b_ + c_ * t)) for a_, b_, c_ in zip(_EQ_A, _EQ_B, _EQ_C))
    return jde0 + 0.00001 * s / dl - DELTA_T


def solar_term(year, longitude):
    """The moment (Julian day, UT) in `year` when the sun reaches a
    longitude (0: March equinox, 90: June solstice, 270: December solstice)."""
    if longitude in _EQ_MEAN and 1000 <= year <= 3000:
        return equinox(year, longitude)
    # A first guess from the March equinox (longitudes from about 280
    # degrees on are reached early in the same year), then a few steps.
    jd = jd_from_date(dt.date(year, 3, 20)) + (longitude % 360) / 360.0 * 365.2422
    if jd >= jd_from_date(dt.date(year + 1, 1, 1)):
        jd -= 365.2422
    for _i in range(30):
        diff = (longitude - solar_longitude(jd) + 180) % 360 - 180
        jd += diff * 365.2422 / 360.0
        if abs(diff) < 1e-6:
            break
    return jd


def sun_times(d, lat, lon, tz):
    """{'noon', 'sunrise', 'sunset'} as hours of local time (tz: hours from
    UT) for a date and place; None where the sun does not rise or set. The
    hours are not folded into 0-24: -1 is 23:00 the day before."""
    return {'noon': sun_noon(d, lon, tz), 'sunrise': sun_angle_time(d, lat, lon, tz, 0.833, -1),
            'sunset': sun_angle_time(d, lat, lon, tz, 0.833, 1)}


def sun_noon(d, lon, tz):
    jd = jd_from_date(d, 12 - lon / 15.0)
    _decl, eqt = sun_position(jd)
    return 12 - eqt - lon / 15.0 + tz


def sun_angle_time(d, lat, lon, tz, angle, direction):
    """The local hour when the sun is `angle` degrees below the horizon,
    before (direction -1) or after (1) noon; None when it never is."""
    noon = sun_noon(d, lon, tz)
    jd = jd_from_date(d, noon - tz + direction * 6)
    for _i in range(2):
        decl, _eqt = sun_position(jd)
        cos_h = (-math.sin(_r(angle)) - math.sin(_r(decl)) * math.sin(_r(lat))) / \
            (math.cos(_r(decl)) * math.cos(_r(lat)))
        if not -1 <= cos_h <= 1:
            return None
        h = math.degrees(math.acos(cos_h)) / 15.0
        t = noon + direction * h
        jd = jd_from_date(d, t - tz)
    return t


def asr_time(d, lat, lon, tz, factor):
    """Asr: the shadow of a thing is `factor` (1: Shafi'i, 2: Hanafi) times
    its length plus its shadow at noon."""
    noon = sun_noon(d, lon, tz)
    decl, _eqt = sun_position(jd_from_date(d, noon - tz))
    angle = -math.degrees(math.atan(1.0 / (factor + math.tan(_r(abs(lat - decl))))))
    return sun_angle_time(d, lat, lon, tz, angle, 1)


# ---------------------------------------------------------------- the moon
def moon_phase(k):
    """The moment (Julian day, UT) of a phase of the moon: k is a whole
    number for a new moon, +0.25 first quarter, +0.5 full, +0.75 last quarter
    (k = 0: the new moon of 6 January 2000)."""
    t = k / 1236.85
    jde = (2451550.09766 + SYNODIC * k + 0.00015437 * t ** 2 - 0.000000150 * t ** 3 + 0.00000000073 * t ** 4)
    e = 1 - 0.002516 * t - 0.0000074 * t ** 2
    m = _r(2.5534 + 29.10535670 * k - 0.0000014 * t ** 2 - 0.00000011 * t ** 3)
    mp = _r(201.5643 + 385.81693528 * k + 0.0107582 * t ** 2 + 0.00001238 * t ** 3 - 0.000000058 * t ** 4)
    f = _r(160.7108 + 390.67050284 * k - 0.0016118 * t ** 2 - 0.00000227 * t ** 3 + 0.000000011 * t ** 4)
    om = _r(124.7746 - 1.56375588 * k + 0.0020672 * t ** 2 + 0.00000215 * t ** 3)
    sin = math.sin
    phase = round((k % 1) * 4) % 4
    if phase in (0, 2):
        a = (-0.40720, 0.17241, 0.01608, 0.01039, 0.00739, -0.00514, 0.00208) if phase == 0 else \
            (-0.40614, 0.17302, 0.01614, 0.01043, 0.00734, -0.00515, 0.00209)
        c = (a[0] * sin(mp) + a[1] * e * sin(m) + a[2] * sin(2 * mp) + a[3] * sin(2 * f) + a[4] * e * sin(mp - m)
             + a[5] * e * sin(mp + m) + a[6] * e * e * sin(2 * m) - 0.00111 * sin(mp - 2 * f) - 0.00057 * sin(mp + 2 * f)
             + 0.00056 * e * sin(2 * mp + m) - 0.00042 * sin(3 * mp) + 0.00042 * e * sin(m + 2 * f)
             + 0.00038 * e * sin(m - 2 * f) - 0.00024 * e * sin(2 * mp - m) - 0.00017 * sin(om)
             - 0.00007 * sin(mp + 2 * m) + 0.00004 * sin(2 * mp - 2 * f) + 0.00004 * sin(3 * m)
             + 0.00003 * sin(mp + m - 2 * f) + 0.00003 * sin(2 * mp + 2 * f) - 0.00003 * sin(mp + m + 2 * f)
             + 0.00003 * sin(mp - m + 2 * f) - 0.00002 * sin(mp - m - 2 * f) - 0.00002 * sin(3 * mp + m)
             + 0.00002 * sin(4 * mp))
    else:
        c = (-0.62801 * sin(mp) + 0.17172 * e * sin(m) - 0.01183 * e * sin(mp + m) + 0.00862 * sin(2 * mp)
             + 0.00804 * sin(2 * f) + 0.00454 * e * sin(mp - m) + 0.00204 * e * e * sin(2 * m) - 0.00180 * sin(mp - 2 * f)
             - 0.00070 * sin(mp + 2 * f) - 0.00040 * sin(3 * mp) - 0.00034 * e * sin(2 * mp - m)
             + 0.00032 * e * sin(m + 2 * f) + 0.00032 * e * sin(m - 2 * f) - 0.00028 * e * e * sin(mp + 2 * m)
             + 0.00027 * e * sin(2 * mp + m) - 0.00017 * sin(om) - 0.00005 * sin(mp - m - 2 * f)
             + 0.00004 * sin(2 * mp + 2 * f) - 0.00004 * sin(mp + m + 2 * f) + 0.00004 * sin(mp - 2 * m)
             + 0.00003 * sin(mp + m - 2 * f) + 0.00003 * sin(3 * m) + 0.00002 * sin(2 * mp - 2 * f)
             + 0.00002 * sin(mp - m + 2 * f) - 0.00002 * sin(3 * mp + m))
        w = (0.00306 - 0.00038 * e * math.cos(m) + 0.00026 * math.cos(mp) - 0.00002 * math.cos(mp - m)
             + 0.00002 * math.cos(mp + m) + 0.00002 * math.cos(2 * f))
        c += w if phase == 1 else -w
    return jde + c - DELTA_T


def phases_between(start, end, which=(0, 0.25, 0.5, 0.75)):
    """[(julian day, phase)] of the moon between two dates (phase 0 new,
    0.25 first quarter, 0.5 full, 0.75 last quarter)."""
    j0, j1 = jd_from_date(start), jd_from_date(end)
    k = math.floor((j0 - 2451550.09766) / SYNODIC) - 1
    out = []
    while True:
        for p in which:
            jd = moon_phase(k + p)
            if j0 <= jd < j1:
                out.append((jd, p))
        if moon_phase(k) > j1:
            break
        k += 1
    return sorted(out)


def new_moon_before(jd):
    """The last new moon at or before a Julian day."""
    k = math.floor((jd - 2451550.09766) / SYNODIC) + 1
    while moon_phase(k) > jd:
        k -= 1
    return moon_phase(k)


def next_new_moon(jd):
    """The first new moon after a Julian day."""
    k = math.floor((jd - 2451550.09766) / SYNODIC)
    while moon_phase(k) <= jd:
        k += 1
    return moon_phase(k)


def ayanamsa(year):
    """The Lahiri ayanamsa in degrees (sidereal = tropical - ayanamsa)."""
    return 23.853 + (year - 2000) * 0.013970


def sankranti(year, rashi):
    """The moment (Julian day, UT) the sun enters a sidereal sign in a
    year (0 Mesha, about 14 April … 11 Meena, about 14 March)."""
    return solar_term(year, (30 * rashi + ayanamsa(year)) % 360)


def lunar_month_with(jd):
    """(new moon before, next new moon) of the lunar month around a moment."""
    return new_moon_before(jd), next_new_moon(jd)


def moon_age(jd):
    """Days since the last new moon (0 to 29.5)."""
    return jd - new_moon_before(jd)


# ---------------------------------------------------------------- the Hebrew calendar
HEBREW_EPOCH = -1373427               # R.D. of 1 Tishri AM 1
HEBREW_MONTHS = ('Nisan', 'Iyyar', 'Sivan', 'Tammuz', 'Av', 'Elul', 'Tishri', 'Heshvan', 'Kislev', 'Tevet',
                 'Shevat', 'Adar', 'Adar II')


def hebrew_leap(y):
    return (7 * y + 1) % 19 < 7


def _hebrew_elapsed(y):
    months = (235 * y - 234) // 19
    parts = 12084 + 13753 * months
    days = 29 * months + parts // 25920
    return days + 1 if (3 * (days + 1)) % 7 < 3 else days


def _hebrew_correction(y):
    ny0, ny1, ny2 = _hebrew_elapsed(y - 1), _hebrew_elapsed(y), _hebrew_elapsed(y + 1)
    if ny2 - ny1 == 356:
        return 2
    if ny1 - ny0 == 382:
        return 1
    return 0


def hebrew_new_year(y):
    """R.D. (date.toordinal()) of 1 Tishri of Hebrew year y."""
    return HEBREW_EPOCH + _hebrew_elapsed(y) + _hebrew_correction(y)


def hebrew_year_days(y):
    return hebrew_new_year(y + 1) - hebrew_new_year(y)


def hebrew_month_days(m, y):
    days = hebrew_year_days(y)
    if m in (2, 4, 6, 10, 13) or (m == 12 and not hebrew_leap(y)) or (m == 8 and days not in (355, 385)) \
            or (m == 9 and days in (353, 383)):
        return 29
    return 30


def hebrew_to_date(y, m, d):
    """The Gregorian date of day d of Hebrew month m (1 Nisan … 7 Tishri …
    12 Adar (Adar I in a leap year), 13 Adar II) of year y."""
    rd = hebrew_new_year(y) + d - 1
    last = 13 if hebrew_leap(y) else 12
    if m < 7:
        rd += sum(hebrew_month_days(mm, y) for mm in range(7, last + 1))
        rd += sum(hebrew_month_days(mm, y) for mm in range(1, m))
    else:
        rd += sum(hebrew_month_days(mm, y) for mm in range(7, m))
    return dt.date.fromordinal(rd)


def hebrew_from_date(d):
    """(year, month, day) of the Hebrew calendar for a Gregorian date (the
    day that begins at the sunset before it)."""
    rd = d.toordinal()
    y = d.year + 3760
    while hebrew_new_year(y + 1) <= rd:
        y += 1
    while hebrew_new_year(y) > rd:
        y -= 1
    start = 7 if rd < hebrew_to_date(y, 1, 1).toordinal() else 1
    m = start
    while hebrew_to_date(y, m, hebrew_month_days(m, y)).toordinal() < rd:
        m += 1
    return y, m, rd - hebrew_to_date(y, m, 1).toordinal() + 1


def hebrew_month_name(m, y):
    if m == 12 and hebrew_leap(y):
        return 'Adar I'
    return HEBREW_MONTHS[m - 1]


# ---------------------------------------------------------------- the Islamic calendar (tabular)
HIJRI_MONTHS = ('Muharram', 'Safar', "Rabi' al-awwal", "Rabi' al-thani", 'Jumada al-ula', 'Jumada al-akhirah',
                'Rajab', "Sha'ban", 'Ramadan', 'Shawwal', "Dhu al-Qi'dah", 'Dhu al-Hijjah')


def _islamic_jd(y, m, d):
    return d + math.ceil(29.5 * (m - 1)) + (y - 1) * 354 + (3 + 11 * y) // 30 + 1948438.5


def hijri_to_date(y, m, d, adjust=0):
    jd = _islamic_jd(y, m, d) + adjust
    return dt.date.fromordinal(int(jd - 1721424.5))


def hijri_from_date(d, adjust=0):
    """(year, month, day) of the tabular Islamic calendar; `adjust` moves
    the calendar by whole days (a local sighting of the moon)."""
    jd = d.toordinal() + 1721424.5 - adjust
    y = math.floor((30 * (jd - 1948439.5) + 10646) / 10631)
    m = min(12, math.ceil((jd - (29 + _islamic_jd(y, 1, 1))) / 29.5) + 1)
    m = max(1, m)
    day = int(jd - _islamic_jd(y, m, 1) + 1)
    return y, m, day


def hijri_in_year(year, m, d, adjust=0):
    """The Gregorian dates of Islamic day (m, d) that fall in a Gregorian year."""
    out = []
    first = int((year - 622) * 1.0307) - 1
    for hy in range(first, first + 4):
        g = hijri_to_date(hy, m, d, adjust)
        if g.year == year:
            out.append(g)
    return out


# ---------------------------------------------------------------- the Chinese calendar
CHINA_TZ = 8.0


def _china_date(jd):
    return datetime_from_jd(jd, CHINA_TZ).date()


def _new_moon_on_or_before(day):
    """The date (Beijing) of the new moon that starts the lunar month of a day."""
    jd = jd_from_date(day + dt.timedelta(days=1)) - CHINA_TZ / 24.0
    nm = new_moon_before(jd)
    return _china_date(nm), nm


def _winter_solstice_date(year):
    return _china_date(solar_term(year, 270))


def _next_new_moon_date(after):
    """The date (Beijing) of the first new moon after a date."""
    k = math.floor((jd_from_date(after) - 2451550.09766) / SYNODIC) - 1
    while True:
        cand = _china_date(moon_phase(k))
        if cand > after:
            return cand
        k += 1


def _has_principal_term(first, following):
    """Whether the sun reaches a multiple of 30 degrees (a principal solar
    term) in the lunar month from `first` to the day before `following`."""
    a = solar_longitude(jd_from_date(first) - CHINA_TZ / 24.0)
    b = solar_longitude(jd_from_date(following) - CHINA_TZ / 24.0)
    return math.floor(a / 30) != math.floor(b / 30)


_MONTHS_CACHE = {}


def chinese_months(year):
    """[(first day, month number, leap)] of the lunar months from month 11
    of the lunar year before `year` to month 12 of the lunar year `year`
    (the year whose new year falls in Gregorian `year`)."""
    if year in _MONTHS_CACHE:
        return _MONTHS_CACHE[year]
    out = []
    for y in (year - 1, year):
        start = _new_moon_on_or_before(_winter_solstice_date(y))[0]
        end = _new_moon_on_or_before(_winter_solstice_date(y + 1))[0]
        firsts = [start]
        while True:
            nxt = _next_new_moon_date(firsts[-1])
            if nxt >= end:
                break
            firsts.append(nxt)
        leap_sui = len(firsts) == 13
        number, leap_done = 11, False
        for i, first in enumerate(firsts):
            following = firsts[i + 1] if i + 1 < len(firsts) else end
            is_leap = leap_sui and not leap_done and i > 0 and not _has_principal_term(first, following)
            if is_leap:
                leap_done = True
            elif i > 0:
                number = number % 12 + 1
            if not out or out[-1][0] < first:
                out.append((first, number, is_leap))
    _MONTHS_CACHE[year] = out
    return out


def chinese_date(year, month, day, leap=False):
    """The Gregorian date of a day of the Chinese lunar calendar in the
    lunar year that starts in Gregorian `year`."""
    months = chinese_months(year)
    started = False
    for first, number, is_leap in months:
        if number == 1 and not is_leap and first.year == year:
            started = True
        if started and number == month and is_leap == leap:
            return first + dt.timedelta(days=day - 1)
    return None


def chinese_from_date(d):
    """(month, day, leap) of the Chinese lunar calendar for a date."""
    best = None
    for first, number, is_leap in chinese_months(d.year) + chinese_months(d.year + 1):
        if first <= d and (best is None or first > best[0]):
            best = (first, number, is_leap)
    if best is None:
        return None
    return best[1], (d - best[0]).days + 1, best[2]


# ---------------------------------------------------------------- Bali: Pawukon
PAWUKON_START = dt.date(2023, 12, 17)        # Redite Paing Sinta (first day of the 210)
WUKU = ('Sinta', 'Landep', 'Ukir', 'Kulantir', 'Tolu', 'Gumbreg', 'Wariga', 'Warigadean', 'Julungwangi',
        'Sungsang', 'Dungulan', 'Kuningan', 'Langkir', 'Medangsia', 'Pujut', 'Pahang', 'Krulut', 'Merakih',
        'Tambir', 'Medangkungan', 'Matal', 'Uye', 'Menail', 'Prangbakat', 'Bala', 'Ugu', 'Wayang', 'Kelawu',
        'Dukut', 'Watugunung')
SAPTAWARA = ('Redite', 'Soma', 'Anggara', 'Buda', 'Wraspati', 'Sukra', 'Saniscara')
PANCAWARA = ('Umanis', 'Paing', 'Pon', 'Wage', 'Kliwon')


def pawukon(d):
    """(day of the 210, wuku, saptawara, pancawara) of a date."""
    n = (d - PAWUKON_START).days % 210
    return n, WUKU[n // 7], SAPTAWARA[n % 7], PANCAWARA[(n + 1) % 5]


def pawukon_days(year, index):
    """The dates in a year that are day `index` of the 210-day cycle."""
    out = []
    d = PAWUKON_START + dt.timedelta(days=index)
    step = dt.timedelta(days=210)
    while d.year > year - 1:
        d -= step
    while d.year <= year:
        if d.year == year:
            out.append(d)
        d += step
    return out
