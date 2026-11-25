"""Run the opened Finnish hand-off, archived English repairs and controls."""
from time import process_time
from unittest.mock import patch

from fm1577_common import encrypt, legal
from ft1578_runtime import ROOT, awake, pin, read, verify, write
import ho1783_run as h
from jl1778_signal import Residual, perturbations

SHORT_CPU = 30
MAX_BANKS = 20
REPAIR_CPU = 360
WRONG_BANK_SEED = 178301


def restore_english():
    archived = read(h.JOINT / "ARCHIVE_NEAR_PROPOSAL.json")
    verify(archived["closed_case"])
    protocol = read(h.old_data.ARCHIVE / "PROTOCOL.json")
    tag = archived["case"]
    book, law, layout = protocol["plants"][tag]
    model, books = h.practice({book: protocol["public_sources"][book]})
    packet, key, draw = h.plants.draw(model, books[book], law, layout, tag)
    source = h.WORK / "inputs/en-archive.infer.json"
    write(source, {k: packet[k] for k in ("crib", "ciphertext")})
    verify(archived["source_packet"], source)
    original = encrypt(packet["crib"], archived["reset"], archived["moves"], archived["sites"])
    assert sum(x == y for a, b in zip(original, packet["ciphertext"], strict=True)
               for x, y in zip(a, b, strict=True)) == archived["matched_glyphs"] == 1006
    return packet, archived, key, draw


def english_shuffle():
    freeze = read(h.JOINT / "FREEZE.json")
    model, books = h.practice({"en": freeze["books"]["en"]})
    with patch.object(h.plants, "seed", h.old_layout.seed):
        packet, _, _ = h.plants.draw(model, books["en"], "W4", "no-adjacent", "fresh-en-w4")
        source = {k: packet[k] for k in ("crib", "ciphertext")}
        shuffled = h.plants.shuffled(source, h.old_layout.NULL)
    destination = h.WORK / "inputs/stage1-en-shuffle.infer.json"
    write(destination, shuffled)
    expected = read(h.JOINT / "DRAWS.json")["cases"][h.old_layout.NULL]["packet"]
    verified = verify(expected, destination)
    layout, timing = h.layout_case("stage1-en-shuffle", shuffled)
    if layout and layout["status"] == "PROVED_KEYLESS":
        return dict(status="PROVED_KEYLESS", certified=False, layout=layout, layout_timing=timing,
                    frozen_input=verified, cpu_seconds=timing["cpu_seconds"])
    if not layout or not layout["candidates"]:
        return dict(status=layout["status"] if layout else timing["status"], certified=False,
                    layout=layout, layout_timing=timing, cpu_seconds=timing["cpu_seconds"])
    return h.run_reader("stage1-en-shuffle", packet | shuffled | {"sites": layout["candidates"][0]["sites"]})


def wrong_bank(packet):
    prefix = {name: [body[:cut] for body, cut in zip(packet[name], h.CUTS, strict=True)]
              for name in ("crib", "ciphertext")}
    residual = Residual(prefix | {"a": packet["a"]})
    for seed in range(WRONG_BANK_SEED, WRONG_BANK_SEED + 64):
        letters, layouts = perturbations(packet, packet["sites"], seed)
        violations, _ = residual.score(layouts["k2"])
        if violations:
            break
    else:
        raise RuntimeError("No exact rotation conflict in the declared wrong-bank menu")
    wrong = packet | {"sites": layouts["k2"]}
    grade = h.old_layout.layout_grade(packet, wrong["sites"], packet["sites"])
    assert grade["used_site_errors"] == 2
    result = h.run_reader("stage1-fi-wrong", h.mask(wrong, h.CUTS))
    return result | dict(changed=letters[:2], layout_grade=grade, seed=seed, prefix_hard_conflicts=violations)


def rank_replacements(packet, archived):
    residual = Residual(packet)
    sites = archived["sites"]
    candidates = []
    for letter in sorted(h.old_data.used_counts(packet)):
        ranked = residual.rank(sites, letter)
        for local_rank, (_, _, site) in enumerate(ranked, 1):
            if site == sites[letter]:
                continue
            bank = sites.copy()
            bank[letter] = site
            candidates.append((residual.score(bank), letter, site, local_rank, bank))
    candidates.sort()
    return [dict(hard=hard, soft=soft, letter=letter, site=site, local_rank=rank, sites=bank)
            for (hard, soft), letter, site, rank, bank in candidates[:MAX_BANKS]]


