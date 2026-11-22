"""Publish a physical completion before searching for another legal ending."""

from pathlib import Path
import sys

from pysat.solvers import Cadical300

from cf1583_worker import prefix_packet, transfer
from cg1426_pool import ProjectedModel, peak_rss
from cl1466_engine import load_case
from cp1589_worker import initialize, solve
from cs1590_worker import K, text_id
from fm1577_common import ROOT, awake, decrypt, read, replay, write
from fm1577_worker import limit_reads
from lr1434_score import Model
import pf1474_select as c1
from sc1409_replay_io import text_hash
from sc1409_sat import FixedValues

from lg1603_runtime import configure_worker


def restrict(paths):
    """Restrict puzzle data to explicit files and keep adjacent clones closed."""
    limit_reads(paths)
    safe = {path.resolve() for path in paths if path is not None}

    def audit(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            for parent in path.parents:
                if (parent.parent == ROOT.parent and parent.name.startswith(ROOT.name + "-")
                        and path not in safe):
                    raise PermissionError("Other puzzle clone outside the worker allowlist")

    sys.addaudithook(audit)


def key_hint(packet, prior):
    if prior is None:
        return None
    assert replay(prefix_packet(packet), prior, "W4") == len(packet["ciphertext"])
    text = decrypt(packet["ciphertext"], prior["q"], prior["T"], packet["sites"])
    if text is None:
        return None
    key = prior | {"plaintext": text}
    assert replay(packet, key, "W4") == len(packet["ciphertext"])
    return key


def key_stream(packet, case, prior, seed, stop=float("inf"), projection="text"):
    """Enumerate exact endings or full keys, dropping only emitted projections."""
    assert projection in ("text", "key")
    if seed is not None:
        yield seed
    with Cadical300() as solver:
        pool = initialize(solver, case)
        if pool.names is None:
            return "UNSAT"
        if prior is not None:
            # Phase directions leave every prefix-compatible key admissible.
            solver.set_phases(list(transfer(pool, prior)))
        values = ProjectedModel(FixedValues(solver))

        def block(key):
            if projection == "key":
                pool.formula.add(*(-lit for lit in transfer(pool, key)))
            else:
                pool.block_text(key["plaintext"])
                assert not any(pool.blocked.values())

        if seed is not None:
            block(seed)
        while awake() < stop-.55:
            found = solve(solver, pool, [], stop if stop != float("inf") else None)
            if found is False:
                return "UNSAT"
            if found is not True:
                continue
            key = pool.check(values)
            if key is not None:
                assert replay(packet, key, "W4") == len(case.ciphertext)
                yield key
                block(key)
        return "TIME_CAP"


def search(packet_path, prior_path, output, stop, language):
    began = awake()
    packet, case = read(packet_path), load_case(packet_path)
    case.lm, case.source_model = c1.paths(language)
    model = Model(case)
    prior = read(prior_path)["certificate"] if prior_path else None
    seed = key_hint(packet, prior)
    entries, counts, selected = [], 0, None
    first, rule = None, "abstain"

    def publish(status):
        write(output, dict(status=status, seed_legal=seed is not None,
                           first_seconds=first, endings_found=counts,
                           exhausted=status == "UNSAT", rule=rule,
                           certificate=selected["witness"] if selected is not None else None,
                           witness=entries[0]["witness"] if entries else None,
                           pool=[{k: v for k, v in row.items() if k not in ("flat", "witness")}
                                 for row in entries], peak_rss_bytes=peak_rss()))

    publish("RUNNING")
    stream = key_stream(packet, case, prior, seed, stop)
    try:
        while True:
            try:
                key = next(stream)
            except StopIteration as done:
                publish(done.value)
                return
            counts += 1
            if first is None:
                first = awake()-began
            text = key["plaintext"]
            entries.append(dict(rank=counts, flat=text_id(text), witness=key,
                                text_sha256=text_hash(text), old4=model.score(text, 4),
                                S=model.score(text)))
            entries.sort(key=lambda row: (-row["S"], row["flat"]))
            del entries[K:]
            for rank, row in enumerate(entries, 1):
                row["rank"] = rank
            pool = c1.Pool(packet_path, case, entries, {})
            selected, rule = c1.choose_c1(pool, c1.ranked(pool))
            publish("C1_PICK" if selected is not None else "RUNNING")
            if selected is not None:
                return
    finally:
        stream.close()


if __name__ == "__main__":
    configure_worker()
    output, stop, packet, prior, assets, language = sys.argv[1:]
    output, packet, assets = map(Path, (output, packet, assets))
    prior = None if prior == "-" else Path(prior)
    c1.ASSETS = assets
    restrict([packet, prior, output, output.with_suffix(".json.tmp"), Path(c1.GUARDS),
              *map(Path, c1.paths(language))])
    search(packet, prior, output, float(stop), language)
