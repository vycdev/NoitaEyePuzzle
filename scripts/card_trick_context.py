"""Pinned public corpus search and bounded local altar-reference audit.

No game code executes; source bodies/downloads stay in ignored generated/.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import urllib.parse
import urllib.request

from historical_wak_source import read_index

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/card_trick_key_sweep_20261023"
GEN = OUT / "generated"
PIN = "6dfd9022505e73b46e5481450cea65f2b9b0ef7f"
ARCHIVES = {
    "october2020": ROOT / "results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak",
    "installed": Path(r"C:\Program Files (x86)\Steam\steamapps\common\Noita\data\data.wak"),
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def save(name, obj):
    p = OUT / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=True, indent=2) + "\n", encoding="utf8", newline="\n")


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "NoitaEyePuzzle-bounded-public-audit"})
    with urllib.request.urlopen(req, timeout=60) as response:
        return response.read()


def community():
    api = f"https://api.github.com/repos/lamia-zamia/Noita_eyes/git/trees/{PIN}?recursive=1"
    raw = fetch(api)
    (GEN / "community").mkdir(parents=True, exist_ok=True)
    (GEN / "community/tree.json").write_bytes(raw)
    tree = json.loads(raw)
    assert not tree.get("truncated")
    paths = [e for e in tree["tree"] if e["path"].startswith("corpus/threads/") and e["type"] == "blob"]
    records, excerpts, supplementary = [], [], []
    query = re.compile(r"card\s+trick|magic\s+card|ABDMGICRTK", re.I)
    secondary = re.compile(r"bad.?magic|BDMGICRTK|ABAD.?MAGIC", re.I)
    for entry in paths:
        path = entry["path"]
        url = f"https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/{PIN}/" + urllib.parse.quote(path)
        target = GEN / "community" / path
        if target.exists():
            b = target.read_bytes()
        else:
            b = fetch(url)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b)
        assert hashlib.sha1(f"blob {len(b)}\0".encode() + b).hexdigest() == entry["sha"]
        lines = [line.rstrip("\r") for line in b.decode("utf8").split("\n")]
        hits = [i for i, line in enumerate(lines) if query.search(line)]
        extra = [i+1 for i,line in enumerate(lines) if secondary.search(line)]
        if extra:
            supplementary.append(dict(path=path, sha256=sha(b), hit_lines=extra))
        records.append(dict(path=path, url=url, bytes=len(b), sha256=sha(b), git_blob=entry["sha"], hit_lines=[i+1 for i in hits]))
        # Full context is generated only; compact committed receipt holds locations.
        for i in hits:
            excerpts.append(f"\nFILE {path} LINE {i+1}\n" + "\n".join(f"{j+1}: {lines[j]}" for j in range(max(0, i-10), min(len(lines), i+16))))
    (GEN / "community/SEARCH_CONTEXT.txt").write_text("\n".join(excerpts), encoding="utf8", newline="\n")
    save("COMMUNITY_SEARCH.json", dict(pin=PIN, tree_api=api, tree_sha256=sha(raw), query=query.pattern, files=records, total_hits=sum(len(r["hit_lines"]) for r in records)))
    save("COMMUNITY_ADDITIONAL_SEARCH.json", dict(pin=PIN, query=secondary.pattern, files=supplementary, line_convention="Literal newline, not Unicode splitlines", total_hits=sum(len(r["hit_lines"]) for r in supplementary)))
    print(json.dumps(dict(files=len(records), hits=sum(len(r["hit_lines"]) for r in records), matching=[r for r in records if r["hit_lines"]]), indent=2))


def index():
    result = {}
    for label, path in ARCHIVES.items():
        with path.open("rb") as f:
            count = struct.unpack("<4I", f.read(16))[1]
            f.seek(0)
            first, entries = read_index(f, path.stat().st_size, count)
        names = [n for n in entries if re.search(r"altar|mountain|eye|secret", n, re.I) and Path(n).suffix in (".lua", ".xml")]
        result[label] = dict(archive=str(path), bytes=path.stat().st_size, entries=count, index_bytes=first, names=names)
    save("CONTEXT_INDEX.json", result)
    print(json.dumps(result, indent=2))


def context():
    # Exact initial content allowlist: source files whose paths concern altar or
    # mountain, plus biome placement scripts to discover reverse references.
    result = {}
    for label, path in ARCHIVES.items():
        with path.open("rb") as f:
            count = struct.unpack("<4I", f.read(16))[1]
            f.seek(0)
            first, entries = read_index(f, path.stat().st_size, count)
            names = [n for n in entries if Path(n).suffix in (".lua", ".xml") and
                     (re.search(r"altar|mountain", n, re.I) or n.startswith("data/scripts/biomes/"))]
            records, hits = [], []
            for name in sorted(names):
                entry = entries[name]
                f.seek(entry["offset"])
                b = f.read(entry["bytes"])
                assert len(b) == entry["bytes"]
                text = b.decode("utf-8-sig")
                lines = [line.rstrip("\r") for line in text.split("\n")]
                found = [i for i, line in enumerate(lines) if re.search(r"altar(?:_visual)?\.png|altar\.xml|altar_room|eye_messages|eye_message", line, re.I)]
                records.append(dict(name=name, bytes=len(b), sha256=sha(b), match_lines=[i+1 for i in found]))
                if found or re.search("altar", name):
                    target = GEN / "context" / label / name
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(b)
                for i in found:
                    hits.append(dict(name=name, line=i+1, context=lines[max(0, i-3):min(len(lines), i+5)]))
        result[label] = dict(source_members=records, hits=hits, source_bytes=sum(r["bytes"] for r in records))
    save("CONTEXT.json", result)
    print(json.dumps({k: dict(source_count=len(v["source_members"]), source_bytes=v["source_bytes"], direct_hits=[h for h in v["hits"] if any('"data/biome_impl/altar_visual.png"' in line for line in h["context"])]) for k,v in result.items()}, indent=2))


def followup():
    # Exact adaptive read list follows altar.xml's scripts, biome configs and
    # the coalmine/snowcave tile sets. No unrelated asset or source extraction.
    names = ["data/biome/coalmine.xml", "data/biome/snowcave.xml",
             "data/scripts/buildings/altar_collapse.lua",
             "data/scripts/buildings/altar_light_torches.lua",
             "data/scripts/biomes/biome_map_gen.lua",
             "data/wang_tiles/coalmine.png", "data/wang_tiles/snowcave.png",
             "data/wang_tiles/coalmine_petri_experiment.png"]
    save("CONTEXT_FOLLOWUP_SCOPE.json", dict(members=names, rationale="Follow named altar entity scripts, named biome definitions and their tile maps to distinguish procedural spawn markers from fixed Eye coordinates."))
    result = {}
    for label, path in ARCHIVES.items():
        records=[]
        with path.open("rb") as f:
            count=struct.unpack("<4I",f.read(16))[1];f.seek(0)
            _,entries=read_index(f,path.stat().st_size,count)
            for name in names:
                if name not in entries:
                    records.append(dict(name=name,present=False));continue
                entry=entries[name];f.seek(entry["offset"]);b=f.read(entry["bytes"])
                assert len(b)==entry["bytes"]
                target=GEN/"context"/label/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
                records.append(dict(name=name,present=True,bytes=len(b),sha256=sha(b)))
        result[label]=records
    # Reuse already installed, ignored Pillow dependency; never download it.
    sys.path.insert(0,str(ROOT/"results/altar_partition_source_20261023/generated/deps"))
    from PIL import Image, __version__ as pillow_version
    for label,records in result.items():
        for r in records:
            if r.get("present") and r["name"].endswith(".png"):
                im=Image.open(GEN/"context"/label/r["name"]).convert("RGBA")
                positions=[(i%im.width,i//im.width) for i,p in enumerate(im.getdata()) if p==(85,175,75,255)]
                alternate=[(i%im.width,i//im.width) for i,p in enumerate(im.getdata()) if p==(75,175,85,255)]
                r.update(dimensions=list(im.size),altar_marker_RGBA=[85,175,75,255],altar_markers=positions,red_blue_reversed_RGBA=[75,175,85,255],red_blue_reversed_markers=alternate)
    save("CONTEXT_FOLLOWUP.json",dict(Pillow=pillow_version,archives=result,limit="Marker occurrences in tile atlases, not runtime world coordinates or a guarantee the tile gets selected. No game script execution."))
    print(json.dumps(result,indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("community", "index", "context", "followup"))
    args = parser.parse_args()
    GEN.mkdir(parents=True, exist_ok=True)
    globals()[args.mode]()
