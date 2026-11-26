"""Freeze, calibrate, and open the Noita frame screen once."""

from collections import Counter
from fractions import Fraction
from itertools import permutations
import json
from math import factorial
from platform import python_version
from shutil import disk_usage
import sys

import numpy as np

from fi1860_practice import (CONTROLS, FAMILIES, LAWS, LEADER_LENGTH, PHASE_SUPPORT, PLANTS,
                             SHARED_LENGTH, key, known_replay, packet, seed)
from fi1860_score import ECHO_FROM, ECHO_TO, N, R1_NAMES, R2_NAMES, SCALES, score_family
from fi1860_setup import (AWAKE_LIMIT, NAMES, OUT, ROOT, WORK, checkpoint, cpu, digest,
                           geometry, git, pin, receipt, save, tick, utc)
from fi1860_sources import Passages

MODULES = ("fi1860_setup", "fi1860_sources", "fi1860_score", "fi1860_practice", "fi1860_run",
           "cf1856_setup", "cf1859_sources", "en1840_measure", "vd1852_stat", "el1774_model",
           "nj1775_model", "fm1577_common", "tq1283_common", "wd1259_model", "cr1413_common",
           "rr1769_measure")


def freeze():
    began = cpu()
    checkpoint("stage1_freeze_start")
    g = receipt("stage0")
    assert g["surviving_families"] == list(FAMILIES)
    materials = [OUT / f"fi1860_{name}.json" for name in
                 ("start", "stage0", "sources", "source_audit", "source_audit_preflight")]
    save("protocol", dict(
        scope="Structural association on historically exposed public Eye geometry. "
              "No fitted Eye key, decipherment, or recovery-gate credit.",
        known_inputs="Nine frames, two public glyph tables, the stripped-body opening tree, "
                     "and the 18 step 1854 windows. Stage 0 reconstructs geometry only. "
                     "The unexamined prediction is the maximum frame assignment score in each surviving family.",
        code=[pin(f"scripts/{name}.py") for name in MODULES],
        pins=[pin(p) for p in materials], eye_input_pins=g["pins"],
        clock=dict(hard_awake_seconds=AWAKE_LIMIT, workers=1,
                   python=python_version(), numpy=np.__version__, disk_floor_gib=6),
        families={
            "R1": dict(relations=R1_NAMES,
                       statistic="Maximum absolute Pearson (Mantel-type) correlation over the "
                                 "36 unordered pairs. X is number of equal base-5 digits, negative "
                                 "shortest cyclic distance mod 83, or negative absolute rank distance. "
                                 "Y is body prefix length in glyphs. Exact rational squared comparison, "
                                 "with signed correlation reported. Zero variance scores zero.",
                       premise="Raw printed glyph coordinates or numeric ordering carry meaning. "
                               "Count of matching digits is unchanged by common digit-position "
                               "permutation or common direction bijection within a position."),
            "R2": dict(relations=R2_NAMES, scales=SCALES,
                       statistic="Target minus source opening-independent window offset, t-s. For each "
                                 "frame feature g(i,j) and each scale a in the listed set, take the "
                                 "largest count of equal residues (t-s-a*g(i,j)) mod 83. This reselects "
                                 "common additive shift b over 0..82 for every scale and assignment. "
                                 "Features are raw target-minus-source, base-5 packed coordinatewise "
                                 "target-minus-source mod 5 with weights 25,5,1, each ordinary "
                                 "signed digit difference, and target-minus-source zero-based rank. "
                                 "Count all 18 archived window occurrences, including parallel ones.",
                       premise="The frame is a raw external numeric indicator for these interpretations. "
                               "Packed modular digits are directional pair arithmetic and need not "
                               "define a single scalar offset for each message."),
            "R3": dict(relations=["fixed body echo", "first recurrence"], positions=[ECHO_FROM, ECHO_TO],
                       statistic="Maximum of two equality-only counts. For body positions k=3..30 "
                                 "(one-based, after dropping the frame), count messages with their "
                                 "assigned frame there. Also count messages whose first occurrence "
                                 "of the assigned frame is at the same position k>=3 anywhere in "
                                 "the body, ignoring absent frames. A prior echo at 1 or 2 "
                                 "disqualifies first recurrence at any later k. The previously "
                                 "checked first/second and branch-dependent post-fork position rules are excluded.",
                       premise="Equality of glyph identities, invariant under common arbitrary "
                               "glyph relabeling and meaningful for either frame interpretation."),
        },
        null=dict(assignments=factorial(9), rule="Exactly enumerate every assignment of the nine "
                  "distinct frames to the fixed bodies, tree and directed windows. Recompute the "
                  "family maximum. Inclusive tail count over 9!, including identity. R3 also "
                  "reports the inclusive tail over all 133,496 derangements as a diagnostic.",
                  decision="Flag iff 10000*inclusive_hits <= 167*9!, a .0167 tail with all "
                           "three slots charged. Only the full permutation tail adjudicates."),
        practice=dict(plants=PLANTS, unplanted=CONTROLS,
                      pass_rule="At least 8 of 10 plants and at most 1 of 20 controls flagged per family.",
                      seed="Unsigned big-endian first eight bytes of SHA-256 of fi1860/v1/{label}. "
                           "Per-family, arm and ordinal packets plus separately keyed subdraws.",
                      schedule="Generate R1 then R2 then R3, each plant then control, increasing ordinal. "
                               "Alternate English/Finnish, and L1249/W4 every two ordinals. "
                               "Use ascending Gutenberg IDs per language, alternating every four ordinals.",
                      source="Use four 1859 public editions and the pinned disjoint, unused text intervals. "
                             "Select nine nonoverlapping 160-character passages per packet, cut to "
                             "Eye body lengths, and impose the exact five-level opening split on plaintext. "
                             "R2 draws one more distinct strip for a shared passage. Retain normalized "
                             "Finnish letters ÅÄÖ with the larger reader inventory in both languages.",
                      deck="83 cards and 30 non-adjacent distinct reader sites. Use archived "
                           "L1249 and W4 proposal laws with universal no-double conditioning, "
                           "identity move for SPACE and emit/advance+1/move. "
                           "Use an independently seeded continuation of the same proposal law "
                           "for the three extra reader rows. Independently push-decrypt, pull-re-encrypt "
                           "and explicitly replay with physical deck rotation for every practice message.",
                      R1="Assign sorted random distinct raw labels in depth-first leaf order, "
                         "randomizing sibling order at each split. Controls use arbitrary distinct "
                         "labels. Fixed raw trigrams are the canonical base-5 packing.",
                      R2=dict(preamble_length=LEADER_LENGTH, shared_excerpt_length=SHARED_LENGTH,
                              frame_band_width=PHASE_SUPPORT,
                              design="Preserve the exact opening tree with a shared reset through "
                                     "body position 25. Independently draw a base deck for a second "
                                     "phase, starting message i at rotation max(p)-p_i, where p_i "
                                     "is the frame in a plant or an independent distinct draw from "
                                     "the same band in a control. Put p_i-min(p) identity SPACE "
                                     "moves before a single shared genuine prose excerpt so its state "
                                     "aligns physically. Certify the 18 copied windows, at their "
                                     "archived directed endpoints and widths and fixed excerpt offsets "
                                     "id mod 9. All planted offsets are coherent; the real window set "
                                     "contains competing offsets between some of the same pairs. "
                                     "Sensitivity to weaker plant laws is unmeasured."),
                      R3="Choose one fixed position 25..30 within each plant. At that position, "
                         "put a plaintext indicator letter in each message and use its enciphered "
                         "glyph as that message's external frame, with distinct frame glyphs. "
                         "Take the first legal reader from a seeded fresh order for each message. "
                         "Controls retain the ordinary passage and independent raw frame."),
        release="After verifying the freeze revision is reachable from origin/main, first run "
                "maximum-score toys and exact small permutation oracles. Generate and seal all "
                "90 synthetic packets. Score only the designated family per packet. An Eye score "
                "is allowed once for the families whose own pilot passes. For any full-data flag, "
                "recompute the same maximum and exact tail after dropping each message and all "
                "incident pairs/windows, and publish the winning relations and proposed values. "
                "Leave-one-out is a descriptive stability check.",
    ))
    checkpoint("stage1_freeze_complete", cpu_seconds=round(cpu() - began, 4),
               protocol=pin(OUT / "fi1860_protocol.json"))


