"""Compare frozen Noita selectors on held-out and truth-removed practice pools."""
from collections import Counter
from dataclasses import replace

from sf1419_common import (
    FLOOR, MIN_CORRECT, TOTAL, UNAVAILABLE, decide, load, np, replay, returns,
)
from sf1419_pools import pools
from sf1419_run import hard_negatives, removed
from sf1422_pools import bankexact, banks, clause38, w4index
from sf1422_run import OLD, RESULT, ROOT, RULES, checkpoint, published, rule_pins, save


def identity(row):
    return row["cohort"], row["case"], row["cutoff"]


def relevant(grades):
    return {rule: grades[rule] for rule in RULES}


def held_inventory(pool):
    # Historical references can differ in key representation from a supplied-row
    # control. Validate the plant under the puzzle law and require every selected
    # witness to satisfy the specific packet, including its supplied key entries.
    targets = []
    if pool.truth is not None:
        reference_packet = {k: v for k, v in pool.packet.items() if k not in ("q", "T")}
        truth = replay(pool.truth, reference_packet, pool.family, pool.groups)
        known = np.frombuffer(truth, np.uint8)
        for cert in pool.rows:
            cert.correct = int(np.count_nonzero(np.frombuffer(cert.text, np.uint8) == known))
            if cert.correct >= MIN_CORRECT:
                targets.append(cert)
    present = False
    for cert in targets:
        try:
            present = replay(cert.witness, pool.packet, pool.family, pool.groups) == cert.text
        except (AssertionError, ValueError):
            continue
        if present:
            break
    return dict(cohort=pool.cohort, case=pool.tag, cutoff=pool.cutoff, language=pool.language,
                known=pool.known, family=pool.family, null=pool.null, certificates=pool.count,
                witnesses=pool.retained, truth_present=present,
                best_saved=max((cert.correct for cert in pool.rows if cert.correct is not None), default=None),
                source=pool.source)


def score_pool(pool, *, held_out=False):
    row = held_inventory(pool) if held_out else pool.info()
    row["known_fraction"] = f'{row["known"]}/{TOTAL}'
    if pool.rows is None:
        row["grades"] = {rule: dict(status=UNAVAILABLE) for rule in RULES}
        return row
    choices, _ = decide(pool.rows, pool.packet, first=False)
    row["grades"] = returns(relevant(choices), pool.packet, pool.family, pool.groups)
    if row["truth_present"]:
        if pool.count == pool.retained:
            survivor = [cert for cert in pool.rows if cert.correct < MIN_CORRECT]
            control, _ = decide(survivor, pool.packet, first=False)
        else:
            control, _ = removed(pool)
        row["truth_removed"] = returns(relevant(control), pool.packet, pool.family, pool.groups)
        row["removed_witnesses"] = sum((cert.correct or 0) >= MIN_CORRECT for cert in pool.rows)
        if not resolved(row["truth_removed"]):
            row["reason"] = missing_reason(pool)
    elif pool.count and row["truth_present"] is None and not pool.null:
        row["truth_removed"] = {rule: dict(status=UNAVAILABLE) for rule in RULES}
        row["reason"] = missing_reason(pool)
    return row


def missing_reason(pool):
    absent = [cert for cert in pool.rows if cert.witness is None]
    return dict(
        explanation="Saved score and hash metadata alone do not determine which missing witnesses "
                    "survive the accuracy deletion or their consensus distances and worst-message scores.",
        absent_witnesses=len(absent),
        absent_at_readability_floor=sum(cert.four >= FLOOR for cert in absent),
        retained_below_98=sum(cert.correct is not None and cert.correct < MIN_CORRECT for cert in pool.rows),
        best_missing_ranks=[cert.rank for cert in sorted(absent, key=lambda cert: (-cert.five, cert.rank))[:20]],
    )


def resolved(grades):
    return all(grades.get(rule, {}).get("status", UNAVAILABLE) != UNAVAILABLE for rule in RULES)


def ciphertext_id(pool):
    return tuple(bytes(body) for body in pool.packet["ciphertext"])


