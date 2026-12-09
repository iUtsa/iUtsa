"""Section artwork for the profile README: current season, quest log, career map.

Run from the repo root:  python3 scripts/make_sections.py
Writes assets/season-*.svg, assets/quests/*.svg and assets/career-*.svg.
"""
from __future__ import annotations

import math
import pathlib
import random
import sys
from html import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make_art import ASSETS, HEAVY, JP, MONO, SANS, THEMES, burst, car, chip, focus_lines, slant_tag  # noqa: E402

SPL = 'calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"'


def defs_common(t: dict, a: str = "violet") -> str:
    return f"""
  <pattern id="ht" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">
    <circle cx="5.5" cy="5.5" r="2.3" fill="{t[a]}"/>
  </pattern>
  <radialGradient id="htmask" cx="1" cy="0" r=".8">
    <stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="4" stdDeviation="4" flood-color="#000" flood-opacity=".35"/></filter>"""


def speed(rnd: random.Random, color: str, n: int, y0: float, y1: float, x_from: float, x_to: float,
          dur=(0.8, 1.6), op=(.25, .6)) -> str:
    out = ""
    for _ in range(n):
        y = rnd.uniform(y0, y1)
        ln = rnd.uniform(50, 160)
        d = rnd.uniform(*dur)
        out += (f'<line x1="0" y1="{y:.0f}" x2="{ln:.0f}" y2="{y:.0f}" stroke="{color}" stroke-width="{rnd.uniform(1.2, 2.6):.1f}" '
                f'stroke-linecap="round" opacity="{rnd.uniform(*op):.2f}"><animateTransform attributeName="transform" '
                f'type="translate" values="{x_from:.0f} 0;{x_to:.0f} 0" dur="{d:.2f}s" begin="{-rnd.uniform(0, d):.2f}s" '
                f'repeatCount="indefinite"/></line>')
    return out


# ------------------------------------------------------------ current season
SEASON = [
    dict(kicker="MAIN QUEST", accent="coral", icon="🚀",
         title="Co-founder & CTO · Trinect",
         lines=["Leading engineering at a New Jersey software", "company: LabSpace (research workspace) and",
                "PunchMan (kiosk time clock for shift teams)."],
         poly=[(0, 0), (650, 0), (620, 225), (0, 225)]),
    dict(kicker="SIDE QUEST", accent="violet", icon="🧠",
         title="NLP Researcher · HEART Lab",
         lines=["Clinical NLP for dementia care, LLM agents", "for literature review and structure-aware",
                "language models at Stockton University."],
         poly=[(666, 0), (1200, 0), (1200, 225), (636, 225)]),
    dict(kicker="BOSS DEFEATED", accent="teal", icon="🤖",
         title="2 production AI agents",
         lines=["Spencer's & Spirit Halloween. A BRD agent cut", "documentation turnaround by 50%, a PTO agent",
                "cut scheduling coordination by ~70%."],
         poly=[(0, 241), (610, 241), (580, 466), (0, 466)]),
    dict(kicker="LEVEL UP", accent="amber", icon="🎓",
         title="B.S. Computer Science",
         lines=["Stockton University, May 2026.", "Next stage: a full-time AI / ML, data or",
                "solutions role, anywhere in the US."],
         poly=[(626, 241), (1200, 241), (1200, 466), (596, 466)], stamp="OPEN TO WORK"),
]


