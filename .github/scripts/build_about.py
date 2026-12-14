import json
import re
import urllib.request
from datetime import datetime, timezone, timedelta

USERNAME = "AniruddhaMJois"
STREAK_FILE = "streak.svg"
OUTPUT_FILE = "about_me.svg"
README_FILE = "README.md"
IST_TZ = timezone(timedelta(hours=5, minutes=30))


def fetch_json(url):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(req, timeout=15) as res:
        return json.loads(res.read().decode("utf-8"))


def get_github_profile_stats():
    repos = 0
    stars = 0
    try:
        user = fetch_json(f"https://api.github.com/users/{USERNAME}")
        repos = int(user.get("public_repos", 0))
    except Exception as e:
        print("User API warning:", e)

    try:
        page = 1
        while True:
            items = fetch_json(
                f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={page}"
            )
            if not items:
                break
            stars += sum(int(r.get("stargazers_count", 0)) for r in items)
            if len(items) < 100:
                break
            page += 1
    except Exception as e:
        print("Repos API warning:", e)

    return repos, stars


def get_streak_svg_stats():
    commits = "0"
    streak = "0"
    try:
        with open(STREAK_FILE, "r", encoding="utf-8") as f:
            svg = f.read()
        mc = re.search(
            r"<!-- Total Commits big number -->.*?<text[^>]*>\s*([\d,]+)\s*</text>",
            svg,
            re.DOTALL,
        )
        if mc:
            commits = mc.group(1).strip()
        ms = re.search(
            r"<!-- Current Streak big number -->.*?<text[^>]*>\s*([\d,]+)\s*</text>",
            svg,
            re.DOTALL,
        )
        if ms:
            streak = ms.group(1).strip()
    except Exception as e:
        print("streak.svg read warning:", e)
    return commits, streak


