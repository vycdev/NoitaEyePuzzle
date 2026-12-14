"""W722 eye run: single-panel relaxed searches for every deck/frame/d/h/A, joint search where all panels pass."""
import sys, os, json, subprocess, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import messages, decks, NAMES
V = messages(); DK = decks()
FR = {"c1": 1, "c3": 3}

def write_panels(frame, path):
    ps = [v[FR[frame]:] for v in V]
    with open(path, "w") as f:
        f.write("83 9\n")
        for p in ps: f.write("%d %s\n" % (len(p), " ".join(map(str, p))))
    return ps

def run(pfile, qlines, cap, out):
    q = out + ".q"
    open(q, "w").write("\n".join(qlines) + "\n")
    t0 = time.time()
    res = subprocess.run([os.environ.get("W722_BIN", "./lazy.exe"), pfile, q, str(cap)], capture_output=True, text=True).stdout.splitlines()
    return [json.loads(l) for l in res], time.time() - t0

if __name__ == "__main__":
    A_LIST = [int(a) for a in sys.argv[1].split(",")] if len(sys.argv) > 1 else [37, 30, 27]
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 2000000
    summary = {}
    for deckname in ("D9", "D"):
        for frame in ("c1", "c3"):
            pf = os.environ.get("W722_TAG", "") + "eye_%s.txt" % frame
            ps = write_panels(frame, pf)
            for A in A_LIST:
                ql = ["deck " + " ".join(map(str, DK[deckname]))]
                for d in range(1, 83):
                    for h in range(83):
                        ql.append("q %d %d %d 0 9 %s" % (d, h, A, " ".join("%d 999" % i for i in range(9))))
                res, sec = run(pf, ql, cap, os.environ.get("W722_TAG", "") + "eye_%s_%s_%d" % (deckname, frame, A))
                assert len(res) == 6806
                cells_all_pass = []; capped = []; nodes = 0; best = []
                fail_depth = []
                for r in res:
                    vs = [x["v"] for x in r["res"]]
                    nodes += sum(x["nodes"] for x in r["res"])
                    if all(v == "PASS" for v in vs): cells_all_pass.append((r["d"], r["h"]))
                    if "CAP" in vs: capped.append((r["d"], r["h"], vs))
                    if "FAIL" in vs:
                        # certificate: the failing panel with the smallest deepest clock
                        fl = [(x["dt"], i) for i, x in enumerate(r["res"]) if x["v"] == "FAIL"]
                        fail_depth.append(min(fl))
                    best.append(sum(v != "FAIL" for v in vs))
                key = os.environ.get("W722_TAG", "") + "%s_%s_A%d" % (deckname, frame, A)
                summary[key] = dict(cells=len(res), all_panels_pass=len(cells_all_pass), cells_with_cap=len(capped),
                                    cells_with_failing_panel=len(fail_depth), nodes=nodes, seconds=round(sec, 2),
                                    max_panels_not_failing=max(best),
                                    deepest_certificate_clock=max(fd[0] for fd in fail_depth) if fail_depth else None,
                                    survivors=cells_all_pass[:50], capped=capped[:50])
                json.dump(res, open("raw_%s.json" % key, "w"))
                print(key, json.dumps({k: v for k, v in summary[key].items() if k not in ("survivors", "capped")}), flush=True)
    json.dump(summary, open(os.environ.get("W722_TAG", "") + "eye_single_summary.json", "w"), indent=1)
