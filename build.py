#!/usr/bin/env python3
"""Builds the static PassVCA site: one page per language plus a language picker."""
import html
import importlib
import json
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

SRC = Path(__file__).parent / "src"
sys.path.insert(0, str(Path(__file__).parent))
from content import EMPLOYER, GUIDES, KEY_POINTS, LABELS, SPLIT  # noqa: E402
from content_extra import EXTRA_GUIDES  # noqa: E402

from content_extra import _NL  # noqa: E402
from lang_uk import KEY_POINTS_UK, LABELS_UK, LANG_UK, TOPIC_SLUGS_UK, TOPICS_UK, guides_uk  # noqa: E402
from lang_tr import KEY_POINTS_TR, LABELS_TR, LANG_TR, TOPIC_SLUGS_TR, TOPICS_TR, guides_tr  # noqa: E402

GUIDES = {code: GUIDES[code] + EXTRA_GUIDES.get(code, []) for code in GUIDES}
GUIDES["uk"] = guides_uk(_NL)
LABELS["uk"] = LABELS_UK
KEY_POINTS["uk"] = KEY_POINTS_UK
GUIDES["tr"] = guides_tr(_NL)
LABELS["tr"] = LABELS_TR
KEY_POINTS["tr"] = KEY_POINTS_TR
# Languages whose topic page addresses are written out by hand.
FIXED_TOPIC_SLUGS = {"uk": TOPIC_SLUGS_UK, "tr": TOPIC_SLUGS_TR}
# Later languages: one module lang_<code>.py each, all with the same names.
MORE_LANGS = ["ru", "bg", "es", "pt", "hu", "ar"]
_MORE = {code: importlib.import_module("lang_" + code) for code in MORE_LANGS}
for _code, _m in _MORE.items():
    GUIDES[_code] = _m.guides(_NL)
    LABELS[_code] = _m.LABELS
    KEY_POINTS[_code] = _m.KEY_POINTS
    FIXED_TOPIC_SLUGS[_code] = _m.TOPIC_SLUGS

SITE = "https://ahmadwalidsharif.github.io/passvca"
# Public IndexNow key: lets the site tell Bing and other search engines about new pages.
INDEXNOW_KEY = "1f624351fc5e1930e577ebf3a04212ea"
BRAND = "PassVCA"
# Set to the checkout address once the paid pack is listed; empty shows "coming soon".
CHECKOUT_URL = "https://walidsharif1.gumroad.com/l/uxjav"

TOPICS = {
    "en": ["Laws and safety rules", "Safety consultation and inspections", "Prevention", "Workplace",
           "Personal protective equipment", "Work equipment", "Specific work and conditions",
           "Hazardous substances", "Electricity and radiation", "Fire and explosion", "Accidents", "Emergencies"],
    "pl": ["Przepisy i zasady bezpieczeństwa", "Konsultacje i inspekcje bezpieczeństwa", "Zapobieganie",
           "Miejsce pracy", "Środki ochrony indywidualnej", "Sprzęt roboczy", "Prace i warunki szczególne",
           "Substancje niebezpieczne", "Elektryczność i promieniowanie", "Pożar i wybuch", "Wypadki",
           "Sytuacje awaryjne"],
    "ro": ["Legi și reguli de securitate", "Consultări și inspecții de securitate", "Prevenire", "Locul de muncă",
           "Echipament individual de protecție", "Echipamente de lucru", "Lucrări și condiții speciale",
           "Substanțe periculoase", "Electricitate și radiații", "Incendiu și explozie", "Accidente",
           "Situații de urgență"],
}

TOPICS["uk"] = TOPICS_UK
TOPICS["tr"] = TOPICS_TR
for _code, _m in _MORE.items():
    TOPICS[_code] = _m.TOPICS

