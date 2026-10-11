"""Four unchanged small-key F83 models with newly sourced Kalevala cribs.
Prepare controls/source pins before run. No historical module import/execution.
"""
import argparse
import gzip
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

N = 83
SCRIPT = "scripts/tier1_kalevala_crib_periodic.py"
OUT = "results/tier1_kalevala_crib_periodic_20261011"
REG = "results/plaintext_alphabets_20261011/ALPHABETS.json"
PACKET = "results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json"
SOC = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
OLD_PERIODIC = "results/tier1_sourced_crib_periodic_20261011/RESULT.json"
OLD_HUTTON = "results/tier1_sourced_crib_hutton_periodic_20261011/RESULT.json"
OLD_GEN = "results/tier1_crib_known_plaintext_20261011/RESULT.json"
CANONICAL = "data/derived/messages.json"
REG_SHA = "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0"
PACKET_SHA = "2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34"
EYE_SHA = "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"
MODELS = ["vigenere", "plaintext_autokey", "hutton1", "hutton2"]
ALIASES = {"east1": "E1", "west1": "W1", "east2": "E2", "west2": "W2",
           "east3": "E3", "west3": "W3", "east4": "E4", "west4": "W4", "east5": "E5"}
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]
GROUPS = {"G24": (["E1", "W1", "E2"], 24), "G20": (["E4", "W4", "E5"], 20)}
FRAME = "c0_metadata_c1_event0_header15_body_clock15_commonkey_reset"
SOURCES = ["AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "data/research-map.json",
           "notes/CRIB_ATTACK_PLAN.md", "notes/DECRYPTION_ASSUMPTIONS.md",
           "notes/PLAINTEXT_ALPHABETS.md", "notes/SOURCED_OPENING_CRIBS.md", REG, PACKET,
           "results/kalevala_opening_cribs_20261011/SOURCE_INSTANCES.json",
           "results/kalevala_opening_cribs_20261011/INPUTS.json",
           "results/kalevala_opening_cribs_20261011/RESULT.json", SOC,
           "results/sourced_opening_cribs_20261011/SOURCE_INSTANCES.json",
           "results/sourced_opening_cribs_20261011/INPUTS.json",
           "results/sourced_opening_cribs_20261011/RESULT.json", OLD_PERIODIC, OLD_HUTTON, OLD_GEN,
           "scripts/tier1_sourced_crib_periodic.py", "scripts/tier1_sourced_crib_hutton_periodic.py"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pin(b, relative):
    record = {"path": relative, "bytes": len(b), "sha256": sha(b)}
    if not relative.endswith(".gz"):
        record["canonical_LF_sha256"] = sha(b.replace(b"\r\n", b"\n"))
    else:
        record["format"] = "gzip binary; raw hash authoritative"
    return record


def load(path):
    return json.loads(path.read_bytes())


def save(path, value, compact=False):
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=None if compact else 2,
                                separators=(",", ":") if compact else None) + "\n").encode("utf-8"))


