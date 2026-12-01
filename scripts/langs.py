"""Generate assets/top-langs.svg from the lines I added in my local git repos.

The public top-langs card only sees public repos; mine are private.
Usage: python scripts/langs.py  (from the Guerr2008 folder, then commit the SVG)
"""
import collections
import pathlib
import subprocess

DOCS = pathlib.Path.home() / "Documents"
REPOS = ["kairios", "coach sportif", "RAG", "Nutrition", "fitness-watch", "atlantic-intelligence",
         "EM-Lyon/EcoBrand", "."]
# No commits in these: count the lines of the files as they are now.
FOLDERS = ["FireDrone/produit", "FireDrone/apprentissage", "traque"]
SKIP = {".git", ".venv", "venv", ".godot", "__pycache__", "node_modules", ".ipynb_checkpoints", "data"}
AUTHOR = r"gudebruyne@yahoo.com\|Guerric\|guerricdebruyne"
LANGS = {  # extension -> (language, GitHub linguist colour)
    "py": ("Python", "#3572A5"), "ipynb": ("Jupyter Notebook", "#DA5B0B"),
    "ts": ("TypeScript", "#3178C6"), "tsx": ("TypeScript", "#3178C6"),
    "html": ("HTML", "#E34C26"), "css": ("CSS", "#663399"),
    "js": ("JavaScript", "#F1E05A"), "mjs": ("JavaScript", "#F1E05A"),
    "sql": ("SQL", "#E38C00"), "mq5": ("MQL5", "#4A76B8"), "sh": ("Shell", "#89E051"),
    "gd": ("GDScript", "#355570"),
}


def count():
    lines = collections.Counter()
    for repo in REPOS:
        if not (DOCS / repo / ".git").exists():
            continue
        out = subprocess.run(["git", "-C", str(DOCS / repo), "log", "--all", "--no-merges", "--numstat",
                              "--format=", f"--author={AUTHOR}"], capture_output=True, text=True,
                             encoding="utf-8", errors="replace").stdout
        for row in out.splitlines():
            parts = row.split("\t")
            if len(parts) == 3 and parts[0].isdigit():
                lang = LANGS.get(parts[2].rsplit(".", 1)[-1].strip('}"'))
                if lang:
                    lines[lang] += int(parts[0])
    for folder in FOLDERS:
        for f in (DOCS / folder).rglob("*"):
            lang = LANGS.get(f.suffix[1:])
            if lang and f.is_file() and not SKIP & set(f.relative_to(DOCS / folder).parts):
                lines[lang] += sum(1 for _ in f.open(encoding="utf-8", errors="replace"))
    return lines


def svg(lines, top=6):
    total = sum(lines.values())
    items = [(name, colour, n / total * 100) for (name, colour), n in lines.most_common(top)]
    bar, x = [], 25.0
    for _, colour, pct in items:
        w = pct / sum(p for *_, p in items) * 250
        bar.append(f'<rect x="{x:.2f}" y="55" width="{w:.2f}" height="8" fill="{colour}"/>')
        x += w
    legend = []
    for i, (name, colour, pct) in enumerate(items):
        lx, ly = 25 + (i % 2) * 140, 85 + (i // 2) * 25
        legend.append(f'<circle cx="{lx + 5}" cy="{ly - 4}" r="5" fill="{colour}"/>'
                      f'<text x="{lx + 15}" y="{ly}" class="t">{name} {pct:.1f}%</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="165" viewBox="0 0 300 165" role="img" aria-label="Most used languages">
<style>.h{{font:600 18px 'Segoe UI',Ubuntu,sans-serif;fill:#F97316}}.t{{font:400 11px 'Segoe UI',Ubuntu,sans-serif;fill:#C9D1D9}}</style>
<rect width="300" height="165" rx="4.5" fill="#0D1117"/>
<text x="25" y="35" class="h">Most Used Languages</text>
<clipPath id="r"><rect x="25" y="55" width="250" height="8" rx="5"/></clipPath>
<g clip-path="url(#r)">{"".join(bar)}</g>
{"".join(legend)}
</svg>
'''


if __name__ == "__main__":
    counts = count()
    assert counts, "no lines found: check REPOS and AUTHOR"
    print(counts.most_common())
    pathlib.Path("assets").mkdir(exist_ok=True)
    pathlib.Path("assets/top-langs.svg").write_text(svg(counts), encoding="utf-8")
