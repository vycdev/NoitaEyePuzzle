#!/usr/bin/env python3
"""Deterministic crib-identification of reversible degree1..5 F83 masks.
Only fixed supplied-word books; no optimizer, unknown book entries or key fill.
"""
import argparse
from collections import Counter, defaultdict, deque
import gzip
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import unicodedata

SCRIPT = "scripts/tier1_crib_lfsr_mask83.py"
OUTDIR = "results/tier1_crib_lfsr_mask83_20261011"
REG = "results/plaintext_alphabets_20261011/ALPHABETS.json"
SUPPLEMENT = "results/tier1_base83_alphabet_bodies_20261011/ALPHABETS.json"
SOC = "results/sourced_opening_cribs_20261011/COMPACT_PREFIXES.json"
KOC = "results/kalevala_opening_cribs_20261011/COMPACT_PREFIXES.json"
EYE = "data/derived/messages.json"
Q = "results/tier1_crib_quagmire83_20261011/"
G = "results/tier1_crib_gromark83_20261011/"
INPUT_NAMES = ("AGENTS.md", "notes/SOLVE_GOAL.md", "notes/IDEAS.md", "notes/CRIB_ATTACK_PLAN.md",
               "notes/PLAINTEXT_ALPHABETS.md", "data/research-map.json", REG, SUPPLEMENT, SOC, KOC,
               "scripts/tier1_crib_quagmire83.py", Q + "RESULT.json", Q + "INPUTS.json",
               "scripts/tier1_crib_gromark83.py", G + "RESULT.json", G + "INPUTS.json")
PINS = {REG: "1d3e180b00852c056a314abb6431c407e4e3c6ff82cda9723c124fa0538e80f0",
        SUPPLEMENT: "ba593168eba45ac01b1f237abdf127a46142bd63d3d393ffa1416f83c382f027",
        SOC: "ae204ee096a17b2f1dd6d189760c31eae837aacc689a95c27aa9c2d198692298",
        KOC: "2f71b698ca92f38da6f5b78d8241a3a7b5331dce160fd9ee6fd23a994a70ab34",
        EYE: "b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08"}
