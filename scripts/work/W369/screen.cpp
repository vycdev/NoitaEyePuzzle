#include "model.hpp"

#define main prior_euler_screen_main
#include "../../near_class_cycle_screen_20261026.cpp"
#undef main

namespace {

constexpr int calibration = 32;
constexpr int held_out = 64;
constexpr int surrogate_count = 199;
constexpr std::uint64_t source_seed = 369120503;
constexpr std::uint64_t shuffle_seed = 369120504;

int longest_repeat(const topic::Packet& packet) {
    int longest = 0;
    for (const auto& panel : packet) {
        std::array<std::vector<std::size_t>, topic::palette> positions;
        for (std::size_t right = topic::prefix; right < panel.size(); ++right) {
            auto& occurrences = positions[panel[right]];
            for (std::size_t left : occurrences) {
                const std::size_t limit = std::min(right - left, panel.size() - right);
                if (limit <= static_cast<std::size_t>(longest)) continue;
                std::size_t matched = 1;
                while (matched < limit && panel[left + matched] == panel[right + matched]) ++matched;
                longest = std::max(longest, static_cast<int>(matched));
            }
            occurrences.push_back(right);
        }
    }
    return longest;
}

topic::Packet surrogate(const topic::Packet& parent, std::vector<Euler>& graphs, std::mt19937_64& rng) {
    topic::Packet sample = parent;
    for (std::size_t j = 0; j < sample.size(); ++j) {
        const auto trail = graphs[j].draw(rng);
        std::copy(trail.begin(), trail.end(), sample[j].begin() + topic::prefix - 1);
    }
    return sample;
}

void score(const topic::Draw& draw, std::mt19937_64& rng, std::ostream& rows, std::ostream& packets) {
    const auto& parent = draw.packet;
    topic::write_packet(packets, parent);
    std::vector<Euler> graphs;
    for (const auto& panel : parent) {
        graphs.emplace_back(topic::Panel(panel.begin() + topic::prefix - 1, panel.end()), topic::palette);
    }

    const int observed = longest_repeat(parent);
    const auto scores = topic::combine(topic::log_probabilities(parent));
    int larger = 0, ties = 0, movement = 0, maximum = observed, at_maximum = 1;
    for (int b = 0; b < surrogate_count; ++b) {
        const auto sample = surrogate(parent, graphs, rng);
        topic::write_packet(packets, sample);
        const int repeat = longest_repeat(sample);
        larger += repeat > observed;
        ties += repeat == observed;
        if (repeat > maximum) {
            maximum = repeat;
            at_maximum = 0;
        }
        at_maximum += repeat == maximum;
        for (std::size_t j = 0; j < sample.size(); ++j) {
            for (std::size_t i = topic::prefix; i < sample[j].size(); ++i) {
                movement += sample[j][i] != parent[j][i];
            }
        }
    }
    rows << '\t' << draw.assignment.front() << '\t' << draw.attempts << '\t' << observed
        << '\t' << larger << '\t' << ties << '\t' << maximum << '\t' << at_maximum << '\t' << movement
        << '\t' << scores.total[0] << '\t' << scores.total[1] << '\t' << scores.total[2]
        << '\t' << scores.score() << '\n';
    if (!rows) throw std::runtime_error("Result row write failed");
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: screen PACKETS.bin ROWS.tsv");
        std::ofstream packets(argv[1], std::ios::binary);
        std::ofstream rows(argv[2]);
        rows << std::setprecision(17);
        rows << "arm\tphase\tindex\tcomponent\tattempts\trepeat\tlarger\tties\tmax_repeat\tat_max"
             << "\tmoved_cells\tlog_p_slow\tlog_p_fast\tlog_p_fixed\tlog_lr\n";
        for (int arm = topic::mixture; arm <= topic::iid; ++arm) {
            for (int phase = 0; phase <= 1; ++phase) {
                const int size = phase == 0 ? calibration : held_out;
                for (int index = 0; index < size; ++index) {
                    auto source = topic::stream(source_seed, arm, phase, index);
                    auto shuffles = topic::stream(shuffle_seed, arm, phase, index);
                    rows << arm << '\t' << phase << '\t' << index;
                    score(topic::generate(static_cast<topic::Arm>(arm), topic::shared, source),
                          shuffles, rows, packets);
                }
            }
        }
        packets.close();
        rows.close();
        if (!packets || !rows) throw std::runtime_error("Output close failed");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
