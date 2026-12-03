"""Draw the W145 source passages and export only the declared disclosures."""

import argparse
from hashlib import sha256

from settings import CASES, DISCLOSE, GENERATED, LENGTH, ORDER, WINDOWS
from settings import corrected_chart, digest, menu, rng_for, write_json
from prepare import BOOKS, draw_source, glyph_trace, inverse, make_tables, multiplier_pool, read_runes


def legal_trail(table, ranks, rng):
    valid = []
    for reset in range(ORDER):
        trace = glyph_trace(table, reset, ranks)
        if all(left != right for left, right in zip(trace, trace[1:])):
            valid.append(trace)
    if not valid:
        raise ValueError("the sampled window has no legal no-double reset")
    return rng.choice(valid), len(valid)


def edit_site(source):
    seen = {source[0]}
    for index in range(1, DISCLOSE - 1):
        name = source[index]
        if name in seen:
            names = sorted(set(source[:DISCLOSE]))
            return index, names[(names.index(name) + 1) % len(names)]
        seen.add(name)
    raise ValueError("the sampled window has no interior repeated action")


def build(cohort="main"):
    squares, _, pool = multiplier_pool()
    books, packets, truth = {}, {}, {}
    for language in BOOKS:
        runes, books[language] = read_runes(language)
        occupied = {}
        fault_cases = set(rng_for(language, 0, "fault-cases", cohort).sample(range(1, CASES + 1), 4))
        for case in range(1, CASES + 1):
            def rng(role):
                return rng_for(language, case, role, cohort)

            sources = [draw_source(runes, occupied, LENGTH, rng(f"source/{i}")) for i in range(WINDOWS)]
            namelist = sorted(set("".join(source for _, _, source in sources)))
            ranks = dict(zip(namelist, rng("ranks").sample(range(ORDER), len(namelist))))
            names = dict(zip(namelist, rng("names").sample(range(ORDER), len(namelist))))
            glyphs = rng("chart").sample(range(ORDER), ORDER)
            chart = inverse(glyphs)
            axes = {"row": chart, "letter": list(range(ORDER)), "symbol": glyphs}
            keys = {}
            for role in ("shared", "extra"):
                q, n = pool.pop(rng(f"{role}/multipliers").randrange(len(pool)))
                shift = rng(f"{role}/shift").randrange(ORDER)
                table = make_tables(q, n, shift, axes, ORDER, squares)["parker"]
                keys[role] = ((q, n, shift), table)

            source_rows, ordinary = [], []
            for index, (rune, offset, source) in enumerate(sources):
                row_ranks = [ranks[char] for char in source]
                trail, legal_count = legal_trail(keys["shared"][1], row_ranks, rng(f"shared/reset/{index}"))
                ordinary.append((trail, legal_count))
                source_rows.append({
                    "rune": rune, "offset": offset, "sha256": sha256(source.encode()).hexdigest(),
                    "names": [names[char] for char in source], "ranks": row_ranks,
                })
            extra_trail = legal_trail(keys["extra"][1], source_rows[-1]["ranks"], rng("mixed/reset/3"))
            index, replacement = edit_site(sources[0][2])
            for arm in ("shared", "mixed", "edited"):
                traces = ordinary[:-1] + [extra_trail] if arm == "mixed" else ordinary
                windows = []
                for i, ((trail, _), source) in enumerate(zip(traces, source_rows)):
                    candidate = source["names"].copy()
                    if arm == "edited" and i == 0:
                        candidate[index] = names[replacement]
                    windows.append({"glyphs": trail[:DISCLOSE + 1], "names": candidate})
                generated = {"chart": chart, "windows": windows}
                if case in fault_cases:
                    fault_role = "mixed" if arm == "mixed" else "shared"
                    fault = rng(f"{fault_role}/fault").choice(menu(generated)[1:])
                else:
                    fault = ()
                disclosed = {"chart": corrected_chart(chart, fault), "windows": windows}
                label = f"{rng(f'{arm}/packet-id').getrandbits(128):032x}"
                assert label not in packets
                packets[label] = disclosed
                truth[label] = {
                    "language": language, "case": case, "arm": arm, "fault": fault,
                    "chart": chart, "ranks": {names[char]: rank for char, rank in ranks.items()},
                    "windows": [
                        {**source, "glyphs": trail, "legal_resets": count,
                         "key": keys["extra" if arm == "mixed" and i == WINDOWS - 1 else "shared"][0]}
                        for i, ((trail, count), source) in enumerate(zip(traces, source_rows))
                    ],
                    "edit": [index, names[replacement]] if arm == "edited" else None,
                }
        for intervals in occupied.values():
            intervals = sorted(intervals)
            assert all(a[1] <= b[0] for a, b in zip(intervals, intervals[1:]))
    omitted = {"books": books, "cases": truth}
    return {"packets": packets, "commitment": digest(omitted)}, omitted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cohort", default="main")
    args = parser.parse_args()
    public, omitted = build(args.cohort)
    write_json(GENERATED / f"{args.cohort}_public.json", public)
    write_json(GENERATED / f"{args.cohort}_omitted.json", omitted)
    print(f"{len(public['packets'])} packets, public {digest(public)}, omitted {public['commitment']}")


if __name__ == "__main__":
    main()
