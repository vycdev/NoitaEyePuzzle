// Exact support checks for the frozen L1249 card-row catalogue.
#pragma once

#include <algorithm>
#include <array>
#include <cstddef>
#include <cstdint>
#include <stdexcept>
#include <vector>

using RowMask = uint64_t;
static constexpr int CardCapacity = 43;

struct SparseRow {
    RowMask moved = 0;
    std::array<uint8_t, 4> cells{};
    std::array<RowMask, 4> targets{};
    int changes = 0;
};

static auto sparse_catalogue(const std::vector<std::vector<std::vector<int>>>& catalogue, int n) {
    std::vector<std::vector<SparseRow>> sparse(catalogue.size());
    for (std::size_t x = 0; x < catalogue.size(); ++x) {
        sparse[x].reserve(catalogue[x].size());
        for (const auto& row : catalogue[x]) {
            SparseRow move;
            for (int r = 0; r < n; ++r) {
                if (row[r] == r) continue;
                if (move.changes == 4) throw std::runtime_error("L1249 row exceeds four changed cells");
                move.moved |= RowMask(1) << r;
                move.cells[move.changes] = r;
                move.targets[move.changes++] = RowMask(1) << ((row[r] + 1) % n);
            }
            sparse[x].push_back(move);
        }
    }
    return sparse;
}

// A row can survive only if it moves every cell whose baseline is excluded.
// The union for each cell is its supported moved targets plus its baseline
// exactly when some surviving row leaves that cell unchanged.
static bool legal_row_union(const std::vector<SparseRow>& rows, const RowMask* domains,
                            const RowMask* baseline, int n, RowMask full, RowMask* unions) {
    RowMask required = 0;
    for (int r = 0; r < n; ++r) {
        if (!(domains[r] & baseline[r])) required |= RowMask(1) << r;
    }
    RowMask always_moved = full;
    bool any = false;
    for (const auto& row : rows) {
        if (required & ~row.moved) continue;
        int k = 0;
        for (; k < row.changes; ++k) {
            if (!(domains[row.cells[k]] & row.targets[k])) break;
        }
        if (k != row.changes) continue;
        any = true;
        always_moved &= row.moved;
        for (k = 0; k < row.changes; ++k) unions[row.cells[k]] |= row.targets[k];
    }
    if (!any) return false;
    for (int r = 0; r < n; ++r) {
        if (!(always_moved & (RowMask(1) << r))) unions[r] |= baseline[r];
    }
    return true;
}

// Keep the frozen MRV row scan and supported-edge reduction order.
// The support of an edge is independent of which perfect matching is found.
struct MatchingSupport {
    const RowMask* domains;
    int n;
    std::array<int, CardCapacity> matched_row, matched_col;
    std::array<int, 2 * CardCapacity> index{}, low{}, stack{}, component{};
    std::array<bool, 2 * CardCapacity> on_stack{};
    int next_index = 1, components = 0, size = 0;

    MatchingSupport(const RowMask* domains, int n) : domains(domains), n(n) {
        matched_col.fill(-1);
    }

    bool augment(int r, RowMask& seen) {
        RowMask options;
        while ((options = domains[r] & ~seen)) {
            const int c = __builtin_ctzll(options);
            seen |= RowMask(1) << c;
            if (matched_col[c] < 0 || augment(matched_col[c], seen)) {
                matched_col[c] = r;
                matched_row[r] = c;
                return true;
            }
        }
        return false;
    }

    void visit(int v) {
        index[v] = low[v] = next_index++;
        stack[size++] = v;
        on_stack[v] = true;
        // Keep the alternating graph partitioned: move-domain masks address
        // one side, while Tarjan's index still addresses all 2*n vertices.
        const int offset = v < n ? n : 0;
        RowMask neighbors = v < n
            ? domains[v] & ~(RowMask(1) << matched_row[v])
            : RowMask(1) << matched_col[v - n];
        for (; neighbors; neighbors &= neighbors - 1) {
            const int w = offset + __builtin_ctzll(neighbors);
            if (!index[w]) {
                visit(w);
                low[v] = std::min(low[v], low[w]);
            } else if (on_stack[w]) {
                low[v] = std::min(low[v], index[w]);
            }
        }
        if (low[v] == index[v]) {
            int w;
            do {
                w = stack[--size];
                on_stack[w] = false;
                component[w] = components;
            } while (w != v);
            ++components;
        }
    }

    bool solve() {
        // Counting-sort row sizes, stable by ascending row index.
        std::array<RowMask, CardCapacity + 1> by_size{};
        for (int r = 0; r < n; ++r) by_size[__builtin_popcountll(domains[r])] |= RowMask(1) << r;
        for (RowMask rows : by_size) {
            for (; rows; rows &= rows - 1) {
                RowMask seen = 0;
                if (!augment(__builtin_ctzll(rows), seen)) return false;
            }
        }
        for (int v = 0; v < 2 * n; ++v) {
            if (!index[v]) visit(v);
        }
        return true;
    }

    RowMask supported(int r, RowMask current) const {
        RowMask keep = RowMask(1) << matched_row[r];
        for (RowMask options = current & ~keep; options; options &= options - 1) {
            const int c = __builtin_ctzll(options);
            if (component[r] == component[n + c]) keep |= RowMask(1) << c;
        }
        return keep;
    }
};

static RowMask domain_union(const RowMask* rows, RowMask options, RowMask full) {
    RowMask result = 0;
    for (; options; options &= options - 1) {
        result |= rows[__builtin_ctzll(options)];
        if (result == full) break;
    }
    return result;
}
