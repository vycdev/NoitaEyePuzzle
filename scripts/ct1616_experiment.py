"""Frozen practice, certificate checks and one public card-touch measurement."""

from collections import Counter
from copy import deepcopy
from itertools import combinations
from pathlib import Path
import json
import signal
import time

from ct1616_proof import (
    canonical, digest, encode, path_fingerprint, raw_from_cipher, raw_from_pairs, require,
    verify, verify_true_mask,
)
from fm1612_filter import audit, layout, partition
from fm1612_practice import analyze, encode_arm, material
from tb1614_bound import exact_bound, group_paths, verify as legacy_verify
from tb1614_practice import FORK_RECEIPT, LINE_RECEIPT, check_physical
from tr1611_clauses import scan
from tr1611_packets import CUTOFF, LANGUAGES, L, N, NAMES, READERS, books, encrypt, read, shuffle

WORK = Path("generated/ct1616")
OUT = Path("results/compacttouch83_1616_20261122")
OLD = Path("results/touchbudget83_1614_20261122")
PUBLIC = Path("data/derived/messages.json")
SEEDS = dict(PILOT=1616000000, CONFIRM=1616100000)
ARMS = ("W4", "C0nd", "PURE")
TOTALS = dict(PILOT=4, CONFIRM=16)
COMPUTE_SECONDS, VERIFY_SECONDS = 10, 5
PROOF_BYTES, MANIFEST_ROW_BYTES = 256 * 1024, 4096
FRAMING = dict(n=N, readers=list(READERS), cutoff=CUTOFF, order=list(NAMES), lengths=list(L))
OLD_PINS = {
    "PROTOCOL.json": "06be2d4f9188e89b2f7037fece204f99a9c5576a89362c41fd4f4f64a80b95b2",
    "PILOT_PROOFS_EN.jsonl": "5e5755572328cf7e279093f06d5fd46b87e0b91f9cd4f0f2b2b948601a190fd5",
    "PILOT_PROOFS_FI.jsonl": "41d9b484c82bd2f094bc7ab3b3dfe066ebb6bf8c3941b6c792bb7e0a5fd15d23",
}


def now():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def timed(label, limit, action):
    """The serial worker enforces separate awake caps for compute and verification."""
    start, cpu = now(), time.process_time()

    def expire(_signal, _frame):
        raise TimeoutError(f"{label} exceeded {limit}s")

    previous = signal.signal(signal.SIGALRM, expire)
    signal.setitimer(signal.ITIMER_REAL, limit)
    try:
        value = action()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
    elapsed = now() - start
    if elapsed > limit:
        raise TimeoutError(f"{label} exceeded {limit}s")
    return value, dict(awake=round(elapsed, 9), cpu=round(time.process_time() - cpu, 9))


def rows(path):
    with Path(path).open("rb") as handle:
        return [json.loads(line) for line in handle]


def proof_input(result, legacy, check):
    families = group_paths(result["pairs"])
    if legacy is None:
        legacy, nodes = exact_bound(families, check)
    else:
        old = legacy_verify(legacy, raw_from_pairs(result["pairs"]), check)
        nodes = None
        assert old["bound"] == sum(len(r["witness"]) for r in legacy)
    encoded = encode(families, legacy, check)
    payload = dict(raw_sha256=path_fingerprint(raw_from_pairs(result["pairs"])), glyphs=encoded)
    return legacy, payload, nodes


def compute_packet(arm, text, reset, seed, parent, check, saved=None):
    if arm == "SHUFFLE":
        cipher, _ = shuffle(parent, seed)
    else:
        cipher, pulls, _ = encode_arm(text, reset, seed, arm)
    tree = layout(cipher)
    result, filters, _ = analyze(cipher, tree)
    cipher_sha = digest(cipher)
    if saved is not None:
        assert cipher_sha == saved["ciphertext_sha256"]
    legacy, payload, nodes = proof_input(result, None if saved is None else saved["proof"], check)
    truth, mask = None, None
    if arm != "SHUFFLE":
        truth, mask = check_physical(cipher, text, reset, pulls, READERS, tree, result, filters, legacy)
    if arm == "PURE":
        assert truth["true_total_touches"] == 0 and not result["pairs"] and not legacy
    return dict(cipher=cipher, cipher_sha=cipher_sha, scan=result, proof=payload, legacy=legacy,
                search_nodes=nodes, truth=truth, mask=mask)


