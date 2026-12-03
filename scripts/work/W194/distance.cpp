// Exact min-Hamming distance to a literal two-slot witness.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>

namespace {
constexpr int positions = 33;
constexpr int labels = 83;
constexpr int infinity = 1000;
using Sheet = std::array<std::array<int, positions>, 9>;

struct Mode {
    int glyph = -1;
    int best = 0;
    int alternate = 0;
    int group_size = 0;
};
using Profiles = std::array<std::array<Mode, positions>, 512>;

struct Assignment {
    std::array<int, 5> rows;
    int repeated;
    int members;
    std::array<int, 4> groups;
};

struct Witness {
    int cost = infinity;
    std::array<int, 4> layout = {-1, -1, -1, -1};
    std::array<int, 5> rows = {-1, -1, -1, -1, -1};
    int repeated = -1;
};

std::vector<Assignment> assignments(bool joint) {
    std::vector<Assignment> result;
    for (int common = 0; common < 6; ++common) {
        for (int right_only = 0; right_only < 6; ++right_only) {
            if (right_only == common)
                continue;
            for (int left_only = 0; left_only < 6; ++left_only) {
                if (left_only == common || left_only == right_only)
                    continue;
                const int a = 1 << common;
                const int b = 1 << right_only;
                const int c = 1 << left_only;
                const Assignment train = {
                    {common, right_only, left_only, -1, -1}, -1, a | b | c,
                    {a | b, c, a | c, b}
                };
                if (!joint) {
                    result.push_back(train);
                    continue;
                }
                for (int missing = 6; missing < 9; ++missing) {
                    for (int replica = 6; replica < 9; ++replica) {
                        if (missing == replica)
                            continue;
                        for (int repeated = 0; repeated < 3; ++repeated) {
                            Assignment candidate = train;
                            candidate.rows[3] = missing;
                            candidate.rows[4] = replica;
                            candidate.repeated = repeated;
                            candidate.members |= (1 << replica) | (1 << missing);
                            candidate.groups[1] |= 1 << missing;
                            candidate.groups[3] |= 1 << missing;
                            candidate.groups[repeated >> 1] |= 1 << replica;
                            candidate.groups[2 + (repeated & 1)] |= 1 << replica;
                            result.push_back(candidate);
                        }
                    }
                }
            }
        }
    }
    return result;
}

void prepare(const Sheet& sheet, Profiles& profiles) {
    for (int subset = 1; subset < 512; ++subset) {
        for (int position = 1; position < positions; ++position) {
            std::array<int, labels> count = {};
            Mode mode;
            for (int panel = 0; panel < 9; ++panel) {
                if (subset & (1 << panel)) {
                    ++count[sheet[panel][position]];
                    ++mode.group_size;
                }
            }
            for (int glyph = 0; glyph < labels; ++glyph) {
                if (count[glyph] > mode.best) {
                    mode.alternate = mode.best;
                    mode.best = count[glyph];
                    mode.glyph = glyph;
                } else {
                    mode.alternate = std::max(mode.alternate, count[glyph]);
                }
            }
            profiles[subset][position] = mode;
        }
    }
}

struct FieldCosts {
    std::array<int, positions> least;
    std::array<int, positions> distinct;
};

FieldCosts field_costs(const Profiles& profiles, int first, int second, int cutoff) {
    FieldCosts costs = {};
    for (int pos = 2; pos < positions - 1; ++pos) {
        const auto& a = profiles[first][pos];
        const auto& b = profiles[second][pos];
        const auto& together = profiles[first | second][pos];
        const int base = together.group_size - a.best - b.best;
        const int same = together.group_size - together.best;
        int different = base;
        if (a.glyph == b.glyph)
            different += std::min(a.best - a.alternate, b.best - b.alternate);
        costs.least[pos] = std::min(same, different);
        costs.distinct[pos] = different;
        if (pos <= cutoff) {
            if (base > 0) {
                costs.least[pos] = infinity;
                costs.distinct[pos] = infinity;
            } else if (different > 0) {
                costs.distinct[pos] = infinity;
            }
        }
    }
    return costs;
}

int window_cost(const std::array<int, positions>& flanks, const FieldCosts& costs,
                int start, int end) {
    int base = flanks[start - 1] + flanks[end];
    int extra = infinity;
    for (int pos = start; pos < end; ++pos) {
        base += costs.least[pos];
        extra = std::min(extra, costs.distinct[pos] - costs.least[pos]);
    }
    return std::min(infinity, base + extra);
}

Witness solve(const Profiles& profiles, const std::vector<Assignment>& menu, int cutoff) {
    Witness best;
    for (const Assignment& assignment : menu) {
        const FieldCosts right = field_costs(profiles, assignment.groups[2], assignment.groups[3], cutoff);
        std::array<int, positions> flank = {};
        for (int pos = 1; pos < positions; ++pos) {
            const Mode& mode = profiles[assignment.members][pos];
            const int cost = mode.group_size - mode.best;
            flank[pos] = pos <= cutoff && cost > 0 ? infinity : cost;
        }
        std::array<std::array<int, 3>, positions> right_best;
        right_best[31] = {infinity, -1, -1};
        for (int start = 30; start >= 7; --start) {
            right_best[start] = right_best[start + 1];
            for (int end = start + 2; end <= std::min(32, start + 5); ++end) {
                const int value = window_cost(flank, right, start, end);
                right_best[start] = std::min(right_best[start], {value, start, end});
            }
        }
        const FieldCosts left = field_costs(profiles, assignment.groups[0], assignment.groups[1], cutoff);
        for (int start = 2; start <= 25; ++start) {
            for (int end = start + 2; end <= std::min(27, start + 5); ++end) {
                const auto& following = right_best[end + 3];
                const int cost = window_cost(flank, left, start, end) + following[0];
                if (cost < best.cost) {
                    best = {cost, {start, end, following[1], following[2]},
                            assignment.rows, assignment.repeated};
                }
            }
        }
    }
    return best;
}

void emit(const Witness& result) {
    std::cout << result.cost;
    for (int x : result.layout)
        std::cout << ' ' << x;
    for (int x : result.rows)
        std::cout << ' ' << x;
    std::cout << ' ' << result.repeated << '\n';
}
}  // namespace

int main() {
    const auto train = assignments(false);
    const auto joint = assignments(true);
    if (train.size() != 120 || joint.size() != 2160)
        return 2;
    int cutoff;
    while (std::cin >> cutoff) {
        Sheet sheet;
        for (auto& row : sheet)
            for (int& value : row)
                if (!(std::cin >> value) || value < 0 || value >= labels)
                    return 3;
        Profiles profiles;
        prepare(sheet, profiles);
        emit(solve(profiles, train, cutoff));
        emit(solve(profiles, joint, cutoff));
    }
}
