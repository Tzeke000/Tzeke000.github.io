"""Build every page of the site: the shared head, menu and footer around the bodies in _pages/.

Edit _pages/NAME.html (first line: title | description | share picture), never the finished NAME.html.
Run `python scripts/build_pages.py` after an edit; update-feeds.yml also runs it after each feed update,
so new songs (data/releases.json), coming releases (data/next.json) and files dropped into plugins/ show up alone.
"""
import glob
import html
import json
import os
import re
from datetime import date

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SITE = "https://tzeke000.github.io/"
SPOTIFY = "https://open.spotify.com/artist/3OGoSdHCFrG0wLdROotkfY"
APPLE = "https://music.apple.com/us/artist/tzeke000/1496483739"
YOUTUBE = "https://www.youtube.com/@tzeke000"
SOUNDCLOUD = "https://on.soundcloud.com/QuRZXoaB4cUPxlv3PZ"
MENU = [("music", "Music"), ("discography", "Releases"), ("visuals", "Visuals"), ("plugins", "Plugins"), ("bio", "About"), ("contact", "Contact")]
MORE = [("index", "Home"), ("listen", "Listen"), ("social", "Social"), ("epk", "Press kit")]
PLATFORMS = [("spotify", "Spotify", SPOTIFY), ("apple", "Apple Music", APPLE), ("youtube", "YouTube", YOUTUBE),
             ("youtube-music", "YouTube Music", "https://music.youtube.com/channel/UC_KronLt3Lr6QXPFJktc8fQ"),
             ("amazon", "Amazon Music", "https://www.amazon.com/music/player/artists/B0847TNFV1/tzeke000"), ("soundcloud", "SoundCloud", SOUNDCLOUD)]
FOLLOW = [("Instagram", "https://www.instagram.com/tzeke000/"), ("TikTok", "https://www.tiktok.com/@tzeke000"),
          ("X", "https://twitter.com/tzeke0001"), ("YouTube", YOUTUBE), ("Spotify", SPOTIFY), ("SoundCloud", SOUNDCLOUD)]
PLUGINS = ["chainsaw", "glitchcore", "meltdown", "sweep"]
OUT = 'target="_blank" rel="noopener"'
ICON = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true"><path class="i-play" d="M7 4v16l13-8z"/><path class="i-stop" d="M6 5h4v14H6zM14 5h4v14h-4z"/></svg>'

e = html.escape
releases = json.load(open("data/releases.json", encoding="utf-8"))
coming = json.load(open("data/next.json", encoding="utf-8"))
new = releases[0]


def long_date(d):
    return d.strftime("%B ") + str(d.day)


def tile(r, size=400):
    cover = e(r["cover"].format(s=size))
    return (f'<article class="tile"><button class="cover" type="button" data-preview="{e(r["preview"])}" aria-label="Play 30 seconds of {e(r["name"])}">'
            f'<img src="{cover}" alt="" width="{size}" height="{size}" loading="lazy" decoding="async">{ICON}</button>'
            f'<h3><a href="{e(r["apple"])}" {OUT}>{e(r["name"])}</a></h3><p>{kind(r)}</p></article>')


def kind(r):
    return ", ".join(x for x in (r["date"][:4], f'{r["tracks"]} songs' if r["tracks"] > 1 else "") if x)


