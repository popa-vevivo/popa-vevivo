"""Render the portfolio dashboard from the public GitHub profile and repositories."""

import argparse
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
from itertools import groupby
import json
import os
from pathlib import Path, PurePosixPath
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from dashboard_animation import animated_gif

API = "https://api.github.com"
WIDTH = 820
FEATURED_REPOSITORIES = {"Vevivo-Studio", "vevivo-studio-agents", "FinanceFlow"}
SOURCE_TYPES = {
    ".mjs": "JavaScript",
    ".js": "JavaScript",
    ".py": "Python",
    ".html": "HTML",
    ".css": "CSS",
}
EXCLUDED_DIRECTORIES = {"build", "dist", "node_modules", "vendor", "__pycache__"}
THEMES = {
    "dark": {
        "background": "#1B132B", "panel": "#26183E", "border": "#684B96",
        "ink": "#FAF4FF", "muted": "#D6C2EF", "accent": "#C9A5FF", "track": "#33234E",
        "colors": ("#C9A5FF", "#A585F4", "#DDBFFF", "#9168DE", "#C0AFE4"),
        "heat": ("#302145", "#543C7D", "#7653BC", "#A47CEB", "#D8B9FF"),
    },
    "light": {
        "background": "#F9F3FF", "panel": "#F0E7FC", "border": "#A98BD0",
        "ink": "#281440", "muted": "#594177", "accent": "#7044A7", "track": "#E5D8F4",
        "colors": ("#6842A0", "#8652BD", "#A570D5", "#775DB6", "#BF9BE5"),
        "heat": ("#E8DDF6", "#CEB8EC", "#AE86DB", "#8859C4", "#633699"),
    },
}

MOTION = """
  @media (prefers-reduced-motion: no-preference) {
    .focus { animation: pulse 3s ease-in-out infinite; }
    .chip { animation: fade-in .65s ease both; animation-delay: var(--delay, 0s); }
    .metric { animation: lift .85s ease both; animation-delay: var(--delay, 0s); }
    .bar { transform-box: fill-box; transform-origin: left center; animation: expand 1.05s ease-out both; }
    .ping { animation: pulse 4.5s ease-in-out infinite; animation-delay: var(--delay, 0s); }
  }
  @keyframes fade-in { from { opacity: .45; } to { opacity: 1; } }
  @keyframes lift { from { opacity: .7; transform: translateY(6px); } to { opacity: 1; transform: translateY(0); } }
  @keyframes expand { from { transform: scaleX(.1); } to { transform: scaleX(1); } }
  @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: .57; } }
"""


class ContributionCalendar(HTMLParser):
    """Read dates and counts from the public contribution grid's accessible labels."""

    def __init__(self):
        super().__init__()
        self.dates = {}
        self.labels = {}
        self.current_label = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "td" and attributes.get("data-date") and attributes.get("id"):
            self.dates[attributes["id"]] = date.fromisoformat(attributes["data-date"])
        elif tag == "tool-tip" and attributes.get("for", "").startswith("contribution-day-component-"):
            self.current_label = attributes["for"]
            self.labels[self.current_label] = []

    def handle_data(self, data):
        if self.current_label is not None:
            self.labels[self.current_label].append(data)

    def handle_endtag(self, tag):
        if tag == "tool-tip":
            self.current_label = None

    def daily_counts(self):
        counts = {}
        for cell, day in self.dates.items():
            label = "".join(self.labels.get(cell, ())).strip()
            match = re.match(r"^(No|[\d,]+) contributions? on\b", label)
            if match:
                value = match[1]
                counts[day] = 0 if value == "No" else int(value.replace(",", ""))
        if len(counts) < 350 or len(counts) != len(self.dates):
            raise ValueError("The public contribution calendar was incomplete")
        return counts


def request(url, token=None):
    headers = {
        "User-Agent": "Vevivo-GitHub-Portfolio/1.0",
        "Accept-Language": "en",
        "Cache-Control": "no-cache",
    }
    if url.startswith(API + "/"):
        headers["Accept"] = "application/vnd.github+json"
        if token:
            headers["Authorization"] = f"Bearer {token}"
    try:
        with urlopen(Request(url, headers=headers), timeout=20) as response:
            return response.read().decode("utf-8")
    except HTTPError as error:
        if "Authorization" not in headers or error.code not in (401, 403, 404):
            raise
        return request(url)


