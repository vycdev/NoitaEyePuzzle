#pragma once

// Exact forced replay for Separator practice sheets, with up to two moving sites.
#include <algorithm>
#include <array>
#include <limits>
#include <numeric>
#include <vector>

namespace tr2087 {
constexpr int MaxCards = 83;
using Counts = std::array<int, MaxCards>;
using Chart = std::array<unsigned char, MaxCards>;

class Score {
    struct State { Chart at{}, origin{}; };
    struct Action {
        int size = 0;
        Chart source{}, destination{};
    };

    int cards, word, target;
    std::array<int, 2> sites;
    std::vector<int> bounds, glyphs, phase, candidates;
    std::vector<std::vector<int>> occurrences;
    std::vector<std::array<Action, 2>> actions;
    State identity;
    Counts base_counts{};
    Chart base_inverse{};
    std::vector<int> reads, ages, snapshot_at, end_at, changes;
    std::vector<State> snapshots;
    int base_grammar = 0, base_value = -1;

    int wrap(int p) const { return p >= cards ? p - cards : p; }

    bool anchored(int p) const { return p == sites[0] || p == sites[1]; }

    int trigger(int p) const { return p == sites[0] ? 0 : p == sites[1] ? 1 : -1; }

    int read(const State& state, const Chart& inverse, int cell) const {
        return wrap(state.at[inverse[glyphs[cell]]] + cards - phase[cell]);
    }

    void apply(State& state, int mover, int next_phase) const {
        const auto& action = actions[next_phase][mover];
        Chart incoming;
        for (int i = 0; i < action.size; ++i) incoming[i] = state.origin[action.source[i]];
        for (int i = 0; i < action.size; ++i) {
            state.origin[action.destination[i]] = incoming[i];
            state.at[incoming[i]] = action.destination[i];
        }
    }

    int penalty(int age, bool space) const { return space ? age == 0 : age >= word; }
    static int after(int age, bool space) { return space ? 0 : std::max(age, 0) + 1; }

    int best_weight(const Counts& counts) const {
        if (!target) return 0;
        // Weight by size on disjoint paths is discretely concave because the
        // vertex sets are matchings in edge paths. Integer prices find the
        // exact target even when it lies between tied optimal sizes.
        const int scale = cards + 1;
        const auto penalized = [&](int price, int tie) {
            int prev = 0, prev2 = 0;
            for (int p : candidates) {
                const int best = p < 0 ? prev : std::max(prev, prev2 + (counts[p] - price) * scale + tie);
                prev2 = prev;
                prev = best;
            }
            const int size = tie == 1 ? prev % scale : (scale - prev % scale) % scale;
            return std::pair{(prev - tie * size) / scale, size};
        };
        const auto [initial, maximum] = penalized(0, 1);
        if (maximum == target) return initial;
        const int limit = *std::max_element(counts.begin(), counts.begin() + cards) + 1;
        if (maximum > target && penalized(0, -1).second <= target) return initial;
        int lo = maximum < target ? -limit : 0;
        int hi = maximum < target ? 0 : limit;
        while (hi - lo > 1) {
            const int price = lo + (hi - lo) / 2;
            if (penalized(price, 1).second >= target) lo = price;
            else hi = price;
        }
        return penalized(lo, 1).first + lo * target;
    }

    int cost(const Counts& counts, int grammar) const {
        return int(glyphs.size()) - counts[sites[0]] -
            (sites[1] < 0 ? 0 : counts[sites[1]]) - best_weight(counts) + grammar;
    }

    int full(const Chart& inverse, bool cache, std::vector<int>* path = nullptr) {
        Counts counts{};
        int grammar = 0;
        if (cache) {
            snapshots.clear();
            snapshots.push_back(identity);
        }
        for (size_t b = 1; b < bounds.size(); ++b) {
            State state = identity;
            int snapshot = 0, age = -1;
            for (int t = bounds[b - 1]; t < bounds[b]; ++t) {
                const int p = read(state, inverse, t), mover = trigger(p);
                ++counts[p];
                grammar += penalty(age, mover == 0);
                if (path) path->push_back(p);
                if (cache) {
                    reads[t] = p;
                    ages[t] = age;
                    snapshot_at[t] = snapshot;
                }
                age = after(age, mover == 0);
                if (mover >= 0 && t + 1 < bounds[b]) {
                    apply(state, mover, phase[t + 1]);
                    if (cache && actions[phase[t + 1]][mover].size) {
                        snapshot = static_cast<int>(snapshots.size());
                        snapshots.push_back(state);
                    }
                }
            }
        }
        if (cache) {
            base_counts = counts;
            base_grammar = grammar;
        }
        return cost(counts, grammar);
    }

