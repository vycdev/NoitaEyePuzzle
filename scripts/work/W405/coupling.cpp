#include "likelihood.hpp"

#include <iomanip>
#include <iostream>

namespace {
using namespace pupils;
constexpr auto seed = 405120531;
constexpr std::array<int, 4> flip_numerators{2, 5, 7, 8};

struct CoupledDraw {
    Packet packet;
    int parent;
    std::string assignments;
    int attempts;
};

CoupledDraw simulate(const Packet& head, const Support& known, const Chart& chart,
                     int law, std::mt19937_64& rng) {
    for (int attempt = 1; attempt <= topic::coverage_cap; ++attempt) {
        const int parent = law < 5 ? topic::choose(rng, 2) : law - 5;
        CoupledDraw sample{head, parent, {}, attempt};
        auto present = known;
        for (std::size_t j = 0; j < head.size(); ++j) {
            int assignment = parent;
            if (law < 4 && static_cast<int>(topic::choose(rng, 20)) < flip_numerators[law]) {
                assignment ^= 1;
            }
            sample.assignments.push_back('0' + assignment);
            int state = topic::choose(rng, 2);
            Panel& row = sample.packet[j];
            row.reserve(lengths[j] + 1);
            for (int i = prefix; i <= lengths[j]; ++i) {
                if (i > prefix && static_cast<int>(topic::choose(rng, 200)) < topic::switch_numerators[assignment]) {
                    state ^= 1;
                }
                const int glyph = chart.draw(rng, state, row.back());
                row.push_back(glyph);
                present.set(glyph);
            }
        }
        if (present.all()) return sample;
    }
    throw std::runtime_error("Rate-coupling generation capped");
}

double condition_on_coverage(const Chart& chart, const CoverageSetup& setup, double eps) {
    const int stride = chart.sizes[1] + 1;
    Occupancy at_start((chart.sizes[0] + 1) * stride);
    at_start[setup.present[0] * stride + setup.present[1]] = 1;
    double full = 0;
    for (double slow : {1 - eps, eps}) {
        auto current = at_start;
        for (std::size_t j = 0; j < lengths.size(); ++j) {
            const int width = lengths[j] + 1 - prefix;
            auto a = extend_panel(current, chart, setup.present, setup.anchors[j], width, rates[0]);
            auto b = extend_panel(current, chart, setup.present, setup.anchors[j], width, rates[1]);
            for (std::size_t k = 0; k < current.size(); ++k) current[k] = slow * a[k] + (1 - slow) * b[k];
        }
        full += current.back() / 2;
    }
    return full;
}

Probabilities evaluate(const Packet& word, const Chart& chart, std::array<std::array<double, 2>, 9>& panel_rates) {
    Probabilities total{};
    for (std::size_t j = 0; j < word.size(); ++j) {
        const double a = forward(word[j], chart, rates[0]), b = forward(word[j], chart, rates[1]);
        panel_rates[j] = {a, b};
        total[0] += a;
        total[1] += b;
        total[2] += forward(word[j], chart, rates[2]);
        total[3] += topic::log_mean(a, b);
    }
    return total;
}
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Usage: coupling DIR");
        const std::string work = argv[1];
        const auto heads = load_one(work + "/head.bin", true);
        const auto known = body_support(heads);
        const auto menu = charts(identity());
        std::ofstream scores(work + "/coupling.tsv"), norm(work + "/coupling_coverage.tsv");
        std::ofstream examples(work + "/coupling_examples.bin", std::ios::binary);
        scores << std::setprecision(17) << "phase\ttrue_chart\tlaw\tindex\tparent\tassignments\tattempts";
        norm << std::setprecision(17);
        for (int c = 0; c < 3; ++c) {
            for (const char* stat : {"slow", "fast", "fixed", "independent"}) scores << '\t' << c << '_' << stat;
            const CoverageSetup setup(menu[c], heads, known);
            norm << c;
            for (double n : coverage(menu[c], setup)) norm << '\t' << n;
            for (int num : flip_numerators) norm << '\t' << condition_on_coverage(menu[c], setup, num / 20.0);
            norm << '\n';
        }
        for (int panel = 0; panel < 9; ++panel) scores << "\tp" << panel << "slow\tp" << panel << "fast";
        scores << '\n';
        for (int phase : {6, 7}) {
            for (int chart = 0; chart < 3; ++chart) {
                const int backgrounds = phase == 6 ? 4 : 7;
                const int count = phase == 6 ? 4096 : 2048;
                for (int arm = 0; arm < backgrounds; ++arm) {
                    for (int i = 0; i < count; ++i) {
                        auto rng = topic::stream(seed, 7 * chart + arm, phase, i);
                        const auto draw = simulate(heads, known, menu[chart], arm, rng);
                        if (i < 8) topic::write_packet(examples, draw.packet);
                        scores << phase << '\t' << chart << '\t' << arm << '\t' << i << '\t'
                               << draw.parent << '\t' << draw.assignments << '\t' << draw.attempts;
                        std::array<std::array<double, 2>, 9> actual_panel_rates;
                        for (int c = 0; c < 3; ++c) {
                            std::array<std::array<double, 2>, 9> panel_rates;
                            const auto totals = evaluate(draw.packet, menu[c], panel_rates);
                            for (const auto score : totals) scores << '\t' << score;
                            if (chart == c) actual_panel_rates = panel_rates;
                        }
                        for (const auto& pair : actual_panel_rates) scores << '\t' << pair[0] << '\t' << pair[1];
                        scores << '\n';
                    }
                }
            }
        }
        scores.close();
        norm.close();
        examples.close();
        if (!scores || !norm || !examples) throw std::runtime_error("Failed to save rate coupling results");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
