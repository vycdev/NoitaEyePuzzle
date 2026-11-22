"""Freeze and run the paired synthetic joint-return catalogue experiment."""

from collections import Counter
from fractions import Fraction
from importlib.metadata import version
from itertools import product
import json
from pathlib import Path
from random import Random
import sys

import jr1630_runtime as runtime
from jr1630_controls import KNOWN_SEED, TOYS, backward, direct, precheck
from jr1630_exact import CONFLICT_BUDGET, solve
from jr1630_model import (A, CONSTRUCT_SEED, GAPS, N, READERS, WITNESS_TRIALS, construct,
                          digest, endpoints, from_pulls, grade, observations, packed, positions,
                          rename, replay, witness_row)

CODE = [Path("scripts") / f"jr1630_{part}.py" for part in ("model", "exact", "controls", "runtime", "run")]
PINNED = [Path(name) for name in ("scripts/mt1626_packets.py", "scripts/mt1626_match.py",
                                 "results/returnties83_1627_20261122/FREEZE.json")]
CAPS = dict(TOY_SCOUT=40, PRECHECK=180, DISCOVERY=90, COMPILE_PILOT=90, COMPILE_TOTAL=600,
            PANEL_PILOT=180, CONFIRMATION=360, PUBLIC=25)
BASE_SEEDS = dict(DISCOVERY=1630000000, PANEL_PILOT=1630100000, CONFIRMATION=1630200000)
PAIRS = dict(DISCOVERY=4, PANEL_PILOT=4, CONFIRMATION=8)
WINS = dict(PANEL_PILOT=2, CONFIRMATION=5)
LANGUAGES = ("en", "fi")
MAX_MOTIFS = 64
PUBLIC = Path("data/derived/messages.json")
NEGATIVE_GEOMETRIES = ((4, 4, 4), (7, 2, 10), (10, 1, 4))


