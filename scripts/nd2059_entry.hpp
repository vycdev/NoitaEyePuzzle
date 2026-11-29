// Included by the task-local copy of the frozen pr2058 reader.
#include "nd2059_descent.hpp"

static void nd_packet(Packet& packet, Key key, uint64_t seed, double start, double budget,
                      double deadline, char arm, int limit) {
    using Peel = pr2058::Peel<N, Letters, Lines>;
    const int space = key.readers[Space];
    if (space < 0 || space >= N || width(key.push) < MinWidth || width(key.push) > MaxWidth ||
        key.push[mod(space - 1)] == space || limit < 0 ||
        (arm != 'A' && arm != 'B' && arm != 'C' && arm != 'D'))
        throw std::runtime_error("illegal descent settings or supplied move");
    const auto cells = HoleReplay::chronological(packet.glyphs.data(), packet.bounds.data());
    const Peel peel{cells, key.push, space};
    const auto pull = inverse(key.push);
    nd2059::FixedScore<N> score(Letters, Lines, 20, packet.bounds.data(), packet.glyphs.data(),
                               pull.data(), space);
    const auto expired = [&] {
        return seconds(CLOCK_PROCESS_CPUTIME_ID) - start >= budget || seconds(CLOCK_UPTIME_RAW) >= deadline;
    };
    if (arm == 'D') {
        const auto votes = peel.rank(key.reset, expired);
        if (votes.capped || expired()) throw std::runtime_error("diagnostic time cap");
        std::cout << "diag " << score(key.reset, 1) << ' ' << votes.miss.depth << '\n';
        std::cout << "order";
        for (int pos : votes.order) std::cout << ' ' << pos;
        std::cout << "\nscores";
        for (int a = 0; a < N; ++a) {
            if (expired()) throw std::runtime_error("diagnostic time cap");
            for (int b = a + 1; b < N; ++b) {
                auto deck = key.reset;
                std::swap(deck[a], deck[b]);
                std::cout << ' ' << score(deck, 2);
            }
        }
        std::cout << '\n';
        return;
    }
    const auto report = [&](char phase, const nd2059::Stage<N>& result) {
        std::cout << "phase " << phase << ' ' << result.stop << ' ' << result.initial_score << ' '
                  << result.initial_depth << ' ' << result.evaluations << ' ' << result.rankings
                  << ' ' << result.looks << '\n';
        for (const auto& step : result.path)
            std::cout << "swap " << step.pair.first << ' ' << step.pair.second << ' '
                      << step.score << ' ' << step.depth << ' ' << step.rank << '\n';
    };
    auto result = arm == 'C' ? nd2059::lookahead(peel, score, key.reset, 16, limit, expired)
                            : nd2059::descend(peel, score, key.reset, 20, expired);
    report(arm == 'C' ? 'C' : 'A', result);
    int value = score(result.deck);
    int depth = peel.read(result.deck).depth;
    if (arm == 'B' && value > 0 && depth < Cells && !expired()) {
        const auto tail = peel.run(result.deck, 16, 3, limit, expired);
        nd2059::Stage<N> phase{tail.state.deck, value, depth};
        phase.stop = tail.stop;
        phase.rankings = tail.rankings;
        phase.looks = tail.replays;
        auto deck = result.deck;
        for (const auto& step : tail.state.path) {
            const auto [a, b] = step.positions;
            std::swap(deck[a], deck[b]);
            phase.path.push_back({step.positions, score(deck), step.depth, step.rank});
        }
        if (deck != phase.deck) throw std::runtime_error("peel path deck mismatch");
        report('B', phase);
        result = phase;
        value = score(result.deck);
        depth = peel.read(result.deck).depth;
    }
    std::cout << "final " << value << ' ' << depth << ' ' << expired() << '\n';
    std::cout << "deck";
    for (int glyph : result.deck) std::cout << ' ' << glyph;
    std::cout << '\n';
    if (value == 0 && depth != Cells) throw std::runtime_error("score-zero deck failed bank replay");
    if (depth != Cells || expired()) return;
    key.reset = result.deck;
    Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, 0);
}
