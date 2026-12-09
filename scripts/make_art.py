"""Generate the static artwork for the profile README (anime / sports style).

Writes theme-aware SVGs into assets/:
  header-{dark,light}.svg         animated title card (memoji, focus lines, power bars)
  footer-{dark,light}.svg         racing-stripe "next episode" banner
  cards/<slug>-{dark,light}.svg   manga-panel project cards

Run from the repo root:  python3 scripts/make_art.py
Edit PROJECTS / POWER below, then re-run.
"""
from __future__ import annotations

import base64
import math
import pathlib
import random
from html import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
MEMOJI = ASSETS / "memoji.png"

# Key names are roles, not hues: teal = cool accent, violet = hot accent,
# coral = energy accent, amber = highlight.
THEMES = {
    "dark": dict(
        bg="#0B0F1F", panel="#11172E", ink="#F8FAFC", muted="#9AA4BF", line="#26305A",
        teal="#22D3EE", violet="#FF3D7F", coral="#FF7A1A", amber="#FFD60A", dot="#1C2550",
    ),
    "light": dict(
        bg="#FFF8EE", panel="#FFFFFF", ink="#121218", muted="#5B5B66", line="#E9DFCF",
        teal="#0891B2", violet="#E11D74", coral="#EA580C", amber="#CA8A04", dot="#EADFCB",
    ),
}

SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Helvetica, Arial, sans-serif"
HEAVY = "'Arial Black', 'Segoe UI Black', 'Helvetica Neue', Impact, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"
JP = "'Hiragino Kaku Gothic ProN', 'Hiragino Sans', 'Yu Gothic', Meiryo, 'Noto Sans JP', sans-serif"

SPLINE = 'calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"'


def chip(x: float, y: float, text: str, color: str, t: dict, size: int = 15) -> tuple[str, float]:
    w = len(text) * size * 0.61 + 26
    svg = (
        f'<rect x="{x:.1f}" y="{y}" width="{w:.1f}" height="{size + 16}" rx="{(size + 16) / 2}" '
        f'fill="{color}" fill-opacity="0.10" stroke="{color}" stroke-opacity="0.55"/>'
        f'<text x="{x + w / 2:.1f}" y="{y + size + 4}" text-anchor="middle" font-family="{MONO}" '
        f'font-size="{size}" fill="{color}">{escape(text)}</text>'
    )
    return svg, w


def slant_tag(x: float, y: float, text: str, fill: str, ink: str, size: int = 12) -> tuple[str, float]:
    """A parallelogram label, like an anime episode tag."""
    w = len(text) * size * 0.78 + 30
    h = size + 14
    k = 8
    pts = f"{x + k},{y} {x + w + k},{y} {x + w},{y + h} {x},{y + h}"
    return (f'<polygon points="{pts}" fill="{fill}"/>'
            f'<text x="{x + w / 2 + k / 2:.1f}" y="{y + h - 7}" text-anchor="middle" font-family="{HEAVY}" '
            f'font-weight="900" font-size="{size}" letter-spacing="1.2" fill="{ink}">{escape(text)}</text>'), w


def focus_lines(cx: float, cy: float, n: int, seed: int, r0=(150, 260), r1=1150, da=(0.004, 0.013)) -> str:
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n + rnd.uniform(-0.03, 0.03)
        d = rnd.uniform(*da)
        s = rnd.uniform(*r0)
        p = [(cx + s * math.cos(a), cy + s * math.sin(a)),
             (cx + r1 * math.cos(a - d), cy + r1 * math.sin(a - d)),
             (cx + r1 * math.cos(a + d), cy + r1 * math.sin(a + d))]
        out.append("M" + " L".join(f"{x:.0f},{y:.0f}" for x, y in p) + "Z")
    return " ".join(out)


def burst(n: int, ro: float, ri: float, seed: int = 3) -> str:
    rnd = random.Random(seed)
    pts = []
    for k in range(2 * n):
        r = ro * rnd.uniform(.88, 1.08) if k % 2 == 0 else ri
        a = math.pi * k / n
        pts.append(f"{r * math.cos(a):.1f},{r * math.sin(a):.1f}")
    return " ".join(pts)


