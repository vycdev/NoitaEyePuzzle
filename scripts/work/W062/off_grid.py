"""Fresh phase-only controls outside the clock menu, plus exact capacity witnesses."""

from fractions import Fraction
import json
from pathlib import Path
import time

from phase_lag import (
    BODY_COUNT, MODULUS, N, NOTE, PERIODS, RESULTS, SOURCE, Unavailable,
    audited_menu, build_pair, count_menu, read_runes, sha, utc,
)
from source_null import BANDS, EVALUATION, REFERENCE, REFERENCE_COUNT, TEST_COUNT

PERIOD_MENU = range(2, 17)
OFF_GRID = (3, 5, 6, 7, 9, 10, 16)
FIRST_PER_CELL = 4
OUTPUT = RESULTS / "OFF_GRID.json"


def chart_capacity(packet):
    sizes = {}
    admitted = {}
    for period in PERIOD_MENU:
        positions = [set() for _ in range(period)]
        for body in packet:
            for t, glyph in enumerate(body):
                positions[t % period].add(glyph)
        sizes[period] = max(map(len, positions))
        if sizes[period] <= 26:
            charts = [sorted(support) + sorted(set(range(N)) - support) for support in positions]
            assert all(sorted(chart) == list(range(N)) for chart in charts)
            inverse = [{glyph: x for x, glyph in enumerate(chart)} for chart in charts]
            clear = [bytes(inverse[t % period][glyph] for t, glyph in enumerate(body))
                     for body in packet]
            assert max(max(body) for body in clear) < 26
            rebuilt = [bytes(charts[t % period][letter] for t, letter in enumerate(body))
                       for body in clear]
            assert rebuilt == packet
            admitted[period] = sha(b"".join(map(bytes, charts)))
    return {"minimum_source_inventory_by_period": sizes, "witness_chart_sha256": admitted}


def main():
    start = utc()
    clock = time.perf_counter()
    source = SOURCE.read_bytes()
    poems = read_runes(source)
    note = NOTE.read_text().split("### Follow-up D — Clock periods outside the calibration grid\n", 1)[1]
    protocol = note.split("\n## Results\n", 1)[0].split("\n### Follow-up", 1)[0]
    ref_bytes, eval_bytes = REFERENCE.read_bytes(), EVALUATION.read_bytes()
    refs = json.loads(ref_bytes)
    evaluation = json.loads(eval_bytes)
    assert refs["source_sha256"] == sha(source) and evaluation["reference_sha256"] == sha(ref_bytes)
    pools = [list(map(Fraction, cell["maxima"])) for cell in refs["cells"].values()]
    controls = {}
    for period in OFF_GRID:
        rows = []
        for band, runes in enumerate(BANDS):
            namespace = f"W062-off-grid-clock-band-{band}"
            for number in range(1, FIRST_PER_CELL + 1):
                ciphertext, plaintext, records = build_pair(poems, period, number, namespace, runes)
                packet = ciphertext["phase"]
                row = {"band": band, "number": number}
                if len(packet) != BODY_COUNT:
                    rows.append({**row, "incomplete": records["phase"]["bodies"]})
                    continue
                try:
                    wrong_counts, wrong_scores = audited_menu(packet, MODULUS)
                    true_counts, true_scores = audited_menu(packet, period)
                    assert true_counts == count_menu(plaintext["phase"], period)
                    wrong_source, wrong_source_scores = audited_menu(plaintext["phase"], MODULUS)
                except Unavailable as issue:
                    rows.append({**row, "incomplete": str(issue)})
                    continue
                threshold = max(wrong_scores.values())
                largest_certain = max(sum(x >= threshold for x in pool) for pool in pools)
                largest_possible = max(
                    sum(x >= threshold for x in pool) + REFERENCE_COUNT - len(pool)
                    for pool in pools
                )
                capacity = chart_capacity(packet)
                assert period in capacity["witness_chart_sha256"]
                rows.append({
                    **row, "cipher_sha256": sha(b"".join(packet)),
                    "wrong_modulus_max": str(threshold),
                    "wrong_modulus_source_max": str(max(wrong_source_scores.values())),
                    "true_modulus_max": str(max(true_scores.values())),
                    "wrong_modulus_source_equal_counts": sum(
                        wrong_counts[d] == wrong_source[d] for d in wrong_counts
                    ),
                    "wrong_modulus_score_deltas": {
                        d: str(wrong_scores[d] - wrong_source_scores[d]) for d in wrong_scores
                    },
                    "tail_exceedances": [largest_certain, largest_possible],
                    "capacity": capacity,
                })
        controls[period] = {
            "definite_flags": sum(row["tail_exceedances"][1] <= 9
                                  for row in rows if "tail_exceedances" in row),
            "possible_flags": sum(row["tail_exceedances"][0] <= 9
                                  for row in rows if "tail_exceedances" in row),
            "incomplete": sum("incomplete" in row for row in rows),
            "rows": rows,
        }
        print("off-grid", period, {k: v for k, v in controls[period].items() if k != "rows"}, flush=True)
    capacity_cases = []
    for period in PERIODS:
        for band, runes in enumerate(BANDS):
            namespace = f"W062-source-null-evaluation-band-{band}"
            for number in range(1, TEST_COUNT + 1):
                packet, _, _ = build_pair(poems, period, number, namespace, runes)
                packet = packet["feedback"]
                original = evaluation["cells"][f"{period}/{band}"]["rows"][number - 1]["feedback"]
                assert sha(b"".join(packet)) == original["cipher_sha256"]
                capacity_cases.append({
                    "period": period, "band": band, "number": number,
                    **chart_capacity(packet),
                })
    result = {
        "start_utc": start, "end_utc": utc(),
        "elapsed_seconds": time.perf_counter() - clock,
        "protocol_sha256": sha(protocol.encode()),
        "script_sha256": sha(Path(__file__).read_bytes()), "source_sha256": sha(source),
        "verse_reference_sha256": sha(ref_bytes), "verse_evaluation_sha256": sha(eval_bytes),
        "off_grid": controls,
        "stress_vulnerable": any(row["definite_flags"] >= 3 for row in controls.values()),
        "feedback_capacity_cases": capacity_cases,
    }
    OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print("witness-bearing feedback cases",
          sum(bool(row["witness_chart_sha256"]) for row in capacity_cases), flush=True)


if __name__ == "__main__":
    main()
