import json
import re
import urllib.request
from datetime import datetime, timezone, timedelta

USERNAME = "AniruddhaMJois"
STREAK_FILE = "streak.svg"
OUTPUT_FILE = "about_me.svg"
README_FILE = "README.md"
IST_TZ = timezone(timedelta(hours=5, minutes=30))

# Terminal grid constants matching github-stats-terminal-style
CHAR_W = 1.002
LINE_H = 2.171
FONT_SIZE = 1.67
COLS = 80
FRAME_PX = 800
WIDTH = 840
HEIGHT = 390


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
    uptime_str = "1 year+"
    try:
        user = fetch_json(f"https://api.github.com/users/{USERNAME}")
        repos = int(user.get("public_repos", 0))
        created_raw = user.get("created_at")
        if created_raw:
            created = datetime.fromisoformat(created_raw.replace("Z", "+00:00"))
            days_total = max(0, (datetime.now(timezone.utc) - created).days)
            years, rem_days = divmod(days_total, 365)
            y_label = "year" if years == 1 else "years"
            d_label = "day" if rem_days == 1 else "days"
            uptime_str = f"{years} {y_label}, {rem_days} {d_label}"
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

    return repos, stars, uptime_str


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


def line_text(spans, y=1.67):
    """Render (text, css_class) spans at exact monospace column x positions."""
    parts = []
    col = 0
    for text, cls in spans:
        if text:
            x = round(col * CHAR_W, 3)
            parts.append(
                f'<text x="{x}" y="{y}" class="{cls}">{xml_escape(text)}</text>'
            )
            col += len(text)
    return "".join(parts)


def prompt_spans(cmd=""):
    spans = [
        (f"{USERNAME}@github.com", "f"),
        (":", "g"),
        ("~", "h"),
        ("$", "i"),
    ]
    if cmd:
        spans.append((" ", "g"))
        spans.append((cmd, "g"))
    return spans


