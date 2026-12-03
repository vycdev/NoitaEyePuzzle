// Exact rank-word search for fixed membership. Future labels can bind only to
// tokens that have never emitted. Token positions suffice until a name is used.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <unordered_set>
#include <vector>

#ifndef W183_ACTION_MAX_LABELS
#define W183_ACTION_MAX_LABELS 4
#endif

constexpr int max_labels = W183_ACTION_MAX_LABELS;

struct Event {
    int observed;
    std::vector<int> ranks;
};

struct State {
    std::array<int, max_labels> names;
    std::array<uint64_t, 2> used_by_wildcards;

    bool operator==(const State& other) const {
        return names == other.names && used_by_wildcards == other.used_by_wildcards;
    }
};

struct StateHash {
    size_t operator()(const State& state) const {
        uint64_t z = 0;
        for (int p : state.names) z = z * 84 + p;
        z ^= state.used_by_wildcards[0] * 0x9e3779b97f4a7c15ULL;
        z ^= state.used_by_wildcards[1] * 0xd6e8feb86659fd93ULL;
        z ^= z >> 32;
        z *= 0xbf58476d1ce4e5b9ULL;
        return z ^ (z >> 29);
    }
};

struct Timeout {};

class Search {
public:
    Search(int n, int k, const std::vector<Event>& events, std::clock_t limit)
        : n(n), k(k), events(events), limit(limit), suffix(events.size() + 1),
          failed(events.size()), answer(events.size()), permutation(n) {
        for (int rank = 0; rank < n; ++rank) {
            for (int p = 0; p < n; ++p) {
                int reversed = (p <= rank) ? rank - p : p;
                permutation[rank][p] = (reversed + 1) % n;
            }
        }
        for (auto& row : suffix.back()) row.fill(true);
        for (int t = static_cast<int>(events.size()) - 1; t >= 0; --t) {
            const auto& event = events[t];
            for (int label = 0; label < k; ++label) {
                for (int p = 0; p < n; ++p) {
                    suffix[t][label][p] = std::any_of(event.ranks.begin(), event.ranks.end(), [&](int rank) {
                        return (rank == p) == (event.observed == label) && suffix[t + 1][label][permutation[rank][p]];
                    });
                }
            }
        }
    }

    void run() {
        char outcome = 'C';
        try {
            if (std::clock() >= limit) throw Timeout{};
            State blank{};
            blank.names.fill(n);
            outcome = find(0, blank, k) ? 'Y' : 'N';
        } catch (const Timeout&) {
        }
        std::cout << outcome << ' ' << visited << ' ' << furthest << ' ' << stored;
        if (outcome == 'Y') {
            for (int rank : answer) std::cout << ' ' << rank;
        }
        std::cout << '\n';
    }

private:
    int n, k;
    const std::vector<Event>& events;
    std::clock_t limit;
    std::vector<std::array<std::array<bool, 83>, max_labels>> suffix;
    std::vector<std::unordered_set<State, StateHash>> failed;
    std::vector<int> answer;
    std::vector<std::array<int, 83>> permutation;
    uint64_t visited = 0;
    size_t furthest = 0, stored = 0;

    static bool has(const std::array<uint64_t, 2>& mask, int p) {
        return (mask[p / 64] >> (p % 64)) & 1;
    }

    static void set(std::array<uint64_t, 2>& mask, int p) {
        mask[p / 64] |= uint64_t{1} << (p % 64);
    }

    bool find(size_t t, const State& state, int unbound) {
        if ((++visited & 1023) == 0 && std::clock() >= limit) throw Timeout{};
        furthest = std::max(t, furthest);
        if (t == events.size()) return true;
        for (int j = 0; j < k; ++j) {
            if (state.names[j] != n && !suffix[t][j][state.names[j]]) return false;
        }
        if (failed[t].find(state) != failed[t].end()) return false;
        const auto& event = events[t];
        int observed = event.observed;
        int bound = observed >= 0 ? state.names[observed] : n;
        for (int rank : event.ranks) {
            if (bound != n) {
                if (rank != bound) continue;
            } else {
                if (std::find(state.names.begin(), state.names.end(), rank) != state.names.end()) continue;
                if (observed >= 0 && (has(state.used_by_wildcards, rank) || !suffix[t][observed][rank])) continue;
            }
            State next{state.names, {0, 0}};
            int remaining = unbound;
            if (observed >= 0 && bound == n) {
                next.names[observed] = rank;
                --remaining;
            }
            for (int& p : next.names) {
                if (p != n) p = permutation[rank][p];
            }
            if (remaining) {
                auto tainted = state.used_by_wildcards;
                if (observed < 0) set(tainted, rank);
                int taint_size = __builtin_popcountll(tainted[0]) + __builtin_popcountll(tainted[1]);
                // Bound names and previously emitted anonymous cards are disjoint.
                if (n - taint_size < k) continue;
                for (int word = 0; word < 2; ++word) {
                    while (tainted[word]) {
                        int place = 64 * word + __builtin_ctzll(tainted[word]);
                        set(next.used_by_wildcards, permutation[rank][place]);
                        tainted[word] &= tainted[word] - 1;
                    }
                }
            }
            if (find(t + 1, next, remaining)) {
                answer[t] = rank;
                return true;
            }
        }
        failed[t].insert(state);
        if (++stored > 8'000'000) throw Timeout{};
        return false;
    }
};

int main() {
    std::ios::sync_with_stdio(false);
    int jobs, batch_ms, case_ms;
    if (!(std::cin >> jobs >> batch_ms >> case_ms)) return 1;
    auto batch_limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * batch_ms / 1000;
    while (jobs--) {
        int n, k, length;
        std::cin >> n >> k >> length;
        if (n > 83 || k > max_labels || k > n || k < 1 || length < 1) return 2;
        std::vector<Event> events(length);
        for (auto& event : events) {
            int mask, count;
            std::cin >> mask >> event.observed >> count;
            if (mask != (1 << k) - 1) return 3;
            event.ranks.resize(count);
            for (int& q : event.ranks) std::cin >> q;
        }
        auto limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * case_ms / 1000;
        Search(n, k, events, std::min(limit, batch_limit)).run();
    }
    return !std::cin;
}