    int alternative(const Chart& inverse) {
        changes.clear();
        for (int g = 0; g < cards; ++g)
            if (inverse[g] != base_inverse[g])
                changes.insert(changes.end(), occurrences[g].begin(), occurrences[g].end());
        if (changes.empty()) return base_value;
        std::sort(changes.begin(), changes.end());
        Counts counts = base_counts;
        int grammar = base_grammar;
        for (size_t i = 0; i < changes.size(); ++i) {
            const int t = changes[i];
            const auto& before = snapshots[snapshot_at[t]];
            const int p = read(before, inverse, t);
            if (trigger(p) == trigger(reads[t])) {
                --counts[reads[t]];
                ++counts[p];
                continue;
            }
            // Only the earliest changed trigger in each body needs a suffix replay.
            State state = before;
            int age = ages[t];
            for (int c = t; c < end_at[t]; ++c) {
                const int q = read(state, inverse, c), mover = trigger(q);
                ++counts[q];
                --counts[reads[c]];
                grammar += penalty(age, mover == 0) - penalty(ages[c], reads[c] == sites[0]);
                age = after(age, mover == 0);
                if (mover >= 0 && c + 1 < end_at[t]) apply(state, mover, phase[c + 1]);
            }
            while (i + 1 < changes.size() && changes[i + 1] < end_at[t]) ++i;
        }
        return cost(counts, grammar);
    }

public:
    Score(int n, int readers, int bodies, int max_word, const int* offsets, const int* text,
          const int* space_pull, int space, const int* extra_pull, int extra)
        : cards(n), word(max_word), target(readers - 1 - (extra >= 0)), sites{space, extra},
          bounds(offsets, offsets + bodies + 1), glyphs(text, text + offsets[bodies]),
          phase(glyphs.size()), occurrences(n), actions(n), reads(glyphs.size()), ages(glyphs.size()),
          snapshot_at(glyphs.size()), end_at(glyphs.size()) {
        std::array<bool, MaxCards> blocked{};
        const std::array<const int*, 2> pulls{space_pull, extra_pull};
        for (int p = 0; p < n; ++p) {
            identity.at[p] = identity.origin[p] = p;
            blocked[p] = anchored(wrap(p + 1)) || anchored(wrap(p + n - 1));
            for (int m = 0; m < 2; ++m) {
                if (sites[m] < 0) continue;
                blocked[p] |= wrap(pulls[m][p] + 1) == sites[m];
                if (pulls[m][p] == p) continue;
                for (int d = 0; d < n; ++d) {
                    auto& action = actions[d][m];
                    action.source[action.size] = wrap(pulls[m][p] + d);
                    action.destination[action.size++] = wrap(p + d);
                }
            }
        }
        if (space == extra || target < 0 || blocked[space] || (extra >= 0 && blocked[extra]))
            return;
        int capacity = 0;
        bool previous = false;
        for (int offset = 1; offset < n; ++offset) {
            const int p = wrap(space + offset);
            const bool open = !blocked[p] && !anchored(p);
            candidates.push_back(open ? p : -1);
            previous = open && !previous;
            capacity += previous;
        }
        if (capacity < target) return;
        for (int b = 0; b < bodies; ++b) {
            for (int t = offsets[b]; t < offsets[b + 1]; ++t) {
                phase[t] = (t - offsets[b]) % n;
                end_at[t] = offsets[b + 1];
                occurrences[glyphs[t]].push_back(t);
            }
        }
        changes.reserve(glyphs.size());
        snapshots.reserve(glyphs.size() + 1);
        legal = true;
    }
    bool legal = false;

    template<class Deck>
    int operator()(const Deck& deck, int mode = 0, std::vector<int>* path = nullptr) {
        if (!legal) return -1;
        Chart inverse{};
        for (int p = 0; p < cards; ++p) inverse[deck[p]] = p;
        if (mode == 2) return alternative(inverse);
        const int value = full(inverse, mode == 1, path);
        if (mode == 1) {
            base_inverse = inverse;
            base_value = value;
        }
        return value;
    }

    // Complete the used sites to a legal bank at zero. Stable ties leave
    // unused names free for the language scorer.
    std::vector<int> complete_bank(const std::vector<int>& path) const {
        std::array<bool, MaxCards> used{};
        for (int p : path) used[p] = true;
        int required = std::count(used.begin(), used.end(), true) - used[sites[0]];
        if (sites[1] >= 0) required -= used[sites[1]];
        std::vector dp(candidates.size() + 2, std::vector<int>(target + 1, -MaxCards));
        for (auto& row : dp) row[0] = 0;
        for (size_t i = 2; i < dp.size(); ++i) {
            const int p = candidates[i - 2];
            for (int k = 1; k <= target; ++k)
                dp[i][k] = std::max(dp[i - 1][k],
                    p < 0 ? -MaxCards : dp[i - 2][k - 1] + used[p]);
        }
        if (dp.back()[target] != required) return {};
        std::vector<int> result;
        for (int i = static_cast<int>(dp.size()) - 1, k = target; k; --i) {
            if (dp[i][k] != dp[i - 1][k]) {
                result.push_back(candidates[i - 2]);
                --k;
                --i;
            }
        }
        std::reverse(result.begin(), result.end());
        if (sites[1] >= 0) result.push_back(sites[1]);
        result.push_back(sites[0]);
        return result;
    }
};
}  // namespace tr2087
