"""Generate paired early and late exposures to a nearby legal Parker key."""

from time import process_time
import sys

from followup import base_key, fresh_plants, plant_metadata
from prepare import glyph_trace, inverse
from settings import DISCLOSE, GENERATED, LENGTH, ORDER, ROOT
from settings import digest, write_json

sys.path.insert(0, str(ROOT / "scripts/work/W077"))
from trades import small_trade

FIXTURE_CPU = 60
PAIR_ATTEMPTS = 24
TRADE_NODES = 30_000
MAX_SUPPORT = 7


def build_table(chart, key):
    glyph_of = inverse(chart)
    return [[glyph_of[(s + key[(b - s) % ORDER]) % ORDER] for b in range(ORDER)] for s in chart]


def legal_pairs(table, neighbor_table, names):
    groups = {"early": [], "late": [], "same": []}
    for reset in range(ORDER):
        normal = glyph_trace(table, reset, names)
        neighbor = glyph_trace(neighbor_table, reset, names)
        if any(s == t for trail in (normal, neighbor) for s, t in zip(trail, trail[1:])):
            continue
        first = next((i for i, (s, t) in enumerate(zip(normal, neighbor)) if s != t), None)
        cls = "same" if first is None else "early" if first <= DISCLOSE else "late"
        groups[cls].append((normal, neighbor, first))
    return groups


def find_neighbor(plant, deadline):
    original_key = base_key(plant)
    option_codes = plant.rng("neighbor-pairs").sample(range(ORDER * (ORDER - 1)), PAIR_ATTEMPTS)
    attempts = []
    for option in option_codes:
        if process_time() >= deadline:
            break
        original, dest = divmod(option, ORDER - 1)
        dest += dest >= original
        status, size, key, nodes = small_trade(original_key, set(), original, dest, float("inf"),
                                                p=ORDER, max_support=MAX_SUPPORT, node_limit=TRADE_NODES)
        attempts.append([original, dest, status, size, nodes])
        if status != "SAT":
            continue
        alternative = build_table(plant.chart, key)
        groups = legal_pairs(plant.table, alternative, plant.sources[-1]["ranks"])
        if groups["early"] and groups["late"]:
            return key, size, groups, attempts
    return None, None, {}, attempts


def main():
    deadline = process_time() + FIXTURE_CPU
    packets, truth, books = {}, {}, {}
    missing = []
    for plant, checksum in fresh_plants("close", LENGTH, ["main", "depth"]):
        books[plant.language] = checksum
        neighbor, size, groups, attempts = find_neighbor(plant, deadline)
        if neighbor is None:
            missing.append({"language": plant.language, "case": plant.case, "attempts": attempts})
            continue
        first_three = [plant.trace(index, f"reset/{index}")[0] for index in range(3)]
        for group in ("early", "late"):
            normal, alternate, divergence = plant.rng(f"reset/{group}/3").choice(groups[group])
            for schedule, fourth in (("shared", normal), ("mixed", alternate)):
                role = f"{group}_{schedule}"
                fault_role = "late/common" if group == "late" else role
                traces = first_three + [fourth]
                disclosed, fault = plant.disclose(traces, DISCLOSE, fault_role)
                label = plant.label(role)
                assert label not in packets
                packets[label] = disclosed
                truth[label] = {
                    **plant_metadata(plant, traces), "arm": role, "dose": DISCLOSE,
                    "fault": fault, "other_key": neighbor, "trade_size": size, "attempts": attempts,
                    "first_divergence": divergence, "eligible_resets": {k: len(v) for k, v in groups.items()},
                }
    omitted = {"books": books, "cases": truth, "missing": missing}
    public = {"packets": packets, "commitment": digest(omitted)}
    write_json(GENERATED / "close_public.json", public)
    write_json(GENERATED / "close_omitted.json", omitted)
    print(f"{len(packets)} close packets, {len(missing)} missing, "
          f"public {digest(public)}, omitted {public['commitment']}")


if __name__ == "__main__":
    main()
