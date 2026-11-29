// Recombine stalled Separator decks, then call the unchanged step 2061 K reader.
#include "rx2079_cycles.hpp"

namespace rx2079 {
constexpr int Population = 8;
constexpr double Slice = 12.0;
constexpr double Reserve = 0.03;

void packet_run(Packet& packet, Key key, uint64_t seed, double start, double budget,
                double deadline, char arm, int top) {
    using cr2074::Run;
    using cr2074::cpu_now;
    using cr2074::print_deck;
    const int site = key.readers[Space];
    if (site < 0 || site >= N || key.push[mod(site - 1)] == site ||
        width(key.push) < MinWidth || width(key.push) > MaxWidth || top != 24)
        throw std::runtime_error("illegal crossover settings or supplied move");

    const auto pull = inverse(key.push);
    nd2059::FixedScore<N> score(Letters, Lines, 20, packet.bounds.data(), packet.glyphs.data(),
                               pull.data(), site);
    const auto elapsed = [&] { return cpu_now() - start; };
    const auto remaining = [&] { return budget - Reserve - elapsed(); };
    const auto expired = [&] { return remaining() <= 0 || seconds(CLOCK_UPTIME_RAW) >= deadline; };
    const auto checked_score = [&](const Deck& deck) { return score(deck); };
    const auto original = key.reset;
    std::vector<Run> population;
    Run leader{score(original), original, {}};
    auto leader_start = original;
    std::mt19937_64 kicks(seed);
    std::mt19937_64 pairs(seed ^ 0xa71f9e82540d35cbULL);
    std::cout << "rx " << site << ' ' << leader.score << ' ' << budget << '\n';
    print_deck("leader-deck", leader.deck);

    for (int round = 0; !expired(); ++round) {
        key.reset = original;
        Cross<Deck> cross{original, -1, 0};
        int sa = -1, sb = -1;
        const char* phase = arm == 'I' ? "restart" : "initial";
        if (arm == 'X' && round >= Population) {
            if (population.empty()) throw std::runtime_error("empty crossover population");
            const int count = static_cast<int>(population.size());
            const int first = std::uniform_int_distribution<int>(0, count - 1)(pairs);
            int second = first;
            if (count > 1) {
                second = std::uniform_int_distribution<int>(0, count - 2)(pairs);
                second += second >= first;
            }
            const auto& a = population[first];
            const auto& b = population[second];
            sa = a.score;
            sb = b.score;
            cross = choose(a.deck, sa, b.deck, sb, checked_score, expired);
            if (cross.mixed) key.reset = cross.deck;
            phase = cross.mixed ? "cross" : "fallback";
        }
        if (expired()) break;
        const double began = cpu_now();
        auto run = cr2074::kick(packet, key, kicks(), began, std::min(Slice, remaining()),
                               deadline, top);
        const double run_cpu = cpu_now() - began;
        const int result = run.score;
        if (result != score(run.deck)) throw std::runtime_error("K endpoint score changed");
        if (leader.output.empty() || run.score < leader.score) {
            leader = run;
            leader_start = key.reset;
        }
        bool admitted = false;
        if (arm == 'X' && std::none_of(population.begin(), population.end(),
                [&](const Run& prior) { return prior.deck == run.deck; })) {
            admitted = true;
            if (population.size() < Population) {
                population.push_back(std::move(run));
            } else {
                auto worst = std::max_element(population.begin(), population.end(),
                    [](const Run& a, const Run& b) { return a.score < b.score; });
                admitted = run.score < worst->score;
                if (admitted) *worst = std::move(run);
            }
        }
        int invariant = 0, distances = 0, count = 0;
        if (!population.empty()) {
            for (int p = 0; p < N; ++p)
                invariant += std::all_of(population.begin(), population.end(),
                    [&](const Run& member) { return member.deck[p] == population.front().deck[p]; });
            for (size_t i = 0; i < population.size(); ++i)
                for (size_t j = i + 1; j < population.size(); ++j) {
                    ++count;
                    for (int p = 0; p < N; ++p)
                        distances += population[i].deck[p] != population[j].deck[p];
                }
        }
        std::cout << "trial " << round << ' ' << phase << ' ' << elapsed() << ' ' << sa << ' ' << sb
                  << ' ' << cross.cycles << ' ' << cross.evaluations << ' ' << cross.score << ' '
                  << result << ' ' << admitted << ' ' << population.size() << ' ' << invariant << ' '
                  << distances << ' ' << count << ' ' << leader.score << ' ' << run_cpu << '\n';
        print_deck("leader-deck", leader.deck);
        std::cout.flush();
        if (leader.score == 0) {
            // A zero found just as a slice expired may need another call to name its readers.
            if (leader.output.find("\nexact ") == std::string::npos && !expired()) {
                key.reset = leader.deck;
                const double naming_start = cpu_now();
                auto named = cr2074::kick(packet, key, kicks(), naming_start, remaining(),
                                          deadline, top);
                if (named.score != 0) throw std::runtime_error("zero deck changed during naming");
                leader = std::move(named);
                leader_start = key.reset;
            }
            break;
        }
    }
    if (leader.output.empty()) throw std::runtime_error("crossover budget did not admit a run");
    std::cout << "rx-end " << elapsed() << ' ' << (seconds(CLOCK_UPTIME_RAW) >= deadline) << '\n';
    print_deck("winner-start", leader_start);
    std::cout << leader.output;
}
}  // namespace rx2079
