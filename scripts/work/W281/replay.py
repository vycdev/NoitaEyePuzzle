"""Independent raw-coordinate, tag, frame and first-conflict replay."""

from itertools import accumulate, groupby
import re


def physical_cells(rows):
    """Partition each row pair by three-column blocks and triangle membership."""
    cells = []
    for pair, row in enumerate(range(0, len(rows), 2)):
        top, bottom = rows[row:row + 2]
        # A pupil's row and column residue identify its triangle and its place
        # within the ordered reading of that triangle.
        membership = (
            ((0, 0), (0, 1), (1, 2)),
            ((0, 2), (1, 1), (1, 0)),
        )
        blocks = {}
        for side, source in enumerate((top, bottom)):
            for col, digit in enumerate(source):
                group, place = membership[side][col % 3]
                pieces = blocks.setdefault((col // 3, group), {})
                pieces[place] = ((row + side, col), digit)
        for (_, group), pieces in sorted(blocks.items()):
            assert set(pieces) == {0, 1, 2}
            coords, digits = zip(*(pieces[k] for k in (0, 1, 2)))
            cells.append({
                "index": len(cells),
                "row_pair": pair,
                "type": ["up", "down"][group],
                "coordinates": [list(coord) for coord in coords],
                "digits": list(digits),
                "value": int("".join(map(str, digits)), base=5),
            })
    return cells


def coordinates(messages, atlas):
    """Rebuild the post-mask start families directly from physical dimensions."""
    frames = {}
    seams = {}
    reconstructed = {}
    for name, message in messages.items():
        panel = name[0].upper() + name[-1]
        rows = message["rows"]
        pair_widths = [(len(a) + len(b)) // 3 for a, b in zip(rows[::2], rows[1::2])]
        pair_edges = {n - 1 for n in list(accumulate(pair_widths))[:-1]}
        rebuilt = physical_cells(rows)
        assert rebuilt == message["trigrams"]
        reconstructed[panel] = rebuilt[1:]
        seams[panel] = pair_edges
        frames[panel] = {pos: {"row-pair"} for pos in pair_edges if pos >= 24}

    pattern = (r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / "
               r"([EW]\d) \[(\d+),(\d+)\) \|")
    atlas_rows = re.findall(pattern, atlas, flags=re.MULTILINE)
    assert len(atlas_rows) == 18
    for row_id, p, a, b, q, c, d in atlas_rows:
        for panel, start, end in ((p, int(a), int(b)), (q, int(c), int(d))):
            assert 0 <= start < end <= len(reconstructed[panel])
            for pos in range(max(24, start - 3), start + 1):
                frames[panel].setdefault(pos, set()).add(f"{row_id}:{start - pos}")
    return seams, reconstructed, {
        panel: {start: sorted(origins) for start, origins in offsets.items()}
        for panel, offsets in frames.items()
    }


def placements(physical, starts, head_tail_lengths):
    legal = set()
    for panel, offsets in starts.items():
        cells = physical[panel]
        for start in offsets:
            for spaces, (head, tail) in head_tail_lengths.items():
                cut = start + head
                if cut + tail <= len(cells):
                    legal.add((panel, spaces, start, 0))
                if cut + 1 + tail <= len(cells) and cells[cut - 1]["row_pair"] != cells[cut + 1]["row_pair"]:
                    legal.add((panel, spaces, start, 1))
    return legal


def tags(text, tagged):
    return tuple((char, int(tagged and k > 0))
                 for char, run in groupby(text)
                 for k, _ in enumerate(run))


def check(source, observed, split, result):
    """Compare equality by position pairs, independently of chart dictionaries."""
    mismatch = None
    for i, (tag, glyph) in enumerate(zip(source, observed)):
        for j in range(i):
            if (source[j] == tag) != (observed[j] == glyph):
                mismatch = (j, i)
                break
        if mismatch is not None:
            break
    assert (result.conflict is None) == (mismatch is None)
    if mismatch:
        assert result.conflict[1] == mismatch[1]
        j, i, relation = result.conflict
        assert j < i
        assert relation == ("tag" if source[j] == source[i] else "glyph")
        assert (source[j] == source[i]) != (observed[j] == observed[i])
    assert result.head_exact == (mismatch is None or mismatch[1] >= split)
    if result.head_exact:
        forecast = tuple(i for i in range(split, len(source))
                         if source[i][0] != " " and source[i] in source[:split])
        assert result.forecast == forecast
        assert result.forecast_hits == sum(
            observed[i] == observed[source.index(source[i])] for i in forecast)
        assert result.forecast_tags == len({source[i] for i in forecast})
    else:
        assert not result.forecast and not result.forecast_tags and not result.forecast_hits
    if result.conflict is None:
        # Verify the full witness in both directions using first-occurrence indices.
        assert tuple(observed[source.index(tag)] for tag in source) == observed
        assert tuple(source[observed.index(glyph)] for glyph in observed) == source
    return mismatch
