"""Build and freeze the hard extra-mover support cap on the archived reader."""
from rf2095_diagnose import replace_once
from rf2095_pilot import CONTROL_PLAN, CPU, FRESH_ROOT, FRESH_TAGS, pilot
from rf2095_run import ASSETS, FIX, OUT, RACE, ROOT, begin, checkpoint, compile_cpp, pin, read, verify


def instrument(source):
    edits = [
        ("    double slice_end = 1.e100;",
         """    int supplied_space = -1;
    double slice_end = 1.e100;"""),
        ("""            if (std::min(site_rank[p[0]], site_rank[p[1]]) <= SitePortfolio)
                active_pairs.push_back(i);""",
         """            if ((supplied_space < 0 || p[0] == supplied_space || p[1] == supplied_space) &&
                std::min(site_rank[p[0]], site_rank[p[1]]) <= SitePortfolio)
                active_pairs.push_back(i);"""),
        ("""    static bool within_search_width(const Hypothesis& h) {
        return h.moves[0].size <= SearchWidth && h.moves[1].size <= SearchWidth;
    }""",
         """    int support_limit(int site) const {
        return supplied_space >= 0 && site != supplied_space ? SizeMax[1] : SearchWidth;
    }

    bool within_search_width(const Hypothesis& h) const {
        // Move::exchange maintains exact support after each proposed edit.
        // Refute over-width rows before replay, scoring, or prefix admission.
        return h.moves[0].size <= support_limit(h.sites[0]) &&
               h.moves[1].size <= support_limit(h.sites[1]);
    }"""),
        ("""                row = Move{};
                if (single && single->first == pair.sites[m] &&
                    single->second.size <= SearchWidth &&""",
         """                row = Move{};
                const int limit = support_limit(pair.sites[m]);
                if (single && single->first == pair.sites[m] &&
                    single->second.size <= limit &&"""),
        ("                int size = 4 + pick(SearchWidth - 3);",
         "                int size = 4 + pick(limit - 3);"),
        ("            if ((racing && !race_rank[oriented.sites[1]]) ||",
         """            if ((supplied_space >= 0 && oriented.sites[0] != supplied_space) ||
                (racing && !race_rank[oriented.sites[1]]) ||"""),
        ("""    void run(const std::optional<std::pair<int, Move>>& single) {
        screen();
        print_portfolio();""",
         """    void set_space(int site) { supplied_space = site; }

    void run(std::array<int, 2> supplied) {
        set_space(supplied[0]);
        screen();
        std::sort(supplied.begin(), supplied.end());
        active_pairs.clear();
        for (int i = 0; i < static_cast<int>(pairs.size()); ++i)
            if (pairs[i].sites == supplied) active_pairs.push_back(i);
        if (active_pairs.size() != 1)
            throw std::runtime_error("supplied pair failed opening screen");
        const std::optional<std::pair<int, Move>> single;
        print_portfolio();"""),
        ("(mode < 1 || mode > 4)", "(mode < 1 || mode > 6)"),
        ('        std::cout << "search refutation race\\ntwo-mover\\n";',
         """        if (mode == 5) {
            std::array<int, 2> supplied{};
            for (int& p : supplied) std::cin >> p;
            if (!std::cin || supplied[0] == supplied[1] ||
                std::any_of(supplied.begin(), supplied.end(), [](int p) { return p < 0 || p >= N; }))
                throw std::runtime_error("supplied mover sites");
            std::cout << "search supplied sites\\ntwo-mover\\n";
            reader.run(supplied);
            return 0;
        }
        if (mode == 6) {
            int space = -1;
            std::cin >> space;
            if (!std::cin || space < 0 || space >= N) throw std::runtime_error("supplied space site");
            reader.set_space(space);
        }
        std::cout << "search refutation race\\ntwo-mover\\n";"""),
    ]
    for old, new in edits:
        source = replace_once(source, old, new)
    return source


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    end = begin("STAGE2")
    if (OUT / "SOLVER_FREEZE.json").is_file():
        raise ValueError("The pilot solver is already frozen")
    assets = read(OUT / "INPUTS.json")
    old_source = ROOT / verify(assets["race_source"])["path"]
    for spec in (*assets["sources"], *assets["models"], *assets["books"]):
        verify(spec)
    source = FIX.with_suffix(".cpp")
    source.write_text(instrument(old_source.read_text()))
    binary = compile_cpp(source, FIX, assets["flags"], end)
    drivers = [pin(ROOT / "scripts" / f"rf2095_{name}.py")
               for name in ("build", "pilot", "run", "diagnose")]
    checkpoint("SOLVER_FREEZE", status="FROZEN", solver="rf2095-v1",
               pins=[binary, pin(source), *drivers, *assets["sources"], *assets["models"],
                     *assets["books"], assets["race_source"], pin(OUT / "INPUTS.json"),
                     pin(OUT / "STAGE1.json")],
               cpu_s=CPU, naming_reserve_cpu_s=18, worker_count=1,
               flags=assets["flags"], full_widths={"space": [8, 16], "extra": [4, 12]},
               support_rule="Known space role keeps upper 16; extra role stays at or below 12 in all scored rows.",
               input_fields=["exact deck", "advance", "space site", "extra site", "nine synthetic glyph bodies"],
               known_plaintext_letters=0,
               certification=dict(min_correct=1007, lengths="unchanged", law="exact all-nine re-encryption",
                                  differences="each difference certified by that same legal replay key"),
               opened=dict(bar_total=15, bar_english=7, lose_no_earlier_read=True, controls=CONTROL_PLAN,
                           controls_policy="Shuffle tails or randomize non-prelude deck entries while keeping a "
                           "viable identical straight prelude; no legal key under the same 900 CPU s setting.",
                           input_order="Archived reads first, then archived misses, then controls."),
               fresh=dict(root=FRESH_ROOT, books_by_tag=FRESH_TAGS, bar_total=7,
                          seed_derivation="SHA-256(root/tag/reader) first eight bytes, big endian",
                          owner_gate=False),
               optional_race=dict(space_supplied=True, extra_supplied=False, minimum_remaining_awake_s=3600,
                                  code=pin(ASSETS / "tm2084_race.inc"), report_only=True))


if __name__ == "__main__":
    freeze()
    pilot()
