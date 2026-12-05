#pragma once

#include "../W369/model.hpp"

#include <bitset>
#include <fstream>
#include <string>

namespace pupils {

using topic::Packet;
using topic::Panel;
using topic::palette;
using topic::prefix;
constexpr auto lengths = topic::body_lengths;
constexpr auto rates = topic::rates;
constexpr int cells = 1036;
using Labels = std::array<int, palette>;
using Probabilities = std::array<double, 4>;  // Slow, fast, fixed, independent panels.
using Count = std::array<int, 2>;
using Support = std::bitset<palette>;

enum Law { fixed, independent, shared, equal_weight, slow_only, fast_only };

struct Chart {
    Labels group;
    std::array<std::vector<int>, 2> ranks;
    Count sizes{};
    double inv[2][2]{};  // Hidden state, previous glyph class.

    explicit Chart(const Labels& classes) : group(classes) {
        for (int glyph = 0; glyph < palette; ++glyph) ranks[group[glyph]].push_back(glyph);
        for (int c = 0; c < 2; ++c) sizes[c] = static_cast<int>(ranks[c].size());
        for (int state = 0; state < 2; ++state) {
            for (int previous = 0; previous < 2; ++previous) {
                inv[state][previous] = 1.0 / (palette + 2 * sizes[state] - topic::weight(state, previous));
            }
        }
    }

    double emit_probability(int state, int glyph, int previous) const {
        if (glyph == previous) return 0;
        return topic::weight(state, group[glyph]) * inv[state][group[previous]];
    }

    int draw(std::mt19937_64& rng, int state, int previous) const {
        if (state < 0) return topic::previous_excluded_rank(rng, 0, palette, previous);
        const int before = group[previous];
        const int first = (sizes[0] - (before == 0)) * topic::weight(state, 0);
        const int second = (sizes[1] - (before == 1)) * topic::weight(state, 1);
        const int ticket = topic::choose(rng, first + second);
        const int c = ticket >= first;
        const int slot = (ticket - (c ? first : 0)) / topic::weight(state, c);
        const auto& allowed = ranks[c];
        return allowed[slot + (before == c && allowed[slot] >= previous)];
    }
};

inline Labels digit_chart(int slot, const Labels& permutation) {
    constexpr int digit_place[] = {25, 5, 1};
    Labels groups;
    for (int i = 0; i < palette; ++i) groups[i] = (permutation[i] / digit_place[slot]) % 5 >= 2;
    return groups;
}

inline Labels identity() {
    Labels result;
    for (int i = 0; i < palette; ++i) result[i] = i;
    return result;
}

inline Labels permute(std::mt19937_64& rng) {
    auto sample = identity();
    std::swap(sample[topic::marker], sample.back());
    for (int end = palette - 2; end > 0; --end) {
        const int selected = topic::choose(rng, end + 1);
        std::swap(sample[end], sample[selected]);
    }
    // Reinsert the fixed marker at its original index without shuffling it.
    std::swap(sample[topic::marker], sample.back());
    return sample;
}

inline std::array<Chart, 3> charts(const Labels& ids) {
    return {Chart(digit_chart(0, ids)), Chart(digit_chart(1, ids)), Chart(digit_chart(2, ids))};
}

inline Packet read_packet(std::istream& source, bool just_head) {
    Packet result;
    for (std::size_t j = 0; j < result.size(); ++j) {
        const int take = just_head ? prefix : lengths[j] + 1;
        Panel& panel = result[j];
        panel.reserve(take);
        for (int i = 0; i < take; ++i) {
            const int glyph = source.get();
            if (glyph < 0 || glyph >= palette) throw std::runtime_error("Invalid packet byte");
            panel.push_back(glyph);
        }
    }
    return result;
}

inline Packet load_one(const std::string& path, bool just_head) {
    std::ifstream in(path, std::ios::binary);
    auto packet = read_packet(in, just_head);
    if (in.get() != EOF) throw std::runtime_error("Extra packet bytes");
    return packet;
}

inline Support body_support(const Packet& packet) {
    Support seen;
    for (const auto& panel : packet) {
        if (panel[1] != topic::marker) throw std::runtime_error("Wrong first body glyph");
        for (std::size_t i = 1; i < panel.size(); ++i) {
            if (i > 1 && panel[i] == panel[i - 1]) throw std::runtime_error("Adjacent body double");
            seen.set(panel[i]);
        }
    }
    return seen;
}

struct Draw {
    Packet packet;
    std::array<int, lengths.size()> assignments;
    int attempts;
};

inline Draw generate(const Packet& head, const Support& protected_support, const Chart& chart,
                     Law law, std::mt19937_64& rng, int fixed_numerator = 11) {
    for (int step = 1; step <= topic::coverage_cap; ++step) {
        int which = 2;
        if (law == shared) which = topic::choose(rng, 2);
        if (law == slow_only) which = 0;
        if (law == fast_only) which = 1;
        if (law == equal_weight) which = -1;
        Draw draw{head, {}, step};
        auto seen = protected_support;
        for (std::size_t j = 0; j < lengths.size(); ++j) {
            if (law == independent) which = topic::choose(rng, 2);
            draw.assignments[j] = which;
            int state = which >= 0 ? static_cast<int>(topic::choose(rng, 2)) : -1;
            const int switching = which < 0 ? 0 : (which == 2 ? fixed_numerator : topic::switch_numerators[which]);
            Panel& panel = draw.packet[j];
            panel.reserve(lengths[j] + 1);
            for (int i = prefix; i <= lengths[j]; ++i) {
                if (which >= 0 && i != prefix && static_cast<int>(topic::choose(rng, 200)) < switching) state ^= 1;
                const int glyph = chart.draw(rng, state, panel.back());
                seen.set(glyph);
                panel.push_back(glyph);
            }
        }
        if (seen.all()) return draw;
    }
    throw std::runtime_error("Full palette generation capped");
}

inline double forward(const Panel& panel, const Chart& chart, double rate) {
    double a = .5, b = .5, logp = 0;
    for (std::size_t i = prefix; i < panel.size(); ++i) {
        const double next_a = ((1 - rate) * a + rate * b) * chart.emit_probability(0, panel[i], panel[i - 1]);
        const double next_b = ((1 - rate) * b + rate * a) * chart.emit_probability(1, panel[i], panel[i - 1]);
        const double total = next_a + next_b;
        logp += std::log(total);
        a = next_a / total;
        b = next_b / total;
    }
    return logp;
}

inline Probabilities log_probabilities(const Packet& packet, const Chart& chart) {
    Probabilities total{};
    for (const auto& panel : packet) {
        std::array<double, 3> per_panel;
        for (int k = 0; k < 3; ++k) {
            per_panel[k] = forward(panel, chart, rates[k]);
            total[k] += per_panel[k];
        }
        total[3] += topic::log_mean(per_panel[0], per_panel[1]);
    }
    return total;
}

struct Score {
    double over_fixed, over_independent;
    double minimum() const { return std::min(over_fixed, over_independent); }
};

inline Score contrast(const Probabilities& raw, const Probabilities& coverage) {
    const double shared_raw = topic::log_mean(raw[0], raw[1]);
    const double shared_log_accept = std::log((coverage[0] + coverage[1]) / 2);
    return {shared_raw - raw[2] + std::log(coverage[2]) - shared_log_accept,
            shared_raw - raw[3] + std::log(coverage[3]) - shared_log_accept};
}

struct CoverageSetup {
    Count present{};
    std::array<int, lengths.size()> anchors;

