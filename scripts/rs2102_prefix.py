"""Refute synthetic puzzle sites using exact, bounded prefix constraints."""

from collections import Counter
from functools import cache
from itertools import islice
from statistics import median
from time import process_time

import z3

from rs2102_run import (
    CPU, FROZEN, OUT, PROGRAM, ROOT, WORK, archived_book, check, compile_reader,
    draw, mark, native, original, pin, read, reader, sheets, verify,
)
from dr2012_model import CELLS, LENGTHS, N, SPACE
from rf2095_diagnose import replace_once

HORIZON = 24
RESOURCE_LIMIT = 60_000
TIMEOUT_MS = 500
FLOOR = 16
BOOK_IDS = {"EN1": 1342, "EN2": 2701, "FI1": 11940, "FI2": 10481}
BOOK_URL = "https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt"
SOURCE = ROOT / "scripts"
PILOT_COUNT = 8
PILOT_READS = 6


def build(end):
    base = FROZEN.with_suffix(".cpp").read_text()
    race = (WORK / "assets/tm2084_race.inc").read_text()
    edits = (
        ("    int supplied_space = -1;", """    int supplied_space = -1;
    bool revised_opening = false;
    std::vector<int> admitted;"""),
        ("std::min(site_rank[p[0]], site_rank[p[1]]) <= SitePortfolio)",
         "(revised_opening || std::min(site_rank[p[0]], site_rank[p[1]]) <= SitePortfolio))"),
        ("    void set_space(int site) { supplied_space = site; }",
         """    void set_space(int site) { supplied_space = site; }

    void set_admission(std::vector<int> sites) {
        revised_opening = true;
        admitted = std::move(sites);
    }"""),
        ("(mode < 1 || mode > 6)", "(mode < 1 || mode > 7)"),
        ("        if (mode == 6) {", "        if (mode == 6 || mode == 7) {"),
        ("        TwoMover reader(packet, key.reset, seed, start, cap, deadline);",
         """        if (mode == 7) {
            double filter_cpu = 0;
            std::cin >> filter_cpu;
            if (!std::cin || !std::isfinite(filter_cpu) || filter_cpu < 0 || filter_cpu >= cap - NamingReserve)
                throw std::runtime_error("prefix filter CPU charge");
            start -= filter_cpu;
        }
        TwoMover reader(packet, key.reset, seed, start, cap, deadline);"""),
        ("            reader.set_space(space);",
         """            reader.set_space(space);
            if (mode == 7) {
                int count = 0;
                std::cin >> count;
                if (!std::cin || count < -1 || count >= N)
                    throw std::runtime_error("opening admission count");
                std::vector<int> admitted;
                std::array<bool, N> seen{};
                for (int i = 0; i < count; ++i) {
                    int site = -1;
                    std::cin >> site;
                    if (!std::cin || site < 0 || site >= N || site == space || seen[site])
                        throw std::runtime_error("invalid or repeated opening site");
                    seen[site] = true;
                    admitted.push_back(site);
                }
                // An empty argument list selects every ranked second site.
                if (count == 0) throw std::runtime_error("empty explicit admission");
                reader.set_admission(std::move(admitted));
            }"""),
        ('#include "tm2084_race.inc"', '#include "rs2102_race.inc"'),
    )
    for old, new in edits:
        base = replace_once(base, old, new)
    race = replace_once(race, """        print_portfolio();
        racing = true;""", """        racing = true;""")
    race = replace_once(race, """            if (site_rank[p] && site_rank[p] <= SitePortfolio) alive.push_back(p);
        std::sort(alive.begin(), alive.end(), [&](int a, int b) { return site_rank[a] < site_rank[b]; });""",
        """            if (site_rank[p] &&
                (revised_opening ? p != supplied_space : site_rank[p] <= SitePortfolio))
                alive.push_back(p);
        if (revised_opening) {
            if (!admitted.empty()) {
                for (int p : admitted)
                    if (!site_rank[p]) throw std::runtime_error("unranked opening site");
                alive = admitted;
            }
            std::array<bool, N> allowed{};
            for (int p : alive) allowed[p] = true;
            std::erase_if(active_pairs, [&](int i) {
                const auto [a, b] = pairs[i].sites;
                return !allowed[a == supplied_space ? b : a];
            });
        }
        std::sort(alive.begin(), alive.end(), [&](int a, int b) { return site_rank[a] < site_rank[b]; });
        print_portfolio();""")
    source = PROGRAM.with_suffix(".cpp")
    include = WORK / "assets/rs2102_race.inc"
    source.write_text(base)
    include.write_text(race)
    compile_reader(source, PROGRAM, read(OUT / "BUILD.json")["flags"], end)
    return [pin(path) for path in (PROGRAM, source, include)]


