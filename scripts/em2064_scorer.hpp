#pragma once
// Forced replay and exact fixed-cardinality reader banks for the Separator puzzle.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>
#include "em2064_bank.hpp"

namespace nd_score {
constexpr int MaxCards = 83;
using Chart = std::array<uint8_t, MaxCards>;
using Counts = std::array<int, MaxCards>;

struct State {
    Chart position{}, origin{};
};

struct Grade {
    int score = -1;
    int separator = -1;
};

struct Site {
    int separator;
    std::vector<int> candidates;  // -1 cuts the reader path at the forbidden site.
};

struct Trace {
    Counts counts{};
    int grammar = 0;
    std::vector<State> snapshots;
    std::vector<int> snapshot_at, reads, age_before;
};

class Scorer {
    const int cards, readers, max_word;
    const std::vector<int> offsets, glyphs;
    std::vector<int> phases, ends;
    std::vector<std::vector<int>> occurrences;
    std::vector<std::vector<int>> moved_to, moved_from;
    std::vector<Site> sites;
    std::vector<Trace> caches;
    State identity;
    Chart current{};
    Grade current_grade;
    std::vector<int> changes;
    uint64_t scored = 0, incremental = 0, suffix_cells = 0;

    int wrap(int slot) const { return slot >= cards ? slot - cards : slot; }
    int read_site(const State& state, int origin, int phase) const {
        return wrap(state.position[origin] + cards - phase);
    }

    void after_space(State& state, int phase) const {
        const auto& from = moved_from[phase];
        const auto& to = moved_to[phase];
        Chart released;
        for (size_t i = 0; i < from.size(); ++i) released[i] = state.origin[from[i]];
        for (size_t i = 0; i < to.size(); ++i) {
            const int origin = released[i];
            state.origin[to[i]] = origin;
            state.position[origin] = to[i];
        }
    }

    int penalty(int age, bool space) const { return space ? age == 0 : age >= max_word; }
    static int after(int age, bool space) { return space ? 0 : std::max(age, 0) + 1; }

    int cost(const Site& site, const Counts& counts, int grammar) const {
        const int weight = exact_bank_weight(site.candidates.data(), int(site.candidates.size()),
                                             counts.data(), readers - 1);
        return weight < 0 ? -1 : int(glyphs.size()) - counts[site.separator] - weight + grammar;
    }

    int replay(const Chart& inverse, const Site& target, Trace* cache) const {
        Counts counts{};
        int grammar = 0;
        if (cache) {
            cache->snapshots.clear();
            cache->snapshots.push_back(identity);
        }
        for (size_t b = 1; b < offsets.size(); ++b) {
            State state = identity;
            int snapshot = 0, age = -1;
            for (int t = offsets[b - 1]; t < offsets[b]; ++t) {
                const int p = read_site(state, inverse[glyphs[t]], phases[t]);
                const bool space = p == target.separator;
                ++counts[p];
                grammar += penalty(age, space);
                if (cache) {
                    cache->reads[t] = p;
                    cache->age_before[t] = age;
                    cache->snapshot_at[t] = snapshot;
                }
                age = after(age, space);
                if (space && t + 1 < offsets[b]) {
                    after_space(state, phases[t + 1]);
                    if (cache) {
                        snapshot = int(cache->snapshots.size());
                        cache->snapshots.push_back(state);
                    }
                }
            }
        }
        if (cache) {
            cache->counts = counts;
            cache->grammar = grammar;
        }
        return cost(target, counts, grammar);
    }

    int update(const Chart& inverse, const Site& target, const Trace& cache) {
        Counts counts = cache.counts;
        int grammar = cache.grammar;
        for (size_t i = 0; i < changes.size(); ++i) {
            const int cell = changes[i];
            const State& original = cache.snapshots[cache.snapshot_at[cell]];
            const int p = read_site(original, inverse[glyphs[cell]], phases[cell]);
            const int previous = cache.reads[cell];
            if ((p == target.separator) == (previous == target.separator)) {
                --counts[previous];
                ++counts[p];
                continue;
            }
            // All earlier move decisions still agree. Only this body's suffix
            // can have a new origin path or a different grammar age.
            State state = original;
            const int end = ends[cell];
            suffix_cells += end - cell;
            int age = cache.age_before[cell];
            for (int t = cell; t < end; ++t) {
                const int site = read_site(state, inverse[glyphs[t]], phases[t]);
                const bool space = site == target.separator;
                ++counts[site];
                --counts[cache.reads[t]];
                grammar += penalty(age, space) - penalty(cache.age_before[t], cache.reads[t] == target.separator);
                age = after(age, space);
                if (space && t + 1 < end) after_space(state, phases[t + 1]);
            }
            while (i + 1 < changes.size() && changes[i + 1] < end) ++i;
        }
        return cost(target, counts, grammar);
    }

