// Independent census through capped exact minima of injective shifted unions.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <vector>

namespace {
using Sites = std::uint64_t;

int cardinality(Sites sites) {
    return __builtin_popcountll(sites);
}

class Census {
public:
    Census(int period, int n, int ceiling, const std::uint8_t* presence)
        : period(period), n(n), ceiling(ceiling), supports(n), rank(n),
          pairs(n * n, 0), triples(n * n * n, 0) {
        std::vector<int> order(n);
        for (int label = 0; label < n; ++label) {
            order[label] = label;
            supports[label].resize(period);
            for (int residue = 0; residue < period; ++residue) {
                if (!presence[label * period + residue]) {
                    continue;
                }
                for (int origin = 0; origin < period; ++origin) {
                    supports[label][origin] |= Sites{1} << ((residue + origin) % period);
                }
            }
        }
        std::sort(order.begin(), order.end(), [&](int a, int b) {
            const int size_a = cardinality(supports[a][0]);
            const int size_b = cardinality(supports[b][0]);
            return size_a != size_b ? size_a > size_b : a > b;
        });
        for (int i = 0; i < n; ++i) {
            rank[order[i]] = i;
        }
    }

    template <std::size_t K>
    int minimum(std::array<int, K> labels, int lower) const {
        if (lower > ceiling) {
            return ceiling + 1;
        }
        std::sort(labels.begin(), labels.end(), [&](int a, int b) { return rank[a] < rank[b]; });
        int best = ceiling + 1;
        branch<K>(labels, 1, supports[labels[0]][0], Sites{1}, lower, best);
        return best;
    }

    template <std::size_t K>
    void branch(const std::array<int, K>& labels, std::size_t depth, Sites sites,
                Sites origins, int lower, int& best) const {
        if (depth == K) {
            best = cardinality(sites);
            return;
        }
        const auto& supports_at_depth = supports[labels[depth]];
        for (int origin = 1; origin < period && best > lower; ++origin) {
            const Sites chosen = Sites{1} << origin;
            if (chosen & origins) {
                continue;
            }
            const Sites next = sites | supports_at_depth[origin];
            if (cardinality(next) < best) {
                branch<K>(labels, depth + 1, next, origins | chosen, lower, best);
            }
        }
    }

    int triple_slot(int a, int b, int c) const {
        return (a * n + b) * n + c;
    }

    bool run(int floor, std::uint64_t* counts, double seconds) {
        const std::clock_t start = std::clock();
        auto expired = [&]() { return (std::clock() - start) / double(CLOCKS_PER_SEC) > seconds; };
        for (int a = 0; a < n; ++a) {
            for (int b = a + 1; b < n; ++b) {
                pairs[a * n + b] = minimum(std::array{a, b}, std::max(
                    cardinality(supports[a][0]), cardinality(supports[b][0])));
            }
        }
        for (int a = 0; a < n; ++a) {
            for (int b = a + 1; b < n; ++b) {
                for (int c = b + 1; c < n; ++c) {
                    const int lower = std::max({pairs[a * n + b], pairs[a * n + c], pairs[b * n + c]});
                    triples[triple_slot(a, b, c)] = minimum(std::array{a, b, c}, lower);
                }
            }
            if (expired()) {
                return false;
            }
        }
        int examined = 0;
        for (int a = 0; a < n; ++a) {
            for (int b = a + 1; b < n; ++b) {
                for (int c = b + 1; c < n; ++c) {
                    for (int d = c + 1; d < n; ++d) {
                        const int lower = std::max({
                            triples[triple_slot(a, b, c)], triples[triple_slot(a, b, d)],
                            triples[triple_slot(a, c, d)], triples[triple_slot(b, c, d)]
                        });
                        const int best = minimum(std::array{a, b, c, d}, lower);
                        for (int budget = floor; budget <= ceiling; ++budget) {
                            const int category = lower > budget ? 0 : (best > budget ? 1 : 2);
                            ++counts[3 * (budget - floor) + category];
                        }
                        if (++examined % 1024 == 0 && expired()) {
                            return false;
                        }
                    }
                }
            }
        }
        return !expired();
    }

private:
    const int period;
    const int n;
    const int ceiling;
    std::vector<std::vector<Sites>> supports;
    std::vector<int> rank;
    std::vector<std::uint8_t> pairs;
    std::vector<std::uint8_t> triples;
};
}  // namespace

extern "C" int run_census(int period, int n, int floor, int ceiling, const std::uint8_t* presence,
                          std::uint64_t* counts, double seconds) {
    Census verifier(period, n, ceiling, presence);
    return verifier.run(floor, counts, seconds);
}
