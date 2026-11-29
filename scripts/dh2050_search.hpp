// Included inside the original reader's namespace after Packet, Trace and Score.
using HoleReplay = dh2050::Replay<N, Letters, Lines>;

struct HoleSearch {
    const Packet& packet;
    const Deck& partial;
    std::vector<HoleReplay::Cell> cells;
    const double cpu_deadline, awake_deadline;
    std::array<Deck, N> preference{};
    int count = 0, deepest = 0, bound_at_depth = 0, max_bound = 0, projected_bound = 0;
    uint64_t probes = 0, branches = 0, limits = 0, walked = 0, prelude_branches = 0;
    double binding_cpu = 0, projection_cpu = 0;

    HoleSearch(const Packet& p, const Deck& deck, double cpu_end, double awake_end)
        : packet(p), partial(deck), cpu_deadline(cpu_end), awake_deadline(awake_end) {
        count = std::count(partial.begin(), partial.end(), -1);
        if (count) cells = HoleReplay::chronological(packet.glyphs.data(), packet.bounds.data());
    }

    bool expired() const {
        return seconds(CLOCK_PROCESS_CPUTIME_ID) >= cpu_deadline ||
               seconds(CLOCK_UPTIME_RAW) >= awake_deadline;
    }

    static Mask safe_prelude(const Packet& packet, const Deck& reset, int space) {
        Deck at;
        at.fill(-1);
        for (int p = 0; p < N; ++p)
            if (reset[p] >= 0) at[reset[p]] = p;
        Mask required{};
        required[space] = true;
        for (int b = 0; b < Lines; ++b) {
            int phase = 0;
            for (int i = packet.bounds[b]; i < packet.bounds[b + 1]; ++i) {
                const int p = at[packet.glyphs[i]];
                if (p < 0) break;
                const int site = mod(p - phase);
                required[site] = true;
                if (site == space) break;
                phase = mod(phase + 1);
            }
        }
        return required;
    }

    bool prelude(int space, const Mask& forced) {
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        Deck& hint = preference[space];
        hint = partial;
        HoleReplay search(cells, partial, identity(), space, true, 16384, forced);
        const bool found = search.run(partial, [&](const Deck& reset, const Mask&, int) {
            hint = reset;
            return true;
        }, [&]{ return expired(); });
        prelude_branches += search.stats.bindings;
        binding_cpu += seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
        // A limited prelude leaves this space eligible for the move search.
        return found || search.stats.limited;
    }

    Trace project(const Key& key, int horizon) {
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        const int space = key.readers[Space];
        const auto& hint = preference[space];
        Deck at, preferred_at;
        at.fill(-1);
        preferred_at.fill(-1);
        Deck reset = partial;
        for (int p = 0; p < N; ++p) {
            if (reset[p] >= 0) at[reset[p]] = p;
            if (hint[p] >= 0) preferred_at[hint[p]] = p;
        }
        Mask bank{};
        for (int p : key.readers) bank[p] = true;
        int bound = 0;
        dh2050::Move<N> move(key.push);
        std::array<dh2050::Motion<N>, Lines> decks;
        Trace result;
        int phase = 0;
        for (int column = 0; column < horizon; ++column, phase = mod(phase + 1)) {
            bool more = false;
            for (int b = 0; b < Lines; ++b) {
                const int i = packet.bounds[b] + column;
                if (i >= packet.bounds[b + 1]) continue;
                more = true;
                auto& deck = decks[b];
                const int glyph = packet.glyphs[i];
                int p = at[glyph];
                if (p < 0) {
                    // Hints guide this projection only. Exact search starts
                    // with the input holes, and can take every legal branch.
                    for (int d = 0; d < Letters && p < 0; ++d) {
                        const int site = key.readers[d];
                        const int q = deck.origin_at[mod(site + phase)];
                        if (reset[q] < 0 && (hint[q] < 0 || hint[q] == glyph)) p = q;
                    }
                    const int suggested = preferred_at[glyph];
                    if (suggested >= 0 && reset[suggested] < 0 &&
                        (p < 0 || bank[mod(deck.position_of[suggested] - phase)])) p = suggested;
                    if (p >= 0) {
                        reset[p] = glyph;
                        at[glyph] = p;
                        ++bound;
                    }
                }
                const int site = p < 0 ? -1 : mod(deck.position_of[p] - phase);
                result.sites[i] = site;
                if (site < 0) continue;
                ++result.counts[site];
                if (site == space) move.apply(deck, mod(phase + 1));
            }
            if (!more) break;
        }
        result.bound = bound;
        projection_cpu += seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
        return result;
    }

    template<class Visitor>
    bool exact(const Key& key, const Mask& forced, uint64_t cap, Visitor&& visitor) {
        if (expired()) return false;
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        const int space = key.readers[Space];
        HoleReplay search(cells, partial, key.push, space, false, cap, forced);
        const bool found = search.run(preference[space], [&](const Deck& reset, const Mask&, int) {
            Mask used{};
            Deck filled = reset;
            for (int g : filled)
                if (g >= 0) used[g] = true;
            int g = 0;
            for (int& slot : filled) {
                if (slot >= 0) continue;
                while (used[g]) ++g;
                slot = g++;
            }
            Key witness = key;
            witness.reset = filled;
            return visitor(witness);
        }, [&]{ return expired(); });
        ++probes;
        const auto& s = search.stats;
        branches += s.bindings;
        walked += s.cells;
        limits += s.limited;
        if (s.depth > deepest || (s.depth == deepest && s.bound_at_depth > bound_at_depth)) {
            deepest = s.depth;
            bound_at_depth = s.bound_at_depth;
        }
        max_bound = std::max(max_bound, s.max_bound);
        binding_cpu += seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
        return found;
    }

    void print(int coverage) const {
        std::cout << "holes " << count << ' ' << coverage << ' ' << projected_bound << ' '
                  << deepest << ' ' << bound_at_depth << ' ' << max_bound << ' ' << probes << ' '
                  << limits << ' ' << branches << ' ' << walked << ' ' << prelude_branches << ' '
                  << binding_cpu << ' ' << projection_cpu << '\n';
    }
};
