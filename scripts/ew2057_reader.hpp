// Member functions for the supplied-move entry point in a generated dh2050 copy.
public:
    void run_supplied(Key key, double rank_cpu) {
        const int space = key.readers[Space];
        const int size = width(key.push);
        if (space < 0 || space >= N || !allowed(size) || key.push[mod(space - 1)] == space)
            throw std::runtime_error("illegal supplied space move or site");
        forces[space][space] = true;
        std::cout << "spaces 1 " << space << '\n';
        tick();
        if (holes.count) {
            // The existing binder exhausts legal assignments for this one move
            // within the CPU budget. Hints use only the supplied partial deck.
            holes.preference[space] = key.reset;
            exact_probe(key, size, std::numeric_limits<uint64_t>::max());
        } else {
            const auto path = trace(packet, key, Cells);
            if (!refit(key, path, false))
                throw std::runtime_error("cannot construct readers for supplied space");
            record(key, score(packet, key, path, Cells, model), size, path, false);
        }
        if (exact.present && time_left(budget)) name_exact();
        tick();
        std::cout << "search " << elapsed << ' ' << proposals << ' ' << evaluations << ' ' << accepted
                  << ' ' << epochs << ' ' << exact_evals << ' ' << (awake >= awake_deadline) << '\n';
        if (holes.count) {
            holes.print(exact.present ? Cells : 0);
            return;
        }
        if (covered.present) print("coverage", covered);
        if (!rank_cpu) return;
        const auto result = ew2057::rank<N, Letters, Lines>(
            HoleReplay::chronological(packet.glyphs.data(), packet.bounds.data()), key.reset,
            key.push, space, [&] {
                return seconds(CLOCK_PROCESS_CPUTIME_ID) >= cpu_start + budget + rank_cpu ||
                       seconds(CLOCK_UPTIME_RAW) >= awake_deadline;
            });
        const auto& miss = result.miss;
        std::cerr << "ew_conflict " << miss.depth << ' ' << miss.complete << ' '
                  << miss.origin << ' ' << miss.site;
        for (int p : miss.neighbors) std::cerr << ' ' << p;
        for (int p : miss.recent) std::cerr << ' ' << p;
        std::cerr << '\n';
        std::cerr << "ew_rescue " << result.best << ' ' << result.ties << ' ' << result.trials << '\n';
        std::cerr << "ew_suspects " << result.capped << ' ' << std::setprecision(12)
                  << seconds(CLOCK_PROCESS_CPUTIME_ID);
        for (int p : result.order) std::cerr << ' ' << p;
        std::cerr << '\n';
    }
