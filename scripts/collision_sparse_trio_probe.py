"""Exact sparse-Q three-message necessary centers for period4 collision sums.

The original consecutive-code producer is unchanged. This standalone finite
test fixes Q={0,33,...,58}, uses forward bodies with markers removed, and allows
arbitrary common positional centers, independent initial message shifts, and
independently relaxed correction-prefix sums. No motif equality is assumed.
"""
from __future__ import annotations

from collections import Counter
from itertools import product
from pathlib import Path
import argparse
import base64
import hashlib
import json
import random
import struct

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
TRIO = NAMES[:3]
MODULUS = 83
FROZEN_Q = (0, *range(33, 59))
SURVIVOR = 255


def prefix_records(cipher, modulus):
    integral = odd = even = 0
    result = []
    for i, c in enumerate(cipher):
        sign = 1 if i % 2 == 0 else -1
        integral = (integral + sign*c) % modulus
        if i and c == (cipher[i-1] + 1) % modulus:
            if sign == -1:
                odd += 1
            else:
                even += 1
        result.append({"integral": integral, "sign": sign,
                       "e_min": -even, "e_max": odd})
    return result


def ordinary_centers(rows, scale, codes, modulus, length):
    return {name: [{(scale*(row["integral"] + e) - row["sign"]*p) % modulus
                    for e in range(row["e_min"], row["e_max"] + 1) for p in codes}
                   for row in rows[name][:length]] for name in TRIO}


def phase_failures(centers, modulus):
    """Every ordered pair of message shifts; first contradiction or255.

    Shift of east1 is zero as a common additive gauge. Grid order is
    west1_shift*modulus+east2_shift. No timeout, heuristic, or key fitting.
    """
    full = (1 << modulus)-1
    masks = {name: [sum(1 << x for x in values) for values in centers[name]]
             for name in TRIO}
    length = len(masks[TRIO[0]])
    assert length < SURVIVOR
    assert all(len(masks[n]) == length for n in TRIO)

    def rotate(mask, shift):
        shift %= modulus
        return ((mask << shift) | (mask >> (modulus-shift))) & full

    west = [[rotate(mask, -shift) for mask in masks[TRIO[1]]]
            for shift in range(modulus)]
    east = [[rotate(mask, -shift) for mask in masks[TRIO[2]]]
            for shift in range(modulus)]
    failures = bytearray()
    for b1 in range(modulus):
        for b2 in range(modulus):
            bad = next((i for i in range(length)
                        if not masks[TRIO[0]][i] & west[b1][i] & east[b2][i]), SURVIVOR)
            failures.append(bad)
    return bytes(failures)


def pack_runs(values):
    """Portable deterministic u16 little-endian run length plus u8 value."""
    out = bytearray()
    start = 0
    while start < len(values):
        stop = start + 1
        while stop < len(values) and values[stop] == values[start] and stop-start < 65535:
            stop += 1
        out.extend(struct.pack("<HB", stop-start, values[start]))
        start = stop
    return base64.b64encode(out).decode("ascii")


def unpack_runs(encoded):
    raw = base64.b64decode(encoded, validate=True)
    assert len(raw) % 3 == 0
    out = bytearray()
    for length, value in struct.iter_unpack("<HB", raw):
        assert length > 0
        out.extend([value]*length)
    return bytes(out)


def direct_first_failures(centers, modulus):
    """Independent ordinary-set all-phase reference for tiny instances."""
    out = bytearray()
    for b1, b2 in product(range(modulus), repeat=2):
        bad = SURVIVOR
        for i in range(len(centers[TRIO[0]])):
            common = centers[TRIO[0]][i] & {(x-b1) % modulus for x in centers[TRIO[1]][i]}
            common &= {(x-b2) % modulus for x in centers[TRIO[2]][i]}
            if not common:
                bad = i
                break
        out.append(bad)
    return bytes(out)


def verify_unsat_trial(trial, rows, codes, modulus, length):
    """Read the saved covering proof, not a solver's returned truth status.

    For each of the modulus**2 candidates, reconstruct its listed contradictory
    position with ordinary modular sets. Earlier positions need not be checked
    to establish rejection; every candidate has its own exact empty triple.
    """
    failures = unpack_runs(trial["phase_first_rejection_runs_base64"])
    assert len(failures) == modulus**2 and SURVIVOR not in failures
    assert max(failures) < length
    assert hashlib.sha256(failures).hexdigest() == trial["phase_first_rejection_sha256"]
    assert dict(sorted(Counter(failures).items())) == {
        int(i): count for i, count in trial["first_rejection_histogram"].items()}
    assert pack_runs(failures) == trial["phase_first_rejection_runs_base64"]
    centers = ordinary_centers(rows, trial["inverse_scale"], codes, modulus, length)
    cache = {name: {} for name in TRIO[1:]}

    def shifted(name, i, shift):
        key = (i, shift)
        if key not in cache[name]:
            cache[name][key] = {(v-shift) % modulus for v in centers[name][i]}
        return cache[name][key]

    for phase, i in enumerate(failures):
        b1, b2 = divmod(phase, modulus)
        assert not (centers[TRIO[0]][i] & shifted(TRIO[1], i, b1)
                    & shifted(TRIO[2], i, b2))
    assert trial["phase_candidates_covered"] == len(failures)
    assert trial["shared_prefix_length_sufficient"] == max(failures)+1
    return len(failures)


