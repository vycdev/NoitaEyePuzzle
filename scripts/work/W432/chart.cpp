// Search for a small shared repertoire using free chart parameters.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <ctime>
#include <iostream>
#include <limits>
#include <random>
#include <utility>
#include <vector>

struct Formula {
    int group;
    std::vector<std::pair<int, int>> terms;
};

struct Change {
    int form;
    int coefficient;
};

class Chart {
public:
    int prime, cap, variables, form_count;
    std::vector<int> parameters, values, occupancy;
    std::vector<double> repertoire_cost;
    std::vector<Formula> formulas;
    std::vector<std::vector<Change>> influence;
    int collisions = 0, repertoire = 0;
    double bank_score = 0;

    void read() {
        std::cin >> prime >> cap >> variables >> form_count;
        assert(prime == 83 && cap == 29);
        parameters.resize(variables);
        for (auto &v : parameters) std::cin >> v;
        formulas.resize(form_count);
        values.resize(form_count);
        occupancy.resize(10 * prime);
        influence.resize(variables);
        repertoire_cost.resize(form_count + 1);
        for (int n = 1; n <= form_count; ++n)
            repertoire_cost[n] = 1 + .06 * std::log(n);
        for (int i = 0; i < form_count; ++i) {
            int count;
            auto &formula = formulas[i];
            std::cin >> formula.group >> count;
            for (int k = 0; k < count; ++k) {
                int variable, coefficient;
                std::cin >> variable >> coefficient;
                formula.terms.emplace_back(variable, coefficient);
                influence[variable].push_back({i, coefficient});
            }
        }
        assert(std::cin.good());
        set(parameters);
    }

    void set(const std::vector<int>& proposed) {
        parameters = proposed;
        std::fill(occupancy.begin(), occupancy.end(), 0);
        collisions = repertoire = 0;
        bank_score = 0;
        for (int i = 0; i < form_count; ++i) {
            int total = 0;
            for (const auto& [variable, coefficient] : formulas[i].terms)
                total += parameters[variable] * coefficient;
            values[i] = total % prime;
            adjust(formulas[i].group, values[i], 1);
        }
    }

    void adjust(int group, int site, int direction) {
        int& count = occupancy[group * prime + site];
        if (group == 9) {
            repertoire += (count + direction > 0) - (count > 0);
            bank_score += repertoire_cost[count + direction] - repertoire_cost[count];
        } else {
            collisions += direction > 0 ? count : 1 - count;
        }
        count += direction;
    }

    double change(int variable, int amount, double weight, bool commit) {
        for (const auto &item : influence[variable]) {
            const int i = item.form, before = values[i];
            const int after = (before + amount * item.coefficient) % prime;
            adjust(formulas[i].group, before, -1);
            adjust(formulas[i].group, after, 1);
        }
        const double result = weight * collisions + bank_score;
        if (commit) {
            parameters[variable] = (parameters[variable] + amount) % prime;
            for (const auto &item : influence[variable])
                values[item.form] = (values[item.form] + amount * item.coefficient) % prime;
        } else {
            for (const auto &item : influence[variable]) {
                const int i = item.form, before = values[i];
                const int after = (before + amount * item.coefficient) % prime;
                adjust(formulas[i].group, after, -1);
                adjust(formulas[i].group, before, 1);
            }
        }
        return result;
    }

    int pick_variable(std::mt19937_64& rng) const {
        const int focus = rng() % 5;
        if (focus < 3) {
            for (int probe = 0; probe < 24; ++probe) {
                const int i = rng() % form_count;
                const auto& formula = formulas[i];
                if (formula.terms.empty()) continue;
                const int count = occupancy[formula.group * prime + values[i]];
                if ((focus == 0 && formula.group < 9 && count > 1)
                    || (focus > 0 && formula.group == 9 && count <= 2))
                    return formula.terms[rng() % formula.terms.size()].first;
            }
        }
        return rng() % variables;
    }
};

#ifndef W432_CHART_LIBRARY
int main(int argc, char **argv) {
    assert(argc == 3);
    const double seconds = std::stod(argv[1]);
    std::mt19937_64 rng(std::stoull(argv[2]));
    std::uniform_real_distribution<double> unit(0.0, 1.0);
    const std::clock_t began = std::clock();
    auto cpu = [&]() { return double(std::clock() - began) / CLOCKS_PER_SEC; };
    Chart chart;
    chart.read();
    assert(chart.collisions == 0);
    auto best = chart.parameters;
    int best_size = chart.repertoire;
    const int block = 24000;
    const double weights[] = {1.5, 3.0, 5.0, 8.0};
    long iteration = 0;
    for (; best_size > chart.cap && ((iteration & 15) != 0 || cpu() < seconds); ++iteration) {
        const long stage = iteration / block;
        const long offset = iteration % block;
        if (stage && offset == 0) {
            chart.set(best);
            for (int k = 0; k < 2 + stage % 7; ++k)
                chart.change(rng() % chart.variables, 1 + rng() % (chart.prime - 1), 0, true);
        }
        const double weight = weights[stage % 4];
        const double temperature = .69 * (1.0 - double(offset) / block) + .05;
        const int variable = chart.pick_variable(rng);
        const double before = weight * chart.collisions + chart.bank_score;
        double lowest = std::numeric_limits<double>::infinity();
        int choice = 0;
        const int tries = (iteration & 15) ? 20 : chart.prime - 1;
        for (int k = 1; k <= tries; ++k) {
            const int d = tries == 20 ? 1 + rng() % (chart.prime - 1) : k;
            const double cost = chart.change(variable, d, weight, false) + .00001 * unit(rng);
            if (cost < lowest) {
                lowest = cost;
                choice = d;
            }
        }
        if (lowest <= before + .00002 || unit(rng) < std::exp((before - lowest) / temperature)) {
            chart.change(variable, choice, weight, true);
            if (chart.collisions == 0 && chart.repertoire < best_size) {
                best_size = chart.repertoire;
                best = chart.parameters;
                std::cerr << "legal " << best_size << " at " << cpu() << " CPU seconds\n";
            }
        }
    }
    chart.set(best);
    assert(chart.collisions == 0 && chart.repertoire == best_size);
    std::cout << best_size << " " << chart.collisions << " " << cpu() << " " << iteration << "\n";
    for (int v : best) std::cout << v << " ";
    std::cout << "\n";
}
#endif