LANGS = {
    "en": {
        "name": "English",
        "notice": "Unofficial practice material. The questions are our own, written from the public exam topics, and have not been reviewed by a VCA trainer.",
        "title": "VCA Basis practice exam in English: 40 free questions with explanations",
        "desc": "Free VCA Basis practice exam in English. 40 questions, 60 minutes, the same topic split and pass mark as the real exam, with an explanation for every answer.",
        "h1": "VCA Basis practice exam in English",
        "intro": "Practise for the Dutch VCA Basis safety exam with a full mock exam. You get 40 questions in 60 minutes, split over the same 12 topics as the real exam, and a short explanation for every answer.",
        "facts": [("40", "questions"), ("60 min", "time limit"), ("65%", "needed to pass"), ("10 years", "diploma validity")],
        "faq_title": "About the VCA Basis exam",
        "faq": [
            ("What is VCA?", "VCA is the Dutch safety certificate for people who do practical work in construction, industry and installation. Many employers and employment agencies in the Netherlands and Belgium ask for it."),
            ("How does the exam work?", "The VCA Basis exam has 40 multiple-choice questions and takes 60 minutes. You pass with at least 65% correct, which is 26 questions. The diploma is valid for 10 years."),
            ("In which languages can I take the exam?", "Exam centres offer VCA Basis in Dutch, English, Polish, Romanian, Turkish, Ukrainian, German and more languages. Ask your exam centre which dates are available in your language."),
            ("Are these the real exam questions?", "No. The real questions are secret. These are original practice questions written from the public exam topics, so you train the same knowledge."),
        ],
        "disclaimer": "PassVCA is an independent study aid. It is not connected to SSVV, the owner of the VCA scheme, or to any exam centre. Passing this practice exam does not guarantee passing the official exam.",
        "ui": {
            "start": "Start the practice exam", "startNote": "Free. No account needed. The timer starts when you press the button.",
            "questionOf": "Question {n} of {total}", "timeLeft": "Time left", "prev": "Back", "next": "Next",
            "finish": "Finish exam", "finishEarly": "Finish the exam now", "answered": "{n} of {total} answered",
            "unanswered": "You still have {n} unanswered questions. Press finish again to stop anyway.",
            "passed": "Passed", "failed": "Not passed yet", "score": "{n} of {total} correct. You need {need} to pass.",
            "byTopic": "Your score by topic", "review": "All questions with explanations",
            "yourAnswer": "Your answer:", "correctAnswer": "Correct answer:", "none": "no answer",
            "again": "Try again", "exam": "Practice exam {n}", "otherExams": "Choose another exam",
            "offerTitle": "5 more practice exams", "offerText": "200 extra questions with explanations in English, as a download you can use on your phone without internet. One payment of €9.90.",
            "offerButton": "Get the 5 exams for €9.90", "offerSoon": "Available soon.", "offerFail": "You have not reached the pass mark yet. The real exam costs around €100 every time you take it, so practise until you pass with room to spare.", "offerPass": "You passed this one. The real exam has different questions, so make sure it was not luck: practise five more exams.", "offerNote": "One payment. No account and no subscription.",
        },
    },
    "pl": {
        "name": "Polski",
        "notice": "Nieoficjalny materiał do ćwiczeń. Pytania są naszego autorstwa, napisane na podstawie jawnych tematów egzaminu, i nie zostały sprawdzone przez trenera VCA.",
        "title": "Egzamin VCA po polsku: darmowy test próbny VCA Basis, 40 pytań z wyjaśnieniami",
        "desc": "Darmowy egzamin próbny VCA Basis po polsku. 40 pytań, 60 minut, taki sam podział tematów i próg zaliczenia jak na prawdziwym egzaminie. Wyjaśnienie do każdej odpowiedzi.",
        "h1": "Egzamin próbny VCA Basis po polsku",
        "intro": "Przygotuj się do holenderskiego egzaminu VCA Basis, rozwiązując pełny egzamin próbny. Masz 40 pytań i 60 minut, pytania są podzielone na te same 12 tematów co na prawdziwym egzaminie, a do każdej odpowiedzi dostajesz krótkie wyjaśnienie po polsku.",
        "facts": [("40", "pytań"), ("60 min", "czas"), ("65%", "próg zaliczenia"), ("10 lat", "ważność dyplomu")],
        "faq_title": "O egzaminie VCA Basis",
        "faq": [
            ("Co to jest VCA?", "VCA to holenderski certyfikat bezpieczeństwa dla osób wykonujących prace fizyczne w budownictwie, przemyśle i instalacjach. Wymaga go wielu pracodawców i agencji pracy w Holandii i Belgii."),
            ("Jak wygląda egzamin?", "Egzamin VCA Basis składa się z 40 pytań wielokrotnego wyboru i trwa 60 minut. Zdajesz, jeśli masz co najmniej 65% poprawnych odpowiedzi, czyli 26 pytań. Dyplom jest ważny 10 lat."),
            ("Czy mogę zdawać egzamin po polsku?", "Tak. Ośrodki egzaminacyjne oferują egzamin VCA Basis po polsku, a także po niderlandzku, angielsku, rumuńsku, turecku, ukraińsku i niemiecku. Zapytaj w ośrodku o terminy w języku polskim."),
            ("Czy to są prawdziwe pytania egzaminacyjne?", "Nie. Prawdziwe pytania są tajne. To oryginalne pytania ćwiczeniowe napisane na podstawie jawnych tematów egzaminu, więc ćwiczysz tę samą wiedzę."),
        ],
        "disclaimer": "PassVCA to niezależna pomoc naukowa. Nie jest powiązana z SSVV, właścicielem systemu VCA, ani z żadnym ośrodkiem egzaminacyjnym. Zaliczenie tego egzaminu próbnego nie gwarantuje zdania egzaminu oficjalnego.",
        "ui": {
            "start": "Rozpocznij egzamin próbny", "startNote": "Za darmo. Bez zakładania konta. Czas zaczyna biec po naciśnięciu przycisku.",
            "questionOf": "Pytanie {n} z {total}", "timeLeft": "Pozostały czas", "prev": "Wstecz", "next": "Dalej",
            "finish": "Zakończ egzamin", "finishEarly": "Zakończ egzamin teraz", "answered": "Odpowiedzi: {n} z {total}",
            "unanswered": "Liczba pytań bez odpowiedzi: {n}. Naciśnij zakończ jeszcze raz, aby mimo to skończyć.",
            "passed": "Zdane", "failed": "Jeszcze nie zdane", "score": "Poprawne odpowiedzi: {n} z {total}. Do zaliczenia potrzeba {need}.",
            "byTopic": "Twój wynik według tematów", "review": "Wszystkie pytania z wyjaśnieniami",
            "yourAnswer": "Twoja odpowiedź:", "correctAnswer": "Poprawna odpowiedź:", "none": "brak odpowiedzi",
            "again": "Spróbuj ponownie", "exam": "Egzamin próbny {n}", "otherExams": "Wybierz inny egzamin",
            "offerTitle": "5 kolejnych egzaminów próbnych", "offerText": "200 dodatkowych pytań z wyjaśnieniami po polsku, do pobrania i używania na telefonie bez internetu. Jednorazowa opłata 9,90 €.",
            "offerButton": "Kup 5 egzaminów za 9,90 €", "offerSoon": "Dostępne wkrótce.", "offerFail": "Do progu zaliczenia jeszcze trochę brakuje. Prawdziwy egzamin kosztuje około 100 € za każde podejście, więc ćwicz, aż będziesz zdawać z zapasem.", "offerPass": "Ten egzamin masz zdany. Na prawdziwym egzaminie są inne pytania, więc upewnij się, że to nie przypadek: przećwicz pięć kolejnych egzaminów.", "offerNote": "Jedna opłata. Bez konta i bez abonamentu.",
        },
    },
    "ro": {
        "name": "Română",
        "notice": "Material de exercițiu neoficial. Întrebările sunt ale noastre, scrise după temele publice ale examenului, și nu au fost verificate de un instructor VCA.",
        "title": "Examen VCA în română: test de probă VCA Basis gratuit, 40 de întrebări cu explicații",
        "desc": "Examen de probă VCA Basis gratuit în limba română. 40 de întrebări, 60 de minute, aceeași împărțire pe teme și același prag de promovare ca la examenul real. Explicație la fiecare răspuns.",
        "h1": "Examen de probă VCA Basis în limba română",
        "intro": "Pregătește-te pentru examenul olandez VCA Basis cu un examen de probă complet. Ai 40 de întrebări și 60 de minute, împărțite pe aceleași 12 teme ca la examenul real, și primești o explicație scurtă în română la fiecare răspuns.",
        "facts": [("40", "întrebări"), ("60 min", "timp"), ("65%", "prag de promovare"), ("10 ani", "valabilitatea diplomei")],
        "faq_title": "Despre examenul VCA Basis",
        "faq": [
            ("Ce este VCA?", "VCA este certificatul olandez de securitate pentru cei care fac muncă practică în construcții, industrie și instalații. Îl cer mulți angajatori și multe agenții de muncă din Olanda și Belgia."),
            ("Cum se desfășoară examenul?", "Examenul VCA Basis are 40 de întrebări cu variante de răspuns și durează 60 de minute. Promovezi cu cel puțin 65% răspunsuri corecte, adică 26 de întrebări. Diploma este valabilă 10 ani."),
            ("Pot da examenul în limba română?", "Da. Centrele de examen oferă VCA Basis în română, precum și în olandeză, engleză, poloneză, turcă, ucraineană și germană. Întreabă centrul de examen ce date sunt disponibile în română."),
            ("Sunt acestea întrebările reale de la examen?", "Nu. Întrebările reale sunt secrete. Acestea sunt întrebări de exercițiu originale, scrise după temele publice ale examenului, așa că exersezi aceleași cunoștințe."),
        ],
        "disclaimer": "PassVCA este un material de studiu independent. Nu are legătură cu SSVV, proprietarul sistemului VCA, și nici cu vreun centru de examen. Promovarea acestui examen de probă nu garantează promovarea examenului oficial.",
        "ui": {
            "start": "Începe examenul de probă", "startNote": "Gratuit. Fără cont. Timpul pornește când apeși butonul.",
            "questionOf": "Întrebarea {n} din {total}", "timeLeft": "Timp rămas", "prev": "Înapoi", "next": "Înainte",
            "finish": "Încheie examenul", "finishEarly": "Încheie examenul acum", "answered": "{n} din {total} cu răspuns",
            "unanswered": "Mai ai {n} întrebări fără răspuns. Apasă din nou pe încheie ca să termini oricum.",
            "passed": "Promovat", "failed": "Încă nepromovat", "score": "{n} din {total} corecte. Pentru promovare ai nevoie de {need}.",
            "byTopic": "Rezultatul tău pe teme", "review": "Toate întrebările cu explicații",
            "yourAnswer": "Răspunsul tău:", "correctAnswer": "Răspunsul corect:", "none": "fără răspuns",
            "again": "Încearcă din nou", "exam": "Examen de probă {n}", "otherExams": "Alege alt examen",
            "offerTitle": "Încă 5 examene de probă", "offerText": "200 de întrebări în plus, cu explicații în română, de descărcat și folosit pe telefon fără internet. O singură plată de 9,90 €.",
            "offerButton": "Cumpără cele 5 examene cu 9,90 €", "offerSoon": "Disponibil în curând.", "offerFail": "Încă nu ai atins pragul de promovare. Examenul real costă în jur de 100 € de fiecare dată când îl dai, așa că exersează până treci cu rezervă.", "offerPass": "Pe acesta l-ai promovat. Examenul real are alte întrebări, așa că asigură-te că nu a fost noroc: exersează încă cinci examene.", "offerNote": "O singură plată. Fără cont și fără abonament.",
        },
    },
}