def collect_cross_witnesses(pool, matching):
    if pool.packet is None or not pool.rows:
        return
    available = matching.get(ciphertext_id(pool))
    if available is None:
        return
    for row in pool.rows:
        if row.witness is not None:
            available.setdefault(row.text_sha256, row)


def recover_cross_witnesses(pool, matching):
    available = matching[ciphertext_id(pool)]
    recovered = 0
    for i, cert in enumerate(pool.rows):
        if cert.witness is not None or cert.text_sha256 not in available:
            continue
        candidate = available[cert.text_sha256]
        try:
            valid = replay(candidate.witness, pool.packet, pool.family, pool.groups) == candidate.text
        except (AssertionError, ValueError):
            continue
        if valid:
            pool.rows[i] = replace(cert, witness=candidate.witness)
            recovered += 1
    pool.retained += recovered
    return recovered


def table(rows, section):
    result = {rule: {language: Counter(pass98=0, exact=0, false_accepts=0, abstentions=0, unavailable=0)
                     for language in ("en", "fi")} for rule in RULES}
    for row in rows:
        for rule, grade in row.get(section, {}).items():
            target = result[rule][row["language"]]
            if grade["status"] == UNAVAILABLE:
                target["unavailable"] += 1
            elif grade["status"] == "abstain":
                target["abstentions"] += 1
            elif grade["false_accept"]:
                target["false_accepts"] += 1
            else:
                target["pass98"] += 1
                target["exact"] += grade["correct"] == TOTAL
    return result


def compare(rows):
    c1_only, losses = [], []
    for row in rows:
        for section in ("grades", "truth_removed"):
            if section not in row:
                continue
            r2, c1 = (row[section][rule] for rule in RULES)
            if r2["status"] == "return" and r2 != c1:
                losses.append(dict(id=identity(row), section=section, R2=r2, C1=c1))
            if r2["status"] == "abstain" and c1["status"] == "return":
                c1_only.append(dict(id=identity(row), section=section, language=row["language"],
                                    **c1))
    return c1_only, losses


def summaries(old, held, prior_missing, proposal_audit):
    all_rows = old + held
    table_sections = dict(
        old=table(old, "grades"), held=table(held, "grades"),
        held_plants=table([r for r in held if not r["null"]], "grades"),
        old_truth_removed=table(old, "truth_removed"), held_truth_removed=table(held, "truth_removed"),
    )
    nulls = [row for row in all_rows if row["null"]]
    table_sections["nulls"] = table(nulls, "grades")
    rows = {identity(row): row for row in all_rows}
    assert len(rows) == len(all_rows)
    rescued, unresolved = [], []
    for key in sorted(prior_missing, key=str):
        result = rows[key]
        if resolved(result.get("truth_removed", {})):
            rescued.append(key)
        else:
            unresolved.append(dict(id=key, **result["reason"]))
    assert len(rescued) + len(unresolved) == 20
    extras, losses = compare(all_rows)
    false_adds = [row for row in extras if row["false_accept"]]
    bad_nulls = [identity(r) for r in nulls if r["grades"]["C1"]["status"] != "abstain"]
    finnish_wrong = [dict(id=identity(r), section=section, rule=rule, grade=grade)
                     for r in held if r["language"] == "fi"
                     for section in ("grades", "truth_removed")
                     for rule, grade in r.get(section, {}).items()
                     if grade.get("false_accept")]
    hard = hard_negatives()
    hard["singleton_comparison"] = (
        "For any singleton at or above -2.46, R2 returns that same row and C1 takes R2. "
        "Below -2.46, both R2 and the fallback abstain. All 1536 singleton perturbations "
        "therefore have exactly zero C1-only returns, regardless of their unpublished per-row scores. "
        "They are readability challenges without certificate keys.")
    hard["wrong_only_pool"]["rescored"] = rows[
        ("1396 development and controls", "SEARCH_EN_b", 1200)]["grades"]
    assert all(g["status"] == "abstain" for g in hard["wrong_only_pool"]["rescored"].values())
    missing = [dict(id=identity(r), section=section)
               for r in all_rows for section in ("grades", "truth_removed")
               if section in r and not resolved(r[section])]
    assert len(missing) == len(unresolved), missing
    checks = dict(
        a=dict(verdict="PASS" if not bad_nulls else "FAIL", count=len(nulls), exceptions=bad_nulls),
        b=dict(verdict="FAIL" if false_adds else "UNESTABLISHED" if missing else "PASS",
               C1_only_false_accepts=false_adds, unavailable=missing),
        c=dict(verdict="PASS" if len(rescued) >= 15 else "FAIL", resolved=len(rescued), required=15,
               resolved_ids=rescued, unresolved=unresolved),
        d=dict(verdict="FAIL" if losses else "PASS", R2_returns_lost=losses,
               rationale="C1 uses the R2 result whenever R2 returns."),
        e=dict(verdict="FAIL" if finnish_wrong else "PASS", Finnish_held_out_false_accepts=finnish_wrong),
    )
    passed = all(item["verdict"] == "PASS" for item in checks.values())
    return dict(held_count=len(held), held_plants=sum(not r["null"] for r in held),
                held_matched_nulls=sum(r["null"] for r in held),
                cohorts=Counter(r["cohort"] for r in held), counts=table_sections, checks=checks,
                all_conditions_passed=passed, C1_only_returns=extras, hard_negatives=hard,
                clause_proposals=proposal_audit)


