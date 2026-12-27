#!/usr/bin/env python3
"""Draw the profile cards and activity graph as SVG files in assets/.

Run daily by .github/workflows/profile.yml. Standard library only.
If GitHub's API fails, the script exits without writing, so the old images stay.
"""
import datetime as dt
import json
import os
import pathlib
import textwrap
import urllib.request
from xml.sax.saxutils import escape

USER = "PBhadoo"
OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"
BG, BORDER, TITLE, TEXT, MUTED, GOLD = "#0d1117", "#30363d", "#00d9ff", "#c9d1d9", "#8b949e", "#ffd700"
FONT = "font-family=\"'Segoe UI', Ubuntu, Helvetica, Arial, sans-serif\""
LANG_COLORS = {"PHP": "#4F5D95", "Rust": "#dea584", "Kotlin": "#A97BFF", "HTML": "#e34c26",
               "JavaScript": "#f1e05a", "Python": "#3572A5", "Astro": "#ff5a03", "TypeScript": "#3178c6"}

# repo name -> short description shown on its card (edit this list to change the cards)
FEATURED = {
    "Rapidleech": "The most up to date Rapidleech fork",
    "QDM": "Open-source download manager for Windows, macOS and Linux",
    "WASSaver-Android": "Android app to view, save and manage WhatsApp statuses",
    "punjab.pages.dev": "20+ browser-based forensic, PDF and Punjabi language tools",
    "QDM-Android": "QDM download manager for Android",
    "indiareview.pages.dev": "Who governed, for how long, and what the record shows",
}


def api(path, body=None):
    headers = {"User-Agent": "profile-cards", "Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = "Bearer " + token
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request("https://api.github.com/" + path, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def svg(width, height, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}" role="img" aria-label="{escape(label)}">\n'
            f'<rect x="0.5" y="0.5" width="{width - 1}" height="{height - 1}" rx="10" fill="{BG}" stroke="{BORDER}"/>\n'
            f'{body}\n</svg>\n')


def card(name, desc, lang, stars, forks):
    lines = textwrap.wrap(desc, 50)[:2]
    body = [f'<text x="20" y="34" {FONT} font-size="17" font-weight="700" fill="{TITLE}">{escape(name)}</text>']
    for i, line in enumerate(lines):
        body.append(f'<text x="20" y="{60 + i * 18}" {FONT} font-size="13" fill="{TEXT}">{escape(line)}</text>')
    if lang:
        body.append(f'<circle cx="26" cy="108" r="6" fill="{LANG_COLORS.get(lang, MUTED)}"/>'
                    f'<text x="38" y="112" {FONT} font-size="12" fill="{MUTED}">{escape(lang)}</text>')
    body.append(f'<text x="200" y="112" {FONT} font-size="12" fill="{GOLD}">&#9733; {stars}</text>')
    body.append(f'<text x="270" y="112" {FONT} font-size="12" fill="{MUTED}">{forks} forks</text>')
    return svg(400, 130, f"{name}: {desc}", "\n".join(body))


def activity(days):
    """days: list of (date, count), oldest first."""
    w, h, left, right, top, bottom = 820, 260, 50, 20, 55, 35
    peak = max(max(c for _, c in days), 1)
    step = (w - left - right) / max(len(days) - 1, 1)
    pts = [(left + i * step, h - bottom - c / peak * (h - top - bottom)) for i, (_, c) in enumerate(days)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    body = [f'<text x="20" y="32" {FONT} font-size="16" font-weight="700" fill="{TITLE}">Contributions, last {len(days)} days</text>',
            f'<text x="{w - 20}" y="32" text-anchor="end" {FONT} font-size="13" fill="{MUTED}">{sum(c for _, c in days):,} total</text>']
    for frac in (0, 0.5, 1):
        y = h - bottom - frac * (h - top - bottom)
        body.append(f'<line x1="{left}" y1="{y:.1f}" x2="{w - right}" y2="{y:.1f}" stroke="{BORDER}" stroke-dasharray="3 4"/>'
                    f'<text x="{left - 8}" y="{y + 4:.1f}" text-anchor="end" {FONT} font-size="11" fill="{MUTED}">{round(peak * frac)}</text>')
    body.append(f'<polygon points="{left},{h - bottom} {line} {w - right},{h - bottom}" fill="{TITLE}" opacity="0.15"/>')
    body.append(f'<polyline points="{line}" fill="none" stroke="{TITLE}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, ((day, _), (x, y)) in enumerate(zip(days, pts)):
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{GOLD}"/>')
        if i % 5 == 0:
            body.append(f'<text x="{x:.1f}" y="{h - 12}" text-anchor="middle" {FONT} font-size="11" fill="{MUTED}">{day.strftime("%d %b")}</text>')
    return svg(w, h, f"Daily contributions, last {len(days)} days", "\n".join(body))


def fetch_days(count=31):
    query = ("query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{"
             "weeks{contributionDays{date contributionCount}}}}}}")
    res = api("graphql", {"query": query, "variables": {"u": USER}})
    weeks = res["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [(dt.date.fromisoformat(d["date"]), d["contributionCount"]) for w in weeks for d in w["contributionDays"]]
    return days[-count:]


def main():
    # fetch everything first, so a failure leaves all existing files untouched
    repos = {name: api(f"repos/{USER}/{name}") for name in FEATURED}
    days = fetch_days()
    OUT.mkdir(exist_ok=True)
    for name, desc in FEATURED.items():
        r = repos[name]
        (OUT / f"card-{name}.svg").write_text(card(name, desc, r["language"], r["stargazers_count"], r["forks_count"]))
    (OUT / "activity.svg").write_text(activity(days))


if __name__ == "__main__":
    main()