def season(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 470
    rnd = random.Random(4)
    tag_ink = t["bg"] if theme == "dark" else "#fff"
    panels = ""
    for i, p in enumerate(SEASON):
        a = t[p["accent"]]
        pts = " ".join(f"{x},{y}" for x, y in p["poly"])
        xs = [x for x, _ in p["poly"]]
        ys = [y for _, y in p["poly"]]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        lx = x0 + 34
        tag, _ = slant_tag(lx, y0 + 26, p["kicker"], a, tag_ink, size=12)
        body = "".join(
            f'<text x="{lx}" y="{y0 + 126 + k * 24}" font-family="{SANS}" font-size="16.5" fill="{t["muted"]}">{escape(l)}</text>'
            for k, l in enumerate(p["lines"]))
        icx, icy = x1 - (102 if i in (0, 2) else 80), y0 + (105 if p.get("stamp") else 150)
        stamp = ""
        if p.get("stamp"):
            stamp = (f'<g transform="translate({x1 - 150} {y0 + 198}) rotate(-8)">'
                     f'<rect x="-96" y="-22" width="192" height="40" rx="6" fill="none" stroke="{a}" stroke-width="3.5"/>'
                     f'<text x="0" y="7" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="20" letter-spacing="2" fill="{a}">{p["stamp"]}</text>'
                     f'<animate attributeName="opacity" values="1;.35;1" dur="1.6s" repeatCount="indefinite"/></g>')
        panels += f"""
<g>
  <clipPath id="p{i}"><polygon points="{pts}"/></clipPath>
  <g clip-path="url(#p{i})">
    <rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="{t['panel']}"/>
    <rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="url(#ht{i})" opacity=".45" mask="url(#m{i})"/>
    {speed(rnd, a, 5, y0 + 10, y1 - 10, x1 + 30, x0 - 200, dur=(1.4, 2.6), op=(.15, .4))}
    <g transform="translate({icx} {icy})">
      <g><animateTransform attributeName="transform" type="rotate" values="0;360" dur="{30 + i * 6}s" repeatCount="indefinite"/>
        <polygon points="{burst(14, 60, 44, i + 2)}" fill="{a}" opacity=".9" stroke="{t['ink']}" stroke-width="3" stroke-linejoin="round"/></g>
      <text x="0" y="16" text-anchor="middle" font-size="46">{p['icon']}
        <animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="{1.6 + i * .2:.1f}s" {SPL} repeatCount="indefinite"/></text>
    </g>
  </g>
  <polygon points="{pts}" fill="none" stroke="{t['ink']}" stroke-width="3.5" stroke-linejoin="round"/>
  {tag}
  <text x="{lx}" y="{y0 + 94}" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="22" fill="{t['ink']}">{escape(p['title'])}</text>
  {body}{stamp}
</g>"""
    masks = "".join(
        f'<pattern id="ht{i}" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">'
        f'<circle cx="5.5" cy="5.5" r="2.3" fill="{t[p["accent"]]}"/></pattern>'
        f'<radialGradient id="g{i}" cx="1" cy="0" r=".7"><stop offset="0" stop-color="#fff" stop-opacity=".9"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
        f'<mask id="m{i}" maskContentUnits="userSpaceOnUse"><rect x="{min(x for x, _ in p["poly"])}" y="{min(y for _, y in p["poly"])}" '
        f'width="{max(x for x, _ in p["poly"]) - min(x for x, _ in p["poly"])}" height="225" fill="url(#g{i})"/></mask>'
        for i, p in enumerate(SEASON))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Current season: Co-founder and CTO at Trinect; NLP researcher at HEART Lab; shipped two production AI agents at Spencer's (BRD turnaround down 50%, PTO coordination down about 70%); B.S. Computer Science, Stockton University, May 2026; open to full-time AI, data and solutions roles anywhere in the US.">
<defs>{masks}</defs>
{panels}
</svg>
"""


# ------------------------------------------------------------ quest log
QUESTS = [
    dict(slug="adrd", status="ONGOING", accent="violet",
         title="ADRD Multi-Agent Scoping Review",
         lines=["A LangGraph panel of 3 reviewer agents on different models, plus an adjudicator",
                "and a verifier, measured against a 3-reviewer human gold standard."],
         stat="268", stat_label="gold-standard articles", chips=["LangGraph", "Gemini", "PubMed", "Human-in-the-loop"]),
    dict(slug="ssaa", status="CLEARED", accent="coral",
         title="SSAA: Structure-Conditioned Sparse Attention",
         lines=["No in-domain gain, but better cross-domain transfer: trained on arXiv CS,",
                "tested on PubMed, and the effect grows with domain distance."],
         stat="−12.3%", stat_label="PubMed perplexity", chips=["PyTorch", "Sparse attention", "206M params"]),
    dict(slug="elmha", status="ONGOING", accent="teal",
         title="ELMHA-AI: Alzheimer's Language Markers",
         lines=["Linguistic markers of Alzheimer's with SNOMED CT term mapping, and a",
                "caregiver-facing site that explains every output in plain language."],
         stat="SNOMED", stat_label="CT term mapping", chips=["Clinical NLP", "SentenceTransformers", "Web"]),
    dict(slug="anxiety", status="IN REVISION", accent="amber",
         title="Early Linguistic Signals of Anxiety",
         lines=["Interpretable signals in sequential social-media posts, now being re-run under",
                "a stricter, audited protocol. Presented at Stockton Research Symposium 2025."],
         stat="arXiv", stat_label="2601.11758 preprint", chips=["NLP", "Interpretability", "Mental health"]),
]


def quest(q: dict, n: int, theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 190
    a = t[q["accent"]]
    rnd = random.Random(n * 7)
    ink_on = t["bg"] if theme == "dark" else "#fff"
    body = "".join(
        f'<text x="236" y="{104 + k * 23}" font-family="{SANS}" font-size="16.5" fill="{t["muted"]}">{escape(l)}</text>'
        for k, l in enumerate(q["lines"]))
    chips_svg, x = "", 236
    for c in q["chips"]:
        s, w = chip(x, 146, c, t["muted"], t, size=12)
        chips_svg += s
        x += w + 8
    sx = 1040
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Quest {n:02d}: {escape(q['title'])} ({q['status'].lower()})">
<defs>{defs_common(t, q['accent'])}
  <mask id="htm"><rect width="{W}" height="{H}" fill="url(#htmask)"/></mask>
  <clipPath id="c"><rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10"/></clipPath>
</defs>
<rect x="10" y="10" width="{W - 12}" height="{H - 12}" rx="10" fill="{a}"/>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['panel']}"/>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#ht)" mask="url(#htm)" opacity=".45"/>
  {speed(rnd, a, 6, 15, 170, W + 40, 150, dur=(1.2, 2.4), op=(.15, .45))}
  <polygon points="2,2 190,2 160,{H - 10} 2,{H - 10}" fill="{a}"/>
  <polygon points="190,2 204,2 174,{H - 10} 160,{H - 10}" fill="{t['ink']}"/>
  <text x="26" y="58" font-family="{HEAVY}" font-weight="900" font-size="15" letter-spacing="3" fill="{ink_on}">QUEST</text>
  <text x="22" y="150" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="96" fill="{ink_on}">{n:02d}</text>
</g>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="none" stroke="{t['ink']}" stroke-width="3"/>
<text x="236" y="64" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="27" fill="{t['ink']}">{escape(q['title'])}</text>
{body}
{chips_svg}
<g transform="translate({sx} 70) rotate(-7)">
  <rect x="-88" y="-24" width="176" height="42" rx="6" fill="{t['bg']}" stroke="{a}" stroke-width="3.5"/>
  <text x="0" y="6" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="{19 if len(q['status']) < 10 else 16}" letter-spacing="2" fill="{a}">{q['status']}</text>
  <animateTransform attributeName="transform" type="scale" values="1;1.06;1" dur="1.8s" additive="sum" {SPL} repeatCount="indefinite"/>
</g>
<text x="{sx}" y="138" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="30" fill="{a}">{escape(q['stat'])}</text>
<text x="{sx}" y="160" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{t['muted']}">{escape(q['stat_label'])}</text>
</svg>
"""


# ------------------------------------------------------------ career map
STAGES = [
    dict(when="2022 – 2025", role="CS & Math Tutor", org="Stockton University", loot="3 years of teaching", accent="teal"),
    dict(when="SEP 2024 – NOW", role="NLP Researcher", org="HEART Lab, Stockton", loot="4 research quests", accent="violet"),
    dict(when="JUN – JUL 2025", role="Data Integration Intern", org="Spencer's & Spirit Halloween", loot="MuleSoft + Apache Hop", accent="teal"),
    dict(when="JUN – AUG 2026", role="AI Engineer Intern", org="Spencer's & Spirit Halloween", loot="2 AI agents shipped", accent="coral"),
    dict(when="SEP – NOV 2026", role="Data Analyst, OMS", org="Spencer's & Spirit Halloween", loot="Halloween-peak OMS data", accent="violet"),
    dict(when="2026 – NOW", role="Co-founder & CTO", org="Trinect LLC", loot="LabSpace · PunchMan", accent="amber", boss=True),
]


def career(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 545
    xs = [110, 300, 490, 690, 880, 1070]
    ys = [225, 365, 225, 365, 225, 365]
    pts = list(zip(xs, ys))
    d = f"M{pts[0][0]},{pts[0][1]}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        mx = (x0 + x1) / 2
        d += f" C{mx},{y0} {mx},{y1} {x1},{y1}"
    rnd = random.Random(9)
    ink_on = t["bg"] if theme == "dark" else "#fff"
    nodes, labels = "", ""
    for i, ((x, y), s) in enumerate(zip(pts, STAGES)):
        a = t[s["accent"]]
        boss = s.get("boss")
        r = 30 if not boss else 38
        hexp = " ".join(f"{x + r * math.cos(math.pi / 6 + k * math.pi / 3):.1f},{y + r * math.sin(math.pi / 6 + k * math.pi / 3):.1f}" for k in range(6))
        if boss:
            nodes += (f'<g transform="translate({x} {y})"><polygon points="{burst(16, 70, 50, 5)}" fill="{t["amber"]}" '
                      f'stroke="{t["ink"]}" stroke-width="3" stroke-linejoin="round"><animateTransform attributeName="transform" '
                      f'type="rotate" values="0;360" dur="24s" repeatCount="indefinite"/></polygon></g>')
            nodes += (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{t["coral"]}" stroke-width="3">'
                      f'<animate attributeName="r" values="{r};{r + 40}" dur="1.8s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values=".9;0" dur="1.8s" repeatCount="indefinite"/></circle>')
        nodes += (f'<polygon points="{hexp}" fill="{a}" stroke="{t["ink"]}" stroke-width="3.5" stroke-linejoin="round"/>'
                  f'<text x="{x}" y="{y + 9}" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" '
                  f'font-size="{26 if not boss else 30}" fill="{ink_on}">{i + 1}</text>')
        up = y < 300
        ly = y - 62 if up else y + (92 if boss else 70)
        sign = -1 if up else 1
        rows = [(s["when"], MONO, 12, "400", a, ""), (s["role"], HEAVY, 15.5, "900", t["ink"], "italic"),
                (s["org"], SANS, 13, "400", t["muted"], ""), ("★ " + s["loot"], SANS, 13, "600", a, "")]
        if up:
            rows = rows[::-1]
        for k, (txt, fam, fs, fw, col, st) in enumerate(rows):
            yy = ly + sign * k * 21
            labels += (f'<text x="{x}" y="{yy}" text-anchor="middle" font-family="{fam}" font-size="{fs}" font-weight="{fw}" '
                       f'font-style="{st or "normal"}" fill="{col}">{escape(txt)}</text>')
        if boss:
            labels += (f'<g transform="translate({x + 4} {y - 74}) rotate(-8)"><rect x="-72" y="-18" width="144" height="32" fill="{t["coral"]}" '
                       f'stroke="{t["ink"]}" stroke-width="2.5"/><text x="0" y="5" text-anchor="middle" font-family="{HEAVY}" '
                       f'font-weight="900" font-size="15" letter-spacing="2" fill="#fff">BOSS STAGE</text>'
                       f'<animate attributeName="opacity" values="1;.4;1" dur="1.2s" repeatCount="indefinite"/></g>')
    tag, _ = slant_tag(40, 30, "CAREER MODE · STAGE SELECT", t["violet"], "#fff", size=13)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Career map: tutor (2022 to 2025), NLP researcher at HEART Lab (2024 to now), data integration intern (2025), AI engineer intern (2026), data analyst (2026), co-founder and CTO at Trinect (2026 to now).">
<defs>{defs_common(t, 'teal')}
  <mask id="htm"><rect width="{W}" height="{H}" fill="url(#htmask)"/></mask>
  <clipPath id="c"><rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10"/></clipPath>
  <linearGradient id="road" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['teal']}"/><stop offset=".5" stop-color="{t['violet']}"/><stop offset="1" stop-color="{t['amber']}"/>
  </linearGradient>
</defs>
<rect x="10" y="10" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['teal']}"/>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['panel']}"/>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#ht)" mask="url(#htm)" opacity=".4"/>
  {speed(rnd, t['ink'], 10, 20, 520, W + 40, -200, dur=(1.6, 3.2), op=(.08, .22))}
