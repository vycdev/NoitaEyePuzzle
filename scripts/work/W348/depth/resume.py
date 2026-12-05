"""Resume checked support catalogs if the archived comparison closed early."""

from array import array
from hashlib import sha256
import json
import sys
import time

import search
from independent import release_demands
from physical import HOLD, LAWS, PARTITION, ROOT, hex_digest, read_eyes, require
from search import (
    LIMIT, RESULTS, SCRATCH, Compare, cpu, native, paired_demands, replay_fragments, utc, write,
)


def restore_positive(bank, row, interval, library, scratch, deadline):
    start, stop, records, candidates, expected = interval
    available = deadline - time.process_time()
    if available < 0.1:
        raise TimeoutError("No CPU left to restore a positive support fragment")
    proof, output = scratch / "restore.proof", scratch / "restore.supports"
    args = bank.independent.params(row.rank, bank.cap)
    stats = (native.U64 * 5)()
    code = library.make(*args, start, records, available * 0.66, stats, bytes(proof))
    if code == -1 and stats[2] < records:
        raise TimeoutError("Positive support regeneration capped")
    require(code in (0, -1) and list(stats[1:4]) == [stop - start, records, candidates]
            and sha256(proof.read_bytes()).hexdigest() == expected, "Positive recipe changed")
    available = deadline - time.process_time()
    if available <= 0:
        raise TimeoutError("No CPU left to recheck a positive support fragment")
    checked = (native.U64 * 3)()
    status = library.check(*args, start, int(stop == row.menu), available, checked, bytes(proof), bytes(output))
    if status == -1:
        raise TimeoutError("Rechecking the restored positive support fragment capped")
    require(status == 0 and list(checked) == [stop, records, candidates], "Recomputed support mask audit failed")
    recovered = array("Q")
    with output.open("rb") as stream:
        recovered.frombytes(stream.read())
    require(len(recovered) == candidates, "Missing candidate masks")
    proof.unlink()
    output.unlink()
    return [(mask, row.rank) for mask in recovered]


class Resume(Compare):
    def __init__(self, law, wire, coordinates, traces, times, inverse, saved, recipe, scratch, deadline):
        super().__init__(law, wire, coordinates, traces, times, inverse,
                         saved["improvements"][-1]["cycle_orders"])
        self.floor = saved["floor"]
        require(self.upper() == saved["upper"] and self.upper() >= self.floor,
                "Sealed row-reset bound did not replay")
        self.improvements[0]["source"] = "previous_row_reset_upper"
        self.floors = {int(period): cap for period, cap in saved["marginal_floors"].items()}
        self.exclusions = {tuple(caps): proof for caps, proof in saved["exclusions"]}
        self.old = {(row["period"], row["ceiling"]): row for row in saved["catalogs"]}
        self.recipe = recipe
        self.scratch, self.deadline = scratch, deadline
        self.restored = []

    def bank(self, period, cap):
        existing = (period, cap) in self.banks
        bank = super().bank(period, cap)
        if existing or (period, cap) not in self.old:
            return bank
        prior = self.old[period, cap]
        rows = self.recipe[f"{period}/{cap}"]
        require(set(rows) == {row.rank for row in bank.rows}, "Resumed anchor order differs")
        positives, checked = 0, 0
        for row in bank.rows:
            for interval in rows[row.rank]:
                start, stop, records, candidates, _ = interval
                require(row.covered == start < stop <= row.menu, "Resumed interval has a gap")
                if candidates:
                    recovered = restore_positive(bank, row, interval, self.native,
                                                 self.scratch, self.deadline)
                    bank.supports.extend(recovered)
                    positives += 1
                row.replay.append(interval)
                row.covered = stop
                row.proofs += records
                row.survived += candidates
                checked += stop - start
        while bank.index < len(bank.rows) and bank.rows[bank.index].covered == bank.rows[bank.index].menu:
            bank.index += 1
        require(bank.complete == prior["complete"] and checked == prior["covered"]
                and len(bank.supports) == prior["stored"], "Resumed catalog totals differ")
        self.restored.append({"period": period, "cap": cap, "covered": checked,
                              "regenerated_positive_fragments": positives, "supports": len(bank.supports)})
        return bank


