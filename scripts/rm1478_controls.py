"""Planted recurrence controls and family-wise shuffle calibration."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import random
from statistics import fmean, pstdev

from rm1478_core import WORK, OUT, MODES, read, write, clock, pin
from rm1478_run import BIN, CORPUS, documents, export, metrics, run_child, scope, surface, quantile

PLANT_SEED = 14780320261119


def planted():
    docs = documents()
    rng = random.Random(PLANT_SEED)
    windows, geometry, pairs = scope()
    books = [d for d in docs if d["family"] == "kalevala"]
    assert len(books) == 2
    shuffled = []
    for book in books:
        copy = dict(book)
        copy["units"] = list(book["units"])
        rng.shuffle(copy["units"])
        shuffled.append(copy)
    selected = []
    known = []
    for m,mode in enumerate(MODES):
        backgrounds = [surface(book,m)[0] for book in shuffled]
        for w_id in (4,8,10):
            w = windows[w_id]
            n = w["n"]
            phrase = ""
            for source in backgrounds:
                phrase = next((source[k:k+n] for k in range(len(source)-n)
                               if source[k].isalpha() and source[k+n-1].isalpha()
                               and n-source[k:k+n].count(" ") >= 25 and source[k:k+n] not in known), "")
                if phrase:
                    break
            if not phrase:
                # A 25-unit spaced projection needs 25 literal letters.
                phrase = "".join(rng.choices("abcdefghijklmnopqrstuvwxyz",k=n))
            assert len(phrase) == n
            known.append(phrase)
            ids = []
            for side,start in enumerate((w["s"],w["t"])):
                shuffled_text = backgrounds[side]
                # Refill the selected span, keeping independent shuffled book
                # context on either side and the absolute projected offset.
                if m == 0:
                    padded = shuffled_text[:start] + phrase + shuffled_text[start+n:start+n+180]
                else:
                    padded = (shuffled_text[:start-1].rstrip()+"a"*(start-1-len(shuffled_text[:start-1].rstrip()))
                              + " " + phrase + " " + shuffled_text[start+n+1:start+n+180].lstrip())
                ids.append(len(docs))
                doc = dict(family="planted", source=f"{m}-{w_id}-{side}", locator="body",
                           language="en", units=[[1,1,padded,padded.split()]])
                assert surface(doc,m)[0][start:start+n] == phrase
                docs.append(doc)
            selected.append(dict(mode=mode, mode_index=m, id=w_id, n=n, starts=[w["s"],w["t"]],
                                 docs=ids, phrase_sha256=sha256(phrase.encode()).hexdigest()))
    families = sorted({d["family"] for d in docs})
    export(docs,WORK/"plant.bin",windows,geometry,pairs,families)
    run_child("plant", [BIN,WORK/"plant.bin","repeat",WORK/"plant"],cap=300)
    found = set()
    with (WORK/"plant_rows.tsv").open() as stream:
        for line in stream:
            kind,f,m,w,a,s,b,t = line.rstrip().split("\t")
            if kind == "repeat" and int(f) == families.index("planted"):
                found.add((int(m),int(w),int(a),int(b),int(s),int(t)))
    for row in selected:
        row["found"] = (row["mode_index"],row["id"],*row["docs"],*row["starts"]) in found
    write(OUT/"PLANTED.json",dict(seed=PLANT_SEED, cases=selected, found=sum(r["found"] for r in selected),
                                 possible=len(selected), background="Two same-edition Kalevala texts with independent sentence permutations and literal span replacements."))
    assert all(row["found"] for row in selected)


def grade():
    obs = {}
    for source in ("length","repeat"):
        obs.update((key,n) for _,_,key,n in metrics(WORK/f"{source}.tsv"))
    nulls = {1:defaultdict(dict),2:defaultdict(dict)}
    for kind,draw,key,n in metrics(WORK/"null.tsv"):
        assert key in obs and draw not in nulls[kind][key]
        nulls[kind][key][draw] = n
    assert all(set(rows) == set(obs) and all(len(d) == 200 for d in rows.values()) for rows in nulls.values())
    focus = {"length","whole","contained","repeat","joint"}
    maxima = {}
    for k,rows in nulls.items():
        max_scores = [float("-inf")]*201
        for key,counts in rows.items():
            if key[2] not in focus:
                continue
            values = [obs[key], *[counts[d] for d in range(200)]]
            mean = fmean(values)
            std = pstdev(values)
            if std:
                max_scores = [max(x,(n-mean)/std) for x,n in zip(max_scores,values,strict=True)]
        maxima[k] = max_scores
    keys = sorted(obs)
    rows = []
    wins = []
    design = read(OUT/"DESIGN.json")
    for key in keys:
        f,m,metric,item = key
        if metric not in focus:
            continue
        observed = obs[key]
        tests = {}
        for kind,name in ((1,"sentence"),(2,"word")):
            counts = [nulls[kind][key][j] for j in range(200)]
            mean = fmean([observed,*counts])
            std = pstdev([observed,*counts])
            z = (observed-mean)/std if std else 0
            tests[name] = [quantile(counts,.025),quantile(counts,.975),sum(n>=observed for n in counts)+1,
                           sum(z <= score for score in maxima[kind][1:])+1 if std else 201]
        assert all(1 <= test[2] <= test[3] <= 201 for test in tests.values())
        passes = all(observed > value[1] and value[3] <= 10 for value in tests.values())
        row = [design["families"][f],MODES[m],metric,item,observed,tests["sentence"],tests["word"],passes]
        rows.append(row)
        if passes:
            wins.append(row)
    write(OUT/"CONTROLS.json",dict(trials=200, row_key=["family","mode","metric","length or window id or selection index",
                               "observed","sentence","word","passes both"],
                                  test_key=["empirical_2.5_pct","empirical_97.5_pct",
                                            "raw upper p numerator / 201","max-stat upper p numerator / 201"],
                                  rows=rows, simultaneous_excesses=wins,
                                  raw_replicates=pin(WORK/"null.tsv")),compact=True)
    # Store lossless reproducible histograms of every observed and null count
    # beside the raw jointly indexed replicates.
    with (WORK/"null_distributions.jsonl").open("w") as stream:
        for key in keys:
            stream.write(json.dumps([list(key),obs[key],*[sorted(Counter(nulls[k][key].values()).items())
                                                           for k in (1,2)]])+"\n")
    clock("3_after", source_families=len(design["families"])-1, calibrated_metrics=len(rows),
          simultaneous_excesses=len(wins))


def stage3():
    clock("3_before")
    assert (OUT/"REPEATS.json").is_file()
    planted()
    run_child("null", [BIN,CORPUS,"null",WORK/"null"],cap=5400)
    grade()


if __name__ == "__main__":
    stage3()