def literal_encode(plain, a, key4, initial_plain, initial_cipher, modulus):
    """Direct source rule: emit raw+1 only when raw equals previous cipher."""
    previous_plain, previous_cipher = initial_plain, initial_cipher
    cipher, epsilon = [], []
    for i, p in enumerate(plain):
        raw = (a*(p+previous_plain) + key4[i % 4]) % modulus
        correction = int(raw == previous_cipher)
        c = (raw+correction) % modulus
        assert c != previous_cipher
        cipher.append(c)
        epsilon.append(correction)
        previous_plain, previous_cipher = p, c
    return cipher, epsilon


def controls(lengths):
    rng = random.Random(831020)
    records = []
    for a in (1, 2, 12, 82):
        key4 = [17, 3, 42, 69]
        s = pow(a, -1, MODULUS)
        rows, shifts = {}, {}
        corrections = first_corrections = events = 0
        for index, name in enumerate(NAMES):
            plain = [rng.choice(FROZEN_Q) for _ in range(lengths[name])]
            initial_plain = (19+9*index) % MODULUS
            initial_cipher = ((a*(plain[0]+initial_plain)+key4[0]) % MODULUS
                              if index % 3 == 0 else (7+11*index) % MODULUS)
            cipher, epsilon = literal_encode(plain, a, key4, initial_plain, initial_cipher, MODULUS)
            row = prefix_records(cipher, MODULUS)
            shift = (initial_plain+s*epsilon[0]) % MODULUS
            rows[name], shifts[name] = row, shift
            e = F = 0
            for i, item in enumerate(row):
                if i:
                    e -= item["sign"]*epsilon[i]
                    assert not epsilon[i] or cipher[i] == (cipher[i-1]+1) % MODULUS
                F = (F+s*item["sign"]*key4[i % 4]) % MODULUS
                assert item["e_min"] <= e <= item["e_max"]
                actual = (s*(item["integral"]+e) - item["sign"]*plain[i]) % MODULUS
                assert actual == (shift+F) % MODULUS
                allowed = {(s*(item["integral"]+t)-item["sign"]*p) % MODULUS
                           for t in range(item["e_min"], item["e_max"]+1) for p in FROZEN_Q}
                assert actual in allowed
                events += 1
            corrections += sum(epsilon)
            first_corrections += epsilon[0]
        shared = min(lengths[n] for n in TRIO)
        centers = ordinary_centers(rows, s, FROZEN_Q, MODULUS, shared)
        failures = phase_failures(centers, MODULUS)
        b1 = (shifts[TRIO[1]]-shifts[TRIO[0]]) % MODULUS
        b2 = (shifts[TRIO[2]]-shifts[TRIO[0]]) % MODULUS
        assert failures[b1*MODULUS+b2] == SURVIVOR
        assert all(centers[TRIO[0]][i] & {(v-b1) % MODULUS for v in centers[TRIO[1]][i]}
                   & {(v-b2) % MODULUS for v in centers[TRIO[2]][i]} for i in range(shared))
        records.append({"plaintext_scale": a, "inverse_scale": s,
                        "source_notebook_scale": a == 1,
                        "other_scales_are_existing_diagnostic_controls": a != 1,
                        "period4_key": key4, "literal_nine_message_outputs_checked": events,
                        "actual_collision_count": corrections,
                        "first_correction_count": first_corrections,
                        "known_true_nine_stream_prefix_centers_supported": True,
                        "true_gauged_trio_message_shifts": [0, b1, b2],
                        "true_trio_phase_is_retained_by_complete_grid": True,
                        "retained_trio_phase_count": failures.count(SURVIVOR)})

    tiny_rng = random.Random(831023)
    tiny = []
    for modulus, codes in ((3, (0, 2)), (5, (0, 2)), (7, (0, 3, 5))):
        for fixture in range(12):
            cipher = {name: [tiny_rng.randrange(modulus) for _ in range(7)] for name in TRIO}
            rows = {name: prefix_records(seq, modulus) for name, seq in cipher.items()}
            for scale in range(1, modulus):
                centers = ordinary_centers(rows, scale, codes, modulus, 7)
                packed = phase_failures(centers, modulus)
                assert packed == direct_first_failures(centers, modulus)
                assert unpack_runs(pack_runs(packed)) == packed
                tiny.append({"modulus": modulus, "fixture": fixture, "inverse_scale": scale,
                             "complete_phase_candidates": modulus**2,
                             "surviving_phase_candidates": packed.count(SURVIVOR)})
    # A deliberately inconsistent two-row center system exercises a complete
    # negative result even if random small correction intervals are generous.
    negative = {TRIO[0]: [{0}, {0}], TRIO[1]: [{0}, {1}], TRIO[2]: [{0}, {0}]}
    failures = phase_failures(negative, 5)
    assert failures == direct_first_failures(negative, 5) and SURVIVOR not in failures
    return {"seed": 831020, "frozen_prior_declared_before_generation": list(FROZEN_Q),
            "literal_actual_period4_collision_positives": records,
            "tiny_complete_grid_seed": 831023, "tiny_complete_grid_cases": tiny,
            "tiny_every_phase_first_rejection_matches_ordinary_sets": True,
            "explicit_inconsistent_center_control_phase_candidates": 25,
            "explicit_inconsistent_center_control_exhaustively_rejected": True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT/"results"/"collision_sparse_trio_probe.json")
    args = parser.parse_args()
    source_path = ROOT/"data"/"derived"/"messages.json"
    source = source_path.read_bytes()
    data = json.loads(source)["messages"]
    cipher = {name: data[name]["values"][1:] for name in NAMES}
    lengths = {name: len(seq) for name, seq in cipher.items()}
    rows = {name: prefix_records(seq, MODULUS) for name, seq in cipher.items()}
    length = min(lengths[name] for name in TRIO)
    trials, verified = [], 0
    for scale in range(1, MODULUS):
        centers = ordinary_centers(rows, scale, FROZEN_Q, MODULUS, length)
        failures = phase_failures(centers, MODULUS)
        assert SURVIVOR not in failures, "Necessary pass: do not publish a family exclusion"
        trial = {"inverse_scale": scale, "status": "exhaustive_unsat",
                 "phase_candidates_covered": len(failures),
                 "shared_prefix_length_sufficient": max(failures)+1,
                 "first_rejection_histogram": {str(i): count for i, count in sorted(Counter(failures).items())},
                 "phase_first_rejection_sha256": hashlib.sha256(failures).hexdigest(),
                 "phase_first_rejection_runs_base64": pack_runs(failures)}
        verified += verify_unsat_trial(trial, rows, FROZEN_Q, MODULUS, length)
        trials.append(trial)
    q_differences = {(b-a) % MODULUS for a in FROZEN_Q for b in FROZEN_Q}
    assert q_differences == set(range(MODULUS))
    result = {"status": "UNSAT fixed sparse-ASCII necessary three-message relaxation; no Eye decoder",
              "corpus_relative_path": source_path.relative_to(ROOT).as_posix(),
              "corpus_sha256": hashlib.sha256(source).hexdigest(),
              "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "modulus": MODULUS, "frozen_plaintext_rank_codes": list(FROZEN_Q),
              "tested_numeric_rule": "raw=a*(p_i+p_prev)+k[i%4]mod83; c=raw+[raw==previouscipher]mod83",
              "source_scope": "GarethLowe H6 notebook scale1 operation; all82 nonzero scales included as relaxation",
              "source_url": "https://github.com/GarethLowe/Noita-Eyes/blob/claude/bootstrap-files-extract-myxfgl/NOTEBOOK.md",
              "marker_policy": "first visible marker separate; original forward numeric bodies",
              "all_body_lengths": lengths, "all_body_output_count": sum(lengths.values()),
              "trio": list(TRIO), "shared_position_count": length,
              "gauge": "b_east1=0; all83^2 ordered west1/east2 shifts enumerated",
              "relaxations": ["Arbitrary common center at every position contains period4 alternating key integral.",
                              "Independent unrestricted initial message shifts absorb first correction.",
                              "Every prefix independently chooses e in[-even,+odd]; correction consistency relaxed."],
              "motif_equalities_assumed": False,
              "ordinary_Q_minus_Q_cardinality": len(q_differences),
              "binary_difference_relaxation_has_no_restriction": True,
              "coverage_format": "Base64 u16little run length/u8 first-empty-position; grid west_shift*83+east_shift",
              "coverage_verified_with_independent_ordinary_sets": verified,
              "all_scale_phase_candidates": (MODULUS-1)*MODULUS**2,
              "trials": trials, "controls": controls(lengths),
              "limitations": ["Excludes only the exact frozen numeric rank set for this operation/traversal.",
                              "Does not identify original generator, plaintext units, language, key, or Eye author intent.",
                              "Other fixed/hidden codebooks, noncharacter units and different collision rules remain outside."]}
    assert verified == result["all_scale_phase_candidates"] == 564898
    args.output.write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": "exhaustive_unsat", "scales": len(trials),
                      "phase_certificates_verified": verified,
                      "maximum_prefix_sufficient": max(t["shared_prefix_length_sufficient"] for t in trials),
                      "literal_positive_outputs": sum(r["literal_nine_message_outputs_checked"] for r in result["controls"]["literal_actual_period4_collision_positives"]),
                      "output": str(args.output)}))


if __name__ == "__main__":
    main()
