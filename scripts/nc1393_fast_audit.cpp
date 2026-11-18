// Check the support sets used by the faster synthetic puzzle decoder.
#include "nc1393_fast.h"

#include <iostream>
#include <numeric>
#include <random>

static int matching_audit() {
    int tested = 0;
    for (int n = 1; n <= 4; ++n) {
        std::vector<int> columns(n);
        for (uint32_t graph = 0; graph < (uint32_t(1) << (n * n)); ++graph) {
            const RowMask full = (RowMask(1) << n) - 1;
            std::array<RowMask, 4> domain{}, expected{};
            for (int r = 0; r < n; ++r) domain[r] = (graph >> (n * r)) & full;
            std::iota(columns.begin(), columns.end(), 0);
            do {
                bool legal = true;
                for (int r = 0; r < n; ++r) legal &= bool(domain[r] & (RowMask(1) << columns[r]));
                if (legal) {
                    for (int r = 0; r < n; ++r) expected[r] |= RowMask(1) << columns[r];
                }
            } while (std::next_permutation(columns.begin(), columns.end()));
            MatchingSupport found(domain.data(), n);
            if (found.solve() != bool(expected[0])) throw std::runtime_error("Matching existence");
            for (int r = 0; expected[0] && r < n; ++r) {
                if (found.supported(r, domain[r]) != expected[r]) throw std::runtime_error("Matching support");
            }
            ++tested;
        }
    }
    return tested;
}

static int row_audit() {
    constexpr int n = 29;
    constexpr RowMask full = (RowMask(1) << n) - 1;
    constexpr int cases = 1024;
    std::mt19937 rng(1393);
    std::vector<int> identity(n), cells(n);
    std::iota(identity.begin(), identity.end(), 0);
    std::vector<std::vector<int>> rows{identity};
    for (int i = 0; i < 300; ++i) {
        auto row = identity;
        cells = identity;
        std::shuffle(cells.begin(), cells.end(), rng);
        std::swap(row[cells[0]], row[cells[1]]);
        if (i % 2) std::swap(row[cells[2]], row[cells[3]]);
        else std::swap(row[cells[1]], row[cells[2]]);
        rows.push_back(std::move(row));
    }
    const auto sparse = sparse_catalogue({rows}, n);
    std::array<RowMask, n> baseline{};
    for (int r = 0; r < n; ++r) baseline[r] = RowMask(1) << ((r + 1) % n);
    for (int test = 0; test < cases; ++test) {
        std::array<RowMask, n> domains{}, expected{}, actual{};
        const auto& planted = rows[test % rows.size()];
        for (int r = 0; r < n; ++r) {
            domains[r] = rng() & full;
            if (test % 3 == 1) domains[r] |= RowMask(1) << ((planted[r] + 1) % n);
            if (test % 3 == 2) domains[r] |= baseline[r];
        }
        bool found = false;
        for (const auto& row : rows) {
            bool legal = true;
            for (int r = 0; r < n; ++r) legal &= bool(domains[r] & (RowMask(1) << ((row[r] + 1) % n)));
            if (!legal) continue;
            found = true;
            for (int r = 0; r < n; ++r) expected[r] |= RowMask(1) << ((row[r] + 1) % n);
        }
        if (found != legal_row_union(sparse[0], domains.data(), baseline.data(), n, full, actual.data())
            || actual != expected) throw std::runtime_error("Sparse row support");
    }
    return cases;
}

int main() {
    const int graphs = matching_audit();
    const int rows = row_audit();
    std::cout << "{\"matching_graphs\":" << graphs << ",\"row_domain_cases\":" << rows << "}\n";
}
