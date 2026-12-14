"""W692 runner: key checks, controls, eye decoding, independent replay, descriptive null.

usage: python -I w692_run.py <workdir>   (workdir holds messages.json, trigrams.csv, kal_en.txt,
kal_fi.txt, w671_deck.json; writes <workdir>/out/*.json and *.txt)
"""
import csv
import hashlib
import itertools
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w692_main as M  # noqa: E402
import w692_indep as I  # noqa: E402

WD = sys.argv[1]
OUT = os.path.join(WD, "out")
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
ORDER = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
SHORT = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
EN = [chr(ord("A") + k) for k in range(26)]
FI = EN + ["Å", "Ä", "Ö"]


def names(A, space):
    base = EN if A == 27 else FI
    return ([" "] + base) if space == "first" else (base + [" "])


def log(*a):
    print(f"[{time.time() - T0:7.1f}s]", *a, flush=True)


# ---------------------------------------------------------------- inputs
msgs = json.load(open(os.path.join(WD, "messages.json"), encoding="utf-8"))["messages"]
panels = [msgs[k]["values"] for k in ORDER]
assert [len(p) for p in panels] == [99, 103, 118, 102, 137, 124, 119, 120, 114]
rows_csv = {}
with open(os.path.join(WD, "trigrams.csv"), encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows_csv.setdefault(r["message"], {})[int(r["index"])] = int(r["value"])
for k, p in zip(ORDER, panels):
    d = rows_csv[k]
    assert [d[i] for i in range(len(d))] == p, k
assert [p[0] for p in panels] == M.C0
assert all(p[1] == 66 and p[2] == 5 for p in panels)
inp_hash = hashlib.sha256(json.dumps(panels).encode()).hexdigest()
log("inputs ok", inp_hash[:16])

# ---------------------------------------------------------------- key material, two implementations
keycheck = {}
w671 = json.load(open(os.path.join(WD, "w671_deck.json")))
for base in ["D9", "D"]:
    for mat in ["I", "K", "KC"]:
        deck, rows, st = M.rows_for(base, mat)
        deck2, rows2, s2 = I.build_rows(base, mat)
        assert deck == deck2 and rows == rows2 and st.s == s2, (base, mat)
        assert deck[74:] == M.C0
        for r in rows:
            assert sorted(r) == list(range(83))
    keycheck[base] = {"deck": deck, "tail": deck[74:]}
dD, _, stD = M.rows_for("D", "I", nrows=0)
assert dD == w671["deck"] and stD.s == w671["state_after_shuffle"] == 278659395
d9, _, st9 = M.rows_for("D9", "I", nrows=0)
keycheck["D9"]["state_after"] = st9.s
keycheck["D"]["state_after"] = stD.s
keycheck["D_matches_W671_deck_json"] = True
log("key material agrees across implementations; D == W671 deck; state", stD.s)

# ---------------------------------------------------------------- settings
SETTINGS = []
for base in ["D9", "D"]:
    for mat in ["I", "K", "KC"]:
        _, rows, _ = M.rows_for(base, mat)
        _, rows_i, _ = I.build_rows(base, mat)
        for cons in ["row", "col"]:
            for end in ["fwd", "back"]:
                for A in [27, 30]:
                    tapes = M.tapes_for(rows, cons, end, A)
                    qs = I.build_queues(rows_i, cons, end, A)
                    assert [list(q) for q in qs] == tapes
                    for frame in ["c1", "c3"]:
                        SETTINGS.append({"base": base, "mat": mat, "cons": cons, "end": end, "A": A,
                                         "frame": frame, "tapes": tapes, "queues": qs})
log("settings", len(SETTINGS))
bank_hash = {}
for s in SETTINGS:
    h = hashlib.sha256((json.dumps(s["tapes"]) + s["frame"]).encode()).hexdigest()
    s["bank"] = h
    bank_hash.setdefault(h, []).append(len(bank_hash))
n_distinct_banks = len(bank_hash)
log("distinct (bank, frame) pairs", n_distinct_banks)


def sid(s):
    return f'{s["base"]}/{s["mat"]}/{s["cons"]}/{s["end"]}/A{s["A"]}/{s["frame"]}'


def frame_split(panel, frame):
    k = 1 if frame == "c1" else 3
    return panel[:k], panel[k:], panel[k - 1]


# ---------------------------------------------------------------- control 1-3: tiny exhaustive
controls = {}
tiny_sets = {
    "perm_tied_heads": [[2, 0, 1, 3, 4, 5], [2, 1, 0, 5, 4, 3], [0, 2, 5, 1, 3, 4]],
    "short_wrap": [[1, 2, 3], [1, 3, 0, 2], [3, 0]],
    "col_repeats": [[2, 2, 3, 2], [2, 4, 2, 4], [4, 4, 4, 1]],
    "excluded_lap": [[3, 3, 3, 3], [3, 1, 3, 0], [0, 1, 2, 3]],
}
tiny_total = 0
for name, tapes in tiny_sets.items():
    qs = [__import__("collections").deque(t) for t in tapes]
    for prev in [0, 2, 3]:
        groups = {}
        for L in range(1, 7):
            for w in itertools.product(range(3), repeat=L):
                c1 = M.encode(tapes, list(w), prev)
                c2 = I.encode(qs, list(w), prev)
                assert c1 == c2, (name, w, c1, c2)
                if c1 is not None:
                    groups.setdefault(tuple(c1), []).append(list(w))
        for wire, words in groups.items():
            res = M.decode(tapes, list(wire), prev, keep_graph=True)
            assert res["complete"] == len(words), (name, prev, wire, res["complete"], len(words))
            got = M.enumerate_paths(res, lambda a: a, limit=10 ** 6)
            assert sorted(got) == sorted(words), (name, wire)
            b, cc, capped, _ = I.dfs_decode(qs, list(wire), prev)
            assert (b, cc, capped) == (len(wire), len(words), False)
            tiny_total += 1
controls["tiny_exhaustive_wires"] = tiny_total
# wrap really happens: letter 0 of short_wrap has tape length 3, word of six 0s
assert M.encode(tiny_sets["short_wrap"], [0] * 6, 0) == [1, 2, 3, 1, 2, 3]
# excluded lap: letter 0 tape all 3s with prev 3 -> impossible
assert M.encode(tiny_sets["excluded_lap"], [0], 3) is None
assert I.encode([__import__("collections").deque(t) for t in tiny_sets["excluded_lap"]], [0], 3) is None
# impossible events: immediate double and an unreachable label
r = M.decode(tiny_sets["perm_tied_heads"], [2, 2], 0)
assert r["complete"] == 0 and r["fail_at"] == 1
r = M.decode(tiny_sets["perm_tied_heads"], [2, 0, 9], 0)
assert r["complete"] == 0 and r["fail_at"] == 2
b, cc, _, _ = I.dfs_decode([__import__("collections").deque(t) for t in tiny_sets["perm_tied_heads"]], [2, 0, 9], 0)
assert (b, cc) == (2, 0)
controls["wrap_lap_impossible"] = "passed"
log("tiny controls passed", tiny_total)

# ---------------------------------------------------------------- control 4: bilingual plants per setting
rng = random.Random(692)


def clean(path, alphabet):
    txt = open(path, encoding="utf-8", errors="ignore").read().upper()
    out = []
    sp = True
    for ch in txt:
        if ch in alphabet:
            out.append(ch)
            sp = False
        elif not sp:
            out.append(" ")
            sp = True
    return "".join(out)


KAL = {27: clean(os.path.join(WD, "kal_en.txt"), set(EN)),
       30: clean(os.path.join(WD, "kal_fi.txt"), set(FI))}
plant_stats = {"plants": 0, "recovered": 0, "unique": 0, "complete_counts": [], "indep_agree": 0,
               "indep_capped": 0, "max_states": 0, "examples": []}
PLANT_PANELS = [0, 4, 8]  # E1, E3, E5 lengths (shortest/longest/mid) for each setting
for si, s in enumerate(SETTINGS):
    A = s["A"]
    for pj, pi in enumerate(PLANT_PANELS):
        head, body, prev = frame_split(panels[pi], s["frame"])
        nm = names(A, "first" if (si + pj) % 2 == 0 else "last")
        idx = {ch: k for k, ch in enumerate(nm)}
        start = rng.randrange(0, len(KAL[A]) - len(body) - 1)
        text = KAL[A][start:start + len(body)]
        word = [idx[ch] for ch in text]
        wire = I.encode(s["queues"], word, prev)
        assert wire is not None and M.encode(s["tapes"], word, prev) == wire
        res = M.decode(s["tapes"], wire, prev)
        plant_stats["plants"] += 1
        assert not res["capped"], sid(s)
        plant_stats["max_states"] = max(plant_stats["max_states"], res["maxstates"])
        plant_stats["complete_counts"].append(res["complete"])
        # membership of the plant's own path in the merged graph (exact, independent of path count)
        stt = tuple([0] * A)
        pv = prev
        for t, x in enumerate(word):
            rr = M.next_card(s["tapes"][x], stt[x], pv)
            ns = stt[:x] + (rr[1],) + stt[x + 1:]
            assert (stt, x) in res["graph"][t][ns], ("plant not recovered", sid(s), pi, t)
            stt, pv = ns, wire[t]
        assert stt in res["final"]
        plant_stats["recovered"] += 1
        alts = M.enumerate_paths(res, lambda a: a, limit=32)
        for a in alts[:50]:
            assert I.encode(s["queues"], a, prev) == wire
        if res["complete"] == 1:
            plant_stats["unique"] += 1
        b, cc, capped, _ = I.dfs_decode(s["queues"], wire, prev, node_cap=400_000)
        if capped:
            plant_stats["indep_capped"] += 1
            plant_stats["indep_capped_depth_min"] = min(plant_stats.get("indep_capped_depth_min", 10**9), b)
        else:
            assert b == len(wire) and cc == res["complete"], (sid(s), b, cc, res["complete"])
            plant_stats["indep_agree"] += 1
        assert I.count_memo(s["queues"], wire, prev) == res["complete"], (sid(s), "memo count")
        plant_stats["memo_count_agree"] = plant_stats.get("memo_count_agree", 0) + 1
        if len(plant_stats["examples"]) < 6 and pj == 0 and si % 16 == 0:
            plant_stats["examples"].append({"setting": sid(s), "panel_len": len(body), "complete": res["complete"],
                                            "text": text[:60], "first_alt": "".join(nm[a] for a in alts[0])[:60]})
cc_list = plant_stats.pop("complete_counts")
plant_stats["complete_min"] = min(cc_list)
plant_stats["complete_median"] = sorted(cc_list)[len(cc_list) // 2]
plant_stats["complete_max"] = max(cc_list)
controls["plants"] = plant_stats
log("plants", {k: v for k, v in plant_stats.items() if k != "examples"})

# ---------------------------------------------------------------- eye run
eye_rows = []
complete_found = []
for s in SETTINGS:
    row = {"setting": sid(s), "bank": s["bank"][:12], "panels": []}
    for pi, panel in enumerate(panels):
        head, body, prev = frame_split(panel, s["frame"])
        res = M.decode(s["tapes"], body, prev)
        b, cc, capped, _ = I.dfs_decode(s["queues"], body, prev, node_cap=3_000_000)
        assert not capped and not res["capped"]
        assert b == res["depth"] and cc == res["complete"], (sid(s), SHORT[pi], b, res["depth"], cc, res["complete"])
        k = len(head)
        ent = {"panel": SHORT[pi], "legal_prefix": res["depth"], "len": len(body),
               "fail_pos": (None if res["fail_at"] is None else k + res["fail_at"]),
               "fail_value": (None if res["fail_at"] is None else body[res["fail_at"]]),
               "complete": res["complete"], "maxstates": res["maxstates"]}
        if res["complete"]:
            alts = M.enumerate_paths(res, lambda a: a, limit=32)
            for a in alts:
                assert head + I.encode(s["queues"], a, prev) == panel  # exact re-encryption with framing
            complete_found.append({"setting": sid(s), "panel": SHORT[pi], "n": res["complete"],
                                   "readings_space_first": ["".join(names(s["A"], "first")[x] for x in a) for a in alts],
                                   "readings_space_last": ["".join(names(s["A"], "last")[x] for x in a) for a in alts]})
        row["panels"].append(ent)
    row["max_prefix"] = max(e["legal_prefix"] for e in row["panels"])
    eye_rows.append(row)
log("eye run done; complete panels:", len(complete_found))

# summaries
allpref = [e["legal_prefix"] for r in eye_rows for e in r["panels"]]
eye_max = max(allpref)
best = [(r["setting"], e["panel"], e["legal_prefix"]) for r in eye_rows for e in r["panels"] if e["legal_prefix"] == eye_max]
hist = {}
for v in allpref:
    hist[v] = hist.get(v, 0) + 1
c1_survivors = sorted({r["setting"] for r in eye_rows if r["setting"].endswith("c1") and any(e["legal_prefix"] >= 1 for e in r["panels"])})
log("eye max legal prefix", eye_max, best[:6])

# ---------------------------------------------------------------- descriptive null
null_max = []
null_rng = random.Random(692)
for k in range(199):
    wires = []
    for panel in panels:
        w = panel[:3]
        while len(w) < len(panel):
            v = null_rng.randrange(82)
            if v >= w[-1]:
                v += 1
            w.append(v)
        wires.append(w)
    m = 0
    for s in SETTINGS:
        for w in wires:
            head, body, prev = frame_split(w, s["frame"])
            res = M.decode(s["tapes"], body, prev, keep_graph=False)
            m = max(m, res["depth"])
    null_max.append(m)
tail = (1 + sum(1 for x in null_max if x >= eye_max)) / (1 + len(null_max))
log("null max prefix: min/median/max", min(null_max), sorted(null_max)[99], max(null_max), "tail", tail)

summary = {
    "work": "W692", "input_sha256_panels": inp_hash, "settings_path_level": len(SETTINGS),
    "settings_nominal_with_namings": 2 * len(SETTINGS), "distinct_bank_frame_pairs": n_distinct_banks,
    "keycheck": keycheck, "controls": controls,
    "eye": {"complete_panels": len(complete_found), "max_legal_prefix": eye_max, "argmax": best,
            "prefix_histogram": dict(sorted(hist.items())), "c1_settings_passing_first_symbol": c1_survivors,
            "panels_with_prefix_ge_3": sum(1 for v in allpref if v >= 3)},
    "null": {"n": len(null_max), "max_prefix_values": sorted(null_max), "plus_one_upper_tail": tail},
    "seconds": round(time.time() - T0, 1),
}
json.dump(summary, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
json.dump(eye_rows, open(os.path.join(OUT, "eye_settings.json"), "w", encoding="utf-8"), separators=(",", ":"))
json.dump(complete_found, open(os.path.join(OUT, "complete_readings.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
log("written")
