#include "matching.hpp"

#include <algorithm>
#include <ctime>
#include <vector>

namespace {
using namespace w315;

struct Entry {
    SiteMask support;
    SiteMask rank;
};

struct Candidate {
    int anchor;
    Graph primary;
    Graph literal;
};

std::vector<Candidate> build(int period, int labels, const SiteMask* demand, const int* ranking,
                             const Entry* input, int count) {
    std::vector<Candidate> result(count);
    const auto full = site_bit(period) - 1;
    for (int i = 0; i < count; ++i) {
        const auto [support, rank] = input[i];
        auto& next = result[i];
        next.anchor = ranking[rank];
        for (int origin = 1; origin < period; ++origin) {
            for (int later = rank + 1; later < labels; ++later) {
                const int label = ranking[later];
                if (!(shift(demand[label], origin, period) & ~support)) {
                    next.primary[origin - 1] |= bit(label);
                }
            }
        }
        // Rebuild by looking at the demand residue of each omitted site,
        // starting with the entire later-label pool.
        Mask eligible = 0;
        for (int later = rank + 1; later < labels; ++later) {
            eligible |= bit(ranking[later]);
        }
        for (int origin = 1; origin < period; ++origin) {
            Mask allowed = eligible;
            for (auto off = full ^ support; off && allowed; off &= off - 1) {
                const int residue = (period + low(off) - origin) % period;
                for (Mask members = allowed; members; members &= members - 1) {
                    const int label = low(members);
                    if (demand[label] & site_bit(residue)) {
                        allowed &= ~bit(label);
                    }
                }
            }
            next.literal[origin - 1] = allowed;
            if (next.primary[origin - 1] != allowed) {
                result.clear();
                return result;
            }
        }
    }
    return result;
}

bool check_hall(const Candidate& left, const Candidate& right, int left_rows,
                Mask deficient, Mask unrestricted) {
    Mask united = 0;
    for (Mask selected = deficient; selected; selected &= selected - 1) {
        const int row = low(selected);
        united |= row < left_rows ? left.literal[row] : right.literal[row - left_rows];
    }
    return width(united & unrestricted) < width(deficient);
}
}  // namespace

extern "C" int join_supports(int p, int q, int labels,
                             const std::uint64_t* demand_p, const std::uint64_t* demand_q,
                             const int* order_p, const int* order_q,
                             const Entry* left, int n, const Entry* right, int m,
                             double seconds, std::uint64_t* stats, int* solution) {
    using namespace w315;
    if (p < 2 || q < 2 || p > max_period || q > max_period || p + q > labels
        || labels > max_labels || n <= 0 || m <= 0 || seconds <= 0) {
        return -2;
    }
    const auto deadline = std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    std::fill_n(stats, 5, 0);
    const auto first = build(p, labels, demand_p, order_p, left, n);
    const auto second = build(q, labels, demand_q, order_q, right, m);
    if (first.empty() || second.empty()) {
        return -2;
    }
    const int left_rows = p - 1;
    const int rows = p + q - 2;
    for (const auto& a : first) {
        for (const auto& b : second) {
            if ((stats[0] & 255) == 0 && std::clock() >= deadline) {
                return -1;
            }
            ++stats[0];
            if (a.anchor == b.anchor) {
                ++stats[1];
                continue;
            }
            const Mask free_labels = ~(bit(a.anchor) | bit(b.anchor));
            Graph graph;
            for (int i = 0; i < left_rows; ++i) {
                graph[i] = a.primary[i] & free_labels;
            }
            for (int i = 0; i < q - 1; ++i) {
                graph[left_rows + i] = b.primary[i] & free_labels;
            }
            Mask deficiency = capacity_failure(graph, rows);
            Matching matched;
            if (deficiency) {
                ++stats[2];
            } else {
                deficiency = matched.repair(graph, rows);
                stats[3] += deficiency != 0;
            }
            if (deficiency) {
                if (!check_hall(a, b, left_rows, deficiency, free_labels)) {
                    return -3;
                }
                continue;
            }
            solution[0] = a.anchor;
            std::copy_n(matched.slot.begin(), left_rows, solution + 1);
            solution[p] = b.anchor;
            std::copy_n(matched.slot.begin() + left_rows, q - 1, solution + p + 1);
            stats[4] = 1;
            return 1;
        }
    }
    return 0;
}
