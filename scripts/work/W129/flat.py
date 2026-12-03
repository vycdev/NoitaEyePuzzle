"""Power against known phase laws with exactly flat phase-averaged ticket counts."""

from collections import Counter
from hashlib import sha256
from pathlib import Path
import random
from time import perf_counter

from phase import LABELS, LENGTHS, Analysis, atlas_rows, mask_runs
from replay import physical_mask_audit
from run import NOTE, OUT, PERIOD_GRID, save, utc
from stress import measure


DOSES = (0, .35, .70, 1)


def build(period, dose, seed):
    rng = random.Random(seed)
    labels = rng.sample(range(LABELS), LABELS)
    banks = [tuple(labels[j // period] for j in range(phase * LABELS, (phase + 1) * LABELS))
             for phase in range(period)]
    assert set(Counter(glyph for bank in banks for glyph in bank).values()) == {period}
    packet = []
    for length in LENGTHS:
        body = []
        for t in range(length):
            while True:
                preferred = rng.random() < dose
                phase_sample = rng.choice(banks[t % period])
                background = rng.randrange(LABELS)
                chosen = phase_sample if preferred else background
                if not body or chosen != body[-1]:
                    body.append(chosen)
                    break
        packet.append(tuple(body))
    return tuple(packet)


def summarize(rows):
    totals = []
    for dose in DOSES:
        group = [r for r in rows if r["dose"] == dose]
        if not group:
            continue
        totals.append({"dose": dose, "packets": len(group),
                       "flags": sum(r["verdict"] == "SIGNAL" for r in group),
                       "nomination_correct": sum(r["true_multiple"] for r in group) if dose else None,
                       "exact_fundamental": sum(r["exact_fundamental"] for r in group) if dose else None,
                       "mean_empirical_collision": sum(r["empirical_collision"] for r in group) / len(group)})
    return totals


def main():
    start, clock = utc(), perf_counter()
    runs = mask_runs(atlas_rows())
    physical_mask_audit(runs)
    analysis = Analysis(runs)
    rows = []
    for index in range(16):
        for period in PERIOD_GRID:
            key = f"W129|flat|{period}|{index}"
            for dose in DOSES:
                packet = build(period, dose, key + "|packet")
                rate = Counter(glyph for body in packet for glyph in body)
                n = sum(rate.values())
                empirical = sum(k * (k - 1) for k in rate.values()) / (n * (n - 1))
                grade = measure(analysis, packet, f"{key}|{dose}", not rows)
                rows.append(dict(grade, index=index, true_period=period, dose=dose,
                                 true_multiple=grade["period"] % period == 0,
                                 exact_fundamental=grade["winner"] == period,
                                 empirical_collision=empirical))
            if len(rows) % 24 == 0:
                print(f"flat: {len(rows)}/384 packets", flush=True)
            if perf_counter() - clock >= 900:
                break
        else:
            continue
        break
    result = summarize(rows)
    protocol = NOTE.read_text().split("### Follow-up D")[1].split("## Results")[0]
    save(OUT / "flat.json", {"start_utc": start, "end_utc": utc(),
                             "elapsed_seconds": perf_counter() - clock,
                             "protocol_sha256": sha256(protocol.encode()).hexdigest(),
                             "script_sha256": sha256(Path(__file__).read_bytes()).hexdigest(),
                             "expected": 384, "completed": len(rows), "summary": result, "rows": rows})
    print({"completed": len(rows), "summary": result}, flush=True)


if __name__ == "__main__":
    main()
