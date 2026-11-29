#pragma once

// Localize the omitted move in a space-only replay, then extend directed
// card assignments with a bounded exact-prefix beam.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <functional>
#include <limits>
#include <random>
#include <utility>
#include <vector>

#include "tr2087_score.hpp"

namespace sm2092 {
constexpr int Cards = 83;
constexpr int Bodies = 9;
constexpr int Horizon = 96;
using Row = std::array<int, Cards>;
using Mask = unsigned __int128;
using Matrix = std::array<std::array<float, Cards>, Cards>;

inline Mask bit(int i) { return Mask{1} << i; }
inline int first(Mask x) {
    const auto low = uint64_t(x);
    return low ? std::countr_zero(low) : 64 + std::countr_zero(uint64_t(x >> 64));
}
inline int count(Mask x) {
    return std::popcount(uint64_t(x)) + std::popcount(uint64_t(x >> 64));
}
inline int width(const Row& row, int n) {
    int size = 0;
    for (int p = 0; p < n; ++p) size += row[p] != p;
    return size;
}
inline Row identity() {
    Row row{};
    std::iota(row.begin(), row.end(), 0);
    return row;
}
inline Row inverse(const Row& row, int n) {
    auto result = identity();
    for (int p = 0; p < n; ++p) result[row[p]] = p;
    return result;
}

struct Input {
    int n, readers, word, space, extra;
    uint64_t seed;
    Row space_push;
    std::vector<int> glyphs, bounds;