def render_svg(repos, stars, uptime_str, commits, streak):
    # Static output symbols (no GitHub cat ASCII art)
    symbols = {
        "whoami_out": [("Aniruddha M Jois", "g")],
        "neo_hdr": [
            (USERNAME, "j"),
            ("@", "g"),
            ("github.com", "j"),
        ],
        "neo_sep": [("-------------------------", "g")],
        "edu": [("Education: ", "j"), ("B.E. CSE (Class of 2029) · VVCE", "g")],
        "focus": [("Focus:     ", "j"), ("Java & DSA · Web & Mobile Apps · Firmware & Hardware", "g")],
        "stack": [("Stack:     ", "j"), ("Java, C/C++, Python, Dart, Next.js, Flutter, ESP32, Arduino", "g")],
        "platforms": [("Platforms: ", "j"), ("Web · Android · Linux · Windows", "g")],
        "stats": [
            ("Stats:     ", "j"),
            (f"{repos} Repos · {stars} Stars · {commits} Commits · {streak}d Streak", "i"),
        ],
        "uptime_out": [(uptime_str, "g")],
    }

    symbol_defs = ['<rect id="cursor" height="2.171" width="1" class="l"></rect>']
    for sid, spans in symbols.items():
        symbol_defs.append(f'<symbol id="{sid}">{line_text(spans)}</symbol>')

    # Build character-by-character typing frames
    # Commands: whoami (row 0), neofetch (row 2), uptime (row 11)
    # Final prompt sits at row 13
    frames = []

    def make_frame(lines, cursor_col, cursor_row):
        # lines: list of (row_idx, content_svg_or_symbol_id, is_symbol)
        body = []
        cy = round(cursor_row * LINE_H, 3)
        cx = round(cursor_col * CHAR_W, 3)
        body.append(f'<use xlink:href="#cursor" x="{cx}" y="{cy}"></use>')
        for row_idx, content, is_sym in lines:
            ry = round(row_idx * LINE_H, 3)
            if is_sym:
                body.append(f'<use xlink:href="#{content}" y="{ry}"></use>')
            else:
                body.append(line_text(content, y=round(ry + 1.67, 3)))
        return "".join(body)

    base_prompt_len = len(f"{USERNAME}@github.com:~$ ")

    # 1. Type "whoami"
    for i in range(len("whoami") + 1):
        cmd = "whoami"[:i]
        frames.append((0.10, make_frame([(0, prompt_spans(cmd), False)], base_prompt_len + len(cmd), 0)))

    # Pause briefly + show whoami output
    committed = [
        (0, prompt_spans("whoami"), False),
        (1, "whoami_out", True),
    ]
    frames.append((0.35, make_frame(committed + [(2, prompt_spans(""), False)], base_prompt_len, 2)))

    # 2. Type "neofetch"
    for i in range(1, len("neofetch") + 1):
        cmd = "neofetch"[:i]
        frames.append((0.08, make_frame(committed + [(2, prompt_spans(cmd), False)], base_prompt_len + len(cmd), 2)))

    committed.extend([
        (2, prompt_spans("neofetch"), False),
        (3, "neo_hdr", True),
        (4, "neo_sep", True),
        (5, "edu", True),
        (6, "focus", True),
        (7, "stack", True),
        (8, "platforms", True),
        (9, "stats", True),
    ])
    frames.append((0.55, make_frame(committed + [(10, prompt_spans(""), False)], base_prompt_len, 10)))

    # 3. Type "uptime"
    for i in range(1, len("uptime") + 1):
        cmd = "uptime"[:i]
        frames.append((0.08, make_frame(committed + [(10, prompt_spans(cmd), False)], base_prompt_len + len(cmd), 10)))

    committed.extend([
        (10, prompt_spans("uptime"), False),
        (11, "uptime_out", True),
    ])

    # Final resting frame held long so profile visitors always read the full card
    frames.append((8.0, make_frame(committed + [(12, prompt_spans(""), False)], base_prompt_len, 12)))

    total_dur = sum(d for d, _ in frames)
    keyframes = []
    frame_svgs = []
    elapsed = 0.0
    for idx, (dur, inner) in enumerate(frames):
        pct = round((elapsed / total_dur) * 100, 2)
        tx = -(idx * FRAME_PX)
        keyframes.append(f"{pct}%{{transform:translateX({tx}px)}}")
        frame_svgs.append(f'<svg x="{idx * FRAME_PX}">{inner}</svg>')
        elapsed += dur
    keyframes.append(f"100%{{transform:translateX(-{(len(frames) - 1) * FRAME_PX}px)}}")

    inner_h = round(14 * LINE_H, 3)  # 30.394 -> scales to 303.94px
    svg_h = round(inner_h * 10 + 70, 1)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{WIDTH}" height="{svg_h}">'
        f'<rect width="{WIDTH}" height="{svg_h}" rx="5" ry="5" class="a"></rect>'
        f'<svg y="0%" x="0%">'
        f'<circle cx="20" cy="20" r="6" class="b"></circle>'
        f'<circle cx="40" cy="20" r="6" class="c"></circle>'
        f'<circle cx="60" cy="20" r="6" class="d"></circle>'
        f'</svg>'
        f'<svg height="{round(inner_h * 10, 2)}" viewBox="0 0 {COLS} {inner_h}" width="{FRAME_PX}" x="20" y="50">'
        f'<style>'
        f'.a{{fill:rgb(26,27,38)}}'
        f'.b{{fill:#ff5f58}}.c{{fill:#ffbd2e}}.d{{fill:#18c132}}'
        f'.e{{font-family:Monaco,Consolas,Menlo,\'Bitstream Vera Sans Mono\',\'Powerline Symbols\',monospace}}'
        f'.f{{fill:rgb(187,154,247);white-space:pre}}'
        f'.g{{fill:rgb(169,177,214);white-space:pre}}'
        f'.h{{fill:rgb(125,207,255);white-space:pre}}'
        f'.i{{fill:rgb(158,206,106);white-space:pre}}'
        f'.j{{fill:rgb(224,175,104);white-space:pre}}'
        f'.l{{fill:rgb(192,202,245)}}'
        f'.n{{animation-duration:{round(total_dur, 2)}s;animation-iteration-count:infinite;animation-name:m;animation-timing-function:steps(1,end)}}'
        f'@keyframes m{{{"".join(keyframes)}}}'
        f'</style>'
        f'<g font-family="Monaco, Consolas, Menlo, \'Bitstream Vera Sans Mono\', \'Powerline Symbols\', monospace" font-size="{FONT_SIZE}" class="e">'
        f'<defs>{"".join(symbol_defs)}</defs>'
        f'<g class="n">{"".join(frame_svgs)}</g>'
        f'</g>'
        f'</svg>'
        f'</svg>'
    )


def main():
    repos, stars, uptime_str = get_github_profile_stats()
    commits, streak = get_streak_svg_stats()

    svg = render_svg(repos, stars, uptime_str, commits, streak)
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(svg)
    print(
        f"Generated {OUTPUT_FILE}: repos={repos}, stars={stars}, uptime='{uptime_str}', commits={commits}, streak={streak}"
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
