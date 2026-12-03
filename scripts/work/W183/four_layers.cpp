// Independent exact fixed-membership audit. The state is an ordered tuple of
// physical card positions and each next layer is enumerated in sorted order.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <utility>
#include <vector>

struct Event {
    int observed;
    std::vector<int> ranks;
};

struct Limit {};

uint64_t fingerprint(uint64_t code) {
    code += 0x9e3779b97f4a7c15ULL;
    code = (code ^ (code >> 30)) * 0xbf58476d1ce4e5b9ULL;
    code = (code ^ (code >> 27)) * 0x94d049bb133111ebULL;
    return code ^ (code >> 31);
}

class Sorted {
public:
    Sorted(int n, int k, const std::vector<Event>& events, std::clock_t limit)
        : n(n), k(k), events(events), deadline(limit), perm(n) {
        strides[0] = 1;
        for (int j = 1; j < k; ++j) strides[j] = n * strides[j - 1];
        space = n * strides[k - 1];
        for (int rank = 0; rank < n; ++rank) {
            std::vector<int> deck(n);
            std::iota(deck.begin(), deck.end(), 0);
            std::reverse(deck.begin(), deck.begin() + rank + 1);
            std::rotate(deck.begin(), deck.end() - 1, deck.end());
            for (int p = 0; p < n; ++p) {
                for (int j = 0; j < k; ++j) perm[rank][deck[p]][j] = p * strides[j];
            }
        }
        reachable.resize((space + 63) / 64);
    }

    void run() {
        size_t t = 0;
        try {
            for (; t < events.size(); ++t) {
                if (std::clock() >= deadline) throw Limit{};
                const auto& event = events[t];
                std::fill(reachable.begin(), reachable.end(), 0);
                if (t == 0 && !event.ranks.empty()) {
                    // For any one legal action, every distinct post-action tuple that
                    // matches the emission maps bijectively to a legal initial tuple.
                    first(0, 0, event.observed);
                } else {
                    transition(event);
                }
                digest_layer();
                if (layer.empty()) {
                    print('N', t);
                    return;
                }
            }
            print('Y', t);
        } catch (const Limit&) {
            print('C', t);
        }
    }

private:
    int n, k;
    const std::vector<Event>& events;
    std::clock_t deadline;
    std::array<int, 4> strides{}, pos{};
    std::vector<std::array<std::array<int, 4>, 83>> perm;
    size_t space = 0;
    unsigned ticks = 0;
    std::vector<uint32_t> layer;
    std::vector<uint64_t> reachable;
    std::vector<std::pair<size_t, uint64_t>> summaries;

    void check() {
        if ((++ticks & 2047U) == 0 && std::clock() >= deadline) throw Limit{};
    }

    void mark(uint32_t state) {
        reachable[state / 64] |= uint64_t{1} << (state % 64);
    }

    void first(int j, int code, int observed) {
        check();
        if (j == k) {
            mark(code);
            return;
        }
        for (int p = n - 1; p >= 0; --p) {
            if ((p == 1) != (observed == j)) continue;
            if (std::find(pos.begin(), pos.begin() + j, p) != pos.begin() + j) continue;
            pos[j] = p;
            first(j + 1, code + strides[j] * p, observed);
        }
    }

    void transition(const Event& event) {
        std::array<bool, 83> allowed{};
        for (int rank : event.ranks) allowed[rank] = true;
        for (int packed : layer) {
            check();
            for (int j = 0; j < k; ++j) {
                pos[j] = packed % n;
                packed /= n;
            }
            if (event.observed >= 0) {
                int rank = pos[event.observed];
                if (allowed[rank]) successor(rank);
            } else {
                for (int rank : event.ranks) {
                    if (std::find(pos.begin(), pos.begin() + k, rank) == pos.begin() + k) successor(rank);
                }
            }
        }
    }

    void successor(int rank) {
        uint32_t code = 0;
        for (int j = 0; j < k; ++j) code += perm[rank][pos[j]][j];
        mark(code);
    }

    void digest_layer() {
        layer.clear();
        uint64_t digest = 0;
        for (size_t block = 0; block < reachable.size(); ++block) {
            check();
            uint64_t bits = reachable[block];
            while (bits) {
                uint32_t state = 64 * block + __builtin_ctzll(bits);
                layer.push_back(state);
                digest += fingerprint(state);
                bits &= bits - 1;
            }
        }
        summaries.emplace_back(layer.size(), digest);
    }

    void print(char result, size_t t) const {
        std::cout << result << ' ' << t << ' ' << summaries.size();
        for (auto [count, digest] : summaries) std::cout << ' ' << count << ' ' << digest;
        std::cout << '\n';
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
        if (n > 83 || k > 4 || k > n || k < 1 || length < 1) return 2;
        std::vector<Event> events(length);
        for (auto& event : events) {
            int mask, count;
            std::cin >> mask >> event.observed >> count;
            if (mask != (1 << k) - 1) return 3;
            event.ranks.resize(count);
            for (int& rank : event.ranks) std::cin >> rank;
        }
        auto case_limit = std::clock() + std::clock_t{CLOCKS_PER_SEC} * case_ms / 1000;
        Sorted(n, k, events, std::min(batch_limit, case_limit)).run();
    }
    return !std::cin;
}
