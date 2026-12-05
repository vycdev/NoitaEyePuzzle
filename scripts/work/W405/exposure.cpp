#include "likelihood.hpp"

#include <iomanip>
#include <iostream>

namespace {
using namespace pupils;
constexpr auto seed = 405120521;

struct Geometry {
    std::vector<const Panel*> heads;
    std::vector<int> widths;
    int exposure = 0;

    Geometry(const Packet& base, int id) {
        const int dose = id < 2 ? 2 : 4;
        const int copies = id % 2 ? dose : 1;
        for (int k = 0; k < copies; ++k) {
            for (std::size_t j = 0; j < base.size(); ++j) {
                heads.push_back(&base[j]);
                const int width = (lengths[j] + 1 - prefix) * (id % 2 ? 1 : dose);
                widths.push_back(width);
                exposure += width;
            }
        }
    }
};

struct Sample {
    std::vector<Panel> panels;
    std::string assignments;
    int attempts;
};

Sample draw(const Geometry& layout, const Support& known, const Chart& chart,
            Law law, std::mt19937_64& rng) {
    for (int attempt = 1; attempt <= topic::coverage_cap; ++attempt) {
        Sample sample{{}, {}, attempt};
        auto present = known;
        const int common = law == shared ? topic::choose(rng, 2) : 2;
        for (std::size_t j = 0; j < layout.heads.size(); ++j) {
            Panel panel = *layout.heads[j];
            panel.reserve(panel.size() + layout.widths[j]);
            const int assigned = law == equal_weight ? -1 : (law == independent ? topic::choose(rng, 2) : common);
            sample.assignments.push_back('1' + assigned);
            if (assigned == -1) {
                for (int i = 0; i < layout.widths[j]; ++i) {
                    const int glyph = chart.draw(rng, -1, panel.back());
                    panel.push_back(glyph);
                    present.set(glyph);
                }
            } else {
                int state = topic::choose(rng, 2);
                for (int i = 0; i < layout.widths[j]; ++i) {
                    if (i && static_cast<int>(topic::choose(rng, 200)) < topic::switch_numerators[assigned]) state ^= 1;
                    const int glyph = chart.draw(rng, state, panel.back());
                    panel.push_back(glyph);
                    present.set(glyph);
                }
            }
            sample.panels.push_back(std::move(panel));
        }
        if (present.all()) return sample;
    }
    throw std::runtime_error("Exposure generation capped");
}

Probabilities law_logp(const Chart& chart, const Sample& sample) {
    Probabilities total{};
    for (const auto& panel : sample.panels) {
        const double a = forward(panel, chart, rates[0]), b = forward(panel, chart, rates[1]);
        total[0] += a;
        total[1] += b;
        total[2] += forward(panel, chart, rates[2]);
        total[3] += topic::log_mean(a, b);
    }
    return total;
}

Probabilities support_prob(const Geometry& geometry, const Chart& chart, const Support& known) {
    Count counts{};
    for (int g = 0; g < palette; ++g) if (known[g]) ++counts[chart.group[g]];
    const int stride = chart.sizes[1] + 1;
    Occupancy initial((chart.sizes[0] + 1) * stride);
    initial[counts[0] * stride + counts[1]] = 1.0;
    Probabilities results{};
    for (int law = 0; law < 4; ++law) {
        auto occupancy = initial;
        for (std::size_t j = 0; j < geometry.heads.size(); ++j) {
            const int anchor = chart.group[geometry.heads[j]->back()];
            const int width = geometry.widths[j];
            if (law == 3) {
                auto low = extend_panel(occupancy, chart, counts, anchor, width, rates[0]);
                auto high = extend_panel(occupancy, chart, counts, anchor, width, rates[1]);
                for (std::size_t k = 0; k < occupancy.size(); ++k) occupancy[k] = (low[k] + high[k]) / 2;
            } else {
                occupancy = extend_panel(occupancy, chart, counts, anchor, width, rates[law]);
            }
        }
        results[law] = occupancy.back();
    }
    return results;
}

long double uniform_support(int known, int exposure) {
    std::array<long double, palette + 1> p{};
    p[known] = 1;
    for (int i = 0; i < exposure; ++i) {
        for (int n = palette; n > known; --n) p[n] = ((n - 1) * p[n] + (palette - n + 1) * p[n - 1]) / 82;
        p[known] *= (known - 1) / 82.0L;
    }
    return p.back();
}

void run(int id, const std::string& base, const Packet& head, const Support& known) {
    const auto menu = charts(identity());
    const Geometry geometry(head, id);
    std::ofstream scores(base + ".tsv"), support(base + "_coverage.tsv");
    std::ofstream examples(base + "_examples.bin", std::ios::binary);
    support << std::setprecision(17);
    for (int c = 0; c < 3; ++c) {
        support << c;
        for (const double p : support_prob(geometry, menu[c], known)) support << '\t' << p;
        support << '\n';
    }
    support << "equal\t" << uniform_support(static_cast<int>(known.count()), geometry.exposure) << '\n';
    scores << std::setprecision(17) << "phase\ttrue_chart\tlaw\tindex\tassignment_plus_one\tattempts";
    for (int chart = 0; chart < 3; ++chart) {
        for (const char* stat : {"slow", "fast", "fixed", "independent"}) scores << '\t' << chart << '_' << stat;
    }
    scores << '\n';
    for (int phase : {4, 5}) {
        for (int chart = 0; chart < 3; ++chart) {
            for (Law arm : {fixed, independent, shared, equal_weight}) {
                if (phase == 4 && arm == shared) continue;
                const int count = phase == 4 ? 2048 : 1024;
                for (int i = 0; i < count; ++i) {
                    auto rng = topic::stream(seed, 16 * id + 4 * chart + arm, phase, i);
                    const auto sample = draw(geometry, known, menu[chart], arm, rng);
                    if (i < 8 || sample.attempts > 1) {
                        for (const auto& panel : sample.panels) {
                            for (int glyph : panel) examples.put(static_cast<char>(glyph));
                        }
                    }
                    scores << phase << '\t' << chart << '\t' << arm << '\t' << i << '\t'
                           << sample.assignments << '\t' << sample.attempts;
                    for (const auto& classifier : menu) {
                        for (double value : law_logp(classifier, sample)) scores << '\t' << value;
                    }
                    scores << '\n';
                }
            }
        }
    }
    scores.close();
    support.close();
    examples.close();
    if (!scores || !support || !examples) throw std::runtime_error("Failed to save exposure result");
}
}

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: exposure ID DIR");
        const int id = std::stoi(argv[1]);
        if (id < 0 || id >= 4) throw std::runtime_error("Invalid exposure geometry");
        const std::string base = argv[2];
        const auto heads = load_one(base + "/head.bin", true);
        run(id, base + "/exposure" + std::to_string(id), heads, body_support(heads));
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
