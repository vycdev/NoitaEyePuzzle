#include "class_counts.hpp"

#include <fstream>
#include <iomanip>
#include <iostream>

namespace {

using Counts = std::array<class_counts::CountLaw, 4>;

void score(const topic::Draw& draw, const Counts& tables, std::mt19937_64& rng, std::ostream& out) {
    topic::PanelScores full{}, counts{};
    for (std::size_t j = 0; j < draw.packet.size(); ++j) {
        const auto& panel = draw.packet[j];
        const auto tally = class_counts::transitions(panel);
        const int length = panel.size() - topic::prefix;
        const int lower = tally[0][0] + tally[1][0];
        const int changes = tally[0][1] + tally[1][0];
        const double rank_log = class_counts::rank_probability_given_classes(tally);
        for (std::size_t k = 0; k < topic::rates.size(); ++k) {
            const double rate = topic::rates[k];
            const double grouped = std::log(class_counts::class_path(panel, rate));
            if (std::abs(grouped + rank_log - topic::forward(panel, rate)) > 1e-10) {
                throw std::runtime_error("Full class vs. glyph path parity failed");
            }
            const double count_probability = tables[k].probability(length, lower, changes);
            if (count_probability <= 0) throw std::runtime_error("Observed class tally missing");
            full[j][k] = grouped;
            counts[j][k] = std::log(count_probability);
        }
    }
    const auto full_lr = topic::combine(full).score();
    const auto counts_lr = topic::combine(counts).score();
    out << '\t' << draw.assignment.front() << '\t' << draw.attempts << '\t'
        << full_lr << '\t' << counts_lr << '\t' << full_lr - counts_lr;
    for (int k = 0; k < 3; ++k) out << '\t' << rng();
    out << '\n';
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: count_screen SCORES COVERAGE");
        std::ofstream out(argv[1]);
        std::ofstream coverage(argv[2]);
        out << std::setprecision(17);
        coverage << std::setprecision(17);
        const Counts tables{
            class_counts::CountLaw(topic::rates[0], false),
            class_counts::CountLaw(topic::rates[1], false),
            class_counts::CountLaw(topic::rates[2], false),
            class_counts::CountLaw(0, true)
        };
        for (std::size_t k = 0; k < tables.size(); ++k) {
            const bool iid = k == 3;
            const double rate = iid ? 0 : topic::rates[k];
            class_counts::check_count_law(tables[k], rate, iid);
            coverage << k << '\t' << class_counts::occupancy_coverage(rate, iid) << '\n';
        }
        out << "arm\tphase\tindex\tcomponent\tattempts\tfull\tcounts\tremainder\ttie_full\ttie_counts\ttie_remainder\n";
        const auto run = [&](int arm, int phase, int n) {
            for (int i = 0; i < n; ++i) {
                auto source = topic::stream(369120521, arm, phase, i);
                auto ties = topic::stream(369120522, arm, phase, i);
                out << arm << '\t' << phase << '\t' << i;
                score(topic::generate(static_cast<topic::Arm>(arm), topic::shared, source), tables, ties, out);
            }
        };
        run(topic::fixed, 0, 1024);
        for (int arm = topic::mixture; arm <= topic::iid; ++arm) run(arm, 1, 512);
        out.close();
        coverage.close();
        if (!out || !coverage) throw std::runtime_error("Count screen close failed");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