def freeze(end):
    assert not (OUT / "PROTOCOL.json").exists()
    source_names = ("rs2102_run.py", "rs2102_prefix.py", "rs2102_pilot.py",
                    "tm2073_sheets.py", "wm2068_sheets.py", "wc2048_sheets.py",
                    "dr2012_model.py", "rf2095_run.py", "rf2095_pilot.py", "tm2077_run.py",
                    "ft1578_runtime.py")
    return mark("PROTOCOL", status="FROZEN", build=pin(OUT / "BUILD.json"), arms_build=build(end),
                sources=[pin(SOURCE / name) for name in source_names],
                geometry=pin(sheets.BASE / "GEOMETRY.json"), cases=dict(plants=PILOT_COUNT,
                sheets_per_book=2, books=BOOK_IDS, source_url=BOOK_URL, lengths=LENGTHS,
                max_word_length={"EN": 12, "FI": 16}, zero_doubles=True, advance=1,
                known_letters=0, supplied=["nine glyph bodies", "deck", "advance", "space site"]),
                controls={"separator16": "Independent first English book draw with space move only.",
                          "shuffle": "EN1-1 with matched 2095 glyph shuffle."},
                bonus_gate_controls={"W4": "P32 W4 generator, four seeds per parent in plant order. "
                                     "Prefer the parent's space site among viable opening pairs.",
                                     "wrong-deck": "FI1-1 matched 2095 wrong-deck draw."},
                stage2_root="step2102/pilot/ plus hidden secrets.token_hex(16)",
                stage3_root="step2102/P34/ plus hidden secrets.token_hex(16)",
                search_seed="wm2068_sheets.seed(root, tag, 'reader')",
                order="Seeded random order, with pilot controls first to reserve their full budgets.",
                arm_A="All ranked sites distinct from the supplied space site. Run only compatible pairs.",
                arm_B=dict(prefix_clocks=HORIZON, z3=z3.get_version_string(), rlimit=RESOURCE_LIMIT,
                           timeout_ms=TIMEOUT_MS, floor=FLOOR, keep_unknown=True,
                           prelude="Exact no-adjacent bank extension up to the first trigger per body.",
                           prefix="Shared exact prefix trace with two bounded common permutations and one bank.",
                           top_up="Raw opening rank among remaining sites. Report prior refutations separately."),
                choice=dict(B_minimum_true_survivors=8, B_median_survivors_at_most=64,
                            B_median_filter_cpu_s_below=120, otherwise="A"),
                wrong_site_checks=dict(root="step2102/wrong-site/v1", books=["G-EN1", "G-FI1"],
                                       rule="First ranked, nonadjacent wrong pivot with a forced "
                                            "neighbor conflict by clock 12. Check the same finite SMT law."),
                schedule=dict(fractions=[.78, .87, .92, .96, 1.0], widths=[32, 16, 8, 4, 4],
                              partners=["all", 10, 6, 4, 3], cpu_s=CPU, naming_reserve=18,
                              filter_cpu_included=True, space_support=[8, 16], extra_support=[4, 12]),
                adjudication=dict(required_reads=PILOT_READS, correct_min=1007, total_cells=CELLS,
                                  exact_legal_all_nine_replay=True, all_differences_certified_by_replay=True,
                                  controls_keyless_including_unnamed_witnesses=True,
                                  seal_all_outputs_before_grading=True, actual_input_permission=False))