def freeze():
    from mt1626_packets import LENGTHS, NAMES, OPENINGS, SHUFFLE_PREFIXES, SOURCES

    before = runtime.stamp()
    assert before["disk_free_bytes"] >= runtime.MIN_DISK
    assert before["awake_seconds"] < runtime.HARD_LIMIT - runtime.RESERVE
    previous = json.loads(PINNED[-1].read_bytes())
    assert tuple(previous["model"]["floor_readers"]) == READERS
    assert previous["public"]["path"] == str(PUBLIC)
    assert previous["public"]["framing"] == "values[1:] in predecessor order"
    runtime.write("FREEZE", dict(
        step=1630, before=before, after=runtime.stamp(),
        precheck_supersedes=runtime.pin(runtime.path("INITIAL_FREEZE")),
        precheck_revision="Initial precheck hit the Glucose4 proof-file error before any discovery draw. "
                          "Log only the selected toy contradiction and catalogue candidates. Verify all toy "
                          "verdicts against both full enumerations.",
        code=[runtime.pin(p) for p in CODE + PINNED],
        versions=dict(python=sys.version, pysat=version("python-sat"), psutil=version("psutil")),
        model=dict(sites=N, alphabet=A, readers=READERS, free_ancestor=True,
                   order="emit, advance each card from s to (s-1) mod 83, apply the fixed letter permutation",
                   W4="permutation moves at most four sites", FREE="arbitrary permutation",
                   adjacency="the emitted card lands outside all readers on each row, including hidden steps",
                   distinct_cards=True, literal_copy_branch=False,
                   same_history="one arbitrary ancestor deck, one shared physical trajectory and fixed row per letter"),
        motif=dict(gaps=GAPS, overlap="1 <= second start - first start <= first gap",
                   positions="union of six-position stencils [0,1,2,d,d+1,d+2] at both starts",
                   labels="first occurrence in increasing physical time, check all equalities and inequalities",
                   motif_key="(first gap, second starting offset, second gap, restricted-growth labels)",
                   dedup="same geometry/start and identical full glyph prefix through the last retained emission"),
        compile=dict(restrict_to_first=MAX_MOTIFS, discovery="all eligible motifs on fixed W4 and FREE discovery arms",
                     order="unique anonymous motif tuples sorted lexicographically, then first 64",
                     W4_query="two equal pairs, track observed cards in exact reduced finite CNF; unobserved cards free",
                     constructive=dict(seed=CONSTRUCT_SEED, trials=WITNESS_TRIALS,
                                       row_job_branches=4096, method="rotating-slot card routing with sparse fixed swaps"),
                     sat=dict(conflicts=CONFLICT_BUDGET, backend="Glucose4", proof="text derivation",
                              independent_checker="Minisat22 unit propagation checks each reverse unit propagation step "
                                                  "through the empty clause; deletions can be ignored"),
                     controls="exactly first pair equal on W4, exactly second pair equal on W4, both equal on FREE",
                     admission="checked exact W4 exclusion plus three independently replayed witnesses",
                     stop="empty pilot or any unverified exclusion proof closes later gates; timed/solver caps are UNKNOWN",
                     continue_rule="pilot must have a verified entry; continue only unstarted rows within 600 total seconds",
                     freeze_table_before_panels=True),
        packets=dict(pairs=PAIRS, languages=LANGUAGES, passes=WINS, stage_base=BASE_SEEDS,
                     seeds="stage base + 1000*language index (en=0, fi=1) + index; reset +10000; "
                           "W4 +20000; FREE +30000; SHUFFLE +40000",
                     books=SOURCES, lengths=LENGTHS, opening_tree=OPENINGS,
                     shuffle_prefixes=SHUFFLE_PREFIXES,
                     matching="same pinned alternating books, T(q=.75) letter stream, initial deck, "
                              "reader layout, body lengths, opening tree and per-row no-repeat condition",
                     shuffle="count- and opening-preserving W4 within-body suffix shuffle, reject any adjacent repeat",
                     truth="match before grading; masks 0,1,2,3 are both different, first tied, second tied, both "
                           "tied; simultaneous W4 ties and explicit replayed W4 ties must miss",
                     thresholds="all arms structurally eligible in every pair, W4 hit rate strictly higher than "
                                "both paired controls in 2/4 pilot and 5/8 confirmation pairs per language"),
        controls=dict(toys=TOYS, toy_oracles="whole-deck push and inverse path enumeration plus exact verdicts; checked proof on contrast",
                      known_key_seed=KNOWN_SEED, relabelling="g -> (7*g+19) mod 83",
                      explicit_simultaneous_W4_tie_geometries=NEGATIVE_GEOMETRIES, corrupt_proof_checks=3),
        public=dict(path=str(PUBLIC), framing=dict(order=NAMES, extraction=previous["public"]["framing"]),
                    attempt_limit=1, rule="verified hit and rate strictly above every FREE and SHUFFLE rate in each "
                                          "language in confirmation, after both paired gates pass",
                    solver_access=False, report="message/zero-based coordinates, clause, width and proof ID",
                    prior="fact 61's published 138 returns, pinned predecessor layout and frame",
                    unexamined_prediction="whether these certified joint clauses occur and clear all matched controls"),
        budget=dict(stage_awake_caps=CAPS, hard_awake_seconds=runtime.HARD_LIMIT,
                    reserve_awake_seconds=runtime.RESERVE, disk_floor_bytes=runtime.MIN_DISK,
                    rss_limit_bytes=runtime.MAX_RSS, worker_threads=1, start=runtime.pin(runtime.path("START")))))


def check_freeze():
    freeze_doc = runtime.read("FREEZE")
    assert freeze_doc["code"] == [runtime.pin(p) for p in CODE + PINNED]
    assert freeze_doc["budget"]["start"] == runtime.pin(runtime.path("START"))


def toy_scout(check):
    """Deterministic toy setup, with no corpora, packet generator, or public data."""
    geometries = ((4, 1, 4), (4, 2, 4), (4, 4, 4), (4, 1, 7), (7, 1, 4))
    results = []
    for n, readers, narrow, wider in ((4, (0, 2), 2, 4), (5, (0, 2), 2, 3)):
        for geometry in geometries:
            check()
            counts, _, keys = direct(n, readers, geometry, wider, check)
            narrow_rel = {(mask, pattern) for (width, mask, pattern) in counts if width <= narrow}
            wide_rel = {(mask, pattern) for (_, mask, pattern) in counts}
            contrasts = sorted(pattern for mask, pattern in wide_rel
                               if mask == 3 and (3, pattern) not in narrow_rel
                               and (1, pattern) in narrow_rel and (2, pattern) in narrow_rel)
            results.append(dict(n=n, readers=readers, geometry=geometry, narrow=narrow, wider=wider,
                                keys=keys, contrasts=len(contrasts), example=contrasts[0] if contrasts else None))
            if contrasts:
                other, other_keys = backward(n, readers, geometry, wider, check)
                assert other == counts and other_keys == keys
                return dict(rows=results)
    return dict(rows=results)


def motif_from_geometry(geometry):
    equal_to = {b: a for a, b in endpoints(geometry)}
    labels = {}
    for t in positions(geometry):
        labels[t] = labels[equal_to[t]] if t in equal_to else t
    return geometry, rename(labels.values())


