"""Bounded asset-exemplar, documented-alphabet and pinned-corpus audit.

No Eye input, private fixture, cipher fitting or game-code execution.
All images and full public-source bodies are kept in ignored generated/.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import hashlib
from html.parser import HTMLParser
import io
import json
import math
from pathlib import Path
import re
import struct
import subprocess
import sys
import time
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/altar_glyph_identification_20261023"
GEN = OUT / "generated"
sys.path[:0] = [str(GEN / "deps"), str(ROOT / "results/altar_keyword_alphabet_20261023/generated/deps")]
import numpy as np
from PIL import Image, ImageDraw, __version__ as PILLOW
from historical_wak_source import read_index
from altar_keyword_audit import tight, variants, square, iou, edits, draw_mask

PIN = "6dfd9022505e73b46e5481450cea65f2b9b0ef7f"
INSTALL = Path(r"C:\Program Files (x86)\Steam\steamapps\common\Noita")
ARCHIVES = {
    "october2020": ROOT / "results/historical_first_release_v1/generated/payload-2326595580679356504/data/data.wak",
    "installed": INSTALL / "data/data.wak",
}
EXT = {".png", ".bmp", ".jpg", ".jpeg", ".gif", ".tga", ".dds", ".tif", ".tiff", ".webp", ".ico", ".pcx", ".ppm", ".pgm", ".pbm", ".pnm"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def digest(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def save(name, data, generated=False):
    path = (GEN if generated else OUT) / name
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=True, separators=(",", ":"))
        f.write("\n")


def stamp():
    return datetime.now(timezone.utc).isoformat()


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "NoitaEyePuzzle-owner-authorized-glyph-audit/1.0"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return r.read(), r.geturl()


def scope():
    save("SCOPE.json", dict(start_utc="2026-10-23T10:57:29+00:00", hard_stop_utc="2026-10-23T13:57:29+00:00",
        inputs=[str(p) for p in ARCHIVES.values()] + [str(INSTALL) + " (image extensions only)",
        "data/raw/glyph_lore_wiki.html", "results/card_trick_key_sweep_20261023/generated/community/corpus/threads/ (96 pinned public files)",
        "notes/ALTAR_KEYWORD_ALPHABET_20261023.md", "notes/CARD_TRICK_KEY_SWEEP_20261023.md", "named prior artwork receipts and pure morphology routines"],
        owner_task="Extract all archive images and installed loose images, exact D4 integer-scale exemplar search, wiki alphabet comparison and pinned community identifications; conditional literal sweep only for a newly well-supported complete key.",
        owned_paths=["scripts/altar_glyph_identification.py", "results/altar_glyph_identification_20261023/", "notes/ALTAR_GLYPH_IDENTIFICATION_20261023.md", "notes/IDEAS.md", "README.md", "AGENTS.md", "research-map generated documentation"],
        restrictions="No unknown-key fitting, original-key gate change/credit, Eye input unless new complete key justifies the authorized literal sweep, private fixture, truth artifact, external posting, Steam/login or game-code execution. No images committed.",
        search="Half-open native coordinates. U1..U7 original 4x4 alpha-zero masks, all 8 D4 transforms, nearest-neighbour integer factors 1..4. Exact alpha-zero/alpha-positive masks, plus exact single-RGBA-colour foreground against all other colours (transparent RGB canonicalized). Every window and animated frame searched; identical frames deduplicated with aliases preserved. Full hit list/context references generated only; compact counts and full-file hashes committed.",
        limits="Tiny 4x4 coincidences are not identifications. A readable independently labelled context is required; comparison scores and forced-letter membership do not supply labels. Not blind to the community phrase."))


def extract():
    records, archives, suffixes = [], {}, {}
    def keep(label, name, raw, origin):
        dest = GEN / "images" / label / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(raw)
        records.append(dict(source=label, name=name, bytes=len(raw), sha256=sha(raw), path=dest.relative_to(ROOT).as_posix(), **origin))
    for label, path in ARCHIVES.items():
        with path.open("rb") as f:
            count = struct.unpack("<4I", f.read(16))[1]
            f.seek(0)
            first, entries = read_index(f, path.stat().st_size, count)
            suffixes[label] = dict(Counter(Path(n).suffix.lower() for n in entries))
            for name, e in sorted(entries.items()):
                if Path(name).suffix.lower() in EXT:
                    f.seek(e["offset"])
                    b = f.read(e["bytes"])
                    assert len(b) == e["bytes"]
                    keep(label, name, b, dict(offset=e["offset"]))
        archives[label] = dict(path=str(path), bytes=path.stat().st_size, sha256=digest(path), entries=count, index_bytes=first)
    # Explicitly authorized install tree only; never traverse repository data/scratch.
    for p in sorted(INSTALL.rglob("*")):
        if p.is_file() and p.suffix.lower() in EXT:
            keep("installed_loose", p.relative_to(INSTALL).as_posix(), p.read_bytes(), dict(original=str(p)))
    save("IMAGE_INVENTORY.json", records, True)
    save("EXTRACTION.json", dict(created_utc=stamp(), archives=archives, image_extensions=sorted(EXT),
        counts=dict(Counter(r["source"] for r in records)), bytes=dict((k,sum(r["bytes"] for r in records if r["source"]==k)) for k in {r["source"] for r in records}),
        archive_suffix_inventory=suffixes, inventory=dict(path="generated/IMAGE_INVENTORY.json", sha256=digest(GEN/"IMAGE_INVENTORY.json"), bytes=(GEN/"IMAGE_INVENTORY.json").stat().st_size),
        unique_image_bytes=len({r["sha256"] for r in records}), loose_policy="All recognized image-extension files anywhere in the installed Noita tree, including tools and any mods, labelled installed_loose; no login or game code."))
    print(json.dumps(dict(images=len(records), counts=dict(Counter(r["source"] for r in records)), unique=len({r["sha256"] for r in records}))), flush=True)


def extras():
    """Signature audit prevents extension-only inventory from missing images."""
    original=json.loads((GEN/"IMAGE_INVENTORY.json").read_bytes())
    known={(r["source"],r["name"]) for r in original}
    signatures=(b"\x89PNG\r\n\x1a\n",b"8BPS",b"GIF87a",b"GIF89a",b"BM",b"\xff\xd8\xff",b"II*\0",b"MM\0*",b"\0\0\x01\0")
    records=[];other=Counter();probes=[]
    def keep(label,name,b,origin):
        p=GEN/"images"/label/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
        records.append(dict(source=label,name=name,bytes=len(b),sha256=sha(b),path=p.relative_to(ROOT).as_posix(),**origin))
    for label,path in ARCHIVES.items():
        with path.open("rb") as f:
            count=struct.unpack("<4I",f.read(16))[1];f.seek(0);_,entries=read_index(f,path.stat().st_size,count)
            for name,e in sorted(entries.items()):
                if (label,name) in known:continue
                f.seek(e["offset"]);head=f.read(min(16,e["bytes"]))
                if head.startswith(signatures) or head[:4]==b"RIFF" and head[8:12]==b"WEBP":
                    f.seek(e["offset"]);keep(label,name,f.read(e["bytes"]),dict(offset=e["offset"]))
                else:
                    other[Path(name).suffix]+=1
                    if Path(name).suffix==".plz" and len(probes)<3:probes.append(dict(name=name,bytes=e["bytes"],first16_hex=head.hex()))
    for p in sorted(INSTALL.rglob("*")):
        if not p.is_file() or ("installed_loose",p.relative_to(INSTALL).as_posix()) in known:continue
        with p.open("rb") as f:head=f.read(16)
        if head.startswith(signatures) or head[:4]==b"RIFF" and head[8:12]==b"WEBP":
            keep("installed_loose",p.relative_to(INSTALL).as_posix(),p.read_bytes(),dict(original=str(p)))
    save("EXTRA_IMAGE_INVENTORY.json",records,True)
    save("EXTRACTION_SUPPLEMENT.json",dict(created_utc=stamp(),method="Read first 16 bytes of every otherwise unselected WAK member and installed loose file; recognize PNG, PSD, BMP, GIF, JPEG, TIFF, ICO and WebP signatures, independent of extension.",
        counts=dict(Counter(r["source"] for r in records)),images=records,nonimage_archive_suffixes=dict(other),plz_header_probes=probes,
        original_inventory_sha256=digest(GEN/"IMAGE_INVENTORY.json")))
    print(json.dumps(dict(extra_images=len(records),counts=dict(Counter(r["source"] for r in records)),plz=probes)),flush=True)


def decode():
    """Extract PSD composites/layers/masks and FastLZ pixel-scene rasters."""
    import ctypes
    from psd_tools import PSDImage, __version__ as psd_version
    pin="b1342dabcf5257ab303743c9332fe75e9147a011"
    source=[]
    for name in ("fastlz.c","fastlz.h"):
        url=f"https://raw.githubusercontent.com/ariya/FastLZ/{pin}/{name}"
        b,final=fetch(url);p=GEN/name
        if p.exists(): assert p.read_bytes()==b
        else:p.write_bytes(b)
        source.append(dict(url=url,sha256=sha(b),bytes=len(b)))
    compiler=Path(r"C:\Program Files\LLVM\bin\clang.exe")
    command=[str(compiler),"-shared","-O2",str(GEN/"fastlz.c"),"-Wl,/EXPORT:fastlz_decompress","-o",str(GEN/"fastlz.dll")]
    built=subprocess.run(command,capture_output=True,text=True,check=True)
    (GEN/"FASTLZ_BUILD.txt").write_text(built.stdout+built.stderr,encoding="utf8")
    lib=ctypes.CDLL(str(GEN/"fastlz.dll"))
    lib.fastlz_decompress.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_int]
    lib.fastlz_decompress.restype=ctypes.c_int
    output=[];errors=[];plz=[]
    def put(label,name,im,origin):
        p=GEN/"decoded"/label/name;p.parent.mkdir(parents=True,exist_ok=True)
        im.convert("RGBA").save(p)
        output.append(dict(source=label,name=name,bytes=p.stat().st_size,sha256=digest(p),path=p.relative_to(ROOT).as_posix(),**origin))
    for r in json.loads((GEN/"EXTRA_IMAGE_INVENTORY.json").read_bytes()):
        if not r["name"].endswith(".psd"):
            output.append(r);continue
        try:
            psd=PSDImage.open(ROOT/r["path"])
            merged=psd.topil()
            if merged is not None:put(r["source"],r["name"]+".merged.png",merged,dict(original_sha256=r["sha256"],kind="PSD stored merged composite",original_name=r["name"]))
            for i,layer in enumerate(psd.descendants()):
                im=layer.topil()
                if im is not None:put(r["source"],r["name"]+f".layer_{i}.png",im,dict(original_sha256=r["sha256"],kind="PSD raster layer",layer_name=layer.name,layer_bounds=list(layer.bbox),original_name=r["name"]))
                if layer.has_mask():
                    mask=layer.mask.topil()
                    if mask is not None:put(r["source"],r["name"]+f".mask_{i}.png",mask,dict(original_sha256=r["sha256"],kind="PSD raster mask",layer_name=layer.name,original_name=r["name"]))
        except Exception as e:errors.append(dict(source=r["source"],name=r["name"],error=repr(e)))
    for label,path in ARCHIVES.items():
        with path.open("rb") as f:
            count=struct.unpack("<4I",f.read(16))[1];f.seek(0);_,entries=read_index(f,path.stat().st_size,count)
            for name,e in sorted(entries.items()):
                if not name.endswith(".plz"):continue
                f.seek(e["offset"]);b=f.read(e["bytes"])
                p=GEN/"compressed"/label/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
                version,w,h,channels,compressed,uncompressed=struct.unpack("<6I",b[:24])
                signed_w,signed_h=struct.unpack("<2i",b[4:12])
                w,h=abs(signed_w),abs(signed_h)
                assert version==1 and channels==4 and compressed==len(b)-24 and uncompressed==w*h*4,(name,version,w,h,channels,compressed,uncompressed)
                dest=ctypes.create_string_buffer(uncompressed)
                raw=ctypes.create_string_buffer(b[24:])
                if compressed==uncompressed:
                    dest.raw=b[24:];result=uncompressed
                else:
                    result=lib.fastlz_decompress(raw,compressed,dest,uncompressed)
                    assert result==uncompressed,(name,result,uncompressed)
                im=Image.frombytes("RGBA",(w,h),dest.raw)
                put(label,name+".decoded.png",im,dict(original_sha256=sha(b),kind="PLZ version-1 FastLZ RGBA",original_name=name))
                control={}
                original_png=name[:-4]+".png"
                if original_png in entries:
                    e2=entries[original_png];f.seek(e2["offset"]);png=f.read(e2["bytes"])
                    try:
                        ref=Image.open(io.BytesIO(png)).convert("RGBA")
                        control=dict(reference=original_png,reference_sha256=sha(png),same_dimensions=ref.size==im.size,exact_rgba=ref.tobytes()==dest.raw)
                    except OSError:control=dict(reference=original_png,reference_sha256=sha(png),invalid_png_bytes=len(png))
                plz.append(dict(source=label,name=name,bytes=len(b),sha256=sha(b),dimensions=[w,h],signed_header_dimensions=[signed_w,signed_h],storage="raw" if compressed==uncompressed else "FastLZ",uncompressed_sha256=sha(dest.raw),decoded_png_sha256=output[-1]["sha256"],control=control))
    save("DECODED_IMAGE_INVENTORY.json",output,True)
    save("DECODING.json",dict(created_utc=stamp(),psd_tools=psd_version,fastlz_pin=pin,fastlz_sources=source,compiler=str(compiler),command=command,
        decoder="Official upstream FastLZ C decoder, compiled locally, not game code. PLZ header inferred as six little-endian u32 fields: version,width,height,channels,compressed bytes,uncompressed bytes; every length checked. Raw RGBA channel order follows original pixel-scene palette and is checked visually.",
        decoded_counts=dict(Counter(r["kind"] for r in output if "kind" in r)),inventory_count=len(output),plz=plz,errors=errors,
        corrections="Initial extension-only search supplemented by full signature audit. Pillow PSD frame enumeration starts at 1 and lacks some layer encodings; replaced with psd-tools 1.26.0 merged/layer/mask extraction after 1.10.9 proved incompatible with Pillow 12.0.0. Initial supplemental attempt preserved ignored."))
    print(json.dumps(dict(images=len(output),kinds=dict(Counter(r.get("kind","original PNG") for r in output)),errors=errors)),flush=True)


def targets():
    im = Image.open(GEN / "images/october2020/data/biome_impl/altar_visual.png").convert("RGBA")
    return [tuple(tuple(int(im.getpixel((x+dx,72+dy))[3]==0) for dx in range(4)) for dy in range(4)) for x in range(54,91,6)]


def templates():
    groups = defaultdict(list)
    for i, target in enumerate(targets(),1):
        for transform, m in variants(target):
            key = sum(v << (y*4+x) for y,row in enumerate(m) for x,v in enumerate(row))
            groups[key].append(dict(glyph=f"U{i}", transform=transform))
    return groups


def scan_array(rgba, groups):
    # Bound working memory; overlap preserves every scale-4 window across strips.
    h,w=rgba.shape[:2]
    rows=max(1,500000//w)
    for top in range(0,h,rows):
        for x,y,s,c,m,col in scan_tile(rgba[top:min(h,top+rows+15)],groups):
            if y<rows:
                yield x,y+top,s,c,m,col


def scan_tile(rgba, groups):
    """Vectorized anchor filtering followed by exact full-window verification.

    Every possible top-left is considered. A uniformly coloured foreground must
    equal its first foreground pixel, so 16 regularly spaced equality probes
    are a necessary filter even at 2x..4x. Full expanded masks are verified.
    """
    h,w = rgba.shape[:2]
    packed = rgba.copy()
    packed[packed[:,:,3]==0] = 0
    packed = np.ascontiguousarray(packed).view(np.uint32).reshape(h,w)
    holes = rgba[:,:,3]==0
    by_anchor = defaultdict(dict)
    for code, labels in groups.items():
        first = next(i for i in range(16) if code & (1<<i))
        by_anchor[(first%4, first//4)][code] = labels
    lookups={}
    for key,menu in [("all",groups),*by_anchor.items()]:
        lut=np.zeros(65536,bool)
        lut[list(menu)]=True
        lookups[key]=lut
    for scale in range(1,5):
        hh,ww = h-4*scale+1,w-4*scale+1
        if min(hh,ww)<=0:
            continue
        # Channel 1: transparency mask, including complement (opaque glyph).
        codes = np.zeros((hh,ww), dtype=np.uint16)
        for y in range(4):
            for x in range(4):
                codes |= holes[y*scale:y*scale+hh,x*scale:x*scale+ww].astype(np.uint16) << (y*4+x)
        seen = set()
        for polarity, field in (("alpha_zero",codes),("alpha_positive",codes ^ 65535)):
            yy,xx = np.nonzero(lookups["all"][field])
            for y,x in zip(yy.tolist(),xx.tolist()):
                code=int(field[y,x])
                pattern = np.repeat(np.repeat(np.array([(code>>i)&1 for i in range(16)],bool).reshape(4,4),scale,0),scale,1)
                crop = holes[y:y+4*scale,x:x+4*scale]
                if polarity=="alpha_positive": crop = ~crop
                if scale==1 or np.array_equal(crop,pattern):
                    seen.add((x,y,code))
                    yield x,y,scale,code,polarity,None
        # Channel 2: each possible exact RGBA foreground colour; arbitrary other
        # colours in background. Alpha-only duplicates carry their earlier label.
        for (ax,ay), menu in by_anchor.items():
            anchor = packed[ay*scale:ay*scale+hh,ax*scale:ax*scale+ww]
            fields = np.zeros((hh,ww),dtype=np.uint16)
            for y in range(4):
                for x in range(4):
                    fields |= (packed[y*scale:y*scale+hh,x*scale:x*scale+ww]==anchor).astype(np.uint16) << (y*4+x)
            yy,xx=np.nonzero(lookups[(ax,ay)][fields])
            for y,x in zip(yy.tolist(),xx.tolist()):
                code=int(fields[y,x])
                pattern=np.repeat(np.repeat(np.array([(code>>i)&1 for i in range(16)],bool).reshape(4,4),scale,0),scale,1)
                if (x,y,code) in seen: continue
                colour=int(anchor[y,x])
                if scale==1 or np.array_equal(packed[y:y+4*scale,x:x+4*scale]==colour,pattern):
                    yield x,y,scale,code,"single_rgba_colour",list(struct.pack("<I",colour))


def search(extra=False):
    inventory=json.loads((GEN/("DECODED_IMAGE_INVENTORY.json" if extra else "IMAGE_INVENTORY.json")).read_bytes())
    groups=templates()
    images=defaultdict(list)
    for r in inventory: images[r["sha256"]].append(r)
    hits_path=GEN/("EXTRA_EXACT_HITS_v2.jsonl" if extra else "EXACT_HITS_v2.jsonl")
    decode_errors=[]
    summaries=[]
    counts=Counter()
    pixels=0
    frame_cache={}
    start=time.monotonic()
    with hits_path.open("x",encoding="utf8",newline="\n") as f:
        for index,(image_hash,aliases) in enumerate(images.items()):
            p=ROOT/aliases[0]["path"]
            try:
                im=Image.open(p)
                for frame in range(getattr(im,"n_frames",1)):
                    im.seek(frame)
                    rgba=np.array(im.convert("RGBA"))
                    frame_hash=sha(struct.pack("<2I",rgba.shape[1],rgba.shape[0])+rgba.tobytes())
                    if frame_hash in frame_cache:
                        summaries.append(dict(image_sha256=image_hash,frame=frame,duplicate_frame=frame_cache[frame_hash],aliases=aliases))
                        continue
                    frame_cache[frame_hash]=[image_hash,frame]
                    pixels+=rgba.shape[0]*rgba.shape[1]
                    frame_counts=Counter()
                    for x,y,scale,code,mode,colour in scan_array(rgba,groups):
                        labels=groups[code]
                        record=dict(image_sha256=image_hash,frame=frame,rect=[x,y,x+4*scale,y+4*scale],scale=scale,mode=mode,colour=colour,
                            labels=labels,context_rect=[max(0,x-24*scale),max(0,y-8*scale),min(rgba.shape[1],x+28*scale),min(rgba.shape[0],y+12*scale)])
                        f.write(json.dumps(record,separators=(",",":"))+"\n")
                        for glyph in {r["glyph"] for r in labels}:
                            frame_counts[glyph]+=1
                            counts[glyph]+=1
                    summaries.append(dict(image_sha256=image_hash,frame=frame,size=[rgba.shape[1],rgba.shape[0]],hits=dict(frame_counts),aliases=aliases))
            except (OSError, ValueError) as e:
                decode_errors.append(dict(image_sha256=image_hash,aliases=aliases,error=str(e)))
            if index%250==0:
                print(json.dumps(dict(done=index,total=len(images),elapsed=round(time.monotonic()-start,1),hits=dict(counts))),flush=True)
    summary_path="EXTRA_SEARCH_FILES.json" if extra else "SEARCH_FILES.json"
    save(summary_path,summaries,True)
    save("EXTRA_EXACT_SEARCH.json" if extra else "EXACT_SEARCH.json",dict(created_utc=stamp(),algorithm="All windows: exact alpha mask and every single-colour foreground mask, necessary sampled probe filter then full expanded equality; eight D4 transforms, 1..4 nearest-neighbour scales. Equal decoded frames searched once with aliases preserved.",
        unique_file_bytes=len(images),unique_decoded_frames=len(frame_cache),searched_pixels=pixels,counts=dict(counts),decode_errors=decode_errors,elapsed_seconds=round(time.monotonic()-start,3),
        targets=[dict(glyph=f"U{i}",rows=["".join(map(str,row)) for row in m]) for i,m in enumerate(targets(),1)],
        files=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=digest(p)) for p in (hits_path,GEN/summary_path)]))
    print(json.dumps(dict(done=True,hits=dict(counts),decode_errors=len(decode_errors))),flush=True)


class WikiParser(HTMLParser):
    def __init__(self):
        super().__init__(); self.images=[]
    def handle_starttag(self,tag,attrs):
        if tag=="img": self.images.append(dict(attrs))


def wiki():
    path=ROOT/"data/raw/glyph_lore_wiki.html"
    body=path.read_text(encoding="utf8")
    parser=WikiParser();parser.feed(body)
    wanted={"Glyphs_translation_orb_runes.png","Glyphs_translation_regular.png","Glyph_comparison.png"}
    refs=[]
    for img in parser.images:
        for name in sorted(wanted):
            if name not in img.get("src",""): continue
            url="https://noita.wiki.gg/images/"+name
            record=dict(name=name,url=url,archive_image_tag=img)
            try:
                b,final=fetch(url)
                dest=GEN/"wiki"/name;dest.parent.mkdir(exist_ok=True);dest.write_bytes(b)
                im=Image.open(io.BytesIO(b));im.load()
                record.update(final_url=final,bytes=len(b),sha256=sha(b),size=list(im.size),format=im.format)
            except Exception as e:
                record["error"]=str(e)
            refs.append(record)
    save("WIKI_SOURCES.json",dict(created_utc=stamp(),archived_page=dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=digest(path),title="Game Lore",revision=84974,redirected_from="Glyphs"),
        documented_alphabets=["Orb-room runes: Finnish, with a separate labelled image key", "Regular world/tablet/book glyphs: English/ASCII-like glyphs, with short and tall styles and a labelled image key"],
        other_symbols="Page also mentions real-world alchemical symbols; no third A..Z letter table is supplied.",images=refs))
    print(json.dumps(refs),flush=True)


def community():
    base=ROOT/"results/card_trick_key_sweep_20261023/generated/community"
    tree=json.loads((base/"tree.json").read_bytes())
    entries=[r for r in tree["tree"] if r["type"]=="blob" and r["path"].startswith("corpus/threads/")]
    queries={
        "altar":r"altar",
        "altered_glyphs":r"(?:(?:alter|chang|unusual|weird|strange|modif|differen|unrecogn|unknown|odd|custom|seven|7).{0,70}(?:glyph|rune|letter)|(?:glyph|rune|letter).{0,70}(?:alter|chang|unusual|weird|strange|modif|differen|unrecogn|unknown|odd|custom|seven|7))",
        "keyword":r"ABDMGICRTK|BDMGICRTK|MGICRTK|bad.{0,6}magic|magic.{0,6}card|keyword.{0,30}alphabet|alphabet.{0,30}keyword",
    }
    patterns={k:re.compile(v,re.I) for k,v in queries.items()}
    files=[];contexts=[]
    for e in entries:
        b=(base/e["path"]).read_bytes()
        assert hashlib.sha1(f"blob {len(b)}\0".encode()+b).hexdigest()==e["sha"]
        lines=b.decode("utf8").split("\n")
        hits={k:[i+1 for i,line in enumerate(lines) if p.search(line)] for k,p in patterns.items()}
        files.append(dict(path=e["path"],git_blob=e["sha"],bytes=len(b),sha256=sha(b),hits=hits))
        for line in sorted({n for ns in hits.values() for n in ns}):
            contexts.append("\nFILE "+e["path"]+" LINE "+str(line)+"\n"+"\n".join(f"{j+1}: {lines[j]}" for j in range(max(0,line-13),min(len(lines),line+13))))
    p=GEN/"COMMUNITY_CONTEXT.txt";p.write_text("\n".join(contexts),encoding="utf8",newline="\n")
    save("COMMUNITY_SEARCH.json",dict(created_utc=stamp(),pin=PIN,tree_sha256=digest(base/"tree.json"),queries=queries,files=files,
        totals={k:sum(len(r["hits"][k]) for r in files) for k in queries},line_convention="Literal newline, matching GitHub",context=dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=digest(p))))
    print(json.dumps(dict(files=len(files),totals={k:sum(len(r["hits"][k]) for r in files) for k in queries})),flush=True)


def wiki_cells():
    regular=Image.open(GEN/"wiki/Glyphs_translation_regular.png").convert("RGB")
    orb=Image.open(GEN/"wiki/Glyphs_translation_orb_runes.png").convert("RGB")
    gold=(248,202,95);red=(255,139,94);pink=(248,109,106)
    tables=[]
    def grid(name,image,letters,left,right,y0,y1,row_colour,edges=None):
        if edges is None:
            a=np.array(image)
            # Cell separators, using the labelled row's midline, are exact gray.
            ref=100 if y0<300 else 344
            xs=[x for x in range(left,right) if tuple(a[ref,x])==(99,99,99) and (x==left or tuple(a[ref,x-1])!=(99,99,99))]
            edges=[left]+[x+2 for x in xs]+[right]
        assert len(edges)==len(letters)+1,(name,edges,len(letters))
        for i,c in enumerate(letters):
            rect=[edges[i],y0,edges[i+1]-2,y1]
            crop=np.array(image.crop(rect))
            mask=tight(tuple(tuple(map(int,row)) for row in np.all(crop==row_colour,axis=2)))
            if not mask:
                tables.append(dict(table=name,character=c,rect=rect,blank=True));continue
            a=np.array(mask,dtype=np.uint8)
            lengths=[]
            for vector in [*a,*a.T]:
                boundaries=np.r_[0,np.nonzero(vector[1:]!=vector[:-1])[0]+1,len(vector)]
                lengths.extend(np.diff(boundaries).tolist())
            scale=math.gcd(*lengths)
            if scale>1:
                b=a[::scale,::scale]
                assert np.array_equal(np.repeat(np.repeat(b,scale,0),scale,1),a)
                mask=tuple(tuple(map(int,row)) for row in b)
            tables.append(dict(table=name,character=c,rect=rect,colour=list(row_colour),integer_pixel_scale=scale,
                mask=mask,dimensions=[len(mask[0]),len(mask)],ink=sum(map(sum,mask)),mask_sha256=sha(bytes(v for row in mask for v in row))))
    import string
    for label,y0,y1,colour in [("regular_upper_tall",140,176,gold),("regular_upper_short",180,216,red),("regular_upper_alternate",220,260,pink)]:
        grid(label,regular,string.ascii_uppercase,48,1036,y0,y1,colour)
    grid("regular_lower",regular,string.ascii_lowercase,48,932,378,420,gold)
    for label,y0,y1,colour in [("regular_numbers_tall",140,176,gold),("regular_numbers_short",180,216,red),("regular_numbers_alternate",220,260,pink)]:
        grid(label,regular,"0123456789",1076,1456,y0,y1,colour)
    for label,y0,y1,colour in [("regular_punctuation_tall",140,176,gold),("regular_punctuation_short",180,216,red)]:
        grid(label,regular,",.?'!",1496,1686,y0,y1,colour)
    grid("regular_symbols",regular,"@#%&*()_+-={}\\:;<>/",1040,1686,378,420,gold)
    a=np.array(orb)
    xs=[x for x in range(4,1604) if tuple(a[10,x])==(99,99,99) and tuple(a[10,x-1])!=(99,99,99)]
    grid("orb_finnish",orb,string.ascii_uppercase+"ÅÄÖ,.",4,1604,78,142,(255,0,0),[4]+[x+2 for x in xs]+[1604])
    return tables


def compare():
    cells=wiki_cells()
    save("WIKI_CELLS.json",cells,True)
    targets_list=targets()
    records=[]
    nonempty=[r for r in cells if not r.get("blank")]
    for i,target in enumerate(targets_list,1):
        scores=[]
        for rec in nonempty:
            mask=rec["mask"]
            d4=max(((iou(target,m),t) for t,m in variants(mask)),key=lambda v:v[0])
            padded=max(((iou(square(target),square(m)),t) for t,m in variants(mask)),key=lambda v:v[0])
            changed={}
            for altered,edit in edits(mask):
                for transform,m in variants(altered):
                    changed.setdefault(m,(transform,edit))
            stroke=max(((iou(target,m),*witness) for m,witness in changed.items()),key=lambda v:v[0])
            h,w=len(mask),len(mask[0])
            margin=tuple(tuple(0 if x in (0,w+1) or y in (0,h+1) else mask[y-1][x-1] for x in range(w+2)) for y in range(h+2))
            external={}
            for altered,edit in edits(margin):
                for transform,m in variants(altered):external.setdefault(m,(transform,edit))
            extended=max(((iou(target,m),*witness) for m,witness in external.items()),key=lambda v:v[0])
            scores.append(dict(table=rec["table"],character=rec["character"],rect=rec["rect"],native_iou=iou(target,mask),
                d4_iou=d4[0],transform=d4[1],square_iou=padded[0],square_transform=padded[1],stroke_iou=stroke[0],stroke_transform=stroke[1],stroke=stroke[2],
                extended_iou=extended[0],extended_transform=extended[1],extended_stroke=extended[2]))
        records.append(dict(glyph=f"U{i}",scores=scores,top={k:sorted(scores,key=lambda r:(-r[k],r["table"],r["character"]))[:8] for k in ["native_iou","d4_iou","square_iou","stroke_iou","extended_iou"]}))
        print(json.dumps(dict(glyph=f"U{i}",d4=records[-1]["top"]["d4_iou"][:2])),flush=True)
    save("WIKI_COMPARISON.json",dict(created_utc=stamp(),metric="Reuse exact area-IoU, tight independent-axis normalization, all D4 transforms, centred-square sensitivity and single solid line-toggle sensitivity, inside tight glyph or 1-native-pixel exterior margin. Exact uniform integer upscaling removed first. No edit penalty; resemblance alone is not identity.",
        cells=len(cells),nonempty=len(nonempty),blank=[{k:r[k] for k in ("table","character","rect")} for r in cells if r.get("blank")],targets=records))
    # Verify extraction labels and compare shapes visually, including every cell.
    sheet=Image.new("RGB",(1000,80*((len(nonempty)+9)//10)),"#202028")
    d=ImageDraw.Draw(sheet)
    for i,r in enumerate(nonempty):
        x=(i%10)*100;y=(i//10)*80
        d.text((x+3,y+2),r["table"].replace("regular_","").replace("upper_","U_")[:13],fill="white")
        d.text((x+3,y+15),r["character"],fill="white")
        draw_mask(d,r["mask"],x+20,y+30,4)
    sheet.save(GEN/"wiki/ALL_DOCUMENTED_GLYPHS.png")


def contexts():
    """Join every hit to all source aliases and create a local visual browser."""
    inventories=[json.loads((GEN/name).read_bytes()) for name in ("IMAGE_INVENTORY.json","DECODED_IMAGE_INVENTORY.json")]
    aliases=defaultdict(list)
    for inv in inventories:
        for r in inv:aliases[r["sha256"]].append(r)
    image_ids={};catalog=[];rows=[];file_counts=defaultdict(Counter);selected=[];isolated=[];mode_counts=Counter();scales=Counter()
    active=None;rgba=None;packed=None;holes=None;im=None
    for name in ("EXACT_HITS_v2.jsonl","EXTRA_EXACT_HITS_v2.jsonl"):
        with (GEN/name).open(encoding="utf8") as f:
            for line_index,line in enumerate(f,1):
                r=json.loads(line);key=(r["image_sha256"],r["frame"])
                if key!=active:
                    im=Image.open(ROOT/aliases[key[0]][0]["path"]);im.seek(key[1]);im=im.convert("RGBA")
                    rgba=np.array(im);packed=rgba.copy();packed[packed[:,:,3]==0]=0;packed=np.ascontiguousarray(packed).view(np.uint32).reshape(rgba.shape[:2]);holes=rgba[:,:,3]==0;active=key
                if key not in image_ids:
                    image_ids[key]=len(catalog)
                    catalog.append(dict(sha256=key[0],frame=key[1],size=list(im.size),aliases=aliases[key[0]]))
                x,y,x1,y1=r["rect"];s=r["scale"]
                # A complete glyph should have a clear one-native-pixel moat.
                cx,cy,cx1,cy1=max(0,x-s),max(0,y-s),min(im.width,x1+s),min(im.height,y1+s)
                complete_border=(cx==x-s and cy==y-s and cx1==x1+s and cy1==y1+s)
                if r["mode"]=="alpha_zero":m=holes[cy:cy1,cx:cx1].copy()
                elif r["mode"]=="alpha_positive":m=(~holes[cy:cy1,cx:cx1]).copy()
                else:
                    col=struct.unpack("<I",bytes(r["colour"]))[0];m=(packed[cy:cy1,cx:cx1]==col)
                m[y-cy:y1-cy,x-cx:x1-cx]=False
                clear=bool(complete_border and not m.any())
                glyphs=sorted({v["glyph"] for v in r["labels"]})
                mode_counts[r["mode"]]+=1;scales[s]+=1
                for glyph in glyphs:file_counts[key][glyph]+=1
                r.update(hit_file=name,line=line_index,image_index=image_ids[key],isolated_one_pixel=clear)
                code=sum((1<<(int(g[1:])-1)) for g in glyphs)
                rows.append([image_ids[key],x,y,s,code,r["mode"],clear])
                paths=[v["name"] for v in aliases[key[0]]]
                interesting=any(re.search(r'rune|glyph|altar|mountain/hall|trailer/mountain_hall|victoryroom|demonic|message|text|sign_',n) for n in paths)
                if clear:isolated.append(r)
                if interesting and not any('/fonts/generated/' in n for n in paths):selected.append(r)
    save("VISUAL_INDEX.json",dict(images=catalog,rows=rows),True)
    save("ISOLATED_HITS.json",isolated,True)
    save("TEXT_ASSET_HITS.json",selected,True)
    # Compact per-hit-file counts stay committed; complete coordinates remain
    # in hashed generated JSONL, and the browser shows every surrounding crop.
    summary=[dict(image_sha256=k[0],frame=k[1],hits=dict(v),aliases=[dict(source=r["source"],name=r["name"]) for r in aliases[k[0]]]) for k,v in file_counts.items()]
    for index in range(0,len(summary),350):save(f"HIT_FILES_{index//350+1:02d}.json",summary[index:index+350])
    blob="const audit="+json.dumps(dict(images=catalog,rows=rows),separators=(",",":"))+";\n"
    (GEN/"HIT_DATA.js").write_text(blob,encoding="utf8",newline="\n")
    page='''<!doctype html><meta charset="utf-8"><title>Altar exact-mask hits</title>
<style>body{font:15px monospace;background:#202028;color:white}input{width:450px}td{padding:7px;vertical-align:top}a{color:#9df}.crop{position:relative;overflow:hidden;background:#666}.crop img{position:absolute;image-rendering:pixelated}.mark{position:absolute;border:1px solid #00ff80;box-sizing:border-box;pointer-events:none}</style>
<h1>Every exact pixel-mask hit, with surrounding image</h1><p>Filter by source path or U1..U7. Coordinates are native, half-open. A hit can be an incidental fragment; the green box is not a letter identification. PSD/PLZ aliases name the original source.</p>
<input id="q" placeholder="Path contains"><select id="g"><option value="0">All seven</option><option value="1">U1</option><option value="2">U2</option><option value="4">U3</option><option value="8">U4</option><option value="16">U5</option><option value="32">U6</option><option value="64">U7</option></select><label><input type="checkbox" id="iso" style="width:auto">Clear border only</label><button id="prev">Previous</button><button id="next">Next</button><p id="count"></p><table id="hits"></table><script src="HIT_DATA.js"></script><script>
let page=0;const size=60;function show(){let query=document.getElementById('q').value.toLowerCase(),g=+document.getElementById('g').value,iso=document.getElementById('iso').checked;
let found=audit.rows.filter(r=>(!g||(r[4]&g))&&(!iso||r[6])&&audit.images[r[0]].aliases.some(a=>a.name.toLowerCase().includes(query)));page=Math.max(0,Math.min(page,Math.ceil(found.length/size)-1));document.getElementById('count').textContent=found.length+' hits; page '+(page+1);let table=document.getElementById('hits');table.replaceChildren();for(let r of found.slice(page*size,(page+1)*size)){let im=audit.images[r[0]],a=im.aliases[0],x=r[1],y=r[2],s=r[3],z=4/s,cx=Math.max(0,x-24*s),cy=Math.max(0,y-8*s),cw=Math.min(im.size[0]-cx,52*s),ch=Math.min(im.size[1]-cy,20*s),tr=document.createElement('tr'),td=document.createElement('td'),other=document.createElement('td'),box=document.createElement('div'),img=document.createElement('img'),mark=document.createElement('div');td.textContent=im.aliases.map(a=>a.source+':'+a.name).join(' | ')+' frame '+im.frame+' xy '+x+','+y+' scale '+s+' '+r[5]+' clear-border '+r[6];box.className='crop';box.style.width=cw*z+'px';box.style.height=ch*z+'px';img.src=a.path.replace('results/altar_glyph_identification_20261023/generated/','');img.style.width=im.size[0]*z+'px';img.style.height=im.size[1]*z+'px';img.style.left=-cx*z+'px';img.style.top=-cy*z+'px';mark.className='mark';mark.style.left=(x-cx)*z+'px';mark.style.top=(y-cy)*z+'px';mark.style.width=16+'px';mark.style.height=16+'px';box.append(img,mark);other.append(box);tr.append(td,other);table.append(tr)}}for(let id of ['q','g','iso'])document.getElementById(id).oninput=()=>{page=0;show()};document.getElementById('prev').onclick=()=>{page--;show()};document.getElementById('next').onclick=()=>{page++;show()};show();</script>'''
    (GEN/"HITS.html").write_text(page,encoding="utf8",newline="\n")
    # Small numbered contact sheets for direct review of text-bearing contexts
    # and every isolated candidate outside the giant ordinary font atlases.
    def sheets(label,chosen):
        cache={}
        for start in range(0,len(chosen),48):
            batch=chosen[start:start+48];sheet=Image.new("RGB",(1500,125*((len(batch)+2)//3)),"#202028");d=ImageDraw.Draw(sheet)
            for j,r in enumerate(batch):
                k=(r["image_sha256"],r["frame"])
                if k not in cache:
                    temp=Image.open(ROOT/aliases[k[0]][0]["path"]);temp.seek(k[1]);cache[k]=temp.convert("RGBA")
                picture=cache[k];x,y,x1,y1=r["context_rect"];crop=picture.crop((x,y,x1,y1));zoom=4/r["scale"]
                crop=crop.resize((round(crop.width*zoom),round(crop.height*zoom)),Image.Resampling.NEAREST)
                bg=Image.new("RGBA",crop.size,"#666666");bg.alpha_composite(crop)
                xx=(j%3)*500;yy=(j//3)*125
                d.text((xx+3,yy+2),f"{start+j} "+aliases[k[0]][0]["name"][-67:],fill="white")
                d.text((xx+3,yy+16),','.join(sorted({v['glyph'] for v in r['labels']}))+f" {r['rect']} s{r['scale']} "+r["mode"]+f" clear={r['isolated_one_pixel']}",fill="white")
                sheet.paste(bg.convert("RGB"),(xx+3,yy+33))
                tx=xx+3+round((r["rect"][0]-x)*zoom);ty=yy+33+round((r["rect"][1]-y)*zoom)
                d.rectangle((tx,ty,tx+15,ty+15),outline="#00ff80")
            p=GEN/"contact"/f"{label}_{start//48+1:03d}.png";p.parent.mkdir(exist_ok=True);sheet.save(p)
    # Do not duplicate already selected candidates in the isolated-only sheet.
    sheets("text",selected)
    isolated_other=[r for r in isolated if r not in selected and not any('/fonts/generated/' in v['name'] for v in aliases[r['image_sha256']])]
    sheets("isolated",isolated_other)
    save("CONTEXTS.json",dict(created_utc=stamp(),total_hit_windows=len(rows),hit_images=len(catalog),modes=dict(mode_counts),scales=dict(scales),
        isolated=len(isolated),text_asset_windows=len(selected),other_isolated_non_generated_font=len(isolated_other),
        definition="One-scale-pixel clear foreground moat around the entire window; useful whole-glyph filter, not an identification. All hit windows, not just isolated ones, retained in HITS.html and hashed JSONL. Text assets selected by explicit filename expression in source.",
        viewer="generated/HITS.html",text_contact_sheets=(len(selected)+47)//48,other_isolated_contact_sheets=(len(isolated_other)+47)//48))
    print(json.dumps(dict(hits=len(rows),images=len(catalog),isolated=len(isolated),text=len(selected),other_isolated=len(isolated_other))),flush=True)


def font_contexts():
    index=json.loads((GEN/"VISUAL_INDEX.json").read_bytes())["images"]
    isolated=json.loads((GEN/"ISOLATED_HITS.json").read_bytes())
    records=[];inputs={};cache={}
    for hit in isolated:
        image=index[hit["image_index"]];a=image["aliases"][0]
        if "/fonts/generated/" not in a["name"]:continue
        meta=INSTALL/Path(a["name"]).with_suffix(".bin")
        if meta not in cache:
            b=meta.read_bytes();version,n=struct.unpack_from(">2I",b)
            png=b[8:8+n].decode("utf8");height,charspace,wordspace,count=struct.unpack_from(">3fI",b,8+n)
            assert version==1 and len(b)==24+n+32*count
            quads=[]
            for row in struct.iter_unpack(">I7f",b[24+n:]):
                code,x,y,w,h,ox,oy,advance=row
                if w>0 and h>0:quads.append(dict(codepoint=code,character=chr(code),rect=[x,y,x+w,y+h]))
            cache[meta]=quads
            inputs[str(meta)]=dict(bytes=len(b),sha256=sha(b),entries=count,image=png)
        x,y,x1,y1=hit["rect"]
        matches=[r for r in cache[meta] if r["rect"][0]<=x and r["rect"][1]<=y and r["rect"][2]>=x1 and r["rect"][3]>=y1]
        assert len(matches)==1,(a["name"],hit["rect"],matches)
        q=matches[0];im=Image.open(ROOT/a["path"]).convert("RGBA")
        qrect=list(map(int,q["rect"]));crop=im.crop(qrect);arr=np.array(crop)
        alpha=arr[:,:,3]>0
        outside=alpha.copy();outside[y-qrect[1]:y1-qrect[1],x-qrect[0]:x1-qrect[0]]=False
        records.append(dict(glyph=sorted({x["glyph"] for x in hit["labels"]}),image=a["name"],hit_rect=hit["rect"],mode=hit["mode"],colour=hit["colour"],font_metadata=str(meta),quad=q,
            alpha_foreground_pixels_outside_hit=int(outside.sum()),meaning="Exact flat-colour core only, inside a larger antialiased character; not an independent altar-rune identity."))
    save("FONT_CONTEXTS.json",dict(created_utc=stamp(),format="Big-endian version, UTF-8 image-path length/path, three floats, quad count; each quad is codepoint plus seven floats. All lengths/counts checked against file end.",inputs=inputs,hits=records))
    print(json.dumps(records,ensure_ascii=True),flush=True)


def validate():
    groups=templates();rng=np.random.default_rng(20261023)
    planted=0
    for mode in ("alpha_zero","alpha_positive","single_rgba_colour"):
        for scale in range(1,5):
            cell=4*scale+7;arr=rng.integers(20,220,(7*cell,8*cell,4),dtype=np.uint8);arr[:,:,3]=255
            if mode=="alpha_positive":arr[:,:,3]=0
            expect=[]
            for i,target in enumerate(targets()):
                for j,(transform,m) in enumerate(variants(target)):
                    x=j*cell+3;y=i*cell+3
                    mask=np.repeat(np.repeat(np.array(m,bool),scale,0),scale,1)
                    region=arr[y:y+4*scale,x:x+4*scale]
                    if mode=="alpha_zero":region[mask,3]=0
                    elif mode=="alpha_positive":region[mask,3]=255
                    else:region[mask]=[250,5,7,255]
                    code=sum(v<<(dy*4+dx) for dy,row in enumerate(m) for dx,v in enumerate(row))
                    expect.append((x,y,scale,code))
            found={(x,y,s,c) for x,y,s,c,m,col in scan_array(arr,groups)}
            assert set(expect)<=found,(mode,scale,set(expect)-found)
            planted+=len(expect)
    # Independent brute-force full-window oracle, no sampled bit-code filter.
    brute_checks=0
    for n in range(12):
        arr=rng.integers(0,3,(13,14),dtype=np.uint8)
        rgba=np.zeros((13,14,4),np.uint8);rgba[:,:,:3]=arr[:,:,None]*90;rgba[:,:,3]=255
        m=np.array(targets()[n%7],bool)
        rgba[3:7,4:8][m]=[222,123,5,255]
        got={(x,y,s,c) for x,y,s,c,mode,col in scan_array(rgba,groups)}
        ref=set()
        for scale in range(1,4):
            for y in range(13-4*scale+1):
                for x in range(14-4*scale+1):
                    win=rgba[y:y+4*scale,x:x+4*scale]
                    for code in groups:
                        pattern=np.repeat(np.repeat(np.array([(code>>i)&1 for i in range(16)],bool).reshape(4,4),scale,0),scale,1)
                        first=np.argwhere(pattern)[0];foreground=win[first[0],first[1]]
                        if np.array_equal(np.all(win==foreground,axis=2),pattern):ref.add((x,y,scale,code))
        assert got==ref,(n,got^ref)
        brute_checks+=1
    # Raw unedited native ordinary controls against all documented A-Z forms.
    from altar_keyword_audit import ORDINARY
    altar=Image.open(GEN/"images/october2020/data/biome_impl/altar_visual.png").convert("RGBA")
    cells=json.loads((GEN/"WIKI_CELLS.json").read_bytes())
    letters=[r for r in cells if not r.get("blank") and r["table"].startswith("regular_") and r["character"].isascii() and r["character"].isalpha()]
    for r in letters:r["mask"]=tuple(tuple(row) for row in r["mask"])
    controls=[]
    for x,right,c in ORDINARY:
        m=tight(tuple(tuple(int(altar.getpixel((xx,y))[3]==0) for xx in range(x,right)) for y in range(72,76)))
        scores={letter:max(iou(m,r["mask"]) for r in letters if r["character"].upper()==letter) for letter in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}
        rank=1+sum(v>scores[c]+1e-12 for v in scores.values())
        controls.append(dict(character=c,expected_score=scores[c],rank=rank,best=[k for k,v in scores.items() if abs(v-max(scores.values()))<1e-12]))
    save("VALIDATION.json",dict(created_utc=stamp(),seed=20261023,planted_all_D4_scales_channels=planted,independent_brute_arrays=brute_checks,ordinary_native_controls=controls,
        corrections=["First main search interrupted before first 250-file progress marker; working-memory strip and lookup optimization restarted it with identical exhaustive target, preserving the initial ignored hit file.",
        "Symbols table initially had a label-count assertion failure; all 19 labels checked visually before scoring.",
        "PSD initial Pillow seek and old psd-tools incompatibility replaced with psd-tools 1.26.0.",
        "FastLZ DLL required an explicit export. PLZ header inspection then identified signed negative dimensions in ten files and two raw-storage files; all 190 decoded with exact length checks. Absolute negative extents are a declared sensitivity, not a runtime claim."],
        limits="Controls validate exact matching and arithmetic only. They do not authenticate any historical glyph identity or supply cipher-gate credit."))
    print(json.dumps(dict(planted=planted,brute=brute_checks,ordinary=controls)),flush=True)


def conclusions():
    import math
    import string
    phrases=["A BAD MAGIC CARD TRICK","A BAD MAGIC TRICK","A BAD MAGICK TRICK","A BAD QUICK GAME","A BAD STICK GAME","A BAD QUACK MAGIC","A BAD STACK MAGIC","A BAD RISK MAGIC","A BAD DARK MAGICKS","A BAD DARK MAGIC TIME","A BAD DARK MAGIC TICK","A BAD MAGIC QUICK","A BAD MAGIC STICKS","A BAD MAGIC RISK","A BAD MAGIC RACKS"]
    candidates=[]
    for phrase in phrases:
        key="".join(dict.fromkeys(c for c in phrase if c in string.ascii_uppercase))
        alphabet=key+"".join(c for c in string.ascii_uppercase if c not in key)
        compatible=alphabet.startswith("ABD") and alphabet[10:18]=="EFHJLNOP"
        candidates.append(dict(literal=phrase,distinct_key=key,mixed_alphabet=alphabet,compatible_A_start=compatible,compatible_Q_suffix=compatible and alphabet[18]=="Q",status="Conditional example only, no glyph authentication or Eye trial"))
    assert all(r["compatible_A_start"] for r in candidates)
    save("KEYWORD_CONSTRAINTS.json",dict(created_utc=stamp(),identified_positions={},model="A..Z first-occurrence key plus unused alphabetical suffix, beginning ABD, seven cells finish the nonalphabetical prefix, EFHJLNOP is suffix; neither edge fragment authenticated.",
        forced_seven_members=list("CGIKM"),other_members="Any two distinct Q..Z, or R..Z if next suffix letter is confirmed Q",orders_without_Q=math.comb(10,2)*math.factorial(7),orders_with_Q=math.comb(9,2)*math.factorial(7),
        examples=candidates,example_limit="Not an exhaustive dictionary or a finite list of literal phrases: repetitions and extra already-used letters create infinitely many equivalent literal keys. Most examples adapt the community's missing-A phrase constructions by adding initial A to match this note's A-start model.",
        cipher_run=dict(released=False,reason="No newly well-supported complete keyword differs from ABDMGICRTK. The owner's conditional sweep trigger was not met.",eye_file_reads=0,unknown_key_fits=0,gate_credit=0)))
    path="corpus/threads/silmä-novel-1063583558154854521.md"
    crypto="corpus/threads/silmä-cryptography-817530812454010910.md"
    def url(p,line):return f"https://github.com/lamia-zamia/Noita_eyes/blob/{PIN}/"+urllib.parse.quote(p)+f"#L{line}"
    findings=[
        dict(date="2025-04-23",author="Alexander and Lymm",url=url(path,9167),classification="Conditional missing-letter argument, not position identifications",claim="Alexander explicitly distinguishes readable BD/EFHJLNOP from deduced ACGIKM; Lymm favors a keyword interpretation and MAGICK from thematic and ring support. No independent labelled glyph exemplar supplied."),
        dict(date="2025-06-11",author="REDHAT and gonzo",url=url(path,13366),classification="Unresolved artwork history",claim="They question unfinished-font and straight A..P explanations, discuss modern ring runes appearing in the same trailer, and retain uncertainty. Co-occurrence does not date when each asset was drawn."),
        dict(date="2025-09-18",author="gonzo",url=url(path,31535),classification="Second-hand attribution, unverified",claim="Calls the altar alphabet a theory lacking hard evidence and says its artist no longer remembers details. No direct artist statement or interview link appears in this inspected context."),
        dict(date="2025-12-20",author="Chase The Magic Dragon",url=url(path,38932),classification="Tentative resemblance, retracted/ambiguous target",claim="Suggests a mirrored M resemblance involving altar/ring symbols, then says they misunderstood and thinks L. Does not fix a defensible U1..U7 label."),
        dict(date="2025-12-24",author="Lymm",url=url(path,39284),classification="Explicit reconstruction, not discovered back-side artwork",claim="Constructs an imagined reverse alphabet and edits the squashed digits. Proposed BDMAGICK0 prefix implies U1=M,U2=A,U3=G,U4=I,U5=C,U6=K,U7=0 under that older interpretation, not independently read letters."),
        dict(date="2026-05-04",author="Lymm, Sam, TheNickofTime",url=url(path,65120),classification="Word/letter-set construction",claim="Construct alternatives such as quick/stick/stack/risk phrases from missing CGIKM plus two high letters, then magic trick and card trick. The order changes to fit the phrase; it is not derived from seven pixel labels."),
        dict(date="2026-05-10",author="Lymm",url=url(crypto,97744),classification="Proposed explicit seven-position mapping, guess",mapping=dict(zip([f"U{i}" for i in range(1,8)],"MGICRTK")),claim="Displays [A]BDMGICRTKEFHJLNOP[...] and explains treating the old separator as a letter and A as edge fragment or deleted. This maps each U only by adopting the new phrase."),
        dict(date="2026-05-10",author="Divides By Zero",url=url(crypto,97784),classification="Negative local observation and alternative guess",claim="Says the middle symbol is absent from runes.png and proposes bad magicks if it is a high letter. Not a glyph identification. This run's exact search likewise finds no target window in data/buildings_gfx/runes.png."),
        dict(date="2026-06-30",author="Lymm",url=url(crypto,106858),classification="Restatement of speculation",claim="Restates the imagined wraparound alphabet and card-trick phrase, explicitly as an idea; supplies no new labelled glyph evidence."),
    ]
    save("COMMUNITY_FINDINGS.json",dict(created_utc=stamp(),pin=PIN,findings=findings,limit="Search covers all 96 verified thread files with recorded queries. Focused contexts above were read. This does not authenticate unexported attachments or claim every exported line was read.",independent_U_identifications=0))
    sheets=sorted((GEN/"contact").glob("*.png"))
    save("INSPECTION.json",dict(created_utc=stamp(),direct_review=dict(text_windows=592,text_sheets=13,other_isolated_windows=5,other_isolated_sheets=1,documented_nonempty_cells=157),
        sheets=[dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=digest(p)) for p in sheets],
        conclusions="All 592 selected text-asset windows and five other non-atlas isolated contexts directly inspected. Fourteen self-rune matches are the material and visual copies of the same altar. Other selected hits are texture fragments or partial ordinary lettering. Ten isolated large-atlas flat-colour pockets checked against bin metadata; none is an entire rune. Unselected bulk windows are catalogued but not all visually read.",
        correction_to_font_contexts="FONT_CONTEXTS alpha_foreground_pixels_outside_hit counts alpha-positive pixels; these ordinary atlases can be opaque, so this is not a rune-stroke count. Exact hits include black background pockets and antialias shades inside labelled CJK character rectangles, not necessarily a white foreground core.",
        confidence="No U1..U7 identified. Exact recurrence in altar.png establishes shared artwork only. No evidence here establishes that seven forms were deliberately altered from a known alphabet."))


def manifest():
    # Direct files plus hierarchical image inventories keep the committed index
    # small while hashing every extracted file through the inventory receipts.
    direct=[]
    for p in sorted(GEN.rglob("*")):
        if not p.is_file():continue
        rel=p.relative_to(GEN)
        if rel.parts[0] in {"deps","images","decoded","compressed"}:continue
        direct.append(dict(path=p.relative_to(OUT).as_posix(),bytes=p.stat().st_size,sha256=digest(p)))
    inventories=[]
    for name in ("IMAGE_INVENTORY.json","EXTRA_IMAGE_INVENTORY.json","DECODED_IMAGE_INVENTORY.json"):
        entries=json.loads((GEN/name).read_bytes())
        for r in entries:
            p=ROOT/r["path"];assert p.stat().st_size==r["bytes"] and digest(p)==r["sha256"]
        inventories.append(dict(path="generated/"+name,files=len(entries),bytes=(GEN/name).stat().st_size,sha256=digest(GEN/name)))
    save("MANIFEST.json",dict(created_utc=stamp(),python=sys.version,numpy=np.__version__,pillow=PILLOW,script_sha256=digest(Path(__file__)),
        dependencies=["numpy==2.2.6","Pillow==12.0.0 (reused prior ignored dependency directory)","attrs==25.3.0","psd-tools==1.26.0","Clang; upstream FastLZ 0.5.0 at pinned b1342dabcf5257ab303743c9332fe75e9147a011"],
        commands=["python -m pip install --target results/altar_glyph_identification_20261023/generated/deps numpy==2.2.6 attrs==25.3.0 psd-tools==1.26.0 --no-deps",
        *[f"python scripts/altar_glyph_identification.py {c}" for c in ("scope","extract","extras","decode","search","search_extra","wiki","community","compare","contexts","font_contexts","validate","conclusions","manifest")]],
        replay_policy="Create a fresh output directory by changing OUT/GEN constants in an explicitly owned copy. Compact receipts refuse overwrite. Initial failed/interrupted outputs remain ignored and are not needed for scientific replay.",
        seeds=[20261023],hierarchical_inventories=inventories,direct_generated=direct,
        compressed_files="Every PLZ member's raw SHA-256/size is in DECODING.json, with decoded pixel and PNG hashes. Dependencies and built DLL/OBJ/LIB are ignored, reproduced by pinned versions/source/build command."))
    print(json.dumps(dict(inventory_files=sum(r["files"] for r in inventories),direct_files=len(direct),verified=True)),flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=["scope","extract","extras","decode","search","search_extra","wiki","community","compare","contexts","font_contexts","validate","conclusions","manifest"])
    args=parser.parse_args()
    OUT.mkdir(parents=True,exist_ok=True);GEN.mkdir(exist_ok=True)
    if args.command=="search_extra":search(True)
    else:globals()[args.command]()


if __name__=="__main__":main()
