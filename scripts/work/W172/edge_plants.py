"""Atlas-edge geometry and matched W151-law source plants."""

from collections import Counter, defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W151"))
from source import Registration, Site, Weighted, calibration, heldout, separation_band
from phase import ATLAS, LABELS, LENGTHS, OPENING, SPLIT, TEST, TRAIN, atlas_rows, mask_runs, non_double, positions
from experiment import ARMS, CAP, Donor, overlay, uniform_carrier
from observable17 import build


ALIASES = (17, 34)
GUARDS = (4, 8)
LAYOUTS = 32
PREFIX = "W172|main|"


@dataclass(frozen=True)
class Edge:
    passage: str
    body: int
    outside: str
    boundary: int

    def interval(self, width):
        if self.outside == "left":
            return max(0, self.boundary - width), self.boundary
        return self.boundary, min(LENGTHS[self.body], self.boundary + width)


def geometry():
    rows = atlas_rows()
    base_runs = mask_runs(rows)
    edges = tuple(Edge(tag, b, side, boundary) for tag, legs in rows for b, lo, hi in legs
                  for side, boundary in (("left", lo), ("right", hi)))
    masks = {}
    for width in GUARDS:
        excluded = [{length - 1} for length in LENGTHS]
        for edge in edges:
            excluded[edge.body].update(range(*edge.interval(width + 1)))
        masks[width] = tuple(tuple(t for t in row if t not in excluded[b])
                             for b, row in enumerate(positions(base_runs)))
    return base_runs, edges, masks


def candidate_starts(base_runs, edges):
    base = tuple(set(row) for row in positions(base_runs))
    nominees = defaultdict(dict)
    for width in range(4, 9):
        for edge in edges:
            lo, hi = edge.interval(8)
            for start in range(lo, hi - width + 1):
                end = start + width
                if start < SPLIT < end or not all(t in base[edge.body] for t in range(start, end)):
                    continue
                nominees[width].setdefault(Site(edge.body, start), edge)
    return nominees


def nearest_alias(offset, alias):
    lower = offset // alias * alias
    return lower if offset - lower <= lower + alias - offset else lower + alias


def candidate_layouts(alias, nominees, prior, sources, minimum_width=4, maximum_width=8):
    for width, starts in sorted(nominees.items()):
        if not minimum_width <= width <= maximum_width:
            continue
        for anchor in (site for site in starts if site.body in TRAIN):
            for receiver in (site for site in starts if site.body in TEST):
                displacement = receiver.start - anchor.start
                if not displacement or displacement % alias:
                    continue
                options = [(raw, prior[width, abs(raw)]) for raw in range(-101, 102)
                           if nearest_alias(raw, alias) == displacement and prior[width, abs(raw)]
                           and (width, separation_band(raw)) in sources]
                if options:
                    yield (width, anchor, receiver, starts[anchor], starts[receiver], options)


def choose_layouts(candidates, rng, count):
    if not candidates:
        raise ValueError("No compatible atlas-edge layouts")
    remaining = []
    for _ in range(count):
        if not remaining:
            remaining = list(candidates)
        selection = Weighted((index, sum(weight for _, weight in row[-1]))
                             for index, row in enumerate(remaining)).draw(rng)
        yield remaining.pop(selection)


def make_donor(layout, sources, rng):
    width, anchor, receiver, _, _, options = layout
    raw = Weighted(options).draw(rng)
    registration = Registration(width, anchor, receiver.body, raw, receiver.start)
    source = rng.choice(sources[registration.stratum])
    letters = sorted(set(source.donor))
    mapping = dict(zip(letters, rng.sample(range(LABELS), len(letters))))
    glyphs = tuple(mapping[letter] for letter in source.donor)
    assert len(glyphs) == width and non_double(glyphs)
    return Donor(registration, source, glyphs)


def one_edit(packet, site, offset, replacement):
    body = packet[site.body]
    target = site.start + offset
    edited = body[:target] + (replacement,) + body[target + 1:]
    return packet[:site.body] + (edited,) + packet[site.body + 1:]


def make_packets(donor, donor_seed, *, edited=True):
    site = donor.registration.receiver
    edit_rng = random.Random(donor_seed + "|edit")
    offset = edit_rng.randrange(len(donor.glyphs))
    replacement = edit_rng.choice([value for value in range(LABELS) if value not in donor.glyphs])
    packets = {}
    attempts = {}
    for arm in ARMS:
        family = "uniform" if arm in ("copy_only", "neither") else "clock"
        rng = random.Random(donor_seed + "|" + family)
        for attempt in range(1, CAP + 1):
            if arm == "neither":
                packet = uniform_carrier((), rng)
            elif arm == "copy_only":
                packet = uniform_carrier((donor,), rng)
            else:
                period = 17 if arm == "clock17_copies" else 34
                packet = overlay(build(period, .70, rng), (donor,))
            if edited and arm != "neither":
                packet = one_edit(packet, site, offset, replacement)
            if all(map(non_double, packet)):
                packets[arm], attempts[arm] = packet, attempt
                break
        else:
            raise TimeoutError(f"Adjacent-equality cap for {donor_seed}|{arm}")
    return packets, attempts, (offset, replacement) if edited else None


def coverage(layout, masks, edit):
    width, anchor, receiver, _, _, _ = layout
    result = {}
    for guard, retained in masks.items():
        remaining = list(map(set, retained))
        sites = {}
        visible = []
        for role, site in (("anchor", anchor), ("receiver", receiver)):
            active = {i for i in range(width) if site.start + i in remaining[site.body]}
            border = {t for t in (site.start - 1, site.start + width) if 0 <= t < LENGTHS[site.body]}
            sites[role] = {"unmasked_offsets": sorted(active),
                           "unmasked_borders": sorted(border & remaining[site.body])}
            visible.append(active)
        aligned = visible[0] & visible[1]
        if edit is not None:
            aligned.discard(edit[0])
        result[guard] = {"sites": sites, "unmasked_exact_aligned_offsets": sorted(aligned)}
    return result


def generate(base_runs, edges, *, stage=PREFIX, count=LAYOUTS, min_width=4, max_width=8, edited=True):
    prior, _ = calibration()
    sources, counts = heldout()
    nominees = candidate_starts(base_runs, edges)
    layouts = []
    menu = {}
    for alias in ALIASES:
        candidates = tuple(candidate_layouts(alias, nominees, prior, sources, min_width, max_width))
        menu[alias] = dict(sorted(Counter(row[0] for row in candidates).items()))
        rng = random.Random(f"{stage}{alias}|layout")
        for index, layout in enumerate(choose_layouts(candidates, rng, count)):
            seed = f"{stage}{alias}|{index}"
            donor = make_donor(layout, sources, random.Random(seed + "|donor"))
            packets, attempts, edit = make_packets(donor, seed, edited=edited)
            layouts.append((alias, index, layout, donor, packets, attempts, edit))
    return layouts, {"support_by_alias_and_width": menu, "heldout_runo_counts": counts}