</g>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="none" stroke="{t['ink']}" stroke-width="3"/>
{tag}
<text x="{W - 40}" y="52" text-anchor="end" font-family="{JP}" font-size="15" font-weight="700" letter-spacing="2" fill="{t['muted']}">キャリアモード</text>
<path d="{d}" fill="none" stroke="{t['ink']}" stroke-width="26" stroke-linecap="round" opacity=".9"/>
<path d="{d}" fill="none" stroke="url(#road)" stroke-width="18" stroke-linecap="round"/>
<path d="{d}" fill="none" stroke="{t['panel']}" stroke-width="3" stroke-dasharray="14 12" stroke-linecap="round">
  <animate attributeName="stroke-dashoffset" values="0;-52" dur=".7s" repeatCount="indefinite"/>
</path>
{nodes}
<g>
  <g transform="translate(0 15) scale(.36)">{car(t, 'c', exhaust=False, wheel_dur=.25)}</g>
  <animateMotion dur="9s" repeatCount="indefinite" rotate="auto" keyPoints="0;1;1" keyTimes="0;.88;1" calcMode="linear" path="{d}"/>
</g>
{labels}
</svg>
"""


# ------------------------------------------------------------ drive scene
BILLBOARDS = [("AI AGENTS", "teal"), ("NLP · LLMs", "violet"), ("OPEN TO WORK", "amber")]


def drive(theme: str) -> str:
    t = THEMES[theme]
    dark = theme == "dark"
    W, H = 1200, 340
    rnd = random.Random(21)
    road_y = 262
    if dark:
        sky = [("0", "#070A18"), (".6", "#1B1145"), ("1", "#3B1658")]
        mount, mount2 = "#22194F", "#2C1F5E"
        bld = ["#141B3A", "#18204A", "#1D2656"]
        win = [t["amber"], t["teal"], "#FFE8A3"]
        asphalt, lane = "#151826", "#E8ECF5"
    else:
        sky = [("0", "#FFE7C7"), (".55", "#FFC3B5"), ("1", "#FF9DB5")]
        mount, mount2 = "#F2A29A", "#E98C93"
        bld = ["#C98A9F", "#B97A93", "#D99AA8"]
        win = ["#FFF6D9", "#FFFFFF", "#FFE08A"]
        asphalt, lane = "#383848", "#FFFFFF"

    # far mountains (tile 1200)
    def ridge(seed, base, hi, lo):
        r = random.Random(seed)
        pts, x = [f"0,{base}"], 0
        while x < 1200:
            pts.append(f"{x},{base - r.uniform(lo, hi):.0f}")
            x += r.uniform(60, 140)
        pts += [f"1200,{base - (hi + lo) / 2:.0f}", f"1200,{base}"]
        return " ".join(pts)

    mountains = f'<polygon points="{ridge(3, road_y, 150, 70)}" fill="{mount}"/>'
    hills = f'<polygon points="{ridge(8, road_y, 95, 40)}" fill="{mount2}"/>'

    # city skyline tile
    city, x = "", 0
    while x < 1200:
        w = rnd.uniform(40, 90)
        h = rnd.uniform(60, 170)
        top = road_y - h
        city += f'<rect x="{x:.0f}" y="{top:.0f}" width="{w - 4:.0f}" height="{h:.0f}" fill="{rnd.choice(bld)}"/>'
        for wy in range(int(top) + 10, road_y - 12, 16):
            for wx in range(int(x) + 7, int(x + w - 12), 13):
                if rnd.random() < .38:
                    c = rnd.choice(win)
                    blink = (f'<animate attributeName="opacity" values="1;.15;1" dur="{rnd.uniform(1.5, 4):.1f}s" repeatCount="indefinite"/>'
                             if rnd.random() < .08 else "")
                    city += f'<rect x="{wx}" y="{wy}" width="6" height="8" fill="{c}" opacity="{.85 if dark else .9}">{blink}</rect>'
        if rnd.random() < .25:
            city += f'<line x1="{x + w / 2:.0f}" y1="{top:.0f}" x2="{x + w / 2:.0f}" y2="{top - 22:.0f}" stroke="{rnd.choice(bld)}" stroke-width="3"/>' \
                    f'<circle cx="{x + w / 2:.0f}" cy="{top - 23:.0f}" r="3" fill="#FF2E4D"><animate attributeName="opacity" values="1;.1;1" dur="1.4s" repeatCount="indefinite"/></circle>'
        x += w

    # near layer: lamps + billboards (tile 1200)
    near = ""
    for lx in (40, 440, 840):
        near += (f'<line x1="{lx}" y1="{road_y}" x2="{lx}" y2="{road_y - 120}" stroke="{t["muted"]}" stroke-width="5"/>'
                 f'<path d="M{lx},{road_y - 120} q0,-14 22,-14" fill="none" stroke="{t["muted"]}" stroke-width="5"/>'
                 f'<ellipse cx="{lx + 26}" cy="{road_y - 132}" rx="12" ry="5" fill="{t["amber"]}"/>'
                 + (f'<polygon points="{lx + 16},{road_y - 130} {lx + 36},{road_y - 130} {lx + 70},{road_y} {lx - 18},{road_y}" fill="{t["amber"]}" opacity=".10"/>' if dark else ""))
    for (label, col), bx in zip(BILLBOARDS, (170, 570, 970)):
        c = t[col]
        bw = 210
        near += (f'<line x1="{bx + 40}" y1="{road_y}" x2="{bx + 40}" y2="{road_y - 60}" stroke="{t["muted"]}" stroke-width="6"/>'
                 f'<line x1="{bx + bw - 40}" y1="{road_y}" x2="{bx + bw - 40}" y2="{road_y - 60}" stroke="{t["muted"]}" stroke-width="6"/>'
                 f'<g transform="translate({bx} {road_y - 132})"><polygon points="10,0 {bw + 10},0 {bw},72 0,72" fill="{t["panel"]}" stroke="#0B0F1F" stroke-width="4"/>'
                 f'<polygon points="10,0 {bw + 10},0 {bw + 7},14 7,14" fill="{c}"/>'
                 f'<text x="{bw / 2 + 5}" y="52" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="{24 if len(label) < 11 else 20}" fill="{c}">{escape(label)}'
                 + (f'<animate attributeName="opacity" values="1;.55;1;1" keyTimes="0;.1;.2;1" dur="2.6s" repeatCount="indefinite"/>' if dark else "")
                 + '</text></g>')

    stars = ""
    if dark:
        for _ in range(45):
            stars += (f'<circle cx="{rnd.uniform(0, W):.0f}" cy="{rnd.uniform(5, 130):.0f}" r="{rnd.uniform(.6, 1.8):.1f}" fill="#fff">'
                      f'<animate attributeName="opacity" values=".2;1;.2" dur="{rnd.uniform(1.5, 4):.1f}s" begin="{-rnd.uniform(0, 4):.1f}s" repeatCount="indefinite"/></circle>')
        orb = (f'<circle cx="930" cy="78" r="44" fill="#FFF3C4"/><circle cx="946" cy="66" r="44" fill="#1B1145" opacity=".0"/>'
               f'<circle cx="930" cy="78" r="70" fill="#FFF3C4" opacity=".12"/>')
    else:
        orb = (f'<circle cx="930" cy="120" r="62" fill="#FFF1B8"/><circle cx="930" cy="120" r="92" fill="#FFF1B8" opacity=".35">'
               f'<animate attributeName="r" values="86;100;86" dur="4s" repeatCount="indefinite"/></circle>')

    speedlines = speed(rnd, "#fff" if dark else t["ink"], 14, road_y - 70, road_y + 50, 330, -260, dur=(.35, .7), op=(.25, .7))
    tag, _ = slant_tag(28, 24, "▶ PRESS START", t["violet"], "#fff", size=13)

    def layer(gid: str, dur: float) -> str:
        return (f'<g><use href="#{gid}"/><use href="#{gid}" x="1200"/>'
                f'<animateTransform attributeName="transform" type="translate" values="0 0;-1200 0" dur="{dur}s" repeatCount="indefinite"/></g>')

    gauge_needle = (f'<g transform="translate(1110 78)"><circle r="46" fill="{t["panel"]}" stroke="#0B0F1F" stroke-width="4"/>'
                    f'<path d="M-34,22 A40,40 0 1,1 34,22" fill="none" stroke="{t["line"]}" stroke-width="7" stroke-linecap="round"/>'
                    f'<path d="M-34,22 A40,40 0 1,1 34,22" fill="none" stroke="url(#gauge)" stroke-width="7" stroke-linecap="round" pathLength="100" stroke-dasharray="86 100"/>'
                    f'<line x1="0" y1="0" x2="0" y2="-32" stroke="#FF2E4D" stroke-width="4" stroke-linecap="round">'
                    f'<animateTransform attributeName="transform" type="rotate" values="70;88;76;92;70" dur="2.4s" repeatCount="indefinite"/></line>'
                    f'<circle r="5" fill="#0B0F1F"/><text x="0" y="30" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="15" fill="{t["ink"]}">MAX</text></g>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Animated drive: a sports car numbered 26 races through a {'neon night' if dark else 'sunset'} city past billboards reading AI agents, NLP and LLMs, and open to work. Click to drive the 3D version at iutsa.com.">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">{''.join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in sky)}</linearGradient>
  <linearGradient id="gauge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t['teal']}"/><stop offset=".6" stop-color="{t['amber']}"/><stop offset="1" stop-color="#FF2E4D"/></linearGradient>
  <pattern id="curb" width="48" height="10" patternUnits="userSpaceOnUse">
    <rect width="24" height="10" fill="#FF2E4D"/><rect x="24" width="24" height="10" fill="#fff"/>
    <animateTransform attributeName="patternTransform" type="translate" values="0 0;-48 0" dur=".3s" repeatCount="indefinite"/>
  </pattern>
  <pattern id="lane" width="120" height="8" patternUnits="userSpaceOnUse">
    <rect width="64" height="6" fill="{lane}"/>
    <animateTransform attributeName="patternTransform" type="translate" values="0 0;-120 0" dur=".3s" repeatCount="indefinite"/>
  </pattern>
  <clipPath id="c"><rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10"/></clipPath>
  <g id="mtn">{mountains}</g><g id="hill">{hills}</g><g id="city">{city}</g><g id="near">{near}</g>
</defs>
<rect x="10" y="10" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['violet']}"/>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  {stars}{orb}
  {layer('mtn', 70)}
  {layer('hill', 45)}
  {layer('city', 22)}
  {layer('near', 6)}
  <rect y="{road_y}" width="{W}" height="10" fill="url(#curb)"/>
  <rect y="{road_y + 10}" width="{W}" height="{H - road_y}" fill="{asphalt}"/>
  <rect y="{road_y + 38}" width="{W}" height="6" fill="url(#lane)"/>
  {speedlines}
  <g transform="translate(400 {road_y + 58})">{car(t, 'd', beam=dark)}</g>
  {tag}
  <text x="34" y="74" font-family="{SANS}" font-size="15" font-weight="600" fill="{'#fff' if dark else t['ink']}">Click to drive the 3D version of my world at <tspan font-weight="800" fill="{t['amber'] if dark else t['violet']}">iutsa.com</tspan></text>
  {gauge_needle}
</g>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="none" stroke="#0B0F1F" stroke-width="3.5"/>
</svg>
"""


