#!/usr/bin/env python3
"""Generate animated contribution-square SVG cards for the profile README.

Standard library only. With GITHUB_TOKEN set (GitHub Actions) it fetches
real numbers from the GitHub API and refreshes profile/data.json.
Without a token it uses the committed data.json snapshot, so generation
never fails and never invents numbers.
"""
import json, math, os, sys, urllib.request, datetime
from xml.sax.saxutils import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROFILE = os.path.join(ROOT, "profile")
CARDS = os.path.join(PROFILE, "cards")
W = 880

THEMES = {
    "dark":  {"bg": "#0a0a0b", "panel": "#111113", "border": "#26262b",
              "text": "#f5f5f4", "muted": "#a1a1aa",
              "ramp": ["#1e1e22", "#5b1216", "#991b1b", "#dc2626", "#f87171"]},
    "light": {"bg": "#ffffff", "panel": "#fafafa", "border": "#d4d4d8",
              "text": "#18181b", "muted": "#52525b",
              "ramp": ["#ebedf0", "#fecaca", "#f87171", "#dc2626", "#991b1b"]},
}
LANG_COLORS = {"PHP": "#777bb4", "Python": "#3572A5", "Blade": "#f7523f",
               "JavaScript": "#f1e05a", "HTML": "#e34c26", "CSS": "#663399",
               "Java": "#b07219", "Batchfile": "#c1f12e", "Inno Setup": "#264b99"}
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"

FONT = {  # 5x7 pixel letters
 "A": ["01110","10001","10001","11111","10001","10001","10001"],
 "B": ["11110","10001","10001","11110","10001","10001","11110"],
 "C": ["01110","10001","10000","10000","10000","10001","01110"],
 "D": ["11100","10010","10001","10001","10001","10010","11100"],
 "E": ["11111","10000","10000","11110","10000","10000","11111"],
 "F": ["11111","10000","10000","11110","10000","10000","10000"],
 "G": ["01110","10001","10000","10111","10001","10001","01111"],
 "H": ["10001","10001","10001","11111","10001","10001","10001"],
 "I": ["01110","00100","00100","00100","00100","00100","01110"],
 "J": ["00111","00010","00010","00010","00010","10010","01100"],
 "K": ["10001","10010","10100","11000","10100","10010","10001"],
 "L": ["10000","10000","10000","10000","10000","10000","11111"],
 "M": ["10001","11011","10101","10101","10001","10001","10001"],
 "N": ["10001","11001","10101","10011","10001","10001","10001"],
 "O": ["01110","10001","10001","10001","10001","10001","01110"],
 "P": ["11110","10001","10001","11110","10000","10000","10000"],
 "Q": ["01110","10001","10001","10001","10101","10010","01101"],
 "R": ["11110","10001","10001","11110","10100","10010","10001"],
 "S": ["01111","10000","10000","01110","00001","00001","11110"],
 "T": ["11111","00100","00100","00100","00100","00100","00100"],
 "U": ["10001","10001","10001","10001","10001","10001","01110"],
 "V": ["10001","10001","10001","10001","10001","01010","00100"],
 "W": ["10001","10001","10001","10101","10101","10101","01010"],
 "X": ["10001","01010","00100","00100","00100","01010","10001"],
 "Y": ["10001","01010","00100","00100","00100","00100","00100"],
 "Z": ["11111","00001","00010","00100","01000","10000","11111"],
 " ": ["00000"] * 7,
}


def sq(x, y, s, fill, delay=0.0, rx=2):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" '
            f'rx="{rx}" fill="{fill}" opacity="0">'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" '
            f'begin="{delay:.2f}s" fill="freeze"/></rect>')


def text(x, y, s, size, fill, font=SANS, weight="400", anchor="start",
         delay=0.0, spacing=None):
    ls = f' letter-spacing="{spacing}"' if spacing else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{ls} opacity="0">'
            f'{escape(s)}<animate attributeName="opacity" from="0" to="1" dur="0.5s" '
            f'begin="{delay:.2f}s" fill="freeze"/></text>')


