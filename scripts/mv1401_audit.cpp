// Exhaustive permutation check of the graph formula and matching support.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <type_traits>
#include <vector>
#include "mv1401_moves.h"
#include "mv1401_matching.h"

using Mask = uint32_t;
constexpr int n = 7;
constexpr Mask full = (1 << n) - 1;
using Domains = std::array<Mask, n>;
using Permutation = std::array<int, n>;

bool legal(const Permutation& row) {
    int changed = 0;
    bool involution = true;
    for (int u = 0; u < n; ++u) {
        changed += row[u] != u;
        involution &= row[row[u]] == u;
    }
    return changed == 0 || changed == 3 || (changed == 4 && involution);
}

std::pair<unsigned, Domains> oracle(const Domains& domain, bool move) {
    Permutation row;
    std::iota(row.begin(), row.end(), 0);
    Domains support{};
    unsigned count = 0;
    do {
        if (move && !legal(row)) continue;
        bool accepts = true;
        for (int u = 0; u < n; ++u) {
            const int target = move ? (row[u]+1)%n : row[u];
            accepts &= bool(domain[u] & (Mask(1)<<target));
        }
        if (!accepts) continue;
        ++count;
        for (int u = 0; u < n; ++u) {
            const int target = move ? (row[u]+1)%n : row[u];
            support[u] |= Mask(1) << target;
        }
    } while (std::next_permutation(row.begin(), row.end()));
    return {count, support};
}

int main() {
    MoveDomains<Mask> moves;
    moves.build(n, 2);
    std::array<uint8_t, n> cache;
    cache.fill(255);
    std::mt19937 random(1401007);
    Domains saved;
    saved.fill(full);
    constexpr int trials = 2100;
    for (int sample = 0; sample < trials; ++sample) {
        Domains domain;
        const int forced = sample % (n+1);
        const int density = 1 + (sample/8) % 10;
        for (int u = 0; u < n; ++u) {
            domain[u] = 0;
            for (int v = 0; v < n; ++v) if (random()%10 < unsigned(density)) domain[u] |= Mask(1)<<v;
            const Mask self = Mask(1)<<((u+1)%n);
            if (u < forced) domain[u] &= ~self;
            else domain[u] |= self;
        }
        if (sample % 3 == 0) std::swap(saved, domain);
        auto [count, support] = oracle(domain, true);
        for (bool counted : {false, true}) {
            moves.sync(1, domain.data(), counted);
            for (int u = 0; u < n; ++u)
                if (moves.support(1,u) != support[u]) throw std::runtime_error("move support disagrees");
            if (counted && moves.count(1) != count) throw std::runtime_error("move count disagrees");
        }
        auto [matches, matching_support] = oracle(domain, false);
        Domains inverse{};
        for (int u = 0; u < n; ++u) for (int v = 0; v < n; ++v)
            if (domain[u] & (Mask(1)<<v)) inverse[v] |= Mask(1)<<u;
        Matching<Mask> exact(domain.data(), inverse.data(), n, full);
        if (exact.solve(cache.data()) != bool(matches)) throw std::runtime_error("matching existence disagrees");
        if (matches) for (int u = 0; u < n; ++u)
            if ((domain[u] & exact.component[u]) != matching_support[u])
                throw std::runtime_error("matching support disagrees");
    }
    std::cout << "{\"cases\":" << trials << ",\"permutations_per_oracle\":5040,\"status\":\"PASS\"}\n";
}
