// Forced replay and an exact separated-reader score for the Separator puzzle.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <random>
#include <time.h>
#include <vector>

namespace {
constexpr int MaxCards = 83;
using Chart = std::array<uint8_t, MaxCards>;
using Counts = std::array<int, MaxCards>;

double seconds(clockid_t clock) {
    timespec stamp{};
    clock_gettime(clock, &stamp);
    return stamp.tv_sec + 1e-9 * stamp.tv_nsec;
}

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

    // Removing the separator, its two neighbors and the forbidden site leaves paths.
    // Independent sets of path vertices are matchings of an edge path. Their optimum
    // weight by size is discretely concave: exchange one alternating path between
    // matchings of sizes k-1 and k+1 to produce two matchings of size k.
    int best_weight(const std::vector<int>& sites, const Counts& counts) const {
        const int target = readers - 1;
        if (target == 0) return 0;
        const int scale = cards + 1;
        auto penalized = [&](int price, int tie) {
            int prev = 0, prev2 = 0;
            for (int p : sites) {
                const int best = p == -1 ? prev
                    : std::max(prev, prev2 + (counts[p] - price) * scale + tie);
                prev2 = prev;
                prev = best;
            }
            const int size = tie == 1 ? prev % scale : (scale - prev % scale) % scale;
            return std::pair{(prev - tie * size) / scale, size};
        };
        const auto [initial, maximum] = penalized(0, 1);
        if (maximum == target) return initial;
        if (maximum < target) {
            // A negative price can favor extra readers even with no added reads.
            int low = -*std::max_element(counts.begin(), counts.begin() + cards) - 1;
            int high = 0;
            while (high - low > 1) {
                const int price = low + (high - low) / 2;
                if (penalized(price, 1).second >= target) low = price;
                else high = price;
            }
            return penalized(low, 1).first + low * target;
        }
        if (penalized(0, -1).second <= target) return initial;
        int low = 0, high = *std::max_element(counts.begin(), counts.begin() + cards) + 1;
        // Largest price whose maximum optimum size is >= target. Integer
        // concavity ensures the optimum size interval there contains target.
        while (high - low > 1) {
            const int price = low + (high - low) / 2;
            if (penalized(price, 1).second >= target) low = price;
            else high = price;
        }
        return penalized(low, 1).first + low * target;
    }

    int cost(const Site& site, const Counts& counts, int grammar) const {
        return int(glyphs.size()) - counts[site.separator] - best_weight(site.candidates, counts) + grammar;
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
        if (best.score < 0 || score < best.score) best = {score, separator};
    }

public:
    Scorer(int n, int k, int bodies, int word, int advance, const int* borders, const int* text,
           const int* move)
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
            if (forbidden[s] == s) continue;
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

extern "C" {
void* da_create(int n, int k, int bodies, int word, int advance, const int* borders,
                const int* text, const int* move) {
    return new Scorer(n, k, bodies, word, advance, borders, text, move);
}

void da_destroy(void* handle) { delete static_cast<Scorer*>(handle); }

int da_score(void* handle, const uint8_t* deck, int mode, int* separator) {
    auto& s = *static_cast<Scorer*>(handle);
    const Grade result = mode == 0 ? s.cold(deck) : mode == 1 ? s.base(deck) : s.alternative(deck);
    *separator = result.separator;
    return result.score;
}

void da_stats(void* handle, uint64_t* out) { static_cast<Scorer*>(handle)->stats(out); }

// The annealer accepts only scored candidates and never uses truth or language tables.
int da_search(void* handle, int n, uint64_t seed, double budget, double deadline,
              uint8_t* deck, int* separator, uint64_t* counters, double* cpu_used) {
    auto& scorer = *static_cast<Scorer*>(handle);
    std::mt19937_64 rng(seed);
    std::uniform_int_distribution<int> slot(0, n - 1), kind(0, 99), segment(3, 9);
    std::uniform_real_distribution<double> probability(0.0, 1.0);
    Chart current{}, candidate{};
    Grade best;
    uint64_t proposals = 0, accepted = 0, starts = 0;
    const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
    double elapsed = 0;
    for (; elapsed < budget && seconds(CLOCK_UPTIME_RAW) < deadline;) {
        ++starts;
        std::iota(current.begin(), current.begin() + n, 0);
        std::shuffle(current.begin(), current.begin() + n, rng);
        Grade grade = scorer.base(current.data());
        if (best.score < 0 || grade.score < best.score) {
            best = grade;
            std::copy_n(current.begin(), n, deck);
        }
        const double epoch_end = std::min(budget, elapsed + 30.0);
        const double epoch_start = elapsed;
        while (best.score > 0 && elapsed < epoch_end && seconds(CLOCK_UPTIME_RAW) < deadline) {
            const double fraction = (elapsed - epoch_start) / (epoch_end - epoch_start);
            const double temperature = 8.0 * std::pow(0.15 / 8.0, fraction);
            candidate = current;
            const int operation = kind(rng);
            if (operation < 90) {
                const int a = slot(rng);
                int b = slot(rng);
                while (b == a) b = slot(rng);
                std::swap(candidate[a], candidate[b]);
                if (operation >= 70) {
                    int c = slot(rng);
                    while (c == a || c == b) c = slot(rng);
                    std::swap(candidate[b], candidate[c]);
                }
            } else {
                const int length = segment(rng);
                const int a = std::uniform_int_distribution<int>(0, n - length)(rng);
                std::reverse(candidate.begin() + a, candidate.begin() + a + length);
            }
            ++proposals;
            const Grade alternate = scorer.alternative(candidate.data());
            if (alternate.score < best.score) {
                best = alternate;
                std::copy_n(candidate.begin(), n, deck);
            }
            const int delta = alternate.score - grade.score;
            if (delta <= 0 || probability(rng) < std::exp(-delta / temperature)) {
                ++accepted;
                current = candidate;
                grade = scorer.base(current.data());
                if (grade.score != alternate.score || grade.separator != alternate.separator) return -2;
            }
            elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
        }
        if (best.score == 0 || best.score < 0) break;
        elapsed = seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
    }
    *cpu_used = seconds(CLOCK_PROCESS_CPUTIME_ID) - start;
    *separator = best.separator;
    counters[0] = proposals;
    counters[1] = accepted;
    counters[2] = starts;
    return best.score;
}
}
