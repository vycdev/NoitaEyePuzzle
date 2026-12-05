"""Run the frozen W332 decision and automatically replay its certificates."""

import argparse
import base64
import hashlib
import itertools
import json
import resource
import subprocess
import sys
import time
import zlib
from pathlib import Path

from replay import ArrowForest, replay_paths, unordered_slope_domain, verify_witness

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W254"))
from multipliers import PRIMES, RowSpace, graph_relations
from study import ARCHIVE, MAPS, MENUS, read_archived

OUTPUT = ROOT / "results/work/W332"
BINARY = ROOT / "generated/work_W332/completion"
CPU_CAP = 1650
PRIMITIVE = next(g for g in range(2, 83) if pow(g, 2, 83) != 1 and pow(g, 41, 83) != 1)


def save(name, value, compact=False):
    path = OUTPUT / name
    style = {"separators": (",", ":")} if compact else {"indent": 2}
    data = json.dumps(value, **style) + "\n"
    assert len(data.encode()) < 2**20
    path.write_text(data)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_ledger(menu, ledger):
    packed = json.dumps(ledger, separators=(",", ":")).encode()
    save(f"{menu}_ledger.json", {
        "format": "zlib+base64(JSON)",
        "rows": len(ledger),
        "decoded_sha256": hashlib.sha256(packed).hexdigest(),
        "data": base64.b64encode(zlib.compress(packed, level=9)).decode(),
    })


def load_ledger(menu):
    ledger = json.loads((OUTPUT / f"{menu}_ledger.json").read_text())
    if isinstance(ledger, list):
        return ledger
    assert ledger["format"] == "zlib+base64(JSON)"
    raw = zlib.decompress(base64.b64decode(ledger["data"], validate=True))
    assert hashlib.sha256(raw).hexdigest() == ledger["decoded_sha256"]
    decoded = json.loads(raw)
    assert len(decoded) == ledger["rows"]
    return decoded


def slope_proof(maps, deadline):
    ids, _, _, _, relations, _ = graph_relations(83, maps, deadline)
    assert ids[:-1] == tuple(maps)
    basis_indices = set()
    systems = [RowSpace(mod) for mod in PRIMES]
    vectors = list(relations)
    for i, vector in enumerate(vectors):
        row = (*vector[:-1], 41 * vector[-1])
        for system in systems:
            rank = len(system.rows)
            system.add(row, i)
            if len(system.rows) != rank:
                basis_indices.add(i)
    selected = []
    for i in sorted(basis_indices):
        vector = vectors[i]
        root, word = relations[vector]
        selected.append({"root": root, "word": word, "vector": vector})
    domains = [solutions(system, len(maps)) for system in systems]
    powers = [pow(PRIMITIVE, index, 83) for index in range(82)]
    slopes = sorted(tuple(powers[v] for v in combine_moduli(a, b))
                    for a in domains[0] for b in domains[1])
    return slopes, selected, [len(domain) for domain in domains]


def solutions(space, width):
    if width in space.rows:
        return []
    p = space.prime
    free = [i for i in range(width) if i not in space.rows]
    out = []
    for assigned in itertools.product(range(p), repeat=len(free)):
        values = [0] * width
        for i, value in zip(free, assigned):
            values[i] = value
        for i, (row, _) in sorted(space.rows.items(), reverse=True):
            values[i] = (-row[-1] - sum(x * y for x, y in zip(row[:-1], values))) % p
        out.append(values)
    return out


def combine_moduli(parity, mod41):
    return [(v + 41 * ((v - p) % 2)) % 82 for p, v in zip(parity, mod41)]


def verify_slope_proof(maps, slopes, records, deadline):
    assert unordered_slope_domain(maps, PRIMITIVE, deadline) == slopes
    certified = list(replay_paths(83, maps, records))
    for mod in PRIMES:
        space = RowSpace(mod)
        for i, row in enumerate(certified):
            space.add(row, i)
        domain = solutions(space, len(maps))
        logs = {pow(PRIMITIVE, i, 83): i for i in range(82)}
        actual = {tuple(logs[a] % mod for a in vector) for vector in slopes}
        if slopes:
            assert actual == set(map(tuple, domain))
        # An empty product must have an inconsistent factor, tested below.
        if mod == 2:
            count_mod2 = len(domain)
        else:
            assert count_mod2 * len(domain) == len(slopes)


