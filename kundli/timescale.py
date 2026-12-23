"""Time scales: civil time to Julian Day, and UT to Terrestrial Time.

Astronomy formulas need time as a Julian Day number (a continuous day count).
Planet theories run on Terrestrial Time (TT), while clocks and sidereal time
run on Universal Time (UT). The difference, Delta T, comes from the Earth's
slightly irregular rotation.

References: Meeus, Astronomical Algorithms, 2nd ed., chapter 7 (Julian Day);
Espenak and Meeus, NASA Five Millennium Canon (Delta T polynomials).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

J2000 = 2451545.0  # 2000 January 1, 12h TT
DAYS_PER_CENTURY = 36525.0
DAYS_PER_MILLENNIUM = 365250.0


def julian_day(year: int, month: int, day: float) -> float:
    """Julian Day for a Gregorian calendar date; `day` may carry a fraction."""
    if (year, month) < (1582, 10):
        raise ValueError("only Gregorian calendar dates are supported")
    if month <= 2:
        year -= 1
        month += 12
    a = year // 100
    b = 2 - a + a // 4
    return int(365.25 * (year + 4716)) + int(30.6001 * (month + 1)) + day + b - 1524.5


def calendar_from_jd(jd: float) -> datetime:
    """Inverse of julian_day: a naive UTC datetime (Meeus chapter 7)."""
    jd += 0.5
    z = int(jd)
    f = jd - z
    alpha = int((z - 1867216.25) / 36524.25)
    a = z + 1 + alpha - alpha // 4
    b = a + 1524
    c = int((b - 122.1) / 365.25)
    d = int(365.25 * c)
    e = int((b - d) / 30.6001)
    day = b - d - int(30.6001 * e)
    month = e - 1 if e < 14 else e - 13
    year = c - 4716 if month > 2 else c - 4715
    return datetime(year, month, day) + timedelta(days=f)


def jd_from_utc(dt: datetime) -> float:
    """Julian Day (UT) for a timezone-aware datetime."""
    if dt.tzinfo is None:
        raise ValueError("datetime must be timezone-aware")
    u = dt.astimezone(timezone.utc)
    seconds = u.hour * 3600 + u.minute * 60 + u.second + u.microsecond / 1e6
    return julian_day(u.year, u.month, u.day + seconds / 86400.0)


def delta_t(year: float) -> float:
    """Delta T = TT - UT in seconds, for a decimal year.

    Espenak and Meeus polynomials. Error is a few seconds for 1800 to 2050,
    which moves the Moon by under 3 arcseconds.
    """
    y = year
    if 1800 <= y < 1860:
        t = y - 1800
        return (13.72 - 0.332447 * t + 0.0068612 * t**2 + 0.0041116 * t**3
                - 0.00037436 * t**4 + 0.0000121272 * t**5
                - 0.0000001699 * t**6 + 0.000000000875 * t**7)
    if 1860 <= y < 1900:
        t = y - 1860
        return (7.62 + 0.5737 * t - 0.251754 * t**2 + 0.01680668 * t**3
                - 0.0004473624 * t**4 + t**5 / 233174)
    if 1900 <= y < 1920:
        t = y - 1900
        return (-2.79 + 1.494119 * t - 0.0598939 * t**2 + 0.0061966 * t**3
                - 0.000197 * t**4)
    if 1920 <= y < 1941:
        t = y - 1920
        return 21.20 + 0.84493 * t - 0.076100 * t**2 + 0.0020936 * t**3
    if 1941 <= y < 1961:
        t = y - 1950
        return 29.07 + 0.407 * t - t**2 / 233 + t**3 / 2547
    if 1961 <= y < 1986:
        t = y - 1975
        return 45.45 + 1.067 * t - t**2 / 260 - t**3 / 718
    if 1986 <= y < 2005:
        t = y - 2000
        return (63.86 + 0.3345 * t - 0.060374 * t**2 + 0.0017275 * t**3
                + 0.000651814 * t**4 + 0.00002373599 * t**5)
    if 2005 <= y < 2050:
        t = y - 2000
        return 62.92 + 0.32217 * t + 0.005589 * t**2
    if 2050 <= y < 2150:
        return -20 + 32 * ((y - 1820) / 100) ** 2 - 0.5628 * (2150 - y)
    u = (y - 1820) / 100
    return -20 + 32 * u * u


def decimal_year(jd: float) -> float:
    return 2000.0 + (jd - J2000) / 365.25


@dataclass(frozen=True)
class Moment:
    """One instant, held in both UT and TT Julian Days."""

    jd_ut: float
    jd_tt: float
    utc: datetime
    warnings: tuple[str, ...] = field(default=())

    @property
    def t_centuries(self) -> float:
        """Julian centuries of TT from J2000."""
        return (self.jd_tt - J2000) / DAYS_PER_CENTURY

    @property
    def t_millennia(self) -> float:
        """Julian millennia of TT from J2000 (the VSOP87 time unit)."""
        return (self.jd_tt - J2000) / DAYS_PER_MILLENNIUM

    @classmethod
    def from_jd_ut(cls, jd_ut: float) -> "Moment":
        dt = delta_t(decimal_year(jd_ut))
        utc = calendar_from_jd(jd_ut).replace(tzinfo=timezone.utc)
        return cls(jd_ut=jd_ut, jd_tt=jd_ut + dt / 86400.0, utc=utc)

    @classmethod
    def from_jd_tt(cls, jd_tt: float) -> "Moment":
        dt = delta_t(decimal_year(jd_tt))
        jd_ut = jd_tt - dt / 86400.0
        utc = calendar_from_jd(jd_ut).replace(tzinfo=timezone.utc)
        return cls(jd_ut=jd_ut, jd_tt=jd_tt, utc=utc)


def moment_from_local(d: date, t: time, tz_name: str) -> Moment:
    """A birth moment from local civil date, clock time and an IANA zone.

    The zone database carries historical offsets, such as India's +6:30
    wartime clock (1942 to 1945).
    """
    zone = ZoneInfo(tz_name)
    local = datetime.combine(d, t).replace(tzinfo=zone)
    warnings: list[str] = []
    other = local.replace(fold=1)
    if other.utcoffset() != local.utcoffset():
        warnings.append(
            "This clock time happened twice (clocks were set back); "
            "the earlier occurrence was used."
        )
    roundtrip = local.astimezone(timezone.utc).astimezone(zone)
    if roundtrip.replace(tzinfo=None) != local.replace(tzinfo=None):
        warnings.append(
            "This clock time did not exist (clocks were set forward); "
            "please check the birth time."
        )
    jd_ut = jd_from_utc(local)
    m = Moment.from_jd_ut(jd_ut)
    return Moment(jd_ut=m.jd_ut, jd_tt=m.jd_tt,
                  utc=local.astimezone(timezone.utc), warnings=tuple(warnings))
