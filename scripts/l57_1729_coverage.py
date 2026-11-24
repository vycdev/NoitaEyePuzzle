"""Measure rank depth through the adopted ranking path after an opened miss."""
import ctypes
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np

from ft1578_runtime import read, write
from hf1715_rerank import MENU, rerank
from rn1718_names import try_start
from ss1686_moves import prefix_hits, used_rows
import l57_1729_panel as panel
import l57_1729_run as run
import sp1710_run as history
import wt1694_solver as original


def visited_ranking(packet, root, selected, guess, rank):
    """Reconstruct native scores at the last actual visit that supplied each menu."""
    chosen = read(run.file_of(selected["first"]))
    with np.load(run.file_of(chosen["soft"]), allow_pickle=False) as bank:
        soft = bank["moves"]
    selected_tag = run.file_of(selected["proposal"])
    start_path = selected_tag.with_name(
        selected_tag.name.split(".")[0] + f".start-{selected['index']:02d}.json")
    raw = read(start_path)
    assert raw
    rankings = {x: ("archived soft ranking", probs) for x, probs in enumerate(soft)}
    calls = []

    def observe(*args):
        _, letter, _, _, probs, limit, mode, *_ = args
        assert limit == MENU and mode == 0
        calls.append((letter, probs.copy()))
        return rank(*args)

    if selected["name_step"]["status"] == "IMPROVED":
        info = selected["name_step"]
        arm = info["starts"][info["best_arm"]]
        base = read(run.file_of(arm["proposal"]))
        assert arm["soft"] == chosen["soft"]
        replay, trace = try_start(packet, root, base, soft, observe,
                                  sum(x is not None for row in packet["crib"] for x in row))
        assert replay == guess
        assert trace == {key: info["arms"][info["best_arm"]][key] for key in trace}
        for x, probs in calls:
            rankings[x] = ("v3 adopted arm, last ranked visit", probs)
        # v3 may enter full coverage before visiting all the rows. Those rows
        # keep their original stored menus, which can come from v2's handoff.
        untouched = set(rankings) - {x for x, _ in calls}
        if not untouched or info["best_arm"] != 0 or selected["handoff"]["status"] != "IMPROVED":
            return rankings
        v2_scores = handoff_ranking(packet, root, raw, base, soft, rank, selected["handoff"])
        rankings.update({x: vote for x, vote in v2_scores.items() if x in untouched})
    elif selected["handoff"]["status"] == "IMPROVED":
        rankings.update(handoff_ranking(packet, root, raw, guess, soft, rank, selected["handoff"]))
    else:
        assert raw == guess
    return rankings


def handoff_ranking(packet, root, raw, expected, soft, rank, receipt):
    calls = []

    def observe(*args):
        _, letter, _, _, probs, limit, mode, *_ = args
        assert limit == MENU and mode == 0
        calls.append((letter, probs.copy()))
        return rank(*args)

    with patch.object(original, "NativeRanking", lambda: SimpleNamespace(rank=observe)):
        replay, trace = rerank(packet, root, raw, soft, history.ASSETS / "rank.dylib")
    assert replay == expected
    assert trace == {key: receipt[key] for key in trace}
    sweeps = trace["sweeps"]
    width, extra = divmod(len(calls), len(sweeps))
    assert width and not extra
    winner = max(range(len(sweeps)), key=lambda i: sweeps[i]["supplied_hits"])
    offset = winner * width
    return {x: ("v2 handoff adopted by v3, winning sweep", weights)
            for x, weights in calls[offset:offset + width]}


def depth(rank, packet, root, guess, answer, letter, probs):
    n, a = packet["n"], packet["a"]
    readers = np.ascontiguousarray(packet["sites"], dtype=np.intc)
    target = np.ascontiguousarray(answer["T"][letter], dtype=np.intc)
    args = (n, letter, readers, a, np.ascontiguousarray(probs))
    count = ctypes.c_int()
    empty = np.empty(0, dtype=np.intc)
    native = rank(*args, 0, 2, 0, target, empty, ctypes.byref(count))
    assert 1 <= native <= count.value == guess["menu_counts"][letter]
    prefix = np.empty((native, n), dtype=np.intc)
    size = rank(*args, native, 0, 0, empty, prefix, ctypes.byref(count))
    assert size == native and np.array_equal(prefix[-1], target)
    domains = np.asarray([[(mask >> ((old+1) % n)) & 1 for old in range(n)]
                          for mask in root["root_domains"][letter*n:(letter+1)*n]], dtype=bool)
    slots = np.arange(n)
    assert domains[slots, target].all()
    allowed = sum(int(domains[slots, prefix[i:i+8192]].all(axis=1).sum())
                  for i in range(0, native, 8192))
    return dict(native_depth=native, root_admissible_depth=allowed, legal_menu_size=count.value,
                actual_stored_size=len(guess["rankings"][letter]))


def one(intake, receipt, language):
    tag = panel.goal(language + "0", "opened")
    packet, root = [read(path) for path in run.pair_of(intake["inputs"][tag])]
    selected = read(run.file_of(receipt["local_decision"]))["selection"]
    guess = read(run.file_of(selected["proposal"]))
    assert prefix_hits(packet, guess) == selected["prefix_hits"]
    original.BINARY = history.ASSETS / "rank.dylib"
    rank = original.NativeRanking().rank
    menus = visited_ranking(packet, root, selected, guess, rank)

    answer = read(run.file_of(intake["commitments"][tag]))
    split = panel.diagnose(packet, answer, receipt)
    missing = split["wrong_whole_rows_absent_from_menu"]
    supplied = used_rows(packet)
    rows = []
    for letter in missing:
        placement, probs = menus[letter]
        rows.append(dict(row=letter, hidden_only=letter not in supplied, ranking=placement,
                         **depth(rank, packet, root, guess, answer, letter, probs)))
    return dict(rows=rows, used_missing=len(rows), hidden_only=sum(row["hidden_only"] for row in rows),
                total_missing=len(split["wrong_rows_absent_from_menu"]),
                selected=selected["proposal"], stored_menu_limit=MENU)


def coverage(output):
    previous = read(run.PRIOR / "STAGE4.json")
    opened = read(run.file_of(read(panel.out("STAGE1"))["intake"]))
    fi = read(run.output("opened-fi0-receipt"))["case"]
    write(output, dict(
        measure="One-based native rank on the exact adopted proposal's last recorded ranking for the row. "
                "Untouched rows use the archived soft ranking. Root-admissible rank counts only rows "
                "allowed by the packet root. The promoted stored list can also contain inherited rows.",
        hidden_only="The row is used for a transition in full replay and never for a transition between "
                    "two supplied glyphs. The last supplied letter can use the row on the way into the hidden suffix.",
        en=one(previous["inputs"], previous["cases"]["en0"], "en"),
        fi=one(opened, fi, "fi"),
    ))
