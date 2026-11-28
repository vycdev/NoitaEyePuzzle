"""Reconstruct the exact step 2033 toy stream, including its proposal draws."""

from time import process_time
from unittest.mock import patch

from da2046_model import native
from da2046_run import BUILD, OUT, WORK, checked, checkpoint, clock, oracle
from ft1578_runtime import ROOT, environment, pin, read
from sl2033_model import brute_schedules
from sl2033_run import toy_packet


def audit():
    clock()
    checked()
    archive = ROOT / "results/schedland_2033_20261128/STAGE0.json"
    expected = read(archive)["oracle"]["rows"]
    observed = []
    started = process_time()

    def exact_toy(index, rng):
        grid, move, readers, truth = toy_packet(index, rng)
        schedules, key_count = brute_schedules(grid, move, readers)
        grammar = [bits for bits in range(1 << grid.size) if grid.legal(bits)]
        grid.uniform(rng)
        edits = {"flip": 0, "shift": 0, "swap": 0}
        for _ in range(6):
            for kind in ("flip", "shift", "swap"):
                if grid.proposal(rng.choice(grammar), rng, kind) is not None:
                    edits[kind] += 2
        fingerprint = dict(toy=index, cards=len(move), readers=readers, control=truth is None,
                           candidates=len(grammar), enumerated_keys=key_count, valid=len(schedules),
                           flips=edits["flip"], shifts=edits["shift"], swaps=edits["swap"])
        assert fingerprint == expected[index], (fingerprint, expected[index])
        observed.append(fingerprint)
        return grid, move, readers, truth

    checkpoint("STAGE0_ARCHIVE_START", status="STARTED", frozen=pin(OUT / "FREEZE.json"), source=pin(archive))
    try:
        with patch("da2046_run.toy_packet", exact_toy):
            result = oracle(native(BUILD))
        assert len(observed) == len(expected) == 24
        assert result["brute_deck_bank_pairs"] == sum(row["enumerated_keys"] for row in expected)
    except (AssertionError, TimeoutError, ValueError) as error:
        checkpoint("STAGE0_ARCHIVE_AUDIT", status="FAIL", error=repr(error), verified_draws=len(observed),
                   cpu_s=process_time() - started)
        raise
    checkpoint("STAGE0_ARCHIVE_AUDIT", status="PASS", archive=pin(archive),
               original_draw_fingerprints=observed, frozen=pin(OUT / "FREEZE.json"),
               oracle=result, cpu_s=process_time() - started,
               correction="Initial intake used the archived seed and toy generator but did not "
                          "consume the intervening proposal draws. This checks the actual 24 archive "
                          "toys against the unchanged frozen scorer. The initial oracle remains a "
                          "separate synthetic check.")


if __name__ == "__main__":
    environment(WORK / "tmp")
    audit()
