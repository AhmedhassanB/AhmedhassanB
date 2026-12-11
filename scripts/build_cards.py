"""Build the README contribution cards.

Writes two self-contained SVGs into the output folder (default: dist/):
  - activity.svg    weekly contribution chart + stats, from the GitHub GraphQL API
  - snake-card.svg  the Platane/snk snake wrapped in a dark card, so it looks the
                    same on light and dark GitHub themes

Usage: python scripts/build_cards.py <github_user> [out_dir]
Needs GITHUB_TOKEN in the environment (the Actions token is enough).
"""

import datetime as dt
import json
import os
import re
import sys
import urllib.request
from xml.sax.saxutils import escape

BG_TOP, BG_MID, BG_END = "#1b1546", "#0e0b26", "#07060f"
CYAN, VIOLET, GREEN, MUTED, TEXT = "#22d3ee", "#8b5cf6", "#34d399", "#94a3b8", "#e2e8f0"
FONT = "'Segoe UI', 'Trebuchet MS', Ubuntu, 'Helvetica Neue', Arial, sans-serif"


def fetch_days(user, token):
    query = """query($login:String!){user(login:$login){contributionsCollection{
      contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "User-Agent": "profile-cards"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    return cal["totalContributions"], weeks


def streaks(days):
    longest = run = 0
    for _, c in days:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    rev = list(reversed(days))
    if rev and rev[0][1] == 0:  # today not done yet: count from yesterday
        rev = rev[1:]
    for _, c in rev:
        if not c:
            break
        current += 1
    return current, longest


def card_defs(w, h):
    return f"""<defs>
  <radialGradient id="bg" cx="50%" cy="40%" r="75%"><stop offset="0%" stop-color="{BG_TOP}"/><stop offset="60%" stop-color="{BG_MID}"/><stop offset="100%" stop-color="{BG_END}"/></radialGradient>
  <linearGradient id="bd" x1="0%" x2="100%"><stop offset="0%" stop-color="{CYAN}"/><stop offset="50%" stop-color="{VIOLET}"/><stop offset="100%" stop-color="{CYAN}"/></linearGradient>
  <linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="{VIOLET}" stop-opacity="0.55"/><stop offset="100%" stop-color="{VIOLET}" stop-opacity="0"/></linearGradient>
  <linearGradient id="line" x1="0%" x2="100%"><stop offset="0%" stop-color="{CYAN}"/><stop offset="100%" stop-color="{VIOLET}"/></linearGradient>
  <filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity="0.035"/></pattern>
