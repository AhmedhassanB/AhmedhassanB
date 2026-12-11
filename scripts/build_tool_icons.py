"""Build one icon file per tool in assets/icons/, each a dark tile that
matches the header banner, and print the README lines that show them.

GitHub shows README SVGs as plain images, and those cannot load outside
files, so each logo is downloaded once and embedded as a data URI.

Usage: python scripts/build_tool_icons.py
Edit TOOLS to add or remove a tool, run it again, and paste the printed
lines into the Languages & Tools section of README.md.
"""

import base64
import os
import re
import urllib.request
from xml.sax.saxutils import escape

DEVICON = "https://raw.githubusercontent.com/devicons/devicon/master/icons"
# (name, logo url, link)
TOOLS = [
    ("Python", f"{DEVICON}/python/python-original.svg", "https://www.python.org"),
    ("R", f"{DEVICON}/r/r-original.svg", "https://www.r-project.org/"),
    ("Power BI", "https://upload.wikimedia.org/wikipedia/commons/c/cf/New_Power_BI_Logo.svg", "https://powerbi.microsoft.com/"),
    ("Excel", "https://upload.wikimedia.org/wikipedia/commons/7/73/Microsoft_Excel_2013-2019_logo.svg", "https://www.microsoft.com/en-us/microsoft-365/excel"),
    ("SQL Server", "https://www.svgrepo.com/show/303229/microsoft-sql-server-logo.svg", "https://www.microsoft.com/en-us/sql-server"),
    ("MySQL", f"{DEVICON}/mysql/mysql-original-wordmark.svg", "https://www.mysql.com/"),
    ("MongoDB", f"{DEVICON}/mongodb/mongodb-original-wordmark.svg", "https://www.mongodb.com/"),
    ("C++", f"{DEVICON}/cplusplus/cplusplus-original.svg", "https://isocpp.org/"),
    ("Java", f"{DEVICON}/java/java-original.svg", "https://www.java.com"),
    ("JavaScript", f"{DEVICON}/javascript/javascript-original.svg", "https://developer.mozilla.org/en-US/docs/Web/JavaScript"),
    ("TypeScript", f"{DEVICON}/typescript/typescript-original.svg", "https://www.typescriptlang.org/"),
    ("Node.js", f"{DEVICON}/nodejs/nodejs-original-wordmark.svg", "https://nodejs.org"),
    ("React", f"{DEVICON}/react/react-original-wordmark.svg", "https://react.dev/"),
    ("Git", "https://www.vectorlogo.zone/logos/git-scm/git-scm-icon.svg", "https://git-scm.com/"),
    ("AWS", "https://upload.wikimedia.org/wikipedia/commons/9/93/Amazon_Web_Services_Logo.svg", "https://aws.amazon.com/"),
]


def data_uri(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = r.read()
    if b"<svg" not in body[:4096]:
        raise SystemExit(f"not an SVG: {url}")
    return "data:image/svg+xml;base64," + base64.b64encode(body).decode()


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower().replace("++", "pp")).strip("-")


def icon_svg(name, logo):
    # dark outer tile like the banner, light inner tile so dark logos stay readable
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" role="img" aria-label="{escape(name)}">
  <title>{escape(name)}</title>
  <defs>
    <radialGradient id="bg" cx="50%" cy="40%" r="75%"><stop offset="0%" stop-color="#1b1546"/><stop offset="100%" stop-color="#07060f"/></radialGradient>
    <linearGradient id="bd" x1="0%" y1="0%" x2="100%" y2="100%"><stop offset="0%" stop-color="#22d3ee"/><stop offset="100%" stop-color="#8b5cf6"/></linearGradient>
  </defs>
  <rect x="1" y="1" width="62" height="62" rx="14" fill="url(#bg)" stroke="url(#bd)" stroke-width="2"/>
  <rect x="9" y="9" width="46" height="46" rx="10" fill="#e8ebf2"/>
  <image x="14" y="14" width="36" height="36" href="{data_uri(logo)}"/>
</svg>
"""


def main():
    out = "assets/icons"
    os.makedirs(out, exist_ok=True)
    lines = []
    for name, logo, link in TOOLS:
        path = f"{out}/{slug(name)}.svg"
        with open(path, "w", encoding="utf-8") as f:
            f.write(icon_svg(name, logo))
        lines.append(f'  <a href="{link}" target="_blank"><img src="./{path}" alt="{escape(name)}" '
                     f'title="{escape(name)}" width="56" height="56"/></a>')
    print("\n".join(lines))


if __name__ == "__main__":
    main()
