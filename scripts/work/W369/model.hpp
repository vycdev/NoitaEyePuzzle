#pragma once

#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <ostream>
#include <random>
#include <stdexcept>
#include <utility>
#include <vector>

namespace topic {

constexpr int palette = 83;
constexpr int lower_size = 41;
constexpr int marker = 66;
constexpr int head_length = 24;
constexpr int prefix = head_length + 1;
constexpr int anchor = 52;
constexpr int coverage_cap = 1024;
constexpr std::array<int, 9> body_lengths{98, 102, 117, 101, 136, 123, 118, 119, 113};
constexpr std::array<double, 3> rates{0.01, 0.10, 0.055};
constexpr std::array<int, 3> switch_numerators{2, 20, 11};

using Panel = std::vector<int>;
using Packet = std::array<Panel, body_lengths.size()>;
using Rates = std::array<double, rates.size()>;
using PanelScores = std::array<Rates, body_lengths.size()>;
using Assignment = std::array<int, body_lengths.size()>;

enum Arm { mixture, fixed, iid };
enum Design { shared, per_panel };

inline std::uint64_t mix(std::uint64_t seed) {
    seed += 0x9e3779b97f4a7c15ULL;
    seed = (seed ^ (seed >> 30)) * 0xbf58476d1ce4e5b9ULL;
    seed = (seed ^ (seed >> 27)) * 0x94d049bb133111ebULL;
    return seed ^ (seed >> 31);
}

inline std::mt19937_64 stream(std::uint64_t master, int arm, int phase, int index) {
    if (master >= (1ULL << 32) || arm < 0 || arm >= 256 || phase < 0 || phase >= 256
        || index < 0 || index >= 65536) {
        throw std::invalid_argument("Stream components exceed their assigned bits");
    }
    const auto key = (master << 32) | (static_cast<std::uint64_t>(arm) << 24)
        | (static_cast<std::uint64_t>(phase) << 16) | static_cast<std::uint64_t>(index);
    return std::mt19937_64(mix(key));
}

inline unsigned choose(std::mt19937_64& rng, unsigned bound) {
    const std::uint64_t threshold = (std::uint64_t{0} - bound) % bound;
    std::uint64_t value;
    do value = rng(); while (value < threshold);
    return value % bound;
}

inline int group(int rank) { return rank >= lower_size; }
inline int weight(int state, int rank_group) { return state == rank_group ? 3 : 1; }

inline int previous_excluded_rank(std::mt19937_64& rng, int first, int size, int previous) {
    const bool excludes = previous >= first && previous < first + size;
    int rank = first + choose(rng, size - excludes);
    return rank + (excludes && rank >= previous);
}

inline int emit(std::mt19937_64& rng, int state, int previous) {
    if (state < 0) return previous_excluded_rank(rng, 0, palette, previous);
    const int lower_weight = (lower_size - (group(previous) == 0)) * weight(state, 0);
    const int upper_weight = (palette - lower_size - (group(previous) == 1)) * weight(state, 1);
    if (static_cast<int>(choose(rng, lower_weight + upper_weight)) < lower_weight) {
        return previous_excluded_rank(rng, 0, lower_size, previous);
    }
    return previous_excluded_rank(rng, lower_size, palette - lower_size, previous);
}

struct Draw {
    Packet packet;
    Assignment assignment;
    int attempts;
};

inline Draw generate(Arm arm, Design design, std::mt19937_64& rng,
                     int fixed_switch = switch_numerators[2]) {
    if (fixed_switch < 0 || fixed_switch > 100) throw std::invalid_argument("Invalid fixed switch numerator");
    for (int attempt = 1; attempt <= coverage_cap; ++attempt) {
        Draw draw{{}, {}, attempt};
        std::array<bool, palette> used{};
        int law = -1;
        if (arm == fixed) law = 2;
        if (arm == mixture && design == shared) law = choose(rng, 2);
        for (std::size_t row = 0; row < draw.packet.size(); ++row) {
            if (arm == mixture && design == per_panel) law = choose(rng, 2);
            draw.assignment[row] = law;
            Panel& panel = draw.packet[row];
            panel.reserve(body_lengths[row] + 1);
            panel.push_back(marker);
            for (int rank = 0; rank < head_length / 2; ++rank) {
                panel.push_back(rank);
                panel.push_back(lower_size + rank);
                used[rank] = used[lower_size + rank] = true;
            }
            int state = law < 0 ? -1 : static_cast<int>(choose(rng, 2));
            for (int i = prefix; i <= body_lengths[row]; ++i) {
                if (law >= 0 && i != prefix
                    && static_cast<int>(choose(rng, 200)) < (arm == fixed ? fixed_switch : switch_numerators[law])) {
                    state ^= 1;
                }
                const int glyph = emit(rng, state, panel.back());
                used[glyph] = true;
                panel.push_back(glyph);
            }
        }
        if (std::all_of(used.begin(), used.end(), [](bool present) { return present; })) return draw;
    }
    throw std::runtime_error("Coverage cap: no sample returned");
}

inline double emission_probability(int state, int observed, int previous) {
    if (observed == previous) return 0.0;
    const int normalizer = lower_size * weight(state, 0)
        + (palette - lower_size) * weight(state, 1) - weight(state, group(previous));
    return static_cast<double>(weight(state, group(observed))) / normalizer;
}

inline double forward(const Panel& panel, double rate) {
    std::array<double, 2> current{0.5, 0.5};
    double logp = 0;
    for (std::size_t i = prefix; i < panel.size(); ++i) {
        const double a = ((1 - rate) * current[0] + rate * current[1])
            * emission_probability(0, panel[i], panel[i - 1]);
        const double b = ((1 - rate) * current[1] + rate * current[0])
            * emission_probability(1, panel[i], panel[i - 1]);
        // The symmetric transition leaves the fair initial distribution unchanged.
        logp += std::log(a + b);
        current = {a / (a + b), b / (a + b)};
    }
    return logp;
}

inline PanelScores log_probabilities(const Packet& packet) {
    PanelScores scores{};
    for (std::size_t j = 0; j < packet.size(); ++j) {
        for (std::size_t k = 0; k < rates.size(); ++k) {
            scores[j][k] = forward(packet[j], rates[k]);
        }
    }
    return scores;
}

inline double log_mean(double a, double b) {
    return std::max(a, b) + std::log1p(std::exp(-std::abs(a - b))) - std::log(2.0);
}

struct Likelihood {
    Rates total{};
    double shared_logp = 0;
    double independent_logp = 0;
    double iid_logp = 0;

    double score() const { return shared_logp - total[2]; }
};

inline Likelihood combine(const PanelScores& scores) {
    Likelihood result;
    for (std::size_t j = 0; j < scores.size(); ++j) {
        for (std::size_t k = 0; k < rates.size(); ++k) result.total[k] += scores[j][k];
        result.independent_logp += log_mean(scores[j][0], scores[j][1]);
        result.iid_logp -= (body_lengths[j] - head_length) * std::log(palette - 1.0);
    }
    result.shared_logp = log_mean(result.total[0], result.total[1]);
    return result;
}

inline void write_packet(std::ostream& out, const Packet& packet) {
    for (const Panel& panel : packet) {
        for (int glyph : panel) out.put(static_cast<char>(glyph));
    }
    if (!out) throw std::runtime_error("Packet write failed");
}

}  // namespace topic