def card(h, t, body, label=None):
    head = ""
    if label:
        head = (sq(36, 30, 10, t["ramp"][4], 0.05, 2.5) +
                text(56, 40, label, 13, t["muted"], MONO, "600", spacing="3", delay=0.1))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
            f'viewBox="0 0 {W} {h}" role="img">'
            f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="14" '
            f'fill="{t["bg"]}" stroke="{t["border"]}"/>'
            f'{head}{body}</svg>')


def pixel_word(word, x, y, cell, t, base_delay=0.2):
    out, step = [], cell * 1.18
    for ci, ch in enumerate(word.upper()):
        glyph = FONT.get(ch, FONT[" "])
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                px = x + ci * 6 * step + c * step
                py = y + r * step
                if bit == "1":
                    lvl = 4 if (r + c) % 3 else 3
                    out.append(sq(px, py, cell, t["ramp"][lvl],
                                  base_delay + (ci * 5 + c + r) * 0.035, cell * 0.22))
                elif (ci + r + c) % 4 == 0:
                    out.append(sq(px, py, cell, t["ramp"][0],
                                  base_delay * 0.4 + (ci + c) * 0.02, cell * 0.22))
    return "".join(out)


def header_card(cfg, face, t):
    parts = []
    n = len(face); step = 328 / n; cell = step * 0.86; fx, fy = 36, 30
    for r, row in enumerate(face):
        for c, v in enumerate(row):
            if isinstance(v, list):  # natural-colour photo squares
                lo, hi = min(v), max(v)
                if lo > 150 and hi - lo < 28:      # plain background / halo
                    fill = t["ramp"][0]
                else:
                    fill = "#%02x%02x%02x" % tuple(v)
            else:                                    # legacy grayscale grid
                fill = t["ramp"][0 if v > 232 else 4 if v > 195 else
                                 3 if v > 140 else 2 if v > 80 else 1]
            parts.append(sq(fx + c * step, fy + r * step, cell, fill,
                            0.05 + (r + c) * 0.008, cell * 0.22))
    nx = 404
    parts.append(pixel_word(cfg["name_lines"][0], nx, 52, 10.5, t, 0.25))
    parts.append(pixel_word(cfg["name_lines"][1], nx, 152, 10.5, t, 0.55))
    parts.append(text(nx + 2, 272, cfg["role"], 16.5, t["text"], SANS, "600", delay=1.15))
    parts.append(text(nx + 2, 300, cfg["tagline"], 15, t["muted"], SANS, delay=1.3))
    parts.append(sq(nx + 2, 322, 10, t["ramp"][4], 1.45, 2.5))
    parts.append(text(nx + 22, 332, f'@{cfg["username"]}  ·  {cfg["location"]}',
                      14, t["muted"], MONO, delay=1.5))
    return card(388, t, "".join(parts))


def about_card(cfg, t):
    parts = [text(36, 78, "$ git log --oneline", 14, t["muted"], MONO, delay=0.15)]
    x, y0, dy = 52, 112, 34
    line_len = dy * (len(cfg["about"]) - 1)
    parts.append(
        f'<line x1="{x}" y1="{y0 - 6}" x2="{x}" y2="{y0 + line_len}" '
        f'stroke="{t["ramp"][2]}" stroke-width="2.5" stroke-dasharray="{line_len + 6}" '
        f'stroke-dashoffset="{line_len + 6}">'
        f'<animate attributeName="stroke-dashoffset" from="{line_len + 6}" to="0" '
        f'dur="1.4s" begin="0.25s" fill="freeze"/></line>')
    for i, line in enumerate(cfg["about"]):
        y = y0 + i * dy
        parts.append(sq(x - 6, y - 12, 12, t["ramp"][4], 0.3 + i * 0.28, 3))
        parts.append(text(x + 28, y, line, 16, t["text"], SANS, delay=0.35 + i * 0.28))
    return card(96 + len(cfg["about"]) * dy, t, "".join(parts), "ABOUT")


