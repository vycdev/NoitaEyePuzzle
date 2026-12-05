#include "model.hpp"

#define main prior_euler_screen_main
#include "../../near_class_cycle_screen_20261026.cpp"
#undef main

namespace {

constexpr int references = 199;
constexpr int calibration = 1024;
constexpr int held_out = 512;

using Ordinal = std::array<std::int64_t, 3>;
using GroupMatrix = std::array<std::array<std::array<std::array<double, 2>, 2>, 2>, 3>;

// Grouping is lossless for the likelihood ratio. We keep the probabilities
// of emitting the specific rank here and postpone logarithms until panel ends.
GroupMatrix emission_table() {
    GroupMatrix table{};
    for (std::size_t k = 0; k < topic::rates.size(); ++k) {
        for (int previous = 0; previous < 2; ++previous) {
            for (int observed = 0; observed < 2; ++observed) {
                for (int state = 0; state < 2; ++state) {
                    const int glyph = observed == 0 ? 1 : 42;
                    const int prior = previous == 0 ? 2 : 43;
                    table[k][previous][observed][state] = topic::emission_probability(state, glyph, prior);
                }
            }
        }
    }
    return table;
}

double fast_ratio(const topic::Packet& packet) {
    static const auto emissions = emission_table();
    topic::Rates total{};
    for (const auto& panel : packet) {
        std::array<double, 3> first{0.5, 0.5, 0.5}, second{0.5, 0.5, 0.5};
        int previous = 1;
        for (std::size_t i = topic::prefix; i < panel.size(); ++i) {
            const int observed = topic::group(panel[i]);
            for (std::size_t k = 0; k < topic::rates.size(); ++k) {
                const double change = topic::rates[k];
                const double keep = 1.0 - change;
                const auto& weight = emissions[k][previous][observed];
                const double first_next = (keep * first[k] + change * second[k]) * weight[0];
                second[k] = (keep * second[k] + change * first[k]) * weight[1];
                first[k] = first_next;
            }
            previous = observed;
        }
        for (std::size_t k = 0; k < total.size(); ++k) total[k] += std::log(first[k] + second[k]);
    }
    return topic::log_mean(total[0], total[1]) - total[2];
}

std::pair<int, int> repeats(const topic::Packet& packet) {
    int longest = 0, abundance = 0;
    for (const auto& panel : packet) {
        std::array<int, topic::palette> last;
        last.fill(-1);
        std::array<int, 137> previous{};
        for (int right = topic::prefix; right < static_cast<int>(panel.size()); ++right) {
            const int glyph = panel[right];
            for (int left = last[glyph]; left >= 0; left = previous[left]) {
                const int limit = std::min(right - left, static_cast<int>(panel.size()) - right);
                int matched = 1;
                while (matched < limit && panel[left + matched] == panel[right + matched]) ++matched;
                longest = std::max(longest, matched);
                abundance += std::min(matched, 4) - 1;
            }
            previous[right] = last[glyph];
            last[glyph] = right;
        }
    }
    return {longest, abundance};
}

Ordinal ordinal(const topic::Packet& packet, double score) {
    const auto [longest, abundance] = repeats(packet);
    return {std::llround(score * 1.0e9), longest, abundance};
}

struct Rank {
    int greater = 0;
    int equal = 0;
    void tally(std::int64_t actual, std::int64_t reference) {
        greater += reference > actual;
        equal += reference == actual;
    }
    void write(std::ostream& out, std::mt19937_64& rng) const {
        out << '\t' << greater << '\t' << equal << '\t' << (1 + greater + topic::choose(rng, 1 + equal));
    }
};

void run_packet(int arm, int phase, int index, std::ostream& table,
                std::ostream& parents, std::ostream& selected) {
    auto source = topic::stream(369120511, arm, phase, index);
    auto shuffle_rng = topic::stream(369120512, arm, phase, index);
    auto inner_ties = topic::stream(369120513, arm, phase, index);
    auto outer_ties = topic::stream(369120514, arm, phase, index);

    const auto draw = topic::generate(static_cast<topic::Arm>(arm), topic::shared, source);
    const auto& parent = draw.packet;
    topic::write_packet(parents, parent);
    const bool keep_references = index < 4;
    const bool get_pseudo = arm == topic::fixed && phase == 1;
    const double forward = fast_ratio(parent);
    if (std::abs(forward - topic::combine(topic::log_probabilities(parent)).score()) > 1e-10) {
        throw std::runtime_error("Fast likelihood disagrees with primary forward");
    }
    const auto observed = ordinal(parent, forward);
    std::vector<Euler> graphs;
    for (const auto& panel : parent) {
        graphs.emplace_back(topic::Panel(panel.begin() + topic::prefix - 1, panel.end()), topic::palette);
    }

    auto draw_reference = [&]() {
        auto packet = parent;
        for (std::size_t j = 0; j < packet.size(); ++j) {
            const auto trail = graphs[j].draw(shuffle_rng);
            std::copy(trail.begin(), trail.end(), packet[j].begin() + topic::prefix - 1);
        }
        if (keep_references) topic::write_packet(selected, packet);
        return ordinal(packet, fast_ratio(packet));
    };

    std::array<Rank, 3> ordinary, pseudo;
    const Ordinal alternate = get_pseudo ? draw_reference() : Ordinal{};
    for (int b = 0; b < references; ++b) {
        const auto candidate = draw_reference();
        for (std::size_t k = 0; k < observed.size(); ++k) {
            ordinary[k].tally(observed[k], candidate[k]);
            if (get_pseudo) pseudo[k].tally(alternate[k], candidate[k]);
        }
    }

    table << arm << '\t' << phase << '\t' << index << '\t' << draw.assignment.front()
          << '\t' << draw.attempts << '\t' << forward;
    for (const auto v : observed) table << '\t' << v;
    for (const auto& rank : ordinary) rank.write(table, inner_ties);
    for (const auto& rank : pseudo) {
        if (get_pseudo) rank.write(table, inner_ties);
        else table << "\t-1\t-1\t-1";
    }
    for (int i = 0; i < 4; ++i) table << '\t' << outer_ties();
    table << '\n';
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 4) throw std::runtime_error("Usage: equal_size TABLE PARENTS SELECTED_REFERENCES");
        std::ofstream table(argv[1]);
        std::ofstream parents(argv[2], std::ios::binary);
        std::ofstream selected(argv[3], std::ios::binary);
        table << std::setprecision(17);
        table << "arm\tphase\tindex\tcomponent\tattempts\tforward\trounded\tlongest\tabundance";
        for (const std::string source : {"parent", "pseudo"}) {
            for (const std::string metric : {"in_fiber", "longest", "abundance"}) {
                for (const std::string value : {"greater", "equal", "rank"}) {
                    table << '\t' << source << '_' << metric << '_' << value;
                }
            }
        }
        for (const std::string metric : {"forward", "in_fiber", "longest", "abundance"}) table << "\ttie_" << metric;
        table << '\n';
        for (int i = 0; i < calibration; ++i) run_packet(topic::fixed, 0, i, table, parents, selected);
        for (int arm = topic::mixture; arm <= topic::iid; ++arm) {
            for (int i = 0; i < held_out; ++i) run_packet(arm, 1, i, table, parents, selected);
        }
        table.close();
        parents.close();
        selected.close();
        if (!table || !parents || !selected) throw std::runtime_error("Follow-up close failed");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
