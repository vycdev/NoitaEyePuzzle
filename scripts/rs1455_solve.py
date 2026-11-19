"""Run the fixed or variable reader mode of the frozen clause engine."""
from hashlib import sha256
from pathlib import Path
import struct
import sys

import cg1426_pool as engine
from nm1399_run import physical
from rs1455_model import ReaderPool, root_domains
from sc1409_replay_io import parse, read, write
from sc1409_replay_sat import awake

STOCK_LAYOUT = engine.layout


def checked_physical(packet, key, text, names, moves):
    if "readers" in key:
        positions = key["readers"]
        assert positions[0] == 0 and packet["n"] - 1 not in positions
        assert len(positions) == len(set(positions)) == packet["a"]
        packet = packet | {"readers": positions}
    physical(packet, key, text, names, moves)


def dispatch(mode, case, root):
    if mode == "readers_free":
        return ReaderPool, (448,), {}, True, dict(
            mode=mode, sparse_prefix=True, stock_suffix_links=448,
            root="layout-independent domains",
        )
    if mode == "readers_clamped":
        return STOCK_LAYOUT("adaptive", case, root)
    return STOCK_LAYOUT(mode, case, root)


def count(case, root, mode):
    encoding_type, options, _, _, policy = dispatch(mode, case, root)
    formula = engine.MeteredFormula(engine.CountOnly())
    model = encoding_type(formula, case, root, *options)
    model.prepare("B")
    return dict(cnf=formula.counts(), families=formula.family_counts(),
                topology=dict(model.topology), policy=policy, status=root["status"])


def solve(case, root, output, deadline, invoked, mode, chunk_limit):
    engine.layout = dispatch
    engine.physical = checked_physical
    output = Path(output).resolve()
    timeseries = output.with_suffix(".trace.jsonl")
    timeseries.touch(exist_ok=False)
    digest = sha256()
    chunks = 0

    if chunk_limit:
        class CountingSolver(engine.Cadical300):
            def add_clause(self, clause, no_return=True):
                digest.update(struct.pack(f"<{len(clause)+1}i", *clause, 0))
                return super().add_clause(clause, no_return=no_return)

            def solve_limited(self, *args, **kwargs):
                nonlocal chunks
                chunks += 1
                return super().solve_limited(*args, **kwargs)

        engine.Cadical300 = CountingSolver

        def deterministic_clock():
            return deadline if chunks >= chunk_limit else awake()

        engine.awake = deterministic_clock

    def observe(path, snapshot):
        latest = snapshot.get("fixed", {})
        fixed = (latest.get("readers", {}) if mode == "readers_free" else
                 dict(enumerate(case.readers)))
        certificate_count = len(snapshot.get("certificates", []))
        event = dict(seconds=round(awake()-invoked, 3), fixed_readers=fixed,
                     fixed_reader_count=len(fixed),
                     forced_prefix=latest.get("contiguous_text_positions", []),
                     forced_hidden=latest.get("unknown_letters", 0),
                     cnf=snapshot["current_cnf"], searching=snapshot.get("sat", {}),
                     certificates=certificate_count,
                     models=snapshot.get("complete_sat_models", 0),
                     rejected=snapshot.get("rejected_partial_models", 0),
                     rss=snapshot.get("peak_rss_bytes", 0))
        import json
        with timeseries.open("a") as stream:
            stream.write(json.dumps(event, separators=(",", ":")) + "\n")
        if chunk_limit:
            snapshot.update(clause_sha256=digest.hexdigest(), solver_chunks=chunks)
        write(path, snapshot)

    engine.write = observe
    engine.solve(case, root, output, deadline, 0, awake(), invoked, mode)


def main():
    command, mode, packet, mask_path, output, *extra = sys.argv[1:]
    case = parse(packet)
    root = root_domains(case) if mode == "readers_free" else read(mask_path)
    if command == "count":
        write(output, count(case, root, mode))
    elif command == "solve":
        deadline, invoked = map(float, extra[:2])
        solve(case, root, output, deadline, invoked, mode, int(extra[2]) if len(extra) > 2 else 0)
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main()