def native(packets, budget, mode=None):
    lines = [f"{budget:.6f} {len(packets)}"]
    for p, maps, slopes, ledger in packets:
        lines.append(f"{p} {len(maps)} {len(slopes)} {int(ledger)}")
        for arrows in maps.values():
            lines.append(str(len(arrows)))
            lines.extend(f"{x} {y}" for x, y in sorted(arrows.items()))
        lines.extend(" ".join(map(str, row)) for row in slopes)

    before = child_cpu()
    command = [str(BINARY), f"--{mode}"] if mode else [str(BINARY)]
    output = subprocess.run(command, input="\n".join(lines) + "\n", text=True,
                            capture_output=True, check=True)
    cpu = child_cpu() - before
    results = [json.loads(row) for row in output.stdout.splitlines()]
    assert len(results) == len(packets)
    return results, cpu


def child_cpu():
    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def load_menus():
    maps = read_archived()
    return {name: {g: maps[g] for g in ids} for name, ids in MENUS.items()}


def check_archived():
    """Reconstruct the archived all-18 word from the raw stored arrow lists."""
    data = json.loads(MAPS.read_text())
    maps = {row["id"]: row["arrows"] for row in data}
    certificates = json.loads(ARCHIVE.read_text())["certificates"]
    assert all(certificates[name] is None for name in MENUS)
    shared = certificates["all18"]
    result = []
    for x in range(83):
        y = x
        for token in shared["word"]:
            reverse = token & 1
            lookup = maps[token // 2]
            y = next((arrow[1 - reverse] for arrow in lookup if arrow[reverse] == y), None)
            if y is None:
                break
        else:
            result.append([x, y])
    assert result == shared["action"]
    return {"word": shared["word"], "fixed": sum(x == y for x, y in result),
            "moved": [pair for pair in result if pair[0] != pair[1]]}


def live(menu, previous_cpu_upper=0, compiled_replay=False, native_cap=900):
    assert json.loads((OUTPUT / "controls.json").read_text())["qualified"]
    start = time.process_time()
    initial_child_cpu = child_cpu()
    allowance = CPU_CAP - previous_cpu_upper - 2
    assert allowance > 10
    menus = load_menus()
    maps = menus[menu]
    archive = check_archived()
    slopes, paths, factor_sizes = slope_proof(maps, start + allowance / 10)
    verify_slope_proof(maps, slopes, paths, start + allowance / 5)
    cpu_preparation = time.process_time() - start
    (result,), native_cpu = native([(83, maps, slopes, True)], min(native_cap, allowance - cpu_preparation))
    deadline = start + allowance - native_cpu

    witness = result["witness"]
    verified = 0
    retained = sum(result["counts"][kind] for kind in "ICE")
    assert retained == len(result["ledger"])
    if retained:
        save_ledger(menu, result["ledger"])
    print({"menu": menu, "slope_tuples": len(slopes), "native_counts": result["counts"],
           "native_cpu_seconds": native_cpu, "complete_native": result["complete"]}, flush=True)
    verdict = "UNKNOWN"
    completed = None
    if witness is not None:
        assert tuple(witness["slopes"]) == slopes[retained]
        completed = verify_witness(83, maps, witness)
        verdict = "FEASIBLE"
    elif result["complete"]:
        assert retained == len(slopes)
        if compiled_replay:
            assert json.loads((OUTPUT / "forest_replay_controls.json").read_text())["qualified"]
            from fast_forest import verify_ledger

            def clock():
                return time.process_time() + child_cpu()

            try:
                verified = verify_ledger(83, maps, slopes, result["ledger"],
                                         deadline - time.process_time(), clock)
            except TimeoutError:
                pass
        else:
            forest = ArrowForest(83, maps)
            for slope, entry in zip(slopes, result["ledger"]):
                if time.process_time() >= deadline:
                    break
                try:
                    forest.check_rejection(slope, entry, deadline)
                except TimeoutError:
                    break
                verified += 1
        if verified == retained:
            verdict = "EXCLUDED"
    python_cpu = time.process_time() - start
    replay_cpu = child_cpu() - initial_child_cpu - native_cpu
    aggregate = python_cpu + native_cpu + replay_cpu + previous_cpu_upper
    if aggregate >= CPU_CAP:
        verdict = "UNKNOWN"
    receipt = {
        "menu": menu,
        "generators": list(maps),
        "arrow_counts": [len(arrows) for arrows in maps.values()],
        "used_labels": ArrowForest(83, maps).labels,
        "field": 83,
        "primitive": PRIMITIVE,
        "cpu_cap": CPU_CAP,
        "native_cpu_cap": native_cap,
        "full_nonzero_slope_tuples": 82 ** len(maps),
        "slope_factor_sizes": factor_sizes,
        "slope_tuples": len(slopes),
        "slope_domain_sha256": hashlib.sha256(json.dumps(slopes).encode()).hexdigest(),
        "slope_loops": paths,
        "archived_all18": archive,
        "verdict": verdict,
        "counts": result["counts"],
        "complete_native": result["complete"],
        "verified_rejections": verified,
        "compiled_linear_replay": compiled_replay,
        "witness": witness,
        "permutations": completed,
        "timing": {"preparation_cpu_seconds": cpu_preparation, "native_cpu_seconds": native_cpu,
                   "compiled_replay_cpu_seconds": replay_cpu,
                   "python_cpu_seconds": python_cpu, "previous_cpu_upper_seconds": previous_cpu_upper,
                   "aggregate_cpu_seconds": aggregate},
        "archive_sha256": {str(path.relative_to(ROOT)): digest(path) for path in (MAPS, ARCHIVE)},
    }
    save(f"{menu}.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("menu", "verdict", "slope_tuples", "counts",
                                                      "verified_rejections", "timing")}), flush=True)


