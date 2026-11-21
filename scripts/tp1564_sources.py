"""Reserve unused public prose from exact metadata paths named by prior receipts."""
from pathlib import Path
from unittest.mock import patch

from tp1564_runtime import ARCHIVE, OUT, WORK, pin, read, verify
import ug1560_sources as prior
from fg1389_sources import evidence_record

SOURCE_1558 = Path("results/tiecorrob360_1558_20261121")
SOURCE_1561 = Path("results/easyplant360_1561_20261121")
ORDER_SEED = 156433029


def allowed(path):
    return not any(part.startswith(("longjob", "coregate360_1551", "cg1551",
                                    "untiedfloor_1562", "flatlaw_1563"))
                   for part in Path(path).parts)


def reserve(deadline):
    history = prior.history
    accepted_path = ARCHIVE / "SOURCE_RESERVATION.json"
    rejected_path = ARCHIVE / "source-preflight/SOURCE_RESERVATION.json"
    previous = read(accepted_path)
    path_names = sorted(path for path in previous["metadata"] if allowed(path))
    supplemental = [
        accepted_path, rejected_path, SOURCE_1558 / "SOURCE_RESERVATION.json",
        Path("notes/EASYPLANT360_20261121.md"), Path("notes/TIELADDER_20261121.md"),
        Path("notes/TIEBAG360_20261121.md"), Path("notes/UNTIEDGATE330_20261121.md"),
        *[Path(row["path"]) for row in previous["inherited_receipts"] if allowed(row["path"])],
    ]
    assert all(path.is_file() for path in supplemental)
    exact_audit_paths = tuple(f":(literal){path}" for path in sorted(set(path_names) | set(map(str, supplemental))))
    original_prior = history.prior_records
    archive_cache = Path(previous["cache"][0]["path"]).parent

    def metadata_paths(revision):
        lines = history.git("ls-tree", "-r", "--format=%(objectname) %(path)",
                            revision, "--", *path_names).decode().splitlines()
        rows = {path: blob for blob, path in (line.split(" ", 1) for line in lines)}
        assert set(rows) == set(path_names)
        for path, blob in rows.items():
            assert blob == previous["metadata"][path]["git_blob"], path
        return rows

    def prior_records(revision, tables):
        rows, used, receipts, inventory, scope = original_prior(revision, tables)
        for path in (accepted_path, rejected_path, SOURCE_1558 / "SOURCE_RESERVATION.json"):
            for book in history.descriptors(read(path)):
                record = evidence_record(book)
                rows.append(record)
                used.update(identity.casefold() for identity in record["ids"])
            receipts.append(pin(path))
        return rows, used, receipts, inventory, scope

    previous_seed = history.Random

    def source_order(seed):
        assert seed == 156033030
        return previous_seed(ORDER_SEED)

    with (patch.object(prior, "OUT", OUT),
          patch.object(prior, "WORK", WORK),
          patch.object(prior, "FIRST_RESERVATION", rejected_path),
          patch.object(history, "metadata_paths", metadata_paths),
          patch.object(history, "prior_records", prior_records),
          patch.object(history, "AUDIT_PATHS", exact_audit_paths),
          patch.object(history, "Random", source_order)):
        for spec in previous["cache"]:
            assert Path(spec["path"]).parent == archive_cache
            verify(spec)
        prior.reserve(deadline)
    result = read(OUT / "SOURCE_RESERVATION.json")
    result["source_order_seed"] = ORDER_SEED
    result["source_order_seed_1560"] = 156033030
    result["audit_scope"] = [*path_names, *map(str, supplemental)]
    result["notes_1561_works"] = "Step 1561 reused the 1558 practice plants"
    from tp1564_runtime import write
    write(OUT / "SOURCE_RESERVATION.json", result)


if __name__ == "__main__":
    import sys
    reserve(float(sys.argv[1]))