</defs>"""


def card_frame(x, y, w, h):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="url(#bg)"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="url(#grid)"/>'
            f'<rect x="{x + 8}" y="{y + 8}" width="{w - 16}" height="{h - 16}" rx="14" fill="none" '
            f'stroke="url(#bd)" stroke-width="2" stroke-opacity="0.85" filter="url(#glow)"/>')


def build_activity(user, total, weeks):
    days = [d for w in weeks for d in w]
    weekly = [sum(c for _, c in w) for w in weeks]
    current, longest = streaks(days)
    best_date, best = max(days, key=lambda d: d[1])

    W, H = 1000, 360
    cx0, cx1, cy0, cy1 = 70, 950, 190, 315  # chart area
    peak = max(max(weekly), 1)
    n = len(weekly)
    pts = [(cx0 + i * (cx1 - cx0) / (n - 1), cy1 - v / peak * (cy1 - cy0)) for i, v in enumerate(weekly)]

    def smooth(points):
        d = f"M{points[0][0]:.1f},{points[0][1]:.1f}"
        for (x0, y0), (x1, y1) in zip(points, points[1:]):
            mx = (x0 + x1) / 2
            d += f" C{mx:.1f},{y0:.1f} {mx:.1f},{y1:.1f} {x1:.1f},{y1:.1f}"
        return d

    line = smooth(pts)
    area = f"{line} L{cx1},{cy1} L{cx0},{cy1} Z"

    gridlines = "".join(
        f'<line x1="{cx0}" x2="{cx1}" y1="{cy1 - f * (cy1 - cy0):.1f}" y2="{cy1 - f * (cy1 - cy0):.1f}" '
        f'stroke="#fff" stroke-opacity="0.07" stroke-dasharray="4 6"/>'
        f'<text x="{cx0 - 12}" y="{cy1 - f * (cy1 - cy0) + 4:.1f}" text-anchor="end" font-size="11" fill="{MUTED}">'
        f'{round(peak * f)}</text>'
        for f in (0, 0.5, 1))

    months, seen = "", set()
    for i, w in enumerate(weeks):
        first = w[0][0]
        key = (first.year, first.month)
        if first.day <= 7 and key not in seen and 0 < i < n - 1:
            seen.add(key)
            months += (f'<text x="{pts[i][0]:.1f}" y="{cy1 + 22}" text-anchor="middle" font-size="11" '
                       f'fill="{MUTED}">{first.strftime("%b")}</text>')

    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{GREEN}"/>'
                   for (x, y), v in zip(pts, weekly) if v)

    stats = [("Contributions", f"{total}", "last 12 months"),
             ("Current streak", f"{current} day{'s' if current != 1 else ''}", "consecutive"),
             ("Longest streak", f"{longest} day{'s' if longest != 1 else ''}", "all year"),
             ("Best day", f"{best}", best_date.strftime("%b %d, %Y") if best else "—")]
    tiles = ""
    tw, gap, tx0 = 205, 20, 70
    for i, (label, value, sub) in enumerate(stats):
        x = tx0 + i * (tw + gap)
        tiles += (f'<rect x="{x}" y="78" width="{tw}" height="82" rx="12" fill="#ffffff" fill-opacity="0.04" '
                  f'stroke="#ffffff" stroke-opacity="0.08"/>'
                  f'<text x="{x + 16}" y="102" font-size="12" letter-spacing="1.5" fill="{MUTED}">{escape(label.upper())}</text>'
                  f'<text x="{x + 16}" y="134" font-size="26" font-weight="700" fill="url(#line)">{escape(value)}</text>'
                  f'<text x="{x + 16}" y="151" font-size="11" fill="{MUTED}">{escape(sub)}</text>')

    updated = dt.date.today().strftime("%b %d, %Y")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{total} GitHub contributions in the last year" font-family="{FONT}">
{card_defs(W, H)}
{card_frame(10, 10, W - 20, H - 20)}
<text x="70" y="56" font-size="20" font-weight="700" fill="{TEXT}" letter-spacing="1">Contribution Activity</text>
<text x="930" y="56" text-anchor="end" font-size="12" fill="{MUTED}">@{escape(user)} · weekly · updated {updated}</text>
{tiles}
{gridlines}
<path d="{area}" fill="url(#area)"/>
<path d="{line}" fill="none" stroke="url(#line)" stroke-width="2.5" stroke-linecap="round" filter="url(#glow)"/>
{dots}
{months}
</svg>
"""


def build_snake_card(snake_svg):
    m = re.search(r'viewBox="([-\d.]+) ([-\d.]+) ([-\d.]+) ([-\d.]+)"', snake_svg)
    x, y, w, h = map(float, m.groups())
    pad = 28
    nx, ny, nw, nh = x - pad, y - pad + 8, w + 2 * pad, h + 2 * pad - 8
    frame = card_defs(nw, nh) + card_frame(nx + 2, ny + 2, nw - 4, nh - 4)
    out = re.sub(r'viewBox="[^"]+"', f'viewBox="{nx:g} {ny:g} {nw:g} {nh:g}"', snake_svg, count=1)
    out = re.sub(r'width="[\d.]+"', f'width="{nw:g}"', out, count=1)
    out = re.sub(r'height="[\d.]+"', f'height="{nh:g}"', out, count=1)
    # background goes right after </style> so it is painted first, under the grid
    return out.replace("</style>", "</style>" + frame, 1)


def main():
    user = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "dist"
    os.makedirs(out, exist_ok=True)
    total, weeks = fetch_days(user, os.environ["GITHUB_TOKEN"])
    with open(os.path.join(out, "activity.svg"), "w", encoding="utf-8") as f:
        f.write(build_activity(user, total, weeks))
    snake_path = os.path.join(out, "github-snake-dark.svg")
    if os.path.exists(snake_path):
        with open(snake_path, encoding="utf-8") as f:
            card = build_snake_card(f.read())
        with open(os.path.join(out, "snake-card.svg"), "w", encoding="utf-8") as f:
            f.write(card)
    print("cards written to", out)


if __name__ == "__main__":
    main()
