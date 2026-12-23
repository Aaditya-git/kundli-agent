# Kundli Agent: Design

## Intent
A personal jyotish assistant that answers any question about a person's life from their own kundli, in Hindi or Marathi, the way a learned pandit following the classical texts would. Readings are personal (from the full chart, the running dasha and today's planet positions), unlike moon-sign-only daily videos.

All calculations are our own code. No outside astrology platform, library or API.

## What "correct" means
Predictions in astrology cannot be promised to come true, and the product never claims they will. What we guarantee:

1. **Calculations are exact.** Graha positions, lagna, dashas and transits are verified against NASA JPL Horizons.
2. **Readings follow the shastra.** Every statement comes from a rule written in a classical text: Brihat Parashara Hora Shastra (BPHS) first, then Phaladeepika, Saravali and Jataka Parijata. When texts disagree, BPHS wins and the difference is mentioned.
3. **Reasons are shown.** Every answer says which chart fact and which rule it rests on, so any pandit can check it.

## The 3-step model
1. **Engine (code):** birth details in, chart facts out. Same input, same output, always.
2. **Rule checker (code, no AI):** a database of rules taken from the texts, each with its source and its cancellations (bhanga). It finds every rule that applies to the chart. Deterministic and tested.
3. **AI (Claude):** answers the user's question in Hindi or Marathi using only the rules step 2 found, and cites them. It may not add claims of its own.

## Readings
- **Daily (आज का दिन):** Moon's transit over the natal chart, tarabala, chandrabala.
- **Monthly:** Sun's transit plus the running antardasha.
- **Yearly:** mahadasha and antardasha, plus Jupiter and Saturn transits (including Sade Sati).
- **Any question:** the relevant house, its lord, its karaka, yogas, D9 where the texts call for it, and timing from the dasha.
- **Kundli milan:** Ashtakoot (36 gunas) plus Mangal dosha with its cancellations.

## Input
- Birth date, birth time, birth place by name ("Pune" or "पुणे"). Users never type coordinates or time zones.
- Place lookup is offline and our own code, over a local copy of the GeoNames data (free, CC-BY 4.0, credited). Typos are matched with difflib. When a name is ambiguous, ask for the district or state.
- Time zones come from the IANA database (Python zoneinfo), which includes India's wartime clock (+6:30, 1942 to 1945). Births that may have been recorded in old Bombay or Calcutta local time are flagged for the user to confirm.

## Calculation methods
- Sun and planets: VSOP87D series (Bretagnon and Francou 1988, data from IMCCE), truncated, evaluated by our code. Apparent positions with light time, aberration, FK5 correction and nutation, following Meeus, *Astronomical Algorithms*.
- Moon: Meeus chapter 47 (truncated ELP-2000/82).
- Rahu and Ketu: mean node by default, true node as an option.
- Ayanamsa: Lahiri (Chitrapaksha).
- Lagna from apparent local sidereal time; whole-sign houses.
- Vimshottari dasha with 365.25-day years by default.

Rejected: Swiss Ephemeris (AGPL, not our code, a paid product needs a commercial license) and online astrology APIs (someone else's platform, paid per call).

## Chart image
North Indian diamond chart as SVG: rashi numbers 1 to 12 in each house and short graha names (सू, चं, मं, बु, गु, शु, श, रा, के), with a full-name table beside it. Hindi and Marathi label sets (मंगल or मंगळ). South Indian layout later.

## Guardrails (anti-goals)
- No predictions about death, serious illness, or exam and court results. Health questions are pointed to a doctor.
- No fear-based remedies and no remedy upselling.
- Never present a reading as certain.

## Build phases
0. Setup and CI
1. Chart engine
2. Kundli image
3. Rule checker
4. AI layer: Claude Code skill, guardrails, evals, MCP server
5. Product: FastAPI server holding the API key, web chat, Android build (Google Play first; Apple's rule 4.3 on crowded categories is a risk)

## Verification
- Graha positions against JPL Horizons for 20 dates from 1900 to 2050. Targets: under 1 arcminute for the Sun and planets, under 2 for the Moon.
- Lagna checked independently: the computed point must sit on the eastern horizon.
- Every rule tested on charts built to trigger it and to cancel it.
- Horizons is used only to make test fixtures, never at runtime.