def explicit_negatives(table, check):
    rows = []
    for geometry in NEGATIVE_GEOMETRIES:
        motif = motif_from_geometry(geometry)
        witness, attempts = construct(motif, 3, 4, check)
        assert witness is not None
        receipt = witness_row(witness, motif, 3, READERS, 4, keep=True)
        hit = motif in table
        rows.append(dict(motif=motif, hit=hit, tries=attempts, **receipt))
    return rows


def packet_inputs(stage):
    from mt1626_packets import material, read_prose

    books = read_prose()
    for language_id, language in enumerate(LANGUAGES):
        for index in range(PAIRS[stage]):
            seed = BASE_SEEDS[stage] + 1000 * language_id + index
            book, corpus = books[language][index % 2]
            text, initial, offsets = material(corpus, seed)
            yield dict(language=language, pair=index, seed=seed, book=book, source_offsets=offsets,
                       text_sha256=digest(text), initial_deck_sha256=digest(initial)), text, initial


def pair_arms(row, text, initial, with_shuffle, check):
    from mt1626_packets import check_frame, encrypt, moves, shuffle

    for arm in ("W4", "FREE"):
        check()
        pulls, tries = moves(arm, row["seed"])
        bodies = encrypt(text, initial, pulls, READERS)
        check_frame(bodies)
        width = 4 if arm == "W4" else N
        for body, word in zip(bodies, text, strict=True):
            check()
            assert replay(from_pulls(initial, word, pulls), READERS, width) == tuple(body)
        if arm == "W4":
            w4 = bodies
        yield arm, bodies, text, dict(rejection_draws=tries, replayed_characters=sum(map(len, bodies)))
    if with_shuffle:
        check()
        bodies, tries = shuffle(w4, row["seed"])
        yield "SHUFFLE", bodies, None, dict(rejection_draws=tries, replayed_characters=0)


def discovery(check):
    seen, rows = Counter(), []
    for row, text, initial in packet_inputs("DISCOVERY"):
        arms = {}
        for arm, bodies, _hidden, replay_receipt in pair_arms(row, text, initial, False, check):
            observed = observations(bodies)
            counts = Counter(motif for motif, _, _ in observed)
            seen.update(counts)
            arms[arm] = dict(cipher_sha256=digest(bodies), eligible=len(observed),
                             unique_motifs=len(counts), **replay_receipt)
        rows.append(dict(**row, arms=arms))
    selected = sorted(seen)[:MAX_MOTIFS]
    return dict(pairs=rows, unique_motifs=len(seen), nominated=len(selected), outside_cap=len(seen) - len(selected),
                sorted_observation_digest=digest(sorted(seen.items())),
                motifs=[dict(geometry=geometry, labels=labels, sightings=seen[geometry, labels])
                        for geometry, labels in selected])


def check_w4(motif, mask, check):
    witness, tries = construct(motif, mask, 4, check)
    if witness is not None:
        return "FEASIBLE", witness, tries, "ROTATING_SWAPS"
    state, data = solve(N, READERS, 4, motif, mask, check)
    return state, data, tries, "EXACT_CNF"


def certificate(proof, motif, mask):
    cnf_digest = digest(proof["clauses"])
    proof_digest = digest(proof["proof"])
    proof_id = digest((cnf_digest, proof_digest))
    destination = runtime.WORK / f"certificate_{proof_id}.json"
    raw = packed(dict(motif=motif, mask=mask, cnf_sha256=cnf_digest,
                      proof=proof["proof"], variables=proof["variables"]))
    if not destination.exists():
        with destination.open("xb") as out:
            out.write(raw)
    return dict(proof_id=proof_id, cnf_sha256=cnf_digest, proof_sha256=proof_digest,
                proof_steps=len(proof["proof"]), variables=proof["variables"],
                clauses=len(proof["clauses"]), file=runtime.pin(destination))


