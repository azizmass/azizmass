"""Draws stats.svg from the public GitHub contribution calendar. Needs GH_TOKEN."""
import datetime as dt, json, os, re, urllib.request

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


def rank():
    """Place on committers.top's Tunisia list, or None when not listed or unreachable."""
    try:
        page = fetch("https://committers.top/tunisia_private")
    except OSError:
        return None
    for row in re.findall(r"<tr.*?</tr>", page, re.S):
        if re.search(rf"github\.com/{USER}\b", row, re.I):
            return int(re.search(r"(\d+)\.", re.sub(r"<[^>]+>", " ", row))[1])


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


def main():
    this_year = dt.datetime.now(dt.timezone.utc).year
    cal = "contributionCalendar{totalContributions"
    years = " ".join(f'y{y}:contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z"){{{cal}}}}}' for y in range(FIRST_YEAR, this_year + 1))
    q = f'{{user(login:"{USER}"){{{years} now:contributionsCollection{{{cal} weeks{{contributionDays{{date contributionCount}}}}}}}}}}}}'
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
    place = rank()
    if place:
        o.append(text(f"#{place} in Tunisia on committers.top", 1128, 224, 22, "#5CC8B0", 700, "end", 'class="fade"'))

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
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 710" role="img" aria-labelledby="t"><title id="t">{label}</title>
<style>
.rise{{animation:rise .9s cubic-bezier(.2,1.3,.4,1) backwards}}
.wave{{animation:wave 6s ease-in-out infinite}}
.reel{{animation:reel 2.2s cubic-bezier(.15,.85,.2,1) backwards}}
.bar{{transform-box:fill-box;animation:bar 1.1s cubic-bezier(.2,.8,.2,1) backwards}}
.fade{{animation:fade .7s backwards}}
@keyframes rise{{from{{opacity:0;transform:translateY(90px)}}}}
@keyframes wave{{0%,16%,100%{{transform:none}}8%{{transform:translateY(-16px)}}}}
@keyframes reel{{from{{transform:translateY(var(--r))}}}}
@keyframes bar{{from{{transform:scaleX(0)}}}}
@keyframes fade{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="1200" height="710" rx="16" fill="#12161C"/>
{chr(10).join(o)}
</svg>
'''
    open("stats.svg", "w").write(svg)
    print(label, "| rank:", place)


if __name__ == "__main__":
    main()