# ------------------------------------------------------------ trophy room
def cup(uid: str, ink: str) -> str:
    bowl = "M-40,-112 L40,-112 C40,-72 22,-52 0,-50 C-22,-52 -40,-72 -40,-112Z"
    return f"""<g>
  <linearGradient id="gold{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#FFF4B0"/><stop offset=".45" stop-color="#FFC83D"/><stop offset="1" stop-color="#C98A0B"/></linearGradient>
  <clipPath id="bowl{uid}"><path d="{bowl}"/></clipPath>
  <path d="M-40,-102 C-66,-102 -66,-70 -28,-64" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>
  <path d="M40,-102 C66,-102 66,-70 28,-64" fill="none" stroke="{ink}" stroke-width="11" stroke-linecap="round"/>
  <path d="M-40,-102 C-66,-102 -66,-70 -28,-64" fill="none" stroke="url(#gold{uid})" stroke-width="6" stroke-linecap="round"/>
  <path d="M40,-102 C66,-102 66,-70 28,-64" fill="none" stroke="url(#gold{uid})" stroke-width="6" stroke-linecap="round"/>
  <rect x="-38" y="-16" width="76" height="16" rx="3" fill="#3B2A1A" stroke="{ink}" stroke-width="3"/>
  <rect x="-26" y="-30" width="52" height="14" rx="2" fill="url(#gold{uid})" stroke="{ink}" stroke-width="3"/>
  <path d="M-9,-30 L9,-30 L5,-52 L-5,-52Z" fill="url(#gold{uid})" stroke="{ink}" stroke-width="3"/>
  <path d="{bowl}" fill="url(#gold{uid})" stroke="{ink}" stroke-width="3.5" stroke-linejoin="round"/>
  <ellipse cx="0" cy="-112" rx="40" ry="6" fill="#E3A21A" stroke="{ink}" stroke-width="3"/>
  <polygon points="0,-98 5,-87 17,-86 8,-78 11,-66 0,-72 -11,-66 -8,-78 -17,-86 -5,-87" fill="#fff" opacity=".9"/>
  <g clip-path="url(#bowl{uid})"><rect x="-70" y="-120" width="14" height="80" fill="#fff" opacity=".7" transform="skewX(-20)">
    <animate attributeName="x" values="-70;70;70" keyTimes="0;.4;1" dur="2.6s" repeatCount="indefinite"/></rect></g>
</g>"""


