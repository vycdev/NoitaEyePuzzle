"""Literal refrain catalogue and independent checks of the native recurrence counts."""
from collections import Counter, defaultdict
from hashlib import sha256
import json

from rm1478_core import WORK, OUT, MODES, read, write, clock, pin
from rm1478_run import BIN, CORPUS, documents, metrics, origin, run_child, scope, surface


def useful_texts(docs):
    corpus = []
    for d, doc in enumerate(docs):
        if sum(len(w)+1 for u in doc["units"] for w in u[3]) < 50:
            continue
        corpus.append((d, origin(doc), [surface(doc,m)[0] for m in range(3)]))
    return corpus


def stage2():
    clock("2_before")
    assert (OUT/"LENGTH.json").is_file() and (OUT/"MULTI_LENGTH.json").is_file()
    run_child("repeat", [BIN, CORPUS, "repeat", WORK/"repeat"], cap=300)
    docs = documents()
    corpus = useful_texts(docs)
    windows, _, paired = scope()
    families = read(OUT/"DESIGN.json")["families"]
    n_families = len(families)
    observed = {key: n for _, _, key, n in metrics(WORK/"repeat.tsv")}
    repeats = {}
    with (WORK/"offset_near_misses.jsonl").open("w", encoding="utf-8") as saved:
        for w in windows:
            window_id,s,t,n = (w[key] for key in ("id","s","t","n"))
            assert w["i"] != w["j"]  # The public menus have no within-message copy.
            modes = {}
            for m, mode in enumerate(MODES):
                exact = anchor_counter(corpus,m,s,t,n)
                for f, family in enumerate(families):
                    subset = exact if f == n_families-1 else [
                        (text,a,b) for text,a,b in exact if docs[a]["family"] == docs[b]["family"] == family]
                    distinct = len({text for text,_,_ in subset})
                    assert observed[f,m,"repeat",window_id] == distinct
                    assert observed[f,m,"repeat_doc_pairs",window_id] == len(subset)
                near = {}
                for change in (-2,-1,1,2):
                    for kind,start_right,length in (("offset",t+change,n),("length",t,n+change)):
                        rows = anchor_counter(corpus,m,s,start_right,length)
                        for row in rows:
                            saved.write(json.dumps([window_id,mode,kind,change,*row],ensure_ascii=False)+"\n")
                        near[f"{kind}{change:+}"] = dict(phrases=len({p for p,_,_ in rows}), pairs=len(rows))
                modes[mode] = dict(phrases=observed[n_families-1,m,"repeat",window_id],
                                   pairs=observed[n_families-1,m,"repeat_doc_pairs",window_id],
                                   near=near)
            repeats[window_id] = modes
    joint_verified = verify_joint(docs, observed, families, windows, paired)
    catalog = catalog_refrains(docs)
    write(OUT/"REPEATS.json", dict(
        by_window=repeats, within_message_targets=0, anchored_joint_checks=joint_verified,
        linked_window_sets={s: [w["id"] for w in v["windows"]]
                            for s,v in read(OUT/"STAGE0.json")["selections"].items()},
        joint={family: {mode: {name: {kind: observed[f,m,kind,j] for kind in ("joint","blocked_joint")}
                              for j,name in enumerate(("S3","D"))}
                        for m,mode in enumerate(MODES)} for f,family in enumerate(families)},
        unanchored_catalog=catalog))
    clock("2_after", between_message_windows=29, within_message_windows=0)


def anchor_counter(corpus, mode, s, t, n):
    minimum = min(25,n)
    if n < 23 or min(s,t) < 0:
        return []
    left, right = defaultdict(list), defaultdict(list)
    for d, group, surfaces in corpus:
        text = surfaces[mode]
        for at,index in ((s,left),(t,right)):
            phrase = text[at:at+n]
            if len(phrase) == n and n-phrase.count(" ") >= minimum:
                index[phrase].append((d,group,text))
    return [(phrase,a,b) for phrase,aa in left.items() for a,x,text in aa
            for b,y,other in right.get(phrase,[]) if a != b and x != y and text != other]


def span_map(doc, mode):
    full, units = surface(doc,mode)
    at, ends = 0, {}
    for _,text in units:
        # The anchor menus in this experiment never exceed these coordinates.
        if at > 136:
            break
        ends.update((i,at+len(text)) for i in range(at,min(at+len(text),137)))
        at += len(text) + bool(mode)
    return full, ends


