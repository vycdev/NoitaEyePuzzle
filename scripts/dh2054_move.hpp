// The prefix check uses a single reset assignment and bank across all bodies.
struct MoveScreen {
    using Engine = dh2054::Replay<N, Letters, Lines>;
    static constexpr int Limit = 96;

    struct Entry {
        Deck push{};
        Deck hint{};
        int space = -1;
        int rank = -1;
        bool refuted = false;
    };

    std::array<int, Lines> shared{};
    std::vector<Engine::Cell> cells;
    std::vector<Entry> cache;
    const Deck& partial;
    uint64_t tests = 0, hits = 0, refuted = 0, limited = 0;
    double cpu = 0;

    MoveScreen(const Packet& packet, const Deck& reset) : partial(reset) {
        if (std::find(reset.begin(), reset.end(), -1) == reset.end()) return;
        cache.resize(8192);
        cells = Engine::chronological(packet.glyphs.data(), packet.bounds.data());
        for (int a = 0; a < Lines; ++a) {
            for (int b = a + 1; b < Lines; ++b) {
                int i = packet.bounds[a], j = packet.bounds[b];
                while (i < packet.bounds[a + 1] && j < packet.bounds[b + 1] &&
                       packet.glyphs[i] == packet.glyphs[j]) {
                    ++i;
                    ++j;
                }
                const int matched = i - packet.bounds[a];
                shared[a] = std::max(shared[a], matched);
                shared[b] = std::max(shared[b], matched);
            }
        }
    }

    const Entry& check(const Key& key, const Mask& forced, const Deck& preference,
                       const HoleSearch& holes) {
        const int space = key.readers[Space];
        size_t hash = static_cast<size_t>(space + 1);
        for (int p = 0; p < N; ++p) {
            if (key.push[p] != p) hash = (hash ^ ((p + 1) * N + key.push[p])) * 16777619u;
        }
        Entry& entry = cache[hash % cache.size()];
        if (entry.space == space && entry.push == key.push) {
            ++hits;
            return entry;
        }
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        entry.push = key.push;
        entry.space = space;
        entry.hint = preference;
        Engine replay(cells, partial, key.push, space, false, Limit, forced, &shared);
        const bool found = replay.run(preference, [&](const Deck& reset, const Mask&, int) {
            // Pass the exact prefix assignment forward as the trial's first
            // completion to consider. It never constrains full replay.
            entry.hint = reset;
            return true;
        }, [&] { return holes.expired(); });
        entry.refuted = !found && !replay.stats.limited;
        // Confirmed prefixes outrank any limited probe. Within that latter
        // group, prefer the move whose deepest exact branch reached more cells.
        entry.rank = found ? Cells + 1 : replay.stats.enforced;
        ++tests;
        refuted += entry.refuted;
        limited += replay.stats.limited;
        cpu += seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
        return entry;
    }
};
