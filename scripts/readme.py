#!/usr/bin/env python3
"""Baut das README für GitHub und Gitea (nur Standardbibliothek).

    python3 scripts/readme.py [gitea-profile-repo]

Beide Profile haben denselben Inhalt, nur verlinkt jedes auf das jeweils andere. Aufbau wie die Webseite: Terminal, Tätigkeiten, Projekte.
Nur Organisations- und öffentliche Repos eintragen, nie private Repos unter edraft/.
"""

import sys
from hashlib import sha1
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GIT = "https://git.sh-edraft.de"
ORG = f"{GIT}/sh-edraft.de"
TDW = f"{GIT}/Taverne-der-Welten"
ME = f"{GIT}/edraft"

LINKS = {
    "web": ("https://sh-edraft.de", "sh-edraft.de"),
    "git": (ME, "git.sh-edraft.de"),
    "github": ("https://github.com/edraft", "GitHub"),
    "discord": ("https://r.sh-edraft.de/discord", "Discord"),
    "linkedin": ("https://www.linkedin.com/in/sven-heidemann/", "LinkedIn"),
    "xing": ("https://www.xing.com/profile/Sven_Heidemann15", "XING"),
    "mail": ("mailto:sven.heidemann@sh-edraft.de", "E-Mail"),
}

ALT = ("Terminal: Sven Heidemann (edraft), full stack engineer and administrator from Germany. "
       "C#, Python, Java/TypeScript, SCSS, SQL. .NET, Angular, React, Discord.py.")

# (Name, URL, Logo, Ehrenamt, Rolle, Zeitraum, Beschreibung)
CURRENT = [
    ("123erfasst", "https://123erfasst.de/", "123erfasst", False,
     "Full-stack developer", "since Aug 2022", ""),
    ("Taverne der Welten", "https://taverne-der-welten.de/", "taverne", True,
     "Founder & administrator", "since Jun 2026",
     "Organization, infrastructure administration and development of custom solutions such as the quiz panel."),
]
FORMER = [
    ("Maxlan e.V.", "https://www.maxlan.de/", "maxlan", True,
     "Organizer, administrator & full-stack developer", "2018 – Sep 2025",
     "Technical and organizational support for LAN events."),
    ("Bigband Headless e.V.", "http://headless-bigband.de/", "headless-bigband", True,
     "Web designer", "Nov 2019 – Feb 2025",
     "Modernized the band’s web presence and optimized internal processes via network infrastructure."),
    ("Area49", "https://www.area49-shop.de/", "area49", True,
     "Full-stack developer & network administrator", "Sep 2023 – Nov 2024",
     "Digitized internal processes and simplified event operations."),
    ("Objektpflege Haren", "https://objektpflege-haren.de/", "objektpflege-haren", True,
     "Web designer & administrator", "Sep 2023 – Nov 2024", ""),
    ("Lucon Systems", "https://lucon-systems.de/", "lucon-systems", False,
     "Apprenticeship as IT specialist for application development", "2019 – 2022", ""),
    ("BBS Meppen", "https://www.bbs-meppen.de/", "bbs-meppen", False,
     "Training as information technology assistant", "2017 – 2019", ""),
]

