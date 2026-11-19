"""Check equality closure of literal cribs at both repeat copies without fitting keys."""
from collections import defaultdict, deque
from hashlib import sha256
from itertools import combinations
import json
import random
import sys
import unicodedata

from rm1478_core import A27, WORK, ROOT, OUT, frames, read, write, pin, clock
from rm1478_run import run_child, scope

SEED = 14780420261119
LABELS = ("en0", "en1", "fi0", "fi1")
OPEN = "results/readersoff_1475_20261119"
KEYS = "results/structgate716_1470_20261119"


class Classes:
    def __init__(self, nodes):
        self.parent = {x: x for x in nodes}

    def find(self,x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def join(self,a,b):
        a,b = self.find(a),self.find(b)
        self.parent[b] = a


def closure(cipher, known, n_cards):
    """Least sound equality closure over chart positions and move congruence.

    (body,time,glyph) denotes the slot occupied by the named card at entry.
    Equal slots remain equal under a shared fixed letter move and its inverse.
    A physical deck is injective, and distinct read letters occupy distinct
    slots. Only contradictions in these implications are asserted.
    """
    cells = [(b,t) for b,row in enumerate(cipher) for t in range(len(row))]
    letters = Classes(cells)
    for b,c in combinations(range(len(cipher)),2):
        for t,(x,y) in enumerate(zip(cipher[b],cipher[c])):
            if x != y:
                break
            letters.join((b,t),(c,t))
    by_letter = {}
    for cell,x in known.items():
        if x in by_letter:
            letters.join(by_letter[x],cell)
        else:
            by_letter[x] = cell
    by_class = defaultdict(list)
    for p in cells:
        by_class[letters.find(p)].append(p)
    labels = {}
    for cell,x in known.items():
        cl = letters.find(cell)
        if cl in labels and labels[cl] != x:
            return "shared_reset_letters_disagree"
        labels[cl] = x
    tied = {cell:root for root,group in by_class.items() if len(group) > 1 for cell in group}
    slot = {}
    charts = {}
    transitions = {}
    named = {}
    known_reads = {(b,t,cipher[b][t]):x for (b,t),x in known.items()}
    work = deque()
    for b in range(1,len(cipher)):
        work.extend(((0,0,g),(b,0,g)) for g in range(n_cards))
    for group in by_class.values():
        b,t = group[0]
        work.extend(((b,t,cipher[b][t]),(c,u,cipher[c][u])) for c,u in group[1:])

    def find(node):
        if node not in slot:
            slot[node] = node
            b,t,g = node
            charts[node] = {(b,t):g}
            edges = {}
            if (root := tied.get((b,t))) is not None:
                edges[1,root] = (b,t+1,g)
            if (root := tied.get((b,t-1))) is not None:
                edges[-1,root] = (b,t-1,g)
            transitions[node] = edges
            named[node] = known_reads.get(node)
        while slot[node] != node:
            slot[node] = slot[slot[node]]
            node = slot[node]
        return node

    while work:
        a,b = map(find,work.popleft())
        if a == b:
            continue
        if len(charts[a]) < len(charts[b]):
            a,b = b,a
        if named[a] is not None and named[b] is not None and named[a] != named[b]:
            return "distinct_read_letters_share_a_slot"
        if any(p in charts[a] and charts[a][p] != g for p,g in charts[b].items()):
            return "two_glyphs_share_a_slot_in_one_chart"
        charts[a].update(charts.pop(b))
        for action,node in transitions.pop(b).items():
            if action in transitions[a]:
                work.append((node,transitions[a][action]))
            else:
                transitions[a][action] = node
        if named[a] is None:
            named[a] = named[b]
        del named[b]
        slot[b] = a
    return None


def overlay(given, left, right, phrase):
    planted = given.copy()
    for b,s in (left,right):
        for k,x in enumerate(phrase,s):
            if (b,k) in planted and planted[b,k] != x:
                return None
            planted[b,k] = x
    return planted


def compare(cipher, given, left, right, phrase, cards):
    attempted = overlay(given,left,right,phrase)
    return closure(cipher,attempted,cards) if attempted is not None else "inconsistent_placement"


def legal_examples():
    # All four 1470 cases were graded and explicitly opened in 1475.
    from sg1470_packets import materialize, normalized_hash, scope as old_scope
    from se1468_packets import replay
    old = read(f"{KEYS}/PROTOCOL.json")
    books = {row["case"]:row for row in read(old["sources"]["path"])["books"]}
    model,_ = old_scope()
    seal = read(f"{KEYS}/SEALED_INPUTS.json")["cases"]
    for label in LABELS:
        receipt = f"{OPEN}/OPEN_1470_{label.upper()}.json"
        assert read(receipt)["status"] == "GRADED"
        row = next(r for r in old["cases"] if r["case"] == label)
        packet,solver,key,*_ = materialize(row,books[label],model)
        assert normalized_hash(key) == seal[label]["answer_sha256"]
        assert replay(packet,key) == bytes(x for body in key["plaintext"] for x in body)
        assert sum(x is not None for body in packet["crib"] for x in body) == 449
        yield label,packet,key,receipt


def repeated_placements(text, crib, lens):
    result = []
    for n in lens:
        seen = defaultdict(list)
        for b,row in enumerate(text):
            start = sum(x is not None for x in crib[b])
            for s in range(start,len(row)-n+1):
                seen[tuple(row[s:s+n])].append((b,s))
        for phrase, coords in seen.items():
            for a,b in combinations(coords,2):
                if a[0] != b[0]:
                    result.append((a,b,phrase))
    return result


def crib_projection(text):
    projected = "".join(c for c in unicodedata.normalize("NFKD",text) if c in A27)
    return projected if len(projected) == len(text) else None


def bank_by_length():
    choices = defaultdict(set)
    with (WORK/"length_candidates.jsonl").open() as stream:
        for row in map(json.loads,stream):
            if row[-1] and (text := crib_projection(row[5])):
                choices[row[4]].add(tuple(A27.index(c) for c in text))
    return {n:sorted(v) for n,v in choices.items()}


def controls():
    """Hand-small labels, a flagged contradiction, and random free-move positives."""
    assert closure([[0,1,2],[0,1,2]], {(0,2):0,(1,2):1},3) == "shared_reset_letters_disagree"
    assert closure([[0,0],[1,2]], {(0,1):0,(1,1):0},3) is None
    assert closure([[0,0],[1,2]], {(0,0):0,(1,0):1,(0,1):1,(1,1):0},3) is None
    assert closure([[0,1],[2,2]], {(0,0):0,(1,0):0,(0,1):1,(1,1):1},3) is not None
    from se1468_packets import encrypt
    rng = random.Random(SEED)
    for _ in range(40):
        n = rng.randrange(4,13)
        a = min(n,5)
        readers = rng.sample(range(n),a)
        reset = rng.sample(range(n),n)
        moves = [rng.sample(range(n),n) for _ in range(a)]
        phrase = [rng.randrange(a) for _ in range(11)]
        text = [[rng.randrange(a) for _ in range(k)]+phrase+[rng.randrange(a) for _ in range(8)]
                for k in (1,9,22)]
        cipher = encrypt(text,reset,moves,readers)
        given = {(b,t):x for b,row in enumerate(text) for t,x in enumerate(row)
                 if rng.random()<.45}
        assert compare(cipher,given,(0,1),(2,22),phrase,n) is None


def pilot_child():
    controls()
    rng = random.Random(SEED)
    bank = bank_by_length()
    eye_windows = scope()[0]
    lens = sorted({w["n"] for w in eye_windows})
    outcomes = []
    for label,packet,key,receipt in legal_examples():
        original = key["plaintext"]
        crib = packet["crib"]
        cipher = packet["ciphertext"]
        locations = repeated_placements(original,crib,lens)
        regenerated = not locations
        if regenerated:
            # Local positive control with exactly the opened legal key and
            # prefix mask, inserting one copied span only after both prefixes.
            from se1468_packets import encrypt
            template = eye_windows[8]
            left,right = (template["i"],template["s"]),(template["j"],template["t"])
            b,s = left
            c,t = right
            n = template["n"]
            phrase = tuple(original[b][s:s+n])
            assert all(x is None for x in crib[b][s:s+n]+crib[c][t:t+n])
            changed = [row.copy() for row in original]
            changed[c][t:t+n] = phrase
            cipher = encrypt(changed,key["q"],key["T"],packet["readers"])
            assert all(x!=y for row in cipher for x,y in zip(row,row[1:]))
        else:
            left,right,phrase = locations[rng.randrange(len(locations))]
            n = len(phrase)
        choices = [w for w in bank[n] if w != phrase]
        wrong = rng.sample(choices,20)
        given = {(b,t):x for b,row in enumerate(crib) for t,x in enumerate(row) if x is not None}
        arms = {}
        for arm,plain in (("known_7_16",given),("eye_matched",{})):
            true = compare(cipher,plain,left,right,phrase,29)
            wrong_rows = [{"sha256":sha256(bytes(w)).hexdigest(),
                           "contradiction":compare(cipher,plain,left,right,w,29)} for w in wrong]
            arms[arm] = dict(true_contradiction=true, wrong=wrong_rows,
                             wrong_refuted=sum(x["contradiction"] is not None for x in wrong_rows))
        outcomes.append(dict(case=label,placement=[left,right],length=n,available_literal_pairs=len(locations),
                             positive_replanted=regenerated,arms=arms,opened_receipt=pin(receipt),
                             positive_sha256=sha256(bytes(phrase)).hexdigest()))
    total = {a: {"wrong_refuted":sum(row["arms"][a]["wrong_refuted"] for row in outcomes),
                 "true_refuted":sum(row["arms"][a]["true_contradiction"] is not None for row in outcomes)}
             for a in ("known_7_16","eye_matched")}
    for g in total.values():
        g["passes"] = g["wrong_refuted"] >= 40 and g["true_refuted"] == 0
    write(OUT/"PILOT.json",dict(seed=SEED, cases=outcomes, wrong_per_case=20, true_per_case=1, totals=total,
          go=total["eye_matched"]["passes"] and total["known_7_16"]["true_refuted"] == 0,
          synthetic_controls=dict(hand_fixtures=4,random_free_move_replays=40),
          law="Fixed injective readers and arbitrary fixed per-letter permutation moves, hence the same necessary contradiction is valid under L1249 and free moves. No L1249-only move-width constraints are used.",
          eye_matched="No supplied known letters outside the two copies. Exact reset-prefix equality follows from equal ciphertext at the same initial histories."))


def rank():
    from rm1478_run import documents, surface

    windows, geometry, _ = scope()
    # The length-only pool is descriptive. Exact compatible multi-window
    # anchors and whole-line pairs get priority over isolated lengths.
    tags = read(OUT/"DESIGN.json")
    high = defaultdict(set)
    with (WORK/"joint_candidates.jsonl").open() as stream:
        for pair,mode,da,db,phrases,blocked in map(json.loads,stream):
            if blocked:
                continue
            _,a,b,_,_ = tags["joint_geometries"][pair]
            projected = list(map(crib_projection,phrases))
            if all(projected):
                for item,phrase in zip((a,b),projected,strict=True):
                    high[item,phrase].add((pair,da,db))
    lengths = defaultdict(set)
    with (WORK/"length_candidates.jsonl").open() as stream:
        for row in map(json.loads,stream):
            if phrase := crib_projection(row[5]):
                for item in row[-1]:
                    lengths[item,phrase].add(row[0])
    medium = defaultdict(set)
    docs = documents()
    with (WORK/"repeat_rows.tsv").open() as stream:
        for line in stream:
            kind,f,mode,w,a,s,b,t = line.rstrip().split("\t")
            if kind != "repeat" or int(f) != len(tags["families"])-1:
                continue
            w,a,s,b = map(int,(w,a,s,b))
            raw = surface(docs[a],int(mode))[0][s:s+windows[w]["n"]]
            if phrase := crib_projection(raw):
                medium[w,phrase].add((a,b))
    whole_shapes = defaultdict(list)
    for g,(_,a,b,_,n,m,delta,blocked) in enumerate(geometry):
        if not blocked and delta-n in (0,1):
            whole_shapes[delta-n,n,m].append((g,a,b))
    low = defaultdict(set)
    for d,doc in enumerate(docs):
        if len(doc["units"]) < 2:
            continue
        for mode in range(3):
            _, lines = surface(doc,mode)
            for (u,first),(_,second) in zip(lines,lines[1:]):
                for g,a,b in whole_shapes.get((mode!=0,len(first),len(second)), []):
                    x,y = crib_projection(first),crib_projection(second)
                    if x and y:
                        low[a,x].add((g,d,u))
                        low[b,y].add((g,d,u))

    def order(pair):
        return (-len(high[pair]),-len(low[pair]),-len(medium[pair]),-len(lengths[pair]),pair[0],
                sha256(pair[1].encode()).hexdigest())

    eligible = sorted(set(high)|set(medium)|set(lengths),key=order)
    rows = [{"window":w,"phrase":p,"joint":len(high[w,p]),"whole_pair":len(low[w,p]),
             "repeat":len(medium[w,p]),"source_documents":len(lengths[w,p])} for w,p in eligible[:200]]
    write(WORK/"ranked_cribs.json",rows)
    return len(eligible),rows


def eye_child():
    cipher = frames()
    rows = read(WORK/"ranked_cribs.json")
    windows = scope()[0]
    result = []
    for trial in rows:
        w = windows[trial["window"]]
        phrase = trial.pop("phrase")
        assert len(phrase) == w["n"]
        verdict = compare(cipher,{},(w["i"],w["s"]),(w["j"],w["t"]),
                          tuple(A27.index(c) for c in phrase),83)
        result.append(dict(trial, sha256=sha256(phrase.encode()).hexdigest(),
                           contradiction=verdict, verdict="REFUTED" if verdict else "NOT REFUTED"))
    write(WORK/"eye_verdict_rows.json",result)


def stage4():
    clock("4_before")
    assert (OUT/"CONTROLS.json").is_file() and (OUT/"PLANTED.json").is_file()
    run_child("pilot", [sys.executable, ROOT/"scripts/rm1478_pilot.py","pilot_child"],cap=300)
    available,ranked = rank()
    pilot = read(OUT/"PILOT.json")
    if pilot["go"]:
        run_child("eye", [sys.executable, ROOT/"scripts/rm1478_pilot.py","eye_child"],cap=1200)
        rows = read(WORK/"eye_verdict_rows.json")
        skipped = None
    else:
        rows = []
        skipped = "The same-input pilot did not meet 40/80 wrong rejections with all four true placements surviving."
    write(OUT/"EYE_VERDICTS.json",dict(pool_a27_whole_or_anchored=available,ranked=len(ranked),
          candidate_ranking="Deduplicated by window and crib across all three counting forms, retaining projections that preserve length within A27. Exact compatible joint placements, whole consecutive pair alignment, anchored recurrence and source multiplicity rank in that order. Mere proper-substring length spacings are excluded from the pool.",
          proposed_crib_receipt=pin(WORK/"ranked_cribs.json"),trials=len(rows),skipped=skipped,
          refuted=sum(row["verdict"] == "REFUTED" for row in rows),
          not_refuted=sum(row["verdict"] == "NOT REFUTED" for row in rows),rows=rows,
          key_fit=False,keys_returned=0,unplaced_text_recovered=0))
    clock("4_after", pilot_go=pilot["go"], eye_trials=len(rows))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