def stack_card(cfg, t):
    parts, y = [], 92
    for gi, (group, items) in enumerate(cfg["stack"]):
        parts.append(text(36, y + 6, group.upper(), 12.5, t["muted"], MONO, "600",
                          spacing="2", delay=0.15 + gi * 0.3))
        x = 190
        for ii, item in enumerate(items):
            w = 30 + len(item) * 8.6
            d = 0.2 + gi * 0.3 + ii * 0.12
            parts.append(
                f'<g opacity="0"><rect x="{x:.0f}" y="{y - 18}" width="{w:.0f}" height="34" '
                f'rx="8" fill="{t["panel"]}" stroke="{t["border"]}"/>'
                f'<rect x="{x + 11:.0f}" y="{y - 6}" width="10" height="10" rx="2.5" '
                f'fill="{t["ramp"][4]}"/>'
                f'<text x="{x + 29:.0f}" y="{y + 5}" font-family="{SANS}" font-size="14.5" '
                f'fill="{t["text"]}">{escape(item)}</text>'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" '
                f'begin="{d:.2f}s" fill="freeze"/></g>')
            x += w + 12
        y += 54
    return card(y + 8, t, "".join(parts), "STACK")


def streaks(days):
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["count"] > 0 else 0
        best = max(best, cur)
    cur = 0
    for i, d in enumerate(reversed(days)):
        if d["count"] > 0:
            cur += 1
        elif i == 0:
            continue
        else:
            break
    return best, cur