def short_reader(tag, packet, archive):
    import numpy as np

    q, rows = archive["reset"], archive["moves"]
    guess = encrypt(packet["crib"], q, rows, packet["sites"])
    archive_hits = sum(x == y for a, b in zip(guess, packet["ciphertext"], strict=True)
                       for x, y in zip(a, b, strict=True))
    prior_failure = read(h.OUT / "ARCHIVE_HINT_RETRY.json")
    retry = prior_failure if prior_failure and prior_failure["tag"] == tag else None
    if retry:
        pair = tuple(h.WORK / "inputs" / f"{tag}.{kind}.json" for kind in ("packet", "root"))
        assert read(pair[0]) == packet and read(pair[1])["root_complete"]
        initial = {"cpu_seconds": sum(row["cpu_seconds"] for row in retry["root_exports"])}
    else:
        pair, _, initial = h.export(tag, packet)
    if not read(pair[1])["root_consistent"]:
        return dict(status="PROVED_KEYLESS", certified=False, reader_cpu_seconds=0,
                    root_cpu_seconds=initial["cpu_seconds"], cpu_seconds=initial["cpu_seconds"],
                    archive_hits=archive_hits)
    # The archive's natural no-double law permits rows outside v4w's menu.
    # Replace those hints with the legal identity row before giving them to v4w.
    rejected = [x for x, row in enumerate(rows) if not legal(row, x, packet["sites"], "L1249", 83)]
    identity = list(range(packet["n"]))
    hints = [identity if x in rejected else row for x, row in enumerate(rows)]
    assert all(legal(row, x, packet["sites"], "L1249", 83) for x, row in enumerate(hints))
    predicted = encrypt(packet["crib"], q, hints, packet["sites"])
    prefix_hits = sum(x == y for a, b in zip(predicted, packet["ciphertext"], strict=True)
                      for x, y in zip(a, b, strict=True))
    proposal = h.WORK / "inputs" / f"{tag}.hint.json"
    soft = proposal.with_suffix(".npz")
    write(proposal, dict(q=q, T=hints, rankings=[[row] for row in hints], menu_counts=[1] * len(hints),
                         prefix_hits=prefix_hits))
    np.savez(soft, q=np.asarray(q), moves=np.eye(packet["n"])[hints])
    selection = dict(proposal=pin(proposal), soft=pin(soft))
    charged = retry["failed_reader_cpu_seconds"] if retry else 0
    with patch.object(h.reader, "READ_CPU", SHORT_CPU - charged):
        decision = h.reader.read_case(tag, 1, pair, selection)
    event = decision or dict(status="AWAKE_LIMIT", witness=None, cpu_seconds=0)
    return dict(status=event["status"], certified=event["witness"] is not None,
                reader_cpu_seconds=event["cpu_seconds"] + charged, root_cpu_seconds=initial["cpu_seconds"],
                cpu_seconds=event["cpu_seconds"] + charged + initial["cpu_seconds"], witness=event["witness"],
                trials=event.get("trials", {}), replay=event.get("replay"),
                archive_hits=archive_hits, legal_hint_hits=prefix_hits, archive_rows_outside_v4w=rejected)


def english_arm():
    packet, archive, _, draw = restore_english()
    start = process_time()
    ranked = rank_replacements(packet, archive)
    rank_cpu = process_time() - start
    h.checkpoint("ARCHIVE_RANKS", status="RANKED_BEFORE_SEARCH", rank_cpu_seconds=rank_cpu,
                 compiled_archive=pin(h.JOINT / "ARCHIVE_NEAR_PROPOSAL.json"), ranked=ranked,
                 input_draw=draw, short_cpu_seconds=SHORT_CPU)
    trials = []
    for i, row in enumerate(ranked, 1):
        if h.ACTIVE - awake() <= 45:
            break
        candidate = packet | {"sites": row["sites"]}
        trial = short_reader(f"stage1-en-bank{i:02}", candidate, archive)
        trial["layout_grade"] = h.old_layout.layout_grade(packet, row["sites"], packet["sites"])
        trials.append(trial)
        h.checkpoint("ARCHIVE_TRIALS", status="RUNNING", trials=trials)
    exact = None
    if len(trials) == len(ranked) and not any(trial["certified"] for trial in trials):
        if h.ACTIVE - awake() > 12:
            exact = joint_repair(packet, archive, ranked)
    stages = [*trials, *([exact] if exact else [])]
    return dict(certified=any(trial["certified"] for trial in stages), trials=trials,
                exact_repair=exact, rank_cpu_seconds=rank_cpu, candidates_run=len(trials),
                cpu_seconds=rank_cpu + sum(trial["cpu_seconds"] for trial in stages))


