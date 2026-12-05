#include "likelihood.hpp"

#include <iomanip>
#include <iostream>

namespace {
using namespace pupils;
constexpr auto seed = 405120551;

std::array<double, 2> rate_logp(const Chart& chart, const Panel& row) {
    // At most 112 cells, each emission weight is at least 1/(3*83).
    // Unscaled per-panel probabilities therefore stay in the normal double range.
    std::array<double, 2> a{.5, .5}, b{.5, .5};
    for (std::size_t i = prefix; i < row.size(); ++i) {
        const double e0 = chart.emit_probability(0, row[i], row[i - 1]);
        const double e1 = chart.emit_probability(1, row[i], row[i - 1]);
        for (int k = 0; k < 2; ++k) {
            const double n = e0 * ((1 - rates[k]) * a[k] + rates[k] * b[k]);
            b[k] = e1 * (rates[k] * a[k] + (1 - rates[k]) * b[k]);
            a[k] = n;
        }
    }
    return {std::log(a[0] + b[0]), std::log(a[1] + b[1])};
}

std::array<double, 3> log_terms(const Chart& chart, const Packet& packet) {
    std::array<double, 3> logp{};
    for (const auto& panel : packet) {
        const auto p = rate_logp(chart, panel);
        logp[0] += p[0];
        logp[1] += p[1];
        logp[2] += topic::log_mean(p[0], p[1]);
    }
    return logp;
}
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Usage: power DIR");
        const std::string work = argv[1];
        const auto head = load_one(work + "/head.bin", true);
        const auto known = body_support(head);
        const auto menu = charts(identity());
        std::ofstream out(work + "/power.tsv");
        std::ofstream examples(work + "/power_examples.bin", std::ios::binary);
        out << std::setprecision(17) << "chart\tphase\tindex\tassignment\tattempts\tlog_lr\n";
        for (int c = 0; c < 3; ++c) {
            const CoverageSetup setup(menu[c], head, known);
            const auto cover = coverage(menu[c], setup);
            const double adjustment = std::log(cover[3]) - std::log((cover[0] + cover[1]) / 2);
            for (int phase : {10, 11}) {
                const int count = phase == 10 ? 262144 : 65536;
                const Law law = phase == 10 ? shared : independent;
                for (int i = 0; i < count; ++i) {
                    auto rng = topic::stream(seed, 4 * c + i / 65536, phase, i % 65536);
                    const auto draw = generate(head, known, menu[c], law, rng);
                    const auto logp = log_terms(menu[c], draw.packet);
                    const double ratio = topic::log_mean(logp[0], logp[1]) - logp[2] + adjustment;
                    if (i < 32 || draw.attempts > 1) topic::write_packet(examples, draw.packet);
                    std::string assignment;
                    for (int assigned : draw.assignments) assignment.push_back('0' + assigned);
                    out << c << '\t' << phase << '\t' << i << '\t' << assignment << '\t' << draw.attempts
                        << '\t' << ratio << '\n';
                }
            }
        }
        out.close();
        examples.close();
        if (!out || !examples) throw std::runtime_error("Failed to save power ceiling samples");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