def medal(uid: str, kind: str, label: str, ink: str) -> str:
    c1, c2, rib = (("#FFFFFF", "#9AA5B8", "#22D3EE") if kind == "silver" else ("#FFD3A6", "#A9592A", "#FF3D7F"))
    return f"""<g>
  <animateTransform attributeName="transform" type="rotate" values="-6;6;-6" dur="2.4s" {SPL} repeatCount="indefinite"/>
  <linearGradient id="m{uid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>
  <polygon points="-22,0 -4,0 10,58 -8,58" fill="{rib}" stroke="{ink}" stroke-width="3"/>
  <polygon points="22,0 4,0 -10,58 8,58" fill="{rib}" stroke="{ink}" stroke-width="3" opacity=".85"/>
  <circle cx="0" cy="86" r="34" fill="url(#m{uid})" stroke="{ink}" stroke-width="3.5"/>
  <circle cx="0" cy="86" r="24" fill="none" stroke="{ink}" stroke-width="2" opacity=".5"/>
  <text x="0" y="96" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="26" fill="{ink}">{label}</text>
</g>"""


def trophy_room(theme: str) -> str:
    import base64
    t = THEMES[theme]
    dark = theme == "dark"
    W, H = 1200, 600
    ink = "#0B0F1F" if dark else t["ink"]
    floor = 540
    rnd = random.Random(33)
    png = base64.b64encode((ASSETS / "memoji.png").read_bytes()).decode()
    tag, _ = slant_tag(30, 26, "VICTORY LAP · TROPHY ROOM", t["amber"], ink, size=13)

    # confetti
    conf = ""
    cols = [t["teal"], t["violet"], t["coral"], t["amber"], "#fff" if dark else t["ink"]]
    for _ in range(70):
        x = rnd.uniform(20, W - 20)
        d = rnd.uniform(3.5, 7)
        b = -rnd.uniform(0, d)
        w, h = rnd.choice([(6, 11), (8, 8), (5, 13)])
        conf += (f'<g><animateTransform attributeName="transform" type="translate" values="{x:.0f} -20;{x + rnd.uniform(-60, 60):.0f} {H + 20}" '
                 f'dur="{d:.1f}s" begin="{b:.1f}s" repeatCount="indefinite"/>'
                 f'<rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" fill="{rnd.choice(cols)}">'
                 f'<animateTransform attributeName="transform" type="rotate" values="0;{rnd.choice([-1, 1]) * 360}" dur="{rnd.uniform(.8, 2):.1f}s" repeatCount="indefinite"/></rect></g>')

    # fireworks
    fw = ""
    for k, (fx, fy, col) in enumerate([(220, 120, t["teal"]), (980, 110, t["violet"]), (640, 70, t["amber"]), (420, 60, t["coral"])]):
        dots = "".join(f'<circle cx="{58 * math.cos(i * math.pi / 8):.1f}" cy="{58 * math.sin(i * math.pi / 8):.1f}" r="3.5" fill="{col}"/>'
                       f'<line x1="{20 * math.cos(i * math.pi / 8):.1f}" y1="{20 * math.sin(i * math.pi / 8):.1f}" x2="{46 * math.cos(i * math.pi / 8):.1f}" y2="{46 * math.sin(i * math.pi / 8):.1f}" stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>'
                       for i in range(16))
        fw += (f'<g transform="translate({fx} {fy})"><g opacity="0">'
               f'<animateTransform attributeName="transform" type="scale" values=".1;1;1.15" keyTimes="0;.35;1" dur="2.4s" begin="{k * .6:.1f}s" repeatCount="indefinite"/>'
               f'<animate attributeName="opacity" values="1;1;0" keyTimes="0;.5;1" dur="2.4s" begin="{k * .6:.1f}s" repeatCount="indefinite"/>{dots}</g></g>')

    # spotlights
    spots = ""
    if dark:
        for sx, a0, a1, dur in [(120, -38, -8, 6), (1080, 38, 8, 7)]:
            spots += (f'<g transform="translate({sx} {floor})"><polygon points="0,0 -70,-620 70,-620" fill="url(#beam)">'
                      f'<animateTransform attributeName="transform" type="rotate" values="{a0};{a1};{a0}" dur="{dur}s" {SPL} repeatCount="indefinite"/></polygon></g>')

    # waving checkered flags
    def flag(x, mirror):
        sq = "".join(f'<rect x="{c * 14}" y="{r * 14}" width="14" height="14" fill="{ink if (r + c) % 2 == 0 else "#fff"}"/>'
                     for r in range(4) for c in range(6))
        sx = -1 if mirror else 1
        return (f'<g transform="translate({x} 170) scale({sx} 1)"><line x1="0" y1="-10" x2="0" y2="{floor - 170}" stroke="{ink}" stroke-width="6" stroke-linecap="round"/>'
                f'<g transform="translate(3 0)"><rect x="-1" y="-1" width="86" height="58" fill="none" stroke="{ink}" stroke-width="3"/>{sq}'
                f'<animateTransform attributeName="transform" type="skewY" values="0;-8;0;6;0" dur="1.4s" additive="sum" repeatCount="indefinite"/></g></g>')

    steps = [
        dict(x=440, w=320, top=330, n="1", fill=t["amber"], l1="HACKHARVARD 2023", l2="Best API Integration · Edith GPT"),
        dict(x=200, w=240, top=400, n="2", fill=t["teal"], l1="RESEARCH SYMPOSIUM", l2="Stockton 2025 · presenter"),
        dict(x=760, w=240, top=430, n="3", fill=t["violet"], l1="TRACKTHON 2020", l2="Top-10 finalist · BRAC University"),
    ]
    podium = ""
    for s in steps:
        x, w, top = s["x"], s["w"], s["top"]
        tall = floor - top > 150
        ny = top + (78 if tall else 56)
        y1 = ny + (26 if tall else 22)
        y2 = y1 + (20 if tall else 18)
        podium += (f'<rect x="{x}" y="{top}" width="{w}" height="{floor - top}" fill="{s["fill"]}" stroke="{ink}" stroke-width="4"/>'
                   f'<rect x="{x}" y="{top}" width="{w}" height="14" fill="#fff" opacity=".35"/>'
                   f'<text x="{x + w / 2}" y="{ny}" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="{64 if tall else 48}" fill="{ink}">{s["n"]}</text>'
                   f'<text x="{x + w / 2}" y="{y1}" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="15" letter-spacing="1" fill="{ink}">{s["l1"]}</text>'
                   f'<text x="{x + w / 2}" y="{y2}" text-anchor="middle" font-family="{SANS}" font-weight="700" font-size="13" fill="{ink}">{escape(s["l2"])}</text>')

    mw = 165
    mh = mw * 431 / 315
    memoji = (f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -12;0 0" dur=".9s" {SPL} repeatCount="indefinite"/>'
              f'<image href="data:image/png;base64,{png}" x="{548 - mw / 2:.0f}" y="{330 - mh + 6:.0f}" width="{mw}" height="{mh:.0f}"/></g>')
    trophy = (f'<g transform="translate(688 330)"><g>'
              f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -6;0 0" dur="1.8s" {SPL} repeatCount="indefinite"/>{cup("a", ink)}</g></g>')
    sparkle = ""
    for sx, sy, b in [(640, 190, 0), (740, 205, .7), (700, 170, 1.4), (590, 215, 2.0)]:
        sparkle += (f'<path d="M0,-10 Q0,0 10,0 Q0,0 0,10 Q0,0 -10,0 Q0,0 0,-10Z" fill="{t["amber"]}" transform="translate({sx} {sy})" opacity="0">'
                    f'<animate attributeName="opacity" values="0;1;0" dur="1.8s" begin="{b}s" repeatCount="indefinite"/></path>')

    plaque = (f'<g transform="translate(40 300) rotate(-4)"><rect width="140" height="150" rx="8" fill="{t["panel"]}" stroke="{ink}" stroke-width="3.5"/>'
              f'<rect width="140" height="30" rx="8" fill="{t["coral"]}"/><rect y="22" width="140" height="8" fill="{t["coral"]}"/>'
              f'<text x="70" y="21" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="12" letter-spacing="1.5" fill="#fff">HALL OF FAME</text>'
              f'<text x="70" y="70" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="30" fill="{t["coral"]}">TOP 20</text>'
              f'<text x="70" y="96" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="13" fill="{t["ink"]}">NHSPC 2017</text>'
              f'<text x="70" y="116" text-anchor="middle" font-family="{SANS}" font-size="11.5" fill="{t["muted"]}">National High School</text>'
              f'<text x="70" y="131" text-anchor="middle" font-family="{SANS}" font-size="11.5" fill="{t["muted"]}">Programming Contest, BD</text></g>')

    bg = (f'<linearGradient id="bgg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#090C1C"/><stop offset="1" stop-color="#24124A"/></linearGradient>'
          if dark else
          f'<linearGradient id="bgg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFF4DD"/><stop offset="1" stop-color="#FFD9C2"/></linearGradient>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Trophy room: Arnab on the first-place podium beside a gold trophy for HackHarvard 2023, Best API Integration. Second place: Stockton Research Symposium 2025 presenter. Third place: Trackthon 2020 top-10 finalist. Hall of fame: NHSPC 2017 top 20 in Bangladesh.">
<defs>{bg}
  <linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <pattern id="ht" width="11" height="11" patternUnits="userSpaceOnUse" patternTransform="rotate(30)"><circle cx="5.5" cy="5.5" r="2.3" fill="{t['amber']}"/></pattern>
  <radialGradient id="htmask" cx=".5" cy=".55" r=".5"><stop offset="0" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
  <mask id="htm"><rect width="{W}" height="{H}" fill="url(#htmask)"/></mask>
  <pattern id="stripes" width="44" height="44" patternUnits="userSpaceOnUse" patternTransform="skewX(-35)">
    <rect width="22" height="44" fill="{t['coral']}"/><rect x="22" width="22" height="44" fill="{t['bg']}"/>
    <animateTransform attributeName="patternTransform" type="translate" values="0 0;-44 0" dur=".9s" repeatCount="indefinite" additive="sum"/>
  </pattern>
  <clipPath id="c"><rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10"/></clipPath>
</defs>
<rect x="10" y="10" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['amber']}"/>
<g clip-path="url(#c)">
  <rect width="{W}" height="{H}" fill="url(#bgg)"/>
  <g fill="{t['amber']}" opacity="{.18 if dark else .25}"><path d="{focus_lines(600, 260, 90, 7, r0=(160, 260))}"/>
    <animateTransform attributeName="transform" type="rotate" values="0 600 260;360 600 260" dur="80s" repeatCount="indefinite"/></g>
  <rect width="{W}" height="{H}" fill="url(#ht)" mask="url(#htm)" opacity=".3"/>
  {spots}{fw}
  {flag(1105, True)}{flag(95, False)}
  {plaque}
  <g transform="translate(600 255)"><polygon points="{burst(18, 150, 110, 4)}" fill="{t['coral']}" opacity=".9" stroke="{ink}" stroke-width="3">
    <animateTransform attributeName="transform" type="rotate" values="0;360" dur="40s" repeatCount="indefinite"/></polygon></g>
  {memoji}{trophy}{sparkle}
  <g transform="translate(330 196) rotate(-10)"><polygon points="0,0 120,0 112,26 -8,26" fill="{t['violet']}" stroke="{ink}" stroke-width="3"/>
    <text x="56" y="19" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="15" letter-spacing="2" fill="#fff">WINNER!</text>
    <animateTransform attributeName="transform" type="scale" values="1;1.12;1" dur=".9s" additive="sum" repeatCount="indefinite"/></g>
  {podium}
  <g transform="translate(320 272)">{medal("s", "silver", "2", ink)}</g>
  <g transform="translate(880 302)">{medal("b", "bronze", "3", ink)}</g>
  <g transform="translate(1090 {floor}) scale(.55)">{car(t, 'tr', bounce=False, exhaust=False, wheel_dur=99)}</g>
  <rect y="{floor}" width="{W}" height="{H - floor}" fill="url(#stripes)"/>
  <rect y="{floor}" width="{W}" height="4" fill="{ink}"/>
  {conf}
  {tag}
  <text x="{W - 40}" y="48" text-anchor="end" font-family="{JP}" font-size="16" font-weight="700" letter-spacing="3" fill="{t['muted']}">表彰式</text>
</g>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="none" stroke="{ink}" stroke-width="3.5"/>
</svg>
"""


PIT = [("🌍", "FOUNDING VP", "International Student Org.", "Stockton · 2022 – 2024", "teal"),
       ("🤝", "PEER MENTOR", "Success Scholars Program", "Stockton · 2022 – 2024", "violet"),
       ("🎵", "SECRETARY", "Bengali Student Association", "Stockton · 2023 – 2024", "coral"),
       ("📷", "OFF THE TRACK", "Photography, music & travel", "Sylhet → New Jersey", "amber")]


def pit_crew(theme: str) -> str:
    t = THEMES[theme]
    dark = theme == "dark"
    W, H = 1200, 270
    ink = "#0B0F1F" if dark else t["ink"]
    tag, _ = slant_tag(30, 24, "PIT CREW · COMMUNITY", t["teal"], ink, size=13)
    cards = ""
    for i, (icon, role, org, when, col) in enumerate(PIT):
        x = 34 + i * 288
        c = t[col]
        cards += f"""<g transform="translate({x} 74)">
  <animateTransform attributeName="transform" type="translate" values="{x} 74;{x} 66;{x} 74" dur="2.2s" begin="{i * .35:.2f}s" {SPL} repeatCount="indefinite"/>
  <polygon points="22,8 278,8 262,170 6,170" fill="{c}"/>
  <polygon points="16,0 272,0 256,162 0,162" fill="{t['panel']}" stroke="{ink if not dark else t['ink']}" stroke-width="3"/>
  <circle cx="52" cy="46" r="27" fill="{c}" stroke="{ink}" stroke-width="3"/>
  <text x="52" y="57" text-anchor="middle" font-size="29">{icon}</text>
  <text x="92" y="38" font-family="{MONO}" font-size="11" letter-spacing="1" fill="{c}">CREW 0{i + 1}</text>
  <text x="92" y="60" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="{15 if len(role) < 16 else 12.5}" fill="{t['ink']}">{escape(role)}</text>
  <text x="24" y="108" font-family="{SANS}" font-weight="700" font-size="15" fill="{t['ink']}">{escape(org)}</text>
  <text x="22" y="132" font-family="{SANS}" font-size="13.5" fill="{t['muted']}">{escape(when)}</text>
</g>"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Pit crew: Founding Vice-President, Stockton International Student Organization; Peer Mentor, Success Scholars Program; Secretary, Bengali Student Association; off the track: photography, music and travel, from Sylhet to New Jersey.">
<defs>
  <pattern id="lane" width="60" height="6" patternUnits="userSpaceOnUse"><rect width="34" height="6" fill="{t['amber']}"/>
    <animateTransform attributeName="patternTransform" type="translate" values="0 0;-60 0" dur=".6s" repeatCount="indefinite"/></pattern>
</defs>
{tag}
<text x="{W - 30}" y="44" text-anchor="end" font-family="{JP}" font-size="15" font-weight="700" letter-spacing="3" fill="{t['muted']}">ピットクルー</text>
<rect x="0" y="{H - 14}" width="{W}" height="6" fill="url(#lane)"/>
{cards}
</svg>
"""


def main() -> None:
    (ASSETS / "quests").mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"season-{theme}.svg").write_text(season(theme), encoding="utf-8")
        (ASSETS / f"career-{theme}.svg").write_text(career(theme), encoding="utf-8")
        (ASSETS / f"drive-{theme}.svg").write_text(drive(theme), encoding="utf-8")
        (ASSETS / f"trophies-{theme}.svg").write_text(trophy_room(theme), encoding="utf-8")
        (ASSETS / f"pitcrew-{theme}.svg").write_text(pit_crew(theme), encoding="utf-8")
        for n, q in enumerate(QUESTS, 1):
            (ASSETS / "quests" / f"{q['slug']}-{theme}.svg").write_text(quest(q, n, theme), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