PAGE = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{alternates}
<link rel="stylesheet" href="../style.css">
<script type="application/ld+json">{jsonld}</script>
</head>
<body>
<header><a class="logo" href="../">{brand}</a><nav class="langs" aria-label="Language">{switch}</nav></header>
<main>
<h1>{h1}</h1>
<p>{intro}</p>
<p class="notice" role="note">{notice}</p>
<ul class="facts">{facts}</ul>
<div id="app"><noscript>JavaScript is needed to take the practice exam.</noscript></div>
<h2>{faq_title}</h2>
{faq}
{study}
</main>
<footer><p>{disclaimer}</p></footer>
<script>window.VCA_LANG={lang_js};window.VCA_UI={ui};window.VCA_CONFIG={config};</script>
<script src="../questions.js"></script>
<script src="../app.js"></script>
</body>
</html>
"""

INDEX = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{brand}: free VCA practice exam in your language</title>
<meta name="description" content="Free VCA Basis practice exam with explanations, in 11 languages.">
<link rel="stylesheet" href="style.css">
</head>
<body>
<header><span class="logo">{brand}</span></header>
<main>
<h1>Free VCA practice exam in your language</h1>
<p>Choose your language. Wybierz język. Alege limba.</p>
<p class="notice" role="note">{notice}</p>
<div class="pick">{links}</div>
<p><a href="nl/vca-oefenexamens-uitzendbureaus/">Voor werkgevers en uitzendbureaus</a> · <a href="en/vca-practice-for-employers/">For employers and agencies</a></p>
</main>
<footer><p>{disclaimer}</p></footer>
</body>
</html>
"""