def primitive(key):
    for length in range(1, len(key) + 1):
        if len(key) % length == 0 and key == key[:length] * (len(key) // length):
            return key[:length]
    raise AssertionError("complete nonempty key needed")


def transform(model, values, key, inverse=False, state=None):
    assert model in MODELS and key and all(type(k) is int and 0 <= k < N for k in key)
    assert all(type(v) is int and 0 <= v < N for v in values)
    current = {"clock": 0, "book": list(range(N)), "history": []} if state is None else {
        "clock": state["clock"], "book": state["book"][:], "history": state["history"][:]}
    output = []
    for value in values:
        t = current["clock"]
        if model.startswith("hutton"):
            book = current["book"]
            shift = (1 + key[t % len(key)]) % N if model == "hutton1" else (
                2 + key[t % len(key)] + book[0]) % N
            if inverse:
                y = book.index(value)
                x = (y - shift) % N
                decoded = book[x]
            else:
                x = book.index(value)
                y = (x + shift) % N
                decoded = book[y]
            book[x], book[y] = book[y], book[x]
        else:
            mask = key[t % len(key)] if model == "vigenere" else (
                key[t] if t < len(key) else current["history"][t - len(key)])
            decoded = (value - mask if inverse else value + mask) % N
            if model == "plaintext_autokey":
                current["history"].append(decoded if inverse else value)
        output.append(decoded)
        current["clock"] += 1
    return output, current


def known_trajectory(plain, cipher):
    book, events = list(range(N)), []
    for t, (p, c) in enumerate(zip(plain, cipher)):
        x, y = book.index(p), book.index(c)
        events.append({"t": t, "x": x, "y": y, "top_before": book[0]})
        book[x], book[y] = book[y], book[x]
    return events, book


def recover(model, plain, cipher, length, trajectory=None):
    assert len(plain) == len(cipher) and 1 <= length <= 10
    if model.startswith("hutton"):
        events, last_book = known_trajectory(plain, cipher) if trajectory is None else trajectory
        residuals = [(e["y"] - e["x"] - (1 if model == "hutton1" else 2 + e["top_before"])) % N
                     for e in events]
    else:
        residuals = [(c - p) % N for p, c in zip(plain, cipher)]
    if len(plain) < length:
        return {"status": "UNIDENTIFIED", "key": None, "known_key_prefix": residuals[:],
                "holes": list(range(len(plain), length)), "checks_available": 0,
                "checks_evaluated": 0, "first_witness": None, "mismatch_count": 0}
    key = residuals[:length]
    mismatches, evaluated = [], 0
    for t in range(length, len(plain)):
        expected = plain[t - length] if model == "plaintext_autokey" else key[t % length]
        evaluated += 1
        if residuals[t] != expected:
            mismatches.append({"event": t, "cipher_index": t + 1,
                               "observed_residual": residuals[t], "expected_residual": expected})
    return {"status": "NOTHING" if mismatches else "CRIB_HIT", "key": key,
            "known_key_prefix": key, "holes": [],
            "canonical_key": key if model == "plaintext_autokey" else primitive(key),
            "lag_retained": length if model == "plaintext_autokey" else None,
            "key_generation_events": list(range(length)),
            "checks_available": len(plain) - length, "checks_evaluated": evaluated,
            "first_witness": mismatches[0] if mismatches else None,
            "mismatch_count": len(mismatches), "residuals": residuals,
            "all_known_checks_evaluated": True}


def reference(model, text, chars, key, inverse=False, state=None):
    """Separate character-book/full-history oracle, controls only."""
    if state is None:
        book, history, clock = list(chars), [], 0
    else:
        book = [chars[v] for v in state["book"]]
        history = [chars[v] for v in state["history"]]
        clock = state["clock"]
    output, residual = [], []
    for value in text:
        if model.startswith("hutton"):
            old = book[:]
            top = chars.index(old[0])
            offset = key[clock % len(key)] + (1 if model == "hutton1" else 2 + top)
            if inverse:
                y = old.index(chars[value])
                x = (y - offset) % N
                token = old[x]
            else:
                x = old.index(value)
                y = (x + offset) % N
                token = chars.index(old[y])
            residual.append((y - x - (1 if model == "hutton1" else 2 + top)) % N)
            book = [old[y] if j == x else old[x] if j == y else old[j] for j in range(N)]
        else:
            mask = key[clock % len(key)] if model == "vigenere" else (
                key[clock] if clock < len(key) else chars.index(history[clock - len(key)]))
            if inverse:
                token = chars[(value - mask) % N]
                if model == "plaintext_autokey":
                    history.append(token)
            else:
                token = (chars.index(value) + mask) % N
                if model == "plaintext_autokey":
                    history.append(value)
            residual.append(mask)
        output.append(token)
        clock += 1
    state = {"clock": clock, "book": [chars.index(c) for c in book],
             "history": [chars.index(c) for c in history]}
    return output, state, residual


def controls(alphabets):
    lookup = {a["id"]: a["characters"] for a in alphabets}
    definitions = [("P83-003", [17], 31), ("P83-015", [0, 82, 29], 36),
                   ("P83-025", [1, 71, 0, 82, 14, 53, 9], 39),
                   ("P83-028", [82, 4, 61, 0, 19, 37, 2, 73, 11, 48], 44)]
    records, rank_count, boundary_count = [], 0, 0
    for model_number, model in enumerate(MODELS):
        for number, (aid, base_key, total) in enumerate(definitions, 1):
            chars = lookup[aid]
            key = [(k + 7 * model_number) % N for k in base_key]
            length = len(key)
            assert primitive(key) == key
            plain = [0] + [(t * t + 17 * t + 3 * number) % N for t in range(1, total)]
            text = "".join(chars[p] for p in plain)
            cipher, encoded_state = transform(model, plain, key)
            check_cipher, oracle_state, expected_residuals = reference(model, text, chars, key)
            assert cipher == check_cipher and encoded_state == oracle_state
            decoded, decoded_state = transform(model, cipher, key, True)
            oracle_text, oracle_inverse_state, _ = reference(model, cipher, chars, key, True)
            assert decoded == plain and "".join(oracle_text) == text
            assert decoded_state == encoded_state == oracle_inverse_state
            result = recover(model, plain, cipher, length)
            assert result["status"] == "CRIB_HIT" and result["key"] == key
            if model.startswith("hutton"):
                assert result["residuals"] == expected_residuals
            assert result["checks_available"] == result["checks_evaluated"] == total - length
            damaged = cipher[:]
            damaged[length] = (damaged[length] + 1) % N
            bad = recover(model, plain, damaged, length)
            assert bad["status"] == "NOTHING" and bad["first_witness"]["event"] == length
            short = recover(model, plain[:length - 1], cipher[:length - 1], length)
            assert short["status"] == "UNIDENTIFIED" and short["key"] is None
            for n in range(0, 2 * length + 4):
                pc = plain[:n]
                cc, sc = transform(model, pc, key)
                pp, si = transform(model, cc, key, True)
                assert pp == pc and si == sc
                assert reference(model, "".join(chars[v] for v in pc), chars, key)[0] == cc
                boundary_count += 1
            header_c, header_state = transform(model, plain[:15], key)
            body_c, body_state = transform(model, plain[15:], key, state=header_state)
            header_p, inverse_header = transform(model, cipher[:15], key, True)
            body_p, inverse_body = transform(model, cipher[15:], key, True, inverse_header)
            assert header_c + body_c == cipher and header_p + body_p == plain
            assert body_state == inverse_body == encoded_state
            assert reference(model, text[15:], chars, key, state=header_state)[0] == cipher[15:]
            assert transform(model, plain, key)[0] == cipher
            for state in [None, header_state]:
                images = []
                for p in range(N):
                    c, enc = transform(model, [p], key, state=state)
                    restored, inv = transform(model, c, key, True, state)
                    assert restored == [p] and enc == inv
                    assert reference(model, chars[p], chars, key, state=state)[0] == c
                    images.append(c[0])
                    rank_count += 1
                assert len(set(images)) == N
            records.append({"id": model + "_FRESH%d" % number, "model": model, "alphabet_id": aid,
                            "period_or_lag": length, "complete_key": key, "identified_key": result["key"],
                            "full_plaintext": text, "plaintext_values": plain, "ciphertext": cipher,
                            "final_state": encoded_state, "exact_key_and_fulltext": True,
                            "corruption": bad["first_witness"], "unused_phase_holes": short["holes"],
                            "whole_window_checks_available_evaluated": total - length,
                            "independent_oracle_and_header_body_reset": True})
    for model, key in [("hutton1", [82]), ("hutton2", [81])]:
        cipher, state = transform(model, [0], key)
        assert cipher == [0] and state["book"] == list(range(N))
    repeated = [2, 9, 2, 9]
    assert primitive(repeated) == [2, 9]
    # PA's lag is not removed just because its finite primer repeats.
    pa_one = transform("plaintext_autokey", [0, 1, 2, 3], [4])[0]
    pa_two = transform("plaintext_autokey", [0, 1, 2, 3], [4, 4])[0]
    assert pa_one[:1] == pa_two[:1] and pa_one != pa_two
    finite_a, finite_b = [0, 0, 1], [0, 0, 1, 0]
    assert [finite_a[t % 3] for t in range(5)] == [finite_b[t % 4] for t in range(5)]
    assert finite_a[5 % 3] != finite_b[5 % 4] and primitive(finite_a) != primitive(finite_b)
    return {"status": "PASS", "Eye_access": False,
            "exact_complete_keys_per_model": {m: 4 for m in MODELS},
            "exact_full_plaintexts_per_model": {m: 4 for m in MODELS},
            "all83_initial_and_carried_rank_checks": rank_count,
            "boundary_checks": boundary_count, "periods": [1, 3, 7, 10],
            "zero_shift_no_swap_both_hutton_versions": True,
            "first_tile_pre_swap_timing_oracle": True,
            "whole_crib_corruptions_rejected": 16, "unused_phases_never_filled": True,
            "primitive_divisor_and_finite_prefix_controls": True,
            "plaintext_autokey_lag_retained_despite_repeated_primer": True,
            "controls": records}


def prior_cribs(raw):
    sourced = json.loads(raw[SOC])["cribs"]
    assert len(sourced) == 38
    generated = []
    for line in raw["notes/CRIB_ATTACK_PLAN.md"].decode("utf-8").splitlines():
        fields = [v.strip() for v in line.split("|")]
        if len(fields) == 7 and fields[1] in ["G%02d" % i for i in range(1, 9)]:
            assert len(fields[3]) == int(fields[4])
            generated.append({"id": fields[1], "text": fields[3]})
    assert [c["id"] for c in generated] == ["G%02d" % i for i in range(1, 9)]
    periodic = json.loads(raw[OLD_PERIODIC])
    guessed = json.loads(raw[OLD_GEN])
    hutton = json.loads(raw[OLD_HUTTON])
    assert periodic["status"] == guessed["status"] == hutton["status"] == "NOTHING"
    assert periodic["registry_sha256"] == REG_SHA
    for model in MODELS[:2]:
        assert periodic["family_counts"][model]["eligible_attempts"] == periodic["family_counts"][model]["contradictory_attempts"]
        assert guessed["family_counts"][model]["eligible_attempts"] == guessed["family_counts"][model]["contradictory_attempts"]
    assert hutton["counts"]["complete_key_derivations"] == hutton["counts"]["whole_crib_contradictions"]
    assert hutton["counts"]["unidentified"] == hutton["counts"]["crib_hits"] == 0
    records = []
    for provenance, cribs in [("SOURCE", sourced), ("GENERATED_GUESS", generated)]:
        for c in cribs:
            for group, (_, capacity) in GROUPS.items():
                for model in MODELS:
                    receipt = OLD_HUTTON if model.startswith("hutton") else OLD_PERIODIC if provenance == "SOURCE" else OLD_GEN
                    records.append({"text": c["text"], "crib_id": c["id"], "group": group,
                                    "model": model, "provenance": provenance,
                                    "shared_capacity": capacity, "receipt": receipt,
                                    "all_supported_L1_to10_complete_keys_contradict": True})
    return records


def overlap(alphabets, cribs, priors):
    records = []
    for a in alphabets:
        chars = a["characters"]
        for c in cribs:
            for model in MODELS:
                exact, shorter = [], []
                for old in priors:
                    if old["group"] != c["group"] or old["model"] != model:
                        continue
                    if len(old["text"]) > old["shared_capacity"] or any(ch not in chars for ch in old["text"]):
                        continue
                    reference = {k: old[k] for k in ["crib_id", "provenance", "receipt"]}
                    reference["text"] = old["text"]
                    if old["text"] == c["text"]:
                        exact.append(reference)
                    elif len(old["text"]) < len(c["text"]) and c["text"].startswith(old["text"]):
                        shorter.append(reference)
                if exact or shorter:
                    records.append({"alphabet_id": a["id"], "crib_id": c["id"], "group": c["group"],
                                    "model": model, "periods": list(range(1, 11)),
                                    "status": "EXACT_DUPLICATE_PRECLUDED" if exact else "SHORTER_PREFIX_PRECLUDED",
                                    "prior_aliases": exact or shorter,
                                    "new_execution_credit": 0})
    return records


def source_data(raw):
    assert sha(raw[REG]) == REG_SHA and sha(raw[PACKET]) == PACKET_SHA and len(raw[PACKET]) == 255952
    registry = json.loads(raw[REG])
    packet = json.loads(raw[PACKET])
    alphabets, cribs = registry["alphabets"], packet["cribs"]
    assert len(alphabets) == 29 and len(cribs) == 288
    origins = json.loads(raw["results/kalevala_opening_cribs_20261011/SOURCE_INSTANCES.json"])["source_instances"]
    origin_by_id = {q["id"]: q for q in origins}
    assert len(origins) == 200
    assert len({(c["group"], c["text"]) for c in cribs}) == 288
    assert packet["alphabet_registry_pin"]["sha256"] == REG_SHA
    for i, a in enumerate(alphabets, 1):
        assert a["id"] == "P83-%03d" % i
        assert len(a["characters"]) == len(set(a["characters"])) == 83
        assert sha(a["characters"].encode("utf-8")) == a["UTF8_sha256"]
    for c in cribs:
        assert len(c["text"]) == c["length_codepoints"] <= GROUPS[c["group"]][1] == c["capacity"]
        assert sha(c["text"].encode("utf-8")) == c["UTF8_sha256"]
        assert c["eligible_alphabet_ids"] == [a["id"] for a in alphabets if all(ch in a["characters"] for ch in c["text"])]
        for oid in c["source_instance_ids"]:
            origin = origin_by_id[oid]
            assert origin["full_spelling"][:c["capacity"]] == c["text"]
            assert any(q["crib_id"] == c["id"] and q["group"] == c["group"] for q in origin["prefixes"])
    assert sum(len(c["source_instance_ids"]) for c in cribs) == 400
    return alphabets, cribs


def assumptions():
    return {
        "models": {
            "vigenere": "c_t=p_t+k[t modL] mod83",
            "plaintext_autokey": "c_t=p_t+(primer[t] ift<L elsep[t-L]) mod83",
            "hutton1": "book initiallyP;s=1+k[t modL];x=indexbook(p);y=x+s mod83;emitbook[y] asPindex;swapx/y",
            "hutton2": "same but s=2+k[t modL]+Pindex(current firsttile), evaluated before swap",
        },
        "key_derivation": "firstL knownp/C residuals identify every key slot; Hutton's knownp/C swaptrajectory is independent of key",
        "checks": "all remaining m-L known residuals checked; PA compares against knownp[t-L]; no unknown coefficients or fitted entries",
        "alphabet": "all29 unchanged P83 orders/13memberships; complete strings/codepoints/sourcedefinitions retained",
        "cribs": "all288 unchanged group-specific Kalevala strings; originalNFCquote versus separately labeled uppercasehypothesis, every edition/runo/sourcealias retained",
        "cipher_coordinates": "literal canonical label integers0..82; identity coordinates",
        "framing": {"id": FRAME, "direction": "forward", "c0": "ignored preserved metadata",
                    "event0": "c1; phase0", "header": "c1..c15 is plaintext at clocks0..14",
                    "body": "c16 at clock15; complete book/PAhistory/keyclock carries, no reset",
                    "reset": "common complete key/primer at c1 of each message",
                    "ending": "ordinary invertible onecharacter per event including empty/singleton/odd; no padding/drop/patch"},
        "groups": GROUPS, "periods_or_lags": list(range(1, 11)),
        "unused_key_positions": "UNIDENTIFIED; no guess/enumeration/partialdecoder credit",
        "deduplication": "Vigenere/Hutton exact infinitekey primitive divisor repetition; PA retains lagL+entireprimer; never finiteprefix or crossfamily aliases",
        "preclusions": "exactP/group/model/L/frame duplicate or prior shorter literalprefix with complete contradicted keys adds0newexecutioncredit",
        "prior_overlap_scope": "same earlier fourequations; only cribpacket/windows changed; historical failures stay scoped",
        "independent_evidence": "same knownlabels/imposedcrib in three messages is reused constraint, not independent key/plaintext confirmation",
        "success": "CRIB_HIT compatibility separate from SIGNAL for coherent uncribbedFI/EN and exact ordinaryfromtext reencryption",
        "structure_limits": "no universal no-repeat,actualisomorph,flatness ormod101 guarantee; no Noita cipher/authorship/novelty claim",
        "access": "allnine already exposed; no blindness/heldout claim",
        "credit": "derived numeric keys/primers, not new suppliedlore wordpairs; no scorer/null/pvalue/fittedsolver/reviewer/freeze/map",
    }


def generated_manifest(out):
    return [pin(p.read_bytes(), p.relative_to(out).as_posix()) for p in sorted((out / "generated").iterdir()) if p.is_file()]


def prepare(root, input_root, out):
    assert not out.exists(), "fresh preparation destination required"
    raw = {name: (input_root / name).read_bytes() for name in SOURCES}
    alphabets, cribs = source_data(raw)
    preclusions = overlap(alphabets, cribs, prior_cribs(raw))
    control = controls(alphabets)
    out.mkdir(parents=True)
    g = out / "generated"
    g.mkdir()
    (out / ".gitignore").write_bytes(b"generated/\n")
    source_inputs = []
    for i, name in enumerate(SOURCES):
        destination = "generated/INPUT_%02d_%s" % (i, Path(name).name)
        (out / destination).write_bytes(raw[name])
        source_inputs.append({"input_path": name, "snapshot": destination, "pin": pin(raw[name], name)})
    executed = (root / SCRIPT).read_bytes()
    (g / "EXECUTED_SOURCE.py").write_bytes(executed)
    save(g / "ASSUMPTIONS.json", assumptions())
    save(g / "EXACT_CRIBS.json", cribs)
    save(g / "FIXED_ALPHABETS.json", alphabets)
    save(g / "PRIOR_PRECLUSIONS.json", preclusions)
    save(out / "CONTROLS.json", control)
    command = ["python %s --root . --input-root . --out results/kalevala_periodic_FRESH_REGEN --stage prepare" % SCRIPT,
               "python %s --root . --input-root . --out results/kalevala_periodic_FRESH_REGEN --stage run" % SCRIPT]
    inputs = {"schema": "kalevala_fourmodel_inputs_v1", "date": "2026-10-11",
              "source_inputs": source_inputs, "executed_source": pin(executed, SCRIPT),
              "controls": pin((out / "CONTROLS.json").read_bytes(), "CONTROLS.json"),
              "assumptions": assumptions(), "canonical_schema_predeclared": "dict.messages DICTrecords['values'] listint0..82",
              "canonical_aliases": ALIASES, "canonical_lengths": LENGTHS, "canonical_pin_sha256": EYE_SHA,
              "Eye_access_before_controls": False, "preclusion_records": len(preclusions),
              "precluded_nominal_tuples": 10 * len(preclusions),
              "owned_paths": [SCRIPT, out.relative_to(root).as_posix() + "/"],
              "dependencies": {"Python": sys.version, "modules": "standardlibrary only; earlier two named sources read only"},
              "seeds": [], "regeneration": command,
              "restoration": "Exact pinned input snapshots required; mutable currentledger may differ later"}
    save(out / "INPUTS.json", inputs)
    save(out / "RESULT.json", {"schema": "kalevala_fourmodel_result_v1", "status": "READY_CONTROLS_PASS_NO_EYE_ACCESS",
                              "executed_source": inputs["executed_source"], "generated_manifest": generated_manifest(out)})
    print(json.dumps({"status": "READY_CONTROLS_PASS_NO_EYE_ACCESS", "controls": "PASS4/4 permodel,16total",
                      "rank_checks": control["all83_initial_and_carried_rank_checks"],
                      "boundary_checks": control["boundary_checks"], "preclusions": len(preclusions),
                      "source": inputs["executed_source"]}, ensure_ascii=False))


COUNT_FIELDS = ["nominal", "unsupported_characters", "overlength", "eligible",
                "exact_duplicate_precluded", "shorter_prefix_precluded", "new_computations",
                "key_generations", "known_key_positions", "unidentified", "contradictory",
                "crib_hits", "checks_available", "checks_evaluated", "fewer_than_2L_characters"]


def tally(count, row):
    count["nominal"] += 1
    status = row["status"]
    if status == "CAPACITY_SKIP":
        count["unsupported_characters"] += 1
        return
    if status == "OVERLENGTH_SKIP":
        count["overlength"] += 1
        return
    count["eligible"] += 1
    if status in ("EXACT_DUPLICATE_PRECLUDED", "SHORTER_PREFIX_PRECLUDED"):
        count["exact_duplicate_precluded" if status.startswith("EXACT") else "shorter_prefix_precluded"] += 1
        return
    count["new_computations"] += 1
    count["key_generations"] += row["key"] is not None
    count["known_key_positions"] += len(row["known_key_prefix"])
    count[{"UNIDENTIFIED": "unidentified", "NOTHING": "contradictory", "CRIB_HIT": "crib_hits"}[status]] += 1
    count["checks_available"] += row["checks_available"]
    count["checks_evaluated"] += row["checks_evaluated"]
    count["fewer_than_2L_characters"] += row["crib_length"] < 2 * row["length"]


def canonical(data):
    assert len(data) == 834847 and sha(data) == EYE_SHA
    raw = json.loads(data)["messages"]
    assert isinstance(raw, dict) and list(raw) == list(ALIASES)
    result = {}
    for (name, alias), length in zip(ALIASES.items(), LENGTHS):
        assert isinstance(raw[name], dict)
        values = raw[name]["values"]
        assert isinstance(values, list) and len(values) == length
        assert all(type(v) is int and 0 <= v < N for v in values)
        result[alias] = values
    for names, shared in GROUPS.values():
        assert all(result[mid][1:shared + 1] == result[names[0]][1:shared + 1] for mid in names)
        assert len({result[mid][shared + 1] for mid in names}) > 1
    return result


def run(root, input_root, out):
    inputs = load(out / "INPUTS.json")
    assert load(out / "RESULT.json")["status"] == "READY_CONTROLS_PASS_NO_EYE_ACCESS"
    g = out / "generated"
    assert not (g / "ALL_TUPLES.jsonl.gz").exists(), "one actual computation only"
    source = (root / SCRIPT).read_bytes()
    assert pin(source, SCRIPT) == inputs["executed_source"] and source == (g / "EXECUTED_SOURCE.py").read_bytes()
    assert pin((out / "CONTROLS.json").read_bytes(), "CONTROLS.json") == inputs["controls"]
    assert load(out / "CONTROLS.json")["status"] == "PASS"
    raw = {}
    for item in inputs["source_inputs"]:
        data = (out / item["snapshot"]).read_bytes()
        assert pin(data, item["input_path"]) == item["pin"]
        raw[item["input_path"]] = data
    alphabets, cribs = source_data(raw)
    preclusions = load(g / "PRIOR_PRECLUSIONS.json")
    assert preclusions == overlap(alphabets, cribs, prior_cribs(raw))
    preclusion_lookup = {(r["alphabet_id"], r["crib_id"], r["model"]): r for r in preclusions}
    data = (input_root / CANONICAL).read_bytes()  # first Eye read for this batch
    messages = canonical(data)
    (g / "CANONICAL_MESSAGES.json").write_bytes(data)
    total = Counter({n: 0 for n in COUNT_FIELDS})
    by_model = {m: Counter({n: 0 for n in COUNT_FIELDS}) for m in MODELS}
    by_alphabet = {(a["id"], m): Counter({n: 0 for n in COUNT_FIELDS}) for a in alphabets for m in MODELS}
    candidates, windows = {}, []
    with (g / "ALL_TUPLES.jsonl.gz").open("wb") as underlying:
        with gzip.GzipFile(filename="", mode="wb", fileobj=underlying, mtime=0) as stream:
            for a in alphabets:
                chars, aid = a["characters"], a["id"]
                order = {c: i for i, c in enumerate(chars)}
                for crib in cribs:
                    names, capacity = GROUPS[crib["group"]]
                    missing = [{"index": t, "character": ch, "codepoint": "U+%04X" % ord(ch)}
                               for t, ch in enumerate(crib["text"]) if ch not in order]
                    eligible = not missing and len(crib["text"]) <= capacity
                    plain = [order[ch] for ch in crib["text"]] if eligible else None
                    cipher = messages[names[0]][1:1 + len(crib["text"])] if eligible else None
                    trace = known_trajectory(plain, cipher) if eligible else None
                    window_id = aid + "/" + crib["id"]
                    if eligible:
                        assert all(messages[mid][1:1 + len(plain)] == cipher for mid in names)
                        windows.append({"id": window_id, "alphabet_id": aid, "crib_id": crib["id"],
                                        "group": crib["group"], "plain": plain, "cipher": cipher,
                                        "known_swap_events": trace[0], "final_known_book": trace[1],
                                        "same_opening_messages": names, "independent_confirmation": False})
                    for model in MODELS:
                        for length in range(1, 11):
                            row = {"id": window_id + "/" + model + "/L%d" % length,
                                   "alphabet_id": aid, "crib_id": crib["id"], "group": crib["group"],
                                   "model": model, "length": length, "crib_length": len(crib["text"]),
                                   "frame": FRAME, "case_aliases": crib["case_aliases"],
                                   "source_instance_ids": crib["source_instance_ids"]}
                            prior = preclusion_lookup.get((aid, crib["id"], model))
                            if missing:
                                row.update(status="CAPACITY_SKIP", missing_characters=missing, key=None)
                            elif not eligible:
                                row.update(status="OVERLENGTH_SKIP", key=None)
                            elif prior is not None:
                                row.update(status=prior["status"], prior_aliases=prior["prior_aliases"],
                                           key=None, new_execution_credit=0)
                            else:
                                row.update(recover(model, plain, cipher, length, trace))
                                row["window_id"] = window_id
                                row["actual_key_spelling"] = None if row["key"] is None else "".join(chars[k] for k in row["key"])
                                if row["status"] == "CRIB_HIT":
                                    key = row["canonical_key"]
                                    identity = (aid, model, FRAME, length if model == "plaintext_autokey" else None, tuple(key))
                                    if identity not in candidates:
                                        candidates[identity] = {"id": "KEY%04d" % (len(candidates) + 1),
                                            "alphabet_id": aid, "model": model, "frame": FRAME,
                                            "complete_key": key, "length_or_lag": len(key), "origins": []}
                                    candidates[identity]["origins"].append({"tuple_id": row["id"],
                                        "actual_key": row["key"], "length": length, "crib_id": crib["id"],
                                        "group": crib["group"], "case_aliases": crib["case_aliases"],
                                        "source_instance_ids": crib["source_instance_ids"]})
                            for counter in [total, by_model[model], by_alphabet[(aid, model)]]:
                                tally(counter, row)
                            stream.write((json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"))
    assert total["nominal"] == 29 * 288 * 10 * 4
    assert total["checks_available"] == total["checks_evaluated"]
    complete_keys, outputs = list(candidates.values()), []
    alphabets_by_id = {a["id"]: a for a in alphabets}
    cribs_by_id = {c["id"]: c for c in cribs}
    for candidate in complete_keys:
        chars = alphabets_by_id[candidate["alphabet_id"]]["characters"]
        key, model = candidate["complete_key"], candidate["model"]
        for mid, numerical in messages.items():
            values, decoded_state = transform(model, numerical[1:], key, True)
            text = "".join(chars[v] for v in values)
            from_text = [chars.index(ch) for ch in text]
            rebuilt, rebuilt_state = transform(model, from_text, key)
            assert [numerical[0]] + rebuilt == numerical and rebuilt_state == decoded_state
            header_c, carry = transform(model, from_text[:15], key)
            body_c, body_state = transform(model, from_text[15:], key, state=carry)
            assert header_c == numerical[1:16] and body_c == numerical[16:] and body_state == rebuilt_state
            for origin in candidate["origins"]:
                if mid in GROUPS[origin["group"]][0]:
                    assert text.startswith(cribs_by_id[origin["crib_id"]]["text"])
            outputs.append({"key_id": candidate["id"], "model": model,
                            "alphabet_id": candidate["alphabet_id"], "message_id": mid,
                            "metadata_c0": numerical[0], "full_plaintext": text,
                            "header15": text[:15], "body": text[15:], "decoded_characters": len(text),
                            "ordinary_full_fromtext_reencrypted": True,
                            "ordinary_header_fromtext_reencrypted": True,
                            "ordinary_context_body_fromtext_reencrypted": True,
                            "header_carry": carry, "final_state": rebuilt_state, "unread": True})
    save(g / "KNOWN_WINDOWS.json", windows, True)
    save(g / "COMPLETE_KEYS.json", complete_keys)
    save(g / "FULL_DECODINGS.json", outputs)
    save(g / "READ_PACKET.json", {"status": "UNREAD" if outputs else "NO_COMPLETE_KEYS",
                                  "keys": complete_keys, "outputs": outputs})
    summary_rows = [{"alphabet_id": aid, "model": model, **dict(count)} for (aid, model), count in by_alphabet.items()]
    save(out / "ALPHABET_MODEL_SUMMARY.json", summary_rows)
    lines = ["# Kalevala four-model exact crib summary", "",
             "Detailed everytuple actual key, residuals, source aliases and firstwitness: generated/ALL_TUPLES.jsonl.gz.",
             "Primitive divisor aliases apply only to periodic Vigenere/Hutton; PA retains lag and fullprimer.",
             "Prior exact/shorter-prefix preclusions add zero new execution credit. All known extra checks evaluated.", "",
             "| Alphabet/model | Nominal | Unsupported | Precluded | New | Contradictory | Unidentified | Hits | Checks available/evaluated |",
             "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for row in summary_rows:
        lines.append("| %s/%s | %d | %d | %d | %d | %d | %d | %d | %d/%d |" %
                     (row["alphabet_id"], row["model"], row["nominal"], row["unsupported_characters"],
                      row["exact_duplicate_precluded"] + row["shorter_prefix_precluded"], row["new_computations"],
                      row["contradictory"], row["unidentified"], row["crib_hits"],
                      row["checks_available"], row["checks_evaluated"]))
    (out / "KEY_TRIAL_ROWS.md").write_bytes(("\n".join(lines) + "\n").encode("utf-8"))
    total.update({"deduplicated_complete_keys": len(complete_keys), "message_decodings": len(outputs),
                  "decoded_characters": sum(o["decoded_characters"] for o in outputs),
                  "ordinary_full_reencryptions": len(outputs), "ordinary_header_reencryptions": len(outputs),
                  "ordinary_context_body_reencryptions": len(outputs), "full_readings": 0,
                  "header_readings": 0, "body_readings": 0, "unread_outputs": len(outputs),
                  "new_supplied_word_pairs": 0})
    status = "COMPUTED_UNREAD" if outputs else "UNCLEAR" if total["unidentified"] else "NOTHING"
    result = {"schema": "kalevala_fourmodel_result_v1", "date": "2026-10-11", "status": status,
              "is_SIGNAL": False, "counts": dict(total),
              "model_counts": {m: dict(c) for m, c in by_model.items()},
              "assumptions": assumptions(), "canonical_pin": pin(data, CANONICAL),
              "executed_source": inputs["executed_source"], "source_matches_executed_snapshot": True,
              "post_prepare_source_changes": False, "schema_aliases_declared_before_Eye": True,
              "all_source_hypotheses_and_aliases_retained": True,
              "reading": "pending root-delegated actual reading" if outputs else "zero full outputs, zero reading credit",
              "preclusion_records": len(preclusions), "generated_manifest": generated_manifest(out),
              "regeneration": inputs["regeneration"], "dependencies": inputs["dependencies"]}
    save(out / "RESULT.json", result)
    assert (root / SCRIPT).read_bytes() == source
    assert all((out / name).stat().st_size < 1048576 for name in ["INPUTS.json", "RESULT.json", "CONTROLS.json",
                                                               "ALPHABET_MODEL_SUMMARY.json", "KEY_TRIAL_ROWS.md"])
    print(json.dumps({"status": status, "counts": dict(total), "model_counts": result["model_counts"],
                      "source": inputs["executed_source"]}, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    ap.add_argument("--input-root", default=".")
    ap.add_argument("--out", default=OUT)
    ap.add_argument("--stage", required=True, choices=["prepare", "run"])
    args = ap.parse_args()
    root, input_root = Path(args.root).resolve(), Path(args.input_root).resolve()
    out = (root / args.out).resolve()
    assert out.is_relative_to(root / "results")
    (prepare if args.stage == "prepare" else run)(root, input_root, out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