# ---------------------------------------------------------------- car
def car(t: dict, uid: str, body: str | None = None, stripe: str | None = None, wheel_dur: float = .35,
        beam: bool = False, exhaust: bool = True, bounce: bool = True) -> str:
    """An original side-view sports car, facing +x, wheels resting on y=0."""
    body = body or t["coral"]
    stripe = stripe or t["amber"]
    ink = t["ink"] if t is THEMES["light"] else "#0B0F1F"
    rim = "#C9D2E3"

    def wheel(x: float) -> str:
        spokes = " ".join(f"M0,0 L{15 * math.cos(k * math.pi / 3):.1f},{15 * math.sin(k * math.pi / 3):.1f}" for k in range(6))
        return (f'<g transform="translate({x} -19)"><circle r="19" fill="{ink}"/><circle r="12" fill="{rim}"/>'
                f'<g><path d="{spokes}" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>'
                f'<animateTransform attributeName="transform" type="rotate" values="0;360" dur="{wheel_dur}s" repeatCount="indefinite"/></g>'
                f'<circle r="4" fill="{ink}"/></g>')

    beam_svg = ""
    if beam:
        beam_svg = (f'<linearGradient id="beam{uid}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{t["amber"]}" stop-opacity=".55"/>'
                    f'<stop offset="1" stop-color="{t["amber"]}" stop-opacity="0"/></linearGradient>'
                    f'<polygon points="106,-44 330,-92 330,6" fill="url(#beam{uid})"><animate attributeName="opacity" values=".85;1;.85" dur=".5s" repeatCount="indefinite"/></polygon>')
    puffs = ""
    if exhaust:
        for k in range(3):
            puffs += (f'<circle cx="-112" cy="-26" r="4" fill="{t["muted"]}" opacity="0">'
                      f'<animate attributeName="cx" values="-112;-185" dur="1.2s" begin="{k * .4:.1f}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="r" values="4;13" dur="1.2s" begin="{k * .4:.1f}s" repeatCount="indefinite"/>'
                      f'<animate attributeName="opacity" values=".55;0" dur="1.2s" begin="{k * .4:.1f}s" repeatCount="indefinite"/></circle>')
    bounce_anim = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -2.5;0 0" dur=".32s" '
                   f'repeatCount="indefinite"/>' if bounce else "")
    return f"""<g>{beam_svg}{puffs}
<ellipse cx="0" cy="2" rx="112" ry="7" fill="#000" opacity=".28"/>
<g>{bounce_anim}
  <polygon points="-112,-60 -84,-60 -90,-52 -106,-52" fill="{ink}"/>
  <line x1="-96" y1="-52" x2="-92" y2="-46" stroke="{ink}" stroke-width="4"/>
  <path d="M-104,-24 L-104,-44 L-92,-50 L-56,-54 C-40,-80 -10,-84 10,-84 L28,-84 C50,-82 64,-70 76,-58 L100,-52 C108,-50 110,-44 110,-36 L110,-26 C110,-20 106,-18 100,-18 L-98,-18 C-102,-18 -104,-20 -104,-24 Z" fill="{body}" stroke="{ink}" stroke-width="3.5" stroke-linejoin="round"/>
  <path d="M-46,-56 C-34,-74 -10,-78 8,-78 L24,-78 C40,-76 54,-68 64,-58 Z" fill="#9FE7F5" stroke="{ink}" stroke-width="3" stroke-linejoin="round"/>
  <path d="M-30,-60 C-22,-70 -8,-73 2,-73" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" opacity=".8"/>
  <line x1="12" y1="-78" x2="10" y2="-56" stroke="{ink}" stroke-width="3"/>
  <rect x="-100" y="-42" width="206" height="6" fill="{stripe}"/>
  <circle cx="-30" cy="-34" r="11" fill="#fff" stroke="{ink}" stroke-width="2.5"/>
  <text x="-30" y="-29.5" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="11.5" fill="{ink}">26</text>
  <ellipse cx="105" cy="-43" rx="5" ry="4" fill="{t['amber']}" stroke="{ink}" stroke-width="2"/>
  <rect x="-105" y="-46" width="6" height="8" fill="#FF2E4D" stroke="{ink}" stroke-width="1.5"/>
  {wheel(-64)}{wheel(66)}
</g></g>"""


