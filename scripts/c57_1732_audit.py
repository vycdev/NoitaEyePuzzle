"""Compare candidate-menu depth with independent historical referee evidence."""
import ctypes
from pathlib import Path
import sys

import numpy as np

import c57_1732_menu as menu
import c57_1732_run as task
from dt1568_prepare import make_context
from ft1578_runtime import ROOT, pin, read, verify, write
from hf1715_rerank import MENU
from l57_1729_coverage import visited_ranking
from nj1606_common import replay
from sc1409_replay_io import text_hash
from ss1686_moves import prefix_hits, used_rows
import sp1710_run as history
import wt1694_solver as original

CURVE = (1, 2, 8, 16, 32, 64, 128, 256, 512, 768, 1024)
STREAMS = {
    "paths": ("paths",),
    "ensemble": ("ensemble",),
    "alternate": ("paths", "ensemble", "distance", "soft-ensemble"),
    "soft": ("soft",),
    "hybrid": ("soft", "paths"),
}


def opened(label):
    if label == "opened-en":
        stage = read(task.run.PRIOR / "STAGE4.json")
        intake, tag = stage["inputs"], task.OPEN_EN
        return intake, tag, stage["cases"]["en0"]
    assert label == "opened-fi"
    intake = read(task.HIST / "opened-840-intake.json")
    stage = read(task.HIST_OUT / "STAGE1.json")
    receipt = read(task.run.file_of(stage["cases"]["fi0"]["receipt"]))
    return intake, "opened-57-fi0-840", receipt["case"]


def sealed(label):
    intake = read(task.HIST / "sealed-840-intake.json")
    decision = read(task.HIST_OUT / ("DECISION_" + label.upper().replace("-", "_") + ".json"))
    return intake, decision["tag"], decision["case"]


def archive(selection):
    guess = read(task.run.file_of(selection["proposal"]))
    first = read(task.run.file_of(selection["first"]))
    chosen = task.run.file_of(first["soft"])
    base = chosen.name.rpartition(".start-")[0]
    selected_score = sorted(((-row["prefix_hits"], row["loss"], row["index"])
                             for row in selection["scores"] if "loss" in row))
    starts = [chosen.with_name(f"{base}.start-{i:02d}.npz")
              for _, _, i in selected_score]
    return guess, first, chosen, starts


def truth_for(label, packet, intake, tag, case):
    if label == "opened-fi":
        # This answer directory is mode 000. The opened key seed was published
        # in the intake. Replay and verify the independently published text hash.
        seed = intake["checks"][tag]["base_seed"] + 1
        model = make_context(packet["sites"])
        truth, _ = model["keygen"](seed, packet["n"])
        truth["plaintext"] = model["decrypt"](packet["ciphertext"], truth, packet["n"])
        assert text_hash(truth["plaintext"]) == intake["text_fingerprints"][tag]
        replay(packet, truth, "L1249")
        return truth, "planted key regenerated from opened intake seed"
    try:
        return read(task.run.file_of(intake["commitments"][tag])), "planted answer"
    except PermissionError:
        for field, path in (("primary", ("certificate", "witness")), ("repair", ("key",))):
            receipt = case[field]
            if receipt["status"] in {"REPLAY", "LEGAL_KEY"}:
                key = read(task.run.file_of(receipt["raw"]))
                for part in path:
                    key = key[part]
                replay(packet, key, "L1249")
                return key, "previously certified equivalent key; planted answer path is mode 000"
        return None, "planted answer path is mode 000; no previously certified key"


def native_rank(rank, n, a, readers, x, probs, target):
    count = ctypes.c_int()
    result = rank(n, x, readers, a, np.ascontiguousarray(probs), 0, 2, 0,
                  np.ascontiguousarray(target, dtype=np.intc), np.empty(0, dtype=np.intc),
                  ctypes.byref(count))
    assert 1 <= result <= count.value
    return result, count.value


def selections_for(n, sites, images, orders, old, eligible, max_width=512):
    top = {name: menu.row_tuples(n, sites, images, order[:max_width])
           for name, order in orders.items()}
    head = tuple(old[0])
    streams = {name: [top[stream] for stream in values] for name, values in STREAMS.items()}
    fallback = [row for row in old if not eligible(row)]
    eligible = [row for row in old if eligible(row)]
    # Keep the incumbent as the frozen engine phase and rank-one choice.
    result = {}
    for name, values in streams.items():
        rows = menu.mix((head,), [*values, eligible], max_width)
        if len(rows) < MENU:
            rows.extend(fallback[:MENU-len(rows)])
        result[name] = rows
    return result


def curve(ranks, sizes):
    return {depth: dict(covered=sum(1 <= rank <= depth for rank in ranks),
                        rows=sum(min(size, depth) for size in sizes))
            for depth in CURVE}


