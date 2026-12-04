// N9 finite-lag screen above 44, after a proved forced-terminal filter.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>

namespace {
constexpr int n = 9;
constexpr int state_count = 1 << n;
constexpr std::array<int, 3> readers{0, 2, 4};
constexpr std::array<int, 3> exits{1, 3, 5};
constexpr int reader_mask = (1 << 0) | (1 << 2) | (1 << 4);
constexpr int exit_mask = (1 << 1) | (1 << 3) | (1 << 5);
constexpr int threshold = 45;
using Mask = std::uint16_t;
using Row = std::array<int, n>;
using Cycle = std::array<int, 3>;
using Routes = std::array<Mask, state_count>;

struct Action {
    Row move;
    int forced_terminal_count;
    Routes routes;
};

Action make_action(const Row &move, int reader) {
    Action action{move, 0, {}};
    std::vector<int> outside_targets;
    for (int site = 0; site < n; ++site) {
        if (!(reader_mask & (1 << site)) && !(reader_mask & (1 << move[site]))) {
            outside_targets.push_back(site);
        }
    }
    for (int first : outside_targets) {
        for (int second : outside_targets) {
            if (first < second && ((1 << first) | (1 << second)) & exit_mask) {
                ++action.forced_terminal_count;
            }
        }
    }
    if (action.forced_terminal_count <= 3) {
        for (int first = 0; first < n; ++first) {
            for (int second = first + 1; second < n; ++second) {
                if (first == reader || second == reader) continue;
                action.routes[(1 << reader) | (1 << first) | (1 << second)] =
                    (1 << move[reader]) | (1 << move[first]) | (1 << move[second]);
            }
        }
    }
    return action;
}

std::vector<Row> complete(int input_a, int output_a, int input_b, int output_b) {
    Row row{};
    row[input_a] = output_a;
    if (input_b >= 0) row[input_b] = output_b;
    std::vector<int> free_values;
    std::vector<int> free_sites;
    if (input_b >= 0 && output_a == output_b) return {};
    for (int i = 0; i < n; ++i) {
        if (i != input_a && i != input_b) free_sites.push_back(i);
        if (i != output_a && i != output_b) free_values.push_back(i);
    }
    std::vector<Row> result;
    do {
        for (std::size_t j = 0; j < free_sites.size(); ++j) row[free_sites[j]] = free_values[j];
        result.push_back(row);
    } while (std::next_permutation(free_values.begin(), free_values.end()));
    return result;
}

std::set<Cycle> orbit(const Cycle &cycle) {
    std::set<Cycle> result;
    std::array<int, 3> tail{6, 7, 8};
    do {
        Cycle image = cycle;
        for (int &site : image) {
            if (site >= 6) site = tail[site - 6];
        }
        std::rotate(image.begin(), std::min_element(image.begin(), image.end()), image.end());
        result.insert(image);
    } while (std::next_permutation(tail.begin(), tail.end()));
    return result;
}

class Horizon {
public:
    int run(Mask root, const Action &first, const Action &second, const Action &third) {
        rows_ = {&first.routes, &second.routes, &third.routes};
        ++epoch_;
        assert(epoch_ != 0);
        return visit(root);
    }

private:
    int visit(Mask state) {
        if (!(state & reader_mask)) return 1;
        if (epochs_[state] == epoch_) return values_[state];
        epochs_[state] = epoch_;
        values_[state] = 0;
        int result = 1;
        for (const Routes *row : rows_) {
            Mask child = (*row)[state];
            if (!child) continue;
            int tail = visit(child);
            if (!tail) return 0;
            result = std::max(result, tail + 1);
        }
        values_[state] = result;
        return result;
    }

    std::array<std::uint32_t, state_count> epochs_{};
    std::array<int, state_count> values_{};
    std::array<const Routes *, 3> rows_{};
    std::uint32_t epoch_ = 0;
};

std::vector<Action> legal_third_rows() {
    std::vector<Action> actions;
    for (const Row &p2 : complete(readers[2], exits[2], -1, -1)) {
        auto action = make_action(p2, readers[2]);
        if (action.forced_terminal_count <= 3) actions.push_back(action);
    }
    return actions;
}

void census(const Cycle &cycle, std::size_t weight, const std::vector<Action> &third_rows) {
    Row tau{};
    Row tau_inverse{};
    for (int i = 0; i < n; ++i) tau[i] = tau_inverse[i] = i;
    for (int i = 0; i < 3; ++i) {
        tau[cycle[i]] = cycle[(i + 1) % 3];
        tau_inverse[cycle[(i + 1) % 3]] = cycle[i];
    }
    Mask initial = (1 << cycle[0]) | (1 << cycle[1]) | (1 << cycle[2]);
    Horizon horizon;
    std::uint64_t keys = 0;
    std::array<std::uint64_t, 47> counts{};
    int max_lag = 0;
    Row best_first{}, best_third{};
    for (const Row &p0 : complete(readers[0], exits[0], readers[1], tau[exits[1]])) {
        Row p1 = p0;
        for (int &site : p1) site = tau_inverse[site];
        auto first = make_action(p0, readers[0]);
        auto second = make_action(p1, readers[1]);
        int fixed_defects = (first.forced_terminal_count != 0) + (second.forced_terminal_count != 0);
        int fixed_terminals = first.forced_terminal_count + second.forced_terminal_count;
        if (fixed_defects > 1 || fixed_terminals > 3) continue;
        for (const auto &third : third_rows) {
            if (fixed_defects + (third.forced_terminal_count != 0) != 1) continue;
            if (fixed_terminals + third.forced_terminal_count > 3) continue;
            ++keys;
            int lag = horizon.run(initial, first, second, third);
            assert(lag <= 46);
            ++counts[lag];
            if (lag > max_lag) {
                max_lag = lag;
                best_first = p0;
                best_third = third.move;
            }
        }
    }
    std::cout << "root ";
    for (int site : cycle) std::cout << site;
    std::cout << ' ' << weight << ' ' << keys << ' ' << max_lag << ' ';
    for (int site : best_first) std::cout << site;
    std::cout << ' ';
    for (int site : best_third) std::cout << site;
    for (int lag = threshold; lag <= 46; ++lag) std::cout << ' ' << counts[lag];
    std::cout << '\n';
}
}  // namespace

int main() {
    const auto third_rows = legal_third_rows();
    for (int a = 0; a < n; ++a) {
        for (int b = a + 1; b < n; ++b) {
            for (int c = b + 1; c < n; ++c) {
                for (Cycle cycle : {Cycle{a, b, c}, Cycle{a, c, b}}) {
                    if (!(((1 << a) | (1 << b) | (1 << c)) & reader_mask)) continue;
                    auto members = orbit(cycle);
                    if (cycle == *members.begin()) census(cycle, members.size(), third_rows);
                }
            }
        }
    }
}
