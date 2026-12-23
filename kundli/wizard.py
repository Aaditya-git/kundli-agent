"""Interactive kundli: the program asks, the person answers.

    python -m kundli

Asks for language, name, birth date, time and place one at a time, in Hindi
or Marathi, accepts answers in everyday form, clears up anything unclear
(morning or evening, which Aurangabad), confirms, then shows the kundli and
saves it as an image.
"""

from __future__ import annotations

import os
import subprocess
import sys
from datetime import date, datetime, time, timezone
from pathlib import Path
from typing import Callable

from . import labels, places, png
from .chart import Chart, build_chart
from .grahas import GRAHAS
from .nakshatra import nakshatra_of
from .parse import is_unknown, parse_date, parse_time, with_pm
from .svg import chart_svg
from .timescale import jd_from_utc

ASK = {
    "hi": {
        "name": "आपका नाम? (छोड़ने के लिए Enter दबाएँ)",
        "date": "जन्म तिथि? (जैसे 15-08-1995 या 15 अगस्त 1995)",
        "time": "जन्म समय? (जैसे सुबह 6:30, शाम 7:15 या 18:45)",
        "place": "जन्म स्थान? (शहर या गाँव का नाम)",
        "am_pm": "{t} सुबह या शाम/रात? 1) सुबह  2) दोपहर/शाम/रात",
        "pick_place": "{q} नाम के कई स्थान हैं। कौन सा? नंबर लिखें, या जिला/राज्य के साथ फिर से लिखें:",
        "confirm": "{name}{d}, {t}, {p}. क्या यह सही है? (हाँ/नहीं)",
        "bad_date": "यह तिथि समझ नहीं आई। ऐसे लिखें: 15-08-1995",
        "future_date": "यह तिथि भविष्य की है। कृपया जन्म तिथि लिखें।",
        "bad_time": "यह समय समझ नहीं आया। ऐसे लिखें: सुबह 6:30 या 18:45",
        "no_time": ("जन्म समय के बिना लग्न और भाव सही नहीं बनेंगे। अनुमानित समय भी चलेगा, "
                    "जैसे \"सुबह 6 के आसपास\" के लिए सुबह 6:00 लिखें।"),
        "no_place": "यह स्थान नहीं मिला। नाम फिर से लिखें, या पास के बड़े शहर का नाम लिखें।",
        "restart": "ठीक है, फिर से शुरू करते हैं।",
        "saved": "कुंडली की तस्वीर यहाँ सहेजी गई: {path}",
        "lagna": "लग्न", "now": "अभी चल रही दशा", "yes": ("हाँ", "हा", "han", "haan", "yes", "y", "1"),
        "months": ("जनवरी", "फ़रवरी", "मार्च", "अप्रैल", "मई", "जून", "जुलाई", "अगस्त",
                   "सितंबर", "अक्टूबर", "नवंबर", "दिसंबर"),
        "in_house": "{n} भाव में",
        "periods": ("रात", "सुबह", "दोपहर", "शाम", "रात"),
        "warn_bombay": ("ध्यान दें: 1955 से पहले बॉम्बे का अपना स्थानीय समय (IST से 39 मिनट पीछे) "
                        "चलता था। अगर जन्म समय उस घड़ी से लिखा गया था, तो कुंडली बदल सकती है।"),
        "warn_calcutta": ("ध्यान दें: 1948 से पहले कलकत्ता का अपना स्थानीय समय (IST से 23 मिनट आगे) "
                          "चलता था। अगर जन्म समय उस घड़ी से लिखा गया था, तो कुंडली बदल सकती है।"),
        "warn_lmt": "ध्यान दें: 1906 से पहले भारतीय मानक समय नहीं था। जन्म समय स्थानीय समय हो सकता है।",
        "warn_clock": "ध्यान दें: इस दिन घड़ियाँ बदली गई थीं। कृपया जन्म समय दोबारा जाँचें।",
    },
    "mr": {
        "name": "तुमचे नाव? (वगळण्यासाठी Enter दाबा)",
        "date": "जन्म तारीख? (उदा. 15-08-1995 किंवा 15 ऑगस्ट 1995)",
        "time": "जन्म वेळ? (उदा. सकाळी 6:30, संध्याकाळी 7:15 किंवा 18:45)",
        "place": "जन्म ठिकाण? (शहर किंवा गावाचे नाव)",
        "am_pm": "{t} सकाळी की संध्याकाळी/रात्री? 1) सकाळी  2) दुपारी/संध्याकाळी/रात्री",
        "pick_place": "{q} नावाची अनेक ठिकाणे आहेत. कोणते? क्रमांक लिहा, किंवा जिल्हा/राज्यासह पुन्हा लिहा:",
        "confirm": "{name}{d}, {t}, {p}. हे बरोबर आहे का? (हो/नाही)",
        "bad_date": "ही तारीख समजली नाही. अशी लिहा: 15-08-1995",
        "future_date": "ही तारीख भविष्यातील आहे. कृपया जन्म तारीख लिहा.",
        "bad_time": "ही वेळ समजली नाही. अशी लिहा: सकाळी 6:30 किंवा 18:45",
        "no_time": ("जन्मवेळेशिवाय लग्न आणि स्थाने बरोबर येणार नाहीत. अंदाजे वेळ चालेल, "
                    "उदा. \"सकाळी 6 च्या सुमारास\" असेल तर सकाळी 6:00 लिहा."),
        "no_place": "हे ठिकाण सापडले नाही. नाव पुन्हा लिहा, किंवा जवळच्या मोठ्या शहराचे नाव लिहा.",
        "restart": "ठीक आहे, पुन्हा सुरुवात करूया.",
        "saved": "कुंडलीचे चित्र इथे जतन केले: {path}",
        "lagna": "लग्न", "now": "सध्या चालू असलेली दशा", "yes": ("हो", "होय", "ho", "hoy", "yes", "y", "1"),
        "months": ("जानेवारी", "फेब्रुवारी", "मार्च", "एप्रिल", "मे", "जून", "जुलै", "ऑगस्ट",
                   "सप्टेंबर", "ऑक्टोबर", "नोव्हेंबर", "डिसेंबर"),
        "in_house": "{n} व्या स्थानात",
        "periods": ("रात्री", "सकाळी", "दुपारी", "संध्याकाळी", "रात्री"),
        "warn_bombay": ("लक्षात घ्या: 1955 पूर्वी मुंबईची स्वतःची स्थानिक वेळ (IST पेक्षा 39 मिनिटे मागे) "
                        "होती. जन्मवेळ त्या घड्याळानुसार लिहिली असेल, तर कुंडली बदलू शकते."),
        "warn_calcutta": ("लक्षात घ्या: 1948 पूर्वी कलकत्त्याची स्वतःची स्थानिक वेळ (IST पेक्षा 23 मिनिटे पुढे) "
                          "होती. जन्मवेळ त्या घड्याळानुसार लिहिली असेल, तर कुंडली बदलू शकते."),
        "warn_lmt": "लक्षात घ्या: 1906 पूर्वी भारतीय प्रमाण वेळ नव्हती. जन्मवेळ स्थानिक वेळ असू शकते.",
        "warn_clock": "लक्षात घ्या: या दिवशी घड्याळे बदलली होती. कृपया जन्मवेळ पुन्हा तपासा.",
    },
}

