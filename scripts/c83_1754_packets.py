"""Draw matched practice puzzles and audit their copy windows."""

from collections import Counter
from pathlib import Path
from random import Random
from time import process_time
from unittest.mock import patch

import ch1704_native
from cl1466_checks import toy_root
from cl1466_engine import load_case
from dt1568_prepare import audit_root
from fm1577_common import encrypt, legal
from h43_1607_packets import DOMAIN_FIELDS
from c83_1754_model import infer, pairs, physical
from jp1746_checks import geometry
from c83_1754_runtime import WORK, pin, read, sync_write
from nj1606_common import mask, replay
from sp1665_search import prefix_case


ROOT_LIB = Path("generated/shuffleproof43_1710/sp1710_assets/sp1710_root.dylib")
NULL_SEEDS = {"near-630": 17546301, "far-630": 17546302}
PLANT_SEEDS = {"en-540": 17545401}


def save_case(label, packet, key, branch, **provenance):
    directory = WORK / "packets"
    packet_path = directory / f"{label}.packet.json"
    root_path = directory / f"{label}.root.json"
    answer_path = WORK / "evaluator" / f"{label}.json"
    sync_write(packet_path, packet)
    sync_write(answer_path, dict(key=key, branch=branch, **provenance))
    answer_path.chmod(0o600)
    return packet_path, root_path, answer_path


def roots(paths, *, planted, cap=90):
    packet_path, root_path, answer_path = paths
    before = process_time()
    case = load_case(packet_path)
    work = WORK / "tmp" / f"{packet_path.stem}-prefix"
    work = work.with_name(work.name.replace(".", "-"))
    work.parent.mkdir(parents=True, exist_ok=True)
    with patch.object(ch1704_native, "NATIVE_LIBRARY", ROOT_LIB):
        raw = ch1704_native.NativeRoot(work).propagate(case, [], (), cap=cap)
    consistent = raw is not None and raw["root_consistent"]
    root = {field: raw[field] for field in DOMAIN_FIELDS} if consistent else toy_root(case)
    audit = None
    if planted:
        assert consistent, "Planted prefixes must survive all L1249 root domains"
        audit = audit_root(root, prefix_case(case), read(answer_path)["key"])
    sync_write(root_path, root)
    return dict(native_status=raw["status"] if raw else "CAPPED",
                joint_root="native" if consistent else "unpruned L1249 domains",
                root_audit=audit, cpu_seconds=round(process_time() - before, 6),
                packet=pin(packet_path), root=pin(root_path), answer=pin(answer_path))


def cycle_sizes(row):
    visited = set()
    sizes = []
    for slot in range(len(row)):
        count = 0
        while slot not in visited:
            visited.add(slot)
            count += 1
            slot = row[slot]
        if count > 1:
            sizes.append(count)
    return tuple(sorted(sizes))


def draw_rows(rng, n, sites, kind):
    rows = [list(range(n))]
    rejected = 0
    near_types = {(4,), (2, 2, 2)}
    for reader in sites[1:]:
        for _ in range(10_000):
            if kind == "far":
                row = rng.sample(range(n), n)
            else:
                row = list(range(n))
                if rng.randrange(2) == 0:
                    cycle = rng.sample(range(n), 4)
                    for dest, old in zip(cycle, cycle[1:] + cycle[:1], strict=True):
                        row[dest] = old
                else:
                    slots = rng.sample(range(n), 6)
                    for a, b in zip(slots[::2], slots[1::2], strict=True):
                        row[a], row[b] = b, a
            # Keep the same per-letter ejection rule as the L1249 experiment.
            if any((row[dest] + 1) % n == reader for dest in sites):
                rejected += 1
                continue
            assert kind == "far" or cycle_sizes(row) in near_types
            rows.append(row)
            break
        else:
            raise ValueError(f"No reader-legal {kind} row in 10,000 draws")
    return rows, rejected


