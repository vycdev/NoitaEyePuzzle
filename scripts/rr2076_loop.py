"""Restart deck repair under the latest scouted Separator move."""

from dr2012_model import LENGTHS, N, legal, make_key, replay
from ft1578_runtime import awake
from md2062_model import Native, literal
from pr2058_frames import word_legal
from sd2065_descent import load_scorer
import sr2070_loop as old

TOTAL = 1500
REPAIR = 600
RESCOUT = 300
NAMING = 12
RESERVE = 20
CONTROLLER_RESERVE = 6


def legal_zero(packet, state):
    """Require the same zero score from an independent physical replay."""
    deck, move = state["deck"], state["move"]
    value, bank, paths = literal(packet["glyphs"], deck, move, packet["space"])
    assert value == 0
    key = make_key(deck, 1, bank, move)
    tokens = [[bank.index(site) for site in row] for row in paths]
    assert legal(key) and word_legal(tokens) and replay(key, tokens, packet["glyphs"]) == LENGTHS


def run(packet, folder, end):
    spent = 0.0
    scout, seeds, rounds, selected, named, first = None, [], [], None, None, None
    start = packet["deck"]
    restart = packet.get("restart_deck", start)

    def available(cap):
        return min(cap, TOTAL - spent - RESERVE) if awake() < end else 0

    def retain(state):
        nonlocal selected
        if selected is None or state["score"] < selected["score"]:
            selected = state

    with Native(load_scorer(old.SCORE), packet["glyphs"], N, packet["space"]) as native:
        if "positive_move" in packet:
            move = packet["positive_move"]
            score = native.score(start, move)
            assert score == 0
            retain(dict(deck=start, move=move, score=score, source="supplied"))
            stop = "zero"
        else:
            seeds, scout, used = yield from old.initial_scout(native, packet, folder, end)
            spent += used
            stop = "scout-refusal"
            if seeds:
                for seed in seeds:
                    seed["restart_score"] = native.score(restart, seed["move"])
                    assert seed["restart_score"] >= 0
                first = min(seeds, key=lambda seed: seed["restart_score"])
                move = first["move"]
                seen = {tuple(move)}
                retain(dict(deck=restart, move=move, score=first["restart_score"], source="restart-deck-seed"))
                retain(dict(first, source="scout-seed"))
                stop = "budget"
                while selected["score"]:
                    cap = available(REPAIR)
                    if cap < 1:
                        break
                    index = len(rounds) + 1
                    fixed, used = yield from old.repair(native, packet, dict(deck=restart, move=move),
                                                       cap, end, folder / f"repair-{index}")
                    spent += used
                    row = dict(repair=fixed, repair_cap_s=cap)
                    rounds.append(row)
                    retain(dict(fixed, source=f"repair-{index}"))
                    if not selected["score"]:
                        break

                    cap = available(RESCOUT)
                    if cap < 1:
                        break
                    found, used = yield from old.scout_one(
                        packet, fixed["deck"], cap, packet["scout_seed"],
                        folder / f"rescout-{index}", end, short=True,
                    )
                    spent += used
                    row["rescout"] = {k: v for k, v in found.items() if k != "candidates"}
                    if not found["candidates"]:
                        stop = "awake-cap" if found["awake_cap"] else "rescout-refusal"
                        break
                    # Co2012 supplies one highest-prefix candidate per width.
                    # The next move minimizes exact S on the repaired deck.
                    menu = [dict(candidate, score=native.score(fixed["deck"], candidate["move"]))
                            for candidate in found["candidates"]]
                    assert all(candidate["score"] >= 0 for candidate in menu)
                    best = min(menu, key=lambda state: state["score"])
                    move = best["move"]
                    row["rescout"]["selected_move"] = move
                    row["rescout"]["selected_score"] = best["score"]
                    row["rescout"]["prefix"] = best["prefix"]
                    row["rescout"]["candidates"] = len(menu)
                    retain(dict(deck=fixed["deck"], move=move, score=best["score"],
                                source=f"rescout-{index}"))
                    if tuple(move) in seen:
                        stop = "repeat"
                        break
                    seen.add(tuple(move))

        if selected is not None and selected["score"] == 0:
            stop = "zero"
            legal_zero(packet, selected)
            cap = min(NAMING, TOTAL - spent - CONTROLLER_RESERVE) if awake() < end else 0
            if cap >= 1:
                named, used = yield from old.name(packet, selected, cap, end, folder / "naming")
                spent += used

    return dict(seeds=seeds, scout=scout, rounds=rounds, selected=selected, named=named,
                stop=stop, first_move=first["move"] if first else None, cpu_native_s=spent,
                final_score=selected["score"] if selected is not None else None)