    int wrap(int p) const {
        if (p < 0) return p + n;
        return p >= n ? p - n : p;
    }
    Mask adjacent(int p) const { return bit(wrap(p - 1)) | bit(wrap(p + 1)); }
    bool anchor(int p) const { return p == space || p == extra; }
    int value(const Row& deck, const Row& push) const {
        const auto pull1 = inverse(space_push, n), pull2 = inverse(push, n);
        tr2087::Score score(n, readers, int(bounds.size()) - 1, word, bounds.data(),
                            glyphs.data(), pull1.data(), space, pull2.data(), extra);
        int value = score(deck);
        return value < 0 ? std::numeric_limits<int>::max() / 4 : value;
    }
};

struct Window {
    int begin = 0, length = 0, age = -1;
    Row start{};
};

struct Evidence {
    std::array<Window, Bodies> windows{};
    Matrix edges{};
    Row prefix_count{};
    Mask prefix = 0, preferred = 0;
    int shadow_score = 0, residual_cells = 0, early_residuals = 0, windows_used = 0;
    bool clean = false;
};

inline int after(int age, bool space) { return space ? 0 : std::max(age, 0) + 1; }

// Exact best separated bank for the residual, with both supplied sites anchored.
// The score's space-only replay drives the counts. The extra anchor is retained
// so a possible extra read need not itself look like a contradiction.
inline Mask residual_bank(const Input& in, const Row& weights) {
    constexpr int Impossible = -1000000000;
    std::vector values(in.n + 1, std::vector<int>(in.readers - 1, Impossible));
    for (auto& by_size : values) by_size[0] = 0;
    const Mask blocked = bit(in.space) | bit(in.extra) | in.adjacent(in.space) |
                         in.adjacent(in.extra) | bit(in.space_push[in.wrap(in.space - 1)]);
    for (int i = 1; i < in.n; ++i) {
        const int p = in.wrap(in.space + i);
        for (int k = 1; k < in.readers - 1; ++k) {
            values[i + 1][k] = values[i][k];
            if (!(blocked & bit(p)))
                values[i + 1][k] = std::max(values[i + 1][k], values[i - 1][k - 1] + weights[p]);
        }
    }
    Mask result = bit(in.space) | bit(in.extra);
    for (int i = in.n, k = in.readers - 2; i >= 2 && k; --i) {
        if (values[i][k] > values[i - 1][k]) {
            result |= bit(in.wrap(in.space + i - 1));
            --i;
            --k;
        }
    }
    return result;
}

inline bool bank_prefix(const Input& in, Mask sites) {
    if (count(sites) > in.readers || (sites & bit(in.space_push[in.wrap(in.space - 1)])))
        return false;
    while (sites) {
        const int p = first(sites);
        sites ^= bit(p);
        if (sites & in.adjacent(p)) return false;
    }
    return true;
}

inline Evidence localize(const Input& in, const Row& deck) {
    Evidence out;
    Row counts{};
    std::vector<int> shadow(in.glyphs.size()), grammar(in.glyphs.size());
    const auto reset = inverse(deck, in.n);
    const auto space_pull = inverse(in.space_push, in.n);
    const auto id = identity();
    tr2087::Score score(in.n, in.readers, int(in.bounds.size()) - 1, in.word,
                        in.bounds.data(), in.glyphs.data(), space_pull.data(), in.space,
                        id.data(), -1);
    out.shadow_score = score(deck);
    for (size_t b = 0; b + 1 < in.bounds.size(); ++b) {
        auto at = reset;
        auto& w = out.windows[b];
        int age = -1;
        bool before = true;
        for (int t = in.bounds[b]; t < in.bounds[b + 1]; ++t) {
            const int p = shadow[t] = at[in.glyphs[t]];
            grammar[t] = p == in.space ? age == 0 : age >= in.word;
            age = after(age, p == in.space);
            ++counts[p];
            if (before) {
                ++out.prefix_count[p];
                out.prefix |= bit(p);
            }
            for (int g = 0; g < in.n; ++g) {
                const int q = in.wrap(at[g] - 1);
                at[g] = p == in.space ? in.space_push[q] : q;
            }
            if (before && p == in.extra) {
                before = false;
                w = {t + 1, in.bounds[b + 1] - t - 1, age, at};
                out.windows_used += w.length > 0;
            }
        }
    }
    out.prefix |= bit(in.space) | bit(in.extra);
    out.clean = bank_prefix(in, out.prefix);
    Row weights{};
    for (int p = 0; p < in.n; ++p) {
        // A hard prefix bank is used only if it fits. The scrambled-deck
        // fallback gives earlier repeated reads greater weight.
        weights[p] = counts[p] + (out.clean ? 4096 * bool(out.prefix & bit(p))
                                          : 8 * out.prefix_count[p]);
    }
    out.preferred = residual_bank(in, weights);
    if (out.clean && (out.prefix & out.preferred) != out.prefix) out.clean = false;
    for (size_t t = 0; t < shadow.size(); ++t)
        out.residual_cells += !(out.preferred & bit(shadow[t])) || grammar[t];

    for (const auto& w : out.windows) {
        float confidence = 1.0F;
        auto trajectory = id;
        // A directed edge is a single counterfactual displacement after the
        // first extra read. Follow its position under the shadow's space
        // schedule, discounting later observations where triggers can diverge.
        for (int d = 0; d < std::min(w.length, 28); ++d) {
            const int t = w.begin + d, q = w.start[in.glyphs[t]], p = shadow[t];
            const bool contradiction = !(out.preferred & bit(p)) || grammar[t];
            out.early_residuals += contradiction;
            for (int r = 0; r < in.n; ++r) {
                const int trial = trajectory[r];
                const bool known = out.prefix & bit(trial);
                float value = !(out.preferred & bit(trial)) ? -1.0F : known ? 1.0F : 0.45F;
                if (grammar[t]) value = trial == in.space ? 1.0F : -1.0F;
                if (!contradiction && in.anchor(p) && p != trial) value -= 0.8F;
                if (contradiction && in.anchor(trial) && !grammar[t]) value -= 0.2F;
                out.edges[q][r] += confidence * value;
            }
            if (p == in.extra) break;
            for (int r = 0; r < in.n; ++r) {
                const int slot = in.wrap(trajectory[r] - 1);
                trajectory[r] = p == in.space ? in.space_push[slot] : slot;
            }
            confidence *= p == in.space ? 0.58F : 0.90F;
        }
    }
    for (int q = 0; q < in.n; ++q) {
        const float baseline = out.edges[q][q];
        for (int p = 0; p < in.n; ++p) out.edges[q][p] -= baseline;
    }
    return out;
}

struct State {
    std::array<int8_t, Cards> push{};
    std::array<uint8_t, Bodies> age{};
    std::array<Mask, Bodies> space{}, extra{};
    Mask used = 0, taken = 0, moved = 0;
    float evidence = 0;
    float merit = 0;
    uint32_t order = 0;
};

inline State initial(const Input& in, const Evidence& ev) {
    State state;
    state.push.fill(-1);
    state.used = ev.prefix;
    for (size_t b = 0; b + 1 < in.bounds.size(); ++b) {
        state.age[b] = uint8_t(ev.windows[b].age + 1);
        state.extra[b] = 1; // The omitted event at displacement phase zero.
    }
    return state;
}

inline int position(const Input& in, int start, int clock, Mask space, Mask extra,
                    const Row& push) {
    int at = start;
    while (space || extra) {
        const int d = first(space | extra);
        const int phase = d % in.n;
        const int source = in.wrap(at - phase);
        const int target = extra & bit(d) ? push[source] : in.space_push[source];
        at = in.wrap(target + phase);
        space &= ~bit(d);
        extra &= ~bit(d);
    }
    return in.wrap(at - clock % in.n);
}

struct PrefixBeam {
    const Input& in;
    const Evidence& ev;
    int cap, support_limit, lookahead;
    float sparsity, prior;
    std::function<bool()> expired;
    uint64_t visits = 0;
    uint32_t serial = 0;
    bool halted = false;

