#include "class_counts.hpp"

#include <fstream>
#include <iomanip>
#include <iostream>

namespace {

double independent_coverage() {
    class_counts::Occupancy current{};
    current[12][12] = 1.0;
    for (const int len : topic::body_lengths) {
        const auto slow = class_counts::extend(current, len - topic::head_length, topic::rates[0], false);
        const auto fast = class_counts::extend(current, len - topic::head_length, topic::rates[1], false);
        for (std::size_t l = 0; l < current.size(); ++l) {
            for (std::size_t u = 0; u < current[l].size(); ++u) {
                current[l][u] = (slow[l][u] + fast[l][u]) / 2;
            }
        }
    }
    return current[41][42];
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 4) throw std::runtime_error("Usage: specificity SCORES REPLAY_SELECTED COVERAGE");
        std::ofstream out(argv[1]);
        std::ofstream replay(argv[2], std::ios::binary);
        std::ofstream coverage(argv[3]);
        out << std::setprecision(17);
        coverage << std::setprecision(17) << independent_coverage() << '\n';
        out << "arm\tphase\tindex\tcomponent\tcoverage_attempts\tlog_slow\tlog_fast\tlog_fixed\t"
            << "log_independent\tlog_iid\ttie_fixed\ttie_broad\n";
        const auto run = [&](int arm, int phase, int n) {
            for (int i = 0; i < n; ++i) {
                auto source = topic::stream(369120531, arm, phase, i);
                auto score_ties = topic::stream(369120532, arm, phase, i);
                const auto grouping = arm == 3 ? topic::per_panel : topic::shared;
                const auto generator = arm == 3 ? topic::mixture : static_cast<topic::Arm>(arm);
                const auto draw = topic::generate(generator, grouping, source);
                const auto l = topic::combine(topic::log_probabilities(draw.packet));
                if (i < 16) topic::write_packet(replay, draw.packet);
                out << arm << '\t' << phase << '\t' << i << '\t' << draw.assignment.front() << '\t'
                    << draw.attempts << '\t' << l.total[0] << '\t' << l.total[1] << '\t' << l.total[2] << '\t'
                    << l.independent_logp << '\t' << l.iid_logp << '\t' << score_ties() << '\t' << score_ties() << '\n';
            }
        };
        for (int arm = 1; arm <= 3; ++arm) run(arm, 0, 2048);
        for (int arm = 0; arm <= 3; ++arm) run(arm, 1, 1024);
        out.close();
        replay.close();
        coverage.close();
        if (!out || !replay || !coverage) throw std::runtime_error("Specificity outputs did not close");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
