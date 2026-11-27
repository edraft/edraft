#!/usr/bin/env python3
"""Erzeugt die Profil-Grafiken im Stil von sh-edraft.de (nur Standardbibliothek).

    python3 scripts/generate.py [weiteres-ziel-repo ...]

Schreibt nach assets/ und kopiert die Dateien in jedes weitere Repo (z. B. Gitea .profile).
Terminal- und Link-Texte stehen unten in PROFILE und LINKS, alle übrigen Inhalte in readme.py.
Farben, Känguru, Icons und Logos entsprechen der Webseite.
"""

import base64
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FONT = ("ui-monospace, 'JetBrains Mono', 'Fira Code', 'Cascadia Code', Menlo, Consolas, "
        "'DejaVu Sans Mono', 'Liberation Mono', monospace")

THEMES = {
    "dark": {
        "text": "#ffffff", "dim": "#94a3b8", "accent": "#ef9d0d", "accent2": "#b76f00",
        "window": "#111827", "border": "#525767", "pill": "#374151",
        "sections": {4: "#5ac8fa", 2: "#1ea97c", 5: "#c678dd"},
    },
    "light": {
        "text": "#1f2937", "dim": "#64748b", "accent": "#b76f00", "accent2": "#b76f00",
        "window": "#ffffff", "border": "#cbd5e1", "pill": "#e2e8f0",
        "sections": {4: "#0b6fc2", 2: "#0f8f66", 5: "#8e3fae"},
    },
}
PALETTE = ["#2b2b2b", "#ff5252", "#1ea97c", "#ffc107", "#5ac8fa", "#c678dd", "#56d4c0", "#e6e6e6"]

KANGAROO = [
    "           ((",
    "           ( `)",
    "           ; / ,",
    "          /  \\/",
    "         /  |",
    "        /  ~/",
    "       / )  )",
    "   ___// | /",
    "   `--'  \\_~-,",
]

PROFILE = [
    ("PROFILE", 4, [
        ("Name", "Sven Heidemann"),
        ("Role", "Full stack engineer & administrator"),
        ("Location", "Germany"),
        ("Languages", "C#, Python, Java/TypeScript, SCSS & SQL"),
        ("Frameworks", ".NET, Angular, React, Discord.py"),
        ("Skills", "Linux & network administration, Docker, MSSQL, PostgreSQL, web design, WordPress"),
    ]),
    ("WORK", 2, [
        ("Day job", "Full-stack developer at 123erfasst, since 2022"),
        ("Volunteer", "Founder & admin of Taverne der Welten"),
    ]),
    ("MISC", 5, [
        ("Web", "sh-edraft.de"),
        ("Git", "git.sh-edraft.de/edraft"),
        ("GitHub", "github.com/edraft"),
        ("Hobbies", "Gaming & airsoft"),
        ("Shell", "edraft-sh 2.0"),
    ]),
]

# Dateiname -> (Beschriftung, hervorgehoben)
LINKS = {
    "web": ("sh-edraft.de", True),
    "git": ("git.sh-edraft.de", False),
    "github": ("GitHub", False),
    "discord": ("Discord", False),
    "linkedin": ("LinkedIn", False),
    "xing": ("XING", False),
    "mail": ("E-Mail", False),
}

SANS = "ui-sans-serif, system-ui, -apple-system, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"

# Strich-Icons der Projekt-Sektion (web/src/app/projects/icon.ts)
ICONS = {
    "bot": '<rect x="3" y="11" width="18" height="10" rx="2"/><circle cx="12" cy="5" r="2"/><path d="M12 7v4M8 16h.01M16 16h.01"/>',
    "box": '<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3.3 7L12 12l8.7-5M12 22V12"/>',
    "terminal": '<path d="M4 17l6-6-6-6M12 19h8"/>',
    "layout": '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/>',
    "activity": '<path d="M22 12h-4l-3 9L9 3l-3 9H2"/>',
    "shield": '<path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>',
    "globe": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15 15 0 0 1 0 20M12 2a15 15 0 0 0 0 20"/>',
    "gamepad": '<path d="M6 12h4M8 10v4M15 13h.01M18 11h.01"/><rect x="2" y="6" width="20" height="12" rx="2"/>',
    "database": '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5v14c0 1.7 4 3 9 3s9-1.3 9-3V5M3 12c0 1.7 4 3 9 3s9-1.3 9-3"/>',
    "cpu": '<rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/>',
}

CHIPS = {"private": "PRIVATE", "volunteer": "VOLUNTEER"}

# Datei in scripts/logos -> fester Grund, wenn das Logo nur auf hell bzw. dunkel lesbar ist
LOGOS = {
    "123erfasst.png": None, "taverne.png": "dark", "maxlan.png": None, "headless-bigband.png": "dark",
    "area49.svg": "dark", "objektpflege-haren.png": None, "lucon-systems.png": None, "bbs-meppen": None,
}

