"""Use archived origins for upper bounds and finish two independent lower checks."""

import json
from pathlib import Path
import time

import multi
from capacity import coordinate_scout, witness
from run import OUT, ROOT, cpu, load_eyes, receipt, sha, utc
from shorter import PRIMARY_EYE_RUNS, prior_budget


def archive_candidates(packet, seams, archive, ceiling):
    results = []
    for row in archive["rows"]:
        period = row["period"]
        if not 17 <= period <= ceiling:
            continue
        supposed = row["witness"]
        origins = supposed["origins"]
        fixed = witness(packet, period, origins, 0, (0, 0))
        assert list(map(len, fixed["phase_sets"])) == supposed["support"]
        candidates = [witness(packet, period, origins, body, (seam, -1))
                      for body, positions in enumerate(seams) for seam in positions]
        best = min(candidates, key=lambda row: row["maximum"])
        results.append({"period": period, "archived_origins": origins, "fixed_max": fixed["maximum"],
                        "supplied_origin_best": best, "menu": len(candidates),
                        "per_seam_maxima": [row["maximum"] for row in candidates]})
    return results


def scout_candidates(packet, seams, rows, prior, deadline):
    absent = {(row["period"], row["cap"]) for row in prior["rows"] if row["status"] == "absent"}
    first = {int(cap): p for cap, p in prior["first_witness_period"].items()}
    for row in rows:
        period = row["period"]
        maximum = row["supplied_origin_best"]["maximum"]
        for cap in (30, 32):
            if maximum <= cap:
                assert (period, cap) not in absent
                first[cap] = min(first.get(cap, period), period)
    for row in rows:
        period = row["period"]
        still_open = [cap for cap in (32, 30) if period < first.get(cap, 26) and (period, cap) not in absent]
        if not still_open or cpu() >= deadline:
            continue
        results = []
        for body, positions in enumerate(seams):
            for position in positions:
                if cpu() >= deadline:
                    break
                results.append(coordinate_scout(packet, period, body, (position, -1),
                                                row["archived_origins"], deadline, 8))
        if results:
            best = min(results, key=lambda trial: (trial["maximum"], trial["score"]))
            row["scout_best"] = best
            row["scouted_seams"] = len(results)
            row["scout_starts"] = sum(trial["scout_starts"] for trial in results)
            for cap in (30, 32):
                if best["maximum"] <= cap:
                    assert (period, cap) not in absent
                    first[cap] = min(first.get(cap, period), period)
    return first


def lower_edge(packet, seams, prior, deadline):
    results = []
    for period, cap, target in ((20, 32, 4), (21, 30, 0)):
        peer = next(row for row in prior["rows"] if row["period"] == period and row["cap"] == cap)
        assert peer["status"] == "unknown"
        group = next(row["outcome"] for row in peer["groups"] if row["body"] == target)
        assert sum(t["status"] == "absent" for t in group["trials"]) == 1
        assert all(row["outcome"]["status"] == "absent" for row in peer["groups"] if row["body"] != target)
        natural = sorted((i for i in range(len(packet)) if i != target),
                         key=lambda index: (-len(packet[index]), index))
        provided = (natural + [target])[::-1]
        allowance = min(25, deadline - cpu() - 0.05)
        if allowance <= 0.001:
            trial = {"status": "unknown"}
        else:
            trial = multi.route([packet[i] for i in provided], period, cap,
                                [seams[i] if i == target else () for i in provided], True, allowance)
        if trial["status"] == "feasible":
            mapped = dict(zip(provided, zip(trial["seams"], trial["origins"])))
            cuts = [mapped[i][0] for i in range(len(packet))]
            origins = [(mapped[i][1] - mapped[0][1]) % period for i in range(len(packet))]
            assert max(map(len, multi.replay(packet, period, origins, cuts))) <= cap
            raise RuntimeError("The completed I order and K order disagree")
        results.append({"period": period, "cap": cap, "body": target,
                        "order": natural + [target], "outcome": trial})
        print("K", period, cap, trial["status"], flush=True)
    return results


def main():
    start = utc(), time.perf_counter(), cpu()
    previous, expected = prior_budget((*PRIMARY_EYE_RUNS, "shorter", "extended"))
    prior_path = OUT / "extended.json"
    prior = json.loads(prior_path.read_text())
    archive_path = ROOT / "results/work/W093/extension.json"
    archive = json.loads(archive_path.read_text())
    binary = ROOT / "generated/work_W112/multi_search25"
    assert sha(binary.read_bytes()) == prior["pins"][str(binary.relative_to(ROOT))]
    multi.BINARY = binary
    eye = cpu()
    packet, seams, sources = load_eyes()
    assert sources == expected and {Path(path).name: digest for path, digest in sources.items()} == archive[
        "inputs_sha256"]
    rows = archive_candidates(packet, seams, archive, prior["qualified_period_ceiling"])
    first = scout_candidates(packet, seams, rows, prior, eye + min(45, 899 - previous))
    print("J first witnessed periods", first, flush=True)
    extra = lower_edge(packet, seams, prior, eye + (899 - previous))
    used = cpu() - eye
    assert previous + used < 900
    receipt("long_bounds.json", start, {"archive_upper_checks": rows, "first_witness": first,
                                      "lower_edge_replays": extra, "input_sha256": sources,
                                      "eye_cpu_seconds": used, "earlier_eye_cpu_seconds": previous,
                                      "extension_sha256": sha(prior_path.read_bytes()),
                                      "archived_extension_sha256": sha(archive_path.read_bytes()),
                                      "script_sha256": sha(Path(__file__).read_bytes())})


if __name__ == "__main__":
    main()
