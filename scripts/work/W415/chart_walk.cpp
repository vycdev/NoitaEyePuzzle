// Propose complete charts by minimizing the class substitutions needed by row histories.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int palette = 83;
constexpr int anchor = 64;
using Chart = std::array<int, palette>;
using Triple = std::array<int, 3>;
using Row = std::vector<Triple>;
using CostTable = std::array<std::array<std::array<int, 3>, 3>, 27>;

CostTable cost_table() {
    CostTable table{};
    for (int code = 0; code < 27; ++code) {
        std::array<int, 3> class_counts{};
        for (int glyph = code, i = 0; i < 3; ++i, glyph /= 3) {
            ++class_counts[glyph % 3];
        }
        for (int before = 0; before < 3; ++before) {
            for (int after = 0; after < 3; ++after) {
                for (int c = 0; c < 3; ++c) {
                    const int target = 1 + (before == c) - (after == c);
                    table[code][before][after] += std::max(0, target - class_counts[c]);
                }
            }
        }
    }
    return table;
}

struct Objective {
    std::vector<Row> rows;
    std::array<std::vector<int>, palette> incidence;
    const CostTable table = cost_table();

    explicit Objective(std::istream& input) {
        int count;
        input >> count;
        rows.resize(count);
        for (int id = 0; id < count; ++id) {
            int length;
            input >> length;
            rows[id].resize(length);
            std::array<bool, palette> present{};
            for (auto& triple : rows[id]) {
                for (int& glyph : triple) {
                    input >> glyph;
                    present.at(glyph) = true;
                }
            }
            for (int glyph = 0; glyph < palette; ++glyph) {
                if (present[glyph]) {
                    incidence[glyph].push_back(id);
                }
            }
        }
        if (!input) {
            throw std::runtime_error("incomplete row input");
        }
    }

    int row_cost(const Chart& chart, int id) const {
        std::array<int, 3> prefix_cost{};
        for (const auto& glyph : rows[id]) {
            const int code = chart[glyph[0]] + 3 * chart[glyph[1]] + 9 * chart[glyph[2]];
            std::array<int, 3> next{};
            for (int after = 0; after < 3; ++after) {
                next[after] = std::min({prefix_cost[0] + table[code][0][after],
                                        prefix_cost[1] + table[code][1][after],
                                        prefix_cost[2] + table[code][2][after]});
            }
            prefix_cost = next;
        }
        return *std::min_element(prefix_cost.begin(), prefix_cost.end());
    }
};

Chart read_chart() {
    Chart chart{};
    for (int& c : chart) {
        std::cin >> c;
        if (c < 0 || c > 2) {
            throw std::runtime_error("invalid input class");
        }
    }
    if (!std::cin || chart[anchor] != 0) {
        throw std::runtime_error("invalid input chart");
    }
    return chart;
}

struct Candidate {
    Chart chart;
    std::vector<int> scores;
    int total = 0;

    Candidate(const Objective& objective, const Chart& initial) : chart(initial) {
        for (int id = 0; id < static_cast<int>(objective.rows.size()); ++id) {
            scores.push_back(objective.row_cost(chart, id));
            total += scores.back();
        }
    }

    bool legal() const {
        return total == 0 && std::find(chart.begin(), chart.end(), 1) != chart.end() &&
               std::find(chart.begin(), chart.end(), 2) != chart.end();
    }
};

void search(const Objective& objective, const Chart& pinned, std::uint64_t seed, double limit) {
    std::mt19937_64 rng(seed);
    const auto start = std::clock();
    const auto expired = [&]() {
        return static_cast<double>(std::clock() - start) / CLOCKS_PER_SEC >= limit;
    };
    Candidate best(objective, pinned);
    std::vector<int> scratch(objective.rows.size());
    std::uint64_t proposals = 0;
    int restarts = 0;
    constexpr int moves = 65536;
    while (!best.legal() && !expired()) {
        Chart chart = restarts % 3 == 0 ? pinned : best.chart;
        if (restarts % 3 == 1) {
            for (int& c : chart) {
                c = rng() % 3;
            }
        } else if (restarts > 0) {
            for (int i = 0; i < 8; ++i) {
                chart[rng() % palette] = rng() % 3;
            }
        }
        chart[anchor] = 0;
        Candidate current(objective, chart);
        if (current.total < best.total || current.legal()) {
            best = current;
        }
        ++restarts;
        for (int step = 0; step < moves && !best.legal(); ++step) {
            if (step % 128 == 0 && expired()) {
                break;
            }
            int label = rng() % (palette - 1);
            label += label >= anchor;
            if (objective.incidence[label].empty()) {
                continue;
            }
            const int old = current.chart[label];
            current.chart[label] = (old + 1 + rng() % 2) % 3;
            int delta = 0;
            for (const int row : objective.incidence[label]) {
                scratch[row] = objective.row_cost(current.chart, row);
                delta += scratch[row] - current.scores[row];
            }
            const double fraction = static_cast<double>(step) / moves;
            const double temperature = 1.22 * (1.0 - fraction) * (1.0 - fraction) + 0.08;
            const double coin = std::generate_canonical<double, 53>(rng);
            if (delta <= 0 || coin < std::exp(-delta / temperature)) {
                for (const int row : objective.incidence[label]) {
                    current.scores[row] = scratch[row];
                }
                current.total += delta;
                if (current.total < best.total || current.legal()) {
                    best = current;
                }
            } else {
                current.chart[label] = old;
            }
            ++proposals;
        }
    }
    std::cout << best.total << ' ' << proposals << ' ' << restarts << '\n';
    for (const int c : best.chart) {
        std::cout << c << ' ';
    }
    std::cout << '\n';
}

int main(int argc, char** argv) {
    try {
        Objective objective(std::cin);
        if (argc == 2 && std::string(argv[1]) == "score") {
            int charts;
            std::cin >> charts;
            for (int i = 0; i < charts; ++i) {
                std::cout << Candidate(objective, read_chart()).total << '\n';
            }
        } else if (argc == 3) {
            search(objective, read_chart(), std::stoull(argv[1]), std::stod(argv[2]));
        } else {
            throw std::runtime_error("usage: chart_walk SEED CPU_SECONDS or chart_walk score");
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
