"""Solve and seal a synthetic pattern and copy-hint packet."""
from hashlib import sha256
import json
from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import read, utc, write
from jc1962_cases import absent_letters, replay, replay_class
from jc1962_model import next_key
from jl1966_cases import at_zero
from jw1972_model import RetractingJoin
from wj1969_windows import agrees, equalities
import mf1956_worker as guard


def solve(path, enumerate_classes):
    started = process_time()
    packet = read(path)
    case = at_zero({key: val for key, val in packet.items() if key != "windows"})
    puzzle = RetractingJoin(case, packet["windows"])
    built = process_time()
    model = puzzle.model
    classes = 0
    last = -5.0
    last_retractions = -1
    first_cpu = None
    rejects = 0

    def save(status):
        elapsed = process_time() - started
        write(path.with_name("status.json"), dict(status=status, utc=utc(),
            shape=model.shape(), build_cpu_seconds=round(built - started, 6),
            search_cpu_seconds=round(elapsed - (built - started), 6),
            first_key_cpu_seconds=first_cpu, class_count_lower_bound=classes,
            retractions=puzzle.retractions, segments_total=len(puzzle.segments),
            rejected_relaxations=rejects, solver=model.solver.accum_stats()))
        return elapsed

    def progress():
        nonlocal last, last_retractions
        if process_time() - started - last >= 5 or len(puzzle.retractions) != last_retractions:
            last = save("ENUMERATING" if classes else "SEARCHING")
            last_retractions = len(puzzle.retractions)

    def observe():
        nonlocal rejects
        rejects += 1

    try:
        witness = puzzle.first_key(progress, observe)
        if witness is None:
            save(puzzle.disposition)
            return
        retained = [puzzle.segments[i].span for i in puzzle.active]
        absent = absent_letters(case)
        first_cpu = round(process_time(), 6)
        seen = set()
        with path.with_name("classes.ndjson").open("x") as ledger:
            while witness is not None:
                replay(case, witness)
                plain = witness["plaintext"]
                assert agrees(plain, equalities(retained))
                canonical = json.dumps(replay_class(plain, absent), separators=(",", ":"))
                fingerprint = sha256(canonical.encode()).hexdigest()
                assert fingerprint not in seen
                seen.add(fingerprint)
                if not classes:
                    write(path.with_name("witnesses.json"), [witness])
                ledger.write(json.dumps(dict(sha256=fingerprint, cpu=round(process_time(), 6))) + "\n")
                ledger.flush()
                classes += 1
                if not enumerate_classes:
                    save("KEY")
                    return
                last = save("ENUMERATING")
                model.block_replay(plain)
                witness = next_key(model, progress, observe)
        save("CLASSES_EXHAUSTED")
    finally:
        model.solver.delete()


if __name__ == "__main__":
    work, command, path, *args = sys.argv[1:]
    guard.WORK = Path(work)
    guard.check_limit()
    if command == "solve":
        solve(Path(path), args == ["enumerate"])
    elif command == "toys":
        from jw1972_toys import validate

        validate(Path(path))
    elif command == "known-key":
        from jw1972_toys import known_key

        known_key(Path(path), *map(Path, args))
    else:
        raise ValueError(command)
