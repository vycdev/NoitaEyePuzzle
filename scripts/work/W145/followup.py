"""Fresh packet construction shared by the W145 follow-ups."""

from dataclasses import dataclass
from hashlib import sha256

from fixture import legal_trail
from prepare import BOOKS, draw_source, inverse, make_tables, multiplier_pool, read_runes
from reveal import planted_key
from settings import CASES, GENERATED, LENGTH, ORDER, WINDOWS
from settings import corrected_chart, menu, read_json, rng_for, write_json, digest


@dataclass
class Plant:
    language: str
    case: int
    cohort: str
    faulty: bool
    sources: list
    chart: list
    key: tuple
    table: list
    ranks: dict

    def rng(self, role):
        return rng_for(self.language, self.case, role, self.cohort)

    def label(self, role):
        return f"{self.rng(role + '/id').getrandbits(128):032x}"

    def trace(self, index, role):
        return legal_trail(self.table, self.sources[index]["ranks"], self.rng(role))

    def disclose(self, traces, dose, role):
        windows = [
            {"glyphs": trail[:dose + 1], "names": source["names"][:dose + 8]}
            for trail, source in zip(traces, self.sources)
        ]
        candidate = {"chart": self.chart, "windows": windows}
        fault = self.rng(role + "/fault").choice(menu(candidate)[1:]) if self.faulty else ()
        return {"chart": corrected_chart(self.chart, fault), "windows": windows}, fault


def old_inputs(excluded):
    occupied = {lang: {} for lang in BOOKS}
    used = set()
    for cohort in excluded:
        recorded = read_json(GENERATED / f"{cohort}_omitted.json")
        seen = set()
        for case in recorded["cases"].values():
            tag = case["language"], case["case"]
            if tag in seen:
                continue
            seen.add(tag)
            sources = case["windows"]
            for source in sources:
                old_length = len(source["names"])
                old_start = source["offset"]
                occupied[tag[0]].setdefault(source["rune"], []).append((old_start, old_start + old_length))
            if cohort == "main":
                # All arm IDs are opaque and canonical serialization changes their iteration order.
                for row in recorded["cases"].values():
                    if (row["language"], row["case"]) == tag:
                        used.update(tuple(w["key"][:2]) for w in row["windows"])
            else:
                used.add(tuple(case["base_parameters"][:2]))
    return occupied, used


def fresh_plants(cohort, length, excluded):
    squares, _, eligible = multiplier_pool()
    occupied, used = old_inputs(excluded)
    pool = [pair for pair in eligible if pair not in used]
    for language in BOOKS:
        runes, checksum = read_runes(language)
        fault_cases = set(rng_for(language, 0, "fault-cases", cohort).sample(range(1, CASES + 1), 4))
        for case in range(1, CASES + 1):
            def rng(role):
                return rng_for(language, case, role, cohort)

            draws = [
                draw_source(runes, occupied[language], length, rng(f"source/{i}")) for i in range(WINDOWS)
            ]
            letters = sorted(set("".join(source for _, _, source in draws)))
            ranks = dict(zip(letters, rng("ranks").sample(range(ORDER), len(letters))))
            names = dict(zip(letters, rng("names").sample(range(ORDER), len(letters))))
            glyphs = rng("chart").sample(range(ORDER), ORDER)
            chart = inverse(glyphs)
            q, n = pool.pop(rng("base/multipliers").randrange(len(pool)))
            shift = rng("base/shift").randrange(ORDER)
            axes = {"row": chart, "letter": list(range(ORDER)), "symbol": glyphs}
            table = make_tables(q, n, shift, axes, ORDER, squares)["parker"]
            source_rows = [
                {"rune": rune, "offset": offset, "sha256": sha256(source.encode()).hexdigest(),
                 "names": [names[letter] for letter in source], "ranks": [ranks[letter] for letter in source]}
                for rune, offset, source in draws
            ]
            plant = Plant(language, case, cohort, case in fault_cases, source_rows, chart,
                          (q, n, shift), table, {names[letter]: ranks[letter] for letter in letters})
            yield plant, checksum


def plant_metadata(plant, traces):
    return {"language": plant.language, "case": plant.case, "chart": plant.chart,
            "base_parameters": plant.key, "ranks": sorted(plant.ranks.items()),
            "windows": [{**source, "glyphs": trail} for source, trail in zip(plant.sources, traces)]}


def save_fixture(cohort, packets, truth, books):
    omitted = {"books": books, "cases": truth}
    public = {"packets": packets, "commitment": digest(omitted)}
    write_json(GENERATED / f"{cohort}_public.json", public)
    write_json(GENERATED / f"{cohort}_omitted.json", omitted)
    print(f"{len(packets)} packets, public {digest(public)}, omitted {public['commitment']}")


def base_key(plant):
    return planted_key(plant.key)