CW, LH, FS = 8.4, 21, 14          # Zeichenbreite, Zeilenhöhe, Schriftgröße
ART_COLS, GAP, KW, VW = 26, 2, 15, 47
PAD, MARGIN = 20, 28              # Innenabstand Fenster, Rand zum Foto


def wrap(text, width):
    lines, cur = [], ""
    for word in text.split(" "):
        if cur and len(cur) + 1 + len(word) > width:
            lines.append(cur)
            cur = word
        else:
            cur = f"{cur} {word}" if cur else word
    return lines + [cur]


def text(x, y, content, fill, bold=False, size=FS, cw=CW):
    """Ein Segment mit fester Breite, damit die Rahmen mit jeder Monospace-Schrift passen."""
    if not content.strip():
        return ""
    lead = len(content) - len(content.lstrip(" "))
    content = content.strip(" ")
    weight = ' font-weight="700"' if bold else ""
    return (f'<text x="{x + lead * cw:.1f}" y="{y:.1f}" fill="{fill}" font-size="{size}"{weight} '
            f'textLength="{len(content) * cw:.1f}" lengthAdjust="spacingAndGlyphs" '
            f'xml:space="preserve">{escape(content)}</text>')


def prompt(x, y, command, c):
    parts = [("guest@sh-edraft ", c["accent"]), ("~ ", c["accent2"]), ("$ ", c["accent"]), (command, c["text"])]
    out = []
    for content, fill in parts:
        out.append(text(x, y, content, fill))
        x += len(content) * CW
    return "".join(out), x


def info_lines(c):
    """Liste von Zeilen, jede eine Liste aus (Text, Farbe, fett)."""
    width = KW + VW
    lines = [
        [("sven.heidemann", c["accent"], True), ("@", c["dim"], False), ("sh-edraft.de", c["accent"], True)],
        [("═" * width, c["accent"], True)],
        [],
    ]
    for title, color, items in PROFILE:
        col = c["sections"][color]
        lines.append([(f"╔═ {title} " + "═" * (width - len(title) - 5) + "╗", col, True)])
        for i, (label, value) in enumerate(items):
            last = i == len(items) - 1
            for j, part in enumerate(wrap(value, VW)):
                if j == 0:
                    key = f"{'╚' if last else '╠'}-{label}:"
                else:
                    key = "" if last else "║"
                lines.append([(key.ljust(KW), col, True), (part, c["text"], False)])
        lines.append([])
    return lines


def terminal(theme):
    c = THEMES[theme]
    lines = info_lines(c)
    cols = ART_COLS + GAP + KW + VW
    win_w = cols * CW + 2 * PAD
    rows = len(lines) + 2          # Info, Farbblöcke, Prompt (wie auf der Webseite ohne "info" davor)
    win_h = rows * LH + 2 * PAD + 14
    w, h = win_w + 2 * MARGIN, win_h + 2 * MARGIN
    x0, y0 = MARGIN + PAD, MARGIN + PAD
    base = lambda row: y0 + row * LH + 15

    body = []

    info_x = x0 + (ART_COLS + GAP) * CW
    for row, line in enumerate(lines):
        x = info_x
        for content, fill, bold in line:
            body.append(text(x, base(row), content, fill, bold))
            x += len(content) * CW

    blocks_row = len(lines)
    for i, color in enumerate(PALETTE):
        body.append(f'<rect x="{info_x + i * 3 * CW:.1f}" y="{base(blocks_row) - 13:.1f}" '
                    f'width="{3 * CW + 0.3:.1f}" height="16" fill="{color}"/>')

    art_size, art_cw, art_lh = 24, 14.4, 29
    art_w = max(map(len, KANGAROO)) * art_cw
    art_x = x0 + (ART_COLS * CW - art_w) / 2
    art_y = base(0) +(len(lines) * LH - len(KANGAROO) * art_lh) / 2 + 14
    for i, line in enumerate(KANGAROO):
        body.append(text(art_x, art_y + i * art_lh, line, c["accent"], size=art_size, cw=art_cw))

    last, end_x = prompt(x0, base(blocks_row + 1) + 14, "", c)
    body.append(last)
    body.append(f'<rect class="cursor" x="{end_x:.1f}" y="{base(blocks_row + 1) + 1:.1f}" '
                f'width="{CW}" height="16" fill="{c["text"]}"/>')

    bg = base64.b64encode((ROOT / "scripts" / "bg.jpg").read_bytes()).decode()
    label = "Sven Heidemann (edraft): " + "; ".join(
        f"{k}: {v}" for _, _, items in PROFILE for k, v in items)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" role="img" aria-label="{escape(label)}">