# ---------------------------------------------------------------- header
POWER = [("AI AGENTS", .94, "S"), ("NLP RESEARCH", .86, "A+"), ("SHIP SPEED", .97, "S")]
ORBIT_TAGS = [("LLM AGENTS", "teal"), ("NLP", "violet"), ("PYTORCH", "coral"),
              ("LANGGRAPH", "teal"), ("CLINICAL AI", "violet"), ("PYTHON", "amber")]


def header(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 440
    dark = theme == "dark"
    png = base64.b64encode(MEMOJI.read_bytes()).decode()
    cx, cy = 925, 215
    rnd = random.Random(5)

    # memoji geometry
    iw = 236
    ih = iw * 431 / 315
    ix, iy = cx - iw / 2, 402 - ih

    # streaks flying right-to-left
    streaks = ""
    for i in range(16):
        y = rnd.uniform(30, 400)
        ln = rnd.uniform(60, 190)
        d = rnd.uniform(.7, 1.5)
        col = t[rnd.choice(["ink", "teal", "amber", "ink"])]
        streaks += (f'<line x1="0" y1="{y:.0f}" x2="{ln:.0f}" y2="{y:.0f}" stroke="{col}" stroke-width="{rnd.uniform(1.2, 3):.1f}" '
                    f'stroke-linecap="round" opacity="{rnd.uniform(.35, .8):.2f}">'
                    f'<animateTransform attributeName="transform" type="translate" values="1260 0;560 0" dur="{d:.2f}s" '
                    f'begin="{-rnd.uniform(0, d):.2f}s" repeatCount="indefinite"/></line>')

    # orbit tags (front/back halves)
    ox, oy, orx, ory = cx, 300, 215, 58
    orbit = f"M{ox - orx},{oy} a{orx},{ory} 0 1,0 {2 * orx},0 a{orx},{ory} 0 1,0 {-2 * orx},0"
    dur = 22
    tags = ""
    for i, (label, col) in enumerate(ORBIT_TAGS):
        w = len(label) * 9.4 + 26
        tags += (f'<g><polygon points="{-w / 2 + 6},-13 {w / 2 + 6},-13 {w / 2 - 6},13 {-w / 2 - 6},13" fill="{t[col]}"/>'
                 f'<text x="0" y="5" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="12.5" '
                 f'letter-spacing="1" fill="{t["bg"]}">{label}</text>'
                 f'<animateMotion dur="{dur}s" begin="{-i * dur / len(ORBIT_TAGS):.2f}s" repeatCount="indefinite" path="{orbit}"/></g>')

    # power bars
    bars = ""
    for i, (label, val, rank) in enumerate(POWER):
        y = 318 + i * 30
        bw = 250
        bars += (
            f'<text x="64" y="{y + 12}" font-family="{HEAVY}" font-weight="900" font-size="12.5" letter-spacing="1.3" fill="{t["muted"]}">{label}</text>'
            f'<g transform="translate(200 {y}) skewX(-20)">'
            f'<rect width="{bw}" height="14" fill="{t["line"]}"/>'
            f'<rect width="{bw * val:.0f}" height="14" fill="url(#bar)">'
            f'<animate attributeName="width" values="0;{bw * val:.0f}" dur="1.1s" begin="{.5 + i * .18:.2f}s" fill="freeze" {SPLINE.replace(";.45 0 .55 1", "")}/></rect>'
            f'<rect x="0" width="26" height="14" fill="#fff" opacity=".45" clip-path="url(#barclip{i})">'
            f'<animate attributeName="x" values="-30;{bw * val:.0f}" dur="2.2s" begin="{1.8 + i * .3:.1f}s" repeatCount="indefinite"/></rect>'
            f'<clipPath id="barclip{i}"><rect width="{bw * val:.0f}" height="14"/></clipPath>'
            f'</g>'
            f'<text x="{200 + bw + 18}" y="{y + 13}" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="17" fill="{t["amber"]}">{rank}</text>'
        )

    tag1, w1 = slant_tag(64, 44, "PLAYER 01 · CLASS OF '26", t["violet"], "#fff")
    name_shadow = (
        f'<g transform="translate(30 0) skewX(-9)">'
        f'<g font-family="{HEAVY}" font-weight="900" font-size="78" letter-spacing="-1">'
        f'<text x="70" y="156" fill="{t["teal"]}" opacity=".9">ARNAB</text><text x="70" y="236" fill="{t["teal"]}" opacity=".9">DAS UTSA</text>'
        f'<text x="58" y="146" fill="{t["violet"]}">ARNAB</text><text x="58" y="226" fill="{t["violet"]}">DAS UTSA</text>'
        f'<text x="64" y="150" fill="{t["ink"]}">ARNAB</text><text x="64" y="230" fill="{t["ink"]}">DAS UTSA</text>'
        f'</g></g>'
    )

    diag = "660,0 1200,0 1200,440 596,440"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Arnab Das Utsa</title>
<desc id="desc">Anime-style title card: Arnab's memoji waving in front of manga focus lines and an impact burst. AI Engineer, NLP researcher, co-founder and CTO of Trinect.</desc>
<defs>
  <linearGradient id="bar" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['coral']}"/><stop offset=".6" stop-color="{t['violet']}"/><stop offset="1" stop-color="{t['amber']}"/>
  </linearGradient>
  <radialGradient id="burstfill" cx=".5" cy=".5" r=".5">
    <stop offset="0" stop-color="{t['amber']}"/><stop offset=".55" stop-color="{t['coral']}"/><stop offset="1" stop-color="{t['violet']}"/>
  </radialGradient>
  <radialGradient id="htmask" cx="1" cy="0" r="1">
    <stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".55" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="htmask2" cx="0" cy="1" r=".7">
    <stop offset="0" stop-color="#fff" stop-opacity=".8"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <pattern id="ht" width="12" height="12" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">
    <circle cx="6" cy="6" r="2.6" fill="{t['violet'] if dark else t['ink']}"/>
  </pattern>
  <pattern id="stripes" width="44" height="44" patternUnits="userSpaceOnUse" patternTransform="skewX(-35)">
    <rect width="22" height="44" fill="{t['coral']}"/><rect x="22" width="22" height="44" fill="{t['bg']}"/>
    <animateTransform attributeName="patternTransform" type="translate" values="0 0;-44 0" dur=".9s" repeatCount="indefinite" additive="sum"/>
  </pattern>
  <mask id="htm"><rect width="{W}" height="{H}" fill="url(#htmask)"/></mask>
  <mask id="htm2"><rect width="{W}" height="{H}" fill="url(#htmask2)"/></mask>
  <clipPath id="card"><rect width="{W}" height="{H}" rx="22"/></clipPath>
  <clipPath id="right"><polygon points="{diag}"/></clipPath>
  <clipPath id="back"><rect width="{W}" height="{oy}"/></clipPath>
  <clipPath id="front"><rect y="{oy}" width="{W}" height="{H - oy}"/></clipPath>
  <filter id="shadow" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#000" flood-opacity="{.5 if dark else .22}"/></filter>
  <g id="tags">{tags}</g>
