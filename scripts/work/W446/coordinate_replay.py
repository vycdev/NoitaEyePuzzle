"""Independent sorted-coordinate encoder for W446."""

from functools import lru_cache

from work.W417.replay import physical_replay, read_physical, target_rows


@lru_cache(maxsize=None)
def block_map(width, layout, rows, columns):
    occupied = sorted((r, c) for r in range(5) for c in range(6))[:width]
    if layout == "row_column":
        filled = occupied
        visited = sorted(occupied, key=lambda rc: (columns.index(rc[1]), rows.index(rc[0])))
    elif layout == "column_row":
        filled = sorted(occupied, key=lambda rc: (rc[0], columns.index(rc[1])))
        visited = sorted(occupied, key=lambda rc: (rows.index(rc[0]), rc[1]))
    else:
        raise ValueError(f"Unknown layout {layout}")
    return tuple(filled.index(site) for site in visited)


def forward(ranks, setting, chart, frame):
    wire = list(frame)
    for first in range(0, len(ranks), 30):
        tile = ranks[first:first + 30]
        order = block_map(len(tile), setting.layout, setting.rows, setting.columns)
        wire.extend(chart[tile[source]] for source in order)
    return tuple(wire)