    bool extend_bank(int site, int blocking, Mask& used) const {
        if (used & bit(site)) return true;
        if (count(used) >= in.readers || (used & in.adjacent(site)) ||
            site == in.space_push[in.wrap(in.space - 1)] || site == blocking)
            return false;
        used |= bit(site);
        return true;
    }

    bool accept_site(int site, int clock, uint8_t& age, Mask& space, Mask& extra) const {
        if (site == in.space) {
            if (age == 1) return false;
            age = 1;
            space |= bit(clock + 1);
        } else {
            if (age >= in.word + 1) return false;
            age = std::max(2, int(age) + 1);
            if (site == in.extra) extra |= bit(clock + 1);
        }
        return true;
    }

    // Continue each body until the first unresolved card assignment. A
    // contradiction on that forced continuation rejects the partial move.
    bool compatible(const State& state, const std::array<int, Bodies>& cursors) const {
        Mask used = state.used;
        const int blocking = state.push[in.wrap(in.extra - 1)];
        for (size_t b = 0; b + 1 < in.bounds.size(); ++b) {
            const auto& window = ev.windows[b];
            auto space = state.space[b], extra = state.extra[b];
            auto age = state.age[b];
            const int limit = std::min({window.length, Horizon, cursors[b] + lookahead});
            for (int d = cursors[b]; d < limit; ++d) {
                int at = window.start[in.glyphs[window.begin + d]];
                bool known = true;
                for (Mask events = space | extra; events;) {
                    const int event = first(events);
                    const int phase = event % in.n;
                    const int source = in.wrap(at - phase);
                    const int dest = extra & bit(event) ? state.push[source] : in.space_push[source];
                    if (dest < 0) {
                        known = false;
                        break;
                    }
                    at = in.wrap(dest + phase);
                    events ^= bit(event);
                }
                if (!known) break;
                const int site = in.wrap(at - d % in.n);
                if (!extend_bank(site, blocking, used) || !accept_site(site, d, age, space, extra))
                    return false;
            }
        }
        return true;
    }

    // At depth d, every previously read glyph has a fixed causal history.
    // Encountering an unassigned edge branches only that source card.
    // Destination uniqueness and bank compatibility prune each branch.
    void read(State state, int b, int d, int at, Mask space, Mask extra,
              std::vector<State>& next) {
        if (halted || ((++visits & 8191U) == 0 && expired())) {
            halted = true;
            return;
        }
        while (space || extra) {
            const int event = first(space | extra);
            const int phase = event % in.n;
            const int q = in.wrap(at - phase);
            const bool second = extra & bit(event);
            space &= ~bit(event);
            extra &= ~bit(event);
            if (!second) {
                at = in.wrap(in.space_push[q] + phase);
            } else if (state.push[q] >= 0) {
                at = in.wrap(state.push[q] + phase);
            } else {
                const int emitted = in.wrap(in.extra - 1);
                const int moved = count(state.moved);
                for (int p = 0; p < in.n; ++p) {
                    if ((state.taken & bit(p)) || (q == emitted && (state.used & bit(p)))) continue;
                    const Mask added = p == q ? 0 : bit(p) | bit(q);
                    if (added && moved + count(added & ~state.moved) > support_limit) continue;
                    auto branch = state;
                    branch.push[q] = int8_t(p);
                    branch.taken |= bit(p);
                    branch.moved |= added;
                    branch.evidence += ev.edges[q][p];
                    read(branch, b, d, in.wrap(p + phase), space, extra, next);
                }
                return;
            }
        }
        const int p = in.wrap(at - d % in.n);
        if (!extend_bank(p, state.push[in.wrap(in.extra - 1)], state.used) ||
            !accept_site(p, d, state.age[b], state.space[b], state.extra[b]))
            return;
        state.merit = sparsity * count(state.moved) + 0.65F * count(state.used & ~ev.prefix)
                    - prior * state.evidence;
        state.order = serial++;
        next.push_back(state);
        if (int(next.size()) == cap * 16) {
            std::nth_element(next.begin(), next.begin() + cap, next.end(), better);
            next.resize(cap);
        }
    }

    static bool better(const State& x, const State& y) {
        return std::pair{x.merit, x.order} < std::pair{y.merit, y.order};
    }