</defs>

<g clip-path="url(#card)">
  <rect width="{W}" height="{H}" fill="{t['bg']}"/>
  <rect width="{W}" height="{H}" fill="url(#ht)" mask="url(#htm2)" opacity=".35"/>

  <!-- right panel: focus lines + burst -->
  <g clip-path="url(#right)">
    <rect width="{W}" height="{H}" fill="{t['panel']}"/>
    <rect width="{W}" height="{H}" fill="url(#ht)" mask="url(#htm)" opacity=".45"/>
    <g fill="{t['ink']}" opacity=".5">
      <path d="{focus_lines(cx, cy, 120, 1)}"/>
      <animate attributeName="opacity" values=".35;.6;.35" dur="1.6s" repeatCount="indefinite"/>
      <animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};2 {cx} {cy};0 {cx} {cy}" dur="5s" repeatCount="indefinite"/>
    </g>
    <g fill="{t['coral']}" opacity=".4">
      <path d="{focus_lines(cx, cy, 60, 2, r0=(200, 330), da=(.003, .008))}"/>
      <animate attributeName="opacity" values=".5;.15;.5" dur="1.6s" repeatCount="indefinite"/>
    </g>
    {streaks}
  </g>
  <polygon points="{diag}" fill="none" stroke="{t['ink']}" stroke-width="5"/>
  <line x1="644" y1="0" x2="580" y2="440" stroke="{t['coral']}" stroke-width="5"/>
  <line x1="628" y1="0" x2="564" y2="440" stroke="{t['amber']}" stroke-width="2"/>

  <!-- impact burst -->
  <g transform="translate({cx} {cy + 20})">
    <g><animateTransform attributeName="transform" type="scale" values="1;1.07;1" dur="1.6s" {SPLINE} repeatCount="indefinite"/>
      <polygon points="{burst(18, 185, 128)}" fill="url(#burstfill)" stroke="{t['ink']}" stroke-width="4" stroke-linejoin="round">
        <animateTransform attributeName="transform" type="rotate" values="0;360" dur="60s" repeatCount="indefinite"/></polygon>
      <polygon points="{burst(12, 150, 112, 8)}" fill="{t['amber']}" opacity=".85">
        <animateTransform attributeName="transform" type="rotate" values="360;0" dur="40s" repeatCount="indefinite"/></polygon>
    </g>
  </g>

  <!-- orbit back half -->
  <ellipse cx="{ox}" cy="{oy}" rx="{orx}" ry="{ory}" fill="none" stroke="{t['ink']}" stroke-opacity=".35" stroke-width="2" stroke-dasharray="3 8" clip-path="url(#back)"/>
  <g clip-path="url(#back)" opacity=".75"><use href="#tags"/></g>

  <!-- memoji -->
  <g filter="url(#shadow)">
    <animateTransform attributeName="transform" type="translate" values="0 0;0 -14;0 0" dur="1.6s" {SPLINE} repeatCount="indefinite"/>
    <image href="data:image/png;base64,{png}" x="{ix:.1f}" y="{iy:.1f}" width="{iw}" height="{ih:.1f}">
      <animateTransform attributeName="transform" type="rotate" values="-3 {cx} 402;3 {cx} 402;-3 {cx} 402" dur="3.2s" {SPLINE} repeatCount="indefinite"/>
    </image>
  </g>

  <!-- orbit front half -->
  <ellipse cx="{ox}" cy="{oy}" rx="{orx}" ry="{ory}" fill="none" stroke="{t['ink']}" stroke-width="2.5" clip-path="url(#front)"/>
  <g clip-path="url(#front)"><use href="#tags"/></g>

  <!-- sfx -->
  <g font-family="{HEAVY}" font-weight="900" font-style="italic">
    <text x="1080" y="96" font-size="44" fill="{t['amber']}" stroke="{t['ink']}" stroke-width="2" transform="rotate(12 1080 96)">GO!
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.7;1" dur="3s" repeatCount="indefinite"/></text>
    <text x="728" y="92" font-size="30" fill="{t['teal']}" stroke="{t['ink']}" stroke-width="1.5" transform="rotate(-14 728 92)">!!
      <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.1;.7;1" dur="3s" begin="1.5s" repeatCount="indefinite"/></text>
  </g>

  <!-- left panel: title card -->
  {tag1}
  <g>
    <animateTransform attributeName="transform" type="translate" values="-90 0;8 0;0 0" keyTimes="0;.75;1" dur=".6s" fill="freeze"/>
    {name_shadow}
  </g>
  <text x="66" y="276" font-family="{JP}" font-size="21" font-weight="700" letter-spacing="3" fill="{t['coral']}">アルナブ・ダス・ウトサ</text>
  <text x="66" y="300" font-family="{SANS}" font-size="15.5" fill="{t['muted']}">AI Engineer · NLP Researcher · Co-founder &amp; CTO @ Trinect</text>
  {bars}

  <!-- racing stripes -->
  <rect y="{H - 22}" width="{W}" height="22" fill="url(#stripes)" opacity=".9"/>
  <rect y="{H - 24}" width="{W}" height="3" fill="{t['ink']}"/>
  <g><g transform="scale(.2)">{car(t, 'h', exhaust=False, bounce=False, wheel_dur=.2)}</g>
    <animateTransform attributeName="transform" type="translate" values="-60 {H - 3};1280 {H - 3};1280 {H - 3}" keyTimes="0;.6;1" dur="6s" repeatCount="indefinite"/></g>
