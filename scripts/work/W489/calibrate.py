"""W489. Run from repository root with -B. No ciphertext dependencies."""
import hashlib
import json
import math
from collections import Counter
from pathlib import Path
import random
import re
import sys
import unicodedata

import numpy as np

OUT = Path("results/work/W489")
BULK = Path("generated/work_W489")
OLD = Path("results/word_cap_redteam_20261101")
SIZES = (110, 300, 1027)
BITS = 413.899300670
MAX = math.log2(41)
COEF = 0.5 / math.log(2)
SEED = 20261203489
ED = {"EN": 5186, "FI": 7000}
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W363"))
from corpus import book_bytes, sections
sys.path.pop(0)


def save(name, value):
    (OUT / (name + ".json")).write_text(json.dumps(value, indent=1, allow_nan=False) + "\n")


def sha(blob):
    return hashlib.sha256(blob).hexdigest()


def top(words):
    return [w for w, c in Counter(words).most_common(41)]


def entropy(counter):
    n = sum(counter.values())
    return math.fsum(c / n * math.log2(n / c) for c in counter.values())


def estimates(seq):
    words = Counter(seq)
    edges = Counter(zip(seq, seq[1:]))
    pred = Counter(seq[:-1])
    h = entropy(words)
    cond = entropy(edges) - entropy(pred)
    return [h, h + COEF * (len(words)-1)/len(seq), cond,
            cond + COEF * (len(edges)-len(pred))/(len(seq)-1)]


def source(lang):
    data = book_bytes(lang)
    raw = data.decode()
    text = unicodedata.normalize("NFC", raw).upper()
    assert len(text) == len(raw) and text == raw.upper()
    pattern = r"[A-Z]+" if lang == "EN" else r"[A-ZÄÖÅ]+"
    body = text.split("*** END")[0].split("***")[2]
    allwords = re.findall(pattern, body)
    book = ED[lang]
    old = json.loads((OLD / f"BOOK_{book}.json").read_text())
    norm = sha(" ".join(allwords).encode())
    assert old["original_source_metadata"]["sha256"] == sha(data)
    assert norm == old["normalized_text_sha256"]
    vocab = top([x.casefold() for x in allwords])
    hist = [x.casefold() for x in allwords if x.casefold() in vocab]
    oldrow, = [x for x in json.loads((OLD / "FILTERED_REPLICATION.json").read_text())["rows"]
               if x["V"] == 41 and x["book"] == book]
    h, _, hc, _ = estimates(hist)
    ic = sum(c*(c-1) for c in Counter(hist).values()) / (len(hist)*(len(hist)-1))
    assert (len(allwords), len(hist)) == (oldrow["total_tokens"], oldrow["retained"])
    assert max(abs(oldrow[k] - v) for k, v in zip(("H0","H1","IC"), (h,hc,ic))) < 1e-10
    # Match raw lines so CRLF occupies two original code points.
    if lang == "EN":
        rx, end = r"^RUNE [IVXL]+\.\r?\n[^\n]+\n", raw.index("\nEPILOGUE")
    else:
        rx, end = r"^ +[^\W\d_]+ runo *\r?\n", raw.index("*** END")
    heads = list(re.finditer(rx, raw[:end], re.M))
    assert len(heads) == 50
    check = sections(lang, data)
    verse = []
    for rune, (head, stop) in enumerate(zip(heads, [m.start() for m in heads[1:]]+[end]), 1):
        piece = text[head.end():stop]
        if "BOOK II" in piece:
            assert lang == "EN" and rune == 24
            piece = piece[:piece.index("BOOK II")]
        matches = list(re.finditer(pattern, piece))
        alt = check[rune].removesuffix(" BOOK II")
        assert [x.group() for x in matches] == re.findall(pattern, alt)
        verse.extend((x.group().casefold(), rune, head.end()+x.start(), head.end()+x.end()) for x in matches)
    return verse, vocab, dict(raw_sha=sha(data), normalized_sha=norm, tokens=len(allwords),
                              retained=len(hist), H0=h, H1=hc, IC=ic)


