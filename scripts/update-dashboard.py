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
FEATURED_REPOSITORIES = {"Vevivo-Studio", "vevivo-studio-agents", "FinanceFlow", "poop"}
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
        "background": "#170F25", "background_end": "#201230", "panel": "#2A1D3D",
        "border": "#49345D", "border_hi": "#755396", "ink": "#FCF5FF", "muted": "#D3C1E6",
        "accent": "#E3C4FF", "track": "#412B56", "glow": "#7444B2",
        "colors": ("#E1B5FF", "#BBABFF", "#F2BDE6", "#C3A0F1", "#CDA4E5"),
        "heat": ("#35264A", "#51366F", "#764EAC", "#AD83E1", "#E3BEFF"),
    },
    "light": {
        "background": "#FCF8FF", "background_end": "#F2E9FC", "panel": "#FAF3FF",
        "border": "#D5BFEA", "border_hi": "#AF85CF", "ink": "#281537", "muted": "#624879",
        "accent": "#673498", "track": "#ECDDF7", "glow": "#C49DE6",
        "colors": ("#763AAE", "#5D4BA9", "#8E3E82", "#754E9E", "#72458D"),
        "heat": ("#E4D5F1", "#CAB0E7", "#AB81D4", "#8557B5", "#66369A"),
    },
}
ICONS = {
    "focus": "M11 2a9 9 0 1 0 9 9M11 6a5 5 0 1 0 5 5M11 11l8-8m-1 0h2v2",
    "stack": "M11 2 2 7l9 5 9-5-9-5zM2 12l9 5 9-5M2 17l9 5 9-5",
    "stats": "M2 20h19M5 16v-4m6 4V8m6 8V3",
    "languages": "M7 5 2 11l5 6m8-12 5 6-5 6M13 3l-4 16",
    "activity": "M2 3h18v18H2zM2 8h18M7 1v4m8-4v4M6 12h2m3 0h2m3 0h1M6 16h2m3 0h2",
}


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


def panel(theme, kind, title, body, height, description="", context=""):
    panel_end = height - 2
    canvas_height = height + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{canvas_height}" viewBox="0 0 {WIDTH} {canvas_height}" role="img" aria-labelledby="title desc">
  <title id="title">{escape(title)}</title>
  <desc id="desc">{escape(description or title)}</desc>
  <defs>
    <linearGradient id="panel" x2="100%" y2="100%">
      <stop stop-color="{theme["background"]}"/><stop offset="1" stop-color="{theme["background_end"]}"/>
    </linearGradient>
    <linearGradient id="edge" x2="100%" y2="100%">
      <stop stop-color="{theme["border_hi"]}"/><stop offset="1" stop-color="{theme["border"]}"/>
    </linearGradient>
    <radialGradient id="halo" cx="95%" cy="0%" r="70%" gradientTransform="translate(0 .20) scale(1 .80)">
      <stop stop-color="{theme["glow"]}" stop-opacity=".16"/>
      <stop offset="1" stop-color="{theme["glow"]}" stop-opacity="0"/>
    </radialGradient>
    <clipPath id="panel-clip"><rect x="1" y="1" width="{WIDTH - 2}" height="{panel_end}" rx="23"/></clipPath>
  </defs>
  {rect(1, 1, WIDTH - 2, panel_end, "url(#panel)", 23, ' stroke="url(#edge)" stroke-width="1.5"')}
  <g clip-path="url(#panel-clip)">
    {rect(1, 1, WIDTH - 2, panel_end, "url(#halo)")}
    <path d="M642 1v76M674 1v76M706 1v76M738 1v76M770 1v76M802 1v76M620 23h199M620 55h199"
          fill="none" stroke="{theme["border_hi"]}" stroke-opacity=".13"/>
  </g>
  <g font-family="DejaVu Sans, Arial, sans-serif">
    {rect(24, 22, 42, 42, theme["panel"], 13, f' stroke="{theme["border_hi"]}"')}
    <g transform="translate(34 32)" fill="none" stroke="{theme["accent"]}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">
      <path d="{ICONS[kind]}"/>
    </g>
    {label(81, 54, title, theme["ink"], 35, 700)}
    {label(795, 53, context, theme["muted"], 24, 400, "end") if context else ""}
    <path d="M24 78H796" stroke="{theme["border"]}"/>
    {chr(10).join(body)}
  </g>
