"""Generate the static artwork for the profile README.

Writes theme-aware SVGs into assets/:
  header-{dark,light}.svg   animated banner (heartbeat line + neural graph)
  footer-{dark,light}.svg   slim heartbeat divider
  cards/<slug>-{dark,light}.svg   featured-project cards

Run from the repo root:  python3 scripts/make_art.py
Edit PROJECTS below to change the cards, then re-run.
"""
from __future__ import annotations


import pathlib
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": dict(
        bg="#0A0E14", panel="#0F1520", ink="#E6EDF3", muted="#8B949E", line="#1E2733",
        teal="#2DD4BF", violet="#A78BFA", coral="#FB7185", amber="#FBBF24", dot="#1A2230",
    ),
    "light": dict(
        bg="#FBFAF7", panel="#FFFFFF", ink="#0F172A", muted="#57606A", line="#E4E2DC",
        teal="#0D9488", violet="#7C3AED", coral="#E11D48", amber="#B45309", dot="#E9E6DF",
    ),
}

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
BANGLA = "'Noto Sans Bengali', 'Bangla Sangam MN', 'Kohinoor Bangla', 'Nirmala UI', Vrinda, sans-serif"


def ecg_path(x0: float, x1: float, y: float, period: float = 150, amp: float = 1.0) -> str:
    """A heartbeat trace from x0 to x1 around baseline y."""
    pts = [(x0, y)]
    x = x0 + 20
    while x + period <= x1:
        b = x
        pts += [
            (b + 18, y), (b + 26, y - 6 * amp), (b + 34, y),      # P wave
            (b + 44, y), (b + 48, y + 8 * amp),                    # Q
            (b + 54, y - 38 * amp), (b + 60, y + 16 * amp),        # R, S
            (b + 66, y), (b + 84, y), (b + 96, y - 10 * amp),      # T wave
            (b + 108, y), (b + period, y),
        ]
        x += period
    pts.append((x1, y))
    return "M" + " L".join(f"{px:.1f},{py:.1f}" for px, py in pts)


def chip(x: float, y: float, text: str, color: str, t: dict, size: int = 15) -> tuple[str, float]:
    w = len(text) * size * 0.61 + 26
    svg = (
        f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{size + 16}" rx="{(size + 16) / 2}" '
        f'fill="{color}" fill-opacity="0.10" stroke="{color}" stroke-opacity="0.55"/>'
        f'<text x="{x + w / 2:.1f}" y="{y + size + 4}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="{size}" fill="{color}">{escape(text)}</text>'
    )
    return svg, w


# ---------------------------------------------------------------- header
MEMOJI = ROOT / "assets" / "memoji.png"
ORBIT_TAGS = [("LLM agents", "teal"), ("NLP", "violet"), ("PyTorch", "coral"),
              ("LangGraph", "teal"), ("clinical AI", "violet"), ("Python", "amber")]


