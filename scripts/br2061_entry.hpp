// Entry point in the task-local copy of the pinned puzzle reader.
#include <string_view>

#include "br2061_escape.hpp"

static void br_packet(Packet& packet, Key key, uint64_t seed, double start, double budget,
                      double deadline, char arm, int top) {
    const int space = key.readers[Space];
    if (space < 0 || space >= N || width(key.push) < MinWidth || width(key.push) > MaxWidth ||
        key.push[mod(space - 1)] == space || top < 3 || top > N ||
        (arm != 'L' && arm != 'K' && arm != 'Q' && arm != 'D' && arm != 'A'))
        throw std::runtime_error("illegal basin settings or supplied move");
    const auto cells = HoleReplay::chronological(packet.glyphs.data(), packet.bounds.data());
    const pr2058::Peel<N, Letters, Lines> peel{cells, key.push, space};
    const auto pull = inverse(key.push);
    nd2059::FixedScore<N> score(Letters, Lines, 20, packet.bounds.data(), packet.glyphs.data(),
                               pull.data(), space);
    const auto cpu = [] { return seconds(CLOCK_PROCESS_CPUTIME_ID); };
    const auto expired = [&] { return cpu() - start >= budget || seconds(CLOCK_UPTIME_RAW) >= deadline; };

    if (arm == 'D') {
        const int initial = score(key.reset, 1);
        int minimum = std::numeric_limits<int>::max(), downhill = 0, evaluations = 0;
        for (int a = 0; a < N - 1 && !expired(); ++a) {
            for (int b = a + 1; b < N; ++b) {
                auto trial = key.reset;
                std::swap(trial[a], trial[b]);
                const int value = score(trial, 2);
                minimum = std::min(minimum, value);
                downhill += value < initial;
                ++evaluations;
            }
        }
        std::cout << "diag " << initial << ' ' << minimum << ' ' << downhill << ' ' << evaluations << '\n';
        return;
    }

    double descent_cpu = 0, vote_cpu = 0, escape_cpu = 0, kicked_cpu = 0;
    int64_t scored = 0, rankings = 0, look_trials = 0, moves = 0, kicks = 0, accepted = 0, lower = 0;
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> kick_size(2, 4), pick(0, top - 1), other(0, top - 2);
    auto deck = key.reset;
    int value = score(deck);
    const int initial = value;
    const char* stop = arm == 'Q' ? "price" : "time-cap";
    const auto descend = [&](const Deck& from, double& clock) {
        const double began = cpu();
        auto result = nd2059::descend(peel, score, from, 20, expired);
        clock += cpu() - began;
        scored += result.evaluations;
        rankings += result.rankings;
        return result;
    };
    const auto final_value = [](const auto& result) {
        return result.path.empty() ? result.initial_score : result.path.back().score;
    };
    const auto keep_descent = [&](const auto& result) {
        deck = result.deck;
        value = final_value(result);
        moves += result.path.size();
        stop = result.stop;
    };

    if (arm != 'Q') keep_descent(descend(deck, descent_cpu));
    dh2050::Slots<N> order{};
    bool ranked = false;
    while (arm != 'A' && (value > 0 || arm == 'Q') && !expired() &&
           std::string_view(stop) != "time-cap") {
        if (!ranked) {
            const double began = cpu();
            const auto votes = peel.rank(deck, expired);
            vote_cpu += cpu() - began;
            ++rankings;
            if (votes.capped || expired()) break;
            order = votes.order;
            ranked = true;
        }
        if (arm == 'L' || arm == 'Q') {
            const double began = cpu();
            if (score(deck, 1) != value) throw std::runtime_error("lookahead base score changed");
            const auto next = br2061::look<N>(deck, value, order, top,
                                             [&](const Deck& trial) { return score(trial, 2); }, expired);
            escape_cpu += cpu() - began;
            look_trials += next.evaluations;
            if (arm == 'Q') {
                std::cout << "price " << vote_cpu << ' ' << escape_cpu << ' ' << look_trials << ' '
                          << next.score << ' ' << next.capped << '\n';
                return;
            }
            if (next.capped) break;
            if (next.score >= value) {
                stop = "lookahead-minimum";
                break;
            }
            if (score(next.deck) != next.score) throw std::runtime_error("lookahead score mismatch");
            ++accepted;
            ++lower;
            ++moves;
            keep_descent(descend(next.deck, descent_cpu));
            if (value > next.score) throw std::runtime_error("lookahead descent raised score");
            ranked = false;
        } else {
            const double began = cpu();
            auto trial = deck;
            const int count = kick_size(rng);
            for (int i = 0; i < count; ++i) {
                const int a = pick(rng);
                const int b = other(rng);
                std::swap(trial[order[a]], trial[order[b + (b >= a)]]);
            }
            escape_cpu += cpu() - began;
            ++kicks;
            const auto next = descend(trial, kicked_cpu);
            if (std::string_view(next.stop) == "time-cap") break;
            if (final_value(next) > value) continue;
            ++accepted;
            lower += final_value(next) < value;
            moves += count;
            ranked = next.deck == deck;
            keep_descent(next);
        }
    }

    const int depth = peel.read(deck).depth;
    if (score(deck) != value || (value == 0 && depth != Cells))
        throw std::runtime_error("final puzzle replay disagrees");
    std::cout << "basin " << initial << ' ' << stop << ' ' << moves << ' ' << scored << ' '
              << rankings << ' ' << look_trials << ' ' << kicks << ' ' << accepted << ' ' << lower << '\n';
    std::cout << "final " << value << ' ' << depth << ' ' << expired() << '\n';
    std::cout << "deck";
    for (int glyph : deck) std::cout << ' ' << glyph;
    std::cout << '\n';
    const double before_naming = cpu();
    if (depth == Cells && !expired()) {
        key.reset = deck;
        Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, 0);
    }
    const double naming_cpu = cpu() - before_naming;
    std::cout << "cpu " << descent_cpu << ' ' << vote_cpu << ' ' << escape_cpu << ' '
              << kicked_cpu << ' ' << naming_cpu << '\n';
}
