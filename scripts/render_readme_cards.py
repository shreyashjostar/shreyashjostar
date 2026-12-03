#!/usr/bin/env python3
# Render the profile README's cards as animated SVGs into cards/.
# Live numbers come from data/contributions.json (fetch_contributions.py).
# Run by .github/workflows/update-profile-art.yml after fetch_contributions.py.
import base64
import datetime
import json
import os
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DATA = os.path.join(ROOT, "data", "contributions.json")
OUT = os.path.join(ROOT, "cards")
FONTS = os.path.join(ROOT, "fonts")


# ---- brand tokens -----------------------------------------------------------
PAPER = "#f3f3f1"
PAPER_DEEP = "#e2e2de"
INK = "#111111"
INK_SOFT = "#3a3a3c"
MUTED = "#6e6e73"
RULE = "#dcdcd7"
TECH = "#2f55ff"
TERM_BG = "#0d1117"
TERM_BORDER = "#30363d"
TERM_MUTED = "#7d8590"
TERM_INK = "#c9d1d9"
W = 880  # full card width, GitHub's README column at 100%

SERIF = "'Instrument Serif', Georgia, serif"
SANS = "Geist, system-ui, -apple-system, sans-serif"
MONO = "'Geist Mono', ui-monospace, SFMono-Regular, Menlo, monospace"

FONT_FILES = {
    "serif": ("Instrument Serif", "normal", 400, "serif-400.woff"),
    "serif-i": ("Instrument Serif", "italic", 400, "serif-italic.woff"),
    "sans": ("Geist", "normal", 400, "geist-400.woff"),
    "mono": ("Geist Mono", "normal", 400, "geistmono-400.woff"),
}

BASE_CSS = """
@keyframes rise{from{opacity:0;transform:translateY(16px)}to{opacity:1;transform:none}}
@keyframes fade{from{opacity:0}to{opacity:1}}
@keyframes grow{from{transform:scaleY(0)}to{transform:scaleY(1)}}
@keyframes pop{0%{opacity:0;transform:scale(.3)}70%{opacity:1;transform:scale(1.15)}100%{opacity:1;transform:none}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.25}}
@keyframes nudgeup{0%,100%{transform:none}50%{transform:translate(3px,-3px)}}
.r{opacity:0;animation:rise .8s cubic-bezier(.2,.7,.2,1) both;transform-box:fill-box}
.f{opacity:0;animation:fade .9s ease-out both}
.g{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow .8s cubic-bezier(.2,.7,.2,1) both}
.p{opacity:0;transform-box:fill-box;transform-origin:center;animation:pop .4s ease-out both}
.live{animation:pulse 1.6s ease-in-out infinite}
.nu{transform-box:fill-box;animation:nudgeup 1.8s ease-in-out infinite}
@media (prefers-reduced-motion: reduce){.r,.f,.g,.p,.live,.nu{animation:none!important;opacity:1!important;transform:none!important}}
"""


def font_face(keys):
    out = []
    for k in keys:
        fam, style, weight, fn = FONT_FILES[k]
        with open(os.path.join(FONTS, fn), "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        out.append(
            f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff;base64,{b64}) format('woff')}}"
        )
    return "".join(out)


BOTTOM = 12  # bottom padding per row, matching card spacing


def svg(w, h, body, fonts, label, bottom=BOTTOM):
    """Card of w x h drawn inside a transparent canvas, padded so rows tile cleanly."""
    h = h + bottom
    css = font_face(fonts) + BASE_CSS
    if os.environ.get("STATIC"):  # preview: show every animation at its end state
        css += ".r,.f,.g,.p,.live,.nu{animation:none!important;opacity:1!important;transform:none!important}"
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.3f}" height="{h}" viewBox="0 0 {w:.3f} {h}" '
        f'role="img" aria-label="{escape(label)}"><title>{escape(label)}</title>'
        f"<style>{css}</style>{body}</svg>"
    )


def write(name, content):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    print(f"wrote cards/{name} ({len(content) // 1024} KB)")


def d(s):  # animation delay attribute
    return f'style="animation-delay:{s:.2f}s"'


