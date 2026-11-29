// Maximum covered reads with exactly target ordinary readers on a path.
#pragma once
#include <algorithm>
#include <array>

inline int exact_bank_weight(const int* sites, int length, const int* counts, int target) {
    if (target == 0) return 0;
    // All weights are nonnegative. Adding an available vertex to the
    // impossible sentinel below cannot make a state feasible.
    constexpr int impossible = -1000000000;
    std::array<int, 83> rows[3];
    int* older = rows[0].data();
    int* current = rows[1].data();
    int* next = rows[2].data();
    older[0] = current[0] = next[0] = 0;
    std::fill_n(older + 1, target, impossible);
    std::fill_n(current + 1, target, impossible);
    for (int i = 0; i < length; ++i) {
        if (sites[i] < 0) {
            // A forbidden site is skipped and breaks adjacency.
            std::copy_n(current + 1, target, next + 1);
        } else {
            const int weight = counts[sites[i]];
            for (int used = 1; used <= target; ++used)
                next[used] = std::max(current[used], older[used - 1] + weight);
        }
        int* recycled = older;
        older = current;
        current = next;
        next = recycled;
    }
    return current[target] < 0 ? -1 : current[target];
}
