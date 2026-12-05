#include "class_counts.hpp"

#define main prior_euler_screen_main
#include "../../near_class_cycle_screen_20261026.cpp"
#undef main

namespace {

constexpr int draws_per_panel = 4096;
constexpr std::array<double, 3> q{0.01, 0.1, 0.055};

using WeightTable = std::array<std::array<std::array<double, 2>, 2>, 2>;

const WeightTable log_free_emissions = [] {
    WeightTable weights{};
    for (int previous = 0; previous < 2; ++previous) {
        for (int observed = 0; observed < 2; ++observed) {
            for (int topic = 0; topic < 2; ++topic) {
                weights[previous][observed][topic] = class_counts::class_emission(topic, observed, previous);
            }
        }
    }
    return weights;
}();

topic::Rates all_probabilities(const topic::Panel& path, std::size_t start) {
    topic::Rates lower{0.5, 0.5, 0.5}, upper{0.5, 0.5, 0.5};
    int before = topic::group(path[start - 1]);
    for (std::size_t i = start; i < path.size(); ++i) {
        const int group = topic::group(path[i]);
        const auto weights = log_free_emissions[before][group];
        for (std::size_t k = 0; k < q.size(); ++k) {
            const double advance = q[k];
            const double stay = 1 - advance;
            const double new_lower = weights[0] * (stay * lower[k] + advance * upper[k]);
            upper[k] = weights[1] * (stay * upper[k] + advance * lower[k]);
            lower[k] = new_lower;
        }
        before = group;
    }
    for (std::size_t k = 0; k < q.size(); ++k) lower[k] += upper[k];
    return lower;
}

struct Moments {
    topic::Rates sum{};
    topic::Rates squares{};
    void add(const topic::Rates& observation) {
        for (std::size_t k = 0; k < observation.size(); ++k) {
            const double value = observation[k];
            sum[k] += value;
            squares[k] += value * value;
        }
    }
};

struct Totals {
    topic::Rates full{};
    topic::Rates graph{};
    std::array<topic::Rates, 2> half{};
    double min_ess = draws_per_panel;
};

void add_panel(Totals& totals, const topic::Panel& panel, std::mt19937_64& rng,
               bool keep, std::ostream& examples) {
    Euler sampler(topic::Panel(panel.begin() + topic::prefix - 1, panel.end()), topic::palette);
    const auto full = all_probabilities(panel, topic::prefix);
    std::array<Moments, 2> moments;
    if (keep) {
        for (int glyph : panel) examples.put(static_cast<char>(glyph));
    }
    for (int i = 0; i < draws_per_panel; ++i) {
        const auto sampled = sampler.draw(rng);
        moments[i / (draws_per_panel / 2)].add(all_probabilities(sampled, 1));
        if (keep) {
            for (std::size_t j = 1; j < sampled.size(); ++j) examples.put(static_cast<char>(sampled[j]));
        }
    }
    for (std::size_t k = 0; k < full.size(); ++k) {
        const double total = moments[0].sum[k] + moments[1].sum[k];
        const double square = moments[0].squares[k] + moments[1].squares[k];
        totals.min_ess = std::min(totals.min_ess, total * total / square);
        totals.full[k] += std::log(full[k]);
        totals.graph[k] += std::log(total / draws_per_panel);
        for (int j = 0; j < 2; ++j) {
            totals.half[j][k] += std::log(moments[j].sum[k] / (draws_per_panel / 2));
        }
    }
}

double ratio(const topic::Rates& values) {
    return topic::log_mean(values[0], values[1]) - values[2];
}

void run(int arm, int phase, int n, std::ostream& out, std::ostream& examples) {
    constexpr auto time_limit = std::chrono::minutes(50);
    static const auto started = std::chrono::steady_clock::now();
    for (int i = 0; i < n; ++i) {
        auto source = topic::stream(369120541, arm, phase, i);
        auto tie = topic::stream(369120543, arm, phase, i);
        const auto generated = topic::generate(static_cast<topic::Arm>(arm), topic::shared, source);
        Totals totals;
        for (std::size_t j = 0; j < generated.packet.size(); ++j) {
            auto shuffle = topic::stream(369120542, arm, phase * 9 + j, i);
            add_panel(totals, generated.packet[j], shuffle, i < 2, examples);
        }
        const double full = ratio(totals.full);
        const double graph = ratio(totals.graph);
        out << arm << '\t' << phase << '\t' << i << '\t' << generated.assignment.front()
            << '\t' << generated.attempts << '\t' << full << '\t' << graph
            << '\t' << full - graph << '\t' << full - ratio(totals.half[0])
            << '\t' << full - ratio(totals.half[1]) << '\t' << totals.min_ess;
        for (int j = 0; j < 3; ++j) out << '\t' << tie();
        out << '\n';
        if (i % 16 == 15) out.flush();
        if (std::chrono::steady_clock::now() - started > time_limit) {
            throw std::runtime_error("50-minute fiber likelihood budget reached");
        }
    }
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: fiber_likelihood ROWS REPLAY_SELECTED");
        std::ofstream out(argv[1]);
        std::ofstream examples(argv[2], std::ios::binary);
        out << std::setprecision(17);
        out << "arm\tphase\tindex\tcomponent\tattempts\tfull\tgraph\torder\thalf0\thalf1\tmin_ess"
            << "\ttie_full\ttie_graph\ttie_order\n";
        run(topic::fixed, 0, 1024, out, examples);
        run(topic::mixture, 1, 512, out, examples);
        run(topic::fixed, 1, 512, out, examples);
        out.close();
        examples.close();
        if (!out || !examples) throw std::runtime_error("Fiber outputs did not close");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
