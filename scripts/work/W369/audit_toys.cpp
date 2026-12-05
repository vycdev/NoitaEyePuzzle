#include "model.hpp"

#define main prior_euler_screen_main
#include "../../near_class_cycle_screen_20261026.cpp"
#undef main

namespace {

long double sum_hidden_paths(const topic::Panel& panel, int rate_numerator) {
    const std::size_t count = panel.size() - topic::prefix;
    long double probability = 0;
    for (unsigned path = 0; path < (1U << count); ++path) {
        long double term = 0.5L;
        for (std::size_t i = 0; i < count; ++i) {
            const unsigned state = (path >> i) & 1;
            const int pos = topic::prefix + i;
            // Directly sum all 82 legal weights rather than use half-size arithmetic.
            int total = 0, actual = 0;
            for (int glyph = 0; glyph < 83; ++glyph) {
                if (glyph == panel[pos - 1]) continue;
                const int mass = state == static_cast<unsigned>(glyph / 41 > 0) ? 3 : 1;
                total += mass;
                if (glyph == panel[pos]) actual = mass;
            }
            term *= static_cast<long double>(actual) / total;
            if (i > 0) {
                const bool flips = ((path >> (i - 1)) & 1) != state;
                term *= (flips ? rate_numerator : 200 - rate_numerator) / 200.0L;
            }
        }
        probability += term;
    }
    return probability;
}

int check_explicit_paths() {
    // All no-double words through length 6 on these four concrete ranks.
    const std::array<int, 4> ranks{0, 40, 41, 82};
    topic::Panel panel(topic::prefix, 52);
    int checked = 0;
    const auto visit = [&](const auto& self) -> void {
        if (panel.size() > topic::prefix) {
            for (std::size_t k = 0; k < topic::rates.size(); ++k) {
                const auto exact = sum_hidden_paths(panel, topic::switch_numerators[k]);
                if (std::abs(std::log(exact) - topic::forward(panel, topic::rates[k])) > 2e-12L) {
                    throw std::runtime_error("Explicit hidden path replay failed");
                }
                ++checked;
            }
        }
        if (panel.size() == topic::prefix + 6) return;
        for (int rank : ranks) {
            if (panel.back() == rank) continue;
            panel.push_back(rank);
            self(self);
            panel.pop_back();
        }
    };
    visit(visit);
    return checked;
}

using Trail = std::vector<int>;

std::set<Trail> enumerate_distinct_trails(const Trail& original, int alphabet) {
    std::vector<int> counts(alphabet * alphabet);
    for (std::size_t j = 1; j < original.size(); ++j) {
        ++counts[original[j - 1] * alphabet + original[j]];
    }
    std::set<Trail> paths;
    Trail current{original.front()};
    const auto visit = [&](const auto& self) -> void {
        if (current.size() == original.size()) {
            if (current.back() != original.back()) throw std::runtime_error("Inconsistent terminal vertex");
            paths.insert(current);
            return;
        }
        const int from = current.back();
        for (int to = 0; to < alphabet; ++to) {
            auto& available = counts[from * alphabet + to];
            if (available == 0) continue;
            --available;
            current.push_back(to);
            self(self);
            current.pop_back();
            ++available;
        }
    };
    visit(visit);
    return paths;
}

void check_fibers() {
    const std::vector<Trail> examples{
        {0, 1, 2, 0, 2, 1, 0},
        {0, 1, 0, 1, 2, 1, 0, 2, 1},
        {0, 2, 0, 2, 1, 0, 2, 3, 0, 1, 2},
        {1, 2, 3, 1, 2, 1, 3, 0, 2, 0, 2, 3},
        {0, 1, 0, 2},
        {3, 2, 1, 0},
        {0, 0, 1, 1, 0, 1, 2, 1, 2},
        {1, 2, 1, 2, 1, 2, 1}
    };
    constexpr int draws = 20000;
    auto rng = topic::stream(369120505, 0, 0, 0);
    int outcomes = 0;
    double max_error = 0.0;
    const double limit = 0.018;
    std::cout << "case\tfiber_size\tdraws\tmax_absolute_error\n";
    for (std::size_t i = 0; i < examples.size(); ++i) {
        const auto legal = enumerate_distinct_trails(examples[i], 4);
        Euler sampler(examples[i], 4);
        std::map<Trail, int> empirical;
        for (int b = 0; b < draws; ++b) {
            auto simulated = sampler.draw(rng);
            if (!legal.count(simulated)) throw std::runtime_error("Trail outside finite fiber");
            ++empirical[simulated];
        }
        double error = 0;
        for (const Trail& trail : legal) {
            error = std::max(error, std::abs(static_cast<double>(empirical[trail]) / draws - 1.0 / legal.size()));
        }
        if (error > limit || empirical.size() != legal.size()) throw std::runtime_error("Uneven toy fiber");
        std::cout << i << '\t' << legal.size() << '\t' << draws << '\t' << error << '\n';
        max_error = std::max(max_error, error);
        outcomes += legal.size();
    }
    std::cerr << "Outcomes=" << outcomes << " max_error=" << max_error << " frozen_limit=" << limit << "\n";
}

}  // namespace

int main() {
    try {
        std::cerr << "Explicit likelihood comparisons=" << check_explicit_paths() << "\n";
        check_fibers();
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
