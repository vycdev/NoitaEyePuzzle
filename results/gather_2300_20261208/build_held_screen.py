"""Build the held screen for step 2300 (lane 3, community delta).

Reads only files in this repository: the source tables of notes/gather/GATHER_2288.md
and GATHER_2297.md, the ledger contribution index saved by this step, and the
slug lists the earlier notes already name. Writes one TSV. No test, count or
formula is applied to the Eye data; every number here is a count of note lines.
"""
import re
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "results/gather_2300_20261208/held_screen.tsv"
CUT = "2026-12-07T22:10:12Z"

rows = []


def add(surface, item, url, dated, held_by, level):
    rows.append((surface, item, url, dated, held_by, level))


# 1. Source tables of 2288 and 2297: one row per '| S<step>-n |' line.
for step, note in (("2288", "GATHER_2288.md"), ("2297", "GATHER_2297.md")):
    text = (ROOT / "notes/gather" / note).read_text(errors="replace")
    for line in text.splitlines():
        m = re.match(r"\|\s*S%s-(\d+)\s*\|(.+)" % step, line)
        if not m:
            continue
        cells = [c.strip() for c in m.group(2).split("|")]
        name = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cells[0])[:110]
        url = ""
        u = re.search(r"\((https?://[^)]+)\)", m.group(2))
        if u:
            url = u.group(1)
        dated = cells[-2] if len(cells) >= 2 else ""
        add("2288/2297 source", f"S{step}-{m.group(1)} {name}", url, dated, step, "body" if step == "2288" else "body/partial")

# 2. Wiki pages checked live this step (dates from the MediaWiki API, saved under generated/).
wiki = [
    ("wiki.gg Eye Messages", "https://noita.wiki.gg/wiki/Eye_Messages", "2026-10-09T11:45:07Z", "2245/2288", "body"),
    ("wiki.gg Talk:Eye Messages", "https://noita.wiki.gg/wiki/Talk:Eye_Messages", "2026-07-22T10:58:47Z", "2288", "body"),
    ("wiki.gg Talk:Cauldron Room", "https://noita.wiki.gg/wiki/Talk:Cauldron_Room", "2026-11-28T16:19:37Z", "2288", "body"),
    ("wiki.gg Mysteries and Oddities", "https://noita.wiki.gg/wiki/Mysteries_and_Oddities", "2026-11-18T17:24:54Z", "2245", "body"),
    ("wiki.gg Cauldron Room", "https://noita.wiki.gg/wiki/Cauldron_Room", "2026-10-24T00:22:27Z", "2288", "body"),
    ("wiki.gg Puzzles", "https://noita.wiki.gg/wiki/Puzzles", "2026-03-13T04:17:41Z", "2288", "body"),
    ("wiki.gg Template:Glyph Translation", "https://noita.wiki.gg/wiki/Template:Glyph_Translation", "2025-08-12T19:31:22Z", "2288", "body"),
    ("wiki.gg Eye", "https://noita.wiki.gg/wiki/Eye", "2026-04-16T23:26:23Z", "2288", "body"),
    ("wiki.gg Glyph", "https://noita.wiki.gg/wiki/Glyph", "2024-04-18T12:03:51Z", "2288", "body"),
    ("wiki.gg ja/ko/zh eye pages", "https://noita.wiki.gg/ja/wiki/Eye_Messages", "2026-10-09T11:42:32Z", "2288", "body"),
    ("Fandom Eye Messages", "https://noita.fandom.com/wiki/Eye_Messages", "2026-02-22T05:34:27Z", "2288/2245", "body"),
    ("Fandom recentchanges (2026-12-01..12-08)", "https://noita.fandom.com/api.php", "2026-12-07T18:24:01Z", "2288", "listing"),
    ("Lymm37/eye-messages wiki", "https://github.com/Lymm37/eye-messages/wiki", "2026-01-16", "2288/2245", "body"),
    ("lamia-zamia/Noita_eyes export", "https://github.com/lamia-zamia/Noita_eyes", "2026-10-14T14:44:17Z", "2288", "manifest"),
    ("tangled.org noita-research-lab commits", "https://tangled.org/cee.wtf/noita-research-lab/commits/main", "2026-12-05T06:45:20Z", "2288", "listing"),
    ("Neontree0720/lumencrypt-research", "https://github.com/Neontree0720/lumencrypt-research", "2026-12-07T00:09:18Z", "2288 (SS30-S33)", "body"),
    ("mvelzel/eye-vibe @0ba8ca9e", "https://github.com/mvelzel/eye-vibe", "2026-07-31T09:31:18Z", "2297", "body/partial"),
    ("Null-H3x/Eyes FR200/202/206", "https://github.com/Null-H3x/Eyes", "2026-07", "2288", "body"),
    ("r/noita u/goxdiac 1ycethj", "https://www.reddit.com/r/noita/comments/1ycethj", "2026-12-04", "2288", "body"),
    ("r/noita 29 Nov Hermetic thread", "https://www.reddit.com/r/noita/comments/1y8q55p", "2026-11-29", "2245/2288", "thread+comments"),
    ("Steam 'Eye Messages discovery(?)' thread", "https://steamcommunity.com/app/881100/discussions/", "2025", "2288", "thread"),
    ("Steam 'i solved the eyes' thread", "https://steamcommunity.com/app/881100/discussions/", "2024", "2288", "thread"),
    ("Steam pinned Official FAQ", "https://steamcommunity.com/app/881100/discussions/", "2026-10-27", "2288", "listing"),
    ("Toboter, Progress", "https://docs.google.com/document/d/1XMNXktCoSabnFWZf9rJFoaKMzsA1bbv7x1Xh9tXkKYk/", "2025-12-28", "2133/2205", "body"),
    ("codewarrior0, Analytical Overview", "https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/", "undated", "2159/2205", "body"),
    ("YouTube upload-date sets (2254)", "https://www.youtube.com/results?search_query=noita+eye+messages&sp=CAI%3D", "2026-12-02", "2254", "listing"),
]
for item, url, dated, held_by, level in wiki:
    add("wiki/repo/forum page", item, url, dated, held_by, level)

# 3. The research lab's own contribution index: 238 slugs, flagged by whether
#    an earlier note gives the body's headline (2291) or read it (2288/2294).
lab_index = (ROOT / "generated/gather_2300/lab_contrib.html").read_text(errors="replace")
slugs = sorted(set(re.findall(r"tree/main/ledger/contributions/([a-z0-9-]+)", lab_index)))
s2291 = set((ROOT / "generated/gather_2300/s2291_slugs.txt").read_text().split()) if (ROOT / "generated/gather_2300/s2291_slugs.txt").exists() else set()
read_old = set((ROOT / "generated/gather_2300/read_slugs.txt").read_text().split()) if (ROOT / "generated/gather_2300/read_slugs.txt").exists() else set()
for s in slugs:
    if s in read_old:
        level = "body"
    elif s in s2291:
        level = "headline"
    else:
        level = "title only"
    add("research-lab contribution", s, "https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/%s/REPORT.md" % s, "index", "2291/2288", level)

with OUT.open("w", encoding="utf-8") as fh:
    fh.write("surface\titem\turl\tdate_held\tfirst_held_by\tlevel\n")
    for r in rows:
        fh.write("\t".join(r) + "\n")
print("rows", len(rows), "cut", CUT)
