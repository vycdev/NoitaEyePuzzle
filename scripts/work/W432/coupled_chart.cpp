// Try sparse coupled directions while retaining the same physical constraints.
#define W432_CHART_LIBRARY
#include "chart.cpp"

#include <array>
#include <numeric>
#include <tuple>

struct Direction {
    int first, second, multiplier, gain;
    std::vector<Change> effects;
};

class CoupledChart : public Chart {
public:
    std::vector<Direction> directions;
    std::vector<bool> core, in_palette;
    std::vector<int> core_count;
    int core_used = 0, outside = 0;

    void prepare() {
        std::vector<unsigned> panels(variables);
        for (const auto& formula : formulas)
            if (formula.group < 9)
                for (const auto& [v, coefficient] : formula.terms)
                    panels[v] |= 1U << formula.group;
        core.resize(form_count);
        for (int i = 0; i < form_count; ++i) {
            const auto& formula = formulas[i];
            core[i] = formula.group == 9
                && std::all_of(formula.terms.begin(), formula.terms.end(), [&](const auto& term) {
                    unsigned mask = panels[term.first];
                    return mask && (mask & (mask - 1));
                });
        }

        std::vector<int> inverse(prime);
        for (int i = 1; i < prime; ++i)
            for (int j = 1; j < prime; ++j)
                if (i * j % prime == 1) inverse[i] = j;
        std::vector<std::array<unsigned short, 83>> cancellation(variables * variables);
        for (const auto& formula : formulas) {
            for (std::size_t i = 0; i < formula.terms.size(); ++i) {
                const auto& [first, a] = formula.terms[i];
                for (std::size_t j = i + 1; j < formula.terms.size(); ++j) {
                    const auto& [second, b] = formula.terms[j];
                    assert(first < second);
                    const int ratio = (prime - a) * inverse[b] % prime;
                    ++cancellation[first * variables + second][ratio];
                }
            }
        }
        for (int a = 0; a < variables; ++a) {
            for (int b = a + 1; b < variables; ++b) {
                const auto& tally = cancellation[a * variables + b];
                const auto maximum = std::max_element(tally.begin() + 1, tally.end());
                if (!*maximum) continue;
                const int multiplier = maximum - tally.begin();
                std::vector<int> coefficients(form_count);
                for (const auto& hit : influence[a]) coefficients[hit.form] = hit.coefficient;
                for (const auto& hit : influence[b])
                    coefficients[hit.form] = (coefficients[hit.form] + multiplier * hit.coefficient) % prime;
                Direction move{a, b, multiplier, 0, {}};
                for (int i = 0; i < form_count; ++i)
                    if (coefficients[i]) move.effects.push_back({i, coefficients[i]});
                move.gain = int(std::max(influence[a].size(), influence[b].size())) - int(move.effects.size());
                if (move.gain > 0) directions.push_back(std::move(move));
            }
        }
        std::sort(directions.begin(), directions.end(), [](const auto& a, const auto& b) {
            return std::tuple(-a.gain, a.first, a.second) < std::tuple(-b.gain, b.first, b.second);
        });
        if (directions.size() > 384) directions.resize(384);
        set_coupled(parameters);
    }

    void refresh_palette() {
        std::vector<int> order(prime);
        std::iota(order.begin(), order.end(), 0);
        std::sort(order.begin(), order.end(), [&](int a, int b) {
            return std::pair(-occupancy[9 * prime + a], a) < std::pair(-occupancy[9 * prime + b], b);
        });
        in_palette.assign(prime, false);
        for (int i = 0; i < cap; ++i) in_palette[order[i]] = true;
        outside = 0;
        for (int site = 0; site < prime; ++site)
            if (!in_palette[site]) outside += occupancy[9 * prime + site];
    }

    void set_coupled(const std::vector<int>& proposed) {
        Chart::set(proposed);
        core_count.assign(prime, 0);
        for (int i = 0; i < form_count; ++i)
            if (core[i]) ++core_count[values[i]];
        core_used = std::count_if(core_count.begin(), core_count.end(), [](int n) { return n > 0; });
        refresh_palette();
    }

    void update(int form, int site, int sign) {
        const int group = formulas[form].group;
        adjust(group, site, sign);
        if (core[form]) {
            int& n = core_count[site];
            core_used += (n + sign > 0) - (n > 0);
            n += sign;
        }
        if (group == 9 && !in_palette[site]) outside += sign;
    }

    double score(double weight, double central, double off_palette) const {
        return weight * collisions + bank_score + central * core_used + off_palette * outside;
    }