def verify_freeze(revision, published=False):
    protocol_path = (OUT / "fi1860_protocol.json").relative_to(ROOT)
    frozen = git("show", f"{revision}:{protocol_path}")
    protocol = receipt("protocol")
    assert frozen == (ROOT / protocol_path).read_bytes()
    assert all(pin(row["path"]) == row for row in (*protocol["code"], *protocol["pins"]))
    assert protocol["eye_input_pins"] == receipt("stage0")["pins"]
    assert (protocol["clock"]["python"], protocol["clock"]["numpy"]) == (python_version(), np.__version__)
    if published:
        git("merge-base", "--is-ancestor", revision, "origin/main")
    return protocol


def publication(revision):
    began = cpu()
    tick()
    git("fetch", "origin", "main")
    verify_freeze(revision, published=True)
    save("publication", dict(freeze_commit=revision,
                             remote_tip=git("rev-parse", "origin/main").decode().strip(),
                             protocol=pin(OUT / "fi1860_protocol.json"), utc=utc()))
    checkpoint("stage1_push_verified", freeze_commit=revision, cpu_seconds=round(cpu() - began, 4))


def scalar(family, frames, pairs, windows, bodies):
    """Simple reference using scalar comparisons and exact rational arithmetic."""
    quinary = [(f // 25, f // 5 % 5, f % 5) for f in frames]
    ranks = [sorted(frames).index(f) for f in frames]
    if family == "R1":
        y = [d for _, _, d in pairs]
        x = [[], [], []]
        for i, j, _ in pairs:
            d = (frames[i] - frames[j]) % N
            x[0].append(sum(a == b for a, b in zip(quinary[i], quinary[j], strict=True)))
            x[1].append(min(d, N - d))
            x[2].append(abs(ranks[i] - ranks[j]))
        scores = []
        n = len(y)
        for relation in x:
            d1 = n * sum(t*t for t in relation) - sum(relation)**2
            d2 = n * sum(t*t for t in y) - sum(y)**2
            cov = n * sum(a*b for a, b in zip(relation, y, strict=True)) - sum(relation) * sum(y)
            scores.append(Fraction(cov**2, d1*d2) if d1 and d2 else 0)
        return max(scores)
    if family == "R2":
        scores = []
        for w in windows:
            i, j = w["i"], w["j"]
            signed = [b - a for a, b in zip(quinary[i], quinary[j], strict=True)]
            packed = int("".join(str(d % 5) for d in signed), 5)
            f = [frames[j] - frames[i], packed, *signed, ranks[j] - ranks[i]]
            scores.append((w["delta"], f))
        return max(Counter((delta - scale * f[k]) % N for delta, f in scores).most_common(1)[0][1]
                   for k in range(6) for scale in (1, -1, 2, -2))
    first = Counter()
    for body, f in zip(bodies, frames, strict=True):
        if f in body and body.index(f) >= 2:
            first[body.index(f) + 1] += 1
    fixed = [sum(len(body) > k and body[k] == f for body, f in zip(bodies, frames, strict=True))
             for k in range(2, 30)]
    return max([*first.values(), *fixed])


def check_toy(family, frames, pairs=(), windows=(), bodies=(), *, ceiling=None):
    expected = scalar(family, frames, pairs, windows, bodies)
    for_check = [scalar(family, f, pairs, windows, bodies) for f in permutations(frames)]
    found = score_family(family, frames, pairs, windows, bodies)
    assert Fraction(found["score_squared"]) == expected if family == "R1" else found["raw_score"] == expected
    assert found["tail"]["at_least"] == sum(s >= expected for s in for_check)
    if ceiling is not None:
        assert expected == ceiling
    if family == "R3":
        crossed = [s for f, s in zip(permutations(frames), for_check, strict=True)
                   if all(x != y for x, y in zip(f, frames, strict=True))]
        assert found["cross_message_swap"]["assignments"] == len(crossed)
        assert found["cross_message_swap"]["at_least"] == sum(s >= expected for s in crossed)
    return found


def validate():
    from fm1577_common import encrypt

    began = cpu()
    checkpoint("stage2_correctness_start")
    frames = [0, 1, 37, 38]
    pairs = [[0, 1, 5], [0, 2, 1], [0, 3, 1], [1, 2, 1], [1, 3, 1], [2, 3, 5]]
    toy1 = check_toy("R1", frames, pairs, ceiling=1)
    assert toy1["best"] == [dict(relation=R1_NAMES[0], signed_r=1.0)]
    check_toy("R1", frames, [[i, j, 1] for i, j, _ in pairs], ceiling=0)

    toy2 = []
    for k, name in enumerate(R2_NAMES):
        windows = []
        for w, (a, b, _) in enumerate(pairs):
            fa, fb = frames[a], frames[b]
            diff = [fb // 25 - fa // 25, fb // 5 % 5 - fa // 5 % 5, fb % 5 - fa % 5]
            packed = (diff[0] % 5)*25 + (diff[1] % 5)*5 + (diff[2] % 5)
            val = [fb-fa, packed, *diff, b-a][k]
            windows.append(dict(id=w, i=a, j=b, delta=(17 - 2*val) % N))
        tested = check_toy("R2", frames, windows=windows, ceiling=len(windows))
        assert dict(relation=name, scale=-2, shift=17, matched_windows=list(range(6))) in tested["best"]
        toy2.append(dict(feature=name, score=tested["raw_score"], tail=tested["tail"]))
        # Conflicting parallel edge: maximum cannot be 7 and the exact tail
        # must retain both occurrences as distinct windows.
        mixed = [*windows, dict(windows[0], id=6, delta=(windows[0]["delta"] + 1) % N)]
        check_toy("R2", frames, windows=mixed, ceiling=len(windows))

    early = [[82, 81, f, 82] for f in frames]
    late = [[82] * 30 + [f] for f in frames]
    toy3 = [check_toy("R3", frames, bodies=bodies, ceiling=len(frames)) for bodies in (early, late)]
    assert any(r["relation"] == "fixed body echo" for r in toy3[0]["best"])
    assert toy3[1]["best"][0]["relation"] == "first recurrence"
    check_toy("R3", frames, bodies=[[f, 81, 82, 80] for f in frames], ceiling=0)
    replay = {}
    text = [0, 26, 27, 28, 29, 0] * 8
    for law in LAWS:
        deck, rows, readers, _ = key(law, f"hand/{law}")
        known_replay(text, encrypt([text], deck, rows, readers)[0], deck, rows, readers)
        replay[law] = len(text)
    save("correctness", dict(four_frame_assignments=factorial(4), exact_oracle_cases=17,
                             hand_max_tree=toy1, hand_max_offset=toy2, hand_max_echo=toy3,
                             supplied_key_reencryption_glyphs=replay))
    checkpoint("stage2_correctness_complete", cpu_seconds=round(cpu() - began, 4))


def prepare_packets():
    began = cpu()
    checkpoint("stage2_packet_generation_start")
    g = receipt("stage0")["geometry"]
    source = Passages(seed)
    out = WORK / "fi1860_packets.jsonl"
    with out.open("x") as stream:
        for family in FAMILIES:
            for kind, count in (("plant", PLANTS), ("control", CONTROLS)):
                for ordinal in range(count):
                    row = packet(family, kind, ordinal, g, source)
                    stream.write(json.dumps(row, separators=(",", ":"), sort_keys=True) + "\n")
    record = pin(out)
    save("packets", dict(file=record, rows=90, known_key_messages=810, known_key_glyphs=92430,
                         generation="python -B scripts/fi1860_run.py pilot <published-freeze-commit>"))
    checkpoint("stage2_packets_sealed", cpu_seconds=round(cpu() - began, 4), packet=record)
    return out


def pilot(revision):
    began = cpu()
    checkpoint("stage2_start", freeze_commit=revision, free_bytes=disk_usage(ROOT).free)
    assert receipt("publication")["freeze_commit"] == revision
    verify_freeze(revision, published=True)
    checkpoint("stage2_freeze_replay_complete", cpu_seconds=round(cpu() - began, 4))
    validate()
    assert disk_usage(ROOT).free >= 6 * 2**30
    out = prepare_packets()
    records, counts, passed = [], {}, []
    packet_rows = [json.loads(row) for row in out.read_text().splitlines()]
    for family in FAMILIES:
        subset = [row for row in packet_rows if row["family"] == family]
        assert len(subset) == PLANTS + CONTROLS
        began = cpu()
        checkpoint("stage2_family_start", family=family)
        cell = Counter()
        for row in subset:
            s = score_family(family, row["frames"], row["opening_pairs"], row["windows"], row["bodies"])
            cell[row["kind"]] += s["flag"]
            records.append({**{k: v for k, v in row.items() if k not in ("bodies", "opening_pairs", "windows", "truth")},
                            "score": s})
        flags = {"plants": cell["plant"], "controls": cell["control"]}
        qualified = flags["plants"] >= 8 and flags["controls"] <= 1
        counts[family] = dict(**flags, passed=qualified)
        if qualified:
            passed.append(family)
        checkpoint("stage2_family_complete", family=family, **counts[family],
                   cpu_seconds=round(cpu() - began, 4))
    save("pilot", dict(freeze_commit=revision, counts=counts, passed=passed, records=records,
                       synthetic_packet_pin=pin(out), eye_scored=False))
    checkpoint("stage2_complete", passed=passed)


def omit_one(family, idx, frames, pairs, windows, bodies):
    shift = {old: new for new, old in enumerate(i for i in range(9) if i != idx)}
    r = score_family(family, [f for i, f in enumerate(frames) if i != idx],
                     [[shift[i], shift[j], d] for i, j, d in pairs if idx not in (i, j)],
                     [dict(w, i=shift[w["i"]], j=shift[w["j"]])
                      for w in windows if idx not in (w["i"], w["j"])],
                     [b for i, b in enumerate(bodies) if i != idx])
    if family == "R3":
        labels = [NAMES[i] for i in range(9) if i != idx]
        for rule in r["best"]:
            rule["matched_messages"] = [labels[i] for i in rule["matched_messages"]]
    return r


def proposals(family, score, frames, windows):
    ranks = {v: i for i, v in enumerate(sorted(frames))}
    base5 = [(v // 25, v // 5 % 5, v % 5) for v in frames]
    output = []
    for rule in score["best"]:
        if family == "R1":
            name = rule["relation"]
            values = {msg: (base5[i] if name == R1_NAMES[0] else
                            ranks[val] if name == R1_NAMES[2] else val)
                      for i, (msg, val) in enumerate(zip(NAMES, frames, strict=True))}
        elif family == "R2":
            name = rule["relation"]
            k = R2_NAMES.index(name)
            relevant = {i for w in windows if w["id"] in rule["matched_windows"] for i in (w["i"], w["j"])}
            values = {}
            for i in sorted(relevant):
                val = frames[i]
                f = (val, base5[i], *base5[i], ranks[val])[k]
                values[NAMES[i]] = f if k == 1 else (rule["scale"] * f) % N
            if k == 1:
                values = dict(per_message_digits=values, scale=rule["scale"], edge_shift=rule["shift"])
        else:
            values = {msg: rule["body_position"] for msg in rule["matched_messages"]}
        output.append(dict(rule=rule, proposed_values=values))
    return output


def eye(revision):
    began = cpu()
    checkpoint("stage3_gate_start", freeze_commit=revision, free_bytes=disk_usage(ROOT).free)
    verify_freeze(revision, published=True)
    p = receipt("pilot")
    assert p["freeze_commit"] == receipt("publication")["freeze_commit"] == revision
    passed = [fam for fam in FAMILIES if p["counts"][fam]["plants"] >= 8 and p["counts"][fam]["controls"] <= 1]
    assert p["passed"] == passed
    assert not (OUT / "fi1860_stage3.json").exists()
    if not passed:
        save("stage3", dict(eye_scores=0, scores={}, status="CLOSED_BY_POWER_GATE"))
        checkpoint("stage3_complete", scored=[], cpu_seconds=round(cpu() - began, 4))
        return
    assert disk_usage(ROOT).free >= 6 * 2**30
    with (WORK / "fi1860_eye_started").open("x") as marker:
        marker.write(revision + "\n")
    g, bodies = geometry()
    frames, pairs, windows = [g[k] for k in ("frames", "opening_pairs", "windows")]
    scores, handoff = {}, {}
    for family in passed:
        s = score_family(family, frames, pairs, windows, bodies)
        if family == "R3":
            for rule in s["best"]:
                rule["matched_messages"] = [NAMES[i] for i in rule["matched_messages"]]
        scores[family] = s
        if s["flag"]:
            handoff[family] = dict(proposals=proposals(family, s, frames, windows),
                                   leave_one_message_out={
                                       name: omit_one(family, idx, frames, pairs, windows, bodies)
                                       for idx, name in enumerate(NAMES)})
    save("stage3", dict(eye_scores=len(scores), scores=scores, flagged=list(handoff),
                        status="FLAG" if handoff else "NO_FLAG", handoff=handoff,
                        inputs=pin(OUT / "fi1860_stage0.json"),
                        freeze_commit=revision, pilot=pin(OUT / "fi1860_pilot.json"), readable_text=False))
    checkpoint("stage3_complete", scored=passed, flagged=list(handoff), cpu_seconds=round(cpu() - began, 4))


def closeout():
    checkpoint("closeout_start")
    with (OUT / "fi1860_clock.jsonl").open() as stream:
        events = [json.loads(line) for line in stream]
    generated = sorted(p for p in WORK.glob("fi1860_*") if p.is_file())
    save("closeout", dict(utc=utc(), measured_awake_seconds=round(tick(), 3),
                          instrumented_cpu_seconds=round(sum(row.get("cpu_seconds", 0) for row in events), 4),
                          cpu_scope="Instrumented stages, including source audits and their Git child, "
                                    "plus freeze verification, numerical work and Eye score. "
                                    "Interactive authoring and commit/push commands are excluded.",
                          generated_files=[pin(p) for p in generated],
                          generated_bytes=sum(p.stat().st_size for p in generated),
                          over_1_gib_removed=[],
                          retained_reason="Regenerate and audit exact public-source and synthetic packet "
                                          "receipts. No task scratch exceeded 1 GiB.",
                          stage3=pin(OUT / "fi1860_stage3.json")))
    checkpoint("closeout_complete", generated_bytes=sum(p.stat().st_size for p in generated))


if __name__ == "__main__":
    command = sys.argv[1]
    {"freeze": freeze, "published": publication, "pilot": pilot, "eye": eye,
     "closeout": closeout}[command](*sys.argv[2:])