def project(lang, verse, vocab, mode):
    train = [w for w,r,a,b in verse if r <= 25]
    if mode == "split":
        vocab = top(train)
    codes = {w:i for i,w in enumerate(vocab)}
    assert len(codes) == 41
    keep = [(codes[w], i, r, a, b) for i,(w,r,a,b) in enumerate(verse) if r > 25 and w in codes]
    seq, idx, rune, lo, hi = map(list, zip(*keep))
    tag = lang + "_" + mode
    # Compact reproducible offsets for all windows, including every interior word.
    (OUT / (tag+".tsv")).write_text("code\tverse_index\trune\tstart\tstop\n"+
        "".join("\t".join(map(str,row))+"\n" for row in keep))
    ref = estimates(seq)
    counts = Counter(seq)
    held = len(verse)-len(train)
    return seq, np.array(keep), dict(vocabulary=vocab, counts=[counts[i] for i in range(41)],
        training=len(train), held=held, retained=len(seq), discarded_fraction=1-len(seq)/held,
        H0=ref[0], H1=ref[2], L0=BITS/(MAX-ref[0]), L1=BITS/(MAX-ref[2]))


def q(values):
    return np.quantile(values,[.05,.5,.95]).tolist()


def describe(x, target):
    x = np.asarray(x)
    finite = x < MAX
    out = dict(mean=float(x.mean()), se=float(x.std(ddof=1)/math.sqrt(x.size)),
               ref=target, mean_error=float(x.mean()-target), error=q(x-target),
               nonpositive=int((~finite).sum()))
    if target >= MAX or not finite.any():
        return out
    length = BITS/(MAX-x[finite])
    lref = BITS/(MAX-target)
    a,b,c = q(length)
    out.update(Lref=lref, L=[a,b,c], shift=b/lref-1, factor=c/a,
               material=abs(b/lref-1)>=.1 or c/a>=2)
    return out


LABELS = ["H0","H0_MM","H1","H1_MM"]


def report(draws, meta, iid=False):
    rows = {}
    for j,key in enumerate(LABELS):
        target = meta["H0" if iid or j<2 else "H1"]
        row = describe(draws[:,j], target)
        if iid and j>=2:
            row["vs_verse"] = describe(draws[:,j], meta["H1"])
        rows[key] = row
    return rows


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    BULK.mkdir(exist_ok=True,parents=True)
    rng = random.Random(SEED)
    assert top(list("baccba")) == list("bac")
    assert describe([MAX, MAX+1, 0],1)["nonpositive"] == 2
    assert estimates([1,1]) == [0]*4
    results = {}
    for lang in ED:
        verse, vocab, old = source(lang)
        results[lang] = old
        for mode in ("split","historical"):
            seq, offsets, meta = project(lang, verse, vocab, mode)
            tag = lang+"_"+mode
            results[tag] = meta
            print(tag, meta["retained"], meta["H0"], meta["H1"],flush=True)
            for n in SIZES:
                starts = np.array([rng.randrange(len(seq)-n+1) for _ in range(1000)])
                first, last = offsets[starts], offsets[starts+n-1]
                spans = np.column_stack((starts, first[:,1], last[:,1]+1,
                                         first[:,3], last[:,4], first[:,2], last[:,2]))
                np.savetxt(BULK/f"{tag}_{n}.tsv",spans,fmt="%d",delimiter="\t",
                           header="start word_lo word_hi char_lo char_hi rune_first rune_last")
                contig = np.array([estimates(seq[s:s+n]) for s in starts])
                ids = np.array([[rng.randrange(len(seq)) for _ in range(n)] for _ in starts],dtype="<u2")
                ids.tofile(BULK/f"{tag}_{n}.idx")
                iid = np.array([estimates([seq[i] for i in row]) for row in ids.tolist()])
                np.vstack((contig,iid)).astype("<f8").tofile(BULK/f"{tag}_{n}.est")
                meta[n] = dict(contig=report(contig,meta),iid=report(iid,meta,True),
                    words=q(spans[:,2]-spans[:,1]),chars=q(spans[:,4]-spans[:,3]),
                    distinct=len(set(starts)),seams=int(sum(first[:,2]!=last[:,2])))
                if n==1027:
                    for kind in ("contig","iid"):
                        for k,row in meta[n][kind].items():
                            print(kind,k,*(round(row[x],4) for x in ("mean_error","shift","factor")),row["material"])
    save("calibration", results)


if __name__ == "__main__":
    main()