<style>text{{font-family:{FONT};white-space:pre}}.cursor{{animation:blink 1.1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}@media (prefers-reduced-motion:reduce){{.cursor{{animation:none}}}}</style>
<defs><clipPath id="frame"><rect width="{w:.0f}" height="{h:.0f}" rx="14"/></clipPath></defs>
<g clip-path="url(#frame)"><image href="data:image/jpeg;base64,{bg}" width="{w:.0f}" height="{h:.0f}" preserveAspectRatio="xMidYMid slice"/></g>
<rect x="{MARGIN}" y="{MARGIN}" width="{win_w:.1f}" height="{win_h:.1f}" rx="12" fill="{c["window"]}" fill-opacity="0.9" stroke="{c["border"]}"/>
{"".join(body)}
</svg>
'''


def pill(theme, label, hot):
    c = THEMES[theme]
    cw, h = 7.8, 28
    w = len(label) * cw + 28
    if hot:
        fill, color = THEMES["dark"]["accent"], "#111827"
    else:
        fill, color = c["pill"], c["text"]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w:.0f}" height="{h}" viewBox="0 0 {w:.0f} {h}" '
            f'role="img" aria-label="{escape(label)}"><style>text{{font-family:{FONT}}}</style>'
            f'<rect width="{w:.0f}" height="{h}" rx="14" fill="{fill}"/>'
            f'{text(14, 18.5, label, color, bold=hot, size=13, cw=cw)}</svg>\n')


def icon(theme, name):
    c = THEMES[theme]
    tile = "#1f2937" if theme == "dark" else "#f1f5f9"
    stroke = "#ef9d0d" if theme == "dark" else "#d98c0b"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="42" height="42" viewBox="0 0 42 42">'
            f'<rect x=".5" y=".5" width="41" height="41" rx="8" fill="{tile}" stroke="{c["border"]}"/>'
            f'<g transform="translate(8 8) scale(1.083)" fill="none" stroke="{stroke}" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g></svg>\n')


def chip(theme, label):
    color = THEMES[theme]["accent"]
    w = len(label) * 7 + 18
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="18" viewBox="0 0 {w} 18" role="img" '
            f'aria-label="{label.lower()}"><rect x=".5" y=".5" width="{w - 1}" height="17" rx="8.5" fill="none" '
            f'stroke="{color}"/><text x="{w / 2}" y="12.5" text-anchor="middle" textLength="{w - 18}" '
            f'lengthAdjust="spacingAndGlyphs" font-family="{SANS}" font-size="10" font-weight="600" '
            f'fill="{color}">{label}</text></svg>\n')


def logo(theme, file, ground):
    c = THEMES[ground or theme]
    w, h = 220, 110
    source = ROOT / "scripts" / "logos" / file
    # "<name>-dark.png": Variante mit heller Schrift für den dunklen Grund
    variant = source.with_name(f"{source.stem}-dark{source.suffix}")
    if (ground or theme) == "dark" and variant.exists():
        source = variant
    if source.exists():
        mime = "image/svg+xml" if file.endswith(".svg") else "image/png"
        data = base64.b64encode(source.read_bytes()).decode()
        inner = (f'<image href="data:{mime};base64,{data}" x="24" y="16" width="{w - 48}" height="{h - 32}" '
                 f'preserveAspectRatio="xMidYMid meet"/>')
    else:  # ohne Logo: Name als Schriftzug, wie auf der Webseite
        inner = (f'<text x="{w / 2}" y="{h / 2 + 6}" text-anchor="middle" font-family="{SANS}" font-size="18" '
                 f'font-weight="700" fill="{c["text"]}">BBS Meppen</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="11" fill="{c["window"]}" '
            f'stroke="{c["border"]}"/>{inner}</svg>\n')


def main():
    files = {}
    for theme in THEMES:
        files[f"terminal-{theme}.svg"] = terminal(theme)
        for key, (label, hot) in LINKS.items():
            files[f"link-{key}-{theme}.svg"] = pill(theme, label, hot)
        for name in ICONS:
            files[f"icon-{name}-{theme}.svg"] = icon(theme, name)
        for key, label in CHIPS.items():
            files[f"chip-{key}-{theme}.svg"] = chip(theme, label)
        for file, ground in LOGOS.items():
            files[f"logo-{Path(file).stem}-{theme}.svg"] = logo(theme, file, ground)
    for repo in [ROOT, *map(Path, sys.argv[1:])]:
        out = repo / "assets"
        out.mkdir(parents=True, exist_ok=True)
        # Nur GitHub wechselt per <picture> das Farbschema, weitere Ziele brauchen nur "dark".
        wanted = {n: v for n, v in files.items() if repo == ROOT or n.endswith("-dark.svg")}
        for name, content in wanted.items():
            (out / name).write_text(content, encoding="utf-8")
        print(f"{len(wanted)} Dateien -> {out}")


if __name__ == "__main__":
    main()