def fetch_profile(login):
    token = os.environ.get("DASHBOARD_TOKEN")
    profile = json.loads(request(f"{API}/users/{login}", token))
    repos = []
    page = 1
    while True:
        batch = json.loads(request(f"{API}/users/{login}/repos?type=owner&per_page=100&page={page}", token))
        repos.extend(repo for repo in batch if not repo["private"] and not repo["fork"])
        if len(batch) < 100:
            break
        page += 1

    def fetch_source_languages(repo):
        tree_url = f"{API}/repos/{repo['full_name']}/git/trees/{repo['default_branch']}?recursive=1"
        listing = json.loads(request(tree_url, token))
        if listing.get("truncated"):
            raise ValueError(f"GitHub returned an incomplete source tree for {repo['name']}")
        sizes = Counter()
        for item in listing["tree"]:
            path = PurePosixPath(item["path"])
            if item["type"] != "blob" or EXCLUDED_DIRECTORIES.intersection(path.parts):
                continue
            language = SOURCE_TYPES.get(path.suffix.lower())
            if language:
                sizes[language] += item["size"]
        return sizes

    featured = [repo for repo in repos if repo["name"] in FEATURED_REPOSITORIES]
    languages = Counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        calendar = pool.submit(request, f"https://github.com/users/{login}/contributions")
        for repo_languages in pool.map(fetch_source_languages, featured):
            languages.update(repo_languages)
    parser = ContributionCalendar()
    parser.feed(calendar.result())
    return profile, repos, languages, parser.daily_counts()


def rect(x, y, width, height, fill, radius=0, extra=""):
    return f'<rect x="{x:g}" y="{y:g}" width="{width:g}" height="{height:g}" rx="{radius:g}" fill="{fill}"{extra}/>'