def main(law):
    require(law in LAWS, "Unknown reset law")
    start = cpu()
    wall = time.monotonic()
    saved = json.loads((RESULTS / f"{law}_depth.json").read_text())
    existing = saved["cpu_seconds"] + saved["previous_cpu_seconds"]
    if (saved["compare_to_archived"] != "EXCLUDED_THROUGH_56"
            or saved["upper"] == saved["floor"] or LIMIT - existing < 90):
        print(f"{law} does not meet the frozen continuation conditions", flush=True)
        return
    started = utc()
    for source, value in saved["followup_source_pins"].items():
        path = (ROOT / "scripts/work/W315/incumbent.py" if source == "incumbent.py"
                else search.Path(search.__file__).with_name(source))
        require(sha256(path.read_bytes()).hexdigest() == value, "Comparison source changed before resume")

    scratch = SCRATCH / f"{law}_resume"
    scratch.mkdir(exist_ok=True)
    for library in ("catalog", "audit", "pairs"):
        link = scratch / f"{library}.dylib"
        if not link.exists():
            link.symlink_to(SCRATCH / link.name)
    native.BULK = scratch
    search.SCRATCH = scratch
    wire, other, coordinates = read_eyes()
    times, traces, conflicts = paired_demands(wire, other, law, HOLD, 83)
    inverse = release_demands(other, law, HOLD, 83)
    require(not conflicts and times == inverse, "Resumed eye frame disagrees")
    raw = json.loads((SCRATCH / f"{law}_depth_recipe.json").read_text())
    recipe = {key: {int(rank): entries for rank, entries in rows.items()} for key, rows in raw.items()}
    require(hex_digest(recipe) == saved["recipe_sha256"], "Saved proof recipe pin changed")
    deadline = time.process_time() + LIMIT - existing - (cpu() - start) - 23
    search.ARCHIVED_FLOOR = sum(PARTITION) + 1
    optimizer = Resume(law, wire, coordinates, traces, times, inverse, saved, recipe, scratch, deadline)
    failure = None
    try:
        active, turns = optimizer.search(deadline)
    except TimeoutError as error:
        failure, turns = str(error), sum(optimizer.visits.values())
        active = optimizer.open_splits()
    catalogs, next_recipe = optimizer.export_banks()
    remaining = LIMIT - existing - (cpu() - start) - 6
    fragments = replay_fragments(optimizer, max(0, min(15, remaining)))
    write(SCRATCH / f"{law}_resume_recipe.json", next_recipe)
    status = "EXACT" if optimizer.floor == optimizer.upper() else "UNKNOWN"
    receipt = {
        "law": law, "status": status, "floor": optimizer.floor, "upper": optimizer.upper(),
        "start_floor": saved["floor"], "start_upper": saved["upper"], "marginal_floors": optimizer.floors,
        "improvements": optimizer.improvements, "restored": optimizer.restored, "open_lowest_splits": active,
        "visits": sorted(optimizer.visits.items()), "catalogs": catalogs, "replayed_fragments": fragments,
        "recipe_sha256": hex_digest(next_recipe), "turns": turns, "restoration_blocker": failure,
        "exclusions": [[caps, proof] for caps, proof in sorted(optimizer.exclusions.items())],
        "joins": [[caps, join.complete, join.counts, [join.i, join.j, join.cursor]]
                  for caps, join in sorted(optimizer.joins.items())],
        "source_sha256": sha256(search.Path(__file__).read_bytes()).hexdigest(),
        "started_utc": started, "finished_utc": utc(),
        "wall_seconds": time.monotonic() - wall, "cpu_seconds": cpu() - start, "previous_cpu_seconds": existing,
    }
    require(receipt["cpu_seconds"] + existing + 3 <= LIMIT, "Continuation overspent its law CPU budget")
    write(RESULTS / f"{law}_resume.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("law", "status", "floor", "upper",
                                                  "cpu_seconds", "wall_seconds")}), flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