def window_replay(packet_path, key, branch_id):
    """Compare the full deck-to-deck relabelling at every copied offset."""
    g = geometry()
    case = load_case(packet_path)
    branches, exclusions = infer(case, g["windows"], g["edits"])
    branch = next(item for item in branches if item["index"] == branch_id)
    histories = []
    for line in key["plaintext"]:
        decks = [key["q"]]
        for letter in line:
            last = decks[-1]
            decks.append([last[(x + 1) % case.n] for x in key["T"][letter]])
        histories.append(decks)
    audited = 0
    for run in branch["runs"]:
        (i, s), (j, t) = run["starts"]
        mapping = dict(zip(histories[i][s], histories[j][t], strict=True))
        assert len(mapping) == len(set(mapping.values())) == case.n
        for (b, u), (c, v) in pairs(run):
            assert key["plaintext"][b][u] == key["plaintext"][c][v]
            assert dict(zip(histories[b][u], histories[c][v], strict=True)) == mapping
            assert mapping[case.ciphertext[b][u]] == case.ciphertext[c][v]
            audited += 1
    windows = len({run["window"] for run in branch["runs"]})
    assert windows == len(g["windows"]) == 18
    return dict(windows=windows, clean_runs=len(branch["runs"]), paired_letters=audited,
                planted_branch=branch_id, survived=[item["index"] for item in branches],
                excluded=exclusions)


def null_case(label, parent_packet, parent_answer, kind, seed):
    parent = read(parent_packet)
    inherited = read(parent_answer)
    key = inherited.get("key", inherited)
    g = geometry()
    branches, _ = infer(load_case(parent_packet), g["windows"], g["edits"])
    verified = physical(parent, key, branches)
    assert len(verified["passed_branches"]) == 1
    branch, = verified["passed_branches"]
    assert replay(parent, key, "L1249")["decoded"]
    text, n, sites = key["plaintext"], parent["n"], parent["sites"]
    rng = Random(seed)
    reset = rng.sample(range(n), n)
    rows, rejected = draw_rows(rng, n, sites, kind)
    outside = [i for i, row in enumerate(rows) if not legal(row, i, sites, "L1249", n)]
    used = {x for line in text for x in line}
    assert used & set(outside)
    for i, row in enumerate(rows):
        assert all((row[dest] + 1) % n != sites[i] for dest in sites)
    cipher = encrypt(text, reset, rows, sites)
    assert all(a != b for line in cipher for a, b in zip(line, line[1:]))
    assert cipher != parent["ciphertext"]
    packet = parent | dict(ciphertext=cipher)
    answer = dict(q=reset, T=rows, plaintext=text)
    checks = replay(packet, answer, "free")
    paths = save_case(label, packet, answer, branch, seed=seed, kind=kind,
                      parent_packet=pin(parent_packet), parent_answer=pin(parent_answer))
    copy = window_replay(paths[0], answer, branch)
    original_copy = window_replay(parent_packet, key, branch)
    assert all(copy[field] == original_copy[field] for field in ("windows", "clean_runs", "paired_letters"))
    return paths, dict(kind=kind, seed=seed, replay=checks, copy=copy,
                       parent_copy=original_copy, outside_L1249_rows=outside,
                       used_outside_L1249_rows=sorted(used & set(outside)), rejected_rows=rejected,
                       cycle_types={str(shape): amount for shape, amount in
                                    Counter(map(cycle_sizes, rows)).items()},
                       same_crib=True, same_reader_sites=True, same_hidden_text=True,
                       changed_glyph_cells=sum(a != b for left, right in
                                               zip(cipher, parent["ciphertext"], strict=True)
                                               for a, b in zip(left, right, strict=True)),
                       glyphs_used=dict(null=len({g for line in cipher for g in line}),
                                        plant=len({g for line in parent["ciphertext"] for g in line})))


def plant_case(label, source):
    import px1695_packets as law
    from s83_1749_inputs import cuts

    g = geometry()
    with patch.multiple(law, LABELS=(label,), SEED=PLANT_SEEDS[label]):
        full, key, draw, provenance = law.source_and_packet(label, source, 83, read(law.GEOMETRY), g["edits"])
    supplied = int(label.split("-")[1])
    packet = mask(full, cuts(supplied))
    paths = save_case(label, packet, key, draw["branch"], draw=draw, provenance=provenance)
    branches, _ = infer(load_case(paths[0]), g["windows"], g["edits"])
    audited = physical(packet, key, branches)
    assert audited and audited["windows"] == 18
    return paths, dict(physical=audited, draw=draw, cuts=cuts(supplied), book=source["id"])
