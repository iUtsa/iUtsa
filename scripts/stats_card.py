"""Render a GitHub stats card (dark + light SVG) from a GraphQL dump.

Used by .github/workflows/profile-assets.yml:
    gh api graphql -F login=iUtsa -f query="$(cat scripts/stats.graphql)" > stats.json
    python3 scripts/stats_card.py stats.json dist/
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import pathlib
import sys
from html import escape

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from make_art import HEAVY, MONO, SANS, THEMES  # noqa: E402

# Markup and glue code say little about what someone builds.
HIDDEN_LANGS = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Shell", "PowerShell", "Batchfile", "Makefile",
                "Dockerfile", "Procfile", "Hack"}


def load(path: str) -> dict:
    u = json.loads(pathlib.Path(path).read_text())["data"]["user"]
    repos = u["repositories"]
    langs: collections.Counter = collections.Counter()
    colors = {}
    for r in repos["nodes"]:
        for e in r["languages"]["edges"]:
            name = e["node"]["name"]
            if name not in HIDDEN_LANGS:
                langs[name] += e["size"]
                colors[name] = e["node"]["color"] or "#8B949E"
    top = langs.most_common(6)
    total = sum(v for _, v in top) or 1
    c = u["contributionsCollection"]
    return dict(
        contributions=c["contributionCalendar"]["totalContributions"],
        commits=c["totalCommitContributions"],
        repos=repos["totalCount"],
        stars=sum(r["stargazerCount"] for r in repos["nodes"]),
        langs=[(n, v / total, colors[n]) for n, v in top],
        weeks=[[(d["contributionLevel"], d["contributionCount"], d["date"]) for d in w["contributionDays"]]
               for w in c["contributionCalendar"]["weeks"]],
    )


def pct(frac: float) -> str:
    return "&lt;1%" if frac < 0.005 else f"{frac * 100:.0f}%"


def card(s: dict, theme: str) -> str:
    t = THEMES[theme]
    W, H = 1200, 250
    stats = [
        ("Contributions", s["contributions"], t["teal"]),
        ("Commits", s["commits"], t["violet"]),
        ("Public repos", s["repos"], t["coral"]),
        ("Stars earned", s["stars"], t["amber"]),
    ]
    cells = ""
    for i, (label, value, col) in enumerate(stats):
        x = 48 + i * 200
        cells += (
            f'<text x="{x}" y="118" font-family="{HEAVY}" font-size="44" font-weight="900" font-style="italic" fill="{col}">{value:,}</text>'
            f'<text x="{x + 2}" y="146" font-family="{SANS}" font-size="15" fill="{t["muted"]}">{label}</text>'
        )
    # language bar
    bx, by, bw = 880, 92, 272
    bar, legend, x = "", "", bx
    for i, (name, frac, color) in enumerate(s["langs"]):
        w = max(bw * frac, 3)
        bar += f'<rect x="{x:.1f}" y="{by}" width="{w:.1f}" height="10" fill="{color}"/>'
        x += w
        lx = bx + (i % 2) * 140
        ly = 132 + (i // 2) * 26
        legend += (
            f'<circle cx="{lx + 5}" cy="{ly - 5}" r="5" fill="{color}"/>'
            f'<text x="{lx + 16}" y="{ly}" font-family="{SANS}" font-size="14" fill="{t["ink"]}">{escape(name)}'
            f'<tspan fill="{t["muted"]}"> {pct(frac)}</tspan></text>'
        )
    today = dt.date.today().strftime("%b %d, %Y")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="GitHub stats: {s['contributions']:,} contributions in the last year">
<defs>
  <clipPath id="bar"><rect x="{bx}" y="{by}" width="{bw}" height="10" rx="5"/></clipPath>
  <radialGradient id="glow" cx="0" cy="0" r="1">
    <stop offset="0" stop-color="{t['teal']}" stop-opacity=".10"/><stop offset="1" stop-color="{t['teal']}" stop-opacity="0"/>
  </radialGradient>
</defs>
<rect x="10" y="10" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['coral']}"/>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['panel']}" stroke="{t['ink']}" stroke-width="3"/>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="18" fill="url(#glow)"/>
<text x="48" y="54" font-family="{MONO}" font-size="13" letter-spacing="1.2" fill="{t['teal']}">SEASON STATS · LAST 12 MONTHS</text>
<text x="{W - 48}" y="54" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t['muted']}">updated {today}</text>
<line x1="848" y1="80" x2="848" y2="200" stroke="{t['line']}"/>
{cells}
<text x="{bx}" y="76" font-family="{MONO}" font-size="12" letter-spacing="1.2" fill="{t['muted']}">TOP LANGUAGES</text>
<g clip-path="url(#bar)"><rect x="{bx}" y="{by}" width="{bw}" height="10" fill="{t['line']}"/>{bar}</g>
{legend}
<text x="48" y="206" font-family="{SANS}" font-size="13" fill="{t['muted']}">Contributions include private work. Languages by code size across public repos, markup excluded.</text>
</svg>
"""


LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def calendar(s: dict, theme: str) -> str:
    """Contribution grid with a speed-streak scan sweeping across it."""
    t = THEMES[theme]
    cell, gap = 16, 4
    weeks = s["weeks"]
    gw = len(weeks) * (cell + gap) - gap
    W, H = 1200, 250
    ox, oy = (W - gw) / 2, 76
    opac = [0, .3, .5, .75, 1]
    cells = ""
    for wi, week in enumerate(weeks):
        for level, count, date in week:
            wd = dt.date.fromisoformat(date).isoweekday() % 7
            x, y = ox + wi * (cell + gap), oy + wd * (cell + gap)
            lv = LEVELS.index(level) if level in LEVELS else 0
            if lv == 0:
                cells += f'<rect x="{x:.0f}" y="{y}" width="{cell}" height="{cell}" rx="4" fill="{t["line"]}"/>'
            else:
                cells += (f'<rect x="{x:.0f}" y="{y}" width="{cell}" height="{cell}" rx="4" fill="url(#g)" '
                          f'fill-opacity="{opac[lv]}"><title>{count} on {date}</title></rect>')
    months, last = "", None
    for wi, week in enumerate(weeks):
        m = dt.date.fromisoformat(week[0][2]).strftime("%b")
        if m != last and wi < len(weeks) - 2:
            months += (f'<text x="{ox + wi * (cell + gap):.0f}" y="{oy - 12}" font-family="{MONO}" '
                       f'font-size="11" fill="{t["muted"]}">{m}</text>')
            last = m
    total = sum(c for w in weeks for _, c, _ in w)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Contribution calendar: {total:,} contributions in the last year">
<defs>
  <linearGradient id="g" gradientUnits="userSpaceOnUse" x1="{ox}" y1="0" x2="{ox + gw}" y2="0">
    <stop offset="0" stop-color="{t['teal']}"/><stop offset="1" stop-color="{t['violet']}"/>
  </linearGradient>
  <linearGradient id="scan" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="{t['coral']}" stop-opacity="0"/>
    <stop offset=".8" stop-color="{t['coral']}" stop-opacity=".22"/>
    <stop offset="1" stop-color="{t['coral']}" stop-opacity=".9"/>
  </linearGradient>
  <clipPath id="grid"><rect x="{ox - 2}" y="{oy - 2}" width="{gw + 4}" height="{7 * (cell + gap)}"/></clipPath>
</defs>
<rect x="10" y="10" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['coral']}"/>
<rect x="2" y="2" width="{W - 12}" height="{H - 12}" rx="10" fill="{t['panel']}" stroke="{t['ink']}" stroke-width="3"/>
<text x="{ox}" y="40" font-family="{MONO}" font-size="13" letter-spacing="1.2" fill="{t['violet']}">TRAINING LOG</text>
<text x="{ox + gw}" y="40" text-anchor="end" font-family="{MONO}" font-size="12" fill="{t['muted']}">{total:,} in the last year</text>
{months}
{cells}
<g clip-path="url(#grid)">
  <rect y="{oy - 2}" width="90" height="{7 * (cell + gap)}" fill="url(#scan)">
    <animate attributeName="x" values="{ox - 90};{ox + gw};{ox + gw}" keyTimes="0;.8;1" dur="6s" repeatCount="indefinite"/>
  </rect>
</g>
</svg>
"""


def main() -> None:
    src, out = sys.argv[1], pathlib.Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    s = load(src)
    for theme in THEMES:
        (out / f"stats-{theme}.svg").write_text(card(s, theme), encoding="utf-8")
        (out / f"calendar-{theme}.svg").write_text(calendar(s, theme), encoding="utf-8")
    print(json.dumps({k: v for k, v in s.items() if k not in ("langs", "weeks")}), [n for n, _, _ in s["langs"]])


if __name__ == "__main__":
    main()
