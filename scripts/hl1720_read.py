"""Use the frozen reading engines or measure where the v2 menus rank the planted key."""

import ctypes
import os
from pathlib import Path
import sys
import time

from ft1578_runtime import ROOT, awake, pin, read, verify, write

LANE3 = ROOT.with_name(ROOT.name + "-lane3")
ASSETS = LANE3 / "generated/shuffleproof43_1710/sp1710_assets"
V2 = LANE3 / "generated/handoff57_1715/runs/57-en-opened-960.handoff.json"
ARCHIVE = ROOT / "results/shuffleproof43_1710_20261123/FREEZE.json"
PHASES = dict(engine=400, repair=340, v2=60, engine_v2=160, repair_v2=220)
TOTAL_SECONDS = 1200
CUTOFFS = (128, 1024)


def pinned_assets():
    from hf1715_rerank import CAP

    assert CAP == PHASES["v2"]
    native = read(ARCHIVE)["native"]
    handoff = read(ROOT / "results/handoff57_1715_20261124/STAGE1.json")
    replay = handoff["cases"]["57-en-opened-960"]["selection"]["handoff"]["receipt"]
    return {name: verify(native[name], ASSETS / name)
            for name in ("rank.dylib", "deadline.dylib", "sp1710_root.dylib")} | {
                "v2_archive_comparison": verify(replay, V2)}


def reset_rank(data, root, guess, planted):
    """Rank reset names using the first sighting of each glyph per message."""
    import numpy as np
    from ss1686_moves import adapter

    n, a = data["n"], data["a"]
    supplied = adapter(data)
    pulls = (np.asarray(guess["T"]) + 1) % n
    votes = np.zeros((n, n), dtype=np.intc)
    for text, glyphs in zip(supplied["crib"], supplied["ciphertext"], strict=True):
        deck = np.arange(n)
        seen = set()
        for letter, glyph in zip(text, glyphs, strict=True):
            if glyph not in seen:
                votes[deck[data["sites"][letter]], glyph] += 1
                seen.add(glyph)
            deck = deck[pulls[letter]]
    domains = root["root_domains"][a*n:(a+1)*n]
    allowed = np.asarray([[(mask >> glyph) & 1 for glyph in range(n)] for mask in domains],
                         dtype=bool)

    def ranks(scores, mask, value):
        assert mask[value]
        vote = int(scores[value])
        above = int(np.count_nonzero(mask & (scores > vote)))
        tied = int(np.count_nonzero(mask & (scores == vote)))
        return dict(rank=[above + 1, above + tied], votes=vote,
                    candidates=int(mask.sum()), total_votes=int(scores.sum()))

    return {slot: dict(glyph=truth, guessed_correct=truth == guess["q"][slot],
                       by_slot=ranks(votes[slot], allowed[slot], truth),
                       by_glyph=ranks(votes[:, truth], allowed[:, truth], slot))
            for slot, truth in enumerate(planted)}


def v2_ranks(packet, domains, guess, soft, truth, prior, native):
    import numpy as np
    from hf1715_rerank import Routes
    import wt1694_solver as ranking

    n, a = packet["n"], packet["a"]
    ranking.BINARY = native
    rank = ranking.NativeRanking().rank
    readers = np.asarray(packet["sites"], dtype=np.intc)
    identity = np.arange(n)
    chosen = np.asarray(guess["T"])
    pulls = np.vstack(((chosen + 1) % n, identity))
    pushes = np.argsort(pulls, axis=1)
    allowed = np.asarray([[(mask >> ((old + 1) % n)) & 1 for old in range(n)]
                          for mask in domains["root_domains"][:a*n]], dtype=bool).reshape(a, n, n)
    routes = Routes(packet, guess["q"])
    result = {}
    for x in sorted(set(routes.actions.ravel()) - {a} - dict(packet["moves"]).keys()):
        x = int(x)
        votes, *_ = routes.evidence(x, pushes, pulls, n)
        # Copy the frozen v2 score exactly, including its root-domain penalty.
        weights = votes / (1 + votes.sum())
        weights += np.tanh(np.log(np.maximum(soft[x], 1e-250)) / 10) / (
            32 * n * (1 + votes.sum()))
        weights[identity, chosen[x]] += 1 / (16 * n * (1 + votes.sum()))
        weights[~allowed[x]] = -16
        weights = np.exp(weights)
        target = np.asarray(truth["T"][x], dtype=np.intc)
        assert allowed[x, identity, target].all()
        count = ctypes.c_int()
        buffer = np.empty((max(CUTOFFS), n), dtype=np.intc)
        exact = rank(n, x, readers, a, weights, len(buffer), 2, 0, target, buffer, ctypes.byref(count))
        size = rank(n, x, readers, a, weights, len(buffer), 0, 0,
                    np.empty(0, dtype=np.intc), buffer, ctypes.byref(count))
        assert count.value == guess["menu_counts"][x] and 1 <= exact <= count.value
        hits = np.flatnonzero(np.all(buffer[:size] == target, axis=1))
        assert hits.tolist() == ([exact - 1] if exact <= size else [])
        valid = allowed[x, identity, buffer[:size]].all(axis=1)
        old = prior["candidate_ranks"][str(x)]
        result[x] = dict(v2_rank=exact, menu_count=count.value, prior_rank=old["full_rank"],
                         prior_stored_rank=old["stored_rank"], route_votes=int(votes.sum()),
                         in_native_top={k: exact <= k for k in CUTOFFS},
                         in_root_filtered_top={k: bool(np.any(valid[:k] &
                             np.all(buffer[:size][:k] == target, axis=1))) for k in CUTOFFS})
    assert len(result) == prior["used_rows"]
    return result


