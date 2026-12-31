"""Draws stats.svg, rhythm.svg and ranking.svg from the public GitHub contribution calendar. Needs GH_TOKEN."""
import collections, datetime as dt, json, os, re, urllib.request

USER = "azizmass"
FIRST_YEAR = 2022
GLYPHS = json.load(open("glyphs.json"))  # Geist Mono outlines: README images cannot load fonts


def fetch(url, body=None):
    headers = {"User-Agent": "profile-stats"}
    if body:
        headers["Authorization"] = "Bearer " + os.environ["GH_TOKEN"]
    with urllib.request.urlopen(urllib.request.Request(url, body, headers), timeout=30) as r:
        return r.read().decode()


def streaks(counts):
    """(current, longest); a zero today does not end the current streak."""
    best = run = 0
    for c in counts[:-1] if counts[-1] == 0 else counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return run, best


assert streaks([1, 1, 0, 1, 0]) == (1, 2)
assert streaks([1, 0, 0]) == (0, 1)


def tunisia():
    """(username, contributions) for everyone on committers.top's Tunisia list, best first."""
    page = fetch("https://committers.top/tunisia_private")
    rows = [(re.search(r"github\.com/([\w-]+)", r), re.findall(r"<td[^>]*>\s*([\d,]+)\s*</td>", r)) for r in re.findall(r"<tr.*?</tr>", page, re.S)]
    return [(u[1], int(n[-1].replace(",", ""))) for u, n in rows if u and n]


def text(s, x, y, size, fill, weight=400, anchor="start", extra=""):
    k, adv = size / GLYPHS["upem"], GLYPHS["adv"]
    x -= {"start": 0, "end": 1}[anchor] * len(s) * adv * k
    d = "".join(f'<path transform="translate({i * adv})" d="{GLYPHS[str(weight)][c]}"/>' for i, c in enumerate(s) if c != " ")
    return f'<g {extra} fill="{fill}"><g transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})">{d}</g></g>'


def odometer(s, right, y, size):
    k, step = GLYPHS["adv"] * size / GLYPHS["upem"], size * 1.2
    out, x = [], right - len(s) * k
    for i, c in enumerate(s):
        if c.isdigit():
            reel = "".join(text(str(n), x, y - (int(c) - n) * -step, size, "#F2B84B", 700) for n in range(int(c) + 1))
            out.append(f'<g class="reel" style="--r:{int(c) * step:.0f}px;animation-delay:{.3 + i * .15:.2f}s">{reel}</g>')
        else:
            out.append(text(c, x, y, size, "#F2B84B", 700))
        x += k
    return f'<clipPath id="r"><rect x="0" y="{y - size * .86:.0f}" width="1200" height="{size * 1.08:.0f}"/></clipPath><g clip-path="url(#r)">{"".join(out)}</g>'


def mix(t, dark=1.0):
    a, b = (0x4A, 0x36, 0x2C), (0xFF, 0xC4, 0x55)
    return "#" + "".join(f"{int((p + (q - p) * t) * dark):02x}" for p, q in zip(a, b))


def skyline(weeks, top):
    out = []
    for w, days in enumerate(weeks):
        cubes = ""
        for d in days:
            n = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            c = d["contributionCount"]
            t = (c / top) ** .6
            h = 3 + 135 * t if c else 3
            x, y = 150 + w * 17 - n * 13, 190 + w * 6 + n * 7.5
            f = [mix(t, s) for s in (1, .72, .5)] if c else ["#222A34", "#1A2029", "#151A21"]
            # u=(15,5.3) along weeks, v=(-11.5,6.6) along days
            cubes += (f'<path fill="{f[0]}" d="M{x:.1f} {y - h:.1f}l15 5.3l-11.5 6.6l-15-5.3z"/>'
                      f'<path fill="{f[1]}" d="M{x - 11.5:.1f} {y + 6.6 - h:.1f}l15 5.3v{h:.1f}l-15-5.3z"/>'
                      f'<path fill="{f[2]}" d="M{x + 3.5:.1f} {y + 11.9 - h:.1f}l11.5-6.6v{h:.1f}l-11.5 6.6z"/>')
        out.append(f'<g class="rise" style="animation-delay:{w * .03:.2f}s"><g class="wave" style="animation-delay:{3 + w * .045:.2f}s">{cubes}</g></g>')
    return "".join(out)