def verify_saved(menu):
    start = time.process_time()
    receipt = json.loads((OUTPUT / f"{menu}.json").read_text())
    maps = load_menus()[menu]
    saved = receipt["archive_sha256"]
    assert saved == {str(path.relative_to(ROOT)): digest(path) for path in (MAPS, ARCHIVE)}
    assert check_archived() == receipt["archived_all18"]
    remaining = CPU_CAP - receipt["timing"]["aggregate_cpu_seconds"]
    deadline = start + remaining
    witness = receipt["witness"]
    if receipt["verdict"] == "FEASIBLE":
        assert verify_witness(83, maps, witness) == receipt["permutations"]
    else:
        assert receipt["verdict"] == "EXCLUDED"
        slopes = unordered_slope_domain(maps, PRIMITIVE, deadline)
        assert hashlib.sha256(json.dumps(slopes).encode()).hexdigest() == receipt["slope_domain_sha256"]
        verify_slope_proof(maps, slopes, receipt["slope_loops"], deadline)
        ledger = load_ledger(menu) if slopes else []
        assert len(slopes) == len(ledger) == receipt["verified_rejections"]
        forest = ArrowForest(83, maps)
        for slope, entry in zip(slopes, ledger):
            if time.process_time() >= deadline:
                raise TimeoutError("saved proof replay exhausted the remaining menu allowance")
            forest.check_rejection(slope, entry, deadline)
    print({"menu": menu, "saved_certificate_checked": True, "cpu_seconds": time.process_time() - start})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("menu", choices=(*MENUS, "controls"))
    parser.add_argument("--check-saved", action="store_true")
    parser.add_argument("--previous-cpu-upper", type=float, default=0)
    parser.add_argument("--compiled-replay", action="store_true")
    parser.add_argument("--native-cap", type=float, default=900)
    args = parser.parse_args()
    if args.menu == "controls":
        from controls import run_controls
        run_controls()
    elif args.check_saved:
        verify_saved(args.menu)
    else:
        live(args.menu, args.previous_cpu_upper, args.compiled_replay, args.native_cap)


if __name__ == "__main__":
    main()