def text_lines(x, y, lines, lh, attrs):
    return "".join(
        f'<text x="{x}" y="{y + i * lh}" {attrs}>{escape(l)}</text>' for i, l in enumerate(lines)
    )


# ---- 1 · hero -----------------------------------------------------------------
def hero(data):
    h = 420
    user = data.get("username", "shreyashjostar")
    total = data.get("total_contributions", 0)
    active = data.get("active_days", 0)
    days_count = len(data.get("days", []))
    longest = data.get("longest_streak", {}).get("length", 0)
    best = data.get("best_day", {}).get("date") or "—"

    term_rows = [
        (f"{user}@github:~$ whoami", user),
        ("profile", f"github.com/{user}"),
        ("joined", "2026-10-19"),
        ("last_year", f"{total:,} contribution{'s' if total != 1 else ''}"),
        ("active_days", f"{active} / {days_count}"),
        ("longest_streak", f"{longest} day{'s' if longest != 1 else ''}"),
        ("busiest_day", best),
    ]
    term_svg = []
    for i, (k, v) in enumerate(term_rows):
        y = 104 + i * 32
        delay = 0.25 + i * 0.08
        if i == 0:
            term_svg.append(
                f'<text class="f" {d(delay)} x="542" y="{y}" font-family="{MONO}" font-size="12" fill="{TERM_MUTED}">'
                f'{escape(k)} <tspan fill="{TERM_INK}">{escape(v)}</tspan></text>'
            )
        else:
            term_svg.append(
                f'<g class="f" {d(delay)}>'
                f'<text x="542" y="{y}" font-family="{MONO}" font-size="12" fill="{TERM_MUTED}">{escape(k)}</text>'
                f'<text x="658" y="{y}" font-family="{MONO}" font-size="12" fill="{TERM_INK}">{escape(v)}</text>'
                f'</g>'
            )

    body = f"""
<defs>
  <linearGradient id="shine" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="600" y2="0">
    <stop offset="0" stop-color="{INK}"/><stop offset=".42" stop-color="{INK}"/>
    <stop offset=".5" stop-color="{TECH}"/><stop offset=".58" stop-color="{INK}"/>
    <stop offset="1" stop-color="{INK}"/>
    <animateTransform attributeName="gradientTransform" type="translate" values="-600 0;600 0;600 0"
      keyTimes="0;.45;1" dur="7s" begin="1.6s" repeatCount="indefinite"/>
  </linearGradient>
</defs>
<rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
<g class="f" {d(0)}>
  <rect class="live" x="48" y="49" width="8" height="8" rx="2" fill="{TECH}"/>
  <text x="66" y="57" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{MUTED}">GITHUB PROFILE · @{escape(user.upper())}</text>
</g>
<text class="r" {d(0.15)} x="44" y="190" font-family="{SERIF}" font-size="112" letter-spacing="-2.5" fill="{INK}">Shreyash</text>
<text class="r" {d(0.3)} x="44" y="290" font-family="{SERIF}" font-style="italic" font-size="112" letter-spacing="-2.5" fill="url(#shine)">Jostar</text>
<g class="r" {d(0.55)}>
  {text_lines(48, 338, ["Developer & builder on GitHub.", "Exploring code, projects, and open source."], 27, f'font-family="{SANS}" font-size="18" fill="{INK_SOFT}"')}
</g>
<g class="f" {d(0.8)}>
  <text x="48" y="396" font-family="{MONO}" font-size="13" fill="{INK}">github.com/{escape(user)}</text>
  <text class="nu" x="248" y="396" font-family="{MONO}" font-size="13" fill="{TECH}">&#8599;</text>
</g>
<g class="r" {d(0.2)}>
  <rect x="520" y="46" width="316" height="328" rx="12" fill="{TERM_BG}" stroke="{TERM_BORDER}" stroke-width="1"/>
  <circle cx="540" cy="62" r="5" fill="#ff5f56"/>
  <circle cx="556" cy="62" r="5" fill="#ffbd2e"/>
  <circle cx="572" cy="62" r="5" fill="#27c93f"/>
  <text x="688" y="66" text-anchor="middle" font-family="{MONO}" font-size="11" fill="{TERM_MUTED}">{escape(user)}@github: ~</text>
  <line x1="520" y1="78" x2="836" y2="78" stroke="{TERM_BORDER}"/>
  {''.join(term_svg)}
  <line x1="520" y1="336" x2="836" y2="336" stroke="{TERM_BORDER}"/>
  <text x="542" y="360" font-family="{MONO}" font-size="12" fill="{TERM_MUTED}">{escape(user)}@github:~$ <tspan fill="{TERM_INK}">_</tspan></text>
</g>
"""
    write("hero.svg", svg(W, h, body, ["serif", "serif-i", "sans", "mono"],
                          f"Shreyash Jostar (@{user}) on GitHub."))