def check_packet(packet, n, readers, cutoff, check):
    check()
    # Replay the exact JSON representation and derive the clauses without the optimizer's masks.
    printed = canonical(packet["proof"])
    require(len(printed) <= PROOF_BYTES, "Compact proof exceeds packet byte limit")
    data = json.loads(printed)
    raw, incoming, pair_count = raw_from_cipher(packet["cipher"], n, readers, cutoff)
    scan_result = packet["scan"]
    assert list(map(list, zip(scan_result["parents"][1:], scan_result["labels"][1:], strict=True))) == incoming
    assert pair_count == len(scan_result["pairs"]) and raw == raw_from_pairs(scan_result["pairs"])
    replay, scope = verify(raw, data["glyphs"], data["raw_sha256"], check)
    assert replay["minima"] == [(r["glyph"], len(r["witness"])) for r in packet["legacy"]]
    if packet["mask"] is not None:
        support = {e: frozenset(glyphs) for e, glyphs in packet["mask"]}
        assert list(support) == list(range(1, len(incoming) + 1))
        verify_true_mask(raw, support)
        touched = sum(glyph in support[e] for glyph, edges in scope.items() for e in edges)
        assert replay["bound"] <= touched == packet["truth"]["true_contributing_touches"]
        assert sum(map(len, support.values())) == packet["truth"]["true_total_touches"]
    return replay, scope


def summarize_packet(packet, verified, compute_time, verify_time):
    return dict(
        **verified, raw_pairs=len(packet["scan"]["pairs"]), search_nodes=packet["search_nodes"],
        ciphertext_sha256=packet["cipher_sha"], raw_sha256=packet["proof"]["raw_sha256"],
        compact_sha256=digest(packet["proof"]), legacy_sha256=digest(packet["legacy"]),
        compact_bytes=len(canonical(packet["proof"])), legacy_bytes=len(canonical(packet["legacy"])),
        compute=compute_time, verify=verify_time,
        true_mask_sha256=None if packet["mask"] is None else digest(packet["mask"]),
        truth=packet["truth"],
    )


def evaluate(arm, text, reset, seed, parent, check, saved=None):
    packet, compute_time = timed("Packet compute", COMPUTE_SECONDS, lambda: compute_packet(
        arm, text, reset, seed, parent, check, saved))
    (verified, _), verify_time = timed("Packet verifier", VERIFY_SECONDS, lambda: check_packet(
        packet, N, READERS, CUTOFF, check))
    info = summarize_packet(packet, verified, compute_time, verify_time)
    if saved is not None:
        assert info["bound"] == saved["bound"]
    return packet["cipher"], packet["proof"], info


def toy_families(check):
    counts = Counter()
    reused = 0
    options = [frozenset(e for e in range(1, 5) if bits & (1 << (e - 1))) for bits in range(16)]
    masks = [sum(1 << e for e in p) for p in options[1:]]
    hits = [sum(1 << i for i, p in enumerate(options[1:]) if choice & p) for choice in options]
    for family in range(1 << len(masks)):
        check()
        selected = [i for i in range(len(masks)) if family & (1 << i)]
        raw = {0: {options[1 + i] for i in selected}}
        paths = [masks[i] for i in selected]
        if paths:
            paths.append(paths[0])
        families = {0: paths[::-1]}
        legacy, _ = exact_bound(families, check)
        coded = encode(families, legacy, check)
        checked, _ = verify(raw, coded, path_fingerprint(raw), check)
        best = min(len(choice) for choice, hit in zip(options, hits, strict=True) if family & hit == family)
        assert best == checked["bound"]
        counts[best] += 1
        reused += checked["reused_references"]
    assert reused > 0
    return dict(families=sum(counts.values()), masks_per_family=16, exact_histogram=dict(counts),
                valid_shared_references=reused)