    template<class Harvest>
    int run(int order, const Harvest& harvest) {
        if (!ev.clean || !ev.windows_used) return 0;
        std::vector<State> beam{initial(in, ev)}, next;
        next.reserve(cap * 8);
        std::array<int, Bodies> cursors{};
        int filled = 0;
        for (int d = 0; d < Horizon; ++d) {
            bool saw = false;
            for (int k = 0; k + 1 < int(in.bounds.size()); ++k) {
                if (expired()) return filled;
                const int b = order ? (k * 5 + d * 2) % (int(in.bounds.size()) - 1) : k;
                const auto& w = ev.windows[b];
                if (w.length <= d) continue;
                saw = true;
                next.clear();
                const int start = w.start[in.glyphs[w.begin + d]];
                for (const auto& state : beam) {
                    read(state, b, d, start, state.space[b], state.extra[b], next);
                    if (halted) return filled;
                }
                ++cursors[b];
                if (lookahead)
                    std::erase_if(next, [&](const State& state) { return !compatible(state, cursors); });
                if (next.empty()) {
                    harvest(beam, d, true);
                    return filled;
                }
                if (int(next.size()) > cap) {
                    std::nth_element(next.begin(), next.begin() + cap, next.end(), better);
                    next.resize(cap);
                }
                beam.swap(next);
            }
            if (!saw) break;
            filled = d + 1;
            if (filled == 4 || filled == 8 || filled == 12 || filled == 20 ||
                filled == 32 || filled == 48 || filled == 72) harvest(beam, filled, false);
        }
        harvest(beam, filled, true);
        return filled;
    }
};

inline std::vector<int> source_order(const Input& in, const Evidence& ev) {
    std::array<float, Cards> rank{};
    for (int q = 0; q < in.n; ++q) {
        for (int p = 0; p < in.n; ++p) {
            const float weight = ev.edges[q][p];
            rank[q] = std::max(rank[q], weight);
            rank[p] = std::max(rank[p], 0.58F * weight);
        }
    }
    std::vector<int> order(in.n);
    std::iota(order.begin(), order.end(), 0);
    std::stable_sort(order.begin(), order.end(), [&](int a, int b) { return rank[a] > rank[b]; });
    return order;
}

inline bool complete(const Input& in, const Evidence& ev, const State& state, int size,
                     const std::vector<int>& order, int variant, std::mt19937_64& rng, Row& result) {
    Mask active = state.moved;
    if (count(active) > size) return false;
    auto pick = order;
    if (variant) {
        std::shuffle(pick.begin(), pick.end(), rng);
        if (variant % 2)
            std::stable_partition(pick.begin(), pick.end(), [&](int p) {
                return std::find(order.begin(), order.begin() + std::min(in.n, 2 * size + 6), p) !=
                       order.begin() + std::min(in.n, 2 * size + 6);
            });
    }
    for (int p : pick) {
        if (count(active) == size) break;
        if (state.push[p] < 0 && !(state.taken & bit(p))) active |= bit(p);
    }
    if (count(active) != size) return false;
    result = identity();
    std::vector<int> from, to;
    for (int p = 0; p < in.n; ++p) {
        if (state.push[p] >= 0) result[p] = state.push[p];
        if (active & bit(p)) {
            if (state.push[p] < 0) from.push_back(p);
            if (!(state.taken & bit(p))) to.push_back(p);
        }
    }
    if (from.size() != to.size()) return false;
    const int k = int(from.size()), limit = 1 << k;
    std::array<float, 4096> values;
    std::array<int8_t, 4096> chosen;
    std::fill_n(values.begin(), limit, -std::numeric_limits<float>::infinity());
    values[0] = 0;
    const int emitted = in.wrap(in.extra - 1);
    for (int mask = 0; mask < limit - 1; ++mask) {
        if (!std::isfinite(values[mask])) continue;
        const int i = std::popcount(unsigned(mask));
        for (int j = 0; j < k; ++j) {
            if (mask & (1 << j) || from[i] == to[j] ||
                (from[i] == emitted && (state.used & bit(to[j])))) continue;
            const int next = mask | (1 << j);
            const float score = values[mask] + ev.edges[from[i]][to[j]];
            if (score > values[next]) {
                values[next] = score;
                chosen[next] = int8_t(j);
            }
        }
    }
    if (!std::isfinite(values[limit - 1])) return false;
    for (int i = k - 1, mask = limit - 1; i >= 0; --i) {
        const int j = chosen[mask];
        result[from[i]] = to[j];
        mask ^= 1 << j;
    }
    return true;
}
} // namespace sm2092
