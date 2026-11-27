"""Check the Noita width receipts without accessing the Eye input."""
from fractions import Fraction
from math import isclose
import sys

from ft1578_runtime import environment, free_disk, pin, read, verify
from pe1952_detector import VERSION, toys
import pw1953_practice as practice
from pw1953_run import verify_plan, verified_tables
from pw1953_test import COUNTS, MIN_ACCEPTED, PRIMARY, TARGET, ranges

OUT = practice.OUT


def intake():
    assert not (OUT / "STAGE0.json").exists()
    practice.checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    archive = read(practice.prior.OUT / "DISJOINT_FREEZE.json")
    assert archive["version"] == VERSION
    for spec in archive["code"]:
        verify(spec)
    with practice.local_sources():
        practice.prepare_sources()
        replay = practice.replay()
    practice.checkpoint("STAGE0", status="PASS", historical_code=archive["code"],
                        replay=replay, free_bytes=free_disk(), detector_toys=toys(),
                        ledger_paths=["notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json"],
                        prior_facts=[20, 144, 145, 146, 147, 148], exact_repeat=False,
                        eye_input_reads=0)


def table_audit(tables):
    total, valid = 0, 0
    for table in tables.values():
        assert set(map(int, table)) == set(COUNTS)
        for n, bins in table.items():
            assert set(map(int, bins)) == set(ranges(int(n)))
            for cell in bins.values():
                total += 1
                if cell["interval"] is None:
                    continue
                valid += 1
                assert cell["attempted"] >= cell["accepted"] >= MIN_ACCEPTED
                mass = {Fraction(k): p for k, p in cell["mass"].items()}
                assert isclose(sum(mass.values()), 1, abs_tol=1e-9)
                for endpoint, probability in zip(cell["interval"], (.025, .975), strict=True):
                    q = Fraction(endpoint)
                    assert q in mass
                    low = sum(p for x, p in mass.items() if x < q)
                    assert low <= probability + 1e-9 <= low + mass[q] + 2e-9
    return dict(cells=total, populated=valid, missing=total-valid)


def pilot_audit(tables):
    pilot = read(OUT / "STAGE2.json")
    verify(pilot["draw_receipt"])
    decks = read(OUT / "PILOT_DECKS.json")
    n_scored = nulls = 0
    for a, rows in decks.items():
        assert len(rows) == 20
        for row in rows:
            nulls += len(row["null_links"])
            if row["value"] is None:
                continue
            n_scored += 1
            selected = row["selected_links"]
            assert len(selected) == TARGET
            s, m = [sum(link[k] for link in selected) for k in (1, 2)]
            assert 20 <= m <= 30 and row["shared"] == m and row["survivors"] == s
            assert Fraction(row["value"]) == Fraction(s, m)
        for b, table in tables.items():
            cut = table[str(TARGET)][str(PRIMARY)]["interval"]
            values = [Fraction(row["value"]) for row in rows if row["value"] is not None]
            below = above = 0
            if cut is not None:
                lo, hi = map(Fraction, cut)
                below = sum(x < lo for x in values)
                above = sum(x > hi for x in values)
            cell = pilot["matrix"][a][b]
            assert cell["scored"] == (0 if cut is None else len(values))
            assert cell["excluded"] == below + above
    assert pilot["controls"]["links"] == nulls
    assert pilot["controls"]["panels"] == 8 * sum(map(len, decks.values()))
    return dict(known_law_deck_scores=n_scored, matrix_cells=len(decks)**2,
                replacement_links=nulls)


def closeout():
    verify_plan()
    tables = verified_tables(require_pushed=False)
    stage2 = read(OUT / "STAGE2.json")
    eye = read(OUT / "STAGE3.json")
    access = read(OUT / "EYE_ACCESS.json")
    assert (eye is not None) == (access is not None)
    if stage2["status"] == "FAIL":
        assert eye is None
    phases = [read(OUT / f"STAGE{i}.json") for i in range(4)]
    phases.append(read(OUT / "PILOT_SAMPLER_FREEZE.json"))
    timing = sum(phase["cpu_seconds"] for phase in phases if phase is not None)
    scratch_bytes = sum(path.stat().st_size for path in practice.WORK.rglob("*") if path.is_file())
    practice.checkpoint("CLOSEOUT", status="PASS", tables=table_audit(tables),
                        pilot=pilot_audit(tables), eye_input_reads=int(eye is not None),
                        total_stage_cpu_seconds=round(timing, 6),
                        ignored_scratch_bytes=scratch_bytes,
                        frozen_protocol=pin(OUT / "PROTOCOL.json"))


if __name__ == "__main__":
    environment(practice.WORK)
    practice.tick()
    {"intake": intake, "closeout": closeout}[sys.argv[1]]()
