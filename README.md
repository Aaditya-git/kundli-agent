# kundli-agent

A Vedic birth chart (kundli) engine and reading agent, written from scratch in
pure Python with no third-party packages. Readings will follow the classical
texts, and every answer shows which chart fact and which rule it rests on.

Status: the chart engine, the rule checker and a Claude Code skill work.
See `docs/` for the design.

## Ask questions with Claude Code

No API key is needed. Clone the repo, open it in
[Claude Code](https://claude.com/claude-code), and type:

```
/kundli
```

or just ask, for example "मेरी कुंडली बनाओ" or "aaj ka din kaisa jayega?".
It asks for name, birth date, time and place one at a time in Hindi or
Marathi, saves the kundli image in `out/`, and then answers questions about
today, this month, this year, career, money, marriage, education and more.

Every answer lists its reasons: the chart fact, the classical rule, and the
text it comes from. It answers only from the rules this program matched, says
so when a question is not covered, and will not predict death, illness, exam
or court results, or push remedies. Claude Code asks once for permission to
run `python3 -m kundli`; you can allow it for the session.

The skill lives in `.claude/skills/kundli/SKILL.md`.

## Use it without Claude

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
python -m kundli reading --date 1947-08-15 --time 00:00 --place "New Delhi" --at 2027-01-01 --topic career
python -m kundli place "Aurangabad" --json
```

`reading` prints the chart plus every matched rule as JSON. That is all the
AI layer sees.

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

## Rules

The rule checker is plain code, no AI. Each matched rule becomes a fact with
the Sanskrit term, what is true in this chart, what the cited text says it
means, and the source (BPHS, Phaladeepika, Surya Siddhanta or Muhurta Chintamani, by
chapter subject, since translations number chapters differently).

- Dignity: exaltation, moolatrikona, own sign, friend and enemy signs with
  temporary friendship, debilitation and its cancellation (neecha bhanga)
- Houses: each lord and where it sits, aspects, combustion, yogakaraka
- Yogas: Gajakesari, the five Pancha Mahapurusha, Kemadruma and its
  cancellation, Harsha, Sarala and Vimala, Raja yogas, parivartana
- Timing: running mahadasha, antardasha and pratyantardasha, transits from the
  natal Moon, Sade Sati, chandrabala and tarabala

Every fact carries `reviewed: false` until a jyotishi has checked the rule
against the text it cites.

## Run the tests

```
python -m unittest discover -s tests -t .
```
