    // Number of clocks before the first exact prefix contradiction.
    // The body index orders contradictions that occur at the same clock.
    int refutation_depth(const Prefix& prefix, int horizon) const {
        const int index = prefix.conflicts[0];
        return index < 0 ? Lines * horizon :
            Lines * clocks[index] +
            static_cast<int>(std::upper_bound(packet.bounds.begin(), packet.bounds.end(), index) -
                             packet.bounds.begin()) - 1;
    }

    void observe_prefix(int i, const Hypothesis& h, const Prefix& prefix, int horizon) {
        const int depth = refutation_depth(prefix, horizon);
        for (int extra = 0; extra < 2; ++extra) {
            auto& probe = probes[i][extra];
            if (race_rank[h.sites[extra]] && h.moves[extra].size <= SizeMax[1] &&
                depth > probe.depth)
                probe = {h, depth};
        }
    }

    std::vector<int> available_pairs(const std::vector<int>& alive, int max_partners) const {
        if (max_partners == 0) return active_pairs;
        std::vector<bool> used(pairs.size());
        std::vector<int> result;
        for (int site : alive) {
            std::vector<std::pair<int, int>> partners;
            for (int i : active_pairs)
                for (int extra = 0; extra < 2; ++extra)
                    if (pairs[i].sites[extra] == site)
                        partners.emplace_back(probes[i][extra].depth, i);
            std::stable_sort(partners.begin(), partners.end(), [](auto a, auto b) {
                return a.first > b.first;
            });
            partners.resize(std::min<int>(partners.size(), max_partners));
            for (auto [depth, i] : partners) {
                (void)depth;
                if (!used[i]) {
                    used[i] = true;
                    result.push_back(i);
                }
            }
        }
        return result;
    }

    bool both_moves_matter(const Hypothesis& h, const Path& path) const {
        for (int mover = 0; mover < 2; ++mover) {
            Hypothesis reduced = h;
            reduced.moves[mover] = Move{};
            if (physical_replay(reduced, path)) return false;
        }
        return true;
    }

    void race_trial(int i, bool first, double end) {
        const auto& pair = pairs[i];
        slice_end = end;
        if (first) {
            rng.seed(race_seed);
            for (int trial = 0; trial < 2 && !exact && tick(); ++trial) prefix_epoch(i);
            if (!exact && tick()) epoch(i, fresh(pair, false), 20, .39, true);
            if (!exact && tick()) epoch(i, fresh(pair, true), 20, .21, true);
        }
        for (int turn = 0; !exact && tick(); ++turn) {
            if (turn % 3 == 0) {
                for (int trial = 0; trial < 12 && !exact && tick(); ++trial) prefix_epoch(i);
                if (!prefixes[i].empty() && !exact && tick())
                    epoch(i, prefixes[i].front().hypothesis, FullHorizon, 2.5, false);
            } else {
                const Probe* warm = nullptr;
                for (int extra = 0; extra < 2; ++extra) {
                    const auto& probe = probes[i][extra];
                    if (race_rank[pair.sites[extra]] && probe.depth >= 0 &&
                        (!warm || probe.depth > warm->depth))
                        warm = &probe;
                }
                if (warm && turn % 3 == 1)
                    epoch(i, warm->hypothesis, FullHorizon, 6.0, false);
                else
                    epoch(i, fresh(pair, turn % 2 == 0), 20, 3.0, true);
            }
        }
        slice_end = 1.e100;
    }

    void race_report(int round, const std::vector<int>& alive) const {
        std::cout << "race " << round << ' ' << alive.size();
        for (int p : alive) std::cout << ' ' << p << ' ' << race_scores[p];
        std::cout << '\n';
    }

    void rank_race(std::vector<int>& alive) {
        race_scores.fill(-1);
        for (int i : active_pairs)
            for (int extra = 0; extra < 2; ++extra) {
                const int p = pairs[i].sites[extra];
                race_scores[p] = std::max(race_scores[p], probes[i][extra].depth);
            }
        for (const auto& [hypothesis, bank] : witnesses) {
            (void)bank;
            race_scores[hypothesis.sites[1]] = Lines * FullHorizon + 1;
        }
        std::sort(alive.begin(), alive.end(), [&](int a, int b) {
            return std::pair{race_scores[a], -site_rank[a]} >
                   std::pair{race_scores[b], -site_rank[b]};
        });
    }

public:
    void race(uint64_t seed) {
        screen();
        print_portfolio();
        racing = true;
        searching = true;
        race_seed = seed;
        probes.resize(pairs.size());
        std::vector<int> alive;
        for (int p = 0; p < N; ++p)
            if (site_rank[p] && site_rank[p] <= SitePortfolio) alive.push_back(p);
        std::sort(alive.begin(), alive.end(), [&](int a, int b) { return site_rank[a] < site_rank[b]; });
        race_scores.fill(-1);
        race_report(0, alive);
        tick();
        const double opening = elapsed;
        const double available = std::max(0.0, cap - NamingReserve - opening);
        constexpr std::array<double, 5> fractions = {.78, .87, .92, .96, 1.0};
        constexpr std::array<int, 5> widths = {32, 16, 8, 4, 4};
        constexpr std::array<int, 5> partners = {0, 10, 6, 4, 3};
        for (int round = 0; round < static_cast<int>(widths.size()); ++round) {
            race_rank.fill(false);
            for (int p : alive) race_rank[p] = true;
            if (!exact && tick()) {
                const auto attempts = available_pairs(alive, partners[round]);
                const double end = opening + fractions[round] * available;
                for (size_t trial = 0; trial < attempts.size() && !exact && tick(); ++trial) {
                    const double allowance = (end - elapsed) / (attempts.size() - trial);
                    if (allowance <= 0) break;
                    race_trial(attempts[trial], round == 0, elapsed + allowance);
                }
            }
            rank_race(alive);
            race_report(round + 1, alive);
            if (alive.size() > static_cast<size_t>(widths[round])) alive.resize(widths[round]);
        }
        race_report(6, alive);
        searching = false;
        if (exact) name();
        finish_search();
    }