def header(theme: str) -> str:
    import base64
    import random

    t = THEMES[theme]
    W, H = 1200, 440
    dark = theme == "dark"
    rnd = random.Random(11)
    png = base64.b64encode(MEMOJI.read_bytes()).decode()

    # portal geometry
    cx, cy, r = 915, 250, 128
    iw = 220
    ih = iw * 431 / 315
    ix, iy = cx - iw / 2, cy + r - ih

    # orbit (a tilted ring around the portal)
    ox, oy, orx, ory = cx, 300, 212, 60
    orbit = f"M{ox - orx},{oy} a{orx},{ory} 0 1,0 {2 * orx},0 a{orx},{ory} 0 1,0 {-2 * orx},0"
    dur = 26
    tags = ""
    for i, (label, col) in enumerate(ORBIT_TAGS):
        w = len(label) * 8.6 + 26
        c = t[col]
        tags += (
            f'<g><rect x="{-w / 2:.1f}" y="-14" width="{w:.1f}" height="28" rx="14" fill="{t["panel"]}" '
            f'stroke="{c}" stroke-opacity=".7"/><circle cx="{-w / 2 + 13:.1f}" cy="0" r="3" fill="{c}"/>'
            f'<text x="{6:.1f}" y="5" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{c}">{label}</text>'
            f'<animateMotion dur="{dur}s" begin="{-i * dur / len(ORBIT_TAGS):.2f}s" repeatCount="indefinite" path="{orbit}"/></g>'
        )

    # drifting particles
    parts = ""
    for _ in range(22):
        px = rnd.uniform(660, 1180)
        py = rnd.uniform(120, 420)
        d = rnd.uniform(6, 12)
        pr = rnd.uniform(1, 2.4)
        col = t[rnd.choice(["teal", "violet", "coral"])]
        parts += (
            f'<circle cx="{px:.0f}" cy="{py:.0f}" r="{pr:.1f}" fill="{col}">'
            f'<animate attributeName="cy" values="{py:.0f};{py - 110:.0f}" dur="{d:.1f}s" begin="{-rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;.9;0" dur="{d:.1f}s" begin="{-rnd.uniform(0, d):.1f}s" repeatCount="indefinite"/></circle>'
        )

    # twinkling sparkles
    def star(x, y, s, col, begin):
        p = f"M0,{-s} Q0,0 {s},0 Q0,0 0,{s} Q0,0 {-s},0 Q0,0 0,{-s}Z"
        return (f'<path d="{p}" fill="{col}" transform="translate({x},{y})" opacity="0">'
                f'<animate attributeName="opacity" values="0;1;0" dur="3s" begin="{begin}s" repeatCount="indefinite"/></path>')

    sparks = (star(1062, 118, 9, t["amber"], 0) + star(772, 150, 7, t["teal"], 1.1)
              + star(1090, 230, 6, t["violet"], 2.0) + star(600, 70, 6, t["violet"], .6))

    chips_svg, x = "", 64
    for text, col in [("AI Engineer", t["teal"]), ("NLP Researcher", t["violet"]),
                      ("Co-founder & CTO · Trinect", t["coral"])]:
        s, w = chip(x, 300, text, col, t)
        chips_svg += s
        x += w + 12

    ecg = ecg_path(24, W - 24, 404, period=150, amp=0.7)
    ring_bg = t["bg"]
    aur = [(t["violet"], 980, 120, 230, "60 40;-80 60;30 -30;60 40", 18),
           (t["teal"], 760, 330, 200, "-40 -30;70 -10;-20 40;-40 -30", 22),
           (t["coral"], 1120, 360, 150, "0 0;-60 -40;20 -60;0 0", 16)]
    aurora = "".join(
        f'<circle cx="{ax}" cy="{ay}" r="{ar}" fill="{c}" opacity="{.30 if dark else .20}">'
        f'<animateTransform attributeName="transform" type="translate" values="{v}" dur="{d}s" repeatCount="indefinite"/></circle>'
        for c, ax, ay, ar, v, d in aur
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Arnab Das Utsa</title>
<desc id="desc">Memoji of Arnab waving. AI Engineer, NLP researcher and co-founder and CTO of Trinect. I build AI agents and research tools, and study the language of health.</desc>
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['teal']}"/><stop offset="1" stop-color="{t['violet']}"/>
  </linearGradient>
  <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0" stop-color="{t['teal']}"/><stop offset=".5" stop-color="{t['violet']}"/><stop offset="1" stop-color="{t['coral']}"/>
  </linearGradient>
  <linearGradient id="name" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="560" y2="0">
    <stop offset="0" stop-color="{t['ink']}"/><stop offset=".38" stop-color="{t['ink']}"/>
    <stop offset=".47" stop-color="{t['teal']}"/><stop offset=".53" stop-color="{t['violet']}"/>
    <stop offset=".62" stop-color="{t['ink']}"/><stop offset="1" stop-color="{t['ink']}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-600 0;700 0;700 0" keyTimes="0;.6;1" dur="6s" repeatCount="indefinite"/>
  </linearGradient>
  <radialGradient id="portal" cx=".5" cy=".42" r=".6">
    <stop offset="0" stop-color="{t['violet']}" stop-opacity="{.55 if dark else .35}"/>
    <stop offset=".7" stop-color="{t['teal']}" stop-opacity="{.18 if dark else .14}"/>
    <stop offset="1" stop-color="{t['panel']}" stop-opacity="1"/>
  </radialGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/>
    <stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.2" fill="{t['dot']}"/>
  </pattern>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  <clipPath id="pop"><circle cx="{cx}" cy="{cy}" r="{r}"/><rect x="{cx - 160}" y="0" width="320" height="{cy}"/></clipPath>
  <clipPath id="back"><rect x="0" y="0" width="{W}" height="{oy}"/></clipPath>
  <clipPath id="front"><rect x="0" y="{oy}" width="{W}" height="{H - oy}"/></clipPath>
  <filter id="aurora" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="70"/></filter>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="10" stdDeviation="12" flood-color="#000" flood-opacity="{.45 if dark else .18}"/></filter>
  <g id="tags">{tags}</g>
