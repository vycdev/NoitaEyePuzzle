"""Attribute every W330 compatible digit comparison to fixed physical cells."""

import json
import time
from collections import Counter
from pathlib import Path

import replay
from row_match import NOMINATED, PAIRS, RESULT, file_info, now, save


def main():
    start, wall, cpu = now(), time.monotonic(), time.process_time()
    receipt = json.loads((RESULT / "primary.json").read_text())
    rows, canonical, owners, _ = replay.reconstruct()
    depths, masks, edges, sides = replay.replay_geometry(canonical, owners)
    totals, at_zero = Counter(), {}
    for pair in PAIRS:
        a, b = pair
        name = "/".join(pair)
        depth = depths[pair]
        frame_matches = rows[a][0] == rows[b][0]
        projected = depth + (depth + 1) // 2
        for p in pair:
            assert [col for col, (raw, _) in enumerate(owners[p]) if 0 < raw <= depth] == list(
                range(1, projected + 1))
        assert rows[a][1:1 + projected] == rows[b][1:1 + projected]
        origin = receipt["menu"][name]
        literal, bijective, residual = origin["at_zero"]
        assert literal >= (projected + 1 if frame_matches else 0)
        if not frame_matches:
            assert literal == 0
        at_zero[name] = dict(depth=depth, projected=projected, frame_matches=frame_matches,
                             predicted_literal=projected + 1 if frame_matches else 0,
                             observed_literal=literal, bijective=bijective,
                             residual=residual, first_fork_raw=depth + 1,
                             raw_frame_values=[canonical[p][0] for p in pair],
                             first_fork_values=[canonical[p][depth + 1] for p in pair])
        encoding, width = receipt["encoding"], len(rows[b])
        for offset, (enc_span, enc_residual) in enumerate(zip(origin["bijective"], origin["residual"])):
            i, j = divmod(offset, width)
            span = encoding.index(enc_span)
            counts = Counter()
            for step in range(span):
                col_a, col_b = i + step, j + step
                raw_a, slot_a = owners[a][col_a]
                raw_b, slot_b = owners[b][col_b]
                if raw_a == raw_b and 0 < raw_a <= depth and slot_a == slot_b:
                    counts["aligned_opening"] += 1
                elif raw_a == 0 or raw_b == 0:
                    counts["frame_involved"] += 1
                elif edges[pair].get((col_a, col_b)):
                    counts["atlas"] += 1
                elif col_a in masks[a] or col_b in masks[b]:
                    counts["other_fixed"] += 1
                else:
                    counts["mutable"] += 1
            assert sum(counts.values()) == span
            assert counts["mutable"] == encoding.index(enc_residual)
            if not offset:
                at_zero[name]["attribution"] = counts
            totals.update(counts)
    row_1_clock_max = max(raw - 1 for entries in owners.values() for raw, _ in entries)
    atlas_clock_min = min(clock for _, clock in sides)
    assert row_1_clock_max < atlas_clock_min
    nominated = at_zero["/".join(NOMINATED)]
    result = dict(start_utc=start, end_utc=now(), cpu_seconds=time.process_time() - cpu,
                  wall_seconds=time.monotonic() - wall, all_origins=receipt["menu_size"],
                  all_origins_attribution=totals, named_origins=at_zero,
                  nominated=nominated, max_row_1_body_clock=row_1_clock_max,
                  min_atlas_body_clock=atlas_clock_min,
                  input=file_info(RESULT / "primary.json"), script=file_info(Path(__file__).resolve()))
    save("projection.json", result)
    print("Nominated", nominated)
    print("All origins", totals, "clock bounds", row_1_clock_max, atlas_clock_min)

if __name__ == "__main__":
    main()