SUB = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">{robots}
{alternates}
<link rel="stylesheet" href="../../style.css">
</head>
<body>
<header><a class="logo" href="../../">{brand}</a><nav class="langs"><a href="../">{home}</a></nav></header>
<main>
<h1>{h1}</h1>
{body}
<p class="notice" role="note">{notice}</p>
<div class="cta"><a class="btn" href="../">{cta}</a><p>{cta_text}</p>{pack}</div>
{study}
</main>
<footer><p>{disclaimer}</p></footer>
</body>
</html>
"""


def slugify(text):
    text = text.replace("ł", "l").replace("Ł", "L")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return "-".join("".join(ch.lower() if ch.isalnum() else " " for ch in text).split())


def load_bank():
    """Reads the free question bank by running questions.js in Node."""
    js = "global.window={};require(process.argv[1]);process.stdout.write(JSON.stringify(window.VCA_EXAMS[1]))"
    res = subprocess.run(["node", "-e", js, str((SRC / "questions.js").resolve())],
                         capture_output=True, text=True, check=True)
    return json.loads(res.stdout)


def topic_slug(code, i):
    if code in FIXED_TOPIC_SLUGS:
        return FIXED_TOPIC_SLUGS[code][i]
    return "vca-" + slugify(TOPICS[code][i])


def study_links(code, prefix, bank):
    """Lists of topic pages and guides, linked relative to `prefix`."""
    lab = LABELS[code]
    topics = "".join(f'<li><a href="{prefix}{topic_slug(code, i)}/">{esc(t)}</a></li>' for i, t in enumerate(TOPICS[code]))
    guides = "".join(f'<li><a href="{prefix}{g["slug"]}/">{esc(g["title"])}</a></li>' for g in GUIDES[code])
    return (f'<h2>{esc(lab["guides"])}</h2>\n<ul class="links">{guides}</ul>\n'
            f'<h2>{esc(lab["study"])}</h2>\n<ol class="links">{topics}</ol>')


LANGS["uk"] = LANG_UK
LANGS["tr"] = LANG_TR
for _code, _m in _MORE.items():
    LANGS[_code] = _m.LANG


def section_html(p):
    """A guide section body: a paragraph, a bullet list or a two-column table."""
    if isinstance(p, str):
        return f"<p>{esc(p)}</p>"
    if p and isinstance(p[0], (list, tuple)):
        rows = "".join(f"<tr><th scope=\"row\">{esc(a)}</th><td>{esc(b)}</td></tr>" for a, b in p)
        return f'<table class="facts">{rows}</table>'
    return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in p) + "</ul>"


def build_study(out, code, bank):
    """Writes the topic pages and guides for one language; returns their site paths."""
    lab, d, made = LABELS[code], LANGS[code], []
    pack = f'<p><a href="{esc(CHECKOUT_URL)}">{esc(lab["pack"])}</a></p>' if CHECKOUT_URL else ""

    def write(slug, title, desc, h1, body, same, index=True):
        # `same` maps each language to the address of the same page in that language.
        alternates = "\n".join(f'<link rel="alternate" hreflang="{c}" href="{SITE}/{c}/{sl}/">'
                               for c, sl in same.items())
        (out / code / slug).mkdir(parents=True)
        (out / code / slug / "index.html").write_text(SUB.format(
            lang=code, title=esc(title), desc=esc(desc), canonical=f"{SITE}/{code}/{slug}/", brand=BRAND,
            alternates=alternates, robots=("" if index else '\n<meta name="robots" content="noindex,follow">'), home=esc(lab["home"]), h1=esc(h1), body=body, notice=esc(d["notice"]), cta=esc(lab["cta"]),
            cta_text=esc(lab["cta_text"]), pack=pack, study=study_links(code, "../", bank),
            disclaimer=esc(d["disclaimer"])), encoding="utf-8")
        # Short pages stay on the site for learners but are kept out of search engines and the sitemap.
        if index:
            made.append(f"{code}/{slug}/")

    for i, topic in enumerate(TOPICS[code]):
        points = "".join(f"<li>{esc(p)}</li>" for p in KEY_POINTS[code][i])
        qs = []
        for q in (q for q in bank if q["t"] == i + 1):
            text, *opts, why = q[code]
            items = "".join(f"<li>{esc(o)}</li>" for o in opts)
            qs.append(f'<section class="q"><h3>{esc(text)}</h3><ol type="A">{items}</ol>'
                      f'<p><b>{esc(lab["correct"])}: {"ABC"[q["c"]]}.</b> {esc(why)}</p></section>')
        body = (f'<p>{esc(lab["topic_intro"].format(n=i + 1, count=SPLIT[i]))}</p>\n'
                f'<h2>{esc(lab["key"])}</h2>\n<ul>{points}</ul>\n'
                f'<h2>{esc(lab["questions"])}</h2>\n' + "\n".join(qs))
        write(topic_slug(code, i), lab["topic_title"].format(topic=topic),
              lab["topic_desc"].format(topic=topic), lab["topic_h1"].format(n=i + 1, topic=topic), body,
              {c: topic_slug(c, i) for c in LANGS}, index=len(qs) >= 3)
    for j, g in enumerate(GUIDES[code]):
        body = "\n".join(f"<h2>{esc(h)}</h2>\n{section_html(p)}" for h, p in g["sections"])
        # Every language has the same guides in the same order.
        write(g["slug"], g["title"], g["desc"], g["title"], body,
              {c: GUIDES[c][j]["slug"] for c in LANGS if j < len(GUIDES[c])})
    return made


EMP = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<link rel="stylesheet" href="../../style.css">
</head>
<body>
<header><a class="logo" href="../../">{brand}</a></header>
<main>
<h1>{h1}</h1>
{body}
<div class="cta">{buy}<p><a href="../../">{try_}</a></p></div>
<p class="notice" role="note">{notice}</p>
</main>
<footer><p>{disclaimer}</p></footer>
</body>
</html>
"""


