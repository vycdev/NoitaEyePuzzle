// Exhaustively replay pair minima and every selected triangle from raw events.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <map>
#include <set>
#include <utility>
#include <vector>

namespace {
using Pair = std::pair<int, int>;

int residue(int value, int field) {
    return (value % field + field) % field;
}

void check(int field, int n, int profile_size, int triangles) {
    std::vector<bool> allowed(field);
    for (int i = 0; i < profile_size; ++i) {
        int rank;
        std::cin >> rank;
        allowed.at(rank) = true;
    }
    int self_bad = 0;
    std::map<Pair, std::vector<int>> cost;
    for (int i = 0; i < n; ++i) {
        int prior, current, clock;
        std::cin >> prior >> current >> clock;
        if (prior == current) {
            self_bad += !allowed[residue(-clock, field)];
            continue;
        }
        const auto key = std::minmax(prior, current);
        const int sign = prior < current ? 1 : -1;
        auto& by_diff = cost.try_emplace(key, field).first->second;
        for (int d = 1; d < field; ++d) {
            by_diff[d] += !allowed[residue(sign * d - clock, field)];
        }
    }
    std::map<Pair, int> minima;
    int pair_bound = self_bad;
    for (const auto& [key, values] : cost) {
        const int best = *std::min_element(values.begin() + 1, values.end());
        minima[key] = best;
        pair_bound += best;
    }
    std::set<Pair> taken;
    int gain = 0;
    for (int i = 0; i < triangles; ++i) {
        int a, b, c;
        std::cin >> a >> b >> c;
        assert(a < b && b < c);
        for (const Pair& pair : {Pair{a, b}, Pair{b, c}, Pair{a, c}}) {
            assert(taken.insert(pair).second);
        }
        const auto& ab = cost.at({a, b});
        const auto& bc = cost.at({b, c});
        const auto& ac = cost.at({a, c});
        const int baseline = minima.at({a, b}) + minima.at({b, c}) + minima.at({a, c});
        int best = n + 1;
        for (int x = 1; x < field; ++x) {
            for (int y = 1; y < field; ++y) {
                const int z = (x + y) % field;
                if (z) {
                    best = std::min(best, ab[x] + bc[y] + ac[z]);
                }
            }
        }
        assert(best > baseline);
        gain += best - baseline;
    }
    std::cout << self_bad << ' ' << pair_bound << ' ' << gain << ' ' << cost.size() << '\n';
}
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int field, n, size, triangles;
    while (std::cin >> field >> n >> size >> triangles) {
        check(field, n, size, triangles);
    }
}
