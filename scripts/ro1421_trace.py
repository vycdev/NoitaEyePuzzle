"""Summarize baseline order and replay an independently logged practice path."""
from collections import Counter
import hashlib


def log_rows(path):
    with path.open() as stream:
        for line in stream:
            yield line.rstrip("\n").split("\t")


def delay_rule():
    return dict(
        order_bound="A planted node still queued at the cap was passed by at least 1000 "
                    "expansions while it waited at that depth, or a planted child "
                    "was ranked lower than fifth among the accepted siblings.",
        speed_bound="All other stalled outcomes.",
        count_definition="Each expansion selected ahead of that queued node counts, "
                         "with the subset whose selected depth equals its depth also reported.",
        timing="Rank is one-based at a selection boundary; straddling the native time "
               "cap can leave the latest depth with no subsequent selection boundary.",
        ahead_threshold=1000, sibling_threshold=5,
    )


def first_decisive(waiting, depth, priority, decided):
    if priority != waiting["priority"]:
        assert priority > waiting["priority"]
        selected_progress = .35 * decided / 516
        selected_language = priority - selected_progress
        delta = selected_language - waiting["language"]
        lang = ("language_ahead" if delta > 1e-12 else
                "language_behind" if delta < -1e-12 else "language_tied")
        progress = ("progress_ahead" if selected_progress > waiting["progress"] else
                    "progress_behind" if selected_progress < waiting["progress"] else "progress_tied")
        return f"{lang}+{progress}"
    if decided != waiting["decided"]:
        assert decided > waiting["decided"]
        return "decided_tie_break"
    if depth != waiting["depth"]:
        assert depth > waiting["depth"]
        return "depth_tie_break"
    return "earlier_enqueue_tie_break"


def diagnose(path, native):
    planted = {}
    waiting = None
    for kind, *fields in log_rows(path):
        if kind == "Q" and fields[-1] == "1":
            serial, depth, priority, language, progress, decided, _ = fields
            assert waiting is None
            waiting = dict(serial=int(serial), depth=int(depth), priority=float(priority),
                           language=float(language), progress=float(progress), decided=int(decided),
                           first_rank=None, last_rank=None, maximum_rank=None,
                           passed=0, passed_same_depth=0, decisive=Counter(), outcome="QUEUED")
            assert waiting["depth"] not in planted
            planted[waiting["depth"]] = waiting
        elif kind == "S":
            serial, rank, siblings = map(int, fields)
            match = next(row for row in planted.values() if row["serial"] == serial)
            match.update(sibling_rank=rank, siblings=siblings)
        elif kind == "D" and waiting and int(fields[0]) == waiting["serial"]:
            waiting["outcome"] = "EVICTED"
            waiting = None
        elif kind == "X" and waiting:
            serial, depth, rank = map(int, fields[:3])
            if rank < 1:
                raise ValueError("Planted node missing from the recorded queue")
            if waiting["first_rank"] is None:
                waiting["first_rank"] = rank
            waiting["last_rank"] = rank
            waiting["maximum_rank"] = max(waiting["maximum_rank"] or 0, rank)
            if serial == waiting["serial"]:
                assert rank == 1
                waiting["outcome"] = "EXPANDED"
                waiting = None
            else:
                assert rank > 1
                waiting["passed"] += 1
                waiting["passed_same_depth"] += depth == waiting["depth"]
                waiting["decisive"][first_decisive(
                    waiting, depth, float(fields[3]), int(fields[4]))] += 1
    rows = list(planted.values())
    expanded = [row["depth"] for row in rows if row["outcome"] == "EXPANDED"]
    assert max(expanded, default=-1) == native["path"]["planted_expanded_depth"]
    if waiting and native["path"]["queue_depth"] == waiting["depth"]:
        waiting["endpoint_rank"] = native["path"]["queue_rank"]
        assert waiting["last_rank"] is None or waiting["endpoint_rank"] >= 1
    rule = delay_rule()
    late_sibling = any(row.get("sibling_rank", 0) > rule["sibling_threshold"] for row in rows)
    threshold = rule["ahead_threshold"]
    order_bound = late_sibling or bool(waiting and waiting["passed"] >= threshold)
    same_depth_only = late_sibling or bool(waiting and waiting["passed_same_depth"] >= threshold)
    return dict(depths=rows, classification="ORDER-BOUND" if order_bound else "SPEED-BOUND",
                same_depth_only_meets_rule=same_depth_only, queued=waiting,
                sibling_rank_max=max((r.get("sibling_rank", 0) for r in rows), default=0))


def observe(path, label_path):
    """Find the committed practice path after a truth-free run has stopped.

    Stage 1 creates a local set of membership labels. The decoder has no input
    for these labels. Only the pilot decision reads them after hashing its log.
    """
    labels = set(label_path.read_text().splitlines())
    memberships = {}
    compatible = set()
    queued = set()
    max_depth = -1
    expanded = 0
    for kind, *fields in log_rows(path):
        if kind == "E":
            serial, parent, cell, allowed, depth = map(int, fields)
            if parent < 0 or (parent in compatible and matches(allowed, cell, labels, memberships)):
                compatible.add(serial)
                queued.add((serial, depth))
        elif kind == "D":
            serial = int(fields[0])
            if serial in compatible:
                queued = {entry for entry in queued if entry[0] != serial}
        elif kind == "X":
            serial, depth = map(int, fields[:2])
            if serial in compatible:
                queued.remove((serial, depth))
                max_depth = max(max_depth, depth)
                expanded += 1
    return dict(expanded_depth=max_depth, planted_expansions=expanded,
                queued_depths=sorted(depth for _, depth in queued))


def matches(allowed, cell, labels, memberships):
    if cell not in memberships:
        values = [value for value in range(29)
                  if hashlib.sha256(f"{cell}:{value}".encode()).hexdigest() in labels]
        assert len(values) == 1
        memberships[cell] = 1 << values[0]
    return bool(allowed & memberships[cell])
