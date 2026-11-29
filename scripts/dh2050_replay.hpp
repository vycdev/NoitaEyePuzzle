#pragma once

#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <vector>

namespace dh2050 {

template<int N>
using Slots = std::array<int, N>;

// Deck labels in motion are their reset positions. Assigning a glyph to a
// reset position then affects every already-running body without copying decks.
template<int N>
struct Motion {
    Slots<N> origin_at{}, position_of{};

    Motion() {
        std::iota(origin_at.begin(), origin_at.end(), 0);
        position_of = origin_at;
    }
};

template<int N>
int wrap(int i) { return i < 0 ? i + N : (i >= N ? i - N : i); }

template<int N>
struct Move {
    Slots<N> source{}, target{};
    int size = 0;

    explicit Move(const Slots<N>& push) {
        for (int i = 0; i < N; ++i) {
            if (push[i] == i) continue;
            source[size] = i;
            target[size++] = push[i];
        }
    }

    void apply(Motion<N>& motion, int phase, bool undo = false) const {
        const auto& from = undo ? target : source;
        const auto& to = undo ? source : target;
        Slots<N> labels;
        for (int j = 0; j < size; ++j) labels[j] = motion.origin_at[wrap<N>(from[j] + phase)];
        for (int j = 0; j < size; ++j) {
            const int position = wrap<N>(to[j] + phase);
            motion.origin_at[position] = labels[j];
            motion.position_of[labels[j]] = position;
        }
    }
};

template<int N, int Readers, int Bodies>
class Replay {
public:
    struct Cell {
        int body, phase, glyph;
    };
    using Seen = std::array<bool, N>;

    struct Stats {
        uint64_t cells = 0, bindings = 0;
        int depth = 0, bound_at_depth = 0, max_bound = 0;
        bool limited = false;
    };

    static std::vector<Cell> chronological(const int* glyphs, const int* bounds) {
        std::vector<Cell> cells;
        for (int column = 0; column < bounds[Bodies]; ++column) {
            bool more = false;
            for (int b = 0; b < Bodies; ++b) {
                if (column >= bounds[b + 1] - bounds[b]) continue;
                cells.push_back({b, column % N, glyphs[bounds[b] + column]});
                more = true;
            }
            if (!more) break;
        }
        return cells;
    }

    // Test whether the required independent set can be extended to exactly
    // Readers sites. On the path cut at space, greedily picking the leftmost
    // available site gives maximum size.
    static bool extendible(const Seen& seen, int space, int forbidden) {
        int count = std::count(seen.begin(), seen.end(), true);
        bool preceding = false;
        for (int d = 1; d < N && count < Readers; ++d) {
            const int p = wrap<N>(space + d);
            const bool use = !preceding && p != forbidden && !seen[p]
                && !seen[wrap<N>(p - 1)] && !seen[wrap<N>(p + 1)];
            count += use;
            preceding = use;
        }
        return count == Readers;
    }

    Replay(const std::vector<Cell>& cells_, const Slots<N>& partial, const Slots<N>& push,
           int space_, bool prelude_, uint64_t binding_cap_, const Seen& forced = {})
        : cells(cells_), reset(partial), move(push), space(space_), prelude(prelude_),
          forbidden(prelude ? -1 : push[wrap<N>(space - 1)]), binding_cap(binding_cap_) {
        position.fill(-1);
        for (int p = 0; p < N; ++p) {
            if (reset[p] < 0) holes[hole_count++] = p;
            else position[reset[p]] = p;
        }
        seen = forced;
        seen[space] = true;
        required = std::count(seen.begin(), seen.end(), true);
    }

    // A visitor returning true stops at this replay. A false return enumerates
    // all compatible lazy assignments (untouched slots still denote free cards).
    template<class Visitor, class Expired>
    bool run(const Slots<N>& preference, Visitor&& visitor, Expired&& expired) {
        for (int p = 0; p < N; ++p)
            if (seen[p] && (p == forbidden || seen[wrap<N>(p + 1)])) return false;
        if (required > Readers || !extendible(seen, space, forbidden)) return false;
        Slots<N> preferred_position;
        preferred_position.fill(-1);
        for (int p = 0; p < N; ++p)
            if (preference[p] >= 0) preferred_position[preference[p]] = p;
        return visit(0, preferred_position, visitor, expired);
    }

    Stats stats{};

private:
    const std::vector<Cell>& cells;
    Slots<N> reset, position{}, holes{};
    std::array<Motion<N>, Bodies> decks{};
    std::array<bool, Bodies> ended{};
    Seen seen{};
    Move<N> move;
    int space;
    bool prelude;
    int forbidden, required = 0, hole_count = 0, bound = 0;
    uint64_t binding_cap;

    bool admits(int site) const {
        return site != forbidden && (seen[site] ||
            (required < Readers && !seen[wrap<N>(site - 1)] && !seen[wrap<N>(site + 1)]));
    }

    template<class Visitor, class Expired>
    bool visit(int index, const Slots<N>& preference, Visitor& visitor, Expired& expired) {
        if (++stats.cells % 512 == 0 && expired()) {
            stats.limited = true;
            return false;
        }
        if (index > stats.depth) {
            stats.depth = index;
            stats.bound_at_depth = bound;
        }
        if (index == static_cast<int>(cells.size()))
            return extendible(seen, space, forbidden) && visitor(reset, seen, bound);
        const Cell& cell = cells[index];
        const int glyph = cell.glyph;
        if (ended[cell.body]) return visit(index + 1, preference, visitor, expired);
        auto& deck = decks[cell.body];
        auto site_of = [&](int p) { return wrap<N>(deck.position_of[p] - cell.phase); };
        auto step = [&](int site) {
            const bool add = !seen[site];
            if (add) {
                seen[site] = true;
                ++required;
            }
            const bool is_space = site == space;
            const int phase = wrap<N>(cell.phase + 1);
            if (is_space) {
                if (prelude) ended[cell.body] = true;
                else move.apply(deck, phase);
            }
            // Prune when newly required sites can no longer fit in any bank.
            const bool ok = (!add || extendible(seen, space, forbidden)) &&
                            visit(index + 1, preference, visitor, expired);
            if (is_space) {
                if (prelude) ended[cell.body] = false;
                else move.apply(deck, phase, true);
            }
            if (add) {
                seen[site] = false;
                --required;
            }
            return ok;
        };
        if (position[glyph] >= 0) {
            const int site = site_of(position[glyph]);
            return admits(site) && step(site);
        }
        auto bind = [&](int p) {
            if (p < 0 || reset[p] >= 0) return false;
            const int site = site_of(p);
            if (!admits(site)) return false;
            if (stats.bindings == binding_cap) {
                stats.limited = true;
                return false;
            }
            ++stats.bindings;
            reset[p] = glyph;
            position[glyph] = p;
            stats.max_bound = std::max(stats.max_bound, ++bound);
            const bool ok = step(site);
            --bound;
            reset[p] = -1;
            position[glyph] = -1;
            return ok;
        };
        const int first = preference[glyph];
        if (bind(first)) return true;
        for (int j = 0; j < hole_count && !stats.limited; ++j)
            if (holes[j] != first && bind(holes[j])) return true;
        return false;
    }
};
}  // namespace dh2050
