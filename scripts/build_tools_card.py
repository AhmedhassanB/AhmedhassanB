"""Build assets/tools.svg: the Languages & Tools icons on a dark card that
matches the header banner.

GitHub shows README SVGs as plain images, and those cannot load outside
files, so each icon is downloaded once and embedded as a data URI.

Usage: python scripts/build_tools_card.py [out_file]
Edit TOOLS to add or remove an icon, then run it again.
"""

import base64
import sys
import urllib.request
from xml.sax.saxutils import escape

DEVICON = "https://raw.githubusercontent.com/devicons/devicon/master/icons"
TOOLS = [
    ("Python", f"{DEVICON}/python/python-original.svg"),
    ("R", f"{DEVICON}/r/r-original.svg"),
    ("Power BI", "https://upload.wikimedia.org/wikipedia/commons/c/cf/New_Power_BI_Logo.svg"),
    ("Excel", "https://upload.wikimedia.org/wikipedia/commons/7/73/Microsoft_Excel_2013-2019_logo.svg"),
    ("SQL Server", "https://www.svgrepo.com/show/303229/microsoft-sql-server-logo.svg"),
    ("MySQL", f"{DEVICON}/mysql/mysql-original-wordmark.svg"),
    ("MongoDB", f"{DEVICON}/mongodb/mongodb-original-wordmark.svg"),
    ("C++", f"{DEVICON}/cplusplus/cplusplus-original.svg"),
    ("Java", f"{DEVICON}/java/java-original.svg"),
    ("JavaScript", f"{DEVICON}/javascript/javascript-original.svg"),
    ("TypeScript", f"{DEVICON}/typescript/typescript-original.svg"),
    ("Node.js", f"{DEVICON}/nodejs/nodejs-original-wordmark.svg"),
    ("React", f"{DEVICON}/react/react-original-wordmark.svg"),
    ("Git", "https://www.vectorlogo.zone/logos/git-scm/git-scm-icon.svg"),
]

FONT = "'Segoe UI', 'Trebuchet MS', Ubuntu, 'Helvetica Neue', Arial, sans-serif"


def data_uri(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
    if b"<svg" not in body[:4096]:
        raise SystemExit(f"not an SVG: {url}")
    return "data:image/svg+xml;base64," + base64.b64encode(body).decode()


def build():
    tile, gap, icon = 56, 12, 38
    n = len(TOOLS)
    row_w = n * tile + (n - 1) * gap
    W, H = 1000, 176
    x0 = (W - row_w) / 2
    ty = 44
    tiles = []
    for i, (name, url) in enumerate(TOOLS):
        x = x0 + i * (tile + gap)
        pad = (tile - icon) / 2
        tiles.append(
            f'<g><title>{escape(name)}</title>'
            f'<rect x="{x:.1f}" y="{ty}" width="{tile}" height="{tile}" rx="12" fill="#e8ebf2" '
            f'stroke="#22d3ee" stroke-opacity="0.35"/>'
            f'<image x="{x + pad:.1f}" y="{ty + pad}" width="{icon}" height="{icon}" href="{data_uri(url)}"/>'
            f'<text x="{x + tile / 2:.1f}" y="{ty + tile + 22}" text-anchor="middle" font-size="11" '
            f'fill="#94a3b8">{escape(name)}</text></g>')
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Languages and tools: {escape(', '.join(t[0] for t in TOOLS))}" font-family="{FONT}">
  <defs>
    <radialGradient id="bg" cx="50%" cy="45%" r="75%"><stop offset="0%" stop-color="#1b1546"/><stop offset="60%" stop-color="#0e0b26"/><stop offset="100%" stop-color="#07060f"/></radialGradient>
    <linearGradient id="bd" x1="0%" x2="100%"><stop offset="0%" stop-color="#22d3ee"/><stop offset="50%" stop-color="#8b5cf6"/><stop offset="100%" stop-color="#22d3ee"/></linearGradient>
    <filter id="glow" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <pattern id="grid" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#fff" stroke-opacity="0.035"/></pattern>
  </defs>
  <rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="20" fill="url(#bg)"/>
  <rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="20" fill="url(#grid)"/>
  <rect x="18" y="18" width="{W - 36}" height="{H - 36}" rx="14" fill="none" stroke="url(#bd)" stroke-width="2" stroke-opacity="0.85" filter="url(#glow)"/>
  {''.join(tiles)}
</svg>
"""


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/tools.svg"
    with open(out, "w", encoding="utf-8") as f:
        f.write(build())
    print("wrote", out)
