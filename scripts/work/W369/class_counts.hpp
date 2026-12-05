#pragma once

#include "model.hpp"

namespace class_counts {

constexpr int longest_suffix = 112;
using GroupTally = std::array<std::array<int, 2>, 2>;
using Mass = std::array<double, 2>;

inline double rank_emission(int state, int group, int previous_group, bool iid = false) {
    if (iid) return 1.0 / (topic::palette - 1);
    const int normalizer = 41 * topic::weight(state, 0) + 42 * topic::weight(state, 1)
        - topic::weight(state, previous_group);
    return static_cast<double>(topic::weight(state, group)) / normalizer;
}

inline double class_emission(int state, int group, int previous_group, bool iid = false) {
    const int allowed = 41 + group - (group == previous_group);
    return allowed * rank_emission(state, group, previous_group, iid);
}

inline GroupTally transitions(const topic::Panel& panel) {
    GroupTally tally{};
    for (std::size_t i = topic::prefix; i < panel.size(); ++i) {
        ++tally[topic::group(panel[i - 1])][topic::group(panel[i])];
    }
    return tally;
}

inline double class_path(const topic::Panel& panel, double rate, bool iid = false) {
    Mass probability{0.5, 0.5};
    int before = 1;
    for (std::size_t i = topic::prefix; i < panel.size(); ++i) {
        const int group = topic::group(panel[i]);
        const Mass next{
            ((1 - rate) * probability[0] + rate * probability[1]) * class_emission(0, group, before, iid),
            ((1 - rate) * probability[1] + rate * probability[0]) * class_emission(1, group, before, iid)
        };
        probability = next;
        before = group;
    }
    return probability[0] + probability[1];
}

inline double rank_probability_given_classes(const GroupTally& tally) {
    double logp = 0;
    for (int before = 0; before < 2; ++before) {
        for (int group = 0; group < 2; ++group) {
            logp -= tally[before][group] * std::log(41 + group - (before == group));
        }
    }
    return logp;
}

class CountLaw {
public:
    CountLaw(double rate, bool iid) : probabilities_(longest_suffix + 1) {
        // At fixed (number lower, number changes), the previous class is determined.
        Table current{}, next{};
        current[0][0] = {0.5, 0.5};
        store(0, current);
        for (int n = 0; n < longest_suffix; ++n) {
            for (int lower = 0; lower <= n + 1; ++lower) next[lower].fill({});
            for (int lower = 0; lower <= n; ++lower) {
                for (int changes = 0; changes <= n; ++changes) {
                    const auto& prior = current[lower][changes];
                    if (prior[0] + prior[1] == 0) continue;
                    const int before = 1 ^ (changes % 2);
                    for (int g = 0; g < 2; ++g) {
                        auto& target = next[lower + (g == 0)][changes + (g != before)];
                        for (int state = 0; state < 2; ++state) {
                            target[state] += ((1 - rate) * prior[state] + rate * prior[1 - state])
                                * class_emission(state, g, before, iid);
                        }
                    }
                }
            }
            store(n + 1, next);
            std::swap(current, next);
        }
    }

    double probability(int length, int lower, int changes) const {
        return probabilities_[length][lower][changes];
    }

private:
    using Table = std::array<std::array<Mass, longest_suffix + 1>, longest_suffix + 1>;
    // Keep only triangular per-length squares, without retaining hidden states.
    std::vector<std::vector<std::vector<double>>> probabilities_;

    void store(int n, const Table& states) {
        auto& table = probabilities_[n];
        table.resize(n + 1, std::vector<double>(n + 1));
        double total = 0;
        for (int i = 0; i <= n; ++i) {
            for (int j = 0; j <= n; ++j) {
                table[i][j] = states[i][j][0] + states[i][j][1];
                total += table[i][j];
            }
        }
        if (std::abs(total - 1) > 3e-13) throw std::runtime_error("Class-count mass failed to normalize");
    }
};

inline void check_count_law(const CountLaw& law, double rate, bool iid) {
    for (int length = 1; length <= 10; ++length) {
        std::array<std::array<double, 11>, 11> totals{};
        for (unsigned word = 0; word < (1U << length); ++word) {
            topic::Panel panel(topic::prefix, topic::anchor);
            int lower = 0, changes = 0;
            int previous = 1;
            for (int i = 0; i < length; ++i) {
                const int next = (word >> i) & 1;
                lower += next == 0;
                changes += next != previous;
                panel.push_back(next == 0 ? 0 : 41);
                previous = next;
            }
            totals[lower][changes] += class_path(panel, rate, iid);
        }
        for (int lower = 0; lower <= length; ++lower) {
            for (int changes = 0; changes <= length; ++changes) {
                if (std::abs(totals[lower][changes] - law.probability(length, lower, changes)) > 2e-14) {
                    throw std::runtime_error("Exhaustive binary words disagreed with count DP");
                }
            }
        }
    }
}

using Occupancy = std::array<std::array<double, 43>, 42>;
using OccupiedStates = std::array<std::array<std::array<Mass, 2>, 43>, 42>;

inline Occupancy extend(Occupancy prior, int length, double rate, bool iid) {
    OccupiedStates current{}, next;
    for (int lower = 12; lower <= 41; ++lower) {
        for (int upper = 12; upper <= 42; ++upper) {
            current[lower][upper][1] = {0.5 * prior[lower][upper], 0.5 * prior[lower][upper]};
        }
    }
    for (int i = 0; i < length; ++i) {
        next = {};
        for (int lower = 12; lower <= 41; ++lower) {
            for (int upper = 12; upper <= 42; ++upper) {
                const std::array<int, 2> count{lower, upper};
                for (int prev = 0; prev < 2; ++prev) {
                    const auto& mass = current[lower][upper][prev];
                    if (mass[0] + mass[1] == 0) continue;
                    for (int g = 0; g < 2; ++g) {
                        const int seen = count[g] - (prev == g);
                        const int unseen = (41 + g) - count[g];
                        const int new_lower = lower + (g == 0);
                        const int new_upper = upper + (g == 1);
                        for (int state = 0; state < 2; ++state) {
                            const double one_rank = ((1 - rate) * mass[state] + rate * mass[1 - state])
                                * rank_emission(state, g, prev, iid);
                            next[lower][upper][g][state] += seen * one_rank;
                            if (unseen > 0) next[new_lower][new_upper][g][state] += unseen * one_rank;
                        }
                    }
                }
            }
        }
        std::swap(current, next);
    }
    Occupancy result{};
    for (int lower = 12; lower <= 41; ++lower) {
        for (int upper = 12; upper <= 42; ++upper) {
            for (const auto& mass : current[lower][upper]) {
                result[lower][upper] += mass[0] + mass[1];
            }
        }
    }
    return result;
}

inline double occupancy_coverage(double rate, bool iid = false) {
    Occupancy current{};
    current[12][12] = 1;
    for (const int len : topic::body_lengths) {
        current = extend(current, len - topic::head_length, rate, iid);
    }
    return current[41][42];
}

}  // namespace class_counts
