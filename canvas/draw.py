"""Puts a circle into the picture for every follower, with their name."""
import json, os, pathlib, random, re, subprocess, time

ROOT = pathlib.Path(__file__).resolve().parent.parent
COLORS = {"blue": "#2F5BFF", "orange": "#FF5C35", "yellow": "#FFC628", "pink": "#FF9EC7", "green": "#17B26A", "lime": "#C6FF1A", "white": "#FFFFFF"}
STEP = 1.6  # seconds each name stays on screen


def follow(state, followers):
    """A circle stays while its owner follows. The one already there without the flag is mine."""
    ids = {f["id"] for f in followers}
    state["circles"] = [c for c in state["circles"] if not c.get("follower") or c["id"] in ids]
    have = {c["id"] for c in state["circles"]}
    state["circles"] += [
        {"id": f["id"], "login": f["login"], "color": random.Random(f["id"]).choice(list(COLORS)), "follower": True}
        for f in followers if f["id"] not in have
    ]


def names(people, letters):
    """A ring and a name tag for one circle at a time. people: [(x, y, login)]"""
    if not people:
        return ""
    used, tags = set(), ""
    for n, (x, y, login) in enumerate(people):
        text = [ch for ch in "@" + login if ch in letters]
        used.update(text)
        lo = letters[text[0]][1]
        width = sum(letters[ch][0] for ch in text[:-1]) + letters[text[-1]][2] - lo + 28
        left = min(max(x - 24, 12), 846 - 12 - width)
        top = y - 46 if y > 70 else y + 16
        pen, word = left + 14 - lo, ""
        for ch in text:
            word += f'<use href="#c{ord(ch)}" x="{pen:.2f}" y="{top + 22:g}"/>'
            pen += letters[ch][0]
        tags += (f'<g class="who" style="animation-delay:{n * STEP:.1f}s"><circle cx="{x}" cy="{y}" r="9" fill="none" stroke="#fff" stroke-width="2"/>'
                 f'<rect x="{left:.2f}" y="{top:g}" width="{width:.2f}" height="32" rx="16" fill="#fff"/><g fill="#0d1117">{word}</g></g>')
    share = 100 / len(people)
    style = (f".who{{opacity:0;animation:who {STEP * len(people):.1f}s linear infinite}}"
             f"@keyframes who{{0%,{share - .01:.3f}%{{opacity:1}}{share:.3f}%,100%{{opacity:0}}}}")
    defs = "".join(f'<path id="c{ord(ch)}" d="{letters[ch][3]}"/>' for ch in sorted(used))
    return f"<style>{style}</style><defs>{defs}</defs>{tags}"


def render(state, template, letters):
    cells = state["cells"]
    # a full picture starts over: new circles cover the oldest ones
    shown = {i % len(cells): c for i, c in enumerate(state["circles"])}
    dots = ""
    for name, value in COLORS.items():
        d = "".join(f"M{cells[i][0]} {cells[i][1]}h.01" for i, c in shown.items() if c["color"] == name)
        dots += f'<path stroke="{value}" d="{d}"/>' if d else ""
    people = [(*cells[i], c["login"]) for i, c in shown.items()]
    random.shuffle(people)  # names come up in a new order with every picture
    return template.replace("<!--circles-->", dots).replace("</svg>", names(people, letters) + "</svg>")


def save(state):
    """The file name changes every time, otherwise GitHub shows the cached picture for five minutes."""
    folder = ROOT / "canvas"
    # GitHub may still serve an older README for a while, so the pictures it points to have to stay
    for old in sorted(folder.glob("picture-*.svg"))[:-2]:
        old.unlink()
    name = f"picture-{int(time.time())}.svg"
    letters = json.loads((folder / "letters.json").read_text())
    (folder / name).write_text(render(state, (folder / "template.svg").read_text(), letters))
    (folder / "state.json").write_text(json.dumps(state, separators=(",", ":")) + "\n")
    readme = ROOT / "README.md"
    text, found = re.subn(r"canvas/picture-\d+\.svg", f"canvas/{name}", readme.read_text())
    assert found == 1, "README must show the picture exactly once"
    readme.write_text(text)


def run(*command):
    return subprocess.run(command, cwd=ROOT, check=True, capture_output=True, text=True).stdout


def commit():
    # the repository keeps a single commit: every new picture goes into it, under its author's name
    name, email = run("git", "log", "-1", "--format=%an%n%ae").splitlines()
    run("git", "config", "user.name", name)
    run("git", "config", "user.email", email)
    run("git", "add", "-A", "README.md", "canvas")
    run("git", "commit", "--amend", "--no-edit")
    run("git", "push", "--force-with-lease")


def main():
    repo = os.environ["GITHUB_REPOSITORY"]
    state = json.loads((ROOT / "canvas/state.json").read_text())
    before = json.dumps(state)
    lines = run("gh", "api", "--paginate", f"users/{repo.split('/')[0]}/followers", "--jq", ".[] | {id, login}")
    follow(state, [json.loads(line) for line in lines.splitlines()])
    if json.dumps(state) != before:
        save(state)
        commit()


if __name__ == "__main__":
    main()