    double step(const Direction* move, int variable, int amount, double weight, double central,
                double off_palette, bool commit) {
        const auto& changes = move ? move->effects : influence[variable];
        for (const auto& item : changes) {
            const int before = values[item.form], after = (before + amount * item.coefficient) % prime;
            update(item.form, before, -1);
            update(item.form, after, 1);
        }
        const double result = score(weight, central, off_palette);
        if (commit) {
            parameters[variable] = (parameters[variable] + amount) % prime;
            if (move) parameters[move->second] = (parameters[move->second] + amount * move->multiplier) % prime;
            for (const auto& item : changes)
                values[item.form] = (values[item.form] + amount * item.coefficient) % prime;
        } else {
            for (const auto& item : changes) {
                const int before = values[item.form], after = (before + amount * item.coefficient) % prime;
                update(item.form, after, -1);
                update(item.form, before, 1);
            }
        }
        return result;
    }

    void audit(std::mt19937_64& rng) {
        const auto input = parameters;
        for (int trial = 0; trial < 96; ++trial) {
            const Direction* move = (trial & 1) && !directions.empty()
                ? &directions[rng() % directions.size()] : nullptr;
            const int variable = move ? move->first : rng() % variables;
            const int amount = 1 + rng() % (prime - 1);
            const double trial_score = step(move, variable, amount, 2, 1, .2, false);
            const double actual_score = step(move, variable, amount, 2, 1, .2, true);
            assert(std::abs(trial_score - actual_score) < .000001);
            const auto recorded = values;
            const auto counts = occupancy, keep = core_count;
            const int used = core_used, illegal = collisions, count = repertoire;
            set_coupled(parameters);
            assert(recorded == values && counts == occupancy && keep == core_count);
            assert(used == core_used && illegal == collisions && count == repertoire);
        }
        set_coupled(input);
    }
};

int main(int argc, char **argv) {
    assert(argc == 3);
    const double seconds = std::stod(argv[1]);
    std::mt19937_64 rng(std::stoull(argv[2]));
    std::uniform_real_distribution<double> unit(0.0, 1.0);
    const std::clock_t began = std::clock();
    auto cpu = [&]() { return double(std::clock() - began) / CLOCKS_PER_SEC; };
    CoupledChart chart;
    chart.read();
    chart.prepare();
    assert(chart.collisions == 0);
    chart.audit(rng);
    std::cerr << "directions " << chart.directions.size() << " core forms "
              << std::count(chart.core.begin(), chart.core.end(), true)
              << " initial core " << chart.core_used << "\n";
    auto best = chart.parameters;
    auto best_core = best;
    int best_size = chart.repertoire, smallest_core = chart.core_used;
    const int block = 24000;
    const double weights[] = {2, 5, 3, 8};
    const double shared[] = {0, .55, 1.15, .55};
    const double penalty[] = {0, .12, .18, .28};
    long iteration = 0;
    for (; best_size > chart.cap && ((iteration & 15) != 0 || cpu() < seconds); ++iteration) {
        const long stage = iteration / block, offset = iteration % block;
        if (stage && offset == 0) {
            chart.set_coupled(stage % 4 == 2 ? best_core : best);
            for (int k = 0; k < 2 + stage % 7; ++k)
                chart.step(nullptr, rng() % chart.variables, 1 + rng() % (chart.prime - 1), 0, 0, 0, true);
        }
        if (!(offset & 255)) chart.refresh_palette();
        const int mode = stage % 4;
        const double weight = weights[mode], central = shared[mode], off_palette = penalty[mode];
        const double temperature = .82 * (1.0 - double(offset) / block) + .05;
        const Direction* move = !chart.directions.empty() && (rng() & 1)
            ? &chart.directions[rng() % chart.directions.size()] : nullptr;
        const int variable = move ? move->first : chart.pick_variable(rng);
        const double before = chart.score(weight, central, off_palette);
        double lowest = std::numeric_limits<double>::infinity();
        int choice = 0;
        const int tries = (iteration & 15) ? 20 : chart.prime - 1;
        for (int k = 1; k <= tries; ++k) {
            const int d = tries == 20 ? 1 + rng() % (chart.prime - 1) : k;
            const double cost = chart.step(move, variable, d, weight, central, off_palette, false)
                + .00001 * unit(rng);
            if (cost < lowest) {
                lowest = cost;
                choice = d;
            }
        }
        if (lowest <= before + .00002 || unit(rng) < std::exp((before - lowest) / temperature)) {
            chart.step(move, variable, choice, weight, central, off_palette, true);
            if (chart.collisions == 0 && chart.repertoire < best_size) {
                best_size = chart.repertoire;
                best = chart.parameters;
                std::cerr << "legal " << best_size << " at " << cpu() << " CPU seconds\n";
            }
            if (chart.collisions == 0 && chart.core_used < smallest_core) {
                smallest_core = chart.core_used;
                best_core = chart.parameters;
            }
        }
    }
    chart.set_coupled(best);
    assert(chart.collisions == 0 && chart.repertoire == best_size);
    std::cerr << "certifiable core in selected chart " << chart.core_used
              << " smallest core visited on legal chart " << smallest_core << "\n";
    std::cout << best_size << " " << chart.collisions << " " << cpu() << " " << iteration << "\n";
    for (int v : best) std::cout << v << " ";
    std::cout << "\n";
}