def physical_toy(name, text, reset, pulls, readers, check, pinned=None):
    n = len(reset)
    assert all(sorted(p) == sorted(reset) for p in pulls)
    assert all(p[r] != readers[a] for a, p in enumerate(pulls) for r in readers)
    cipher = encrypt(text, reset, pulls, readers)
    assert all(a != b for row in cipher for a, b in zip(row, row[1:]))
    if pinned is not None:
        assert cipher == pinned
    tree = layout(cipher)
    result = scan(cipher, n, readers, CUTOFF)
    filters = partition(result)
    audit(cipher, n, readers, CUTOFF, result, tree, filters)
    legacy, payload, nodes = proof_input(result, None, check)
    truth, mask = check_physical(cipher, text, reset, pulls, readers, tree, result, filters, legacy)
    packet = dict(cipher=cipher, cipher_sha=digest(cipher), scan=result, proof=payload, legacy=legacy,
                  search_nodes=nodes, truth=truth, mask=mask)
    (verified, _), duration = timed("Toy verifier", VERIFY_SECONDS, lambda: check_packet(
        packet, n, readers, CUTOFF, check))
    return dict(name=name, **verified, truth=truth, verify=duration), packet


def tamper_checks(fork, check):
    options = [frozenset(p) for p in combinations((1, 2, 3), 2)]
    families = {0: [sum(1 << edge for edge in p) for p in options]}
    raw = {0: set(options)}
    legacy, _ = exact_bound(families, check)
    good = encode(families, legacy, check)
    sha = path_fingerprint(raw)
    assert verify(raw, good, sha, check)[0]["branch_nodes"] > 0

    def replace(index, value, *, node=None):
        bad = deepcopy(good)
        if node is None:
            bad[0][index] = value
        else:
            bad[0][2][node][index] = value
        return bad

    root = good[0][2][-1]
    tampered = [
        ("witness mask", raw, replace(1, [1])),
        ("raw path mask", {0: {*raw[0], frozenset({4})}}, good),
        ("invalid packing path index", raw, replace(1, 999, node=0)),
        ("inactive packing path index", raw, replace(1, root[1], node=0)),
        ("invalid branch path index", raw, replace(1, 999, node=-1)),
        ("missing branch edge", raw, replace(2, [*good[0][2][:-1], root[:-1]])),
        ("forward reference", raw, replace(2, len(good[0][2]) - 1, node=-1)),
        ("reference to a different unhit family", raw, replace(3, root[2], node=-1)),
        ("different budget", raw, replace(1, [1, 2, 3])),
    ]
    failures = {}
    for name, input_raw, bad in tampered:
        try:
            verify(input_raw, bad, sha, check)
        except ValueError as exc:
            failures[name] = str(exc)
        else:
            raise AssertionError(f"Accepted altered {name}")

    support = {edge: set(glyphs) for edge, glyphs in fork["mask"]}
    fork_raw = raw_from_pairs(fork["scan"]["pairs"])
    glyph = min(fork_raw)
    for edge in set().union(*fork_raw[glyph]):
        support[edge].discard(glyph)
    try:
        verify_true_mask(fork_raw, support)
    except ValueError as exc:
        failures["planted touch mask"] = str(exc)
    else:
        raise AssertionError("Accepted altered planted touch mask")
    return failures