# ---- 2 · activity (monthly bars) ------------------------------------------------
def activity(data):
    h = 340
    monthly = data["monthly"][-12:]
    best = max(monthly, key=lambda m: m["total"])
    top = max(best["total"], 1)
    x0, x1, base, maxh, gap = 40, 600, 292, 140, 10
    bw = (x1 - x0 - gap * (len(monthly) - 1)) / len(monthly)
    bars = []
    for i, m in enumerate(monthly):
        is_best = m is best and m["total"] > 0
        bh = 4 if m["total"] == 0 else max(8, round(m["total"] / top * maxh))
        x = x0 + i * (bw + gap)
        fill = TECH if is_best else (PAPER_DEEP if m["total"] == 0 else INK)
        label = datetime.date.fromisoformat(m["month"] + "-01").strftime("%b")
        bars.append(
            f'<rect class="g" style="animation-delay:{2.2 + i * 0.07:.2f}s" x="{x:.1f}" y="{base - bh}" '
            f'width="{bw:.1f}" height="{bh}" rx="4" fill="{fill}"><title>{label}: {m["total"]:,}</title></rect>'
            f'<text class="f" style="animation-delay:{2.2 + i * 0.07:.2f}s" x="{x + bw / 2:.1f}" y="{base + 22}" '
            f'text-anchor="middle" font-family="{MONO}" font-size="11" fill="{MUTED}">{label}</text>'
        )
        if m["total"] > 0:
            val_fill = TECH if is_best else MUTED
            bars.append(
                f'<text class="p" style="animation-delay:{2.4 + i * 0.07:.2f}s" x="{x + bw / 2:.1f}" y="{base - bh - 10}" '
                f'text-anchor="middle" font-family="{MONO}" font-size="11" fill="{val_fill}">{m["total"]:,}</text>'
            )
    cs = data["current_streak"]["length"]
    ls = data["longest_streak"]["length"]
    cs_word = "day" if cs == 1 else "days"
    streak_note = "current streak, and the longest" if cs >= ls else f"current streak, longest {ls}"
    total_days = len(data["days"])
    total_contrib = data["total_contributions"]
    contrib_word = "contribution" if total_contrib == 1 else "contributions"
    stats = [
        (f'{cs} <tspan font-style="italic">{cs_word}</tspan>', streak_note),
        (f'{data["active_days"]}<tspan fill="#8e8e93"> / {total_days}</tspan>', "days with a commit"),
        (f'{data["best_day"]["count"]}', "on the busiest day"),
    ]
    side = []
    for i, (big, small) in enumerate(stats):
        y = 104 + i * 92
        side.append(
            f'<g class="r" {d(2.6 + i * 0.15)}>'
            f'<text x="650" y="{y}" font-family="{SERIF}" font-size="40" fill="{INK}">{big}</text>'
            f'<text x="650" y="{y + 24}" font-family="{SANS}" font-size="13" fill="{MUTED}">{small}</text></g>'
        )
        if i < 2:
            side.append(f'<rect class="f" {d(2.6)} x="650" y="{y + 44}" width="190" height="1" fill="{RULE}"/>')
    body = f"""
<rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
<text class="f" {d(1.9)} x="40" y="58" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{MUTED}">THE LAST 12 MONTHS ON GITHUB</text>
<text class="r" {d(2.0)} x="38" y="114" font-family="{SERIF}" font-size="52" fill="{INK}">{total_contrib:,} <tspan font-style="italic">{contrib_word}</tspan></text>
{''.join(bars)}
{''.join(side)}
"""
    write("activity.svg", svg(W, h, body, ["serif", "serif-i", "sans", "mono"],
                              f'{total_contrib:,} {contrib_word} in the last year, {cs}-day streak'))


