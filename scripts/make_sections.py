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
from make_art import ASSETS, HEAVY, JP, MONO, SANS, THEMES, burst, chip, slant_tag  # noqa: E402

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
<g>
  <circle r="15" fill="{t['coral']}" opacity=".35"><animate attributeName="r" values="12;20;12" dur=".8s" repeatCount="indefinite"/></circle>
  <circle r="9" fill="#fff" stroke="{t['ink']}" stroke-width="3"/>
  <animateMotion dur="7s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.85;1" calcMode="linear" path="{d}"/>
</g>
{nodes}
{labels}
</svg>
"""


def main() -> None:
    (ASSETS / "quests").mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"season-{theme}.svg").write_text(season(theme), encoding="utf-8")
        (ASSETS / f"career-{theme}.svg").write_text(career(theme), encoding="utf-8")
        for n, q in enumerate(QUESTS, 1):
            (ASSETS / "quests" / f"{q['slug']}-{theme}.svg").write_text(quest(q, n, theme), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