def opening(output, space):
    rows = output.read_text().splitlines()
    _, _, active, *ranks = next(row.split() for row in rows if row.startswith("portfolio "))
    ranks = list(map(int, ranks))
    assert len(ranks) == N
    sites = sorted((p for p, rank in enumerate(ranks) if rank and p != space), key=ranks.__getitem__)
    pairs = [tuple(map(int, row.split()[1:3])) for row in rows if row.startswith("pair ")]
    partners = {b if a == space else a for a, b in pairs if space in (a, b)}
    return sites, ranks, partners, int(active)


def normalized_inverse(case):
    key = case["key"]
    scale = pow(key["advance"], -1, N)
    inverse = [0] * N
    for site, glyph in enumerate(key["physical"]):
        inverse[glyph] = site * scale % N
    return inverse


def straight_forces(inverse, glyphs, space, extra, horizon):
    """Yield mandatory reads through each body's first firing cell."""
    for body_no, body in enumerate(glyphs, 1):
        for clock, glyph in enumerate(islice(body, horizon)):
            site = (inverse[glyph] - clock) % N
            yield body_no, clock + 1, site
            if site in (space, extra):
                break


def prefix_status(inverse, bodies, space, extra, *, horizon=HORIZON):
    """Return SAT, UNSAT or UNKNOWN for the exact finite puzzle prefix."""
    coord = z3.BitVecSort(7)
    constants = [z3.BitVecVal(p, 7) for p in range(N)]
    bank = z3.Array("bank", coord, z3.BoolSort())
    members = [bank[p] for p in constants]
    rows = [z3.Array(name, coord, coord) for name in ("space_push", "extra_push")]
    solver = z3.Solver()
    solver.set(rlimit=RESOURCE_LIMIT, timeout=TIMEOUT_MS, random_seed=0, threads=1)
    solver.add(z3.PbEq([(member, 1) for member in members], SPACE + 1))
    solver.add(*[z3.Or(z3.Not(member), z3.Not(members[(p + 1) % N]))
                 for p, member in enumerate(members)])
    solver.add(members[space], members[extra])
    for row, mover, lower, upper in zip(rows, (space, extra), (8, 4), (16, 12), strict=True):
        images = [row[p] for p in constants]
        solver.add(z3.Distinct(images), *[z3.ULT(to, N) for to in images])
        support = [(a != b, 1) for a, b in zip(images, constants, strict=True)]
        solver.add(z3.PbGe(support, lower), z3.PbLe(support, upper))
        solver.add(z3.Not(bank[row[constants[(mover - 1) % N]]]))
    @cache
    def position(history, glyph):
        if not history:
            return constants[inverse[glyph]]
        earlier = history[:-1]
        past = position(earlier, glyph)
        at = hit(history)
        if z3.is_bv_value(past):
            shifted = constants[(past.as_long() - 1) % N]
        else:
            shifted = z3.If(past == 0, constants[-1], past - 1)
        if z3.is_bv_value(at):
            if at.as_long() == space:
                return rows[0][shifted]
            if at.as_long() == extra:
                return rows[1][shifted]
            return shifted
        result = z3.BitVec(f"pos_{len(positions)}", 7)
        positions.append(result)
        solver.add(result == z3.If(at == space, rows[0][shifted],
                                    z3.If(at == extra, rows[1][shifted], shifted)))
        return result

    @cache
    def hit(history):
        return position(history[:-1], history[-1])

    positions = []
    prefixes = dict.fromkeys(tuple(body[:clock]) for body in bodies
                              for clock in range(1, min(horizon, len(body)) + 1))
    for history in prefixes:
        solver.add(bank[hit(history)])
    status = solver.check()
    position.cache_clear()
    hit.cache_clear()
    return str(status)


