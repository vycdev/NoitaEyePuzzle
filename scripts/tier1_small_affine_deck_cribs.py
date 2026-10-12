#!/usr/bin/env python3
"""One fixed small-alphabet affine83-card crib screen; standard library only."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import time

MOD = 83
ALPHABETS = {
    "EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
    "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ",
    "EN31": "ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?",
    "FI34": "ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?",
}
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3",
         "east4", "west4", "east5")
GROUPS = {"G24": ("east1", "west1", "east2"),
          "G20": ("east4", "west4", "east5")}
LENGTHS = dict(zip(NAMES, (99, 103, 118, 102, 137, 124, 119, 120, 114)))
CONTEXT = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md",
           "notes/CRIB_ATTACK_PLAN.md", "notes/SMALL_ALPHABET_DECK_PLAN_20261012.md",
           "notes/AFFINE_SHUFFLE_FOUR.md", "data/research-map.json",
           "results/wheel_twohop_actual_v1/result.json")
RAW_PIN = (834847, "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08")
SCRIPT_NAME = "tier1_small_affine_deck_cribs.py"
ASSUMPTIONS = {
    "deck": "D0(i)=i+rho over F83; no unknown coordinate book",
    "action": "T_p(i)=a*i+s*p+u; D_next=D_current composed with T_p; emit D_next(0)",
    "key": "a in 2..82, s nonzero, u,rho in F83; s*p+u nonzero for every valid letter",
    "frame": "c0 opaque metadata; c1 event0; common reset; header15 text carries",
    "derivation": "lexicographically earliest i<j, i>=1, p_i!=p_j; derive s,u then rho",
    "inverse": "p0=(c1-rho-u)/s; p_t=(a^-t*(c_(t+1)-c_t)-u)/s for t>=1",
    "invalid": "outside the fixed small alphabet is INVALID; no reduction modulo alphabet size",
    "prior": "a=1 interval-width<=34 precluded by prior common static-coordinate certificate",
    "evidence": "shared-group checks are compatibility, not independent plaintext confirmation",
    "reading": "producer makes no automatic language claim; outputs require actual reading",
    "limits": "narrow affine deck screen; no general GAK, flatness or mod101 guarantee",
    "cap_seconds": 3600,
}
def sha(data):
    return hashlib.sha256(data).hexdigest()
def pin(path):
    data = Path(path).read_bytes()
    return {"bytes": len(data), "sha256": sha(data)}
def dump(path, obj):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(obj, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode("ascii"))
def load_json(path):
    return json.loads(Path(path).read_bytes().decode("utf-8-sig"))
def inv(x):
    if x % MOD == 0:
        raise ValueError("zero has no inverse")
    return pow(x, MOD - 2, MOD)
def integer(x):
    return type(x) is int
def admissible(key, n):
    a, s, u, rho = key
    return (all(integer(x) and 0 <= x < MOD for x in key) and a != 0 and s != 0
            and all((s*p + u) % MOD != 0 for p in range(n)))
def encrypt_ranks(ranks, key):
    """Direct affine state update, independent of inverse gap arithmetic."""
    a, s, u, state = key
    slope = 1
    result = []
    for p in ranks:
        state = (state + slope*(s*p + u)) % MOD
        slope = slope*a % MOD
        result.append(state)
    return result
def literal_deck(ranks, key):
    """Literal full 83-entry right composition and front emission."""
    a, s, u, rho = key
    deck = [(i + rho) % MOD for i in range(MOD)]
    emitted = []
    for p in ranks:
        old = tuple(deck)
        deck = [old[(a*i + s*p + u) % MOD] for i in range(MOD)]
        emitted.append(deck[0])
    return emitted
def inverse_labels(labels, key):
    if not labels:
        return []
    a, s, u, rho = key
    reciprocal_s = inv(s)
    ranks = [(labels[0] - rho - u)*reciprocal_s % MOD]
    phase_inverse = inv(a)
    current = phase_inverse
    for previous, value in zip(labels, labels[1:]):
        ranks.append((current*(value - previous) - u)*reciprocal_s % MOD)
        current = current*phase_inverse % MOD
    return ranks
def basis_pair(ranks):
    for i in range(1, len(ranks)):
        for j in range(i + 1, len(ranks)):
            if ranks[i] != ranks[j]:
                return i, j
    return None
def derive_branch(labels, ranks, a, n):
    """One complete branch or explicit rank gap; never fill missing parameters."""
    pair = basis_pair(ranks)
    if pair is None:
        return {"status": "UNIDENTIFIED", "basis": None, "known_later_ranks": sorted(set(ranks[1:]))}
    i, j = pair
    ei = (labels[i] - labels[i-1])*pow(inv(a), i, MOD) % MOD
    ej = (labels[j] - labels[j-1])*pow(inv(a), j, MOD) % MOD
    s = (ei - ej)*inv(ranks[i] - ranks[j]) % MOD
    u = (ei - s*ranks[i]) % MOD
    rho = (labels[0] - s*ranks[0] - u) % MOD
    key = (a, s, u, rho)
    if not admissible(key, n):
        zero_cuts = [p for p in range(n) if (s*p + u) % MOD == 0]
        return {"status": "INADMISSIBLE_KEY", "basis": pair, "key": key,
                "s_zero": s == 0, "zero_cuts": zero_cuts}
    predicted = encrypt_ranks(ranks, key)
    mismatch = next((t for t, (x, y) in enumerate(zip(predicted, labels)) if x != y), None)
    if mismatch is not None:
        return {"status": "CONTRADICTION", "basis": pair, "key": key,
                "witness": {"event": mismatch, "expected": predicted[mismatch], "observed": labels[mismatch]}}
    return {"status": "CRIB_FIT", "basis": pair, "key": key}
def recover(labels, ranks, n):
    return [tuple(r["key"]) for a in range(2, MOD)
            if (r := derive_branch(labels, ranks, a, n))["status"] == "CRIB_FIT"]


def controls():
    checks = []
    def check(name, condition, **details):
        if not condition:
            raise AssertionError(name)
        checks.append({"name": name, "status": "PASS", **details})
    expected = {"EN27": 27, "FI30": 30, "EN31": 31, "FI34": 34}
    check("exact_four_literal_inventories",
          all(len(p) == expected[k] and len(set(p)) == len(p) for k, p in ALPHABETS.items()))
    planted = []
    for index, (alphabet_id, alphabet) in enumerate(ALPHABETS.items()):
        key = ((2, 7, 19, 82)[index], (1, 2, 4, 9)[index],
               (37, 76, 73, 28)[index], (13, 25, 49, 71)[index])
        n = len(alphabet)
        ranks = [3, 4, 4, 2, 1, 0, 6, 6, 8, 9, 11, 12] + list(range(n)) + [2, 3, 3, 5, n-1]
        labels = literal_deck(ranks, key)
        keys = recover(labels[:24], ranks[:24], n)
        check("fresh_exact_key_fulltext_" + alphabet_id,
              admissible(key, n) and keys == [key] and inverse_labels(labels, keys[0]) == ranks,
              key=list(key), events=len(ranks), unique_complete_keys=len(keys),
              plaintext_utf8_sha256=sha("".join(alphabet[p] for p in ranks).encode("utf-8")))
        check("independent_literal_deck_and_state_" + alphabet_id,
              labels == encrypt_ranks(ranks, key) and all(x != y for x, y in zip(labels, labels[1:])))
        a, s, u, rho = key
        independent_inverse = [(labels[0] - rho - u)*pow(s, 81, 83) % 83]
        independent_inverse += [((labels[t]-labels[t-1])*pow(pow(a, t, 83), 81, 83)-u)
                                *pow(s, 81, 83) % 83 for t in range(1, len(labels))]
        check("independent_per_event_inverse_" + alphabet_id, independent_inverse == ranks)
        check("all_valid_letters_have_distinct_nonzero_cuts_" + alphabet_id,
              len({(s*p+u) % 83 for p in range(n)}) == n and
              all((s*p+u) % 83 != 0 for p in range(n)))
        corrupted = labels[:24]
        corrupted[-1] = (corrupted[-1] + 1) % 83
        check("known_nonbasis_corruption_" + alphabet_id,
              not recover(corrupted, ranks[:24], n))
        check("common_reset_metadata_" + alphabet_id,
              inverse_labels(([1] + labels)[1:], key) == ranks and
              inverse_labels(([82] + labels)[1:], key) == ranks and
              literal_deck(ranks, key) == labels)
        check("header15_carry_" + alphabet_id,
              inverse_labels(labels, key)[15:] == ranks[15:] and
              inverse_labels(labels[15:], key) != ranks[15:])
        # A repeated later letter identifies a directly before the linear rank fit.
        inferred_a = (labels[2]-labels[1])*inv(labels[1]-labels[0]) % MOD
        check("repeated_letter_direct_multiplier_" + alphabet_id, inferred_a == a)
        planted.append({"alphabet_id": alphabet_id, "key": list(key),
                        "fulltext": "".join(alphabet[p] for p in ranks),
                        "full_labels": labels, "crib_length": 24})
    key = (7, 2, 76, 25)
    for length in (0, 1, 2, 3):
        ranks = [3, 4, 4][:length]
        labels = literal_deck(ranks, key)
        check("boundary_length_" + str(length), inverse_labels(labels, key) == ranks)
    ranks = [1, 2, 2, 2, 2]
    labels = literal_deck(ranks, key)
    check("constant_later_rank_gap",
          all(derive_branch(labels, ranks, a, 30)["status"] == "UNIDENTIFIED" for a in range(2, 83)))
    check("earliest_distinct_later_basis", basis_pair([8, 2, 2, 4, 5]) == (1, 3))
    check("reject_zero_s_a_or_valid_letter_cut",
          not admissible((0, 1, 1, 0), 27) and not admissible((2, 0, 1, 0), 27)
          and not admissible((2, 1, 0, 0), 27) and not admissible((2, 1, 57, 0), 27))
    numeric = [0, 1, 26, 27, 82]
    labels = literal_deck(numeric, key)
    decoded = inverse_labels(labels, key)
    check("invalid_rank_preserved_numeric_roundtrip",
          decoded == numeric and [i for i, p in enumerate(decoded) if p >= 27] == [3, 4]
          and encrypt_ranks(decoded, key) == labels)
    # Source-only timing: c0 is not the prior card; no universal c0/c1 guarantee.
    ranks = [3, 4, 4, 2]
    labels = literal_deck(ranks, key)
    check("metadata_boundary_not_a_text_nonrepeat_claim",
          inverse_labels(([labels[0]] + labels)[1:], key) == ranks)
    return {"status": "PASS", "check_count": len(checks), "checks": checks,
            "exact_key_recoveries": 4, "exact_fulltext_recoveries": 4,
            "unique_informative_cribs": 4, "canonical_reads": 0, "planted": planted,
            "freshness": "four new deterministic known-key controls; no blinded recovery claim"}

def run_controls(out):
    result = controls()
    source = Path(__file__).read_bytes()
    result["source_pin"] = {"bytes": len(source), "sha256": sha(source),
                            "CR_bytes": source.count(b"\r"), "BOM": source.startswith(b"\xef\xbb\xbf")}
    dump(out / "CONTROLS.json", result)
    snapshot = out / "generated" / "SOURCE_SNAPSHOT.py"
    snapshot.parent.mkdir(parents=True, exist_ok=True)
    snapshot.write_bytes(source)
    print(json.dumps({k: result[k] for k in ("status", "check_count", "exact_key_recoveries",
                                           "exact_fulltext_recoveries", "canonical_reads", "source_pin")}))
    return result



def require_pin(path, expected):
    actual = pin(path)
    if (actual["bytes"], actual["sha256"]) != tuple(expected):
        raise ValueError("pin mismatch: " + str(path))
    return actual
def generated_json(path, obj):
    raw = (json.dumps(obj, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(gzip.compress(raw, mtime=0))
    return {"stored": pin(path), "uncompressed_bytes": len(raw), "uncompressed_sha256": sha(raw)}
def held_inputs(root, out):
    inputs = load_json(out / "INPUTS.json")
    require_pin(Path(__file__), (inputs["source_pin"]["bytes"], inputs["source_pin"]["sha256"]))
    for relative, expected in inputs["context_pins"].items():
        require_pin(root / relative, (expected["bytes"], expected["sha256"]))
    for filename, expected in inputs["packet_pins"].items():
        require_pin(root / "results/small_plaintext_cribs_20261012" / filename,
                    (expected["bytes"], expected["sha256"]))
    control = load_json(out / "CONTROLS.json")
    if control["status"] != "PASS" or control["exact_key_recoveries"] != 4:
        raise ValueError("final controls not passed")
    if control["source_pin"]["sha256"] != inputs["source_pin"]["sha256"]:
        raise ValueError("controls source differs")
    return inputs
def run_actual(root, out):
    started = time.time()
    inputs = held_inputs(root, out)
    prepare = load_json(out / "PREPARE.json")
    if prepare["canonical_reads"] != 0:
        raise ValueError("preparation has canonical access")
    hypotheses = packet_hypotheses(root)[0]
    marker = out / "ACTUAL_STARTED.json"
    with marker.open("xb") as handle:
        handle.write((json.dumps({"UTC_start": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                                  "source_pin": inputs["source_pin"], "attempt": 1}) + "\n").encode("ascii"))
    # The sole canonical access starts here, after the exclusive guard and held controls.
    raw_path = root / "data/derived/messages.json"
    raw = raw_path.read_bytes()
    if (len(raw), sha(raw)) != RAW_PIN:
        raise ValueError("canonical raw pin differs")
    data = json.loads(raw.decode("utf-8-sig"))
    if not isinstance(data, dict) or not isinstance(data.get("messages"), dict):
        raise ValueError("canonical messages schema")
    records = data["messages"]
    if set(records) != set(NAMES):
        raise ValueError("nine message IDs differ")
    messages = {}
    for name in NAMES:
        record = records[name]
        if not isinstance(record, dict) or not isinstance(record.get("values"), list):
            raise ValueError("canonical record schema")
        values = record["values"]
        if len(values) != LENGTHS[name] or not all(integer(x) and 0 <= x < MOD for x in values):
            raise ValueError("canonical lengths/ranks")
        messages[name] = values
    rows, pairs, candidates, outputs = [], [], {}, []
    counts = {"nominal_a2_82": 0, "unsupported_branches": 0, "unidentified_branches": 0,
              "new_actual_complete_branches": 0, "inadmissible_keys": 0, "contradictions": 0,
              "crib_fit_branches": 0, "a1_prior_preclusions": 0, "a1_unsupported": 0,
              "group_known_events_verified": 0, "numeric_full_roundtrips": 0,
              "ordinary_full_checks": 0, "ordinary_header_checks": 0, "ordinary_body_checks": 0}
    by_alphabet = {}
    for aid, alphabet in ALPHABETS.items():
        per = {"supported_pairs": 0, "unsupported_pairs": 0, "rank_gap_pairs": 0,
               "actual_branches": 0, "inadmissible": 0, "contradictions": 0, "fits": 0}
        for h in hypotheses:
            counts["nominal_a2_82"] += 81
            missing = sorted(set(h["text"]) - set(alphabet))
            pair = {"hypothesis_id": h["id"], "alphabet_id": aid, "group": h["group"],
                    "length": len(h["text"]), "source_ref": "COMPACT_PREFIXES.json#" + h["id"]}
            if missing:
                pair.update(status="UNSUPPORTED", missing_codepoints=[ord(x) for x in missing])
                counts["unsupported_branches"] += 81
                counts["a1_unsupported"] += 1
                per["unsupported_pairs"] += 1
                pairs.append(pair)
                continue
            per["supported_pairs"] += 1
            counts["a1_prior_preclusions"] += 1
            ranks = [alphabet.index(x) for x in h["text"]]
            basis = basis_pair(ranks)
            pair["basis"] = basis
            if basis is None:
                pair["status"] = "UNIDENTIFIED"
                pair["known_later_ranks"] = sorted(set(ranks[1:]))
                counts["unidentified_branches"] += 81
                per["rank_gap_pairs"] += 1
                pairs.append(pair)
                continue
            pair["status"] = "CHECKED_81_COMPLETE_BRANCHES"
            pairs.append(pair)
            members = GROUPS[h["group"]]
            labels = messages[members[0]][1:1+len(ranks)]
            for a in range(2, MOD):
                if time.time() - started >= 3600:
                    raise TimeoutError("screen capped; no exclusion for unfinished branches")
                branch = derive_branch(labels, ranks, a, len(alphabet))
                branch.update(hypothesis_id=h["id"], alphabet_id=aid, group=h["group"], a=a)
                rows.append(branch)
                counts["new_actual_complete_branches"] += 1
                per["actual_branches"] += 1
                status = branch["status"]
                if status == "INADMISSIBLE_KEY":
                    counts["inadmissible_keys"] += 1
                    per["inadmissible"] += 1
                elif status == "CONTRADICTION":
                    counts["contradictions"] += 1
                    per["contradictions"] += 1
                elif status == "CRIB_FIT":
                    counts["crib_fit_branches"] += 1
                    per["fits"] += 1
                    key = tuple(branch["key"])
                    check_labels = literal_deck(ranks, key)
                    for member in members:
                        if check_labels != messages[member][1:1+len(ranks)]:
                            raise AssertionError("complete group crib incompatibility")
                    counts["group_known_events_verified"] += len(ranks)*len(members)
                    identity = (aid, key)
                    candidates.setdefault(identity, []).append({"hypothesis_id": h["id"],
                                                                "group": h["group"], "length": len(ranks)})
                else:
                    raise AssertionError("unexpected complete branch status")
        by_alphabet[aid] = per
    keys = []
    for index, ((aid, key), hits) in enumerate(sorted(candidates.items()), 1):
        kid = "SAD%04d" % index
        alphabet = ALPHABETS[aid]
        keys.append({"id": kid, "alphabet_id": aid, "key": list(key), "hits": hits})
        for name in NAMES:

            observed = messages[name][1:]
            ranks = inverse_labels(observed, key)
            if encrypt_ranks(ranks, key) != observed:
                raise AssertionError("numeric rank roundtrip failed")
            counts["numeric_full_roundtrips"] += 1
            invalid = [{"event": t, "rank": p} for t, p in enumerate(ranks) if p >= len(alphabet)]
            text = "".join(alphabet[p] if p < len(alphabet) else "[INVALID:%02d]" % p for p in ranks)
            ordinary = not invalid
            if ordinary:
                rebuilt_ranks = [alphabet.index(x) for x in text]
                reencrypted = literal_deck(rebuilt_ranks, key)
                if reencrypted != observed or reencrypted[:15] != observed[:15] or reencrypted[15:] != observed[15:]:
                    raise AssertionError("ordinary text full/header/body re-encryption")
                for field in ("ordinary_full_checks", "ordinary_header_checks", "ordinary_body_checks"):
                    counts[field] += 1
            outputs.append({"id": kid + "/" + name, "key_id": kid, "message": name,
                            "alphabet_id": aid, "ranks": ranks, "text": text,
                            "text_utf8_sha256": sha(text.encode("utf-8")), "invalid": invalid,
                            "ordinary_full_header_body": ordinary, "numeric_roundtrip": True,
                            "c0_metadata": messages[name][0], "c0_plaintext_credit": 0,
                            "header_events": 15, "body_clock_start": 15})
    assert counts["nominal_a2_82"] == (counts["unsupported_branches"] + counts["unidentified_branches"]
                                     + counts["new_actual_complete_branches"])
    assert counts["new_actual_complete_branches"] == (counts["inadmissible_keys"]
                                                     + counts["contradictions"] + counts["crib_fit_branches"])
    trial_pin = generated_json(out / "generated/TRIAL_ROWS.json.gz", rows)
    pair_pin = generated_json(out / "generated/PAIR_DISPOSITIONS.json.gz", pairs)
    output_pin = generated_json(out / "generated/OUTPUTS.json.gz", outputs)
    dump(out / "KEYS.json", keys)
    dump(out / "READING_HANDOFF.json", {"status": "STOP_FOR_READING" if outputs else "NO_OUTPUTS",
         "outputs": [{"id": r["id"], "text_utf8_sha256": r["text_utf8_sha256"],
                      "events": len(r["ranks"]), "invalid_count": len(r["invalid"]),
                      "ordinary_full_header_body": r["ordinary_full_header_body"]} for r in outputs],
         "generated_texts": len(outputs), "displayed_texts": 0, "read_texts": 0,
         "automatic_language_claim": False, "output_file": "generated/OUTPUTS.json.gz", "output_pin": output_pin})
    result = {"status": "CRIB_HIT_READING_PENDING" if keys else "NOTHING", "assumptions": ASSUMPTIONS,
              "alphabet_orders": ALPHABETS, "counts": counts, "by_alphabet": by_alphabet,
              "unique_complete_keys": len(keys), "generated_outputs": len(outputs), "read_outputs": 0,
              "caps": 0, "canonical_reads": 1, "actual_attempts": 1, "elapsed_seconds": time.time()-started,
              "source_pin": inputs["source_pin"], "canonical_pin": {"bytes": len(raw), "sha256": sha(raw)},
              "generated_pins": {"TRIAL_ROWS.json.gz": trial_pin, "PAIR_DISPOSITIONS.json.gz": pair_pin,
                                 "OUTPUTS.json.gz": output_pin},
              "limitations": "only these exact fixed small alphabets/actions/cribs/frame; no broad deck exclusion"}
    dump(out / "RESULT.json", result)
    print(json.dumps({"status": result["status"], "counts": counts, "keys": len(keys),
                      "outputs": len(outputs), "elapsed_seconds": result["elapsed_seconds"]}))



PACKET_PINS = {
    "COMPACT_PREFIXES.json": (289672, "4625a7eb31d2e3cfd492265eca6a5f81995c79846317ba60b57c703d9c86a61f"),
    "ALPHABETS.json": (3855, "a4bca7ad34bee22f81b2f5905991ec0d6e59bcafb54708e40cb179128c009d08"),
    "RESULT.json": (9460, "e46f305da3af686d29b114ce4e8a3bf806f5d53265b94dda9d608ffe96cf24c3"),
    "INPUTS.json": (3227, "d9f19b03cace03c6cc51c842bf885e0009e12cf0b9715e110a44f22e5f22d3fb"),
    "MANIFEST.json": (2103, "676592272a956dc95fd1ebc4b0dbbd770b2cf45355eef8915e97a40f5c9c328f"),
}

def validate_packets(compact, alphabets):
    if not isinstance(alphabets, dict) or not isinstance(alphabets.get("inventories"), list):
        raise ValueError("inventory packet schema")
    inventory_rows = alphabets["inventories"]
    if [r.get("id") for r in inventory_rows] != list(ALPHABETS):
        raise ValueError("inventory IDs/order")
    for row in inventory_rows:
        aid = row["id"]
        chars = ALPHABETS[aid]
        if row.get("characters") != chars or not integer(row.get("size")) or row["size"] != len(chars):
            raise ValueError("literal inventory mismatch")
        if row.get("codepoints") != ["U+%04X" % ord(x) for x in chars]:
            raise ValueError("inventory codepoints")
        if row.get("UTF8_sha256") != sha(chars.encode("utf-8")) or not row.get("provenance"):
            raise ValueError("inventory provenance/hash")
    if not isinstance(compact, dict) or not isinstance(compact.get("hypotheses"), list):
        raise ValueError("hypothesis packet schema")
    if compact.get("inventories") != inventory_rows:
        raise ValueError("repeated inventories differ")
    hypotheses = compact["hypotheses"]
    ids, group_texts = set(), set()
    counts = {aid: 0 for aid in ALPHABETS}
    for h in hypotheses:
        if not isinstance(h, dict) or not isinstance(h.get("id"), str) or h["id"] in ids:
            raise ValueError("hypothesis IDs")
        ids.add(h["id"])
        if h.get("group") not in GROUPS:
            raise ValueError("group")
        capacity = 24 if h["group"] == "G24" else 20
        if h.get("members") != list(GROUPS[h["group"]]) or not integer(h.get("canonical_start")) or h["canonical_start"] != 1:
            raise ValueError("members/frame")
        text = h.get("text")
        if not isinstance(text, str) or not text:
            raise ValueError("source text")
        if not integer(h.get("length")) or h["length"] != len(text):
            raise ValueError("integer character count")
        if not integer(h.get("capacity")) or h["capacity"] != capacity or len(text) > capacity:
            raise ValueError("source capacity")
        if h.get("UTF8_sha256") != sha(text.encode("utf-8")):
            raise ValueError("source text hash")
        identity = (h["group"], text)
        if identity in group_texts:
            raise ValueError("duplicate group/text")
        group_texts.add(identity)
        if not isinstance(h.get("origins"), list) or not h["origins"]:
            raise ValueError("origins")
        if h.get("provenance_class") not in ("SOURCED", "GENERATED_GUESS"):
            raise ValueError("provenance class")
        if type(h.get("shorter_than_group_capacity")) is not bool or h["shorter_than_group_capacity"] != (len(text) < capacity):
            raise ValueError("short-source preservation")
        eligible = [aid for aid, p in ALPHABETS.items() if set(text) <= set(p)]
        if h.get("eligible_inventory_ids") != eligible:
            raise ValueError("eligibility differs")
        missing = h.get("unsupported_by_inventory")
        if not isinstance(missing, dict) or not set(missing) <= set(ALPHABETS):
            raise ValueError("unsupported inventories")
        for aid, p in ALPHABETS.items():
            if not isinstance(missing.get(aid, []), list) or set(missing.get(aid, [])) != set(text)-set(p):
                raise ValueError("unsupported characters")
        for aid in eligible:
            counts[aid] += 1
    return hypotheses, counts
def packet_hypotheses(root):
    directory = root / "results/small_plaintext_cribs_20261012"
    if set(PACKET_PINS) != {"COMPACT_PREFIXES.json", "ALPHABETS.json", "RESULT.json",
                            "INPUTS.json", "MANIFEST.json"}:
        raise ValueError("root packet pins not finalized")
    for filename, expected in PACKET_PINS.items():
        require_pin(directory / filename, expected)
    compact = load_json(directory / "COMPACT_PREFIXES.json")
    alphabets = load_json(directory / "ALPHABETS.json")
    hypotheses, counts = validate_packets(compact, alphabets)
    if len(hypotheses) != 219 or counts != {"EN27": 99, "FI30": 145, "EN31": 130, "FI34": 188}:
        raise ValueError("declared source counts differ")
    return hypotheses, counts
def parser_controls():
    inventories = [{"id": aid, "characters": p, "size": len(p),
                    "codepoints": ["U+%04X" % ord(x) for x in p],
                    "UTF8_sha256": sha(p.encode("utf-8")), "provenance": "literal control inventory"}
                   for aid, p in ALPHABETS.items()]
    text = "ABBA"
    h = {"id": "CONTROL001", "group": "G24", "capacity": 24,
         "members": list(GROUPS["G24"]), "canonical_start": 1, "text": text,
         "length": len(text), "UTF8_sha256": sha(text.encode("utf-8")),
         "origins": [{"id": "synthetic"}], "eligible_inventory_ids": list(ALPHABETS),
         "unsupported_by_inventory": {aid: [] for aid in ALPHABETS},
         "shorter_than_group_capacity": True, "provenance_class": "GENERATED_GUESS"}
    packet = {"inventories": inventories, "hypotheses": [h]}
    rows = []
    validate_packets(packet, {"inventories": inventories})
    rows.append({"name": "exact_contract_character_count_valid", "status": "PASS"})
    for field, value in (("length", True), ("length", 5), ("text", "ABBA?"),
                         ("canonical_start", 16), ("capacity", 20)):
        wrong = json.loads(json.dumps(packet))
        wrong["hypotheses"][0][field] = value
        try:
            validate_packets(wrong, {"inventories": inventories})
        except ValueError:
            rows.append({"name": "reject_contract_" + field + "_" + repr(value), "status": "PASS"})
        else:
            raise AssertionError("parser accepted bad contract")
    sparse = json.loads(json.dumps(packet))
    sparse["hypotheses"][0]["unsupported_by_inventory"] = {}
    validate_packets(sparse, {"inventories": inventories})
    rows.append({"name": "sparse_empty_unsupported_map", "status": "PASS"})
    item = sparse["hypotheses"][0]
    item["text"] = "\u00c4BBA"
    item["UTF8_sha256"] = sha(item["text"].encode("utf-8"))
    item["eligible_inventory_ids"] = ["FI30", "FI34"]
    item["unsupported_by_inventory"] = {"EN27": ["\u00c4"], "EN31": ["\u00c4"]}
    validate_packets(sparse, {"inventories": inventories})
    rows.append({"name": "sparse_exact_nonempty_unsupported_map", "status": "PASS"})
    del item["unsupported_by_inventory"]["EN31"]
    try:
        validate_packets(sparse, {"inventories": inventories})
    except ValueError:
        rows.append({"name": "reject_missing_nonempty_unsupported_entry", "status": "PASS"})
    else:
        raise AssertionError("missing unsupported entry accepted")
    return rows
def run_final_controls(out):
    result = run_controls(out)
    extra = parser_controls()
    result["checks"].extend(extra)
    result["check_count"] += len(extra)
    dump(out / "CONTROLS.json", result)
    print(json.dumps({"final_controls": "PASS", "check_count": result["check_count"],
                      "exact_keys": 4, "exact_fulltexts": 4, "canonical_reads": 0,
                      "source_pin": result["source_pin"]}))
def run_prepare(root, out):
    controls_saved = load_json(out / "CONTROLS.json")
    source_pin = pin(Path(__file__))
    if controls_saved["status"] != "PASS" or controls_saved["source_pin"]["sha256"] != source_pin["sha256"]:

        raise ValueError("source not held from final controls")
    hypotheses, counts = packet_hypotheses(root)
    packet_dir = root / "results/small_plaintext_cribs_20261012"
    context_pins = {relative: pin(root / relative) for relative in CONTEXT}
    packet_pins = {filename: pin(packet_dir / filename) for filename in PACKET_PINS}
    inputs = {"source_pin": source_pin, "context_pins": context_pins, "packet_pins": packet_pins,
              "packet_ref": "results/small_plaintext_cribs_20261012/",
              "canonical_expected_pin": {"bytes": RAW_PIN[0], "sha256": RAW_PIN[1]},
              "canonical_reads": 0, "all_nine_previously_exposed": True,
              "dependencies": "Python standard library; no external packages; no random seed"}
    dump(out / "INPUTS.json", inputs)
    result = {"status": "READY_WAIT_ROOT_LAUNCH", "hypotheses": len(hypotheses), "eligible": counts,
              "supported_pairs": sum(counts.values()), "nominal_pairs": len(hypotheses)*len(ALPHABETS),
              "a2_82_branches": 81, "a1": "prior static interval preclusion; zero new Eye credit",
              "source_unidentified_pairs": sum(basis_pair([ALPHABETS[aid].index(x) for x in h["text"]]) is None
                                               for h in hypotheses for aid in h["eligible_inventory_ids"]),
              "source_pin": source_pin, "canonical_reads": 0}
    dump(out / "PREPARE.json", result)
    print(json.dumps(result))
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("controls", "prepare", "actual"), required=True)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.mode == "controls":
        run_final_controls(args.out)
    else:
        if args.root is None:
            parser.error("--root required")
        (run_prepare if args.mode == "prepare" else run_actual)(args.root, args.out)

