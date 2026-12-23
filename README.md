# kundli-agent

A Vedic birth chart (kundli) engine and reading agent, written from scratch in
pure Python with no third-party packages. Readings will follow the classical
texts, and every answer shows which chart fact and which rule it rests on.

Status: the chart engine works. Rule checker and AI layer are next. See
`docs/` for the design.

## Use it

```
python -m kundli
```

It asks, in Hindi or Marathi, for name, birth date, time and place, one at a
time. Answers can be typed the everyday way ("15 ऑगस्ट 1995", "सकाळी 6:30",
"शाम 7 बजे"). If a time could be morning or evening it asks which, if a place
name is shared it shows a list, and it confirms before building the kundli.
It then prints the chart and saves the kundli image.

For scripts and the AI layer there is also a direct form:

```
python -m kundli chart --date 1947-08-15 --time 00:00 --place "New Delhi" --json
python -m kundli place "Aurangabad"
```

Users give date, time and place name only. The place is looked up offline
(Devanagari, old names like Bombay, and misspellings all work), and the time
zone, including India's 1942 to 1945 wartime clock, is applied automatically.

## Accuracy

Positions are checked against NASA JPL Horizons at 20 moments from 1900 to
2050 (apparent geocentric, ecliptic of date):

| Body | Worst error |
|---|---|
| Sun | 1.3 arcsec |
| Moon | 11.2 arcsec |
| Mercury | 1.7 arcsec |
| Venus | 1.5 arcsec |
| Mars | 1.0 arcsec |
| Jupiter | 0.6 arcsec |
| Saturn | 0.6 arcsec |

For scale, a nakshatra pada is 12,000 arcseconds wide. The 1947 Independence
chart reproduces the published placements, including the Vrishabha lagna at
7°44'.

## How it works

- Sun and planets: VSOP87D series (Bretagnon and Francou), truncated by
  `tools/build_vsop.py`, with light time, aberration, FK5 and nutation
- Moon: ELP-2000/82 main terms (Meeus, *Astronomical Algorithms*, ch. 47)
- Lahiri ayanamsa, lagna from apparent sidereal time, whole-sign houses
- Nakshatra, pada, navamsa (D9) and Vimshottari dasha to three levels

## Run the tests

```
python -m unittest discover -s tests -t .
```
