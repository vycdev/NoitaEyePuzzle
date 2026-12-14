"""W772 decision (rules fixed in WORK_W772.md before the eye comparison). Reads out/*.json, writes out/decision.json."""
import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
J = lambda n: json.load(open(os.path.join(OUT, n)))  # noqa: E731
LET, G, NUL, FORK = J("letters.json"), J("G.json"), J("nulls.json"), J("fork.json")
EYE = NUL["eye"]
LANGS = ("EN27", "FI30")
CS = (2, 3, 4, 6, 8, 12, 16, 24, 41, 83)
# reader -> list of (eye key / N3 key, start, G-key prefix)
READERS = {
    "SD": [("SD/D9", 1, "SD/D9/c1"), ("SD/D9", 3, "SD/D9/c3"), ("SD/D", 1, "SD/D/c1"), ("SD/D", 3, "SD/D/c3")],
    "U1": [("M/D9/F2U1", 3, "M/D9/F2U1"), ("M/D/F2U1", 3, "M/D/F2U1"), ("M/D9/F3U1", 1, "M/D9/F3U1"),
           ("M/D/F3U1", 1, "M/D/F3U1")],
    "U0": [("M/D9/F2U0", 3, "M/D9/F2U0"), ("M/D/F2U0", 3, "M/D/F2U0"), ("M/D9/F3U0", 1, "M/D9/F3U0"),
           ("M/D/F3U0", 1, "M/D/F3U0")],
    "RF": [("RF", 3, "RF/None/rf")],
}
FORKR = {"SD": "SD", "U1": "F3U1", "U0": "F3U0", "RF": "RF"}


def bands(arm, reader, ktype="rand"):
    """list of (eye_key, lang, band dict with F and K) over every cell and language."""
    out = []
    for ek, st, gp in READERS[reader]:
        for lang in LANGS:
            if arm.startswith("G"):
                c = int(arm[1:])
                if ktype == "rand":
                    b = G["bands"]["%s/c%d/rand/%s" % (gp, c, lang)]
                else:
                    gp2 = gp.replace("RF/None", "RF/D")
                    k = "%s/c%d/%s/%s" % (gp2, c, ktype, lang)
                    if k not in G["bands"]:
                        return None
                    b = G["bands"][k]
                out.append((ek, lang, {"F": b["F"], "K": b["K"]}))
            else:
                b = LET["bands"]["%s/%s/s%d" % (arm, lang, st)]
                out.append((ek, lang, {"F": b["F"], "K": b["K83"] if reader == "RF" else b["K"]}))
    return out


def assess(arm, reader, ktype="rand"):
    bl = bands(arm, reader, ktype)
    if bl is None:
        return None
    n3 = NUL["N3"]
    testable = all(b["F"]["5"] > n3[ek]["99"] for ek, _, b in bl)
    below_F = all(EYE[ek] < b["F"]["0.1"] for ek, _, b in bl)
    below_K = all(EYE[ek] < b["K"]["0.1"] for ek, _, b in bl)
    in_K = all(b["K"]["5"] <= EYE[ek] <= b["K"]["95"] for ek, _, b in bl)
    # N3 packets that fit the same K band in every cell and language
    raw = NUL["N3_raw"]
    nfit = sum(all(raw[ek][i] is not None and b["K"]["5"] <= raw[ek][i] <= b["K"]["95"] for ek, _, b in bl)
               for i in range(99))
    r = {"testable": testable, "excluded": testable and below_F, "eye_below_F0.1": below_F,
         "excluded_random_tables_only": (not (testable and below_F)) and below_K,
         "K_band_contains_eye": in_K, "N3_fit_share": round(nfit / 99, 3),
         "F0.1_min": min(b["F"]["0.1"] for _, _, b in bl), "F5_min": min(b["F"]["5"] for _, _, b in bl),
         "F50": [b["F"]["50"] for _, _, b in bl], "K5_min": min(b["K"]["5"] for _, _, b in bl),
         "K95_max": max(b["K"]["95"] for _, _, b in bl),
         "eye": sorted({EYE[ek] for ek, _, _ in bl}), "N3_99": sorted({n3[ek]["99"] for ek, _, _ in bl})}
    if arm.startswith("G"):
        fb = FORK["bound"].get("%s/c%s" % (FORKR[reader], arm[1:]))
        r["fork_bound"] = None if fb is None else fb["bound8"]
    return r


res = {"arms": {}}
ARMS = ["d0", "H1", "Hb1", "Hb2", "Hb3", "Hb4"] + ["G%d" % c for c in CS]
for reader in READERS:
    for arm in ARMS:
        res["arms"]["%s/%s" % (reader, arm)] = assess(arm, reader)
        if arm.startswith("G") and reader in ("SD", "RF") and arm != "G83":
            for kt in ("mod", "block"):
                res["arms"]["%s/%s/%s" % (reader, arm, kt)] = assess(arm, reader, kt)

# verdict
nothing = True
for reader in ("SD", "U1", "RF"):
    for arm in ("H1", "Hb1", "Hb2", "Hb3", "Hb4"):
        if not res["arms"]["%s/%s" % (reader, arm)]["excluded"]:
            nothing = False
    for c in CS:
        a = res["arms"]["%s/G%d" % (reader, c)]
        if a["testable"] and not (a["excluded"] or (a["fork_bound"] is not None and a["fork_bound"] < 1e-3)):
            nothing = False
leads = []
for reader in ("SD", "U1", "RF"):
    for arm in ARMS:
        if arm == "d0":
            continue
        a = res["arms"]["%s/%s" % (reader, arm)]
        fb_ok = (not arm.startswith("G")) or (a["fork_bound"] is not None and a["fork_bound"] >= 0.05)
        if a["K_band_contains_eye"] and fb_ok and a["N3_fit_share"] <= 0.10:
            leads.append("%s/%s" % (reader, arm))
res["leads"] = leads
res["verdict"] = "NOTHING" if nothing else ("LEAD" if leads else "UNCLEAR")
json.dump(res, open(os.path.join(OUT, "decision.json"), "w"), indent=1)
for k, v in res["arms"].items():
    if v is None:
        continue
    print("%-18s test=%-5s excl=%-5s belowF=%-5s Konly=%-5s inK=%-5s N3fit=%.2f F0.1=%6.1f F5=%6.1f K5=%6.1f K95=%6.1f eye=%s N3_99=%s fb=%s" % (
        k, v["testable"], v["excluded"], v["eye_below_F0.1"], v["excluded_random_tables_only"], v["K_band_contains_eye"],
        v["N3_fit_share"], v["F0.1_min"], v["F5_min"], v["K5_min"], v["K95_max"], v["eye"], v["N3_99"],
        v.get("fork_bound")))
print("LEADS", leads, "VERDICT", res["verdict"])