def build_employer(out):
    """Writes the pages for employers and agencies; returns their site paths."""
    made = []
    for e in EMPLOYER.values():
        body = "\n".join(f"<h2>{esc(h)}</h2>\n<p>{esc(p)}</p>" for h, p in e["sections"])
        buy = f'<a class="btn" href="{esc(CHECKOUT_URL)}?price=149">{esc(e["buy"])}</a>' if CHECKOUT_URL else ""
        path = out / e["slug"]
        path.mkdir(parents=True)
        (path / "index.html").write_text(EMP.format(
            lang=e["lang"], title=esc(e["title"]), desc=esc(e["desc"]), canonical=f'{SITE}/{e["slug"]}/',
            brand=BRAND, h1=esc(e["h1"]), body=body, buy=buy, try_=esc(e["try"]), notice=esc(e["notice"]),
            disclaimer=esc(e["disclaimer"])), encoding="utf-8")
        made.append(e["slug"] + "/")
    return made


def esc(s):
    return html.escape(s, quote=True)


def build(out: Path):
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for name in ("style.css", "app.js", "questions.js"):
        shutil.copy(SRC / name, out / name)
    bank = load_bank()
    urls = ["", *[c + "/" for c in LANGS]]
    for code in LANGS:
        (out / code).mkdir()
        urls += build_study(out, code, bank)
    urls += build_employer(out)
    for code, d in LANGS.items():
        ui = dict(d["ui"], topics=TOPICS[code])
        jsonld = {
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faq"]],
        }
        page = PAGE.format(
            lang=code, title=esc(d["title"]), desc=esc(d["desc"]), brand=BRAND,
            alternates="\n".join([f'<link rel="alternate" hreflang="{c}" href="{SITE}/{c}/">' for c in LANGS]
                                 + [f'<link rel="alternate" hreflang="x-default" href="{SITE}/">']),
            switch="".join(
                f'<a href="../{c}/" lang="{c}"' + (' aria-current="page"' if c == code else "") + f'>{esc(v["name"])}</a>'
                for c, v in LANGS.items()),
            h1=esc(d["h1"]), intro=esc(d["intro"]), notice=esc(d["notice"]),
            facts="".join(f"<li><b>{esc(n)}</b>{esc(label)}</li>" for n, label in d["facts"]),
            faq_title=esc(d["faq_title"]),
            faq="\n".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in d["faq"]),
            disclaimer=esc(d["disclaimer"]),
            jsonld=json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/"),
            lang_js=json.dumps(code), ui=json.dumps(ui, ensure_ascii=False).replace("</", "<\\/"),
            config=json.dumps({"checkoutUrl": CHECKOUT_URL}),
            study=study_links(code, "", bank),
        )
        (out / code / "index.html").write_text(page, encoding="utf-8")
    links = "".join(f'<a href="{c}/" lang="{c}">{esc(v["h1"])}</a>' for c, v in LANGS.items())
    (out / "index.html").write_text(
        INDEX.format(brand=BRAND, links=links, notice=esc(LANGS["en"]["notice"]), disclaimer=esc(LANGS["en"]["disclaimer"])), encoding="utf-8")
    (out / ".nojekyll").write_text("")
    (out / f"{INDEXNOW_KEY}.txt").write_text(INDEXNOW_KEY)
    # Google Search Console ownership file; removing it drops the verification.
    (out / "googleddfa3104c16163eb.html").write_text("google-site-verification: googleddfa3104c16163eb.html")
    (out / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{SITE}/{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    # Right-to-left languages: mark every page of that language so the browser mirrors the layout.
    for code, d in LANGS.items():
        if d.get("dir") == "rtl":
            for f in (out / code).rglob("index.html"):
                f.write_text(f.read_text(encoding="utf-8").replace(
                    f'<html lang="{code}">', f'<html lang="{code}" dir="rtl">', 1), encoding="utf-8")
    # The same list as plain text, a second sitemap format that search engines accept.
    (out / "sitemap.txt").write_text("".join(f"{SITE}/{u}\n" for u in urls), encoding="utf-8")


if __name__ == "__main__":
    build(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "dist")