def verify_joint(docs, observed, families, windows, paired):
    """Check every two-body assignment independently by exact string tuples."""
    useful = [(d, origin(doc), doc["family"], [span_map(doc,m) for m in range(3)])
              for d,doc in enumerate(docs)
              if sum(len(w)+1 for u in doc["units"] for w in u[3]) >= 50]
    expected = Counter()
    total = 0
    with (WORK/"joint_candidates.jsonl").open("w", encoding="utf-8") as out:
        for pair_id,(selection,a,b,reverse,conflict) in enumerate(paired):
            wa,wb = windows[a],windows[b]
            starts = ((wa["s"],wb["t"] if reverse else wb["s"]),
                      (wa["t"],wb["s"] if reverse else wb["t"]))
            for mode in range(3):
                left,right = defaultdict(list),defaultdict(list)
                for d,group,family,data in useful:
                    text,ends = data[mode]
                    for (s,t),ix in zip(starts,(left,right),strict=True):
                        if ends.get(s,0) >= s+wa["n"] and ends.get(t,0) >= t+wb["n"]:
                            p,q = text[s:s+wa["n"]],text[t:t+wb["n"]]
                            ix[p,q].append((d,group,family,text))
                counted = defaultdict(set)
                for pq, left_rows in left.items():
                    for dl,gl,fl,tl in left_rows:
                        for dr,gr,fr,tr in right.get(pq,[]):
                            if dl == dr or gl == gr or tl == tr:
                                continue
                            counted["all"].add(pq)
                            if fl == fr:
                                counted[fl].add(pq)
                            out.write(json.dumps([pair_id,mode,dl,dr,list(pq),bool(conflict)],
                                                 ensure_ascii=False)+"\n")
                            total += 1
                for family,values in counted.items():
                    expected[families.index(family),mode,"blocked_joint" if conflict else "joint",selection] += len(values)
    for key,n in observed.items():
        if key[2] in ("joint","blocked_joint"):
            assert expected[key] == n, (key,expected[key],n)
    return total


def common_prefix(a,b):
    low,high = 0,min(len(a),len(b))
    while low < high:
        trial = (low+high+1)//2
        if a[:trial] == b[:trial]:
            low = trial
        else:
            high = trial-1
    return low


def compatible_neighbors(rows):
    """Yield each suffix and its nearest eligible neighbor in each direction."""
    tags = [(group,body) for _,_,_,group,body in rows]
    tables = []
    for reverse in (False,True):
        step = -1 if reverse else 1
        stop = -1 if reverse else len(rows)
        order = range(len(rows)) if reverse else range(len(rows)-1,-1,-1)
        jumps = [[stop,stop] for _ in rows]
        for i in order:
            j = i+step
            if j != stop:
                for axis in range(2):
                    jumps[i][axis] = j if tags[i][axis] != tags[j][axis] else jumps[j][axis]
        neighbor = []
        for i in range(len(rows)):
            j = i+step
            while j != stop:
                equal = [axis for axis in range(2) if tags[i][axis] == tags[j][axis]]
                if not equal:
                    break
                j = jumps[j][equal[0]]
            neighbor.append(None if j == stop else j)
        tables.append(neighbor)
    return zip(*tables,strict=True)


def catalog_refrains(docs):
    """Compress the catalogue to one longest witness per known word start.

    In a lexically ordered suffix list, the longest common prefix with any
    eligible partner is attained by one of the two nearest eligible suffixes.
    Every shorter prefix of the listed span is implicitly present as well.
    Endpoints can fall inside words in this catalogue and at the Eye offsets.
    """
    from rm1478_core import ascii_tokens
    output = WORK/"refrain_catalog.jsonl"
    result = {}
    with output.open("w", encoding="utf-8") as saved:
        for m,mode in enumerate(MODES):
            indices = defaultdict(list)
            texts, origins, bodies = {}, {}, {}
            origin_ids, body_ids = {}, {}
            seen = set()
            for d,doc in enumerate(docs):
                tokens = [w for u in doc["units"] for w in u[3]]
                if m == 2:
                    tokens = ascii_tokens(tokens)
                letters = "".join(tokens)
                if len(letters) < 25:
                    continue
                text = ("" if m == 0 else " ").join(tokens)
                o = origin_ids.setdefault(origin(doc),len(origin_ids))
                h = body_ids.setdefault(text,len(body_ids))
                if (o,h) in seen:
                    continue
                seen.add((o,h))
                texts[d],origins[d],bodies[d] = text,o,h
                cursor = projected = 0
                sep = int(m != 0)
                for token in tokens:
                    key = letters[cursor:cursor+25]
                    if len(key) == 25:
                        indices[key].append((d,projected))
                    cursor += len(token)
                    projected += len(token)+sep
            longest, matches, distinct = 0,0,set()
            for group in indices.values():
                if len({origins[d] for d,_ in group}) < 2 or len({bodies[d] for d,_ in group}) < 2:
                    continue
                rows = sorted((texts[d][s:],d,s,origins[d],bodies[d]) for d,s in group)
                for i,neighbors in enumerate(compatible_neighbors(rows)):
                    suffix,a,s,_,_ = rows[i]
                    eligible = [j for j in neighbors if j is not None]
                    if not eligible:
                        continue
                    size,j = max((common_prefix(suffix,rows[j][0]),j) for j in eligible)
                    b,t = rows[j][1:3]
                    phrase = suffix[:size]
                    n_letters = size-phrase.count(" ")
                    if n_letters < 25:
                        continue
                    saved.write(json.dumps([mode,a,s,b,t,size,n_letters], ensure_ascii=False)+"\n")
                    distinct.add(sha256(phrase.encode()).digest())
                    matches += 1
                    longest = max(longest,n_letters)
            result[mode] = dict(recurrent_word_starts=matches, distinct_longest_spans=len(distinct),
                                longest_letters=longest)
    return dict(modes=result, catalogue=pin(output),
                phrase_reconstruction="One longest compatible witness per word start. All shorter prefixes of 25 or more letters are implied, and source offsets are zero-based projected units.")


if __name__ == "__main__":
    stage2()