def xml_escape(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def render_svg(repos, stars, commits, streak):
    stats_line = (
        f"{repos} repos  &#183;  {stars} stars  &#183;  "
        f"{xml_escape(commits)} commits  &#183;  {xml_escape(streak)}d streak"
    )
    updated_ist = datetime.now(IST_TZ).strftime("%d %b %Y · %I:%M %p IST")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="800" height="330" viewBox="0 0 800 330" role="img" aria-label="About Aniruddha M Jois Terminal Card">
  <defs>
    <style>
      .mono {{
        font-family: "JetBrains Mono", "Fira Code", "SFMono-Regular", Consolas, "Liberation Mono", Menlo, monospace;
      }}
      .title {{
        font-size: 12.5px;
        fill: #787c99;
        font-weight: 500;
      }}
      .prompt {{
        font-size: 14px;
        fill: #7aa2f7;
        font-weight: 700;
      }}
      .cmd {{
        font-size: 14px;
        fill: #c0caf5;
        font-weight: 600;
      }}
      .name {{
        font-size: 16px;
        fill: #bb9af7;
        font-weight: 700;
      }}
      .edu {{
        font-size: 13px;
        fill: #a9b1d6;
      }}
      .key {{
        font-size: 13.5px;
        fill: #7dcfff;
        font-weight: 600;
      }}
      .colon {{
        font-size: 13.5px;
        fill: #565f89;
      }}
      .val {{
        font-size: 13.5px;
        fill: #c0caf5;
      }}
      .stat {{
        font-size: 13.5px;
        fill: #9ece6a;
        font-weight: 600;
      }}
      .muted {{
        font-size: 11px;
        fill: #565f89;
      }}
      .typing {{
        animation: typing 1.1s steps(14, end) forwards;
      }}
      .cursor {{
        animation: blink 1.05s steps(1, end) infinite;
      }}
      @keyframes typing {{
        from {{ width: 0px; }}
        to {{ width: 220px; }}
      }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
    </style>
    <clipPath id="cmdReveal">
      <rect class="typing" x="50" y="64" width="220" height="24"/>
    </clipPath>
    <clipPath id="windowClip">
      <rect x="0" y="0" width="800" height="330" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#windowClip)">
    <!-- Terminal body -->
    <rect x="0" y="0" width="800" height="330" fill="#1a1b27"/>

    <!-- macOS title bar -->
    <rect x="0" y="0" width="800" height="40" fill="#24283b"/>
    <line x1="0" y1="40" x2="800" y2="40" stroke="#414868" stroke-width="1"/>
    <circle cx="24" cy="20" r="6" fill="#ff5f56"/>
    <circle cx="44" cy="20" r="6" fill="#ffbd2e"/>
    <circle cx="64" cy="20" r="6" fill="#27c93f"/>
    <text x="400" y="24" text-anchor="middle" class="mono title">aniruddha@github: ~</text>

    <!-- $ whoami -->
    <text x="32" y="80" class="mono prompt">&#10095;</text>
    <g clip-path="url(#cmdReveal)">
      <text x="52" y="80" class="mono cmd">whoami</text>
    </g>
    <text x="52" y="108" class="mono name">Aniruddha M Jois</text>
    <text x="52" y="130" class="mono edu">B.E. CSE (Class of 2029) &#183; Vidya Vardhaka College of Engineering</text>

    <!-- Subtle divider -->
    <line x1="32" y1="148" x2="768" y2="148" stroke="#2f3549" stroke-width="1"/>

    <!-- $ cat profile.yml -->
    <text x="32" y="176" class="mono prompt">&#10095;</text>
    <text x="52" y="176" class="mono cmd">cat profile.yml</text>

    <text x="52" y="206" class="mono key">focus</text>
    <text x="148" y="206" class="mono colon">:</text>
    <text x="166" y="206" class="mono val">Java &amp; DSA  &#183;  Web &amp; Mobile Apps  &#183;  Firmware &amp; Hardware</text>

    <text x="52" y="232" class="mono key">stack</text>
    <text x="148" y="232" class="mono colon">:</text>
    <text x="166" y="232" class="mono val">Java, C/C++, Python, Dart, Next.js, Flutter, ESP32, Arduino</text>

    <text x="52" y="258" class="mono key">platforms</text>
    <text x="148" y="258" class="mono colon">:</text>
    <text x="166" y="258" class="mono val">Web  &#183;  Android  &#183;  Linux  &#183;  Windows</text>

    <text x="52" y="284" class="mono key">stats</text>
    <text x="148" y="284" class="mono colon">:</text>
    <text x="166" y="284" class="mono stat">{stats_line}</text>

    <!-- Trailing live prompt -->
    <text x="32" y="312" class="mono prompt">&#10095;</text>
    <rect class="cursor" x="52" y="300" width="8.5" height="15" rx="1.5" fill="#7aa2f7"/>
    <text x="768" y="312" text-anchor="end" class="mono muted">Synced {xml_escape(updated_ist)}</text>
  </g>

  <!-- Outer border -->
  <rect x="0.75" y="0.75" width="798.5" height="328.5" rx="14" fill="none" stroke="#414868" stroke-width="1.5"/>
</svg>
"""


def main():
    repos, stars = get_github_profile_stats()
    commits, streak = get_streak_svg_stats()

    svg = render_svg(repos, stars, commits, streak)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)
    print(
        f"Generated {OUTPUT_FILE}: repos={repos}, stars={stars}, commits={commits}, streak={streak}"
    )

    ts = int(datetime.now(IST_TZ).timestamp())
    try:
        with open(README_FILE, "r", encoding="utf-8") as f:
            readme = f.read()
        readme = re.sub(
            r'about_me\.svg(\?v=[^\s"\'<>]+)?', f"about_me.svg?v={ts}", readme
        )
        with open(README_FILE, "w", encoding="utf-8") as f:
            f.write(readme)
        print(f"Updated README.md about_me.svg cache buster to v={ts}")
    except Exception as e:
        print("Warning: could not update README cache buster:", e)


if __name__ == "__main__":
    main()
