#include "likelihood.hpp"

#include <iomanip>
#include <iostream>

namespace {
using namespace pupils;
constexpr auto seed = 405120511;

long double equal_coverage(std::size_t missing) {
    // Inclusion–exclusion counts the sets of never-seen labels by size.
    int suffix = 0;
    for (int length : lengths) suffix += length + 1 - prefix;
    long double inclusion = 0;
    long double coefficient = 1;
    for (std::size_t omit = 0; omit <= missing; ++omit) {
        inclusion += coefficient * std::pow(1 - omit / 82.0L, suffix);
        coefficient *= -static_cast<long double>(missing - omit) / (omit + 1);
    }
    return inclusion;
}

std::string cohort(int phase, int true_chart, Law law, int i, const Draw& draw) {
    std::string assignments;
    for (int assignment : draw.assignments) assignments.push_back(assignment + '1');
    return std::to_string(phase) + '\t' + std::to_string(true_chart) + '\t' + std::to_string(law)
        + '\t' + std::to_string(i) + '\t' + assignments + '\t' + std::to_string(draw.attempts);
}
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Usage: diagnostic DIR");
        const std::string work = argv[1];
        const auto head = load_one(work + "/head.bin", true);
        const auto support = body_support(head);
        const auto menu = charts(identity());
        std::ofstream probabilities(work + "/diagnostic.tsv");
        std::ofstream metadata(work + "/diagnostic_coverage.tsv");
        std::ofstream packets(work + "/diagnostic_packets.bin", std::ios::binary);
        metadata << std::setprecision(17);
        metadata << "chart\tslow\tfast\tfixed\tindependent\n";
        for (int c = 0; c < 3; ++c) {
            const CoverageSetup setup(menu[c], head, support);
            const auto all = coverage(menu[c], setup);
            metadata << c;
            for (double p : all) metadata << '\t' << p;
            metadata << '\n';
        }
        metadata << "equal\t" << equal_coverage(palette - support.count()) << '\n';
        probabilities << std::setprecision(17) << "phase\ttrue_chart\tlaw\tindex\tassignment_plus_one\tattempts";
        for (int c = 0; c < 3; ++c) {
            for (const char* key : {"slow", "fast", "fixed", "independent"}) probabilities << '\t' << c << '_' << key;
        }
        probabilities << '\n';
        for (int phase : {2, 3}) {
            for (int c = 0; c < 3; ++c) {
                for (Law arm : {fixed, independent, shared, equal_weight}) {
                    if (phase == 2 && arm == shared) continue;
                    const int count = phase == 2 ? 8192 : 4096;
                    for (int i = 0; i < count; ++i) {
                        auto rng = topic::stream(seed, 4 * c + arm, phase, i);
                        const auto draw = generate(head, support, menu[c], arm, rng);
                        topic::write_packet(packets, draw.packet);
                        probabilities << cohort(phase, c, arm, i, draw);
                        for (const auto& chart : menu) {
                            for (double p : log_probabilities(draw.packet, chart)) probabilities << '\t' << p;
                        }
                        probabilities << '\n';
                    }
                }
            }
        }
        probabilities.close();
        metadata.close();
        packets.close();
        if (!probabilities || !metadata || !packets) throw std::runtime_error("Failed to save diagnostic run");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
