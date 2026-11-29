// Grow the forced-replay horizon before handing the deck to frozen br2061 K.
#pragma once

#include "hd2069_prefix.hpp"

namespace hd2069 {

constexpr std::array<int, 6> Horizons{16, 24, 36, 48, 72, 108};
constexpr int QuietSweeps = 96;
constexpr int SwapCount = N * (N - 1) / 2;

void packet_run(Packet& packet, Key key, uint64_t seed, double start, double budget,
                double deadline, int top) {
    const int space = key.readers[Space];
    if (space < 0 || space >= N || width(key.push) < MinWidth || width(key.push) > MaxWidth ||
        key.push[mod(space - 1)] == space || top < 3 || top > N)
        throw std::runtime_error("illegal curriculum settings or supplied move");

    const auto pull = inverse(key.push);
    const auto cpu = [] { return seconds(CLOCK_PROCESS_CPUTIME_ID); };
    const double prefix_end = start + budget / 3;
    const auto expired = [&] { return cpu() >= prefix_end || seconds(CLOCK_UPTIME_RAW) >= deadline; };
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> kick_size(2, 4), pick(0, top - 1), other(0, top - 2);
    auto deck = key.reset;
    for (int horizon : Horizons) {
        if (expired()) break;
        const double began = cpu();
        const Prefix prefix(packet.bounds.data(), packet.glyphs.data(), Lines, horizon);
        const auto cells = HoleReplay::chronological(prefix.glyphs.data(), prefix.bounds.data());
        const pr2058::Peel<N, Letters, Lines> peel{cells, key.push, space};
        nd2059::FixedScore<N> score(Letters, Lines, 20, prefix.bounds.data(), prefix.glyphs.data(),
                                    pull.data(), space);
        const auto value_of = [](const auto& result) {
            return result.path.empty() ? result.initial_score : result.path.back().score;
        };
        const auto first = nd2059::descend(peel, score, deck, 20, expired);
        deck = first.deck;
        int value = value_of(first);
        int quiet = 0, kicks = 0, sweeps = first.evaluations / SwapCount;
        dh2050::Slots<N> order{};
        bool ranked = false;
        while (value > 0 && quiet < QuietSweeps && !expired()) {
            if (!ranked) {
                const auto votes = peel.rank(deck, expired);
                if (votes.capped || expired()) break;
                order = votes.order;
                ranked = true;
            }
            auto trial = deck;
            const int count = kick_size(rng);
            for (int i = 0; i < count; ++i) {
                const int a = pick(rng);
                const int b = other(rng);
                std::swap(trial[order[a]], trial[order[b + (b >= a)]]);
            }
            ++kicks;
            const auto next = nd2059::descend(peel, score, trial, 20, expired);
            const int completed = next.evaluations / SwapCount;
            sweeps += completed;
            if (std::string_view(next.stop) == "time-cap") break;
            quiet += completed;
            const int candidate = value_of(next);
            if (candidate > value) continue;
            if (candidate < value) quiet = 0;
            ranked = next.deck == deck;
            value = candidate;
            deck = next.deck;
        }
        if (score(deck) != value) throw std::runtime_error("prefix replay disagrees with descent");
        std::cout << "horizon " << horizon << ' ' << first.initial_score << ' ' << value << ' '
                  << (value == 0 ? "zero" : expired() ? "prefix-cap" : "sweep-floor") << ' '
                  << sweeps << ' ' << quiet << ' ' << kicks << ' ' << cpu() - began;
        for (int glyph : deck) std::cout << ' ' << glyph;
        std::cout << '\n' << std::flush;
    }

    std::cout << "handoff " << cpu() - start;
    for (int glyph : deck) std::cout << ' ' << glyph;
    std::cout << '\n' << std::flush;
    key.reset = deck;
    br_packet(packet, key, seed, start, budget, deadline, 'K', top);
}

}  // namespace hd2069