</defs>
<style>
  .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
</style>
<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{t['bg']}"/>
  <g filter="url(#aurora)">{aurora}</g>
  <rect width="{W}" height="{H}" fill="url(#dots)"/>
  {parts}
</g>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{t['line']}"/>

<text x="64" y="74" font-family="{MONO}" font-size="16" fill="{t['muted']}">~/iutsa <tspan fill="{t['teal']}">$</tspan> whoami<tspan class="cursor" fill="{t['teal']}"> ▍</tspan></text>
<text x="62" y="150" font-family="{SANS}" font-size="68" font-weight="800" letter-spacing="-1.5" fill="url(#name)">Arnab Das Utsa</text>
<text x="64" y="192" font-family="{BANGLA}" font-size="22" fill="{t['muted']}">অর্ণব দাস উৎস</text>
<text x="64" y="240" font-family="{SANS}" font-size="22" fill="{t['ink']}">I build <tspan fill="{t['teal']}" font-weight="700">AI agents</tspan> and research tools,</text>
<text x="64" y="270" font-family="{SANS}" font-size="22" fill="{t['ink']}">and study the <tspan fill="{t['violet']}" font-weight="700">language of health</tspan>.</text>
{chips_svg}

<!-- orbit, back half -->
<ellipse cx="{ox}" cy="{oy}" rx="{orx}" ry="{ory}" fill="none" stroke="url(#g)" stroke-opacity=".35" stroke-dasharray="2 7" clip-path="url(#back)"/>
<g clip-path="url(#back)" opacity=".55"><use href="#tags" xlink:href="#tags"/></g>

<!-- portal -->
<g>
  <animateTransform attributeName="transform" type="translate" values="0 0;0 -8;0 0" dur="5s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ring)" stroke-width="2" opacity=".0">
    <animate attributeName="r" values="{r};{r + 70}" dur="3.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".7;0" dur="3.6s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="url(#ring)" stroke-width="2" opacity=".0">
    <animate attributeName="r" values="{r};{r + 70}" dur="3.6s" begin="1.8s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".7;0" dur="3.6s" begin="1.8s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{cx}" cy="{cy}" r="{r + 6}" fill="url(#ring)" opacity=".55" filter="url(#soft)"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="{ring_bg}"/>
  <circle cx="{cx}" cy="{cy}" r="{r}" fill="url(#portal)"/>
  <circle cx="{cx}" cy="{cy}" r="{r + 14}" fill="none" stroke="url(#ring)" stroke-width="3" stroke-linecap="round" stroke-dasharray="90 26 6 26">
    <animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};360 {cx} {cy}" dur="18s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{cx}" cy="{cy}" r="{r + 26}" fill="none" stroke="{t['muted']}" stroke-opacity=".5" stroke-width="1.6" stroke-linecap="round" stroke-dasharray="0.1 11">
    <animateTransform attributeName="transform" type="rotate" values="360 {cx} {cy};0 {cx} {cy}" dur="40s" repeatCount="indefinite"/>
  </circle>
  <circle r="5" fill="{t['coral']}"><animateMotion dur="7s" repeatCount="indefinite" path="M{cx - r - 14},{cy} a{r + 14},{r + 14} 0 1,1 {2 * (r + 14)},0 a{r + 14},{r + 14} 0 1,1 {-2 * (r + 14)},0"/></circle>
  <g clip-path="url(#pop)" filter="url(#shadow)">
    <image href="data:image/png;base64,{png}" x="{ix:.1f}" y="{iy:.1f}" width="{iw}" height="{ih:.1f}">
      <animateTransform attributeName="transform" type="rotate" values="-2.5 {cx} {cy + r};2.5 {cx} {cy + r};-2.5 {cx} {cy + r}" dur="4s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/>
    </image>
  </g>