def coming_block():
    """Each line shows only between its data-from and data-until day (main.js), so nothing here goes stale."""
    s, a = coming["singles"], coming["album"]
    day = date.fromisoformat(s["date"])
    y, m = map(int, a["month"].split("-"))
    month = date(y, m, 1)
    out = date.fromisoformat(a["date"]) if a["date"] else date(y + m // 12, m % 12 + 1, 1)
    gone = lambda d: date.fromordinal(d.toordinal() + 60)
    names = " and ".join(e(n) for n in s["names"]) + (" and one more single" if len(s["names"]) == 1 else "")
    covers = "".join(f'<img class="art" src="{src}" alt="Cover of {e(n)}" width="1000" height="1000" loading="lazy">' for n, src in s.get("covers", {}).items())
    album = e(a["name"]) or "The album"
    when = long_date(out) if a["date"] else month.strftime("%B")
    windows = "".join(f"<i>{n + 1}</i>" for n in range(a["songs"]))
    tell = '<a class="btn" href="index.html#signup">Email me when it is out</a>'
    listen = f'<a class="btn" href="{SPOTIFY}" {OUT}>Play on Spotify</a>'
    return {
        "coming": f'''<section class="next wrap" id="next" data-until="{gone(out)}">
    <h2 data-until="{out}">Coming next</h2>
    <h2 data-from="{out}" hidden>Just out</h2>
    <div class="next-grid">
        <div class="next-singles" data-until="{gone(day)}">
            <p class="when" data-until="{day}">{long_date(day)}</p>
            <p class="when" data-from="{day}" hidden>Out now</p>
            {covers}
            <h3>{names or "Two new singles"}</h3>
            <p class="count" data-until="{day}"><span data-days="{day}">{day.year}</span></p>
            <div data-until="{day}">{tell}</div>
            <div data-from="{day}" hidden>{listen}</div>
        </div>
        <div class="next-album">
            <p class="when" data-until="{out}">{when}</p>
            <p class="when" data-from="{out}" hidden>Out now</p>
            <h3>{album}, {a["songs"]} songs</h3>
            <p class="count" data-until="{month}">{month.year}</p>
            <p class="count" data-from="{month}" data-until="{out}" hidden>This month</p>
            <div data-until="{out}">{tell}</div>
            <div data-from="{out}" hidden>{listen}</div>
            <div class="windows" aria-hidden="true">{windows}</div>
        </div>
    </div>
</section>''',
        "out_day": str(out),
        "coming_line": f'''<span data-until="{day}"><b>{long_date(day)}</b> Two new singles</span>
        <span data-from="{day}" data-until="{out}" hidden><b>{when}</b> {album}, {a["songs"]} songs</span>''',
    }


def plugin_media(k):
    """Newest plugins/NAME-*.jpg (or .webp/.png) and plugins/NAME-*.mp4; a designed placeholder until they exist."""
    def newest(*ext):
        found = sorted(f for x in ext for f in glob.glob(f"plugins/{k}*.{x}"))
        return found[-1] if found else ""
    pic, clip, name = newest("jpg", "webp", "png"), newest("mp4"), k.title()
    if clip:
        poster = f' poster="{pic}"' if pic else ""
        return f'<video data-play src="{clip}"{poster} muted loop playsinline preload="none" aria-label="The {name} window, running"></video>'
    if pic:
        return f'<img src="{pic}" alt="The {name} window" loading="lazy">'
    return f'<div class="soon soon-{k}"><i></i><span>Coming soon</span></div>'


def singles(old):
    """Singles up to 2020 share a handful of covers, so they get a compact list instead of big tiles."""
    return "".join(tile(r, 120 if old else 400) for r in releases if r["type"] == "Single" and (r["date"][:4] <= "2020") == old)


def icon(name):
    """The logo of a service, if icons/ has one (from simpleicons.org)."""
    f = "icons/" + name.lower().replace(" ", "") + ".svg"
    return f'<img src="{f}" alt="" width="22" height="22">' if os.path.exists(f) else ""


parts = {
    "new_name": e(new["name"]), "new_len": str(max(5, len(new["name"]))), "new_type": new["type"].lower(),
    "new_apple": e(new["apple"]), "new_preview": e(new["preview"]), "new_cover": e(new["cover"].format(s=600)),
    "old_cover": e(releases[1]["cover"].format(s=600)), "one_more": next(e(r["cover"].format(s=600)) for r in releases if r["name"] == "One more"),
    "play": ICON, "spotify": SPOTIFY, "youtube": YOUTUBE, "out": OUT,
    "recent": "".join(tile(r, 600) for r in releases[1:6]), "count": str(len(releases)),
    "albums": "".join(tile(r, 600) for r in releases if r["type"] != "Single"), "singles": singles(False), "old_singles": singles(True),
    "platforms": '<div class="platforms" data-listen-platforms>' + "".join(f'<a href="{u}" {OUT} data-platform="{k}">{icon(n)}{n}</a>' for k, n, u in PLATFORMS) + "</div>",
    "follow": '<div class="platforms">' + "".join(f'<a href="{u}" {OUT}>{icon(n)}{n}</a>' for n, u in FOLLOW) + "</div>",
    **coming_block(), **{f"media_{k}": plugin_media(k) for k in PLUGINS},
}


def page(name, src):
    meta, body = src.split("\n", 1)
    title, desc, pic = (e(x.strip()) for x in meta.split("|"))
    body = re.sub(r"\{\{(\w+)\}\}", lambda m: parts[m[1]], body)
    link = lambda k, n: f'<a href="{k}.html"{" aria-current=page" if k == name else ""}>{n}</a>'
    url = SITE + ("" if name == "index" else name + ".html")
    base = '\n    <base href="/">' if name == "404" else ""
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">{base}
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
    <title>{title}</title>
    <meta name="description" content="{desc}">
    <meta name="theme-color" content="#080716">
    <link rel="canonical" href="{url}">
    <link rel="icon" type="image/png" href="icons/icon-192.png">
    <link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
    <link rel="manifest" href="manifest.webmanifest">
    <meta property="og:type" content="website">
    <meta property="og:site_name" content="Tzeke000 Studios">
    <meta property="og:title" content="{title}">
    <meta property="og:description" content="{desc}">
    <meta property="og:url" content="{url}">
    <meta property="og:image" content="{SITE}{pic}">
    <meta name="twitter:card" content="summary_large_image">
    <link rel="preload" href="fonts/archivo-latin.woff2" as="font" type="font/woff2" crossorigin>
    <link rel="stylesheet" href="styles.css">
</head>
<body class="p-{name}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
    <a class="brand" href="index.html"><img src="img/logo.webp" alt="" width="63" height="132">Tzeke000</a>
    <nav aria-label="Main">{"".join(link(k, n) for k, n in MENU)}</nav>
</header>
<main id="main">
{body.strip()}
</main>
<footer class="site-footer">
    <div class="wrap">
        <img src="img/logo.webp" alt="" width="63" height="132" loading="lazy">
        <nav aria-label="All pages"><h2>Pages</h2>{"".join(link(k, n) for k, n in MORE + MENU)}</nav>
        <nav aria-label="Tzeke000 elsewhere"><h2>Follow</h2>{"".join(f'<a href="{u}" {OUT}>{icon(n)}{n}</a>' for n, u in FOLLOW)}</nav>
        <small>&copy; {date.today().year} Tzeke000 Studios. All rights reserved.</small>
    </div>
</footer>
<script src="main.js"></script>
<script data-goatcounter="https://tzeke000.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>
</body>
</html>
'''


for path in sorted(glob.glob("_pages/*.html")):
    name = os.path.basename(path)[:-5]
    with open(path, encoding="utf-8") as f:
        text = page(name, f.read())
    with open(name + ".html", "w", encoding="utf-8") as f:
        f.write(text)