def build(to_report, check):
    start = now()
    exhaustive = toy_families(check)
    line, fork = read(LINE_RECEIPT)["witnesses"]["within"], read(FORK_RECEIPT)["witness"]
    line_result, _ = physical_toy("pinned line", line["plaintext"], line["reset"], line["pulls"],
                                  line["readers"], check, line["ciphertext"])
    fork_result, fork_packet = physical_toy("pinned fork", fork["synthetic_letters"], fork["reset"],
                                            fork["pulls"], fork["readers"], check, fork["ciphertext"])
    assert fork_result["minima"] == [(1, 1), (2, 1), (3, 1)]
    assert fork_packet["mask"] == fork["true_mask"]
    mixed, _ = physical_toy("mixed line", [[1] * 9], list(range(6)),
                            [[1, 2, 3, 4, 5, 0], [0, 3, 4, 1, 2, 5]], [0, 3], check)
    assert mixed["minima"] == [(1, 3), (3, 4)]
    pure, _ = physical_toy("pure fork", [[0] * 7, [0, 1, 0, 1, 0, 1, 0]], list(range(6)),
                           [[1, 2, 3, 4, 5, 0]] * 2, [0, 3], check)
    assert pure["bound"] == 0 and pure["truth"]["true_total_touches"] == 0
    toys = dict(exhaustive=exhaustive, cases=[line_result, fork_result, mixed, pure],
                tamper_rejections=tamper_checks(fork_packet, check), awake_seconds=round(now() - start, 6))
    to_report("TOYS", toys)

    saved = [item for language in LANGUAGES for item in rows(OLD / f"PILOT_PROOFS_{language.upper()}.jsonl")]
    assert [(r["language"], r["index"], r["arm"]) for r in saved] == [
        (language, index, arm) for language, count in (("en", 4), ("fi", 0))
        for index in range(count) for arm in ARMS
    ] + [("fi", 0, "W4")]
    plan = read(OLD / "PROTOCOL.json")
    base = plan["seeds"]["PILOT"]
    corpus = books()
    for item in saved + [dict(language="fi", index=0, arm="C0nd", seed=base + 1000)]:
        who = {k: item[k] for k in ("language", "index", "seed", "arm")}
        source, text, reset = material(corpus, who["language"], who["index"], base)
        assert source["seed"] == who["seed"]
        old_packet = "proof" in item
        _, proof, info = evaluate(who["arm"], text, reset, who["seed"], None, check,
                                  item if old_packet else None)
        if not old_packet:
            assert info["legacy_bytes"] > plan["runtime"]["packet_proof_bytes"]
            assert info["compact_bytes"] < plan["runtime"]["packet_proof_bytes"]
        yield dict(**who, stress=not old_packet, **info), proof


def panel(stage, check):
    corpus = books()
    arms = ARMS if stage == "PILOT" else (*ARMS, "SHUFFLE")
    source_shas = ({r["text_sha256"] for r in rows(OUT / "PILOT_PACKETS.jsonl")}
                   if stage == "CONFIRM" else set())
    for language in LANGUAGES:
        for index in range(TOTALS[stage]):
            check()
            source, text, reset = material(corpus, language, index, SEEDS[stage])
            text_sha, reset_sha = digest(text), digest(reset)
            assert text_sha not in source_shas
            source_shas.add(text_sha)
            parent = None
            for arm in arms:
                check()
                cipher, proof, info = evaluate(arm, text, reset, source["seed"], parent, check)
                if arm == "W4":
                    parent = cipher
                yield dict(**source, arm=arm, text_sha256=text_sha, reset_sha256=reset_sha, **info), proof


def panel_summary(stage, records):
    arms = ARMS if stage == "PILOT" else (*ARMS, "SHUFFLE")
    bounds, wins = {}, {}
    for language in LANGUAGES:
        by_arm = {arm: [r["bound"] for r in records if r["language"] == language and r["arm"] == arm]
                  for arm in arms}
        assert all(len(v) == TOTALS[stage] for v in by_arm.values()) and not any(by_arm["PURE"])
        differences = [a - b for a, b in zip(by_arm["C0nd"], by_arm["W4"], strict=True)]
        bounds[language] = by_arm
        wins[language] = dict(strict=sum(d > 0 for d in differences), ties=differences.count(0),
                              losses=sum(d < 0 for d in differences), pairs=len(differences))
    best = [r["strict"] for r in wins.values()]
    passed = min(best) >= 3 and sum(best) >= 7 if stage == "PILOT" else min(best) >= 12
    return dict(status="PASS" if passed else "STOP", bounds=bounds, wins=wins, arms=arms,
                pure_zeros=2 * TOTALS[stage], planted_replays=sum(r["truth"] is not None for r in records))


