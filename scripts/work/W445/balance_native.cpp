// Exhaust the balanced-role signature menu at as many as 83 labels.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <unordered_map>
#include <vector>

constexpr int label_count = 83;
constexpr int opening = 24;
constexpr int train = 6;
constexpr std::uint64_t comparison_cap = 100000000;
using Triple = std::array<int, 3>;
using Matrix = std::array<std::array<int, label_count>, label_count>;

struct MappedTriple {
    Triple rank;
    std::uint64_t low;
    std::uint64_t high;
};

MappedTriple make_triple(Triple indices) {
    MappedTriple entry{indices, 0, 0};
    for (int i : indices) {
        if (i < 64) entry.low |= std::uint64_t{1} << i;
        else entry.high |= std::uint64_t{1} << (i - 64);
    }
    return entry;
}

bool disjoint(const MappedTriple& a, const MappedTriple& b) {
    return !(a.low & b.low) && !(a.high & b.high);
}

void evaluate_case() {
    Matrix directed{};
    std::array<std::uint64_t, label_count> signatures{};
    std::array<bool, label_count> present{};
    std::vector<int> first;
    for (int i = 0; i < train; ++i) {
        int length;
        std::cin >> length;
        assert(0 <= length && length < 512);
        std::vector<int> tape(length);
        for (auto& label : tape) {
            std::cin >> label;
            assert(0 <= label && label < label_count);
        }
        for (int p = opening; p < length; ++p) {
            const int a = tape[p];
            if (!present[a]) {
                present[a] = true;
                first.push_back(a);
            }
            signatures[a] += std::uint64_t{1} << (9 * i);
            for (int j = p + 2; j < length && j <= p + 4; ++j) {
                ++directed[a][tape[j]];
            }
        }
    }

    std::unordered_map<std::uint64_t, std::vector<MappedTriple>> groups;
    const int size = static_cast<int>(first.size());
    for (int a = 0; a < size; ++a) {
        for (int b = a + 1; b < size; ++b) {
            for (int c = b + 1; c < size; ++c) {
                const auto signature = signatures[first[a]] + signatures[first[b]] + signatures[first[c]];
                groups[signature].push_back(make_triple({a, b, c}));
            }
        }
    }

    std::uint64_t comparisons = 0;
    for (const auto& entry : groups) {
        const auto bound = static_cast<std::uint64_t>(entry.second.size());
        comparisons += bound * (bound - 1) / 2;
    }
    if (comparisons > comparison_cap) {
        std::cout << "-1 " << comparisons << '\n';
        return;
    }
    Matrix skew{};
    for (int a = 0; a < size; ++a) {
        for (int b = 0; b < size; ++b) {
            skew[a][b] = directed[first[a]][first[b]] - directed[first[b]][first[a]];
        }
    }
    using RolePair = std::array<Triple, 2>;
    RolePair best_roles{Triple{-1, -1, -1}, Triple{-1, -1, -1}};
    int best = -1;
    std::uint64_t legal = 0;
    for (const auto& entry : groups) {
        const auto& group = entry.second;
        for (std::size_t p = 0; p < group.size(); ++p) {
            const auto& a = group[p].rank;
            std::array<int, label_count> subtotal{};
            for (int label = 0; label < size; ++label) {
                subtotal[label] = skew[a[0]][label] + skew[a[1]][label] + skew[a[2]][label];
            }
            for (std::size_t q = p + 1; q < group.size(); ++q) {
                if (!disjoint(group[p], group[q])) continue;
                legal += 2;
                const auto& b = group[q].rank;
                const int delta = subtotal[b[0]] + subtotal[b[1]] + subtotal[b[2]];
                const RolePair ordered = delta >= 0 ? RolePair{a, b} : RolePair{b, a};
                const int objective = delta >= 0 ? delta : -delta;
                if (objective > best || (objective == best && ordered < best_roles)) {
                    best = objective;
                    best_roles = ordered;
                }
            }
        }
    }
    std::cout << legal << ' ' << comparisons << ' ' << std::max(best, 0);
    for (const auto& role : best_roles) {
        for (const int rank : role) std::cout << ' ' << (rank < 0 ? -1 : first[rank]);
    }
    std::cout << '\n';
}

int main() {
    std::ios::sync_with_stdio(false);
    int cases;
    std::cin >> cases;
    for (int i = 0; i < cases; ++i) evaluate_case();
}
