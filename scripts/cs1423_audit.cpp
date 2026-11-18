// Check alternating-graph support where card and vertex indices cross 32 and 64.
#include "cs1423_fast.h"
#include <iostream>
#include <numeric>
#include <random>

int main() {
    constexpr int n = CardCapacity;
    constexpr int tests = 2048;
    constexpr RowMask full = (RowMask(1) << n) - 1;
    std::mt19937_64 rng(1423);
    std::array<int, n> cards;
    std::iota(cards.begin(), cards.end(), 0);
    for (int test = 0; test < tests; ++test) {
        std::shuffle(cards.begin(), cards.end(), rng);
        const std::array<int, 4> rows{cards[0], cards[1], cards[2], cards[3]};
        const std::array<int, 4> cols{cards[41], cards[33], cards[24], cards[8]};
        std::array<int, n - 4> other_rows, other_cols;
        std::size_t ri = 0, ci = 0;
        for (int i = 0; i < n; ++i) {
            if (std::find(rows.begin(), rows.end(), i) == rows.end()) other_rows[ri++] = i;
            if (std::find(cols.begin(), cols.end(), i) == cols.end()) other_cols[ci++] = i;
        }
        std::array<RowMask, n> domains{}, expected{};
        for (std::size_t i = 0; i < other_rows.size(); ++i) {
            domains[other_rows[i]] = expected[other_rows[i]] = RowMask(1) << other_cols[i];
        }
        for (int row : rows) {
            for (int col : cols) {
                if (rng() & 1) domains[row] |= RowMask(1) << col;
            }
        }
        auto order = cols;
        std::sort(order.begin(), order.end());
        bool feasible = false;
        do {
            bool legal = true;
            for (std::size_t i = 0; i < rows.size(); ++i) {
                legal &= bool(domains[rows[i]] & (RowMask(1) << order[i]));
            }
            if (legal) {
                feasible = true;
                for (std::size_t i = 0; i < rows.size(); ++i) {
                    expected[rows[i]] |= RowMask(1) << order[i];
                }
            }
        } while (std::next_permutation(order.begin(), order.end()));
        MatchingSupport found(domains.data(), n);
        if (found.solve() != feasible) throw std::runtime_error("Matching existence mismatch");
        for (int i = 0; feasible && i < n; ++i) {
            if (found.supported(i, domains[i]) != expected[i]) {
                throw std::runtime_error("Matching support mismatch");
            }
        }
    }

    std::vector<int> identity(cards.size());
    std::iota(identity.begin(), identity.end(), 0);
    std::vector<std::vector<int>> rows{identity};
    for (int i = 0; i < 256; ++i) {
        std::shuffle(cards.begin(), cards.end(), rng);
        auto row = identity;
        std::swap(row[cards[0]], row[cards[1]]);
        if (i % 2) std::swap(row[cards[2]], row[cards[3]]);
        else std::swap(row[cards[1]], row[cards[2]]);
        rows.push_back(std::move(row));
    }
    const auto sparse = sparse_catalogue({rows}, n);
    std::array<RowMask, n> baseline{};
    for (int i = 0; i < n; ++i) baseline[i] = RowMask(1) << ((i+1) % n);
    for (int test = 0; test < tests; ++test) {
        std::array<RowMask, n> domains{}, expected{}, actual{};
        const auto& planted = rows[test % rows.size()];
        for (int i = 0; i < n; ++i) {
            domains[i] = rng() & full;
            if (test % 3 == 1) domains[i] |= RowMask(1) << ((planted[i]+1) % n);
            if (test % 3 == 2) domains[i] |= baseline[i];
        }
        bool feasible = false;
        for (const auto& row : rows) {
            bool legal = true;
            for (int i = 0; i < n; ++i) {
                legal &= bool(domains[i] & (RowMask(1) << ((row[i]+1) % n)));
            }
            if (!legal) continue;
            feasible = true;
            for (int i = 0; i < n; ++i) expected[i] |= RowMask(1) << ((row[i]+1) % n);
        }
        if (feasible != legal_row_union(sparse[0], domains.data(), baseline.data(), n, full,
                                        actual.data()) || actual != expected) {
            throw std::runtime_error("Sparse move support mismatch");
        }
    }
    std::cout << "{\"matching_graphs\":" << tests << ",\"move_domain_cases\":" << tests << "}\n";
}
