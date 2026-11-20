"""Verify archived layouts and compare exact clause streams before puzzle search."""
from array import array
from hashlib import sha256
from pathlib import Path
import sys

from cl1466_engine import load_case
import kn25_1493_eager as frozen
from ro25_inputs import ORDER, from_data, menu, verify_shuffle
import ro25b_checks as checks
import ro25b_eager as guarded
from ro25b_refute import refute
from ro25b_roots import prepare
from ro25b_runtime import (
    Job, OUT, PYTHON, ROOT, WORK, checked, checkpoint, committed, pin, read, setup, supervise, write,
)

ARCHIVE = ROOT / "generated/ro25_1504"
RO25 = ROOT / "results/readersoff25_1504_20261120"
FRESH25 = ROOT / "results/fresh25_1498_20261120"
FROZEN = ROOT / "results/known25_1493_20261120/FREEZE.json"
HERE = Path(__file__).resolve()


class ClauseStream:
    """Hash ordered signed 32-bit literals and one zero separator per clause."""

    def __init__(self):
        self.digest = sha256()
        self.buffer = array("i")
        assert self.buffer.itemsize == 4

    def add_clause(self, clause):
        self.buffer.extend(clause)
        self.buffer.append(0)
        if len(self.buffer) >= 65536:
            self.flush()

    def flush(self):
        if sys.byteorder != "little":
            self.buffer.byteswap()
        self.digest.update(self.buffer)
        del self.buffer[:]

    def result(self):
        self.flush()
        return self.digest.hexdigest()


def compare(packet, root, output):
    case, domains = load_case(packet), read(root)
    stream = ClauseStream()
    engine = guarded.build(stream, case, domains, "E+P")
    if hasattr(engine, "empty_emission"):
        write(output, dict(status="EMPTY_EMISSION", edge=list(engine.empty_emission)))
        return
    expected = stream.result()
    counts = engine.formula.counts()
    phases = engine.formula.phases
    del engine
    stream = ClauseStream()
    engine = frozen.build(stream, case, domains, "E+P")
    actual = stream.result()
    write(output, dict(status="SAME" if actual == expected else "DIFFERENT",
                       guarded_sha256=expected, frozen_sha256=actual,
                       guarded_counts=counts, frozen_counts=engine.formula.counts(),
                       phases_match=phases == engine.formula.phases))
    assert actual == expected and counts == engine.formula.counts() and phases == engine.formula.phases


def verify_archives():
    for receipt in ("CENSUS.json", "CENSUS_INPUTS.json", "CLOSEOUT.json", "PINS.json"):
        committed(RO25 / receipt, "191ea3c10")
    committed(FRESH25 / "FRESH_ROOTS.json", "976a2e3ad")
    committed(FROZEN, "67c0e5b66")
    freeze = read(FROZEN)
    dependency_pins = [*freeze["deps"], *freeze["sources"], *(x["copy"] for x in freeze["copies"])]
    for spec in dependency_pins:
        checked(spec)
    pins = read(RO25 / "PINS.json")
    for spec in pins["code"]:
        checked(spec)
    for row in pins["copies"]:
        checked(row["local"])
    manifest = read(checked(read(RO25 / "CLOSEOUT.json")["bulk_manifest"]))
    census_specs = [spec for spec in manifest if Path(spec["path"]).is_relative_to(ARCHIVE / "census")]
    mismatches = []
    for spec in census_specs:
        try:
            checked(spec)
        except (AssertionError, OSError):
            mismatches.append(str(Path(spec["path"]).relative_to(ARCHIVE / "census")))
    assert len(census_specs) >= len(ORDER)
    return manifest, census_specs, mismatches, dependency_pins, pins