def oracle(tag, pair, selection, answer, prior, native):
    import numpy as np

    data, root = map(read, pair)
    guess = read(verify(selection["proposal"])["path"])
    truth = read(verify(answer)["path"])
    with np.load(verify(selection["soft"])["path"], allow_pickle=False) as soft:
        rows = v2_ranks(data, root, guess, soft["moves"], truth, prior, native)
    ranks = reset_rank(data, root, guess, truth["q"])
    totals = {k: sum(row["in_root_filtered_top"][k] for row in rows.values()) for k in CUTOFFS}
    return dict(tag=tag, selected_start=selection["chosen"], rows=rows, names=ranks,
                top_rows=totals, old_top_rows=prior["stored_used_rows"],
                name_first_unique=sum(row["by_slot"]["rank"] == [1, 1] for row in ranks.values()),
                name_first_with_ties=sum(row["by_slot"]["rank"][0] == 1 for row in ranks.values()),
                name_top5_guaranteed=sum(row["by_slot"]["rank"][1] <= 5 for row in ranks.values()),
                name_top5_possible=sum(row["by_slot"]["rank"][0] <= 5 for row in ranks.values()),
                name_top10_guaranteed=sum(row["by_slot"]["rank"][1] <= 10 for row in ranks.values()),
                wrong_name_first_unique=sum(not row["guessed_correct"] and row["by_slot"]["rank"] == [1, 1]
                                            for row in ranks.values()),
                rank_rule="One v2 scoring pass on the selected frozen proposal, no row reassignment. Reset ranking uses first sightings and root domains; tied ranks are intervals.")


def attempt(tag, pair, selection):
    from hl1720_run import WORK, checked, remaining, supervise
    from nj1606_common import replay
    from sp1710_run import make_first

    end = min(awake() + TOTAL_SECONDS, awake() + remaining() - 300)
    proposal, soft = (checked(selection[field]) for field in ("proposal", "soft"))
    trials, witness = {}, None

    def trial(phase, candidate, first=None):
        label = f"{tag}-{phase}"
        output = WORK / f"hl1720_{label}.json"
        cap = min(PHASES[phase], end - awake() - .4)
        if cap < 1:
            return dict(status="TIME_LIMIT")
        def arguments(invoked):
            return (phase, *pair, candidate, soft,
                    first or "-", output, invoked, cap - .25, os.getpid())
        timing = supervise(label.upper(), [(label, arguments, TOTAL_SECONDS)], end,
                           entry="hl1720_read.py", wall_cap=cap)[label]
        raw = read(output) or {}
        status = raw.get("status", "ERROR")
        if timing["watchdog"] in {"time", "stage_deadline"}:
            if status not in {"REPLAY", "LEGAL_KEY"}:
                status = "TIME_CAP"
        elif timing["watchdog"] == "memory":
            status = "MEMORY_CAP"
        elif timing["returncode"] != 0:
            status = "ERROR"
        return dict(status=status, raw=pin(output) if output.is_file() else None,
                    timing=timing)

    for phase in ("engine", "repair", "v2", "engine_v2", "repair_v2"):
        first = None
        if phase.startswith("repair"):
            first = make_first(read(proposal), soft, WORK / f"hl1720_{tag}-{phase}.first.json")
        event = trials[phase] = trial(phase, proposal, first)
        status = event["status"]
        if status in {"REPLAY", "LEGAL_KEY"}:
            raw = read(checked(event["raw"]))
            key = raw["key"] if status == "LEGAL_KEY" else raw["certificate"]["witness"]
            replay(read(pair[0]), key, "L1249")
            dest = WORK / f"hl1720_{tag}.witness.json"
            write(dest, key)
            witness = pin(dest)
            break
        if phase == "v2":
            if status != "IMPROVED":
                break
            output = checked(event["raw"])
            proposal = output.with_suffix(".proposal.json")
        elif status in {"PROVED_KEYLESS", "BASE_ROOT_UNSAT", "UNSAT"}:
            break
    return dict(trials=trials, witness=witness)


def dispatch(phase, packet, root, proposal, soft, first, output, invoked, cap, parent):
    if phase == "v2":
        from hf1715_rerank import run

        run(packet, root, proposal, soft, ASSETS / "rank.dylib",
            output.with_suffix(".proposal.json"), output)
    elif phase.startswith("engine"):
        import he1699_engine

        he1699_engine.ASSETS = ASSETS
        he1699_engine.main("core", packet, root, proposal, output, invoked, cap, parent)
    elif phase.startswith("repair"):
        from sp1710_search import run

        run(packet, root, first, ASSETS / "deadline.dylib", ASSETS / "sp1710_root.dylib",
            output, "repair", float(invoked), float(cap), int(parent))
    else:
        raise ValueError(phase)


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    dispatch(phase, *map(Path, args[:6]), *args[6:])
