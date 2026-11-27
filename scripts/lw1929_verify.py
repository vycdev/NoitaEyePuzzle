"""Independently check step 1929's wires and retained replay artifacts."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import json

from cd1917_intake import ROOT, audit, pin, read
from lf1927_verify import parse_wire
from lw1929_intake import OUT, PLANTS, PRIOR, WORK, begin, checkpoint, local_env, materials


def equal_prefixes(bodies):
    for i, j in combinations(range(len(bodies)), 2):
        left, right = bodies[i], bodies[j]
        width = next((k for k, (x, y) in enumerate(zip(left, right)) if x != y),
                     min(len(left), len(right)))
        yield i, j, width


def appended_pairs(complete, prefix):
    assert complete.startswith(prefix)
    n, *lines = complete[len(prefix):].splitlines()
    assert len(lines) == int(n)
    pairs = [tuple(map(int, line.split())) for line in lines]
    assert all(len(row) == 4 for row in pairs)
    return pairs


def conflicting_classes(pairs, supplied):
    parent = {}

    def root(cell):
        while cell in parent:
            cell = parent[cell]
        return cell

    for b, t, c, u in pairs:
        left, right = root((b, t)), root((c, u))
        if left != right:
            parent[max(left, right)] = min(left, right)
    letters = defaultdict(set)
    for cell, x in supplied.items():
        letters[root(cell)].add(x)
    return sum(len(xs) > 1 for xs in letters.values())


def check_wires(frozen, past):
    conflicts = {}
    count = 0
    packets = {deck: materials(deck) for deck in (*PLANTS, "EN1-600")}
    for tag, row in frozen["wires"].items():
        deck, draw, support_mode, rung = tag.split("_")
        assert support_mode == "all"
        original, mask, truth = packets[deck]
        by_kind = {}
        for kind, variants in row["files"].items():
            raw = (ROOT / variants["G"]["path"]).with_name(f"{kind}.raw.txt")
            raw_bytes = raw.read_bytes()
            old = past["wires"][tag]["files"][kind]
            assert len(raw_bytes) == old["bytes"] and sha256(raw_bytes).hexdigest() == old["sha256"]
            header, glyphs = parse_wire(raw)
            by_kind[kind] = (header, glyphs)
            for arm, spec in variants.items():
                complete = (ROOT / spec["path"]).read_bytes()
                assert len(complete) == spec["bytes"] and sha256(complete).hexdigest() == spec["sha256"]
                pairs = appended_pairs(complete, raw_bytes)
                if arm == "G":
                    assert not pairs
                else:
                    opening = {(b, t, c, t) for b, c, k in equal_prefixes(glyphs) for t in range(k)}
                    assert opening <= set(pairs)
                    assert all(0 <= b < c < len(glyphs) and 0 <= t < len(glyphs[b])
                               and 0 <= u < len(glyphs[c]) for b, t, c, u in pairs)
                    conflicts[(tag, kind)] = conflicting_classes(pairs, header[-1])
                count += 1
        h, orig = by_kind["plant"]
        hn, shuffled = by_kind["shuffle"]
        assert h == hn and orig == original["ciphertext"]
        n, a, sites, reset, rows, supplied = h
        assert (n, a, sites) == (original["n"], original["a"], tuple(original["sites"]))
        assert reset == (-1,) * n and rows[0] == (1, *range(n))
        for label, move in enumerate(truth["T"][1:], 1):
            moved = [p for p, x in enumerate(move) if p != x]
            assert rows[label] == (0, len(moved), *moved)
        expected = past["placement"][deck]["cell_order"][draw][:int(rung)]
        assert set(map(tuple, expected)) == supplied.keys()
        for (b, t), x in supplied.items():
            assert mask["mask"][b][t] == 1 and x == truth["plaintext"][b][t]
            assert orig[b][t] == shuffled[b][t]
        assert list(equal_prefixes(orig)) == list(equal_prefixes(shuffled))
        changed = 0
        for src, null in zip(orig, shuffled, strict=True):
            assert Counter(src) == Counter(null)
            assert all(x != y for x, y in zip(null, null[1:]))
            changed += sum(x != y for x, y in zip(src, null, strict=True))
        assert changed == row["changed"] > 0
    return count, conflicts


def audit_witnesses(frozen, conflicts):
    jury = {}
    unique = {}
    for stage in ("STAGE2", "STAGE3", "STAGE4"):
        data = read(OUT / f"{stage}.json")
        for row in data.get("cases", data.get("english", [])):
            key = tuple(row[k] for k in ("deck", "draw", "rung", "arm"))
            unique[key] = row
    count = 0
    for (deck, draw, rung, arm), row in unique.items():
        data, _, truth = materials(deck)
        tag = f"{deck}_{draw}_all_{rung}"
        if arm == "GT":
            jury[f"{deck}_{draw}_{rung}"] = conflicts[tag, "plant"]
        attempts = [("plant", x) for x in row["attempts"]]
        if "shuffle" in row:
            attempts.append(("shuffle", row["shuffle"]["attempt"]))
        if "ambiguity" in row:
            attempts.append(("plant", row["ambiguity"]["attempt"]))
        for kind, attempt in attempts:
            spec = frozen["wires"][tag]["files"][kind][arm]
            raw = (ROOT / spec["path"]).with_name(f"{kind}.raw.txt")
            h, glyphs = parse_wire(raw)
            supplied = h[-1]
            crib = [[supplied.get((b, t)) for t in range(len(line))] for b, line in enumerate(glyphs)]
            packet = data | {"ciphertext": glyphs, "crib": crib}
            keys = ROOT / attempt["witnesses"]["path"]
            assert pin(keys) == attempt["witnesses"]
            decoded = [json.loads(line) for line in keys.read_text().splitlines()]
            assert len(decoded) == attempt["keys"]
            for key in decoded:
                assert audit(packet, key)["messages"] == 9
                for rowkey, planted in zip(key["T"], truth["T"], strict=True):
                    assert [p for p, x in enumerate(rowkey) if p != x] == [
                        p for p, x in enumerate(planted) if p != x]
                if arm == "GT":
                    ties = appended_pairs((ROOT / spec["path"]).read_bytes(), raw.read_bytes())
                    assert all(key["plaintext"][b][t] == key["plaintext"][c][u] for b, t, c, u in ties)
                count += 1
    return count, jury


def retention():
    paths = sorted(p for p in WORK.rglob("*") if p.is_file())
    digest = sha256()
    total = 0
    for path in paths:
        spec = pin(path)
        total += spec["bytes"]
        digest.update(f"{path.relative_to(WORK)} {spec['bytes']} {spec['sha256']}\n".encode())
    assert total < 1024**3
    return dict(folder=str(WORK.relative_to(ROOT)), files=len(paths), bytes=total, sha256=digest.hexdigest(),
                method="SHA-256 of sorted relative path, byte count and SHA-256 lines",
                kept="Frozen baseline and global C++ sources and binaries, exact input copies, "
                     "raw and tied wires, finite fixtures, native receipts and synthetic witnesses "
                     "for independent replay. Total storage is below 1 GiB.")


def window_conflicts():
    result = {}
    for deck, row in read(OUT / "TIES.json")["decks"].items():
        wrong = set(map(tuple, row["relabelled"]["wrong"]))
        result[deck] = sum(
            any((b, t + k, c, u + k) in wrong for k in range(width))
            for b, t, c, u, width in row["windows"]
        )
    return result


def shared_floors(frozen, summary):
    """At 360, both orderings select the same entire pool."""
    full = {}
    for deck in PLANTS:
        first, second = (frozen["wires"][f"{deck}_{draw}_all_360"]["files"]
                         for draw in ("R1", "R2"))
        full[deck] = {}
        for arm in ("G", "GT"):
            data = {}
            for kind in ("plant", "shuffle"):
                assert first[kind][arm]["sha256"] == second[kind][arm]["sha256"]
                data[kind] = first[kind][arm]["sha256"]
            full[deck][arm] = data
    floors = {deck: {arm: entry["floor_both_draws"] for arm, entry in arms.items()}
              for deck, arms in summary["floors"].items()}
    for case in read(OUT / "STAGE2.json")["cases"]:
        if case["rung"] == 360 and case["qualified"]:
            deck, arm = case["deck"], case["arm"]
            if floors[deck][arm] is None:
                floors[deck][arm] = 360
    return dict(floors=floors, shared_360_wire_digests=full,
                reuse="R1 and R2 differ only in order before truncation. At 360 both select "
                      "the same 360 cells and their wires are byte-identical. Reuse the "
                      "completed qualifying FA G result at this full-supply rung.")


def main():
    local_env()
    begin("CLOSEOUT")
    frozen, past = [read(path) for path in (OUT / "FREEZE.json", PRIOR / "FREEZE.json")]
    count, conflicts = check_wires(frozen, past)
    keys, jury = audit_witnesses(frozen, conflicts)
    run = read(OUT / "STAGE4.json")
    checkpoint(
        "CLOSEOUT", status="PASS", independent_wires=count, replayed_native_keys=keys,
        gt_crib_conflict_classes=jury, windows_with_false_pairs=window_conflicts(), retained=retention(),
        floors=shared_floors(frozen, run),
        cumulative_solver_cpu_seconds=run["cumulative_solver_cpu_seconds"],
        regeneration=dict(
            requires="Pinned step 1927 input copies, source and retention receipt from step 1923, "
                     "Python 3.12 with python-sat, Apple clang and CLOCK_UPTIME_RAW. No Eye inputs.",
            commands=["python scripts/lw1929_intake.py", "python scripts/lw1929_freeze.py",
                      "python scripts/lw1929_run.py pilot ladder readout", "python scripts/lw1929_verify.py"],
            replay="In an isolated scratch checkout of the frozen commit, set a fresh UTC and awake "
                   "clock in START. After the first two commands restore the tracked FREEZE, TIES "
                   "and FREEZE_PUSHED receipts so the binary and input pins can be checked."),
    )


if __name__ == "__main__":
    main()
