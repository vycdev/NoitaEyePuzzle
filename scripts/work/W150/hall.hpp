#pragma once

#include "wire.hpp"

#include <algorithm>
#include <functional>
#include <numeric>

namespace hall {

inline bool supported(Domains& domains, const std::vector<int>& capacity, bool& changed) {
    const int value_count = static_cast<int>(capacity.size());
    std::vector<int> glyphs;
    for (int glyph = 0; glyph < chart_size; ++glyph) {
        if (domains[glyph].any()) glyphs.push_back(glyph);
    }
    std::stable_sort(glyphs.begin(), glyphs.end(), [&domains](int a, int b) {
        return domains[a].count() < domains[b].count();
    });

    std::vector<std::vector<int>> holders(value_count);
    Key assigned;
    assigned.fill(-1);
    auto augment = [&](auto&& recurse, int glyph, Domain& visited) -> bool {
        for (int value = 0; value < value_count; ++value) {
            if (!domains[glyph].test(value) || visited.test(value)) continue;
            visited.set(value);
            auto& current = holders[value];
            if (static_cast<int>(current.size()) < capacity[value]) {
                current.push_back(glyph);
                assigned[glyph] = value;
                return true;
            }
            for (int& displaced : current) {
                if (recurse(recurse, displaced, visited)) {
                    displaced = glyph;
                    assigned[glyph] = value;
                    return true;
                }
            }
        }
        return false;
    };
    for (int glyph : glyphs) {
        Domain visited;
        if (!augment(augment, glyph, visited)) return false;
    }

    std::array<Domain, chart_size> reachable;
    Domain spare;
    for (int value = 0; value < value_count; ++value) {
        reachable[value].set(value);
        if (static_cast<int>(holders[value].size()) < capacity[value]) spare.set(value);
    }
    for (int glyph : glyphs) reachable[assigned[glyph]] |= domains[glyph];
    for (int through = 0; through < value_count; ++through) {
        for (int source = 0; source < value_count; ++source) {
            if (reachable[source].test(through)) reachable[source] |= reachable[through];
        }
    }
    for (int glyph : glyphs) {
        for (int value = 0; value < value_count; ++value) {
            if (!domains[glyph].test(value)) continue;
            if (reachable[value].test(assigned[glyph]) || (reachable[value] & spare).any()) continue;
            domains[glyph].reset(value);
            changed = true;
        }
    }
    return true;
}

inline bool slots_feasible(const Domains& domains, const std::vector<int>& capacity) {
    std::vector<int> slots;
    for (int value = 0; value < static_cast<int>(capacity.size()); ++value) {
        for (int copy = 0; copy < capacity[value]; ++copy) slots.push_back(value);
    }
    std::vector<int> owner(slots.size(), -1);
    auto augment = [&](auto&& recurse, int glyph, std::vector<bool>& visited) -> bool {
        for (size_t slot = 0; slot < slots.size(); ++slot) {
            if (visited[slot] || !domains[glyph].test(slots[slot])) continue;
            visited[slot] = true;
            if (owner[slot] < 0 || recurse(recurse, owner[slot], visited)) {
                owner[slot] = glyph;
                return true;
            }
        }
        return false;
    };
    for (int glyph = chart_size - 1; glyph >= 0; --glyph) {
        if (domains[glyph].none()) continue;
        std::vector<bool> visited(slots.size());
        if (!augment(augment, glyph, visited)) return false;
    }
    return true;
}

}  // namespace hall
