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


def slice_spans(spans, n_chars):
    """Return the first n_chars of a list of (text, cls) spans."""
    out = []
    rem = n_chars
    for text, cls in spans:
        if rem <= 0:
            break
        if len(text) <= rem:
            out.append((text, cls))
            rem -= len(text)
        else:
            out.append((text[:rem], cls))
            rem = 0
    return out


def spans_len(spans):
    return sum(len(t) for t, _ in spans)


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


def render_svg(repos, stars, commits, streak):
    # Output lines for whoami and kimkaroti
    whoami_spans = [("Aniruddha M Jois", "g")]
    kim_lines = [
        ("kim_hdr", [(USERNAME, "j"), ("@", "g"), ("github.com", "j")]),
        ("kim_sep", [("-------------------------", "g")]),
        ("edu", [("Education: ", "j"), ("B.E. CSE (Class of 2029) · VVCE", "g")]),
        ("focus", [("Focus:     ", "j"), ("Java & DSA · Web & Mobile Apps · Firmware & Hardware", "g")]),
        ("stack", [("Stack:     ", "j"), ("Java, C/C++, Python, Dart, Next.js, Flutter, ESP32, Arduino", "g")]),
        ("platforms", [("Platforms: ", "j"), ("Web · Android · Linux · Windows", "g")]),
        ("stats", [("Stats:     ", "j"), (f"{repos} Repos · {stars} Stars · {commits} Commits · {streak}d Streak", "i")]),
    ]

    symbol_defs = [
        '<rect id="cursor" height="2.171" width="1" class="l"></rect>',
        f'<symbol id="p_whoami">{line_text(prompt_spans("whoami"))}</symbol>',
        f'<symbol id="whoami_out">{line_text(whoami_spans)}</symbol>',
        f'<symbol id="p_kim">{line_text(prompt_spans("kimkaroti"))}</symbol>',
    ]
    for sid, spans in kim_lines:
        symbol_defs.append(f'<symbol id="{sid}">{line_text(spans)}</symbol>')

    frames = []

    def make_frame(committed_syms, active_row, active_spans, cursor_col, cursor_row):
        # committed_syms: list of (row_idx, symbol_id)
        body = []
        cy = round(cursor_row * LINE_H, 3)
        cx = round(cursor_col * CHAR_W, 3)
        body.append(f'<use xlink:href="#cursor" x="{cx}" y="{cy}"></use>')
        for row_idx, sym_id in committed_syms:
            ry = round(row_idx * LINE_H, 3)
            body.append(f'<use xlink:href="#{sym_id}" y="{ry}"></use>')
        if active_spans is not None:
            ry = round(active_row * LINE_H, 3)
            body.append(line_text(active_spans, y=round(ry + 1.67, 3)))
        return "".join(body)

    base_prompt_len = len(f"{USERNAME}@github.com:~$ ")
    committed = []

    # 1. Type "whoami" letter by letter
    for i in range(len("whoami") + 1):
        cmd = "whoami"[:i]
        frames.append((0.09, make_frame(committed, 0, prompt_spans(cmd), base_prompt_len + len(cmd), 0)))
    committed.append((0, "p_whoami"))

    # 2. Stream whoami answer letter by letter
    w_len = spans_len(whoami_spans)
    for i in range(1, w_len + 1):
        frames.append((0.04, make_frame(committed, 1, slice_spans(whoami_spans, i), i, 1)))
    committed.append((1, "whoami_out"))

    # Brief pause on new prompt before typing kimkaroti
    frames.append((0.30, make_frame(committed, 2, prompt_spans(""), base_prompt_len, 2)))

    # 3. Type "kimkaroti" letter by letter
    for i in range(1, len("kimkaroti") + 1):
        cmd = "kimkaroti"[:i]
        frames.append((0.08, make_frame(committed, 2, prompt_spans(cmd), base_prompt_len + len(cmd), 2)))
    committed.append((2, "p_kim"))

    # 4. Stream each line of kimkaroti answer letter by letter (2 chars/step for crisp, authentic terminal feel)
    for idx, (sid, spans) in enumerate(kim_lines):
        row = 3 + idx
        total = spans_len(spans)
        steps = list(range(2, total, 2)) + [total]
        for n in steps:
            frames.append((0.025, make_frame(committed, row, slice_spans(spans, n), n, row)))
        committed.append((row, sid))

    # 5. Final resting prompt at row 10 held so visitors can read everything comfortably
    final_row = 3 + len(kim_lines)
    frames.append((8.5, make_frame(committed, final_row, prompt_spans(""), base_prompt_len, final_row)))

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

    total_rows = final_row + 2
    inner_h = round(total_rows * LINE_H, 3)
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