    static void consider(Grade& best, int score, int separator) {
        if (score >= 0 && (best.score < 0 || score < best.score)) best = {score, separator};
    }

public:
    Scorer(int n, int k, int bodies, int word, int advance, const int* borders, const int* text,
           const int* move, int fixed_site)
        : cards(n), readers(k), max_word(word), offsets(borders, borders + bodies + 1),
          glyphs(text, text + borders[bodies]), phases(glyphs.size()), ends(glyphs.size()),
          occurrences(n), moved_to(n), moved_from(n) {
        Chart forbidden{};
        for (int p = 0; p < cards; ++p) {
            identity.position[p] = identity.origin[p] = p;
            forbidden[wrap(move[p] + advance)] = p;
            if (move[p] == p) continue;
            for (int phase = 0; phase < cards; ++phase) {
                moved_to[phase].push_back(wrap(p + phase));
                moved_from[phase].push_back(wrap(move[p] + phase));
            }
        }
        for (int s = 0; s < cards; ++s) {
            if (s != fixed_site || forbidden[s] == s) continue;
            Site candidate{s, {}};
            int capacity = 1;
            bool prev = false;
            for (int delta = 2; delta < cards - 1; ++delta) {
                const int p = wrap(s + delta);
                const bool open = p != forbidden[s];
                candidate.candidates.push_back(open ? p : -1);
                prev = open && !prev;
                capacity += prev;
            }
            if (capacity >= readers) sites.push_back(candidate);
        }
        for (int b = 0; b < bodies; ++b) {
            int phase = 0;
            for (int t = offsets[b]; t < offsets[b + 1]; ++t) {
                phases[t] = phase;
                ends[t] = offsets[b + 1];
                occurrences[glyphs[t]].push_back(t);
                phase = wrap(phase + advance);
            }
        }
        changes.reserve(glyphs.size());
        caches.resize(sites.size());
        for (auto& cache : caches) {
            cache.reads.resize(glyphs.size());
            cache.snapshot_at.resize(glyphs.size());
            cache.age_before.resize(glyphs.size());
        }
    }

    Chart inverse(const uint8_t* deck) const {
        Chart positions{};
        for (int p = 0; p < cards; ++p) positions[deck[p]] = p;
        return positions;
    }

    Grade cold(const uint8_t* deck) {
        ++scored;
        const auto positions = inverse(deck);
        Grade best;
        for (const auto& site : sites) consider(best, replay(positions, site, nullptr), site.separator);
        return best;
    }

    Grade base(const uint8_t* deck) {
        ++scored;
        current = inverse(deck);
        current_grade = {};
        for (size_t i = 0; i < sites.size(); ++i)
            consider(current_grade, replay(current, sites[i], &caches[i]), sites[i].separator);
        return current_grade;
    }

    Grade alternative(const uint8_t* deck) {
        ++scored;
        ++incremental;
        const auto positions = inverse(deck);
        changes.clear();
        for (int g = 0; g < cards; ++g) {
            if (positions[g] == current[g]) continue;
            changes.insert(changes.end(), occurrences[g].begin(), occurrences[g].end());
        }
        if (changes.empty()) return current_grade;
        std::sort(changes.begin(), changes.end());
        Grade best;
        for (size_t i = 0; i < sites.size(); ++i)
            consider(best, update(positions, sites[i], caches[i]), sites[i].separator);
        return best;
    }

    void stats(uint64_t* out) const {
        out[0] = scored;
        out[1] = incremental;
        out[2] = suffix_cells;
    }
};
}
