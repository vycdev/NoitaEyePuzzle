"""Reconstruct the dated Inspector and constructive catalogue recipes."""

from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache

NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
Cell = tuple[int, int]
Rows = tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class Recipe:
    cap: int
    minimum: int
    extend: bool
    remove_redundant: bool


RECIPES = {
    "january_50_5": Recipe(50, 5, True, False),
    "september_100_3": Recipe(100, 3, False, True),
    "constructive_100_2": Recipe(100, 2, False, True),
}


@dataclass(frozen=True)
class Pattern:
    signature: str
    starts: tuple[Cell, ...]

    @property
    def core(self):
        left = len(self.signature) - len(self.signature.lstrip("."))
        return range(left, len(self.signature.rstrip(".")))


def name(cell):
    if cell is None:
        return None
    panel, index = cell
    return f"{NAMES[panel]}:{index}"


def signature(values):
    counts = Counter(values)
    names = {}
    return "".join(
        "." if counts[value] == 1 else names.setdefault(value, chr(65 + len(names)))
        for value in values
    )


@lru_cache(maxsize=16384)
def restriction(pattern, offset, width):
    # All dots are distinct singleton values, even when adjacent.
    return signature(
        tuple(index if char == "." else char
              for index, char in enumerate(pattern[offset:offset + width]))
    )


def covered_by(shorter, longer):
    width = len(shorter.signature)
    for panel, start in shorter.starts:
        if not any(
            panel == outer_panel and 0 <= start - outer_start <= len(longer.signature) - width
            and restriction(longer.signature, start - outer_start, width) == shorter.signature
            for outer_panel, outer_start in longer.starts
        ):
            return False
    return True


def catalogue(rows, recipe):
    windows = defaultdict(list)
    scanned = endpoint_eligible = 0
    for width in range(2, recipe.cap + 1):
        for panel, row in enumerate(rows):
            for start in range(len(row) - width + 1):
                scanned += 1
                window = row[start:start + width]
                if not recipe.extend and window[0] != window[-1]:
                    inner = window[1:-1]
                    if window[0] not in inner or window[-1] not in inner:
                        continue
                endpoint_eligible += 1
                key = signature(window)
                if "A" in key:
                    windows[key].append((panel, start))

    if recipe.extend:
        longest = {}
        for key, starts in windows.items():
            group = (key.strip("."), len(starts))
            previous = longest.get(group, "")
            if len(key) > len(previous):
                longest[group] = key
        windows = {key: windows[key] for key in longest.values()}

    eligible = [
        Pattern(key, tuple(starts)) for key, starts in windows.items()
        if len(starts) >= 2 and len(set(key) - {"."}) >= recipe.minimum
    ]
    removed = {}
    if recipe.remove_redundant:
        by_length = sorted(eligible, key=lambda p: (-len(p.signature), p.signature))
        for pattern in eligible:
            for longer in by_length:
                if len(longer.signature) <= len(pattern.signature):
                    break
                if covered_by(pattern, longer):
                    removed[pattern.signature] = longer.signature
                    break
    retained = tuple(sorted(
        (p for p in eligible if p.signature not in removed),
        key=lambda p: (len(p.signature), p.signature),
    ))
    return retained, {
        "legal_windows": scanned, "endpoint_eligible_windows": endpoint_eligible,
        "eligible_before_removal": len(eligible), "removed_signatures": removed,
        "patterns": len(retained), "instances": sum(len(p.starts) for p in retained),
    }


def gap_signature(window):
    """Independent equality encoding from preceding-occurrence distances."""
    last_seen = {}
    gaps = []
    for column, value in enumerate(window):
        gaps.append(column - last_seen[value] if value in last_seen else 0)
        last_seen[value] = column
    return tuple(gaps)


def gap_columns(gaps):
    return {col for col, gap in enumerate(gaps) if gap} | {
        col - gap for col, gap in enumerate(gaps) if gap
    }


def glyph_pattern(gaps):
    output = ["."] * len(gaps)
    count = 0
    for col in sorted(gap_columns(gaps)):
        gap = gaps[col]
        if gap:
            output[col] = output[col - gap]
        else:
            output[col] = chr(65 + count)
            count += 1
    return "".join(output)


def independent_catalogue(rows, recipe):
    counts = Counter()
    sites = defaultdict(set)
    for panel, row in enumerate(rows):
        for start in range(len(row)):
            previous = {}
            gaps = []
            repeated_values = set()
            for end in range(start, min(start + recipe.cap, len(row))):
                value = row[end]
                gap = end - previous[value] if value in previous else 0
                gaps.append(gap)
                if gap:
                    repeated_values.add(value)
                previous[value] = end
                counts["legal_windows"] += end > start
                if end == start:
                    continue
                if not recipe.extend and (gap == 0 or previous[row[start]] == start):
                    continue
                counts["endpoint_eligible_windows"] += 1
                if len(repeated_values) >= recipe.minimum:
                    sites[tuple(gaps)].add((panel, start))

    # Extending first or filtering first is equivalent here. Both filters are
    # constant within a group defined by its trimmed core and multiplicity.
    sites = {key: occurrences for key, occurrences in sites.items() if len(occurrences) >= 2}
    if recipe.extend:
        groups = defaultdict(list)
        for key, occurrences in sites.items():
            repeated = gap_columns(key)
            groups[key[min(repeated):max(repeated) + 1], len(occurrences)].append(key)
        selected = [
            min(keys, key=lambda key: (-len(key), min(sites[key])))
            for keys in groups.values()
        ]
        sites = {key: sites[key] for key in selected}
    counts["eligible_before_removal"] = len(sites)

    removed = set()
    if recipe.remove_redundant:
        # Index eligible inner occurrences. An outer signature can remove an
        # inner one only when the union across its own sites covers all inner sites.
        inner_by_panel = defaultdict(list)
        for key, occurrences in sites.items():
            for panel, start in occurrences:
                inner_by_panel[panel].append((start, start + len(key), key))
        for outer_key, outer_occurrences in sites.items():
            covered = defaultdict(set)
            for panel, start in outer_occurrences:
                stop = start + len(outer_key)
                for inner_start, inner_stop, inner_key in inner_by_panel[panel]:
                    if not (start <= inner_start and inner_stop <= stop
                            and len(inner_key) < len(outer_key)):
                        continue
                    # Re-derive the restricted partition from the observed
                    # cells. Equality in the full key makes it invariant by site.
                    assert gap_signature(rows[panel][inner_start:inner_stop]) == inner_key
                    covered[inner_key].add((panel, inner_start))
            removed.update(key for key, occurrences in covered.items() if occurrences == sites[key])

    result = tuple(sorted(
        (Pattern(glyph_pattern(key), tuple(sorted(occurrences)))
         for key, occurrences in sites.items() if key not in removed),
        key=lambda p: (len(p.signature), p.signature),
    ))
    return result, dict(counts), {glyph_pattern(key) for key in removed}
