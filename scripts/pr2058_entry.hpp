// Included at file scope by the task-owned copy of the step 2057 reader.
static void peel_packet(Packet& packet, Key key, uint64_t seed, double start, double budget,
                        double deadline, int k, int beam, int limit) {
    using Peel = pr2058::Peel<N, Letters, Lines>;
    const auto cells = HoleReplay::chronological(packet.glyphs.data(), packet.bounds.data());
    const int space = key.readers[Space];
    if (space < 0 || space >= N || width(key.push) < MinWidth || width(key.push) > MaxWidth ||
        key.push[mod(space - 1)] == space || k < 0 || k > Peel::Swaps ||
        (beam != 1 && beam != 3) || limit < 0)
        throw std::runtime_error("illegal peel settings or supplied move");
    const Peel peel{cells, key.push, space};
    const auto expired = [&] {
        return seconds(CLOCK_PROCESS_CPUTIME_ID) - start >= budget || seconds(CLOCK_UPTIME_RAW) >= deadline;
    };
    if (k == 0) {
        // Only the post-seal diagnostic receives the planted deck.
        Deck truth;
        for (int& glyph : truth) std::cin >> glyph;
        if (!std::cin || !permutation(truth)) throw std::runtime_error("diagnostic deck");
        const auto rank = peel.rank(key.reset, expired);
        if (rank.capped || expired()) throw std::runtime_error("diagnostic replay timed out");
        std::cout << "diagnostic " << rank.miss.depth << ' ' << rank.best << ' ' << rank.miss.origin;
        for (int p : rank.order) std::cout << ' ' << p;
        std::cout << '\n';
        const auto pairs = Peel::ordered_swaps(rank);
        for (int i = 0; i < Peel::Swaps; ++i) {
            const auto [a, b] = pairs[i];
            if (key.reset[a] == truth[a] || key.reset[b] == truth[b]) continue;
            const int fixed = (key.reset[a] == truth[b]) + (key.reset[b] == truth[a]);
            if (fixed == 0) continue;
            auto deck = key.reset;
            std::swap(deck[a], deck[b]);
            std::cout << "fix " << a << ' ' << b << ' ' << fixed << ' '
                      << peel.read(deck).depth << ' ' << i + 1 << '\n';
        }
        return;
    }
    const auto result = peel.run(key.reset, k, beam, limit, expired);
    const auto& state = result.state;
    std::cout << "peel " << result.stop << ' ' << peel.read(key.reset).depth << ' ' << state.depth
              << ' ' << result.rankings << ' ' << result.replays << '\n';
    for (const auto& step : state.path)
        std::cout << "swap " << step.positions.first << ' ' << step.positions.second << ' '
                  << step.depth << ' ' << step.rank << '\n';
    std::cout << "deck";
    for (int g : state.deck) std::cout << ' ' << g;
    std::cout << '\n';
    if (state.depth != Cells || expired()) return;
    key.reset = state.deck;
    Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, 0);
}