</g>
{sparks}

<!-- orbit, front half -->
<ellipse cx="{ox}" cy="{oy}" rx="{orx}" ry="{ory}" fill="none" stroke="url(#g)" stroke-opacity=".7" stroke-width="1.5" clip-path="url(#front)"/>
<g clip-path="url(#front)"><use href="#tags" xlink:href="#tags"/></g>

<g mask="url(#m)">
  <path d="{ecg}" fill="none" stroke="{t['line']}" stroke-width="2"/>
  <path d="{ecg}" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="1000" fill="none" stroke="url(#g)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="1000;0;0" keyTimes="0;.55;1" calcMode="spline" keySplines=".6 0 .3 1;0 0 1 1" dur="7s" repeatCount="indefinite"/></path>
  <circle r="9" fill="{t['coral']}" opacity=".55" filter="url(#soft)"><animateMotion dur="7s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.55;1" calcMode="spline" keySplines=".6 0 .3 1;0 0 1 1" path="{ecg}"/></circle>
  <circle r="3.6" fill="{t['coral']}"><animateMotion dur="7s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.55;1" calcMode="spline" keySplines=".6 0 .3 1;0 0 1 1" path="{ecg}"/></circle>
</g>
</svg>
"""


# ---------------------------------------------------------------- footer
def footer(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 90
    ecg = ecg_path(0, W, 52, period=200, amp=0.7)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Heartbeat divider">
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['teal']}" stop-opacity="0"/><stop offset=".2" stop-color="{t['teal']}"/>
    <stop offset=".8" stop-color="{t['violet']}"/><stop offset="1" stop-color="{t['violet']}" stop-opacity="0"/>
  </linearGradient>
</defs>
<style>
  .trace {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: draw 6s cubic-bezier(.6,0,.3,1) infinite; }}
  @keyframes draw {{ 0% {{ stroke-dashoffset: 1000; }} 60%,100% {{ stroke-dashoffset: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{ .trace {{ animation: none; stroke-dashoffset: 0; }} }}
</style>
<path d="{ecg}" fill="none" stroke="{t['line']}" stroke-width="1.6" stroke-linejoin="round"/>
<path d="{ecg}" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="1000" fill="none" stroke="url(#g)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="1000;0;0" keyTimes="0;.6;1" calcMode="spline" keySplines=".6 0 .3 1;0 0 1 1" dur="6s" repeatCount="indefinite"/></path>
</svg>
"""


# ---------------------------------------------------------------- cards
PROJECTS = [
    dict(
        slug="casual-world-editor", kicker="PRODUCT · SIMULATION · ON-DEVICE", accent="teal",
        title="Casual World Editor",
        lines=["Point a camera at the real world or describe an",
               "imagined one, ask “what if?”, and get a real",
               "simulation, checked against theory."],
        metric="151", metric_label="tests passing · runs 100% on-device",
        chips=["Python", "FastAPI", "React", "Three.js", "MuJoCo"],
    ),
    dict(
        slug="adrd-multiagent-review", kicker="RESEARCH · LLM AGENTS · HEART LAB", accent="violet",
        title="ADRD Multi-Agent Review",
        lines=["Three reviewer agents on different models, an",
               "adjudicator and a verifier screen dementia",
               "literature against a human gold standard."],
        metric="1,855 → 408", metric_label="records screened → included",
        chips=["LangGraph", "Python", "Gemini", "PubMed"],
    ),
    dict(
        slug="ssaa", kicker="RESEARCH · LANGUAGE MODELS", accent="coral",
        title="SSAA Sparse Attention",
        lines=["Attention conditioned on document structure.",
               "Trained on arXiv CS, it transfers better to",
               "PubMed than content-only attention."],
        metric="−12.3%", metric_label="PubMed perplexity vs. content-only",
        chips=["PyTorch", "Transformers", "206M params"],
    ),
    dict(
        slug="labspace", kicker="PRODUCT · TRINECT LLC", accent="amber",
        title="LabSpace",
        lines=["A research workspace from finding a lab to",
               "submitting the paper: lab discovery, tracked",
               "experiments and LaTeX writing in one place."],
        metric="CTO", metric_label="co-founder · engineering lead",
        chips=["Lab discovery", "Experiment tracking", "LaTeX"],
    ),
    dict(
        slug="nova-slm", kicker="AI / ML · HUGGING FACE", accent="violet",
        title="NOVA-SLM",
        lines=["A scientific small language model, pretrained",
               "and instruction-tuned for scientific text, and",
               "published on Hugging Face."],
        metric="204M", metric_label="parameters · solo build",
        chips=["PyTorch", "Transformers", "Pretraining"],
    ),
    dict(
        slug="edithgpt", kicker="HACKATHON · HACKHARVARD 2023", accent="teal",
        title="Edith GPT",
        lines=["An AI calendar that plans your days around",
               "your health and stress levels. Built in a",
               "weekend with a team of four."],
        metric="Winner", metric_label="Best API Integration",
        chips=["TypeScript", "JavaScript", "Python"],
    ),
]