Input = Callable[[str], str]
Output = Callable[[str], None]


class Wizard:
    def __init__(self, ask: Input = input, say: Output = print,
                 out_dir: Path | None = None, today: date | None = None):
        self.ask_raw, self.say = ask, say
        self.out_dir = out_dir
        self.today = today or date.today()
        self.lang = "hi"

    def t(self, key: str, **kw) -> str:
        text = ASK[self.lang][key]
        return text.format(**kw) if kw else text

    def ask(self, prompt: str) -> str:
        return self.ask_raw(prompt + "\n> ").strip()

    # --- questions -------------------------------------------------------

    def ask_language(self) -> None:
        answer = self.ask("भाषा चुनें / भाषा निवडा:  1) हिंदी  2) मराठी")
        self.lang = "mr" if answer.strip() in ("2", "मराठी", "marathi", "mr", "२") else "hi"

    def ask_date(self) -> date:
        while True:
            try:
                d = parse_date(self.ask(self.t("date")))
            except ValueError:
                self.say(self.t("bad_date"))
                continue
            if d > self.today:
                self.say(self.t("future_date"))
                continue
            return d

    def ask_time(self) -> time:
        while True:
            answer = self.ask(self.t("time"))
            if is_unknown(answer):
                self.say(self.t("no_time"))
                continue
            try:
                parsed = parse_time(answer)
            except ValueError:
                self.say(self.t("bad_time"))
                continue
            if not parsed.needs_am_pm:
                return parsed.value
            shown = f"{parsed.value.hour or 12}:{parsed.value.minute:02d}"
            choice = self.ask(self.t("am_pm", t=shown)).strip()
            return with_pm(parsed.value) if choice in ("2", "२") else parsed.value

    def ask_place(self) -> places.Place:
        while True:
            query = self.ask(self.t("place"))
            found = places.lookup(query)
            if not found.found:
                self.say(self.t("no_place"))
                continue
            if not found.ambiguous:
                return found.best
            options = found.matches[:8]
            lines = [self.t("pick_place", q=query)]
            lines += [f"  {i}) {p.label}" for i, p in enumerate(options, 1)]
            choice = self.ask("\n".join(lines)).translate(str.maketrans("०१२३४५६७८९", "0123456789"))
            if choice.isdigit() and 1 <= int(choice) <= len(options):
                return options[int(choice) - 1]
            if choice:
                narrowed = places.lookup(f"{query}, {choice}") if "," not in choice else places.lookup(choice)
                if narrowed.found and not narrowed.ambiguous:
                    return narrowed.best

    # --- display ---------------------------------------------------------

    def describe_date(self, d: date) -> str:
        return f"{d.day} {self.t('months')[d.month - 1]} {d.year}"

    def describe_time(self, t: time) -> str:
        """"सकाळी 6:30", "शाम 7:15": the 12-hour clock with a period word."""
        h = t.hour
        index = 0 if h < 4 else 1 if h < 12 else 2 if h < 17 else 3 if h < 20 else 4
        return f"{self.t('periods')[index]} {h % 12 or 12}:{t.minute:02d}"

    def localise_warning(self, text: str) -> str:
        for marker, key in (("Bombay", "warn_bombay"), ("Calcutta", "warn_calcutta"),
                            ("1906", "warn_lmt"), ("clocks were", "warn_clock")):
            if marker in text:
                return self.t(key)
        return text

    def summary(self, chart: Chart) -> str:
        lang = self.lang
        lines = []
        lg = chart.lagna
        nak = nakshatra_of(lg)
        n_ = labels.digits
        lines.append(f"{self.t('lagna')}: {labels.rashi(int(lg // 30))} "
                     f"{n_(int(lg % 30))}°, {nak.name} {n_(nak.pada)}")
        for key in GRAHAS:
            g = chart.grahas[key]
            n = nakshatra_of(g.longitude)
            vakri = f" ({labels.word('vakri', lang)})" if g.retrograde and key not in ("rahu", "ketu") else ""
            lines.append(
                f"{labels.graha(key, lang)}{vakri}: {labels.rashi(g.rashi)} "
                f"{n_(int(g.degree_in_rashi))}°, "
                f"{self.t('in_house', n=n_(chart.house(key)))}, {n.name} {n_(n.pada)}")
        now = chart.running_dasha(jd_from_utc(datetime.now(timezone.utc)))
        if now:
            chain = " > ".join(labels.graha(p.lord, lang) for p in now)
            lines.append(f"{self.t('now')}: {chain}")
        return "\n".join(lines)

    def save_image(self, chart: Chart, name: str) -> Path:
        out_dir = self.out_dir or _default_dir()
        out_dir.mkdir(parents=True, exist_ok=True)
        stem = f"kundli-{name.replace(' ', '_') + '-' if name else ''}{chart.birth_date.isoformat()}"
        svg = chart_svg(chart, lang=self.lang)
        if png.available():
            try:
                return png.svg_to_png(svg, out_dir / f"{stem}.png")
            except (RuntimeError, OSError, subprocess.SubprocessError):
                pass
        path = out_dir / f"{stem}.svg"
        path.write_text(svg, encoding="utf-8")
        return path

    # --- flow ------------------------------------------------------------

    def run(self) -> tuple[Chart, Path]:
        self.ask_language()
        while True:
            name = self.ask(self.t("name"))
            d = self.ask_date()
            t = self.ask_time()
            place = self.ask_place()
            label = place.devanagari[0] if place.devanagari else place.label
            check = self.ask(self.t("confirm", name=f"{name}: " if name else "",
                                    d=self.describe_date(d), t=self.describe_time(t), p=label))
            if check.lower() in ASK[self.lang]["yes"]:
                break
            self.say(self.t("restart"))
        chart = build_chart(d, t, place)
        self.say("")
        self.say(self.summary(chart))
        for w in chart.warnings:
            self.say("\n" + self.localise_warning(w))
        path = self.save_image(chart, name)
        self.say("\n" + self.t("saved", path=path))
        return chart, path


def _default_dir() -> Path:
    desktop = Path.home() / "Desktop"
    return desktop / "kundli" if desktop.is_dir() else Path.cwd()


def main() -> int:
    try:
        _, path = Wizard().run()
    except (KeyboardInterrupt, EOFError):
        print()
        return 1
    open_file(path)
    return 0


def open_file(path: Path) -> None:
    """Show the saved image, on macOS, when running in a terminal."""
    if sys.platform == "darwin" and sys.stdout.isatty() and os.environ.get("KUNDLI_NO_OPEN") is None:
        subprocess.run(["open", str(path)], check=False)
