// Consensus restarts for the Separator practice puzzle. Each K call is the
// frozen br2061-v1 entry point, including the final unrestricted descent.
namespace cr2074 {
struct Run {
    int score;
    Deck deck;
    std::string output;
};

double cpu_now() { return seconds(CLOCK_PROCESS_CPUTIME_ID); }

Run kick(Packet& packet, const Key& key, uint64_t seed, double start, double budget,
         double deadline, int top) {
    std::ostringstream buffer;
    auto* saved = std::cout.rdbuf(buffer.rdbuf());
    try {
        br_packet(packet, key, seed, start, budget, deadline, 'K', top);
    } catch (...) {
        std::cout.rdbuf(saved);
        throw;
    }
    std::cout.rdbuf(saved);
    Run run{-1, {}, buffer.str()};
    std::istringstream lines(run.output);
    std::string row, marker;
    std::getline(lines, row);
    std::getline(lines, row);
    std::istringstream final(row);
    final >> marker >> run.score;
    if (marker != "final" || run.score < 0) throw std::runtime_error("missing K score");
    lines >> marker;
    for (int& card : run.deck) lines >> card;
    if (!lines || marker != "deck" || !permutation(run.deck))
        throw std::runtime_error("missing K deck");
    return run;
}

void print_deck(const char* label, const Deck& deck) {
    std::cout << label;
    for (int card : deck) std::cout << ' ' << card;
    std::cout << '\n';
}

struct Settings {
    int runs, leaders, slice, screen_slice;
};

Run repair(Packet& packet, Key key, uint64_t seed, double start, double budget,
           double deadline, int top, Settings settings, bool agreement_only) {
    std::mt19937_64 rng(seed);
    const int round_cost = settings.runs * settings.slice;
    const int rounds = agreement_only ? 1 : static_cast<int>(budget * (2. / 3) / round_cost);
    auto current = key.reset;
    Run best{std::numeric_limits<int>::max(), current, {}};
    for (int round = 0; round < rounds; ++round) {
        if (cpu_now() - start + round_cost > budget || seconds(CLOCK_UPTIME_RAW) >= deadline) break;
        key.reset = current;
        std::vector<Run> runs;
        for (int worker = 0; worker < settings.runs; ++worker) {
            const double began = cpu_now();
            runs.push_back(kick(packet, key, rng(), began, settings.slice, deadline, top));
            std::cout << "finisher " << round << ' ' << worker << ' ' << runs.back().score << ' '
                      << cpu_now() - began << '\n';
            print_deck("finisher-deck", runs.back().deck);
        }
        std::stable_sort(runs.begin(), runs.end(),
                         [](const Run& a, const Run& b) { return a.score < b.score; });
        const auto& leader = runs.front();
        if (leader.score < best.score) best = leader;
        current = leader.deck;
        std::vector<int> free_slots, free_cards;
        Mask agree{};
        for (int i = 0; i < N; ++i) {
            agree[i] = std::all_of(runs.begin(), runs.begin() + settings.leaders,
                                   [&](const Run& run) { return run.deck[i] == current[i]; });
            if (agree[i]) continue;
            free_slots.push_back(i);
            free_cards.push_back(current[i]);
        }
        std::cout << "round " << round << ' ' << leader.score << ' ' << best.score << ' '
                  << free_slots.size() << '\n';
        print_deck("leader-deck", leader.deck);
        print_deck("best-deck", best.deck);
        std::cout << "agreed";
        for (int i = 0; i < N; ++i)
            if (agree[i]) std::cout << ' ' << i;
        std::cout << '\n';
        if (best.score == 0 || agreement_only) break;
        std::shuffle(free_cards.begin(), free_cards.end(), rng);
        for (size_t i = 0; i < free_slots.size(); ++i) current[free_slots[i]] = free_cards[i];
        print_deck("restart-deck", current);
    }
    if (agreement_only) {
        if (best.output.empty()) throw std::runtime_error("agreement round did not run");
        return best;
    }
    key.reset = best.deck;
    const double began = cpu_now();
    return kick(packet, key, rng(), began, std::max(0., budget - (began - start)), deadline, top);
}

void packet_run(Packet& packet, Key key, uint64_t seed, double start, double budget,
                double deadline, char arm, int top) {
    Settings settings{};
    std::cin >> settings.runs >> settings.leaders >> settings.slice >> settings.screen_slice;
    if (!std::cin || settings.leaders < 1 || settings.runs < settings.leaders ||
        settings.slice < 1 || settings.screen_slice < 1)
        throw std::runtime_error("invalid consensus settings");
    // R=1 is the frozen baseline with the original seed, budget and output.
    if (arm == 'C' && settings.runs == 1) {
        br_packet(packet, key, seed, start, budget, deadline, 'K', top);
        return;
    }
    if (arm == 'C' || arm == 'T') {
        std::cout << repair(packet, key, seed, start, budget, deadline, top, settings,
                            arm == 'T').output;
        return;
    }
    if (key.readers[Space] != -1) throw std::runtime_error("site screen received a site");
    struct Candidate {
        int score, site;
        Deck deck;
    };
    std::vector<Candidate> sites;
    std::mt19937_64 rng(seed);
    for (int site = 0; site < N; ++site) {
        if (key.push[mod(site - 1)] == site) continue;
        if (cpu_now() - start + settings.screen_slice > budget || seconds(CLOCK_UPTIME_RAW) >= deadline)
            throw std::runtime_error("site screen ran out of time");
        key.readers[Space] = site;
        const double began = cpu_now();
        const auto run = kick(packet, key, rng(), began, settings.screen_slice, deadline, top);
        sites.push_back({run.score, site, run.deck});
        std::cout << "site-score " << site << ' ' << run.score << ' ' << cpu_now() - began << '\n';
        print_deck("site-deck", run.deck);
    }
    if (arm == 'H') return;
    std::stable_sort(sites.begin(), sites.end(),
                     [](const Candidate& a, const Candidate& b) { return a.score < b.score; });
    if (sites.size() < 3) throw std::runtime_error("not enough legal sites");
    const double allowance = (budget - (cpu_now() - start)) / 3;
    Run best{std::numeric_limits<int>::max(), {}, {}};
    int winner = -1;
    for (int rank = 0; rank < 3; ++rank) {
        const auto& candidate = sites[rank];
        key.readers[Space] = candidate.site;
        key.reset = candidate.deck;
        const uint64_t child_seed = rng();
        const double began = cpu_now();
        std::cout << "site-trial " << candidate.site << '\n';
        auto run = arm == 'V'
            ? repair(packet, key, child_seed, began, allowance, deadline, top, settings, false)
            : kick(packet, key, child_seed, began, allowance, deadline, top);
        std::cout << "site-final " << candidate.site << ' ' << run.score << '\n';
        print_deck("site-final-deck", run.deck);
        if (run.score < best.score) {
            best = std::move(run);
            winner = candidate.site;
        }
    }
    std::cout << "chosen-site " << winner << '\n' << best.output;
}
} // namespace cr2074