# ---- 3 · blue contribution graph -----------------------------------------------
BLUE = [PAPER_DEEP, "#c8d3ff", "#8aa0ff", TECH, "#1a3be0"]


def level_for(day, max_count):
    c = day["count"]
    if c <= 0:
        return 0
    if "level" in day and 1 <= int(day["level"]) <= 4:
        return int(day["level"])
    ratio = c / max(max_count, 1)
    return 1 if ratio <= 0.25 else 2 if ratio <= 0.5 else 3 if ratio <= 0.75 else 4


def heatmap(data):
    days = data["days"]
    first = datetime.date.fromisoformat(days[0]["date"])
    lead = (first.weekday() + 1) % 7  # sunday = 0
    cell, step, gx, gy = 12, 15, 44, 108
    max_count = max((d["count"] for d in days), default=1)
    cells, month_cols = [], {}
    for i, day in enumerate(days):
        k = i + lead
        col, row = divmod(k, 7)
        date = datetime.date.fromisoformat(day["date"])
        ym = (date.year, date.month)
        if ym not in month_cols:
            month_cols[ym] = (col, date.strftime("%b"))
        elif row == 0 and date.day <= 7:
            month_cols[ym] = (col, date.strftime("%b"))
        c = day["count"]
        lvl = level_for(day, max_count)
        delay = 1.0 + col * 0.03 + row * 0.02
        cells.append(
            f'<rect class="p" style="animation-delay:{delay:.2f}s" x="{gx + col * step}" y="{gy + row * step}" '
            f'width="{cell}" height="{cell}" rx="3" fill="{BLUE[lvl]}">'
            f'<title>{day["date"]}: {c} contribution{"s" if c != 1 else ""}</title></rect>'
        )
    ncols = (len(days) + lead + 6) // 7
    right = gx + ncols * step - 3
    months = sorted(month_cols.values(), key=lambda x: x[0])
    # Drop leading partial month if the next month label sits within 2 columns
    if len(months) >= 2 and months[1][0] - months[0][0] <= 2:
        months = months[1:]
    labels = "".join(
        f'<text x="{gx + col * step}" y="{gy - 10}" font-family="{MONO}" font-size="11" fill="{MUTED}">{m}</text>'
        for col, m in months
    )
    legend_x = right - len(BLUE) * 14
    legend = "".join(
        f'<rect x="{legend_x + i * 14}" y="{gy + 7 * step + 8}" width="11" height="11" rx="2.5" fill="{c}"/>'
        for i, c in enumerate(BLUE)
    )
    h = gy + 7 * step + 44
    total_contrib = data["total_contributions"]
    contrib_word = "contribution" if total_contrib == 1 else "contributions"
    body = f"""
<rect width="{W}" height="{h}" rx="14" fill="{PAPER}"/>
<text class="r" {d(0.8)} x="42" y="60" font-family="{SERIF}" font-size="34" fill="{INK}">Every day, <tspan font-style="italic" fill="{TECH}">in blue</tspan></text>
<text class="f" {d(0.8)} x="{right}" y="58" text-anchor="end" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{MUTED}">REFRESHED EVERY 3H</text>
{''.join(cells)}
<g class="f" {d(2.4)}>{labels}
<text x="{legend_x - 8}" y="{gy + 7 * step + 18}" text-anchor="end" font-family="{MONO}" font-size="11" fill="{MUTED}">less</text>
{legend}
<text x="{legend_x + len(BLUE) * 14 + 2}" y="{gy + 7 * step + 18}" font-family="{MONO}" font-size="11" fill="{MUTED}">more</text></g>
"""
    write("heatmap.svg", svg(W, h, body, ["serif", "serif-i", "mono"],
                             f'Contribution graph: {total_contrib:,} {contrib_word} in the last year'))


if __name__ == "__main__":
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    hero(data)
    activity(data)
    heatmap(data)