def label(x, y, value, color, size, weight=400, anchor="start"):
    return (f'<text x="{x:g}" y="{y:g}" fill="{color}" font-size="{size:g}" '
            f'font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def panel(theme, title, body, height, description=""):
    outline = f' stroke="{theme["border"]}" stroke-width="1.5"'
    canvas_height = height + 12
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{canvas_height}" viewBox="0 0 {WIDTH} {canvas_height}" role="img" aria-labelledby="title desc">
  <title id="title">{escape(title)}</title>
  <desc id="desc">{escape(description or title)}</desc>
  <style>{MOTION}</style>
  {rect(1, 1, WIDTH - 2, height - 2, theme["background"], 20, outline)}
  <g font-family="Arial, sans-serif">
    {label(26, 40, title, theme["ink"], 34, 700)}
    {chr(10).join(body)}
  </g>
</svg>
'''


def focus_card(theme):
    rows = (
        ("Vevivo Studio Agents", "Testing intake and Telegram handoffs"),
        ("vevivo messenger", "Refining everyday messaging on mobile"),
    )
    body = []
    for index, (name, current) in enumerate(rows):
        y = 62 + index * 75
        motion = ' class="focus"' if index == 0 else ""
        body.append(f'<circle cx="36" cy="{y+18}" r="6" fill="{theme["accent"]}"{motion}/>')
        body.append(label(55, y + 27, name, theme["ink"], 31, 700))
        body.append(label(55, y + 56, current, theme["muted"], 26))
    return panel(theme, "Current focus", body, 205,
                 "Vevivo Studio Agents and mobile messaging for vevivo messenger.")


def stack_card(theme):
    tools = ("JavaScript", "Node.js", "Python", "Cloudflare Workers", "SQLite", "Telegram Bot API")
    body = []
    for i, name in enumerate(tools):
        x = 26 + (i % 2) * 390
        y = 61 + (i // 2) * 59
        body.extend([
            f'<g class="chip" style="--delay:{i * .075:.3f}s">',
            rect(x, y, 378, 50, theme["panel"], 12, f' stroke="{theme["border"]}"'),
            rect(x + 12, y + 20, 10, 10, theme["accent"], 2),
            label(x + 34, y + 35, name, theme["ink"], 29, 700),
            '</g>',
        ])
    return panel(theme, "Tech stack", body, 244, ", ".join(tools))


def stats_card(theme, profile, repos, calendar, updated):
    figures = (
        ("Repositories", profile["public_repos"]),
        ("Stars earned", sum(repo["stargazers_count"] for repo in repos)),
        ("Followers", profile["followers"]),
        ("Contributions", sum(calendar.values())),
    )
    body = []
    for i, (name, value) in enumerate(figures):
        x = 26 + i * 195
        body.append(f'<g class="metric" style="--delay:{i * .12:.2f}s">')
        body.append(rect(x, 60, 184, 99, theme["panel"], 12))
        body.append(label(x + 92, 110, f"{value:,}", theme["accent"], 48, 700, "middle"))
        body.append(label(x + 92, 143, name, theme["ink"], 23, 700, "middle"))
        body.append("</g>")
    body.append(label(26, 190, f"Public GitHub data · Updated {updated:%Y-%m-%d}", theme["muted"], 23))
    return panel(theme, "GitHub stats", body, 208, "; ".join(
        [f"{name}: {value}" for name, value in figures] +
        ["Stars are counted on non-fork repositories. Contributions cover the public profile's past year."]
    ))


def languages_card(theme, languages):
    if not languages:
        body = [label(26, 87, "No featured source data yet.", theme["muted"], 28)]
        return panel(theme, "Featured project languages", body, 110)

    labels = languages.most_common(4)
    total = languages.total()
    remainder = total - sum(count for _, count in labels)
    if remainder:
        labels.append(("Other", remainder))

    track_width = 768
    body = [label(26, 72, "Source bytes in the three featured repositories", theme["muted"], 25),
            '<clipPath id="track"><rect x="26" y="90" width="768" height="24" rx="12"/></clipPath>',
            rect(26, 90, track_width, 24, theme["track"], 12),
            '<g clip-path="url(#track)"><g class="bar">']
    left = 26.0
    for i, (_, count) in enumerate(labels):
        width = track_width * count / total
        body.append(rect(left, 90, width, 24, theme["colors"][i]))
        left += width
    body.append("</g></g>")
    for i, (name, count) in enumerate(labels):
        x = 26 + (i % 2) * 384
        y = 149 + (i // 2) * 38
        body.append(rect(x, y - 18, 20, 20, theme["colors"][i], 5))
        body.append(label(x + 30, y, f"{name}  {count / total:.1%}", theme["ink"], 27, 700))
    height = 174 + 38 * ((len(labels) - 1) // 2)
    description = ", ".join(f"{name}: {count / total:.1%}" for name, count in labels)
    return panel(theme, "Featured project languages", body, height, description)


def activity_card(theme, calendar, updated):
    end = min(max(calendar), updated)
    start = end - timedelta(days=end.weekday() + 25 * 7)
    dates = [start + timedelta(days=offset) for offset in range(26 * 7)]
    counts = [calendar[day] for day in dates if day <= end]
    longest = max((len(list(days)) for active, days in groupby(counts, key=bool) if active), default=0)
    active_days = sum(bool(count) for count in counts)
    positive = sorted(count for count in counts if count)
    intensity = {}
    for i, count in enumerate(positive):
        intensity.setdefault(count, min(4, 1 + 4 * i // len(positive)))
    if positive:
        intensity[positive[-1]] = 4

    body = [label(795, 39, "26 weeks", theme["muted"], 25, anchor="end")]
    for i, day in enumerate(dates):
        column, row = divmod(i, 7)
        count = calendar.get(day, 0) if day <= end else 0
        color = theme["heat"][intensity.get(count, 0)]
        motion = f' class="ping" style="--delay:{i % 5 * .35:.2f}s"' if count and i % 2 == 0 else ""
        opacity = ' opacity=".36"' if day > end else ""
        body.append(rect(26 + column * 30, 57 + row * 24, 24, 18, color, 4, motion + opacity))
    body.append(label(26, 252, f"{active_days} active days · Best streak: {longest} days", theme["ink"], 30, 700))
    return panel(theme, "Contribution activity", body, 274,
                 f"Twenty-six weeks ending {end:%Y-%m-%d}. {active_days} active days and a best streak of {longest} days.")


DASHBOARD_IMAGES = (
    ("focus", "Current focus: studio agents and vevivo messenger"),
    ("stack", "Tech stack: JavaScript, Node.js, Python, Cloudflare Workers, SQLite, and Telegram Bot API"),
    ("stats", "Public GitHub statistics for repositories, stars, followers, and contributions"),
    ("languages", "Languages by source volume in the three featured repositories"),
    ("activity", "GitHub contribution activity across the last 26 weeks"),
)
ASSET_START = "<!-- dashboard-assets:start -->"
ASSET_END = "<!-- dashboard-assets:end -->"


def update_profile_markup(readme, owner, assets, updated):
    profile = readme.read_text(encoding="utf-8")
    front, separator, rest = profile.partition(ASSET_START)
    old_block, end, back = rest.partition(ASSET_END)
    if not separator or not end:
        raise ValueError("README dashboard markers are missing")

    def asset_url(name):
        version = sha256(assets[name]).hexdigest()[:12]
        return (f"https://raw.githubusercontent.com/{owner}/{owner}/main/"
                f"assets/portfolio/dashboard/{name}?v={version}")

    pictures = []
    for name, alternative in DASHBOARD_IMAGES:
        pictures.append(f"""<picture>
  <source media="(prefers-color-scheme: light) and (prefers-reduced-motion: reduce)" srcset="{asset_url(f'{name}-light.svg')}">
  <source media="(prefers-reduced-motion: reduce)" srcset="{asset_url(f'{name}-dark.svg')}">
  <source media="(prefers-color-scheme: light)" srcset="{asset_url(f'{name}-light.gif')}">
  <img src="{asset_url(f'{name}-dark.gif')}" width="820" alt="{escape(alternative)}">
</picture>""")

    artwork = "\n\n".join(pictures)
    old_artwork = re.sub(r"(?m)^Data snapshot .+\n?", "", old_block).strip()
    if old_artwork == artwork:
        return
    snapshot = f"Data snapshot {updated:%Y-%m-%d %H:%M} UZT."
    readme.write_text(
        f"{front}{ASSET_START}\n\n{artwork}\n\n{snapshot}\n\n{ASSET_END}{back}",
        encoding="utf-8",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--login", required=True, help="Public GitHub username")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", args.login):
        parser.error("invalid GitHub username")

    checked_at = datetime.now(ZoneInfo("Asia/Tashkent"))
    updated = checked_at.date()
    profile, repos, languages, calendar = fetch_profile(args.login)
    root = Path(__file__).resolve().parent.parent
    destination = root / "assets" / "portfolio" / "dashboard"
    cards = {}
    for name, theme in THEMES.items():
        cards.update({
            f"focus-{name}.svg": focus_card(theme),
            f"stack-{name}.svg": stack_card(theme),
            f"stats-{name}.svg": stats_card(theme, profile, repos, calendar, updated),
            f"languages-{name}.svg": languages_card(theme, languages),
            f"activity-{name}.svg": activity_card(theme, calendar, updated),
        })
    assets = {}
    for filename, svg in cards.items():
        stem = Path(filename).stem
        card, theme = stem.rsplit("-", 1)
        assets[filename] = svg.encode("utf-8")
        assets[f"{stem}.gif"] = animated_gif(svg, card, THEMES[theme]["accent"])

    destination.mkdir(parents=True, exist_ok=True)
    for name, image in assets.items():
        (destination / name).write_bytes(image)
    update_profile_markup(root / "README.md", args.login, assets, checked_at)
    print(
        f"Rendered {len(assets)} dashboard assets from {len(repos)} public "
        f"non-fork repositories and {len(calendar)} calendar days"
    )


if __name__ == "__main__":
    main()
