#pragma once

#include <array>
#include <cstdint>

namespace w315 {
using Mask = __uint128_t;
using SiteMask = std::uint64_t;
constexpr int max_rows = 72;
constexpr int max_labels = 82;
constexpr int max_period = 37;
using Graph = std::array<Mask, max_rows>;

inline Mask bit(int value) { return Mask{1} << value; }
inline SiteMask site_bit(int value) { return SiteMask{1} << value; }
inline int width(Mask mask) {
    return __builtin_popcountll(static_cast<SiteMask>(mask))
           + __builtin_popcountll(static_cast<SiteMask>(mask >> 64));
}
inline int low(Mask mask) {
    const auto lower = static_cast<SiteMask>(mask);
    return lower ? __builtin_ctzll(lower) : 64 + __builtin_ctzll(static_cast<SiteMask>(mask >> 64));
}

struct Matching {
    std::array<int, max_labels> owner;
    std::array<int, max_rows> slot;

    Matching() {
        owner.fill(-1);
        slot.fill(-1);
    }

    bool augment(int row, const Graph& graph, Mask& visited) {
        while (const Mask choices = graph[row] & ~visited) {
            const int label = low(choices);
            visited |= bit(label);
            if (owner[label] < 0 || augment(owner[label], graph, visited)) {
                owner[label] = row;
                slot[row] = label;
                return true;
            }
        }
        return false;
    }

    Mask repair(const Graph& graph, int rows) {
        for (int row = 0; row < rows; ++row) {
            if (slot[row] >= 0 && !(graph[row] & bit(slot[row]))) {
                owner[slot[row]] = -1;
                slot[row] = -1;
            }
        }
        for (int row = 0; row < rows; ++row) {
            if (slot[row] >= 0) {
                continue;
            }
            Mask visited = 0;
            if (!augment(row, graph, visited)) {
                Mask deficient = bit(row);
                for (; visited; visited &= visited - 1) {
                    deficient |= bit(owner[low(visited)]);
                }
                return deficient;
            }
        }
        return 0;
    }
};

inline Mask capacity_failure(const Graph& graph, int rows) {
    Mask united = 0;
    for (int row = 0; row < rows; ++row) {
        if (!graph[row]) {
            return bit(row);
        }
        united |= graph[row];
    }
    return width(united) < rows ? bit(rows) - 1 : 0;
}

inline SiteMask shift(SiteMask demand, int origin, int period) {
    const SiteMask mask = site_bit(period) - 1;
    return ((demand << origin) | (demand >> (period - origin))) & mask;
}
}  // namespace w315