</g>
<rect x="1.5" y="1.5" width="{W - 3}" height="{H - 3}" rx="21" fill="none" stroke="{t['ink']}" stroke-width="3"/>
</svg>
"""


# ---------------------------------------------------------------- footer
def footer(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 170
    flag = ""
    for r in range(4):
        for c in range(6):
            if (r + c) % 2 == 0:
                flag += f'<rect x="{1056 + c * 18}" y="{30 + r * 15}" width="18" height="15" fill="{t["ink"]}"/>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Next episode banner">
<defs>
  <pattern id="stripes" width="44" height="44" patternUnits="userSpaceOnUse" patternTransform="skewX(-35)">
    <rect width="22" height="44" fill="{t['coral']}"/><rect x="22" width="22" height="44" fill="{t['violet']}"/>
    <animateTransform attributeName="patternTransform" type="translate" values="0 0;-44 0" dur=".8s" repeatCount="indefinite" additive="sum"/>
  </pattern>
  <clipPath id="c"><polygon points="20,30 1040,30 1020,90 0,90"/></clipPath>
</defs>
<rect x="0" y="30" width="1040" height="60" fill="url(#stripes)" clip-path="url(#c)"/>
<polygon points="20,30 1040,30 1020,90 0,90" fill="none" stroke="{t['ink']}" stroke-width="3"/>
<g transform="skewX(-12)">
  <rect x="96" y="40" width="430" height="40" fill="{t['bg']}" stroke="{t['ink']}" stroke-width="3"/>
  <text x="311" y="69" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-size="22" letter-spacing="2" fill="{t['ink']}">NEXT EPISODE ▸ YOUR TEAM?</text>
</g>
<rect x="1056" y="30" width="108" height="60" fill="{t['bg']}" stroke="{t['ink']}" stroke-width="3"/>
{flag}
<line x1="1172" y1="24" x2="1172" y2="160" stroke="{t['ink']}" stroke-width="4" stroke-linecap="round"/>
<line x1="0" y1="158" x2="1160" y2="158" stroke="{t['ink']}" stroke-width="3" stroke-dasharray="26 14"/>
<g><g transform="scale(.5)">{car(t, 'f', wheel_dur=.25)}</g>
  <animateTransform attributeName="transform" type="translate" values="-80 156;1110 156;1110 156;1300 156" keyTimes="0;.55;.8;1" dur="6s" repeatCount="indefinite"/></g>
<text x="1110" y="118" text-anchor="middle" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="20" fill="{t['amber']}" stroke="{t['ink']}" stroke-width="1" opacity="0" transform="rotate(-8 1110 118)">FINISH!
  <animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.5;.56;.8;.85" dur="6s" repeatCount="indefinite"/></text>
</svg>
"""