# (Icon, [(Name, URL)], privat, Beschreibung, Technologien)
PROJECTS = [
    ("bot", [("Discord Bot Platform", f"{ORG}/discord_bot")], True,
     "The platform behind my community: Discord bot, GraphQL API and web dashboard. Moderation with strikes, "
     "tickets, watchlist and audit log, levels and achievements, auto roles, calendars, reminders, reports and "
     "mini games. A Minecraft plugin and a Garry's Mod addon connect game servers for whitelisting and playtime "
     "tracking, and a separate service adds AI features.",
     ["C#", ".NET 10", "NetCord", "GraphQL (Hot Chocolate)", "EF Core", "PostgreSQL", "Angular", "PrimeNG",
      "Keycloak", "Kotlin", "Lua", "OpenAI"]),
    ("box", [("app-core", f"{ORG}/app-core")], True,
     "The shared foundation of my web apps: .NET libraries for authentication, permissions, configuration, "
     "database, GraphQL, notifications including Web Push, translations and data seeding, plus a matching "
     "Angular library with ready-made pages and components. The bot platform, LAN Maestro, the quiz panel, the "
     "license server and Open Redirect are built on it.",
     ["C#", ".NET 10", "GraphQL (Hot Chocolate)", "EF Core", "PostgreSQL", "Angular 21", "PrimeNG",
      "Tailwind CSS", "Keycloak"]),
    ("terminal", [("CPL – Common Python Library", f"{ORG}/cpl")], True,
     "A modular application framework for Python with dependency injection and an application host. Separate "
     "packages cover CLI, REST API, GraphQL, authentication, database access, mail and translations.",
     ["Python", "Starlette", "Strawberry GraphQL", "PostgreSQL", "MySQL", "Keycloak"]),
    ("layout", [("LAN Maestro", f"{ORG}/lan-maestro")], True,
     "Runs LAN parties and tournaments: news, events with participants, payments and check-in, IP list, "
     "tournaments with brackets and live match control.",
     ["C#", ".NET 10", "GraphQL", "PostgreSQL", "Angular 21", "Keycloak"]),
    ("activity", [("Quiz Panel", f"{TDW}/quiz-panel")], True,
     "Live quiz shows for the Taverne der Welten. Players sign in with Discord, join by code and buzz or answer "
     "in real time. Buzzer, free text, multiple choice and estimation questions, a Jeopardy format and audio, "
     "video or YouTube clips played in sync for everyone.",
     ["C#", ".NET", "GraphQL Subscriptions", "PostgreSQL", "Angular 21", "Discord OAuth"]),
    ("shield", [("License Server", f"{ORG}/license-server")], True,
     "Manages customers, products, features, license contracts and devices, with validation libraries for .NET "
     "and Python so applications can check their license.",
     ["C#", ".NET", "Python", "GraphQL", "PostgreSQL", "Angular", "Keycloak"]),
    ("globe", [("Open Redirect", f"{ORG}/open-redirect")], True,
     "Short links and redirects for multiple domains: a management web app with groups and history, and a "
     "separate cached redirector service that picks up changes straight from the database.",
     ["C#", ".NET", "GraphQL", "PostgreSQL", "Angular", "Keycloak"]),
]

MORE = [
    ("gamepad", [("Minecraft Guilds", f"{TDW}/minecraft-guilds"),
                 ("Properties", f"{TDW}/minecraft-properties"),
                 ("Dynamic Distance", f"{TDW}/minecraft-dynamic-distance")], True,
     "Plugins for the community server: guilds, land plots drawn directly in the BlueMap web map, and view and "
     "simulation distance that adjust themselves to the server load.",
     ["Kotlin", "Paper", "SQLite", "BlueMap"]),
    ("globe", [("Taverne der Welten website", f"{TDW}/taverne-der-welten-web")], True,
     "Community website with an admin area for events, rules, team and users.",
     ["Python", "FastAPI", "PostgreSQL", "Tailwind CSS"]),
    ("database", [("Pelican off-site backup", f"{ORG}/pelican-off-backup")], True,
     "Pulls the backups of all game server nodes to a local NAS, verifies checksums, applies retention rules "
     "and reports failures.",
     ["Python", "rsync", "SSH", "SQLite", "systemd"]),
    ("activity", [("Pelican Discord monitor", f"{ORG}/pelican-monitor")], True,
     "Panel plugin that posts to Discord when a game server goes down or reaches its CPU, memory or disk limits.",
     ["PHP", "Pelican", "Discord Webhooks"]),
    ("cpu", [("AI Labs: aidispatch", f"{ORG}/ai-labs")], True,
     "A dispatcher that moves Gitea issues through a label-driven pipeline of AI agents for development, test "
     "and QA, with Discord as the chat interface.",
     ["Python", "Claude Code", "Gitea API", "SQLite", "Discord"]),
]

PUBLIC = [
    ("Docker images", [("docker-unturned", f"{ORG}/docker-unturned"),
                       ("docker-garrysmod", f"{ORG}/docker-garrysmod")]),
    ("Game servers", [("pelican-eggs", f"{ME}/pelican-eggs")]),
    ("OpenComputers (Lua)", [("ocnet", f"{ME}/ocnet"), ("rsh", "https://github.com/edraft/rsh"),
                             ("edt", f"{ME}/edt"), ("mc-oc-programs", f"{ME}/mc-oc-programs")]),
    ("Tools & experiments", [("tm-yt-shorts-remover", f"{ME}/tm-yt-shorts-remover"),
                             ("cclang", f"{ME}/cclang"), ("py_to_uxf", f"{ME}/py_to_uxf")]),
]