WORDS = ("LUMIKKI", "KOLMISILMÄ", "NOITA", "SAMPO", "KALEVALA", "VÄINÄMÖINEN", "ILMARINEN", "LOUHI")
GROUPS = {"G24": {"capacity": 24, "members": ["E1", "W1", "E2"]},
          "G20": {"capacity": 20, "members": ["E4", "W4", "E5"]}}
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
IDS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LENGTHS = (99, 103, 118, 102, 137, 124, 119, 120, 114)
FRAME = "c0_metadata_c1_text_event0_header15_body_clock15_carried_common_reset"
RULE = {
    "fixed_catalog": "Original29 P83 plus independently registered P83-030, exact orders immutable; no new text/alphabet/word/frame.",
    "book": "C=stableunique(exact NFC-uppercase word+ordered P). Unsupported word/crib characters stay unsupported.",
    "encoder": "y[t]=c[t+1]=index_P(C[(index_P(p[t])+h[t])mod83])",
    "mask": "h[t]=sum(a[j-1]*h[t-j],j=1..d)mod83,t>=d; d1..5; last tap!=0. Firstd seed residues and all taps identify the entire sequence.",
    "inverse": "p[t]=P[(index_C(P[y[t]])-h[t])mod83]",
    "state_inverse": "Given h[t-d+1]..h[t], recover h[t-d]=(h[t]-sum(a[j-1]*h[t-j],j1..d-1))/a[d-1] mod83.",
    "identification": "Crib residual h=index_C(P[y])-index_P(crib). Equation row at t>=d is [h[t-1],...,h[t-d]],rhs=h[t]. Sequential modular elimination retains earliest independent row basis. No missing coefficients guessed.",
    "consistency": "All equations are scanned if unaliased; rank-deficient inconsistent systems contradict, consistent rank gaps stay UNIDENTIFIED. Full rank taps are checked on every equation in every shared-prefix member. Require a nonbasis equation.",
    "minimality": "Only claim minimal complete reversible key when d0 and every smaller degree contradict (including exact prior contradiction). A smaller rank/nonbasis/last-tap-zero gap blocks minimality; preserve separate scope. Larger complete keys with an identified smaller key are not new minimal keys.",
    "degree0": "All-zero residual mask is a static-book/period1 alias, outside new d1..5 trial credit. Nonzero residual gives degree0 contradiction. No arbitrary constant added.",
    "last_tap_zero": "Identified last-tap0 masks are OUTSIDE_LAST_TAP_ZERO; not patched, shortened or claimed reversible.",
    "framing": FRAME,
    "ending": "Ordinary one-character substitution for every length including empty/singleton; no padding/drop. Text clock0 at c1, header text0..14, body begins clock15/c16, same mask carried and complete key reset per message.",
    "cribs": "Exact SOC38/GEN8 each in G24/G20 plus group-specific KOC288;380 group hypotheses. G03/G04 G20 overcapacity not trimmed. Source/case/IDs preserved unchanged.",
    "prior_periodic_alias": "After earliest full-rank basis identifies complete taps/seed, an exact return of the entire d-residue state within L1..10 proves an infinite periodic mask. Prior identical fixed-P/word/book/crib/group/frame Quagmire periodL contradiction can be reused before remaining checks, zero NEW hypothesis credit. Actual basis/elimination work is still counted. A repeating finite prefix is insufficient.",
    "alias_coverage": "Prior Quagmire receipt covers original P001..029/8 exact words/current380 windows/L1..10 and all eligible contradictions. P030 is not prior-covered; all existing P030 cribs are unsupported. Old214-book affine/rotation/Gromark audit is reused, not repeated.",
    "Gromark_scope": "Old Quagmire receipt states0 same-P word-book rotations to Gromark among214 supported original books. Thus no same-book Gromark preclusion in eligible actual rows. Merely matching taps or a finite prefix is not a decoder alias. Synthetic exact same-book Gromark control tests recurrence equivalence only.",
    "key_cache": "Complete key identity retains ordered P, ordered C,degree,taps,firstd,frame. Different crib constraints remain different hypothesis checks even if derived complete keys are equal. No cross-P/finite-prefix aliases.",
    "success": "Complete crib compatibility is CRIB_HIT only, not SIGNAL. Only actual coherent uncribbed Finnish/English plus ordinary from-text re-encryption promotes. No no-repeat/isomorph/mod101/author or novelty claim.",
    "limits": "Allnine exposed; deterministic exploratory Tier1, not blind validation. No old-code import/execution, source fetch, fitted book/solver, optimization, null, scorer, pvalue, reviewer, freeze or map entry. New supplied words0.",
    "accounting": "Nominal degree rows, actual basis/equation work, prior-reused rows, NEW distinct full-crib hypothesis checks and unique derived-key computations are separate. Shared three-member prefixes duplicate constraints, not independent evidence.",
    "classification_priority": "CAPACITY_SKIP then WORD_UNSUPPORTED then CRIB_UNSUPPORTED. Orthogonal missing word/crib flags retained. Eligible per-degree dispositions explicitly recorded.",
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def pin(p):
    b = p.read_bytes()
    return {"bytes": len(b), "sha256": sha(b)}


def save(p, v):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(v, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def unique(s):
    return "".join(dict.fromkeys(s))


def book(P, word):
    missing = sorted(set(word) - set(P))
    assert word == unicodedata.normalize("NFC", word) == word.upper()
    if missing:
        return {"supported": False, "word": word, "P": P, "missing": missing}
    C = unique(word + P)
    assert len(C) == len(set(C)) == 83 and set(C) == set(P)
    g = [P.index(ch) for ch in C]
    inverse = [None] * 83
    for i, value in enumerate(g):
        inverse[value] = i
    return {"supported": True, "word": word, "P": P, "C": C, "g": g, "g_inverse": inverse}


def expand(taps, seed, n):
    d = len(taps)
    assert d == len(seed) and 1 <= d <= 5
    h = list(seed[:n])
    while len(h) < n:
        t = len(h)
        h.append(sum(taps[j-1] * h[t-j] for j in range(1, d+1)) % 83)
    return h


def deque_expand(taps, seed, n):
    q = deque(seed)
    h = list(seed[:n])
    while len(h) < n:
        x = sum(a * v for a, v in zip(taps, reversed(q))) % 83
        q.popleft()
        q.append(x)
        h.append(x)
    return h


def previous_state(taps, state):
    d = len(taps)
    assert taps[-1] != 0
    newest = state[-1]
    rest = sum(taps[j-1] * state[d-1-j] for j in range(1, d)) % 83
    oldest = (newest - rest) * pow(taps[-1], -1, 83) % 83
    return [oldest] + list(state[:-1])


def state_period(taps, seed, cap=10):
    initial = list(seed)
    state = list(seed)
    for L in range(1, cap+1):
        following = sum(a * x for a, x in zip(taps, reversed(state))) % 83
        state = state[1:] + [following]
        if state == initial:
            return L
    return None


def linear_basis(h, d, stop_full=True):
    pivots = {}
    basis = []
    witnesses = []
    examined = 0
    for t in range(d, len(h)):
        row = [h[t-j] for j in range(1, d+1)]
        rhs = h[t]
        original = row[:]
        for col, (b, v) in sorted(pivots.items()):
            factor = row[col]
            if factor:
                row = [(x-factor*y) % 83 for x, y in zip(row, b)]
                rhs = (rhs-factor*v) % 83
        examined += 1
        pivot = next((j for j, x in enumerate(row) if x), None)
        if pivot is None:
            if rhs:
                witnesses.append({"t": t, "row": original, "rhs": h[t], "reduced_rhs": rhs})
        else:
            inv = pow(row[pivot], -1, 83)
            normalized = [x*inv % 83 for x in row]
            normalized_rhs = rhs*inv % 83
            pivots[pivot] = (normalized, normalized_rhs)
            basis.append({"t": t, "cipher_index": t+1, "row": original, "rhs": h[t],
                          "pivot_column": pivot, "normalized_row": normalized, "normalized_rhs": normalized_rhs})
        if len(pivots) == d and stop_full:
            break
    taps = None
    if len(pivots) == d:
        taps = [0] * d
        for col, (row, rhs) in sorted(pivots.items(), reverse=True):
            taps[col] = (rhs-sum(row[j]*taps[j] for j in range(col+1, d))) % 83
    return {"rank": len(pivots), "basis": basis, "basis_search_equations_examined": examined,
            "early_augmented_contradictions": witnesses, "taps": taps}


def oracle_solve(h, d):
    """Independent full-matrix Gauss-Jordan oracle, controls only."""
    matrix = [[h[t-j] for j in range(1, d+1)] + [h[t]] for t in range(d, len(h))]
    row = 0
    cols = []
    for col in range(d):
        pivot = next((i for i in range(row, len(matrix)) if matrix[i][col]), None)
        if pivot is None:
            continue
        matrix[row], matrix[pivot] = matrix[pivot], matrix[row]
        inv = pow(matrix[row][col], -1, 83)
        matrix[row] = [x*inv % 83 for x in matrix[row]]
        for i in range(len(matrix)):
            if i != row:
                k = matrix[i][col]
                matrix[i] = [(a-k*b) % 83 for a, b in zip(matrix[i], matrix[row])]
        cols.append(col)
        row += 1
    inconsistent = any(not any(r[:d]) and r[-1] for r in matrix)
    taps = None
    if row == d and not inconsistent:
        taps = [0] * d
        for i, col in enumerate(cols):
            taps[col] = matrix[i][-1]
    return {"rank": row, "inconsistent": inconsistent, "taps": taps}


def identify(h, d, prior_covered=False):
    available = max(0, len(h)-d)
    basis = linear_basis(h, d)
    row = {"degree": d, "seed": list(h[:d]), **basis,
           "available_equations": available, "available_nonbasis_equations": max(0, available-basis["rank"]),
           "remaining_equations_evaluated": 0, "whole_equations_evaluated": 0,
           "new_whole_crib_hypothesis_credit": 0, "prior_alias_period": None,
           "all_contradictions": [], "first_witness": None}
    taps = basis["taps"]
    if taps is not None and taps[-1] != 0:
        period = state_period(taps, h[:d])
        row["whole_state_period_at_most10"] = period
        if prior_covered and period:
            row["class"] = "PRIOR_QUAGMIRE_CONTRADICTION"
            row["prior_alias_period"] = period
            row["prior_candidate_periodic_key"] = expand(taps, h[:d], period)
            row["remaining_equations_skipped_after_complete_alias"] = available-basis["basis_search_equations_examined"]
            row["prior_reuse_scope"] = "Same P/book/word/current exact crib/group/frame; whole-state return proves infinite periodic mask; prior periodL tuple contradicts all compatible masks. Basis work actually performed,0 NEW hypothesis credit."
            return row
    row["new_whole_crib_hypothesis_credit"] = 1
    if taps is None:
        # Full rank was not reached: linear_basis scanned every equation.
        row["whole_equations_evaluated"] = basis["basis_search_equations_examined"]
        row["all_contradictions"] = basis["early_augmented_contradictions"]
        row["first_witness"] = row["all_contradictions"][0] if row["all_contradictions"] else None
        row["class"] = "CONTRADICTION" if row["first_witness"] else "UNIDENTIFIED_RANK"
        return row
    predicted = expand(taps, h[:d], len(h))
    for t in range(d, len(h)):
        expected = sum(a*h[t-j] for j, a in enumerate(taps, 1)) % 83
        if h[t] != expected or h[t] != predicted[t]:
            row["all_contradictions"].append({"t": t, "cipher_index": t+1, "observed": h[t],
                                             "local_expected": expected, "seed_expected": predicted[t]})
    row["whole_equations_evaluated"] = available
    row["remaining_equations_evaluated"] = available-basis["basis_search_equations_examined"]
    row["first_witness"] = row["all_contradictions"][0] if row["all_contradictions"] else None
    if row["first_witness"]:
        row["class"] = "CONTRADICTION"
    elif available-basis["rank"] < 1:
        row["class"] = "UNIDENTIFIED_NO_NONBASIS"
    elif taps[-1] == 0:
        row["class"] = "OUTSIDE_LAST_TAP_ZERO"
    else:
        row["class"] = "COMPLETE_REVERSIBLE"
    return row


def residuals(P, inverse, text, values):
    return [(inverse[c]-P.index(ch)) % 83 for ch, c in zip(text, values)]


def encode(P, C, taps, seed, text, offset=0):
    h = expand(taps, seed, offset+len(text))[offset:]
    return [P.index(C[(P.index(ch)+k) % 83]) for ch, k in zip(text, h)]


def decode(P, C, taps, seed, values, offset=0):
    h = expand(taps, seed, offset+len(values))[offset:]
    return "".join(P[(C.index(P[c])-k) % 83] for c, k in zip(values, h))


def controls(alphas):
    byid = {a["id"]: a["characters"] for a in alphas}
    specs = (("P83-015", "NOITA", [2], [7], "WELCOME TO THE WORLD. EVERY POSITION MATTERS."),
             ("P83-016", "VÄINÄMÖINEN", [3,82], [0,5], "HYVÄÄ PÄIVÄÄ, ETSIJÄ. TÄMÄ TEKSTI JATKUU RAJAN YLI."),
             ("P83-025", "KALEVALA", [0,7,1], [0,0,11], "WELCOME TO THE WORLD. KEEP 0123456789 IN ORDER."),
             ("P83-011", "LOUHI", [2,0,5,82,3], [0,0,0,0,17], "HYVÄÄ PÄIVÄÄ, ETSIJÄ. HELLO, ETSIJÄ! END."))
    fixtures = []
    for number, (aid, word, taps, seed, text) in enumerate(specs, 1):
        P = byid[aid]
        b = book(P, word)
        assert b["supported"] and set(text) <= set(P)
        C, d = b["C"], len(taps)
        h = expand(taps, seed, len(text))
        assert h == deque_expand(taps, seed, len(text))
        values = encode(P, C, taps, seed, text)
        independent = [b["g"][(P.index(ch)+k) % 83] for ch, k in zip(text, deque_expand(taps, seed, len(text)))]
        assert values == independent and decode(P, C, taps, seed, values) == text
        known = residuals(P, b["g_inverse"], text[:20], values[:20])
        assert known == h[:20]
        got = identify(known, d)
        assert got["class"] == "COMPLETE_REVERSIBLE" and got["taps"] == taps and got["seed"] == seed
        oracle = oracle_solve(known, d)
        assert oracle == {"rank": d, "inconsistent": False, "taps": taps}
        smaller = [identify(known, degree)["class"] for degree in range(1, d)]
        assert all(s == "CONTRADICTION" for s in smaller)
        assert any(known)  # degree0 contradicts.
        full = decode(P, C, got["taps"], got["seed"], values)
        assert full == text and encode(P, C, taps, seed, full) == values
        assert decode(P, C, taps, seed, values[:15]) + decode(P, C, taps, seed, values[15:], 15) == text
        assert encode(P, C, taps, seed, text[15:], 15) == values[15:]
        for t in range(d, len(h)):
            assert previous_state(taps, h[t-d+1:t+1]) == h[t-d:t]
        for n in (0,1,2,4,5,6,14,15,16,19,20,21,len(text)):
            assert decode(P, C, taps, seed, encode(P, C, taps, seed, text[:n])) == text[:n]
        for offset in (0,1,5,15,81):
            assert decode(P, C, taps, seed, encode(P, C, taps, seed, P, offset), offset) == P
        corrupted = known[:]
        corrupted[-1] = (corrupted[-1]+1) % 83
        rejection = identify(corrupted, d)
        assert rejection["class"] == "CONTRADICTION" and rejection["whole_equations_evaluated"] == 20-d
        assert oracle_solve(corrupted, d)["inconsistent"]
        assert residuals(P, b["g_inverse"], text[:20], ([0]+values)[1:21]) == known
        assert residuals(P, b["g_inverse"], text[:20], ([82]+values)[1:21]) == known
        assert [encode(P, C, taps, seed, text) for _ in range(9)] == [values]*9
        fixtures.append({"id": "FRESH-%02d" % number, "alphabet_id": aid, "word": word, "P": P, "C": C,
                        "degree": d, "taps": taps, "seed": seed, "exact_fulltext": text, "values": values,
                        "identified": got, "smaller_degree_classes": smaller, "corruption": rejection,
                        "exact_key_and_fulltext": True, "ordinary_header_body_carried_reencoding": True})
    rank_gap = identify([0,0,0,0], 5)
    assert rank_gap["class"] == "UNIDENTIFIED_RANK" and rank_gap["taps"] is None
    zero = identify([0]*20, 3)
    assert zero["class"] == "UNIDENTIFIED_RANK" and zero["taps"] is None
    last0 = identify(expand([0], [7], 20), 1)
    assert last0["class"] == "OUTSIDE_LAST_TAP_ZERO"
    no_extra = identify([7,14], 1)
    assert no_extra["class"] == "UNIDENTIFIED_NO_NONBASIS"
    periodic = expand([0,1], [7,11], 20)
    period_identified = identify(periodic, 2, True)
    assert period_identified["class"] == "PRIOR_QUAGMIRE_CONTRADICTION"
    assert period_identified["prior_alias_period"] == 2 and period_identified["new_whole_crib_hypothesis_credit"] == 0
    assert period_identified["remaining_equations_evaluated"] == 0
    assert state_period([1,1], [1,1]) is None  # repeating first2 is insufficient.
    gromark_taps, gromark_seed = [0,0,0,1,1], [1,2,3,4,5]
    h = expand(gromark_taps, gromark_seed, 40)
    assert all(h[t] == (h[t-5]+h[t-4]) % 83 for t in range(5, len(h)))
    assert identify(h[:24], 5)["taps"] == gromark_taps
    return {"status": "PASS_BEFORE_CANONICAL", "four_exact_identified_keys_fulltexts": 4, "controls": fixtures,
            "independent_full_matrix_oracle": True, "independent_deque_encoder_and_inverse": True,
            "all83_rank_roundtrips": 4*5*83, "boundary_roundtrips": 4*13,
            "backward_state_inverse_checks": sum(len(f["exact_fulltext"])-f["degree"] for f in fixtures),
            "rank_gap": rank_gap, "all_zero_rank_gap": zero, "last_tap_zero": last0,
            "no_nonbasis": no_extra, "exact_state_period_prior_alias": period_identified,
            "finite_prefix_period_is_not_alias": True, "same_book_Gromark_recurrence_control": True,
            "actual_inputs": False, "seeds": "Exactly recorded explicit taps/seed/fulltexts; no PRNG or tuning"}


def load_inputs(root):
    raw = {name: (root/name).read_bytes() for name in INPUT_NAMES}
    for name in (REG, SUPPLEMENT, SOC, KOC):
        assert sha(raw[name]) == PINS[name]
    alphabets = json.loads(raw[REG])["alphabets"] + json.loads(raw[SUPPLEMENT])["alphabets"]
    assert len(alphabets) == 30 and len({a["characters"] for a in alphabets}) == 30
    for a in alphabets:
        P = a["characters"]
        assert len(P) == len(set(P)) == 83
        assert a["codepoints"] == ["U+%04X" % ord(ch) for ch in P]
        assert a["UTF8_sha256"] == sha(P.encode("utf-8"))
    cribs = []
    for family, name, count in (("SOC",SOC,38), ("KOC",KOC,288)):
        packet = json.loads(raw[name])
        assert len(packet["cribs"]) == count
        for r in packet["cribs"]:
            assert len(r["text"]) == r["length_codepoints"] and sha(r["text"].encode("utf-8")) == r["UTF8_sha256"]
            for group in ([r["group"]] if family == "KOC" else list(GROUPS)):
                cribs.append({"id": r["id"], "family": family, "group": group, "text": r["text"], "source": r})
    table = raw["notes/CRIB_ATTACK_PLAN.md"].decode("utf-8")
    matches = re.findall(r"^\| (G0[1-8]) \| [^|]* \| (.*?) \| (\d+) \| GENERATED GUESS \|\s*$", table, re.M)
    assert len(matches) == 8
    for cid, text, length in matches:
        assert len(text) == int(length)
        for group in GROUPS:
            cribs.append({"id": cid, "family": "GEN", "group": group, "text": text,
                          "source": {"id": cid, "text": text, "status": "Existing unchanged generated guess"}})
    assert len(cribs) == 380
    q = json.loads(raw[Q+"RESULT.json"])
    qi = json.loads(raw[Q+"INPUTS.json"])
    g = json.loads(raw[G+"RESULT.json"])
    assert q["status"] == "NOTHING" and q["counts"]["CONTRADICTION"] == 347320
    assert q["counts"]["unique_complete_semantic_keys"] == 0
    assert qi["literal_words"] == list(WORDS) and qi["mask_lengths"] == list(range(1,11))
    assert q["source"]["sha256"] == sha(raw["scripts/tier1_crib_quagmire83.py"])
    assert g["source"]["sha256"] == sha(raw["scripts/tier1_crib_gromark83.py"])
    assert g["status"] == "NOTHING" and g["unique_complete_compatible_keys"] == 0
    assert q["Eye_pin"]["sha256"] == PINS[EYE]
    audit = q["book_alias_affine_audit"]
    assert audit["supported_books"] == 214 and not audit["affine_books"] and not audit["word_book_rotation_aliases"] and not audit["gromark_book_rotation_only_matches"]
    priorpins = {p["path"]: p["sha256"] for p in qi["metadata_inputs"]}
    for name in (REG,SOC,KOC,"notes/CRIB_ATTACK_PLAN.md"):
        assert priorpins[name] == sha(raw[name]), "Prior alias coverage requires exact unchanged source input"
    books = [{"alphabet_id": a["id"], **book(a["characters"], word)} for a in alphabets for word in WORDS]
    return raw, alphabets, cribs, books, audit


def manifest(out):
    records = [{"path": p.relative_to(out).as_posix(), **pin(p)} for p in sorted((out/"generated").rglob("*")) if p.is_file()]
    save(out/"MANIFEST.json", {"schema": "raw_sha256_size_manifest_v1", "artifacts": records,
                              "dependencies": "Python3.11+ standard library only", "seeds": "None; explicit controls"})


def prepare(root, work, out):
    assert not (out/"INPUTS.json").exists()
    raw, alphabets, cribs, books, audit = load_inputs(root)
    checked = controls(alphabets)
    gen = out/"generated"
    gen.mkdir(parents=True, exist_ok=True)
    source = (work/SCRIPT).read_bytes()
    (gen/"EXECUTED_SOURCE.py").write_bytes(source)
    inputpins = []
    for name, data in raw.items():
        p = gen/"inputs"/name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        inputpins.append({"path": name, "snapshot": p.relative_to(out).as_posix(), "bytes": len(data), "sha256": sha(data)})
    save(gen/"BOOKS.json", books)
    save(gen/"CRIBS.json", cribs)
    save(gen/"RULE.json", RULE)
    save(out/"CONTROLS.json", checked)
    save(out/"INPUTS.json", {"schema": "lfsr83_preparation_v1", "status": "PREPARED_BEFORE_CANONICAL",
         "source": {"path": SCRIPT, "bytes": len(source), "sha256": sha(source)}, "inputs": inputpins,
         "controls": pin(out/"CONTROLS.json"), "input_root": str(root), "rule": RULE,
         "prior_book_audit_reused_without_rerun": audit, "catalog_count": 30, "literal_words": WORDS,
         "crib_hypotheses": 380, "nominal_base_rows": 91200, "nominal_degree_rows": 456000,
         "canonical_expected": {"path": EYE, "sha256": PINS[EYE], "schema": "messages[name]['values']",
                                "names": NAMES, "aliases": IDS, "lengths": LENGTHS, "accessed": False},
         "preparation_incidents": [], "source_fetch_or_old_code_execution": False})
    save(out/"RESULT.json", {"status": "READY_BEFORE_CANONICAL", "actual_runs": 0, "source": pin(work/SCRIPT)})
    (out/".gitignore").write_text("generated/\n", encoding="utf-8", newline="\n")
    (out/"FRESH_REGEN.md").write_text(
        "Python3.11+ standard library only; no PRNG/optimizer/source fetch/old-code import or execution.\n\n"
        "```powershell\npython -X utf8 scripts/tier1_crib_lfsr_mask83.py prepare --input-root <EXACT_INPUT_REPOSITORY>\n"
        "python -X utf8 scripts/tier1_crib_lfsr_mask83.py run --input-root <EXACT_INPUT_REPOSITORY>\n```\n\n"
        "Prepare validates the fixed30 catalog/unchanged crib packets and prior alias coverage, then checks four recorded exact controls, snapshots source and only named inputs. "
        "Notify source/control milestone before one run. Canonical record['values'] only is opened after these guards. "
        "All hits retain full/header/body output with computed unread flags; actual reading must be recorded separately. "
        "Raw nominal, basis/equation work, exact prior reuse, NEW distinct hypothesis checks and unique complete-key computations stay separate. "
        "Rank gaps/last-tap-zero/minimality gaps are never filled or converted to exclusions. Bulk outputs stay ignored/generated and raw-pinned by manifest.\n",
        encoding="utf-8", newline="\n")
    manifest(out)
    print(json.dumps({"milestone": "FOUR_CONTROLS_PASS_BEFORE_CANONICAL", "source": pin(work/SCRIPT),
                      "controls": checked["status"], "catalog": 30, "nominal_degree_rows": 456000,
                      "prior_214_book_audit_reused": True}, ensure_ascii=False))


def guard(work, out):
    i = load(out/"INPUTS.json")
    assert pin(work/SCRIPT) == {k:i["source"][k] for k in ("bytes","sha256")}
    assert (work/SCRIPT).read_bytes() == (out/"generated/EXECUTED_SOURCE.py").read_bytes()
    assert pin(out/"CONTROLS.json") == i["controls"]
    assert load(out/"CONTROLS.json")["status"] == "PASS_BEFORE_CANONICAL"
    return i


def run(root, work, out):
    i = guard(work, out)
    assert load(out/"RESULT.json")["actual_runs"] == 0
    # Computational input bytes must match preparation. Context docs remain pinned snapshots.
    for p in i["inputs"]:
        if p["path"] in (REG,SUPPLEMENT,SOC,KOC,"notes/CRIB_ATTACK_PLAN.md",Q+"RESULT.json",Q+"INPUTS.json",G+"RESULT.json",G+"INPUTS.json"):
            assert pin(root/p["path"]) == {k:p[k] for k in ("bytes","sha256")}
    books = load(out/"generated/BOOKS.json")
    cribs = load(out/"generated/CRIBS.json")
    data = (root/EYE).read_bytes()  # First canonical access only after controls/pin guards.
    assert sha(data) == PINS[EYE]
    records = json.loads(data)["messages"]
    assert list(records) == list(NAMES)
    messages = {}
    for name, mid, length in zip(NAMES, IDS, LENGTHS):
        c = records[name]["values"]
        assert type(c) is list and len(c) == length and all(type(x) is int and 0 <= x < 83 for x in c)
        messages[mid] = c
    p = out/"generated/inputs"/EYE
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(data)
    for group in GROUPS.values():
        prefix = [messages[mid][1:1+group["capacity"]] for mid in group["members"]]
        assert all(x == prefix[0] for x in prefix)
    counts = Counter()
    by_family = defaultdict(Counter)
    summary = defaultdict(Counter)
    degree_totals = defaultdict(Counter)
    complete_hypothesis_ids = {}
    successful = {}
    binary = (out/"generated/TRIAL_ROWS.jsonl.gz").open("wb")
    archive = gzip.GzipFile(filename="", mode="wb", fileobj=binary, mtime=0)
    stream = io.TextIOWrapper(archive, encoding="utf-8", newline="\n")
    try:
        for b in books:
            aid, P, word = b["alphabet_id"], b["P"], b["word"]
            for crib in cribs:
                text, group, family = crib["text"], crib["group"], crib["family"]
                family_counts = by_family[family]
                s = summary[(aid,word,family)]
                counts["nominal_base_rows"] += 1
                family_counts["nominal_base_rows"] += 1
                s["nominal_base_rows"] += 1
                counts["nominal_degree_rows"] += 5
                family_counts["nominal_degree_rows"] += 5
                s["nominal_degree_rows"] += 5
                missing = [[t,ch] for t,ch in enumerate(text) if ch not in P]
                row = {"alphabet_id": aid, "word": word, "crib_id": crib["id"], "family": family,
                       "group": group, "crib_length": len(text), "source_locator": "generated/CRIBS.json",
                       "ordered_book_locator": "generated/BOOKS.json", "missing_word": b.get("missing", []),
                       "missing_crib_positions": missing, "degrees": []}
                counts["orthogonal_word_unsupported_base_rows"] += int(not b["supported"])
                counts["orthogonal_crib_unsupported_base_rows"] += int(bool(missing))
                if len(text) > GROUPS[group]["capacity"]:
                    row["class"] = "CAPACITY_SKIP"
                elif not b["supported"]:
                    row["class"] = "WORD_UNSUPPORTED"
                elif missing:
                    row["class"] = "CRIB_UNSUPPORTED"
                else:
                    counts["eligible_base_rows"] += 1
                    family_counts["eligible_base_rows"] += 1
                    s["eligible_base_rows"] += 1
                    h = residuals(P,b["g_inverse"],text,messages[GROUPS[group]["members"][0]][1:1+len(text)])
                    row["residuals"] = h
                    nonzero = [t for t,x in enumerate(h) if x]
                    zero_class = "CONTRADICTION" if nonzero else "STATIC_ZERO_PRIOR_ALIAS"
                    row["degree0"] = {"class":zero_class,"first_nonzero":nonzero[0] if nonzero else None,
                                      "checks_performed":len(h),"new_degree_hypothesis_credit":0}
                    counts["degree0_residual_positions_examined"] += len(h)
                    smaller = [zero_class]
                    for d in range(1,6):
                        dr = identify(h,d,prior_covered=aid != "P83-030")
                        original_class = dr["class"]
                        dr["member_constraints"] = []
                        if original_class == "PRIOR_QUAGMIRE_CONTRADICTION":
                            dr["prior_locator"] = {"receipt":Q+"RESULT.json","alphabet_id":aid,"word":word,
                                                   "family":family,"crib_id":crib["id"],"group":group,
                                                   "L":dr["prior_alias_period"],"frame":FRAME}
                            dr["member_equations_evaluated"] = 0
                            dr["member_checks_skipped_prior_reuse"] = True
                            counts["prior_reused_degree_rows_zero_new_credit"] += 1
                            family_counts["prior_reused_degree_rows_zero_new_credit"] += 1
                            s["prior_reused_degree_rows_zero_new_credit"] += 1
                        else:
                            counts["new_distinct_whole_crib_degree_hypothesis_checks"] += 1
                            family_counts["new_distinct_whole_crib_degree_hypothesis_checks"] += 1
                            s["new_distinct_whole_crib_degree_hypothesis_checks"] += 1
                            for mid in GROUPS[group]["members"]:
                                mh = residuals(P,b["g_inverse"],text,messages[mid][1:1+len(text)])
                                assert mh == h
                                if dr["taps"] is not None:
                                    taps = dr["taps"]
                                    prediction = expand(taps,h[:d],len(h))
                                    bad = [t for t in range(d,len(h)) if mh[t] != sum(a*mh[t-j] for j,a in enumerate(taps,1)) % 83 or mh[t] != prediction[t]]
                                    assert len(bad) == len(dr["all_contradictions"])
                                else:
                                    member = linear_basis(mh,d,stop_full=False)
                                    assert member["rank"] == dr["rank"]
                                    bad = [w["t"] for w in member["early_augmented_contradictions"]]
                                    assert bad == [w["t"] for w in dr["all_contradictions"]]
                                dr["member_constraints"].append({"message_id":mid,"equations_evaluated":len(h)-d,
                                                                 "contradiction_count":len(bad),"first_bad_t":bad[0] if bad else None})
                            dr["member_equations_evaluated"] = 3*(len(h)-d)
                        if dr["taps"] is not None:
                            identity = (P,b["C"],d,tuple(dr["taps"]),tuple(h[:d]),FRAME)
                            if identity not in complete_hypothesis_ids:
                                complete_hypothesis_ids[identity] = "LFSR83-ID-%06d" % (len(complete_hypothesis_ids)+1)
                                counts["unique_identified_tap_seed_hypothesis_computations"] += 1
                            else:
                                counts["identified_key_cache_alias_derivations"] += 1
                            dr["identified_key_id"] = complete_hypothesis_ids[identity]
                        if original_class == "COMPLETE_REVERSIBLE":
                            contradiction_classes = {"CONTRADICTION","PRIOR_QUAGMIRE_CONTRADICTION"}
                            if all(k in contradiction_classes for k in smaller):
                                dr["class"] = "MINIMAL_COMPLETE_CRIB_HIT"
                                identity = (P,b["C"],d,tuple(dr["taps"]),tuple(h[:d]),FRAME)
                                if identity not in successful:
                                    successful[identity] = {"key_id":complete_hypothesis_ids[identity],"alphabet_id":aid,
                                         "P":P,"C":b["C"],"degree":d,"taps":dr["taps"],"seed":h[:d],"frame":FRAME,"aliases":[]}
                                    print(json.dumps({"ALERT_COMPLETE_CRIB_HIT":successful[identity],"crib":crib["id"],"group":group},ensure_ascii=False),flush=True)
                                successful[identity]["aliases"].append({"word":word,"family":family,"crib_id":crib["id"],"group":group})
                            elif any(k in ("COMPLETE_REVERSIBLE","MINIMAL_COMPLETE_CRIB_HIT") for k in smaller):
                                dr["class"] = "COMPLETE_NONMINIMAL_ALIAS"
                            else:
                                dr["class"] = "COMPLETE_MINIMALITY_UNCLEAR"
                        smaller.append(dr["class"])
                        dr["smaller_degree_dispositions"] = smaller[:-1]
                        row["degrees"].append(dr)
                        for c in (counts,family_counts,s,degree_totals[d]):
                            c[dr["class"]] += 1
                            c["basis_search_equations_actually_examined"] += dr["basis_search_equations_examined"]
                            c["whole_equations_actually_evaluated"] += dr["whole_equations_evaluated"]
                            c["member_equations_actually_evaluated"] += dr["member_equations_evaluated"]
                            c["available_equations"] += dr["available_equations"]
                            c["prior_reused_remaining_equations_not_evaluated"] += dr.get("remaining_equations_skipped_after_complete_alias",0)
                    row["class"] = "ELIGIBLE_DEGREES_ASSESSED"
                if row["class"] != "ELIGIBLE_DEGREES_ASSESSED":
                    for c in (counts,family_counts,s):
                        c[row["class"]+"_base_rows"] += 1
                        c[row["class"]+"_degree_rows"] += 5
                stream.write(json.dumps(row,ensure_ascii=False,separators=(",",":"))+"\n")
            if word == WORDS[-1]:
                print(json.dumps({"progress":aid,"nominal_degree_rows":counts["nominal_degree_rows"],"minimal_crib_hits":len(successful)},ensure_ascii=False),flush=True)
    finally:
        stream.close()
        binary.close()
    assert counts["nominal_base_rows"] == 91200 and counts["nominal_degree_rows"] == 456000
    assert counts["new_distinct_whole_crib_degree_hypothesis_checks"] + counts["prior_reused_degree_rows_zero_new_credit"] == counts["eligible_base_rows"]*5
    outputs = []
    reencryption_checks = 0
    for key in successful.values():
        P,C,taps,seed = key["P"],key["C"],key["taps"],key["seed"]
        key_outputs = []
        for mid in IDS:
            c = messages[mid]
            full = decode(P,C,taps,seed,c[1:])
            header = decode(P,C,taps,seed,c[1:16])
            body = decode(P,C,taps,seed,c[16:],15)
            assert header+body == full
            assert encode(P,C,taps,seed,full) == c[1:]
            assert encode(P,C,taps,seed,header) == c[1:16]
            assert encode(P,C,taps,seed,body,15) == c[16:]
            reencryption_checks += 3
            key_outputs.append({"message_id":mid,"metadata_c0":c[0],"full":full,"header15":header,"body":body,
                                "computed_unread":True,"ordinary_from_text_full_header_body_reencoding":True})
        outputs.append({"key":key,"messages":key_outputs})
    save(out/"generated/COMPLETE_KEYS.json",list(successful.values()))
    save(out/"generated/PLAINTEXT_PACKET.json",{"status":"COMPUTED_UNREAD","keys":outputs,"original_computed_unread_flags_preserved":True})
    reading = {"status":"AWAITING_ACTUAL_READING" if outputs else "NO_OUTPUTS_TO_READ","actually_read_outputs":0,
               "unread_outputs":len(outputs)*27,"coherent_outputs":0,"full_header_body_output_count":len(outputs)*27}
    save(out/"READING.json",reading)
    summary_rows = [{"alphabet_id":a,"word":w,"family":f,**dict(c)} for (a,w,f),c in sorted(summary.items())]
    save(out/"SUMMARY.json",summary_rows)
    result = {"schema":"reversible_lfsr_mask83_crib_result_v1","status":"UNCLEAR_UNREAD_COMPLETE_HITS" if outputs else "NOTHING" if not any(counts[k] for k in ("UNIDENTIFIED_RANK","UNIDENTIFIED_NO_NONBASIS","COMPLETE_MINIMALITY_UNCLEAR")) else "UNCLEAR_IDENTIFICATION_GAPS",
        "actual_runs":1,"source":i["source"],"source_changes_after_canonical":"none","controls":"PASS_BEFORE_CANONICAL",
        "canonical":{"path":EYE,"bytes":len(data),"sha256":sha(data),"schema":"messages[name]['values']","schema_incidents":[]},
        "counts":dict(counts),"by_family":{f:dict(c) for f,c in by_family.items()},"by_degree":{d:dict(c) for d,c in degree_totals.items()},
        "unique_minimal_complete_compatible_keys":len(successful),"ordinary_from_text_reencryption_checks":reencryption_checks,
        "reading":reading,"rule":RULE,"prior_book_audit_reused_without_rerun":i["prior_book_audit_reused_without_rerun"],
        "new_supplied_words":0,"all_nine_historically_exposed":True,"Tier1_only":True,"no_optimizer_or_filled_entries":True,
        "bulk":{"rows":"generated/TRIAL_ROWS.jsonl.gz","keys":"generated/COMPLETE_KEYS.json","texts":"generated/PLAINTEXT_PACKET.json",
                "books":"generated/BOOKS.json","crib_origins":"generated/CRIBS.json","source":"generated/EXECUTED_SOURCE.py"}}
    save(out/"RESULT.json",result)
    table = ["# Fixed-book reversible degree1..5 F83 mask", "", "Nominal rows, actual basis work, prior reuse and NEW hypothesis checks are separate; group members duplicate shared evidence.", "",
       "| Alphabet | Word | Source | Nominal degrees | Eligible bases | New degree checks | Prior reuse | Contradiction | Rank gap | Last tap0 | Minimal hit | Basis equations | Whole equations | Member equations |",
       "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for s in summary_rows:
        table.append("| %s | %s | %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d |" %
            (s["alphabet_id"],s["word"],s["family"],s.get("nominal_degree_rows",0),s.get("eligible_base_rows",0),
             s.get("new_distinct_whole_crib_degree_hypothesis_checks",0),s.get("prior_reused_degree_rows_zero_new_credit",0),
             s.get("CONTRADICTION",0),s.get("UNIDENTIFIED_RANK",0),s.get("OUTSIDE_LAST_TAP_ZERO",0),
             s.get("MINIMAL_COMPLETE_CRIB_HIT",0),s.get("basis_search_equations_actually_examined",0),
             s.get("whole_equations_actually_evaluated",0),s.get("member_equations_actually_evaluated",0)))
    table += ["", "All complete row bases,taps,seeds,rank gaps,contradiction witnesses,prior locators,source/case aliases and full books live in manifest-pinned ignored generated artifacts.",
              "No actual output may be labelled coherent or negative merely because its imposed crib fits. Separate actual reading receipt required. No global family exclusion."]
    (out/"KEY_TRIAL_ROWS.md").write_text("\n".join(table)+"\n",encoding="utf-8",newline="\n")
    manifest(out)
    print(json.dumps({"milestone":"COMPUTATION_COMPLETE","status":result["status"],"counts":dict(counts),
                      "by_family":result["by_family"],"keys":len(successful),"outputs":len(outputs)*27},ensure_ascii=False),flush=True)


def main():
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("prepare","run"))
    parser.add_argument("--input-root",required=True)
    args = parser.parse_args()
    work = Path(__file__).resolve().parent.parent
    out = work/OUTDIR
    if args.mode == "prepare":
        prepare(Path(args.input_root).resolve(),work,out)
    else:
        run(Path(args.input_root).resolve(),work,out)


if __name__ == "__main__":
    main()