# ---------------------------------------------------------------- cards
PROJECTS = [
    dict(
        slug="casual-world-editor", kicker="PRODUCT · SIMULATION", accent="teal",
        title="Casual World Editor",
        lines=["Point a camera at the real world or describe an",
               "imagined one, ask “what if?”, and get a real",
               "simulation, checked against theory."],
        metric="151", metric_label="tests passing · runs 100% on-device",
        chips=["Python", "FastAPI", "React", "Three.js", "MuJoCo"],
    ),
    dict(
        slug="adrd-multiagent-review", kicker="RESEARCH · LLM AGENTS", accent="violet",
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
        slug="edithgpt", kicker="HACKHARVARD 2023", accent="teal",
        title="Edith GPT",
        lines=["An AI calendar that plans your days around",
               "your health and stress levels. Built in a",
               "weekend with a team of four."],
        metric="WINNER", metric_label="Best API Integration",
        chips=["TypeScript", "JavaScript", "Python"],
    ),
]


def card(p: dict, theme: str, delay: float = 0, number: int = 1) -> str:
    t = THEMES[theme]
    W, H = 600, 320
    a = t[p["accent"]]
    cw, ch = W - 12, H - 12
    body = "".join(
        f'<text x="34" y="{140 + i * 25}" font-family="{SANS}" font-size="17" fill="{t["muted"]}">{escape(l)}</text>'
        for i, l in enumerate(p["lines"])
    )
    chips_svg, x = "", 34
    for c in p["chips"]:
        s, w = chip(x, 262, c, t["muted"], t, size=12)
        chips_svg += s
        x += w + 8
    tag, tw = slant_tag(30, 30, p["kicker"], a, t["bg"] if theme == "dark" else "#fff", size=11)
    rnd = random.Random(number)
    lines = ""
    for i in range(5):
        y = rnd.uniform(30, 290)
        ln = rnd.uniform(80, 200)
        lines += f'<line x1="0" y1="{y:.0f}" x2="{ln:.0f}" y2="{y:.0f}" stroke="{a}" stroke-width="{rnd.uniform(1.5, 3):.1f}" stroke-linecap="round" opacity=".5"/>'
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(p['title'])}">
<defs>
  <radialGradient id="htmask" cx="1" cy="0" r=".75">
    <stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </radialGradient>
  <pattern id="ht" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(30)">
    <circle cx="5" cy="5" r="2.1" fill="{a}"/>
  </pattern>
  <mask id="htm"><rect width="{W}" height="{H}" fill="url(#htmask)"/></mask>
  <clipPath id="clip"><rect x="2" y="2" width="{cw}" height="{ch}" rx="10"/></clipPath>
