"""Draws the hand-written cards: banner.svg and toolbox.svg. Run after editing the text here."""
from stats import save, text

INK, MUTED, AMBER, BLUE, TEAL, CORAL = "#F0F3F6", "#A9B4C0", "#F2B84B", "#7FB0FF", "#5CC8B0", "#EF7B6C"


def banner():
    main, lines, dots, labels = 284, [], [], []

    def dot(x, y, color, delay):
        dots.append(f'<circle class="fade" style="animation-delay:{delay:.2f}s" cx="{x}" cy="{y}" r="8" fill="#12161C" stroke="{color}" stroke-width="4"/>')

    def line(d, color, delay):
        lines.append(f'<path class="branch" pathLength="100" style="animation-delay:{delay}s" stroke="{color}" d="{d}"/>')

    line(f"M72 {main}H1128", AMBER, .4)
    branches = [("ai", "LangChain, OpenAI, Claude", CORAL, (420, 640, 900)), ("cloud + devops", "AWS, Azure, Terraform, Ansible", "#B79CF2", (560, 800)),
                ("backend", "Python, FastAPI, Docker", TEAL, (620, 850)), ("web", "TypeScript, React, Next.js", BLUE, (720,))]
    for i, (name, stack, color, commits) in enumerate(branches):
        a, b, y, delay = 110 + i * 80, 1100 - i * 48, 548 - i * 66, .7 + i * .22
        line(f"M{a} {main}C{a + 36} {main} {a + 24} {y} {a + 64} {y}H{b - 64}C{b - 24} {y} {b - 36} {main} {b} {main}", color, delay)
        fade = f'class="fade" style="animation-delay:{delay + .5:.2f}s"'
        labels.append(text(name, a + 84, y - 15, 24, color, 700, extra=fade) + text(stack, a + 100 + len(name) * 14.4, y - 15, 24, "#D5DCE3", extra=fade))
        for x in (a + 84, *commits):
            dot(x, y, color, delay + .3 + (x - a) / (b - a))
        dot(a, main, AMBER, .6 + a / 1100)
        dot(b, main, AMBER, .6 + b / 1100)
    save("banner.svg", 608, "Aziz Masmoudi, AI Systems Architect. " + " ".join(f"{n}: {s}." for n, s, *_ in branches),
         [text("Aziz Masmoudi", 64, 142, 104, INK, 700), '<rect class="cursor" x="892" y="64" width="50" height="92" fill="#F2B84B"/>',
          text("AI Systems Architect", 68, 216, 40, AMBER, 700), *lines, *dots, *labels], """
.branch{fill:none;stroke-width:4;stroke-linecap:round;stroke-dasharray:100;animation:branch 1.6s cubic-bezier(.5,0,.2,1) backwards}
.cursor{animation:blink 1.1s steps(1) infinite}
@keyframes branch{from{stroke-dashoffset:100;stroke-opacity:0}1%{stroke-opacity:1}}
@keyframes blink{50%{opacity:0}}""")


def toolbox():
    # Repositories committed to and active in 2026, private ones included. Counted by hand on 2026-12-31.
    langs, repos = [("Python", 13), ("TypeScript", 12), ("JavaScript", 12), ("Docker", 10), ("CSS", 10), ("Shell", 6)], 26
    o = [text(f"Languages across {repos} repos in 2026", 48, 74, 26, INK, 700),
         text("Source: GitHub language detection, Dec 2026", 1152, 74, 15, "#8B97A5", anchor="end")]
    for i, (name, n) in enumerate(langs):
        x, y = 48 + i % 2 * 570, 128 + i // 2 * 44
        color = (BLUE, AMBER, TEAL, CORAL)[i % 4]
        o.append(text(name, x, y, 20, "#D5DCE3"))
        o.append(f'<rect x="{x + 140}" y="{y - 16}" width="330" height="18" rx="3" fill="#1F2731"/>')
        o.append(f'<rect class="bar" style="animation-delay:{.2 + i * .12:.2f}s" x="{x + 140}" y="{y - 16}" width="{330 * n / repos:.0f}" height="18" rx="3" fill="{color}"/>')
        o.append(text(str(n), x + 484, y, 20, INK, 700))
    rows = [("Python", "FastAPI", "LangChain", "Pydantic", "PyTorch", "OpenAI", "Claude", "PostgreSQL", "Neo4j"),
            ("TypeScript", "React", "Next.js", "Tailwind CSS", "Vite", "NestJS", "Electron", "Docker", "GitHub Actions"),
            ("AWS", "Azure", "Terraform", "Kubernetes", "Ansible", "Helm", "Cloudflare", "Caddy", "Nginx", "Traefik")]
    css = ""
    for r, row in enumerate(rows):
        x, y, tiles = 0, 298 + r * 72, []
        for i, name in enumerate(row):
            w = len(name) * 13.2 + 44
            color = (AMBER, TEAL, BLUE, CORAL)[(i + r) % 4]
            tiles.append(f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="54" rx="8" fill="#1A2029" stroke="{color}" stroke-width="2"/>' + text(name, x + 22, y + 35, 22, INK))
            x += w + 16
        one = "".join(tiles)
        o.append(f'<g class="m{r}">{one}<g transform="translate({x:.0f})">{one}</g></g>')
        a, b = (0, -x) if r % 2 == 0 else (-x, 0)
        css += f".m{r}{{animation:m{r} 36s linear infinite}}@keyframes m{r}{{from{{transform:translateX({a:.0f}px)}}to{{transform:translateX({b:.0f}px)}}}}\n"
    save("toolbox.svg", 522, "Languages by repo: " + ", ".join(f"{n} {c}" for n, c in langs) + ". Tools: " + ", ".join(sum(rows, ())), o, css)


if __name__ == "__main__":
    banner()
    toolbox()