def score():
    start = checkpoint("Stage 2 begins")
    commit = published()
    prior = load(ROOT / OLD / "STAGE2.json")["rows"]
    assert rule_pins() == load(RESULT / "PROTOCOL.json")["rule_pins"]
    prior_missing = {identity(r) for r in prior
                     if "truth_removed" in r and not resolved(r["truth_removed"])}
    assert len(prior_missing) == 20
    missing_13, old, proposal_audit = [], [], {}
    missing_witness_pools, matching = [], {}
    old_en1 = None
    for pool, stored in zip(pools(), prior, strict=True):
        assert pool.identity() == identity(stored)
        if pool.tag == "en1" and pool.cohort == "1398 fresh":
            old_en1 = pool
        if pool.rows is None:
            missing_13.append(stored)
        else:
            row = score_pool(pool)
            assert relevant(stored["grades"]) == row["grades"], (pool.identity(), row["grades"])
            if "truth_removed" in stored and resolved(stored["truth_removed"]):
                assert relevant(stored["truth_removed"]) == row["truth_removed"], pool.identity()
            if pool.identity() in prior_missing:
                missing_witness_pools.append((len(old), pool))
                matching.setdefault(ciphertext_id(pool), {})
            collect_cross_witnesses(pool, matching)
            old.append(row)
    assert len(missing_13) == 13 and old_en1 is not None
    checkpoint("Stage 2 old pools replayed")

    held = []
    for source in (banks(missing_13), bankexact(), clause38(proposal_audit, old_en1), w4index()):
        for pool in source:
            try:
                row = score_pool(pool, held_out=True)
            except (AssertionError, ValueError) as error:
                raise ValueError(f"Held-out pool {pool.identity()}") from error
            if len(held) < len(missing_13):
                stored = missing_13[len(held)]
                assert identity(row) == identity(stored)
                assert row["best_saved"] == stored["best_saved"], (identity(row), row["best_saved"])
            collect_cross_witnesses(pool, matching)
            held.append(row)
        checkpoint("Stage 2 source cohort scored")

    for index, pool in missing_witness_pools:
        recovered = recover_cross_witnesses(pool, matching)
        if recovered:
            old[index] = score_pool(pool)
        if not resolved(old[index].get("truth_removed", {})):
            old[index]["reason"]["additional_witnesses_via_hash_and_replay"] = recovered
    summary = summaries(old, held, prior_missing, proposal_audit)
    save(RESULT / "POOLS.json", dict(old=old, held=held))
    save(RESULT / "STAGE2.json", dict(begin=start, end=checkpoint("Stage 2 scoring complete"),
                                      protocol_commit=commit, **summary))
    if not summary["all_conditions_passed"]:
        save(RESULT / "DECISION.json", dict(checkpoint=checkpoint("Stage 3 skipped"),
                                          amendment=False, fg1412_primary="R2",
                                          verdicts={k: v["verdict"] for k, v in summary["checks"].items()}))
