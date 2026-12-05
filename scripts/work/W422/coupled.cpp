// Weighted collision repair in a product of small cyclic factors.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <random>
#include <string>
#include <utility>
#include <vector>

using Terms = std::vector<std::pair<int, int>>;

struct Lane {
    int modulus;
    std::vector<int> preferred, values;
    std::vector<Terms> expressions, incidence;
    std::vector<int> sums;
    std::vector<std::vector<std::vector<int>>> roots;

    int mod(int x) const {
        int result = x % modulus;
        return result < 0 ? result + modulus : result;
    }

    void initialize(int width, int rows) {
        preferred.resize(width);
        values.resize(width);
        expressions.resize(rows);
        incidence.resize(width);
        sums.resize(rows);
        roots.assign(modulus, std::vector<std::vector<int>>(modulus));
        for (int c = 1; c < modulus; ++c) {
            for (int delta = 0; delta < modulus; ++delta) {
                roots[c][mod(-c * delta)].push_back(delta);
            }
        }
        for (int &value : preferred) {
            std::cin >> value;
            assert(0 <= value && value < modulus);
        }
    }

    void recompute() {
        for (int row = 0; row < int(expressions.size()); ++row) {
            int sum = 0;
            for (auto [v, c] : expressions[row]) sum += values[v] * c;
            sums[row] = mod(sum);
        }
    }
};

double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }

struct Search {
    std::vector<Lane> lanes;
    std::vector<int> base, penalties, nonzero, failed, slots;
    std::vector<std::vector<int>> best;
    std::mt19937 random;
    uint64_t steps = 0;
    int restarts = 0;
    int best_cost = std::numeric_limits<int>::max(), best_pairs = best_cost;

    explicit Search(uint32_t seed) : random(seed) {}

    int choose(int limit) { return std::uniform_int_distribution<int>(0, limit - 1)(random); }

    void mark(int row) {
        slots[row] = static_cast<int>(failed.size());
        failed.push_back(row);
    }

    void clear(int row) {
        int last = failed.back();
        failed[slots[row]] = last;
        slots[last] = slots[row];
        failed.pop_back();
    }

    void read() {
        int num_lanes, rows;
        std::cin >> num_lanes >> rows;
        lanes.resize(num_lanes);
        for (auto &lane : lanes) {
            int width;
            std::cin >> lane.modulus >> width;
            lane.initialize(width, rows);
        }
        base.resize(rows);
        slots.resize(rows);
        nonzero.resize(rows);
        for (int row = 0; row < rows; ++row) {
            std::cin >> base[row];
            assert(base[row] > 0);
            for (Lane &lane : lanes) {
                int count;
                std::cin >> count;
                for (int j = 0; j < count; ++j) {
                    int v, coefficient;
                    std::cin >> v >> coefficient;
                    assert(0 <= v && v < int(lane.incidence.size()));
                    assert(0 < coefficient && coefficient < lane.modulus);
                    lane.expressions[row].emplace_back(v, coefficient);
                    lane.incidence[v].emplace_back(row, coefficient);
                }
            }
        }
        assert(std::cin);
    }

    void begin(int restart) {
        for (int factor = 0; factor < int(lanes.size()); ++factor) {
            Lane &lane = lanes[factor];
            lane.values = restart == 0 ? lane.preferred : best[factor];
            for (int &value : lane.values) {
                if (restart > 0 && choose(100) < 12 + 7 * (restart % 8)) value = choose(lane.modulus);
            }
            lane.recompute();
        }
        penalties = base;
        failed.clear();
        std::fill(nonzero.begin(), nonzero.end(), 0);
        for (int row = 0; row < int(base.size()); ++row) {
            for (const Lane &lane : lanes) nonzero[row] += lane.sums[row] != 0;
            if (!nonzero[row]) mark(row);
        }
    }

    bool run(double deadline) {
        for (int restart = 0; cpu() < deadline; ++restart) {
            ++restarts;
            begin(restart);
            int stagnant = 0;
            for (int step = 0; step < 24000 + 4000 * (restart % 8); ++step) {
                int weight = 0;
                for (int row : failed) weight += base[row];
                if (weight < best_cost) {
                    best_cost = weight;
                    best_pairs = static_cast<int>(failed.size());
                    best.clear();
                    for (const Lane &lane : lanes) best.push_back(lane.values);
                }
                if (!weight) return true;
                if ((steps++ & 127) == 0 && cpu() >= deadline) return false;
                int ticket = choose(weight);
                int selected = failed.back();
                for (int row : failed) {
                    ticket -= base[row];
                    if (ticket < 0) {
                        selected = row;
                        break;
                    }
                }
                int best_change = 0, on_lane = -1, on_variable = -1, ties = 0;
                int min_cost = std::numeric_limits<int>::max();
                for (int factor = 0; factor < int(lanes.size()); ++factor) {
                    const Lane &lane = lanes[factor];
                    for (auto [v, ignored] : lane.expressions[selected]) {
                        std::vector<int> costs(lane.modulus);
                        for (auto [row, coefficient] : lane.incidence[v]) {
                            const int old = lane.sums[row];
                            if (nonzero[row] != (old != 0)) continue;
                            for (int delta : lane.roots[coefficient][old]) costs[delta] += penalties[row];
                        }
                        for (int delta = 1; delta < lane.modulus; ++delta) {
                            int score = costs[delta] - costs[0];
                            if (score < min_cost) {
                                min_cost = score;
                                on_lane = factor;
                                on_variable = v;
                                best_change = delta;
                                ties = 1;
                            } else if (score == min_cost && choose(++ties) == 0) {
                                on_lane = factor;
                                on_variable = v;
                                best_change = delta;
                            }
                        }
                    }
                }
                if (on_lane < 0) return false;
                if (min_cost < 0) stagnant = 0;
                if (min_cost >= 0 && ++stagnant >= 3) {
                    for (int row : failed) penalties[row] += base[row];
                    stagnant = 0;
                    if (choose(50) == 0) {
                        for (int i = 0; i < int(penalties.size()); ++i) {
                            penalties[i] = base[i] + penalties[i] / 2;
                        }
                    }
                }
                Lane &lane = lanes[on_lane];
                if (choose(200) == 0) best_change = 1 + choose(lane.modulus - 1);
                lane.values[on_variable] = lane.mod(lane.values[on_variable] + best_change);
                for (auto [row, coefficient] : lane.incidence[on_variable]) {
                    const int old = lane.sums[row];
                    const int now = lane.mod(old + coefficient * best_change);
                    if (old && !now && --nonzero[row] == 0) mark(row);
                    if (!old && now && nonzero[row]++ == 0) clear(row);
                    lane.sums[row] = now;
                }
            }
        }
        return false;
    }
};

int main(int argc, char **argv) {
    assert(argc == 3);
    Search search(std::stoul(argv[2]));
    search.read();
    bool feasible = search.run(cpu() + std::stod(argv[1]));
    std::cout << (feasible ? "FEASIBLE" : "UNKNOWN") << ' ' << search.steps << ' '
              << search.restarts << ' ' << search.best_pairs << ' ' << search.best_cost << ' ' << cpu() << '\n';
    if (feasible) {
        for (const auto &lane : search.best) {
            for (int v : lane) std::cout << v << ' ';
            std::cout << '\n';
        }
    }
}
