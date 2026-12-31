"""Draws the hand-written cards: banner.svg, system.svg and toolbox.svg. Run after editing the text here."""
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


def system():
    wires, nodes = [], []

    def node(x, y, w, title, sub, color, cls=""):
        nodes.append(f'<rect class="{cls}" x="{x}" y="{y - 44}" width="{w}" height="88" rx="10" fill="#1A2029" stroke="{color}" stroke-width="2.5"/>')
        nodes.append(text(title, x + 16, y - 6, 23, color, 700) + text(sub, x + 16, y + 24, 17, "#D5DCE3"))

    def wire(d, color, *legs):
        wires.append(f'<path fill="none" stroke="#364150" stroke-width="2.5" d="{d}"/>')
        for leg in legs:
            wires.append(f'<circle class="{leg}" r="7" fill="{color}" style="offset-path:path(\'{d}\')"/>')

    wire("M120 252H770", AMBER, "p ask", "p ask2")
    wire("M770 278H120", TEAL, "p answer", "p answer2")
    for y, color in ((125, BLUE), (265, CORAL), (405, TEAL)):
        wire(f"M850 265C905 265 895 {y} 950 {y}", color, "p call", "p result")
    node(48, 265, 124, "You", "a question", INK)
    node(232, 265, 164, "Web app", "Next.js", BLUE)
    node(466, 265, 164, "API", "FastAPI", TEAL)
    node(692, 265, 164, "Agent", "LangChain", AMBER, "think")
    node(950, 125, 200, "Models", "OpenAI, Claude", BLUE)
    node(950, 265, 200, "Tools", "code, search", CORAL)
    node(950, 405, 200, "Data", "PostgreSQL", TEAL)
    box = '<rect x="438" y="162" width="446" height="190" rx="14" fill="none" stroke="#566273" stroke-width="2" stroke-dasharray="7 7"/>'
    save("system.svg", 510, "How an AI system I build fits together: you, web app, API, agent, then models, tools and data, and the answer back.",
         [text("One question, end to end", 48, 74, 26, INK, 700), box, text("Docker", 456, 190, 17, MUTED), *wires, *nodes], '''
.p{offset-rotate:0deg;opacity:0}
.ask,.ask2{animation:ask 7s linear infinite}.answer,.answer2{animation:answer 7s linear infinite}
.call{animation:call 7s ease-in-out infinite}.result{animation:result 7s ease-in-out infinite}
.ask2,.answer2{animation-delay:.18s;fill-opacity:.45}
.think{animation:think 7s infinite}
@keyframes ask{0%{offset-distance:0%;opacity:1}30%{offset-distance:100%;opacity:1}30.1%,100%{offset-distance:100%;opacity:0}}
@keyframes call{0%,32%{offset-distance:0%;opacity:0}32.1%{opacity:1}46%{offset-distance:100%;opacity:1}46.1%,100%{offset-distance:100%;opacity:0}}
@keyframes result{0%,50%{offset-distance:100%;opacity:0}50.1%{opacity:1}64%{offset-distance:0%;opacity:1}64.1%,100%{offset-distance:0%;opacity:0}}
@keyframes answer{0%,67%{offset-distance:0%;opacity:0}67.1%{opacity:1}96%{offset-distance:100%;opacity:1}96.1%,100%{offset-distance:100%;opacity:0}}
@keyframes think{0%,28%,70%,100%{fill:#1A2029}34%,64%{fill:#4A3A1C}}''')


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
    system()
    toolbox()