def joint_repair(packet, archive, ranked):
    data = h.WORK / "inputs/en-archive.repair.json"
    output = h.WORK / "workers/en-archive.repair.json"
    write(data, dict(packet=packet, archive=archive, best_ranked_bank=ranked[0]["sites"]))
    cap = min(REPAIR_CPU, (h.ACTIVE - awake() - 3) / 1.2)
    timing = h.simple_worker("en-archive-joint-repair", "joint-repair", cap, data, output, cap)
    raw = read(output) or {}
    key = raw.pop("key", None)
    if key:
        sites = raw["sites"]
        raw["replay"] = h.plants.physical(packet | {"sites": sites}, key, "L1249")
        raw["layout_grade"] = h.old_layout.layout_grade(packet, sites, packet["sites"])
        raw["witness"] = pin(output)
    return dict(status=raw.pop("status", timing["status"]), certified=key is not None,
                cpu_seconds=timing["cpu_seconds"], timing=timing, **raw)


def run():
    h.setup()
    assert read(h.OUT / "STAGE0.json")["oracle"]["certified"]
    h.stage(1)
    if not (h.OUT / "STAGE1_PROTOCOL.json").exists():
        h.checkpoint("STAGE1_PROTOCOL", status="DECLARED", en_short_reader_cpu_seconds=SHORT_CPU,
                     en_max_banks=MAX_BANKS, en_joint_repair_cpu_seconds=REPAIR_CPU,
                     wrong_bank_seed=WRONG_BANK_SEED, full_starts=19, full_reader_cpu_seconds=1500,
                     wrong_bank_rule="First of 64 seeded two-site moves with a hard 840-prefix rotation conflict.",
                     short_reader="Frozen phases with archived hints and identity for out-of-menu rows.")
    packet, key, *_ = h.known_finnish()
    layout = read(h.WORK / "workers/replay-fi.layout.json")
    sites = layout["candidates"][0]["sites"]
    site_grade = h.old_layout.layout_grade(packet, sites, packet["sites"])
    assert site_grade["used_site_errors"] == 0
    rotated = h.plants.rotate_key(key, site_grade["rotation"])
    proposed = packet | {"sites": sites}
    assert h.plants.physical(proposed, rotated, "L1249")["messages"] == 9
    saved = read(h.OUT / "STAGE1_CONTROLS.json") or {}
    controls = {}
    for name, operation in (("shuffle", english_shuffle), ("wrong_bank", lambda: wrong_bank(packet))):
        controls[name] = saved[name] if name in saved else operation()
        h.checkpoint("STAGE1_CONTROLS", status="CHECKPOINT", **controls)
    saved_fi = read(h.OUT / "STAGE1_FI.json")
    finnish = (saved_fi["supplied_840"] if saved_fi else
               h.run_reader("stage1-fi-840", h.mask(proposed, h.CUTS), rotated))
    if not saved_fi:
        h.checkpoint("STAGE1_FI", status="CHECKPOINT", supplied_840=finnish, layout_grade=site_grade)
    en = english_arm() if h.ACTIVE - awake() > 45 else None
    h.checkpoint("STAGE1_EN", status="CHECKPOINT", archive=en)
    whole = (h.run_reader("stage1-fi-whole", proposed, rotated)
             if not finnish["certified"] and h.ACTIVE - awake() > 45 else None)
    real = [row for row in (finnish, en, whole) if row is not None]
    silent = all(not row["certified"] and (row["status"] == "PROVED_KEYLESS" or
                 row.get("reader_cpu_seconds", 0) >= 1499.5) for row in controls.values())
    passed = any(row["certified"] for row in real) and silent
    result = dict(status="PASS" if passed else "NO_PASS", supplied_840=finnish, supplied_whole=whole,
                  selected_layout=site_grade, archive=en, controls=controls)
    h.checkpoint("STAGE1", **result)
    return result


if __name__ == "__main__":
    run()
