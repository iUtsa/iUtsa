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
def header(theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 420
    # neural graph on the right
    import random

    rnd = random.Random(7)
    nodes = []
    layers = [3, 5, 5, 3]
    for li, n in enumerate(layers):
        cx = 830 + li * 105
        for k in range(n):
            cy = 150 + (k - (n - 1) / 2) * 52
            nodes.append((li, cx, cy))
    edges = []
    for a in nodes:
        for b in nodes:
            if b[0] == a[0] + 1 and rnd.random() < 0.62:
                edges.append((a, b))
    edge_svg = "".join(
        f'<line x1="{a[1]}" y1="{a[2]:.1f}" x2="{b[1]}" y2="{b[2]:.1f}" class="e" '
        f'style="animation-delay:{rnd.random() * 4:.2f}s"/>'
        for a, b in edges
    )
    node_svg = "".join(
        f'<circle cx="{cx}" cy="{cy:.1f}" r="7" class="n" fill="{t["panel"]}" '
        f'stroke="url(#g)" stroke-width="2.4" style="animation-delay:{(li * 0.45 + k * 0.17) % 3:.2f}s"/>'
        for k, (li, cx, cy) in enumerate(nodes)
    )
    # little "token" labels feeding the graph
    tokens = ["the", "language", "of", "health"]
    tok_svg = ""
    tx = 700
    for i, tok in enumerate(tokens):
        ty = 98 + i * 34
        w = len(tok) * 9.2 + 18
        tok_svg += (
            f'<g class="tok" style="animation-delay:{i * 0.35:.2f}s">'
            f'<rect x="{tx + 70 - w:.1f}" y="{ty}" width="{w:.1f}" height="24" rx="6" fill="{t["violet"]}" '
            f'fill-opacity="0.08" stroke="{t["violet"]}" stroke-opacity="0.45"/>'
            f'<text x="{tx + 70 - w / 2:.1f}" y="{ty + 17}" text-anchor="middle" font-family="{MONO}" '
            f'font-size="14" fill="{t["violet"]}">{tok}</text></g>'
        )

    first = [n for n in nodes if n[0] == 0]
    for i in range(len(tokens)):
        ty = 98 + i * 34 + 12
        for _, cx, cy in first:
            tok_svg += (f'<line x1="{tx + 72}" y1="{ty}" x2="{cx - 8}" y2="{cy:.1f}" class="e" '
                        f'style="animation-delay:{(i * 0.5) % 4:.2f}s"/>')

    chips_svg, x = "", 64
    for text, col in [("AI Engineer", t["teal"]), ("NLP Researcher", t["violet"]),
                      ("Co-founder & CTO · Trinect", t["coral"])]:
        s, w = chip(x, 290, text, col, t)
        chips_svg += s
        x += w + 12

    ecg = ecg_path(24, W - 24, 380, period=150, amp=0.85)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc">
<title id="title">Arnab Das Utsa</title>
<desc id="desc">AI Engineer, NLP researcher and co-founder and CTO of Trinect. I build AI agents and research tools, and study the language of health.</desc>
<defs>
  <linearGradient id="g" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['teal']}"/><stop offset="1" stop-color="{t['violet']}"/>
  </linearGradient>
  <linearGradient id="fade" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".08" stop-color="#fff"/>
    <stop offset=".92" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>
  </linearGradient>
  <mask id="m"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
  <pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="2" cy="2" r="1.2" fill="{t['dot']}"/>
  </pattern>
  <radialGradient id="glow" cx=".78" cy=".35" r=".55">
    <stop offset="0" stop-color="{t['violet']}" stop-opacity=".16"/>
    <stop offset="1" stop-color="{t['violet']}" stop-opacity="0"/>
  </radialGradient>
  <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>
