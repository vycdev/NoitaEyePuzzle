"""Opened-row diagnostics and two controlled whole-message engine trials."""
from pathlib import Path

import numpy as np

from c57_1732_audit import archive, opened, sealed, truth_for
from c57_1732_menu import Candidates, banks_from, generate, recover_index, roots, sums, widths
from c57_1734_run import ROWS, OUT, bind, check_worker, initialize, launch
from cl1466_engine import load_case
from ds1484_packets import graph
from ft1578_runtime import ROOT, awake, pin, read, write
from hf1715_rerank import Routes
from hl1712_run import grade_case
import l57_1729_run as ladder
from l57_1729_coverage import visited_ranking
from ss1686_moves import used_rows
import sp1710_fresh as frozen
import sp1710_run as history
import wt1694_solver as original

OPEN = ("opened-en", "opened-fi")
CONTROL = ("en-shuffle", "fi-shuffle")


def case_data(label):
    if label in OPEN:
        intake, tag, case = opened(label)
        source = case
    else:
        intake, tag, case = sealed(label)
        _, _, source = sealed(label[:2] + "0")
    pair = ladder.pair_of(intake["inputs"][tag])
    selected = read(ladder.file_of(source["local_decision"]))["selection"]
    return intake, tag, case, pair, selected


def suffix_tables(data, root, guess, edges):
    """Score segments after each use up to the next use or the supplied boundary.

    Replay the incumbent prefix to the use. Each later read pulls its reader
    back through fixed moves to a slot just after the use. Root and glyph
    agreements then contribute independently for each candidate pull.
    """
    n, a, sites = (data[k] for k in ("n", "a", "sites"))
    pulls = (np.asarray(guess["T"]) + 1) % n
    state_ids = {(parent, x): child for parent, child, x in edges}
    root_scores = np.zeros((a, n, n), dtype=np.int32)
    glyph_scores = np.zeros_like(root_scores)
    comparisons = [0] * a
    uses = [0] * a
    position = np.arange(n)
    for body, glyphs in zip(data["crib"], data["ciphertext"], strict=True):
        supplied = [x for x in body if x is not None]
        deck, state = np.asarray(guess["q"]), 0
        for i, x in enumerate(supplied[:-1]):
            uses[x] += 1
            advanced = deck[(position + 1) % n]
            state = state_ids[state, x]
            mask = np.asarray(root["root_domains"][(a+state)*n:(a+state+1)*n], dtype=np.uint64)
            root_scores[x] += ((mask[:, None] >> advanced.astype(np.uint64)) & 1).astype(np.int32)
            to_after = position
            for j in range(i + 1, len(supplied)):
                y = supplied[j]
                glyph_scores[x, to_after[sites[y]]] += advanced == glyphs[j]
                comparisons[x] += 1
                if y == x:
                    break
                to_after = to_after[pulls[y]]
            deck = deck[pulls[x]]
    return root_scores, glyph_scores, comparisons, uses


def rank(scores, index):
    return 1 + int(np.count_nonzero(scores > scores[index])) + int(np.count_nonzero(
        scores[:index] == scores[index]))


def suffix_rank(glyph, domains, soft, index):
    tie = glyph == glyph[index]
    tied = tie & (domains == domains[index])
    good = (glyph > glyph[index]) | (tie & (domains > domains[index])) | (tied & (soft > soft[index]))
    return 1 + int(good.sum()) + int((tied[:index] & (soft[:index] == soft[index])).sum())


def suffix_score(scores, options):
    n = len(scores)
    deltas = np.zeros((n+1, n+1), dtype=np.int32)
    identity = np.diag(scores)
    deltas[:n, :n] = scores - identity[:, None]
    values = deltas[options[:, :4], options[:, 4:]].sum(axis=1, dtype=np.int32)
    return values + int(identity.sum())


