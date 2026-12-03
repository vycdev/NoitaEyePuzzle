"""Build supplied affine controls on W063's overlapping physical position graph."""
import random

from screen import IDS, P, fields
from panel_overlap import audit_triangle, place_plant, positions, triangles

PLANT_SEED = 202612031315


def affine_composition(after, before):
    a, b = after
    c, d = before
    return a * c % P, (a * d + b) % P


def overlap_plants(chart, windows, overlap):
    rng = random.Random(PLANT_SEED)
    for index in range(8):
        family = "QR" if index < 4 else "AGL"
        chart_in_ranks = rng.sample(range(P), P)
        inverse = {x: label for label, x in enumerate(chart_in_ranks)}
        params = {i: (rng.choice(fields(P, family)), rng.randrange(P)) for i in (8, 14, 17)}
        params[10] = affine_composition(params[14], params[8])
        maps = [tuple(inverse[(params[i][0] * x + params[i][1]) % P] for x in chart_in_ranks)
                for i in IDS]
        placed, components = place_plant(windows, maps, rng)
        packet = {
            i: tuple((chart[placed[src]], chart[placed[dst]]) for src, dst in window)
            for i, window in zip(IDS, windows)
        }
        assert audit_triangle(tuple(packet.values()), overlap, windows) == {
            pos: chart[rank] for pos, rank in placed.items()
        }
        yield packet