def eye_packet(check):
    data = read(PUBLIC)["messages"]
    cipher = [data[name]["values"][1:] for name in NAMES]
    assert list(map(len, cipher)) == FRAMING["lengths"]
    assert all(type(g) is int and 0 <= g < N for row in cipher for g in row)
    result = scan(cipher, N, READERS, CUTOFF)
    assert not result["triples"]
    legacy, payload, nodes = proof_input(result, None, check)
    return dict(cipher=cipher, cipher_sha=digest(cipher), scan=result, proof=payload, legacy=legacy,
                search_nodes=nodes, truth=None, mask=None)


def ranks(observed, confirmation):
    results = []
    for language in LANGUAGES:
        for arm in confirmation["arms"]:
            values = confirmation["bounds"][language][arm]
            below, above = sum(x < observed for x in values), sum(x > observed for x in values)
            tied = len(values) - below - above
            results.append(dict(
                language=language, arm=arm, n=len(values), minimum=min(values), maximum=max(values),
                below=below, tied=tied, above=above, lower_rank=[1 + below + tied, 1 + len(values)],
                upper_rank=[1 + above + tied, 1 + len(values)],
            ))
    return results


def measure_eye(confirmation, check):
    packet, compute_time = timed("Public compute", COMPUTE_SECONDS, lambda: eye_packet(check))
    (verified, scope), verify_time = timed("Public verifier", VERIFY_SECONDS, lambda: check_packet(
        packet, N, READERS, CUTOFF, check))
    summary = summarize_packet(packet, verified, compute_time, verify_time)
    observed = verified["bound"]
    comparisons = ranks(observed, confirmation)
    free = [r for r in comparisons if r["arm"] == "C0nd"]
    side = ("above" if all(observed > r["maximum"] for r in free) else
            "below" if all(observed < r["minimum"] for r in free) else None)
    evidence = dict(framing=FRAMING, ciphertext=packet["cipher"], certificate=packet["proof"],
                    bound=observed, ciphertext_sha256=packet["cipher_sha"])
    eligible = observed > 0 and side is not None
    handoff = None
    if eligible:
        handoff = dict(bound=observed, ref="EYE_PROOF.json", edge_ids="first-encounter trie child prefix IDs",
                       edge_parent_and_glyph=[[p, g] for p, g in zip(
                           packet["scan"]["parents"][1:], packet["scan"]["labels"][1:], strict=True)],
                       edge_row_id_offset=1, contributing_edges_by_glyph=[
                           [glyph, sorted(edges)] for glyph, edges in sorted(scope.items())],
                       premises=["common deck reset", "deterministic shared update", "fixed injective floor readers",
                                 "pure +1 advance reference"],
                       inequality="sum_g sum_e_in_contributing_edges[g] touch(e,g) >= bound")
    return dict(status="PASS", **summary, ranks=comparisons, outside_free_ranges_side=side,
                fact_eligible=eligible), evidence, handoff


def replay_public(path, check):
    data = read(path)
    cipher, certificate = data["ciphertext"], data["certificate"]
    assert data["framing"] == FRAMING and digest(cipher) == data["ciphertext_sha256"]
    assert list(map(len, cipher)) == FRAMING["lengths"]
    assert all(type(g) is int and 0 <= g < N for row in cipher for g in row)
    raw, _, _ = raw_from_cipher(cipher, N, READERS, CUTOFF)
    verified, _ = verify(raw, certificate["glyphs"], certificate["raw_sha256"], check)
    assert verified["bound"] == data["bound"]
    return verified