def measure(label, destination):
    intake, tag, case, pair, selected = case_data(label)
    data, root = map(read, pair)
    guess, _, soft_path, _ = archive(selected)
    plant = label in OPEN
    truth, basis = truth_for(label, data, intake, tag, case) if plant else (
        None, "V3 parent reference rows, evaluated on the matched shuffle's supplied prefix")
    original.BINARY = history.ASSETS / "rank.dylib"
    adopted = visited_ranking(data, root, selected, guess, original.NativeRanking().rank) if plant else None
    bank = banks_from(soft_path, ())[0]
    if plant:
        menus = generate(data, root, guess, bank, ROWS, adopted, widths(data))
        proposal = guess | dict(rankings=menus, menu_counts=list(map(len, menus)))
        write(ladder.output(f"{label}.v5-oracle.base.proposal"), proposal)
        forced = [[list(row) for row in choices] for choices in menus]
        full = {x for body in truth["plaintext"] for x in body[:-1]}
        for x in full:
            target = truth["T"][x]
            if target not in forced[x][:8]:
                if target in forced[x]:
                    index = forced[x].index(target)
                    forced[x][1], forced[x][index] = target, forced[x][1]
                else:
                    forced[x] = [forced[x][0], target, *forced[x][1:-1]]
            assert target in forced[x][:8]
        write(ladder.output(f"{label}.v5-oracle.forced.proposal"), proposal | dict(rankings=forced))
        write(ladder.output(f"{label}.v5-oracle.depth32.proposal"), proposal)

    n, a = data["n"], data["a"]
    estimated = np.asarray(guess["T"])
    pulls = np.vstack(((estimated + 1) % n, np.arange(n)))
    pushes = np.argsort(pulls, axis=1)
    routes = Routes(data, guess["q"])
    candidates = Candidates(ROWS, data, root)
    _, edges, _ = graph(load_case(pair[0]).packet())
    root_score, glyph_score, comparisons, uses = suffix_tables(data, root, guess, edges)
    supplied = used_rows(data)
    rows = []
    for x in range(a):
        old = guess["rankings"][x]
        if plant:
            if x not in full or truth["T"][x] in old[:8]:
                continue
            targets = [truth["T"][x]]
        else:
            masks = roots(data, root, x).tolist()
            targets = [old[i] for i in (*range(8), 15, 31, 63, 127) if i < len(old)
                       and all(mask & (1 << site) for mask, site in zip(masks, old[i], strict=True))]
        if not targets:
            continue
        options = candidates.rows(x)
        sites, images = options[:, :4], options[:, 4:]
        soft = candidates.scores(bank[x], options)
        votes, steps, _, _ = routes.evidence(x, pushes, pulls, n)
        route = sums(votes, sites, images)
        anchor = sums(np.tanh(np.log(np.maximum(bank[x], 1e-250))/10), sites, images)
        domains = suffix_score(root_score[x], options)
        glyph = suffix_score(glyph_score[x], options)
        for target in targets:
            index = recover_index(target, sites, images)
            adopted_rank = rank(candidates.scores(adopted[x][1], options), index) if plant else None
            path_rank = suffix_rank(route, anchor, np.zeros(len(route)), index)
            rows.append(dict(
                letter=x, use="supplied" if x in supplied else "hidden" if plant else "unobserved",
                v3_rank=old.index(target)+1 if target in old else None,
                v5_rank=menus[x].index(target)+1 if plant and target in menus[x] else None,
                root_legal_rows=len(options), smoother_rank=rank(soft, index),
                adopted_root_rank=adopted_rank, glyph_path_rank=path_rank,
                glyph_path_votes=int(votes.trace() + route[index]), glyph_paths=len(steps),
                suffix_rank=suffix_rank(glyph, domains, soft, index),
                suffix_hits=int(glyph[index]), suffix_comparisons=comparisons[x],
                successor_root_hits=int(domains[index]), successor_root_comparisons=n*uses[x],
            ))
    result = dict(case=label, basis=basis, proposal=selected["proposal"], rows=rows,
                  packet=pin(pair[0]), root=pin(pair[1]),
                  used=len(full) if plant else None)
    write(Path(destination), result)


def engine_trial(label, arm, pair, selected, answer, end):
    source = ladder.output(f"{label}.v5-oracle.{arm}.proposal")
    trial = frozen.primary(f"{label}-{arm}", pair, selected | dict(proposal=pin(source)), end)
    assert trial["timing"]["cap_awake_seconds"] == 125 and trial["status"] != "ERROR", trial
    grade = grade_case(dict(primary=trial), read(pair[0]), answer)
    raw = read(ladder.file_of(trial["raw"]))
    active = raw.get("active_round") or {}
    rounds = raw.get("rounds", [])
    return dict(status=trial["status"], correct=grade["correct"], qualifying=grade["qualifying"],
                residuals=grade.get("residuals"), timing=trial["timing"], raw=trial["raw"],
                initial_pins=raw["initial_pins"], active_round=active,
                base_cnf=raw["base_cnf"], restricted_cnf=raw["restricted_cnf"],
                completed_rounds=rounds, final_cutoffs=raw["cutoffs"])


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = min(ladder.begin(1, 1800), ladder.hard_end() - 600)
    bind()
    trials, ranks = {}, {}
    for label in (*OPEN, *CONTROL):
        dest = OUT / f"RANKS_{label.upper().replace('-', '_')}.json"
        if not dest.exists():
            check_worker(launch("rank", ("measure", label, dest), f"{label}-rank", 180, end))
        ranks[label] = pin(dest)
        if label in CONTROL:
            continue
        intake, tag, case, pair, selected = case_data(label)
        answer, _ = truth_for(label, read(pair[0]), intake, tag, case)
        trials[label] = {}
        for arm in ("forced", "depth32"):
            progress = OUT / f"TRIAL_{label.upper().replace('-', '_')}_{arm.upper()}.json"
            trial = read(progress)
            if trial is None:
                trial = engine_trial(label, arm, pair, selected, answer, end)
                write(progress, trial)
            trials[label][arm] = trial
        trials[label]["archived_v3"] = {k: case["primary"].get(k) for k in ("status", "timing", "raw")}
    ladder.checkpoint("STAGE1", status="COMPLETE", ranks=ranks, trials=trials,
                      engine_allocation_s=125, depth_arm="Start all cut gates at 32, keeping stock pins",
                      forced_arm="Swap each missing used target into slot 2 and preserve the rank-one phase",
                      suffix_definition="Root-legal row, rank by subsequent glyph hits to next use, then "
                      "incumbent-conditional successor root hits, smoother, and native order")


if __name__ == "__main__":
    initialize()
    stage1()