def save(name, height, label, o, css=""):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 {height}" role="img" aria-labelledby="t"><title id="t">{label}</title>
<style>
.rise{{animation:rise .9s cubic-bezier(.2,1.3,.4,1) backwards}}
.wave{{animation:wave 6s ease-in-out infinite}}
.reel{{animation:reel 2.2s cubic-bezier(.15,.85,.2,1) backwards}}
.bar{{transform-box:fill-box;animation:bar 1.1s cubic-bezier(.2,.8,.2,1) backwards}}
.fade{{animation:fade .7s backwards}}
.line{{fill:none;stroke:#7FB0FF;stroke-width:4;stroke-dasharray:100;animation:draw 2s cubic-bezier(.5,0,.2,1) backwards}}
.run{{opacity:0;animation:run 5s 2.2s ease-in-out infinite}}
@keyframes draw{{from{{stroke-dashoffset:100}}}}
@keyframes run{{0%{{offset-distance:0%;opacity:0}}8%,72%{{opacity:1}}80%,100%{{offset-distance:100%;opacity:0}}}}
@keyframes rise{{from{{opacity:0;transform:translateY(90px)}}}}
@keyframes wave{{0%,16%,100%{{transform:none}}8%{{transform:translateY(-16px)}}}}
@keyframes reel{{from{{transform:translateY(var(--r))}}}}
@keyframes bar{{from{{transform:scaleX(0)}}}}
@keyframes fade{{from{{opacity:0}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="1200" height="{height}" rx="16" fill="#12161C"/>
<clipPath id="card"><rect width="1200" height="{height}" rx="16"/></clipPath><g clip-path="url(#card)">
{chr(10).join(o)}
</g></svg>
'''
    open(name, "w").write(svg)


def rhythm(days, all_time, previous):
    months, weekdays = collections.Counter(), collections.Counter()
    for d in days:
        months[d["date"][:7]] += d["contributionCount"]
        weekdays[dt.date.fromisoformat(d["date"]).weekday()] += d["contributionCount"]
    shown = sorted(months.items())[-12:]
    peak, day_peak = max(months.values()) or 1, max(weekdays.values()) or 1
    top_month = max(shown, key=lambda m: m[1])[0]
    pts = [(84 + i * 52, 330 - 190 * n / peak) for i, (_, n) in enumerate(shown)]
    line = f"M{pts[0][0]} {pts[0][1]:.0f}" + "".join(
        f"C{a + 26} {b:.0f} {c - 26} {d:.0f} {c} {d:.0f}" for (a, b), (c, d) in zip(pts, pts[1:]))
    o = [text("Contributions by month", 72, 76, 24, "#F0F3F6", 700), text("By weekday", 780, 76, 24, "#F0F3F6", 700),
         f'<path class="fade" style="animation-delay:1.4s" fill="#7FB0FF" fill-opacity=".14" d="{line}V330H84Z"/>',
         f'<path class="line" pathLength="100" d="{line}"/>',
         f'<circle class="run" r="9" fill="#F0F3F6" style="offset-path:path(\'{line}\')"/>']
    for i, ((x, y), (m, n)) in enumerate(zip(pts, shown)):
        hot = m == top_month
        name = dt.date.fromisoformat(m + "-01").strftime("%b")
        o.append(f'<circle class="fade" style="animation-delay:{.3 + i * .12:.2f}s" cx="{x}" cy="{y:.0f}" r="{8 if hot else 5}" fill="{"#F2B84B" if hot else "#12161C"}" stroke="{"#F2B84B" if hot else "#7FB0FF"}" stroke-width="3"/>')
        o.append(text(name, x - 16, 364, 18, "#F2B84B" if hot else "#A9B4C0"))
        if hot:
            o.append(text(f"{n:,}", x - 6 * len(f"{n:,}"), y - 20, 20, "#F2B84B", 700))
    for i, name in enumerate(("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")):
        y, n = 128 + i * 39, weekdays[i]
        w = max(4, 210 * n / day_peak)
        o.append(text(name, 780, y, 20, "#A9B4C0"))
        o.append(f'<rect class="bar" style="animation-delay:{.4 + i * .12:.2f}s" x="836" y="{y - 17}" width="{w:.0f}" height="20" rx="3" fill="{"#F2B84B" if n == day_peak else "#EF7B6C"}"/>')
        o.append(text(f"{n:,}", 848 + w, y, 20, "#F0F3F6", 700, extra=f'class="fade" style="animation-delay:{1 + i * .12:.2f}s"'))
    total = sum(d["contributionCount"] for d in days)
    active = sum(d["contributionCount"] > 0 for d in days) or 1
    tiles = [(f"{all_time:,}", f"all time, since {FIRST_YEAR}"), (f"{total / active:.0f}", "per active day"), (f"{peak:,}", "best month")]
    if previous:
        tiles.insert(1, (f"{total / previous:.1f}x", "vs the year before"))
    for i, (n, label) in enumerate(tiles):
        x = 72 + i * 285
        o.append(text(n, x, 458, 52, ("#F2B84B", "#5CC8B0", "#7FB0FF", "#EF7B6C")[i], 700, extra=f'class="fade" style="animation-delay:{1.2 + i * .2:.1f}s"'))
        o.append(text(label, x, 492, 19, "#A9B4C0"))
    label = ", ".join(f"{n} {t}" for n, t in tiles)
    o.append(text(f"Source: GitHub contribution calendar, {dt.date.today()}", 1128, 524, 15, "#8B97A5", anchor="end"))
    save("rhythm.svg", 540, label, o)


# Days with a commit per year at each percentile, read off GitClear's chart of 578,917 developer-years.
GITCLEAR = [(10, 75), (20, 96), (30, 116), (40, 136), (50, 156), (60, 176), (70, 196), (80, 217), (90, 246), (99, 332)]


def ranking(total, days):
    try:
        users = tunisia()
    except OSError as e:
        return print("committers.top unreachable, keeping the last ranking.svg:", e)
    others = [n for user, n in users if user.lower() != USER]
    note = "most active GitHub users" if len(others) < len(users) else "where my count places, not listed yet"
    if len(others) < 100:
        return print("committers.top changed its page, keeping the last ranking.svg")
    place = 1 + sum(n > total for n in others)
    top = min((100 - p for p, d in GITCLEAR if days >= d), default=100)
    o = [text(f"#{place}", 60, 142, 104, "#F2B84B", 700, extra='class="fade"'), text("in Tunisia", 66, 188, 27, "#F0F3F6", 700),
         text(note, 66, 220, 19, "#A9B4C0"),
         text(f"Top {top}%", 640, 142, 104, "#5CC8B0", 700, extra='class="fade" style="animation-delay:.3s"'), text("worldwide", 646, 188, 27, "#F0F3F6", 700),
         text("developers, by active days per year", 646, 220, 19, "#A9B4C0")]
    ladder = sorted(others + [total], reverse=True)[:80]
    for i, n in enumerate(ladder):
        h, me = 170 * n / ladder[0], i == place - 1
        o.append(f'<rect class="up{" me" if me else ""}" style="animation-delay:{i * .015:.2f}s" x="{66 + i * 6.1:.1f}" y="{430 - h:.0f}" width="{8 if me else 4.2}" height="{h:.0f}" rx="1.5" fill="{"#F2B84B" if me else "#3A4757"}"/>')
    o.append(text("me", 66 + (place - 1) * 6.1 - 8, 430 - 170 * total / ladder[0] - 12, 20, "#F2B84B", 700))
    bars = sorted(GITCLEAR + [("me", days)], key=lambda b: b[1])
    for i, (p, d) in enumerate(bars):
        h, me = 170 * d / max(332, days), p == "me"
        x = 646 + i * 44
        o.append(f'<rect class="up{" me" if me else ""}" style="animation-delay:{.4 + i * .07:.2f}s" x="{x}" y="{430 - h:.0f}" width="34" height="{h:.0f}" rx="3" fill="{"#5CC8B0" if me else "#3A4757"}"/>')
        o.append(text(str(p), x + 5, 454, 17, "#5CC8B0" if me else "#A9B4C0", 700 if me else 400))
        if me:
            o.append(text(str(d), x + 1, 430 - h - 10, 18, "#5CC8B0", 700))
    o += [text("top 80 of the list", 66, 454, 17, "#A9B4C0"), text("Source: committers.top", 66, 492, 16, "#8B97A5"),
          text("percentile. Source: GitClear, 578,917 developer-years", 646, 492, 16, "#8B97A5")]
    save("ranking.svg", 520, f"My contributions place #{place} on the committers.top list of most active GitHub users in Tunisia. {days} days coding in a year is in the top {top}% of developers worldwide in GitClear's study.", o, """
.up{transform-box:fill-box;transform-origin:bottom;animation:grow .9s cubic-bezier(.2,.9,.3,1) backwards}
.me{animation:grow .9s cubic-bezier(.2,.9,.3,1) backwards,glow 2.4s 2s ease-in-out infinite}
@keyframes grow{from{transform:scaleY(0)}}
@keyframes glow{50%{opacity:.45}}""")


def main():
    today = dt.datetime.now(dt.timezone.utc)
    this_year = today.year
    before = [(today - dt.timedelta(days=n)).strftime("%Y-%m-%dT%H:%M:%SZ") for n in (730, 366)]
    cal = "contributionCalendar{totalContributions"
    years = " ".join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{{cal}}}}}' for y in range(FIRST_YEAR, this_year + 1))
    q = f'{{user(login:"{USER}"){{{years} before:contributionsCollection(from:"{before[0]}",to:"{before[1]}"){{{cal}}}}} now:contributionsCollection{{{cal} weeks{{contributionDays{{date contributionCount}}}}}}}}}}}}'
    res = json.loads(fetch("https://api.github.com/graphql", json.dumps({"query": q}).encode()))
    if res.get("errors"):
        raise SystemExit(res["errors"])
    user = res["data"]["user"]
    now = user["now"]["contributionCalendar"]
    weeks = [w["contributionDays"] for w in now["weeks"]]
    counts = [d["contributionCount"] for w in weeks for d in w]
    current, longest = streaks(counts)
    total = f'{now["totalContributions"]:,}'
    active = sum(c > 0 for c in counts)

    o = [skyline(weeks, max(counts) or 1), odometer(total, 1132, 142, 118)]
    o.append(text("contributions in the last year", 1128, 186, 24, "#D5DCE3", anchor="end"))

    shown = [(y, user[f"y{y}"]["contributionCalendar"]["totalContributions"]) for y in range(FIRST_YEAR, this_year + 1)][-5:]
    peak = max(n for _, n in shown) or 1
    for i, (y, n) in enumerate(shown):
        yy, w = 516 + i * 36, max(4, 250 * n / peak)
        o.append(text(str(y), 72, yy, 20, "#A9B4C0"))
        o.append(f'<rect class="bar" style="animation-delay:{1 + i * .18:.2f}s" x="136" y="{yy - 16}" width="{w:.0f}" height="18" rx="3" fill="#5CC8B0"/>')
        o.append(text(f"{n:,}", 148 + w, yy, 20, "#F0F3F6", 700, extra=f'class="fade" style="animation-delay:{1.6 + i * .18:.2f}s"'))

    tiles = [(active, "active days"), (longest, "longest streak"), (max(counts), "best day")]
    if current >= 7:
        tiles[2] = (current, "current streak")
    for i, (n, label) in enumerate(tiles):
        x = 560 + i * 205
        o.append(text(str(n), x, 628, 56, ("#7FB0FF", "#EF7B6C", "#F2B84B")[i], 700, extra=f'class="fade" style="animation-delay:{1.4 + i * .2:.1f}s"'))
        o.append(text(label, x, 660, 19, "#A9B4C0"))

    label = f"{total} contributions in the last year, {active} active days, longest streak {longest} days, best day {max(counts)}. " + ", ".join(f"{y}: {n:,}" for y, n in shown)
    o.append(text(f"Source: GitHub contribution calendar, {dt.date.today()}", 1128, 692, 15, "#8B97A5", anchor="end"))
    save("stats.svg", 710, label, o)
    all_time = sum(user[f"y{y}"]["contributionCalendar"]["totalContributions"] for y in range(FIRST_YEAR, this_year + 1))
    ranking(now["totalContributions"], active)
    rhythm([d for w in weeks for d in w], all_time, user["before"]["contributionCalendar"]["totalContributions"])
    print(label)


if __name__ == "__main__":
    main()