</defs>
<style>
  .e {{ stroke: url(#g); stroke-width: 1.2; opacity: .18; animation: e 4s ease-in-out infinite; }}
  .n {{ animation: n 3s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  .tok {{ animation: tok 4.5s ease-in-out infinite; }}
  .trace {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: draw 7s cubic-bezier(.6,0,.3,1) infinite; }}
  .cursor {{ animation: blink 1.1s steps(1) infinite; }}
  @keyframes e {{ 0%,100% {{ opacity: .14; }} 50% {{ opacity: .55; }} }}
  @keyframes n {{ 0%,100% {{ transform: scale(1); }} 50% {{ transform: scale(1.35); }} }}
  @keyframes tok {{ 0%,100% {{ opacity: .45; }} 40% {{ opacity: 1; }} }}
  @keyframes draw {{ 0% {{ stroke-dashoffset: 1000; }} 55%,100% {{ stroke-dashoffset: 0; }} }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  @media (prefers-reduced-motion: reduce) {{
    .e, .n, .tok, .cursor {{ animation: none; }}
    .trace {{ animation: none; stroke-dashoffset: 0; }}
  }}
</style>
<rect width="{W}" height="{H}" rx="22" fill="{t['bg']}"/>
<rect width="{W}" height="{H}" rx="22" fill="url(#dots)"/>
<rect width="{W}" height="{H}" rx="22" fill="url(#glow)"/>
<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" rx="22" fill="none" stroke="{t['line']}"/>

<text x="64" y="74" font-family="{MONO}" font-size="16" fill="{t['muted']}">~/iutsa <tspan fill="{t['teal']}">$</tspan> whoami<tspan class="cursor" fill="{t['teal']}"> ▍</tspan></text>
<text x="62" y="150" font-family="{SANS}" font-size="68" font-weight="800" letter-spacing="-1.5" fill="{t['ink']}">Arnab Das Utsa</text>
<text x="64" y="190" font-family="{BANGLA}" font-size="22" fill="{t['muted']}">অর্ণব দাস উৎস</text>
<text x="64" y="234" font-family="{SANS}" font-size="22" fill="{t['ink']}">I build <tspan fill="{t['teal']}" font-weight="700">AI agents</tspan> and research tools,</text>
<text x="64" y="264" font-family="{SANS}" font-size="22" fill="{t['ink']}">and study the <tspan fill="{t['violet']}" font-weight="700">language of health</tspan>.</text>
{chips_svg}

<g>{tok_svg}</g>
<g>{edge_svg}</g>
<g>{node_svg}</g>

<g mask="url(#m)">
  <path d="{ecg}" fill="none" stroke="{t['line']}" stroke-width="2"/>
  <path d="{ecg}" pathLength="1000" stroke-dasharray="1000" stroke-dashoffset="1000" fill="none" stroke="url(#g)" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="1000;0;0" keyTimes="0;.55;1" calcMode="spline" keySplines=".6 0 .3 1;0 0 1 1" dur="7s" repeatCount="indefinite"/></path>
  <circle r="9" fill="{t['coral']}" opacity=".55" filter="url(#blur)"><animateMotion dur="7s" repeatCount="indefinite" keyPoints="0;1;1" keyTimes="0;.55;1" calcMode="spline" keySplines=".6 0 .3 1;0 0 1 1" path="{ecg}"/></circle>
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


def card(p: dict, theme: str) -> str:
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
  <radialGradient id="glow" cx="1" cy="0" r=".9">
    <stop offset="0" stop-color="{a}" stop-opacity=".13"/><stop offset="1" stop-color="{a}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="{t['panel']}" stroke="{t['line']}" stroke-width="1.5"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#glow)"/>
<rect x="36" y="1" width="220" height="3" fill="url(#bar)"/>
<text x="36" y="50" font-family="{MONO}" font-size="12.5" letter-spacing="1.2" fill="{a}">{escape(p['kicker'])}</text>
<text x="{W - 36}" y="52" text-anchor="end" font-family="{SANS}" font-size="22" fill="{t['muted']}">↗</text>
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
        for p in PROJECTS:
            (ASSETS / "cards" / f"{p['slug']}-{theme}.svg").write_text(card(p, theme), encoding="utf-8")
    print("wrote", sorted(str(p.relative_to(ROOT)) for p in ASSETS.rglob("*.svg")))


if __name__ == "__main__":
    main()