def stats_card(cfg, data, t):
    days = data["contrib"]["days"]
    best, _ = streaks(days)
    active = sum(1 for d in days if d["count"] > 0)
    stats = [("Contributions", data["contrib"]["total"], "last year"),
             ("Commits", data["contrib"]["commits"], "last year"),
             ("Public repos", data["user"]["public_repos"], "and counting"),
             ("Active days", active, "last year"),
             ("Longest streak", best, "days")]
    parts, base_y, max_h = [], 236, 10
    top = max(math.log10(s[1] + 1) for s in stats)
    for i, (label, val, sub) in enumerate(stats):
        cx = 118 + i * 162
        n = max(1, round(math.log10(val + 1) / top * max_h))
        for k in range(n):
            lvl = 2 + min(2, k * 3 // max(1, n))
            by = base_y - (k + 1) * 15
            parts.append(f'<rect x="{cx - 17}" y="{by}" width="34" height="12" rx="3" '
                         f'fill="{t["ramp"][lvl]}" opacity="0">'
                         f'<animate attributeName="opacity" from="0" to="1" dur="0.35s" '
                         f'begin="{0.2 + i * 0.15 + k * 0.07:.2f}s" fill="freeze"/></rect>')
        parts.append(text(cx, base_y - n * 15 - 14, f"{val:,}", 24, t["text"],
                          MONO, "700", "middle", 0.35 + i * 0.15))
        parts.append(text(cx, base_y + 28, label, 14.5, t["text"], SANS, "600",
                          "middle", 0.4 + i * 0.15))
        parts.append(text(cx, base_y + 48, sub, 12.5, t["muted"], SANS,
                          anchor="middle", delay=0.45 + i * 0.15))
    return card(308, t, "".join(parts), "STATS · REAL GITHUB NUMBERS")


def languages_card(cfg, data, t):
    langs = [(k, v) for k, v in data["languages"].items() if v > 0]
    total = sum(v for _, v in langs)
    shares = [(k, v / total * 100) for k, v in langs]
    cells = []
    for k, pct in shares:
        cells += [k] * round(pct)
    while len(cells) > 100:
        cells.pop()
    while len(cells) < 100:
        cells.append(shares[-1][0])
    parts = []
    for i, k in enumerate(cells):
        r, c = divmod(i, 25)
        parts.append(sq(36 + c * 32.4, 66 + r * 32.4, 26,
                        LANG_COLORS.get(k, "#8b8b8b"), 0.1 + i * 0.012, 6))
    x, y = 36, 222
    for k, pct in shares:
        if pct < 0.5:
            continue
        label = f"{k} {pct:.1f}%"
        if x + len(label) * 8.4 + 26 > W - 30:
            x, y = 36, y + 28
        parts.append(sq(x, y - 11, 12, LANG_COLORS.get(k, "#8b8b8b"), 1.0, 3))
        parts.append(text(x + 20, y, label, 14, t["text"], MONO, delay=1.05))
        x += len(label) * 8.4 + 44
    return card(y + 30, t, "".join(parts), "LANGUAGES · EACH SQUARE IS 1% OF MY CODE")


def streak_card(cfg, data, t):
    days = data["contrib"]["days"]
    best, cur = streaks(days)
    # rebuild weeks: first day may not be Sunday
    weeks, week = [], [None] * days[0]["weekday"]
    for d in days:
        week.append(d)
        if len(week) == 7:
            weeks.append(week); week = []
    if week:
        weeks.append(week + [None] * (7 - len(week)))
    counts = sorted(d["count"] for d in days if d["count"] > 0)
    def lvl(n):
        if n == 0: return 0
        q = counts[min(len(counts) - 1, int(len(counts) * 0.75))]
        return 1 if n <= max(2, q // 4) else 2 if n <= q // 2 else 3 if n <= q else 4
    parts, x0, y0, step, cell = [], 40, 84, 15.1, 12.4
    seen_months = set()
    for wi, wk in enumerate(weeks):
        for di, d in enumerate(wk):
            if d is None:
                continue
            parts.append(sq(x0 + wi * step, y0 + di * step, cell,
                            t["ramp"][lvl(d["count"])], 0.1 + wi * 0.02, 3))
            month = d["date"][:7]
            if (wi == 0 or d["date"][8:] <= "07") and month not in seen_months:
                seen_months.add(month)
                name = datetime.date.fromisoformat(d["date"]).strftime("%b")
                parts.append(text(x0 + wi * step, y0 - 12, name, 11.5,
                                  t["muted"], MONO, delay=0.2))
    ly = y0 + 7 * step + 30
    parts.append(text(40, ly, f'{data["contrib"]["total"]:,} contributions in the last year'
                      f'   ·   current streak {cur} days   ·   longest {best} days',
                      14.5, t["text"], SANS, "600", delay=1.2))
    lx = W - 196
    parts.append(text(lx, ly, "Less", 12, t["muted"], MONO, delay=1.2))
    for i in range(5):
        parts.append(sq(lx + 42 + i * 17, ly - 11, 12.4, t["ramp"][i], 1.2 + i * 0.05, 3))
    parts.append(text(lx + 132, ly, "More", 12, t["muted"], MONO, delay=1.2))
    return card(int(ly + 26), t, "".join(parts), "STREAK")


def projects_card(cfg, t):
    parts = []
    for i, (name, l1, l2, lang) in enumerate(cfg["projects"]):
        x = 36 + (i % 2) * 412
        y = 64 + (i // 2) * 128
        d = 0.15 + i * 0.2
        parts.append(
            f'<g opacity="0"><rect x="{x}" y="{y}" width="396" height="112" rx="12" '
            f'fill="{t["panel"]}" stroke="{t["border"]}"/>'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.45s" '
            f'begin="{d:.2f}s" fill="freeze"/></g>')
        for k in range(4):
            parts.append(sq(x + 20 + k * 17, y + 20, 12,
                            t["ramp"][4 - k] if k < 3 else t["ramp"][1],
                            d + 0.1 + k * 0.08, 3))
        parts.append(text(x + 20, y + 58, name, 18, t["text"], SANS, "700", delay=d + 0.15))
        parts.append(text(x + 376, y + 34, lang, 12.5, t["muted"], MONO,
                          anchor="end", delay=d + 0.2))
        parts.append(text(x + 20, y + 80, l1, 13.5, t["muted"], SANS, delay=d + 0.25))
        parts.append(text(x + 20, y + 98 - 18 + 18, "", 1, t["muted"], delay=d))
        if l2:
            parts[-1] = text(x + 20, y + 98, l2, 13.5, t["muted"], SANS, delay=d + 0.3)
    return card(64 + 2 * 128 + 4, t, "".join(parts), "PROJECTS")


def links_card(cfg, t):
    parts, x = [], 36
    for i, (name, label, _url) in enumerate(cfg["links"]):
        w = 52 + len(label) * 8.2
        if x + w > W - 30:
            x = 36
        d = 0.15 + i * 0.15
        parts.append(
            f'<g opacity="0"><rect x="{x:.0f}" y="64" width="{w:.0f}" height="42" rx="10" '
            f'fill="{t["panel"]}" stroke="{t["border"]}"/>'
            f'<rect x="{x + 14:.0f}" y="79" width="12" height="12" rx="3" fill="{t["ramp"][4]}"/>'
            f'<text x="{x + 36:.0f}" y="90" font-family="{MONO}" font-size="13.5" '
            f'fill="{t["text"]}">{escape(label)}</text>'
            f'<animate attributeName="opacity" from="0" to="1" dur="0.4s" '
            f'begin="{d:.2f}s" fill="freeze"/></g>')
        x += w + 14
    return card(132, t, "".join(parts), "LINKS")


def footer_card(cfg, data, t):
    parts = [text(36, 52, "$ git push origin main", 15, t["text"], MONO, "600", delay=0.1)]
    for i in range(40):
        lvl = 4 if i % 5 else 3
        parts.append(sq(36 + i * 17.4, 70, 13, t["ramp"][lvl], 0.3 + i * 0.035, 3.5))
    parts.append(text(36, 122, "Everything up-to-date", 14.5, t["muted"], MONO, delay=1.85))
    parts.append(text(W - 36, 122, f'updated daily · {data["updated"]}', 12.5,
                      t["muted"], MONO, anchor="end", delay=1.95))
    return card(146, t, "".join(parts))


def fetch(token, username):
    def call(method, url, body=None):
        req = urllib.request.Request(
            url, data=json.dumps(body).encode() if body else None, method=method)
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github+json")
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    me = call("GET", f"https://api.github.com/users/{username}")
    repos = call("GET", f"https://api.github.com/users/{username}/repos?per_page=100")
    langs = {}
    for r in repos:
        if r["fork"]:
            continue
        for k, v in call("GET", r["languages_url"]).items():
            langs[k] = langs.get(k, 0) + v
    q = ("query($login:String!){user(login:$login){contributionsCollection{"
         "totalCommitContributions totalPullRequestContributions totalIssueContributions "
         "contributionCalendar{totalContributions weeks{contributionDays{"
         "date contributionCount weekday}}}}}}")
    g = call("POST", "https://api.github.com/graphql",
             {"query": q, "variables": {"login": username}})
    cc = g["data"]["user"]["contributionsCollection"]
    return {
        "updated": datetime.date.today().isoformat(),
        "user": {k: me.get(k) for k in ("login", "name", "company", "public_repos",
                                        "followers", "following")},
        "stars": sum(r["stargazers_count"] for r in repos),
        "forks": sum(r["forks_count"] for r in repos),
        "languages": dict(sorted(langs.items(), key=lambda x: -x[1])),
        "contrib": {"total": cc["contributionCalendar"]["totalContributions"],
                    "commits": cc["totalCommitContributions"],
                    "prs": cc["totalPullRequestContributions"],
                    "issues": cc["totalIssueContributions"],
                    "days": [{"date": d["date"], "count": d["contributionCount"],
                              "weekday": d["weekday"]}
                             for w in cc["contributionCalendar"]["weeks"]
                             for d in w["contributionDays"]]},
    }


def main():
    cfg = json.load(open(os.path.join(PROFILE, "config.json")))
    face = json.load(open(os.path.join(PROFILE, "face.json")))
    token = os.environ.get("GITHUB_TOKEN", "")
    data = None
    if token:
        try:
            data = fetch(token, cfg["username"])
            json.dump(data, open(os.path.join(PROFILE, "data.json"), "w"), indent=1)
            print("fetched real data from GitHub API")
        except Exception as e:
            print(f"API fetch failed ({e}); using committed snapshot", file=sys.stderr)
    if data is None:
        data = json.load(open(os.path.join(PROFILE, "data.json")))
        print(f"using data snapshot from {data['updated']}")
    os.makedirs(CARDS, exist_ok=True)
    builders = [("header", lambda t: header_card(cfg, face, t)),
                ("about", lambda t: about_card(cfg, t)),
                ("stack", lambda t: stack_card(cfg, t)),
                ("stats", lambda t: stats_card(cfg, data, t)),
                ("languages", lambda t: languages_card(cfg, data, t)),
                ("streak", lambda t: streak_card(cfg, data, t)),
                ("projects", lambda t: projects_card(cfg, t)),
                ("links", lambda t: links_card(cfg, t)),
                ("footer", lambda t: footer_card(cfg, data, t))]
    for name, build in builders:
        for theme_name, t in THEMES.items():
            suffix = "" if theme_name == "dark" else "-light"
            path = os.path.join(CARDS, f"{name}{suffix}.svg")
            with open(path, "w") as f:
                f.write(build(t))
            print("wrote", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