class Page:
    def __init__(self, repo, themed):
        self.repo = repo
        self.themed = themed  # GitHub wählt per <picture> hell/dunkel; Gitea bekommt immer "dark"

    def src(self, file):
        """Inhalts-Hash an der URL: Gitea liegt hinter Cloudflare, das Bilder sonst 6 Stunden alt ausliefert."""
        digest = sha1((self.repo / "assets" / file).read_bytes()).hexdigest()[:8]
        return f"assets/{file}?v={digest}"

    def image(self, name, alt, extra=""):
        img = f'<img src="{self.src(f"{name}-dark.svg")}" alt="{escape(alt)}"{extra}>'
        if not self.themed:
            return img
        return (f'<picture><source media="(prefers-color-scheme: light)" srcset="{self.src(f"{name}-light.svg")}">'
                f'{img}</picture>')

    def tile(self, item, width):
        name, url, logo, volunteer, role, period, desc = item
        out = [f'<td width="{width}" align="center" valign="top">',
               f'<a href="{url}">{self.image(f"logo-{logo}", name, " width=\"220\"")}</a><br>',
               f'<b><a href="{url}">{escape(name)}</a></b>']
        if volunteer:
            out.append(f'<br>{self.image("chip-volunteer", "volunteer", " height=\"18\"")}')
        out.append(f'<br><sub><b>{escape(role)}</b><br>{escape(period)}</sub>')
        if desc:
            out.append(f'<br><sub>{escape(desc)}</sub>')
        return "\n".join(out + ["</td>"])

    def tiles(self, items, columns):
        rows = [items[i:i + columns] for i in range(0, len(items), columns)]
        # Pixel statt Prozent: GitHub-Tabellen sind nur so breit wie ihr Inhalt, 846 px = volle Profilbreite
        width = 846 // columns
        body = "\n".join("<tr>\n" + "\n".join(self.tile(i, width) for i in row) + "\n</tr>" for row in rows)
        return f"<table>\n{body}\n</table>"

    def projects(self, items):
        rows = []
        for icon, repos, private, desc, tech in items:
            title = " · ".join(f'<a href="{url}">{escape(name)}</a>' for name, url in repos)
            chip = " " + self.image("chip-private", "private", " height=\"18\"") if private else ""
            tags = " ".join(f"<code>{escape(t)}</code>" for t in tech)
            rows.append(f'<tr>\n<td width="66" align="center" valign="top">'
                        f'{self.image(f"icon-{icon}", "", " width=\"42\"")}</td>\n'
                        f'<td valign="top"><b>{title}</b>{chip}<br>\n{escape(desc)}<br>\n{tags}</td>\n</tr>')
        return "<table>\n" + "\n".join(rows) + "\n</table>"

    def render(self):
        # Kein Link auf sich selbst: GitHub verweist auf Gitea, Gitea auf GitHub
        own, other = ("github", "git") if self.themed else ("git", "github")
        pills = "\n".join(f'  <a href="{url}">{self.image(f"link-{key}", alt, " height=\"28\"")}</a>'
                          for key, (url, alt) in LINKS.items() if key != own)
        url = LINKS[other][0]
        intro = "Most of my code lives on my own Gitea" if self.themed else "You can also find me on GitHub"
        crosslink = f'{intro}: <a href="{url}"><b>{url.removeprefix("https://")}</b></a>'
        where = f"on [my Gitea]({ME})" if self.themed else "here"
        public = "\n".join(f"- **{group}:** " + " · ".join(f"[{n}]({u})" for n, u in repos)
                           for group, repos in PUBLIC)
        return f'''<p align="center">
  <a href="https://sh-edraft.de">{self.image("terminal", ALT, " width=\"852\"")}</a>
</p>

<p align="center">
{pills}
</p>

<p align="center">{crosslink}</p>

<h2 align="center">Activities</h2>

#### Current

{self.tiles(CURRENT, 2)}

#### Former

{self.tiles(FORMER, 3)}

<h2 align="center">Projects</h2>

The biggest ones live in private repositories {where}, so their links need access.

{self.projects(PROJECTS)}

#### More

{self.projects(MORE)}

#### Public repositories

{public}
'''


def main():
    (ROOT / "README.md").write_text(Page(ROOT, True).render(), encoding="utf-8")
    if len(sys.argv) > 1:
        gitea = Path(sys.argv[1])
        (gitea / "README.md").write_text(Page(gitea, False).render(), encoding="utf-8")


if __name__ == "__main__":
    main()