    CoverageSetup(const Chart& chart, const Packet& head, const Support& support) {
        for (int glyph = 0; glyph < palette; ++glyph) {
            if (support[glyph]) ++present[chart.group[glyph]];
        }
        for (std::size_t j = 0; j < lengths.size(); ++j) anchors[j] = chart.group[head[j].back()];
    }
};

using Occupancy = std::vector<double>;
using Internal = std::array<double, 4>;  // Previous class * 2 + current hidden state.

inline Occupancy extend_panel(const Occupancy& input, const Chart& chart, Count known,
                              int anchor, int steps, double rate) {
    const int stride = chart.sizes[1] + 1;
    const int width = static_cast<int>(input.size());
    std::vector<Internal> current(width), next(width);
    for (int index = 0; index < width; ++index) {
        current[index][anchor * 2] = current[index][anchor * 2 + 1] = input[index] / 2;
    }
    for (int i = 0; i < steps; ++i) {
        std::fill(next.begin(), next.end(), Internal{});
        for (int n0 = known[0]; n0 <= chart.sizes[0]; ++n0) {
            for (int n1 = known[1]; n1 <= chart.sizes[1]; ++n1) {
                const int index = n0 * stride + n1;
                for (int before = 0; before < 2; ++before) {
                    const double a = current[index][before * 2];
                    const double b = current[index][before * 2 + 1];
                    if (a == 0 && b == 0) continue;
                    const double after[] = {(1 - rate) * a + rate * b, (1 - rate) * b + rate * a};
                    for (int state = 0; state < 2; ++state) {
                        const double m = after[state] * chart.inv[state][before];
                        const double emit0 = m * topic::weight(state, 0);
                        const double emit1 = m * topic::weight(state, 1);
                        next[index][state] += emit0 * (n0 - (before == 0));
                        next[index][2 + state] += emit1 * (n1 - (before == 1));
                        if (n0 < chart.sizes[0]) next[index + stride][state] += emit0 * (chart.sizes[0] - n0);
                        if (n1 < chart.sizes[1]) next[index + 1][2 + state] += emit1 * (chart.sizes[1] - n1);
                    }
                }
            }
        }
        current.swap(next);
    }
    Occupancy output(width);
    for (int k = 0; k < width; ++k) {
        output[k] = current[k][0] + current[k][1] + current[k][2] + current[k][3];
    }
    return output;
}

inline Probabilities coverage(const Chart& chart, const CoverageSetup& setup) {
    const int stride = chart.sizes[1] + 1;
    Occupancy initial((chart.sizes[0] + 1) * stride);
    initial[setup.present[0] * stride + setup.present[1]] = 1;
    Probabilities results{};
    for (int law = 0; law < 4; ++law) {
        auto occupancy = initial;
        for (std::size_t j = 0; j < lengths.size(); ++j) {
            const int width = lengths[j] + 1 - prefix;
            if (law < 3) {
                occupancy = extend_panel(occupancy, chart, setup.present, setup.anchors[j], width, rates[law]);
            } else {
                auto lower = extend_panel(occupancy, chart, setup.present, setup.anchors[j], width, rates[0]);
                auto upper = extend_panel(occupancy, chart, setup.present, setup.anchors[j], width, rates[1]);
                for (std::size_t k = 0; k < occupancy.size(); ++k) occupancy[k] = (lower[k] + upper[k]) / 2;
            }
        }
        results[law] = occupancy.back();
    }
    return results;
}

}  // namespace pupils