def compile_one(motif, index, check):
    row = dict(index=index, motif=motif)
    state, data, tries, method = check_w4(motif, 3, check)
    row.update(method=method, trials=tries, verdict=state)
    if state == "FEASIBLE":
        row["joint_W4"] = witness_row(data, motif, 3, READERS, 4, keep=index == 0)
    if state != "VERIFIED_EXCLUSION":
        return row
    row["certificate"] = certificate(data, motif, 3)
    row["controls"] = {}
    for label, mask in (("first_only", 1), ("second_only", 2)):
        state, witness, tries, method = check_w4(motif, mask, check)
        result = dict(verdict=state, trials=tries, method=method)
        if state == "FEASIBLE":
            result.update(witness_row(witness, motif, mask, READERS, 4, keep=True))
        row["controls"][label] = result
        if state != "FEASIBLE":
            row["verdict"] = "UNCHECKED_EXCLUSION" if state == "UNCHECKED_EXCLUSION" else "CONTROL_UNSAT_OR_CAPPED"
            return row
    witness, tries = construct(motif, 3, N, check)
    if witness is None:
        row["verdict"] = "FREE_CONTROL_CONSTRUCT_CAPPED"
        return row
    control = witness_row(witness, motif, 3, READERS, N, keep=True)
    assert control["max_moved"] > 4
    row["controls"]["both_FREE"] = dict(trials=tries, **control)
    row["admitted"] = True
    return row


def compiled(stage, check):
    pending = runtime.read("DISCOVERY")["motifs"]
    if stage == "COMPILE_CONTINUATION":
        indices = runtime.read("COMPILE_PILOT")["untested"]
    else:
        indices = list(range(len(pending)))
    rows, capped = [], []
    for index in indices:
        try:
            check()
        except TimeoutError:
            break
        datum = pending[index]
        motif = (tuple(datum["geometry"]), tuple(datum["labels"]))
        try:
            row = compile_one(motif, index, check)
        except TimeoutError:
            capped.append(index)
            break
        rows.append(row)
        if row["verdict"] == "UNCHECKED_EXCLUSION":
            break
    attempted = {row["index"] for row in rows} | set(capped)
    return dict(rows=rows, wall_timeouts=capped, untested=[i for i in indices if i not in attempted],
                conflict_caps=[row["index"] for row in rows if row["verdict"] == "CONFLICT_CAP"],
                unchecked_proof=any(row["verdict"] == "UNCHECKED_EXCLUSION" for row in rows),
                admitted=[row["index"] for row in rows if row.get("admitted")])


def motif_map(catalogue):
    assert catalogue["verified"] and catalogue["entries"]
    return {(tuple(row["motif"][0]), tuple(row["motif"][1])): row["certificate"]["proof_id"]
            for row in catalogue["entries"]}


def rate(result):
    return Fraction(result["hits"], result["eligible"]) if result["eligible"] else None


def panel(stage, check):
    catalogue = runtime.read("CATALOGUE")
    table = motif_map(catalogue)
    negatives = explicit_negatives(table, check)
    rows = []
    wins = Counter({language: 0 for language in LANGUAGES})
    eligible = True
    legal = not any(row["hit"] for row in negatives)
    for row, text, initial in packet_inputs(stage):
        arms = {}
        for arm, bodies, hidden, replay_receipt in pair_arms(row, text, initial, True, check):
            observed = observations(bodies)
            result = grade(observed, table)
            match_commitment = digest(result)
            if hidden is not None:
                truth = grade(observed, table, hidden)
                assert truth["hit_coordinates"] == result["hit_coordinates"]
                result = truth
            ratio = rate(result)
            result.update(rate=float(ratio) if ratio is not None else None,
                          cipher_sha256=digest(bodies), match_commitment=match_commitment, **replay_receipt)
            arms[arm] = result
        ratios = {arm: rate(result) for arm, result in arms.items()}
        pair_eligible = all(value is not None for value in ratios.values())
        joint_win = pair_eligible and ratios["W4"] > max(ratios["FREE"], ratios["SHUFFLE"])
        wins[row["language"]] += joint_win
        eligible = eligible and pair_eligible
        legal = legal and arms["W4"]["simultaneous_tie_hits"] == 0
        rows.append(dict(**row, arms=arms, strict_W4_win=joint_win, all_arms_eligible=pair_eligible))
    return dict(stage=stage, catalogue=runtime.pin(runtime.path("CATALOGUE")), rows=rows, strict_wins=wins,
                eligible=eligible, no_false_clause=legal, explicit_tied_W4_negatives=negatives,
                gate=eligible and legal and all(wins[language] >= WINS[stage] for language in LANGUAGES))


