"""Reconstruct the frozen frontier and planted-row ancestry from the puzzle trace."""
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

KINDS = ("other", "row_filter", "matching", "composition", "propagate_other",
         "partial_score", "frontier", "certificate", "io")


@dataclass
class State:
    serial: int
    depth: int
    truth: bool
    rows: bool
    priority: tuple
    parent_node: int | None
    deepest: int = -1
    deepest_rows: int = -1
    departure: int | None = None
    row_departure: int | None = None
    popped: int | None = None


def summarize(path: Path):
    states, frontier, truth, rows = {}, set(), set(), set()
    last_departure = last_row_departure = last = None
    popped_below, popped_below_rows = Counter(), Counter()
    sampled = []
    next_sample = 0
    active = None
    max_truth = max_rows = -1
    prunes = truth_prunes = row_prunes = 0
    terminal = []
    pending_start = None
    timers = None

    def ranks(kind):
        ranked = sorted(kind, key=lambda i: states[i].priority, reverse=True)
        if not ranked:
            return dict(rank=None, depth=None, count=0)
        top = states[ranked[0]]
        return dict(rank=1 + sum(states[i].priority > top.priority for i in frontier),
                    depth=top.depth, count=len(kind))

    def departure(which, counts):
        if which is None:
            return None
        state = states[which]
        return dict(node=state.popped, depth=state.depth, parent_node=state.parent_node,
                    nodes_below_inclusive=counts[which])

    with path.open() as stream:
        for line in stream:
            event, *args = line.rstrip("\n").split("\t")
            if event == "e":
                serial, parent, _, depth, is_truth, decided = map(int, args[:6])
                score, is_rows = float(args[6]), bool(int(args[7]))
                par = states.get(parent)
                assert (par is None and depth == 0) or (par and par.depth + 1 == depth)
                state = State(serial, depth, bool(is_truth), is_rows,
                              (score, decided, depth, -serial), par.popped if par else None)
                if state.truth:
                    assert par is None or par.truth
                    state.deepest = depth
                elif par:
                    state.deepest = par.deepest
                    state.departure = serial if par.truth else par.departure
                if state.rows:
                    assert par is None or par.rows
                    state.deepest_rows = depth
                elif par:
                    state.deepest_rows = par.deepest_rows
                    state.row_departure = serial if par.rows else par.row_departure
                states[serial] = state
                frontier.add(serial)
                if state.truth:
                    truth.add(serial)
                if state.rows:
                    rows.add(serial)
            elif event == "p":
                serial = int(args[0])
                assert serial in frontier
                prunes += 1
                truth_prunes += serial in truth
                row_prunes += serial in rows
                frontier.remove(serial)
                truth.discard(serial)
                rows.discard(serial)
            elif event == "s":
                node, serial, seconds = int(args[0]), int(args[1]), float(args[2])
                assert active is None and serial in frontier
                state = states[serial]
                state.popped = node
                if seconds >= next_sample:
                    sampled.append(dict(seconds=seconds, node=node, current_depth=state.depth,
                                        deepest_full=state.deepest, deepest_rows=state.deepest_rows,
                                        full_frontier=ranks(truth), row_frontier=ranks(rows)))
                    next_sample = (int(seconds) // 60 + 1) * 60
                frontier.remove(serial)
                truth.discard(serial)
                rows.discard(serial)
                active = state
                if state.departure is not None:
                    popped_below[state.departure] += 1
                    if state.departure == serial:
                        last_departure = serial
                if state.row_departure is not None:
                    popped_below_rows[state.row_departure] += 1
                    if state.row_departure == serial:
                        last_row_departure = serial
                max_truth = max(max_truth, state.deepest)
                max_rows = max(max_rows, state.deepest_rows)
            elif event == "d":
                assert active.popped == int(args[0])
                pending_start = active.popped
            elif event == "n":
                node, serial, depth, is_truth = map(int, args[:4])
                assert (node, serial, depth, bool(is_truth)) == (
                    active.popped, active.serial, active.depth, active.truth)
                interrupted = bool(int(args[-1]))
                if active.truth and pending_start != node and not interrupted:
                    terminal.append(dict(node=node, depth=depth))
                last = dict(node=node, depth=depth, seconds=float(args[6]), interrupted=interrupted,
                            full_consistent=active.truth, rows_consistent=active.rows,
                            deepest_full=active.deepest, deepest_rows=active.deepest_rows,
                            departure=active.departure, row_departure=active.row_departure)
                active = None
            elif event == "t":
                timers = dict(zip(KINDS, map(float, args), strict=True))
            elif event != "c":
                raise ValueError(f"Unknown trace event: {event}")

    assert active is None and timers is not None
    last["departure"] = departure(last["departure"], popped_below)
    last["row_departure"] = departure(last["row_departure"], popped_below_rows)
    return dict(last=last, samples=sampled, max_full_depth=max_truth, max_row_depth=max_rows,
                full_frontier=ranks(truth), row_frontier=ranks(rows), prunes=prunes,
                truth_prunes=truth_prunes, row_prunes=row_prunes, terminal_truth=terminal,
                last_departure=departure(last_departure, popped_below),
                last_row_departure=departure(last_row_departure, popped_below_rows),
                seconds_by_routine=timers,
                seconds_by_group=dict(
                    propagation=sum(timers[key] for key in KINDS[1:5]),
                    scoring=timers["partial_score"] + timers["certificate"],
                    bookkeeping=timers["other"] + timers["frontier"],
                    io=timers["io"]))