def validate():
    checkpoint("STAGE0_START", status="VERIFYING_ARCHIVES_AND_CLAUSE_STREAMS")
    manifest, census_files, mismatches, deps, pins = verify_archives()
    archived = read(RO25 / "CENSUS.json")["cases"]
    specs = read(RO25 / "CENSUS_INPUTS.json")["cases"]
    cases = {label: from_data(read(checked(specs[label]["input"]))) for label in ORDER}
    verify_shuffle(cases["en0"], cases["null_en0"])
    layouts = menu()
    layout_index = {row["id"]: row for row in layouts}

    def dev(labels):
        records = {}
        for label in labels:
            old = archived[label]
            if any(Path(name).parts[0] == label for name in mismatches):
                scan = yield from refute(cases[label], layouts, WORK / "census-repair" / label)
                survivors = scan["survivors"]
            else:
                survivors = read(checked(old["scan"]))["survivors"]
                assert survivors == old["survivors"]
            assert len(survivors) == 1 and old["true_layout"] in (None, survivors[0])
            entries = {}
            for name in survivors:
                entry = yield from prepare(cases[label], layout_index[name],
                                           WORK / "dev" / "roots" / label / name)
                assert entry["root_state"] == "ROOT_COMPLETE"
                entries[name] = entry
            records[label] = entries
        return records

    first, second = supervise(dev(ORDER[::2]), dev(ORDER[1::2]))
    entries = first | second
    write(OUT / "DEV_ROOTS.json", entries)
    archive_entries = []
    for spec in manifest:
        root = Path(spec["path"])
        if root.name == "root.json" and (root.parent / "packet.json").is_file():
            packet = next(row for row in manifest if Path(row["path"]) == root.parent / "packet.json")
            archive_entries.append((f"1504/{root.parent.relative_to(ARCHIVE)}", checked(packet), checked(spec)))
    for label, entry in read(FRESH25 / "FRESH_ROOTS.json")["cases"].items():
        archive_entries.append((f"1498/{label}", checked(entry["packet"]), checked(entry["root"])))
    for label, rows in entries.items():
        for name, entry in rows.items():
            archive_entries.append((f"1504/reexported/{label}/{name}",
                                    checked(entry["packet"]), checked(entry["root"])))

    def digests(rows):
        records = {}
        for index, packet, root in rows:
            directory = WORK / "clause-audit" / index
            output = directory / "digest.json"
            argv = [PYTHON, "-B", HERE, "compare", packet, root, output]
            timing = yield Job(directory / "worker", 180, lambda _: argv)
            assert not timing["watchdog"]
            records[index] = dict(**read(output), packet=pin(packet), root=pin(root))
        return records

    left, right = supervise(digests(archive_entries[::2]), digests(archive_entries[1::2]))
    hashes = left | right
    assert hashes["1504/toys/07/floor-01"]["status"] == "EMPTY_EMISSION"
    assert all(hashes[key]["status"] == "SAME" for key in hashes
               if key.startswith(("1498/", "1504/reexported/")))
    checkpoint("CLAUSE_STREAMS", status="PASS", roots=hashes,
               identical=sum(row["status"] == "SAME" for row in hashes.values()),
               empty=sum(row["status"] == "EMPTY_EMISSION" for row in hashes.values()))

    finish_checks(census_files, mismatches, deps, pins)


def finish_checks(census_files, mismatches, deps, pins):
    evens, supplied = supervise(checks.toys(range(0, 12, 2), None), checks.supplied(None))
    odds, = supervise(checks.toys(range(1, 12, 2), None))
    toy_rows = sorted(evens + odds, key=lambda row: row["trial"])
    assert [row["trial"] for row in toy_rows] == list(range(12))
    toy07 = toy_rows[7]["checks"]["floor-01"]
    assert toy07["lazy"]["status"] == toy07["eager"]["status"] == "UNSAT"
    assert toy07["eager"]["empty_emission"]
    checkpoint("STAGE0", status="PASS", toys=toy_rows, supplied=supplied,
               legal_pairs=sum(sum(row["legal_layout_and_key_counts"].values()) for row in toy_rows),
               multi_text_toys=sum(row["distinct_union_texts"] > 1 for row in toy_rows),
               census_verified=len(census_files)-len(mismatches), census_mismatches=mismatches,
               archived_census=pin(RO25 / "CENSUS.json"), census_inputs=pin(RO25 / "CENSUS_INPUTS.json"),
               union_freeze=pin(FROZEN), dependencies=deps, refuter_and_tables=pins)


if __name__ == "__main__":
    setup()
    if sys.argv[1] == "compare":
        compare(*map(Path, sys.argv[2:]))
    elif sys.argv[1] == "checks":
        assert read(OUT / "CLAUSE_STREAMS.json")["status"] == "PASS"
        _, *archive = verify_archives()
        finish_checks(*archive)
    else:
        assert sys.argv[1] == "validate"
        validate()
