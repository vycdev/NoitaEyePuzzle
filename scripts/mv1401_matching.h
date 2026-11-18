#pragma once

// Exact all-different support. The previous perfect matching is only a
// witness cache; rejected edges and the cached matching never constrain search.
template<class Mask> struct Matching {
    static constexpr int Max = 83;
    const Mask* forward;
    const Mask* inverse;
    int n;
    Mask full;
    std::array<int, Max> row_to_col{}, col_to_row{}, finish{};
    std::array<Mask, Max> component{};
    Mask free_columns, visited = 0, unassigned = 0;
    int finished = 0;

    Matching(const Mask* f, const Mask* i, int n, Mask full)
        : forward(f), inverse(i), n(n), full(full), free_columns(full) {}

    static Mask flag(int r) { return Mask(1) << r; }
    static int bit(Mask mask) {
        if constexpr (std::is_same_v<Mask, uint32_t>) return __builtin_ctz(mask);
        const uint64_t low = uint64_t(mask);
        return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(uint64_t(__uint128_t(mask)>>64));
    }
    static int size(Mask mask) {
        if constexpr (std::is_same_v<Mask, uint32_t>) return __builtin_popcount(mask);
        return __builtin_popcountll(uint64_t(mask)) + __builtin_popcountll(uint64_t(__uint128_t(mask)>>64));
    }

    void link(int row, int col) {
        row_to_col[row] = col;
        col_to_row[col] = row;
    }
    bool augment(int row, Mask& seen) {
        const Mask direct = forward[row] & free_columns;
        if (direct) {
            const int col = bit(direct);
            link(row, col);
            free_columns ^= flag(col);
            return true;
        }
        for (Mask choices; (choices = forward[row] & ~seen);) {
            const int col = bit(choices);
            seen |= flag(col);
            if (augment(col_to_row[col], seen)) {
                link(row, col);
                return true;
            }
        }
        return false;
    }

    // Contract the matched edges. DFS uses column labels for forward edges
    // and row labels for reverse edges, so adjacency stays in the existing masks.
    void finish_after(int col) {
        visited |= flag(col);
        for (Mask next; (next = forward[col_to_row[col]] & ~visited);) finish_after(bit(next));
        finish[finished++] = col;
    }
    void reverse_visit(int row, Mask& rows, Mask& cols) {
        const Mask r = flag(row);
        unassigned ^= r;
        rows |= r;
        const int col = row_to_col[row];
        cols |= flag(col);
        for (Mask next; (next = inverse[col] & unassigned);) reverse_visit(bit(next), rows, cols);
    }
    bool solve(uint8_t* cached) {
        row_to_col.fill(-1);
        for (int r = 0; r < n; ++r) {
            const int c = cached[r];
            if (c >= n || !(forward[r] & free_columns & flag(c))) continue;
            link(r, c);
            free_columns ^= flag(c);
        }
        std::array<Mask, Max+1> by_size{};
        for (int r = 0; r < n; ++r) {
            if (row_to_col[r] < 0) by_size[size(forward[r])] |= flag(r);
        }
        for (int count = 1; count <= n; ++count) {
            for (Mask rows = by_size[count]; rows; rows &= rows-1) {
                Mask seen = 0;
                if (!augment(bit(rows), seen)) return false;
            }
        }
        if (free_columns) return false;
        for (int r = 0; r < n; ++r) cached[r] = uint8_t(row_to_col[r]);
        for (Mask next; (next = full & ~visited);) finish_after(bit(next));
        unassigned = full;
        for (int k = finished-1; k >= 0; --k) {
            const int row = col_to_row[finish[k]];
            if (!(unassigned & flag(row))) continue;
            Mask rows = 0, cols = 0;
            reverse_visit(row, rows, cols);
            for (; rows; rows &= rows-1) component[bit(rows)] = cols;
        }
        return true;
    }
};