</defs>
<rect x="10" y="10" width="{cw}" height="{ch}" rx="10" fill="{a}"/>
<rect x="2" y="2" width="{cw}" height="{ch}" rx="10" fill="{t['panel']}"/>
<g clip-path="url(#clip)">
  <rect width="{W}" height="{H}" fill="url(#ht)" mask="url(#htm)" opacity=".5"/>
  <g>{lines}
    <animateTransform attributeName="transform" type="translate" values="{W + 40} 0;-260 0;-260 0" keyTimes="0;.18;1" dur="6s" begin="{delay}s" repeatCount="indefinite"/>
  </g>
  <text x="{cw - 22}" y="{ch - 16}" text-anchor="end" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="96" fill="none" stroke="{a}" stroke-width="2" opacity=".28">{number:02d}</text>
</g>
<rect x="2" y="2" width="{cw}" height="{ch}" rx="10" fill="none" stroke="{t['ink']}" stroke-width="3"/>
{tag}
<g font-family="{HEAVY}" font-weight="900" fill="{t['ink']}"><text x="{cw - 24}" y="52" text-anchor="end" font-size="20">▶
  <animate attributeName="fill" values="{t['ink']};{a};{t['ink']}" dur="1.8s" begin="{delay}s" repeatCount="indefinite"/></text></g>
<text x="36" y="103" font-family="{HEAVY}" font-weight="900" font-style="italic" font-size="28" letter-spacing="-.5" fill="{t['ink']}" transform="skewX(-6) translate(10 0)">{escape(p['title'])}</text>
{body}
<text x="34" y="242" font-family="{HEAVY}" font-weight="900"><tspan font-size="28" font-style="italic" fill="{a}">{escape(p['metric'])}</tspan><tspan dx="18" font-family="{SANS}" font-weight="400" font-size="14" fill="{t['muted']}">{escape(p['metric_label'])}</tspan></text>
{chips_svg}
</svg>
"""


def main() -> None:
    (ASSETS / "cards").mkdir(parents=True, exist_ok=True)
    for theme in THEMES:
        (ASSETS / f"header-{theme}.svg").write_text(header(theme), encoding="utf-8")
        (ASSETS / f"footer-{theme}.svg").write_text(footer(theme), encoding="utf-8")
        for i, p in enumerate(PROJECTS):
            (ASSETS / "cards" / f"{p['slug']}-{theme}.svg").write_text(
                card(p, theme, delay=i * 1.0, number=i + 1), encoding="utf-8")
    print("ok")


if __name__ == "__main__":
    main()