</svg>
'''


def focus_card(theme):
    rows = (
        ("Vevivo Studio Agents", "Testing intake and Telegram handoffs"),
        ("Vevivo AI", "Building a multimodal Telegram assistant"),
        ("vevivo messenger", "Refining everyday messaging on mobile"),
    )
    body = []
    for index, (name, current) in enumerate(rows):
        y = 94 + index * 93
        color = theme["colors"][index % len(theme["colors"])]
        signal = ((648, 0), (669, 0), (677, -12), (689, 12), (701, -12), (710, 0), (770, 0))
        points = " ".join(f"{x},{y + 42 + offset}" for x, offset in signal)
        body.extend([
            rect(24, y, 772, 81, theme["panel"], 15, f' stroke="{theme["border"]}"'),
            rect(43, y + 20, 43, 43, theme["track"], 12),
            f'<circle class="focus" cx="64.5" cy="{y + 41.5}" r="5.5" fill="{color}"/>',
            label(104, y + 33, name, theme["ink"], 30, 700),
            label(104, y + 63, current, theme["muted"], 26),
            f'<polyline class="focus-signal" points="{points}" fill="none" '
            f'stroke="{color}" stroke-opacity=".35" stroke-width="2" stroke-linejoin="round"/>',
        ])
    return panel(theme, "focus", "Current focus", body, 378,
                 "Vevivo Studio Agents, Vevivo AI, and vevivo messenger.")


def stack_card(theme):
    tools = ("JavaScript", "Node.js", "Python", "Cloudflare Workers", "Workers KV", "Telegram Bot API", "Groq", "Gemini · OpenRouter")
    body = []
    for index, name in enumerate(tools):
        x = 24 + (index % 2) * 392
        y = 94 + (index // 2) * 62
        color = theme["colors"][index % len(theme["colors"])]
        body.extend([
            '<g class="chip">',
            rect(x, y, 380, 51, theme["panel"], 12, f' stroke="{theme["border"]}"'),
            f'<path d="M{x+16} {y+26}l6 -6 6 6 -6 6z" fill="{color}"/>',
            label(x + 43, y + 35, name, theme["ink"], 28, 700),
            '</g>',
        ])
    return panel(theme, "stack", "Tech stack", body, 346, ", ".join(tools))


def stats_card(theme, profile, repos, calendar, updated):
    figures = (
        ("Repositories", profile["public_repos"]),
        ("Stars earned", sum(repo["stargazers_count"] for repo in repos)),
        ("Followers", profile["followers"]),
        ("Contributions", sum(calendar.values())),
    )
    body = []
    for index, (name, value) in enumerate(figures):
        x = 24 + (index % 2) * 392
        y = 94 + (index // 2) * 81
        color = theme["colors"][index]
        body.extend([
            '<g class="metric">',
            rect(x, y, 380, 70, theme["panel"], 13, f' stroke="{theme["border"]}"'),
            rect(x + 13, y + 18, 3, 34, color, 1.5),
            label(x + 27, y + 45, name, theme["ink"], 27, 700),
            '<g class="metric-value">',
            label(x + 360, y + 49, f"{value:,}", color, 39, 700, "end"),
            '</g></g>',
        ])
    body.append(label(24, 275, f"Updated {updated:%Y-%m-%d}", theme["muted"], 24))
    return panel(theme, "stats", "GitHub stats", body, 291, "; ".join(
        [f"{name}: {value}" for name, value in figures] +
        ["Stars are counted on non-fork repositories. Contributions cover the public profile's past year."]
    ), context="Public data")


def languages_card(theme, languages):
    if not languages:
        body = [label(24, 119, "No featured source data yet.", theme["muted"], 27)]
        return panel(theme, "languages", "Featured languages", body, 139)

    labels = languages.most_common(4)
    total = languages.total()
    remainder = total - sum(count for _, count in labels)
    if remainder:
        labels.append(("Other", remainder))

    body = [label(24, 113, "Source volume in featured projects", theme["muted"], 26)]
    for index, (name, count) in enumerate(labels):
        x = 24 + (index % 2) * 392
        y = 130 + (index // 2) * 77
        color = theme["colors"][index % len(theme["colors"])]
        body.extend([
            rect(x, y, 380, 66, theme["panel"], 13, f' stroke="{theme["border"]}"'),
            label(x + 15, y + 31, name, theme["ink"], 27, 700),
            label(x + 365, y + 31, f"{count / total:.1%}", color, 26, 700, "end"),
            rect(x + 15, y + 44, 350, 9, theme["track"], 4.5),
            rect(x + 15, y + 44, 350 * count / total, 9, color, 4.5, ' class="language-fill"'),
        ])
    height = 214 + 77 * ((len(labels) - 1) // 2)
    description = ", ".join(f"{name}: {count / total:.1%}" for name, count in labels)
    return panel(theme, "languages", "Featured languages", body, height, description)


def activity_card(theme, calendar, updated):
    end = min(max(calendar), updated)
    start = end - timedelta(days=end.weekday() + 25 * 7)
    dates = [start + timedelta(days=offset) for offset in range(26 * 7)]
    counts = [calendar[day] for day in dates if day <= end]
    longest = max((len(list(days)) for active, days in groupby(counts, key=bool) if active), default=0)
    active_days = sum(bool(count) for count in counts)
    positive = sorted(count for count in counts if count)
    intensity = {}
    for index, count in enumerate(positive):
        intensity.setdefault(count, min(4, 1 + 4 * index // len(positive)))
    if positive:
        intensity[positive[-1]] = 4

    body = []
    for column in range(0, 26, 4):
        week = dates[column * 7]
        # The trailing column can be a partial week.
        if week <= end:
            body.append(label(25 + column * 29.7, 109, week.strftime("%b %d"), theme["muted"], 20))

    for index, day in enumerate(dates):
        column, row = divmod(index, 7)
        count = calendar.get(day, 0) if day <= end else 0
        color = theme["heat"][intensity.get(count, 0)]
        motion = f' class="activity-cell" data-column="{column}"' if count else ""
        opacity = ' opacity=".40"' if day > end else ""
        body.append(rect(25 + column * 29.7, 121 + row * 23, 24, 18, color, 4, motion + opacity))

    body.extend([
        label(24, 321, f"{active_days} active days", theme["ink"], 28, 700),
        f'<path d="M280 302v23" stroke="{theme["border_hi"]}"/>',
        label(303, 321, f"Best streak: {longest} days", theme["ink"], 27, 700),
        label(671, 320, "Less", theme["muted"], 20),
        label(785, 320, "More", theme["muted"], 20, 400, "end"),
    ])
    for index, color in enumerate(theme["heat"]):
        body.append(rect(671 + 24 * index, 289, 18, 13, color, 3))

    return panel(theme, "activity", "Contribution activity", body, 341,
                 f"Twenty-six weeks ending {end:%Y-%m-%d}. {active_days} active days and a best streak of {longest} days.",
                 context="26 weeks")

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
