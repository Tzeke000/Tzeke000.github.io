"""Write every Tzeke000 release to data/releases.json, newest first, from Apple's public lookup (no key).

Run by .github/workflows/update-feeds.yml. Standard library only. Pre-orders with a date in the
future are left out, so an unreleased song never shows its name on the site.
"""
import json
import os
import time
import urllib.request

LOOKUP = "https://itunes.apple.com/lookup?id=1496483739&limit=200&entity="
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "releases.json")
NO_DATE = {1500118002}  # Gälløw: Apple has the placeholder 2001-01-01


def lookup(entity):
    with urllib.request.urlopen(LOOKUP + entity, timeout=30) as r:
        return json.load(r)["results"][1:]


def main():
    previews = {}
    for s in sorted(lookup("song"), key=lambda s: s.get("trackNumber", 0), reverse=True):
        if s.get("previewUrl"):
            previews[s["collectionId"]] = s["previewUrl"]
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    out = []
    for a in lookup("album"):
        if a["releaseDate"] > now:
            continue
        name, _, kind = a["collectionName"].rpartition(" - ")
        if kind not in ("Single", "EP"):
            name, kind = a["collectionName"], "Album"
        out.append({
            "name": name, "type": kind, "tracks": a["trackCount"],
            "date": "" if a["collectionId"] in NO_DATE else a["releaseDate"][:10],
            "apple": a["collectionViewUrl"].split("?")[0],
            "cover": a["artworkUrl100"].replace("100x100bb.jpg", "{s}x{s}bb.webp"),
            "preview": previews.get(a["collectionId"], ""),
        })
    if not out:
        raise SystemExit("No releases found, leaving the file as it was.")
    out.sort(key=lambda r: (r["date"], r["name"]), reverse=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
        f.write("\n")
    print(len(out), "releases, newest:", out[0]["name"], out[0]["date"])


if __name__ == "__main__":
    main()