def card(p: dict, theme: str, delay: float = 0) -> str:
    t = THEMES[theme]
    W, H = 600, 320
    a = t[p["accent"]]
    body = "".join(
        f'<text x="36" y="{128 + i * 25}" font-family="{SANS}" font-size="17" fill="{t["muted"]}">{escape(l)}</text>'
        for i, l in enumerate(p["lines"])
    )
    chips_svg, x = "", 36
    for c in p["chips"]:
        s, w = chip(x, 266, c, t["muted"], t, size=12)
        chips_svg += s
        x += w + 8
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(p['title'])}">
<defs>
  <linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{a}" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="clip"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18"/></clipPath>
  <linearGradient id="sheen" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{a}" stop-opacity="0"/><stop offset=".5" stop-color="{a}" stop-opacity="{.10 if theme == 'dark' else .08}"/>
    <stop offset="1" stop-color="{a}" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="glow" cx="1" cy="0" r=".9">
    <stop offset="0" stop-color="{a}" stop-opacity=".13"/><stop offset="1" stop-color="{a}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{t['panel']}" stroke="{t['line']}" stroke-width="1.5"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#glow)"/>
<g clip-path="url(#clip)"><rect x="-300" y="-100" width="160" height="{H + 200}" fill="url(#sheen)" transform="rotate(20 {W / 2} {H / 2})">
  <animate attributeName="x" values="-300;{W + 200};{W + 200}" keyTimes="0;.35;1" dur="7s" begin="{delay}s" repeatCount="indefinite"/></rect></g>
<rect x="36" y="1" width="220" height="3" fill="url(#bar)">
  <animate attributeName="width" values="60;260;60" dur="6s" begin="{delay}s" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" repeatCount="indefinite"/></rect>
<circle cx="{W - 40}" cy="46" r="4" fill="{a}"><animate attributeName="opacity" values="1;.25;1" dur="2.4s" begin="{delay}s" repeatCount="indefinite"/></circle>
<text x="36" y="50" font-family="{MONO}" font-size="12.5" letter-spacing="1.2" fill="{a}">{escape(p['kicker'])}</text>
<text x="{W - 54}" y="52" text-anchor="end" font-family="{SANS}" font-size="22" fill="{t['muted']}">↗</text>
<text x="35" y="92" font-family="{SANS}" font-size="30" font-weight="750" letter-spacing="-.4" fill="{t['ink']}">{escape(p['title'])}</text>
{body}
<text x="36" y="236" font-family="{SANS}"><tspan font-size="26" font-weight="800" fill="{a}">{escape(p['metric'])}</tspan><tspan dx="12" font-size="14" fill="{t['muted']}">{escape(p['metric_label'])}</tspan></text>
{chips_svg}
</svg>
"""


def main() -> None:
    (ASSETS / "cards").mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"header-{theme}.svg").write_text(header(theme), encoding="utf-8")
        (ASSETS / f"footer-{theme}.svg").write_text(footer(theme), encoding="utf-8")
        for i, p in enumerate(PROJECTS):
            (ASSETS / "cards" / f"{p['slug']}-{theme}.svg").write_text(card(p, theme, delay=i * 1.1), encoding="utf-8")
    print("wrote", sorted(str(p.relative_to(ROOT)) for p in ASSETS.rglob("*.svg")))


if __name__ == "__main__":
    main()