def measure(label, dest):
    library = task.TMP / "rows.dylib"
    is_shuffle = label.endswith("-shuffle")
    intake, tag, case = opened(label) if label.startswith("opened-") else sealed(label)
    path, root_path = task.run.pair_of(intake["inputs"][tag])
    packet, root = read(path), read(root_path)
    plant_case = sealed(label[:2] + "0")[2] if is_shuffle else case
    selected = read(task.run.file_of(plant_case["local_decision"]))["selection"]
    guess, first, soft, starts = archive(selected)
    assert guess["prefix_hits"] == selected["prefix_hits"] == prefix_hits(packet, guess)
    original.BINARY = history.ASSETS / "rank.dylib"
    rank = original.NativeRanking().rank
    if is_shuffle:
        truth, basis = None, "shuffle shares its parent's supplied observations, root and candidate proposal"
    else:
        truth, basis = truth_for(label, packet, intake, tag, case)
    supplied = used_rows(packet)
    full = {x for body in truth["plaintext"] for x in body[:-1]} if truth else supplied
    n, a = packet["n"], packet["a"]
    readers = np.ascontiguousarray(packet["sites"], dtype=np.intc)
    banks = menu.banks_from(soft, starts[:8])
    ranked = visited_ranking(packet, root, selected, guess, rank)
    if truth is None and not is_shuffle:
        grade = read(task.HIST_OUT / "GRADE.json")["plants"][label]
        old = grade["diagnosis"]
        write(dest, dict(label=label, grade_basis=basis, supplied_hits=guess["prefix_hits"],
                         stored_rows=sum(map(len, guess["rankings"])),
                         used_absent=old["wrong_whole_rows_absent_from_menu"],
                         used_supplied=old["wrong_supplied_rows"],
                         grade=grade, native_arithmetic=True))
        return
    width = menu.widths(packet)
    full_prefix = sum(x is not None for body in packet["crib"] for x in body) == guess["prefix_hits"]
    lines, build, root_sizes = [], {name: [] for name in (*STREAMS, "adaptive")}, []
    # Compare the parent's top eight and four deeper landmarks. Matched
    # shuffling preserves all prefix data used to generate these rows.
    for x, sites, images, orders, evidence in menu.vocab(packet, root, guess, banks, library, ranked):
        if x % 9 == 0:
            print(label, "checked rows through", x, flush=True)
        old = guess["rankings"][x]
        masks = menu.roots(packet, root, x).tolist()
        allowed = lambda row: all(mask & (1 << site) for mask, site in zip(masks, row, strict=True))
        variants = selections_for(n, sites, images, orders, old, allowed)
        variants["adaptive"] = menu.adaptive(n, sites, images, orders, old,
                                              width[x], full_prefix)
        root_sizes.append(len(sites))
        for name, rows in variants.items():
            build[name].append(rows)
        control_indices = (*range(8), 15, 31, 63, 127)
        targets = [old[i] for i in control_indices if i < len(old) and allowed(old[i])] if is_shuffle else (
            [truth["T"][x]] if truth else [])
        adopted_weights = ranked[x][1]
        scores = evidence["adopted"]
        for target in targets:
            idx = menu.recover_index(target, sites, images)
            try:
                stored = old.index(target) + 1
            except ValueError:
                stored = None
            raw, total = native_rank(rank, n, a, readers, x, adopted_weights, target)
            assert total == guess["menu_counts"][x]
            root_rank = 1 + int(np.sum(scores > scores[idx])) + int(np.sum(scores[:idx] == scores[idx]))
            assert root_rank <= raw
            if len(sites) == total:
                assert root_rank == raw
            ranks = {name: rows.index(target) + 1 if target in rows else None for name, rows in variants.items()}
            candidate = list(guess["T"])
            candidate[x] = target
            lines.append(dict(letter=x, use="supplied" if x in supplied else "hidden" if x in full else "unused",
                              stored_rank=stored, native_rank=raw, root_rank=root_rank, native_total=total,
                              root_total=len(sites), native_source=ranked[x][0],
                              menu_ranks=ranks, v3_gap_to_best_root_row=float(scores.max() - scores[idx]),
                              supplied_hits_if_replaced=prefix_hits(packet, dict(T=candidate, q=guess["q"])),
                              path_vote_delta=int(evidence["vote"][idx]), path_votes=evidence["total_votes"],
                              path_vote_ahead=int(np.sum(evidence["vote"] > evidence["vote"][idx])),
                              changed_sites=sum(a != b for a, b in zip(target, guess["T"][x], strict=True)),
                              soft_ranks=[1+int(np.sum(row > row[idx]))+int(np.sum(row[:idx] == row[idx]))
                                          for row in evidence["soft"]]))
    used = [line for line in lines if line["use"] != "unused"] if not is_shuffle else lines
    stored_rows = sum(map(len, guess["rankings"]))
    curves = {
        "stored": curve([item["stored_rank"] or 0 for item in used], [len(r) for r in guess["rankings"]]),
        "native": curve([item["native_rank"] for item in used], guess["menu_counts"]),
        "root": curve([item["root_rank"] for item in used], root_sizes),
    }
    curves.update({name: curve([item["menu_ranks"][name] or 0 for item in used], [len(r) for r in rows])
                   for name, rows in build.items()})
    result = dict(label=label, native_arithmetic=True, grade_basis=basis, supplied_hits=guess["prefix_hits"],
                  proposal=selected["proposal"], inputs=dict(packet=pin(path), root=pin(root_path)),
                  stored_rows=stored_rows, used_rows=len(full), targets=len(used), root_choices=sum(root_sizes),
                  adaptive_widths=width, adaptive_rows=sum(map(len, build["adaptive"])),
                  rank_curves=curves, rows=lines, soft_inputs=[pin(p) for p in dict.fromkeys((soft, *starts[:8]))])
    write(dest, result)
    print(label, basis, "used", len(used), "stored", stored_rows, flush=True)
    for name, values in curves.items():
        for depth, row in values.items():
            if row["covered"] == len(used):
                print(name, depth, row, flush=True)
                break
        else:
            print(name, "max", values[max(values)], flush=True)
    for row in used:
        if not row["stored_rank"]:
            print({key: row[key] for key in ("letter", "use", "native_rank", "root_rank", "menu_ranks",
                                             "supplied_hits_if_replaced", "path_vote_delta")}, flush=True)


if __name__ == "__main__":
    measure(sys.argv[1], Path(sys.argv[2]))