def public(check):
    from mt1626_packets import NAMES, check_frame

    assert all(runtime.read(stage)["gate"] for stage in ("PANEL_PILOT", "CONFIRMATION"))
    table = motif_map(runtime.read("CATALOGUE"))
    check()
    runtime.write("PUBLIC_ATTEMPT", runtime.stamp())
    messages = json.loads(PUBLIC.read_bytes())["messages"]
    bodies = [messages[name]["values"][1:] for name in NAMES]
    check_frame(bodies)
    result = grade(observations(bodies), table)
    ratio = rate(result)
    confirm = runtime.read("CONFIRMATION")
    controls = {language: {arm: max(rate(row["arms"][arm]) for row in confirm["rows"]
                                    if row["language"] == language)
                           for arm in ("FREE", "SHUFFLE")} for language in LANGUAGES}
    handoff = ratio is not None and result["hits"] > 0 and all(
        ratio > value for arms in controls.values() for value in arms.values())
    for hit in result["hit_coordinates"]:
        hit["body_names"] = [NAMES[i] for i in hit["bodies"]]
        hit["clause"] = [[hit["start"] + t for t in pair] for pair in endpoints(hit["motif"][0])]
    return dict(**result, rate=float(ratio) if ratio is not None else None,
                confirmation_control_maxima={lang: {arm: str(value) for arm, value in vals.items()}
                                             for lang, vals in controls.items()},
                handoff=handoff, public_reads=1, recovery_gate_credit=0)


def worker(stage, deadline):
    memory = runtime.set_limit()

    def check():
        runtime.worker_check(deadline)

    check()
    if stage != "TOY_SCOUT":
        check_freeze()
    if stage == "TOY_SCOUT":
        result = toy_scout(check)
    elif stage == "PRECHECK":
        result = dict(**precheck(check), explicit_negatives=explicit_negatives({}, check))
    elif stage == "DISCOVERY":
        result = discovery(check)
    elif stage.startswith("COMPILE_"):
        result = compiled(stage, check)
    elif stage in WINS:
        result = panel(stage, check)
    else:
        assert stage == "PUBLIC"
        result = public(check)
    runtime.write(stage, dict(**result, memory_limit=memory))


def close_catalogue(compilations, verified):
    entries = [row for stage in compilations for row in runtime.read(stage)["rows"] if row.get("admitted")]
    runtime.write("CATALOGUE", dict(**runtime.stamp(), entries=entries, verified=verified,
                                    freeze=runtime.pin(runtime.path("FREEZE")),
                                    compilations=[runtime.pin(runtime.path(stage)) for stage in compilations]))
    return entries


def finished(reason, stage):
    public_reads = int(runtime.path("PUBLIC_ATTEMPT").exists())
    runtime.write("STOP", dict(**runtime.stamp(), stage=stage, reason=reason, public_reads=public_reads,
                              readable_text=False, recovery_gate_credit=0,
                              practice_stages=[s for s in WINS if runtime.path(s).exists()],
                              handoff=runtime.read("PUBLIC")["handoff"] if runtime.path("PUBLIC").exists() else False))


def run():
    freeze()
    for stage in ("PRECHECK", "DISCOVERY", "COMPILE_PILOT"):
        timing = runtime.launch(stage, CAPS[stage])
        if timing["state"] != "PASS":
            finished("Guarded stage did not finish", stage)
            return
    pilot = runtime.read("COMPILE_PILOT")
    compilations = ["COMPILE_PILOT"]
    verified = not pilot["unchecked_proof"]
    if not pilot["admitted"] or not verified:
        close_catalogue(compilations, verified)
        finished("No checked catalogue entry in the compilation pilot" if verified else "Uncheckable proof",
                 "COMPILE_PILOT")
        return
    if pilot["untested"]:
        cap = CAPS["COMPILE_TOTAL"] - timing["child_awake_seconds"]
        state = runtime.launch("COMPILE_CONTINUATION", cap)["state"]
        if state != "PASS":
            close_catalogue(compilations, False)
            finished("Compilation continuation did not finish", "COMPILE_CONTINUATION")
            return
        compilations.append("COMPILE_CONTINUATION")
        verified = not runtime.read("COMPILE_CONTINUATION")["unchecked_proof"]
    close_catalogue(compilations, verified)
    if not verified:
        finished("Uncheckable proof", compilations[-1])
        return
    for stage in ("PANEL_PILOT", "CONFIRMATION", "PUBLIC"):
        timing = runtime.launch(stage, CAPS[stage])
        if timing["state"] != "PASS":
            finished("Guarded stage did not finish", stage)
            return
        if stage != "PUBLIC" and not runtime.read(stage)["gate"]:
            finished("Paired power gate failed", stage)
            return
    finished("Public lookup complete", "PUBLIC")


if __name__ == "__main__":
    if sys.argv[1:2] == ["worker"]:
        worker(sys.argv[2], float(sys.argv[3]))
    elif sys.argv[1:2] == ["toy-scout"]:
        runtime.launch("TOY_SCOUT", CAPS["TOY_SCOUT"])
    else:
        assert len(sys.argv) == 1
        run()