def filter_sheet(tag, case, space, directory, end):
    started = process_time()
    scan = native(tag, FROZEN, reader.pack(case, 2, 0, CPU, end), directory, end)
    assert scan.receipt["exit"] == 0
    sites, ranks, partners, _ = opening(scan.output, space)
    inverse = normalized_inverse(case)
    statuses = {}
    for site in sites:
        check(end)
        statuses[site] = (prefix_status(inverse, case["glyphs"], space, site)
                          if site in partners else "straight-unsat")
    survivors = [site for site in sites if statuses[site] not in ("unsat", "straight-unsat")]
    top_up = [site for site in sites if site not in survivors][:max(0, FLOOR - len(survivors))]
    charged = round(process_time() - started + scan.receipt["cpu_s"], 6)
    assert charged < CPU - 18
    admitted = sorted(survivors + top_up, key=ranks.__getitem__)
    return dict(ranked_sites=len(sites), space_rank=ranks[space], compatible_sites=len(partners),
                statuses=statuses, survivors=survivors, admitted=admitted, top_up=top_up,
                counts=dict(Counter(statuses.values())), scan=scan.receipt, cpu_s=charged)


def wrong_probes(end):
    """Legal nine-body sheets with a certified wrong pair still on the global ranking."""
    audits = {}
    for tag in ("G-EN1", "G-FI1"):
        case = draw("step2102/wrong-site/v1", tag, archived_book(tag), end)
        assert sheets.verify_replay(case["key"], case["plain"], case["glyphs"]) == LENGTHS
        space, actual = reader.supplied(case)
        scan = native(tag, FROZEN, reader.pack(case, 2, 0, CPU, end), "wrong-site", end)
        assert scan.receipt["exit"] == 0
        sites, ranks, partners, _ = opening(scan.output, space)
        inv = normalized_inverse(case)
        for wrong in sites:
            if wrong == actual or (wrong - space) % N in (1, N - 1):
                continue
            mandatory = {space: (0, 0), wrong: (0, 0)}
            for body, clock, site in straight_forces(inv, case["glyphs"], space, wrong, 12):
                mandatory.setdefault(site, (body, clock))
            pair = next(((p, (p + 1) % N) for p in sorted(mandatory)
                         if (p + 1) % N in mandatory), None)
            if pair is None:
                continue
            assert wrong not in partners and actual in partners
            cells = [mandatory[p] for p in pair]
            audits[tag] = dict(space=space, true=actual, wrong=wrong, wrong_rank=ranks[wrong],
                               adjacent=pair, cells=cells, replayed_bodies=9, status="REFUTED",
                               smt=prefix_status(inv, case["glyphs"], space, wrong,
                                                 horizon=max(clock for _, clock in cells)),
                               scan=scan.receipt)
            break
        else:
            raise ValueError(f"{tag} has no ranked early-conflict proof control")
    return audits


def development(end):
    for spec in read(OUT / "PROTOCOL.json")["arms_build"]:
        verify(spec)
    rows = {}
    for tag in reader.TAGS:
        case, _ = original(tag)
        space, actual = reader.supplied(case)
        row = filter_sheet(tag, case, space, "development", end)
        row.update(true_site=actual, true_survived=actual in row["survivors"])
        rows[tag] = row
        mark("STAGE1_PROGRESS", status="RUNNING", rows=rows)
    kept = sum(row["true_survived"] for row in rows.values())
    pool = median(len(row["survivors"]) for row in rows.values())
    cost = median(row["cpu_s"] for row in rows.values())
    arm = "B" if kept == 8 and pool <= 64 and cost < 120 else "A"
    audits = wrong_probes(end)
    check(end)
    mark("STAGE1", status="COMPLETE", arm=arm, true_sites_kept=kept, median_survivors=pool,
         median_filter_cpu_s=cost, selection=dict(min_true=8, max_pool=64, cpu_s_below=120),
         wrong_site_checks=audits, rows=rows)
