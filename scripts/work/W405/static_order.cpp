#include "likelihood.hpp"

#include <iomanip>
#include <iostream>

namespace {
using namespace pupils;
constexpr auto source_seed = 405120561;
constexpr auto null_seed = 405120562;

using Tickets = std::array<std::array<std::vector<int>, palette>, lengths.size()>;

Tickets build_tickets(const Chart& true_chart) {
    Tickets result;
    for (std::size_t j = 0; j < lengths.size(); ++j) {
        for (int previous = 0; previous < palette; ++previous) {
            for (int glyph = 0; glyph < palette; ++glyph) {
                if (glyph == previous) continue;
                const int bias = true_chart.group[glyph] == static_cast<int>(j % 2) ? 2 : 0;
                const int repetitions = 1 + (glyph + 2 * static_cast<int>(j)) % 5 + bias;
                for (int k = 0; k < repetitions; ++k) result[j][previous].push_back(glyph);
            }
        }
    }
    return result;
}

Draw draw_static(const Packet& head, const Support& known, const Tickets& tickets, std::mt19937_64& rng) {
    for (int attempt = 1; attempt <= topic::coverage_cap; ++attempt) {
        Draw draw{head, {}, attempt};
        draw.assignments.fill(-1);
        auto present = known;
        for (std::size_t j = 0; j < head.size(); ++j) {
            Panel& row = draw.packet[j];
            for (int i = prefix; i <= lengths[j]; ++i) {
                const auto& options = tickets[j][row.back()];
                const int glyph = options[topic::choose(rng, static_cast<unsigned>(options.size()))];
                row.push_back(glyph);
                present.set(glyph);
            }
        }
        if (present.all()) return draw;
    }
    throw std::runtime_error("Static generation capped");
}

struct Permuted {
    Packet packet;
    int proposals = 0;
    int movement = 0;
};

Permuted order_null(const Packet& parent, std::mt19937_64& rng) {
    Permuted draw;
    for (std::size_t j = 0; j < parent.size(); ++j) {
        const auto& word = parent[j];
        auto& row = draw.packet[j];
        bool accepted = false;
        for (int attempt = 1; attempt <= topic::coverage_cap && !accepted; ++attempt) {
            row = word;
            ++draw.proposals;
            for (int i = static_cast<int>(row.size()) - 2; i > prefix; --i) {
                const int other = prefix + topic::choose(rng, i - prefix + 1);
                std::swap(row[i], row[other]);
            }
            accepted = std::adjacent_find(row.begin() + prefix - 1, row.end()) == row.end();
        }
        if (!accepted) throw std::runtime_error("Conditional order generation capped");
        if (!std::equal(row.begin(), row.begin() + prefix, word.begin()) || row.back() != word.back()) {
            throw std::runtime_error("Conditional order changed an anchor or endpoint");
        }
        std::array<int, palette> differences{};
        for (std::size_t i = prefix; i < row.size(); ++i) {
            ++differences[row[i]];
            --differences[word[i]];
            draw.movement += row[i] != word[i];
        }
        if (std::any_of(differences.begin(), differences.end(), [](int n) { return n != 0; })) {
            throw std::runtime_error("Conditional order changed the suffix histogram");
        }
    }
    return draw;
}

double log_average(const std::array<double, 3>& values) {
    const double center = *std::max_element(values.begin(), values.end());
    double total = 0;
    for (double v : values) total += std::exp(v - center);
    return center + std::log(total / values.size());
}

struct ScoreMenu {
    const std::array<Chart, 3> chart = charts(identity());
    std::array<Probabilities, 3> normalizers;
    double equal;

    ScoreMenu(const Packet& head, const Support& support) {
        for (int c = 0; c < 3; ++c) normalizers[c] = coverage(chart[c], CoverageSetup(chart[c], head, support));
        int exposure = 0;
        for (int n : lengths) exposure += n + 1 - prefix;
        // Independent occupancy for the uniform no-double law.
        const int known = static_cast<int>(support.count());
        std::array<double, palette + 1> counts{};
        counts[known] = 1;
        for (int step = 0; step < exposure; ++step) {
            for (int n = palette; n > known; --n) counts[n] = ((n - 1) * counts[n] + (palette - n + 1) * counts[n - 1]) / 82;
            counts[known] *= (known - 1) / 82.0;
        }
        equal = -exposure * std::log(82.) - std::log(counts.back());
    }

    std::array<double, 2> score(const Packet& packet) const {
        std::array<double, 3> common, homogeneous, variable;
        for (int c = 0; c < 3; ++c) {
            const auto logs = log_probabilities(packet, chart[c]);
            const auto norm = normalizers[c];
            common[c] = topic::log_mean(logs[0], logs[1]) - std::log((norm[0] + norm[1]) / 2);
            homogeneous[c] = logs[2] - std::log(norm[2]);
            variable[c] = logs[3] - std::log(norm[3]);
        }
        const double shared_score = log_average(common);
        return {shared_score, shared_score - std::max({log_average(homogeneous), log_average(variable), equal})};
    }
};

void line(std::ostream& out, int arm, int i, int draw, int proposals, int moved,
          const std::string& rates, const std::array<double, 2>& scores) {
    out << arm << '\t' << i << '\t' << draw << '\t' << proposals << '\t' << moved << '\t' << rates
        << '\t' << scores[0] << '\t' << scores[1] << '\n';
}
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Usage: static_order DIR");
        const std::string work = argv[1];
        const auto head = load_one(work + "/head.bin", true);
        const auto support = body_support(head);
        const ScoreMenu score(head, support);
        const std::array tickets{build_tickets(score.chart[0]), build_tickets(score.chart[1]), build_tickets(score.chart[2])};
        std::ofstream out(work + "/static_order.tsv");
        std::ofstream examples(work + "/static_examples.bin", std::ios::binary);
        out << std::setprecision(17) << "arm\tindex\tdraw\tproposals\tmovement\tassignments\tshared\tguarded\n";
        for (int arm = 0; arm < 4; ++arm) {
            for (int i = 0; i < 256; ++i) {
                auto source = topic::stream(source_seed, arm, 12, i);
                const int c = i % 3;
                const auto parent = arm == 3 ? draw_static(head, support, tickets[c], source)
                    : generate(head, support, score.chart[c], static_cast<Law>(arm), source);
                std::string assignments;
                for (int value : parent.assignments) assignments.push_back('1' + value);
                topic::write_packet(examples, parent.packet);
                line(out, arm, i, -1, parent.attempts, 0, assignments, score.score(parent.packet));
                for (int r = 0; r < 200; ++r) {
                    auto sample_rng = topic::stream(null_seed, arm, 13, 200 * i + r);
                    const auto reference = order_null(parent.packet, sample_rng);
                    if (i < 4 || r == 199) topic::write_packet(examples, reference.packet);
                    line(out, arm, i, r, reference.proposals, reference.movement, assignments, score.score(reference.packet));
                }
            }
        }
        out.close();
        examples.close();
        if (!out || !examples) throw std::runtime_error("Failed to save static-order comparison");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
