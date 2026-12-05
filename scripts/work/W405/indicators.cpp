#include "likelihood.hpp"

#include <iomanip>
#include <iostream>

namespace {
using namespace pupils;
constexpr auto source_seed = 405120541;
constexpr auto noise_seed = 405120542;
constexpr std::array<int, 5> reveal_stride{0, 16, 4, 4, 1};

struct Sample {
    Packet packet;
    Packet topics;
    std::string assignments;
    int attempts;
};

Sample simulate(const Packet& head, const Support& known, const Chart& chart,
                Law law, std::mt19937_64& rng) {
    for (int attempt = 1; attempt <= topic::coverage_cap; ++attempt) {
        Sample sample{head, {}, {}, attempt};
        auto present = known;
        const int common = law == shared ? topic::choose(rng, 2) : 2;
        for (std::size_t j = 0; j < head.size(); ++j) {
            const int assigned = law == independent ? topic::choose(rng, 2) : common;
            sample.assignments.push_back('0' + assigned);
            int state = topic::choose(rng, 2);
            Panel& row = sample.packet[j];
            for (int i = prefix; i <= lengths[j]; ++i) {
                if (i > prefix && static_cast<int>(topic::choose(rng, 200)) < topic::switch_numerators[assigned]) state ^= 1;
                const int glyph = chart.draw(rng, state, row.back());
                row.push_back(glyph);
                sample.topics[j].push_back(state);
                present.set(glyph);
            }
        }
        if (present.all()) return sample;
    }
    throw std::runtime_error("Indicator plant generation capped");
}

Packet noisy_observation(const Packet& states, std::mt19937_64& rng) {
    auto noisy = states;
    for (auto& panel : noisy) {
        for (std::size_t i = 0; i < panel.size(); ++i) {
            if (i % 4 == 0) panel[i] ^= (topic::choose(rng, 20) < 3);
            else panel[i] = 2;
        }
    }
    return noisy;
}

double score(const Chart& chart, const Panel& panel, const Panel& signal, int stride, double error, double rate) {
    double a = .5, b = .5, logp = 0;
    for (std::size_t i = prefix; i < panel.size(); ++i) {
        double e0 = chart.emit_probability(0, panel[i], panel[i - 1]);
        double e1 = chart.emit_probability(1, panel[i], panel[i - 1]);
        if (stride && (i - prefix) % stride == 0) {
            const int label = signal[i - prefix];
            e0 *= label == 0 ? 1 - error : error;
            e1 *= label == 1 ? 1 - error : error;
        }
        const double a2 = ((1 - rate) * a + rate * b) * e0;
        const double b2 = (rate * a + (1 - rate) * b) * e1;
        const double sum = a2 + b2;
        a = a2 / sum;
        b = b2 / sum;
        logp += std::log(sum);
    }
    return logp;
}

Probabilities evaluate(const Chart& chart, const Sample& sample, const Packet& noisy, int dose) {
    const bool channel = dose == 3;
    Probabilities total{};
    for (std::size_t j = 0; j < sample.packet.size(); ++j) {
        const auto& panel = sample.packet[j];
        const auto& signal = channel ? noisy[j] : sample.topics[j];
        std::array<double, 3> logp;
        for (int p = 0; p < 3; ++p) {
            logp[p] = score(chart, panel, signal, reveal_stride[dose], channel ? .15 : 0, rates[p]);
            total[p] += logp[p];
        }
        total[3] += topic::log_mean(logp[0], logp[1]);
    }
    return total;
}
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) throw std::runtime_error("Usage: indicators DIR");
        const std::string work = argv[1];
        const auto head = load_one(work + "/head.bin", true);
        const auto known = body_support(head);
        const auto menu = charts(identity());
        std::ofstream scores(work + "/indicators.tsv");
        std::ofstream examples(work + "/indicators_examples.bin", std::ios::binary);
        scores << std::setprecision(17) << "phase\ttrue_chart\tlaw\tindex\tassignment\tattempts";
        for (int profile = 0; profile < 5; ++profile) {
            for (const char* stat : {"slow", "fast", "fixed", "independent"}) scores << '\t' << profile << '_' << stat;
        }
        scores << '\n';
        for (int phase : {8, 9}) {
            for (int chart = 0; chart < 3; ++chart) {
                for (Law arm : {fixed, independent, shared}) {
                    if (phase == 8 && arm == shared) continue;
                    const int count = phase == 8 ? 4096 : 2048;
                    for (int i = 0; i < count; ++i) {
                        const int key = 3 * chart + arm;
                        auto rng = topic::stream(source_seed, key, phase, i);
                        auto noisy_rng = topic::stream(noise_seed, key, phase, i);
                        const auto sample = simulate(head, known, menu[chart], arm, rng);
                        const auto noisy = noisy_observation(sample.topics, noisy_rng);
                        if (i < 8 || sample.attempts > 1) {
                            topic::write_packet(examples, sample.packet);
                            topic::write_packet(examples, sample.topics);
                            topic::write_packet(examples, noisy);
                        }
                        scores << phase << '\t' << chart << '\t' << arm << '\t' << i << '\t'
                               << sample.assignments << '\t' << sample.attempts;
                        for (int profile = 0; profile < 5; ++profile) {
                            const auto values = evaluate(menu[chart], sample, noisy, profile);
                            for (double v : values) scores << '\t' << v;
                        }
                        scores << '\n';
                    }
                }
            }
        }
        scores.close();
        examples.close();
        if (!scores || !examples) throw std::runtime_error("Failed to save indicator study");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
