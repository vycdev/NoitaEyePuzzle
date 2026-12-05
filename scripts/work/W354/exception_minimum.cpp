// Exact fixed-position exceptions for interval and arbitrary phase alphabets.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <functional>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

namespace {
constexpr int palette = 83;
constexpr int padded_windows = 88;
constexpr int max_period = 10;
constexpr int max_panels = 9;
using Counts = std::array<std::uint16_t, padded_windows>;
using Histogram = std::array<std::array<std::uint16_t, palette>, max_period>;
using Origins = std::array<int, max_panels>;
enum class Model { interval, support, support_fast };

struct Profile {
    std::array<Counts, max_period> windows{};
    std::array<int, max_period> maxima{};
    int total = 0;
};

struct Case {
    int period;
    int cap;
    int target;
    std::vector<std::vector<int>> tapes;
    Origins supplied{};
};

std::uint64_t power(int base, int exponent) {
    std::uint64_t value = 1;
    for (int i = 0; i < exponent; ++i) {
        value *= base;
    }
    return value;
}

int largest_counts(Counts row, int cap) {
    std::array<int, 64> multiplicities{};
    int total = 0;
    int occupied = 0;
    int largest = 0;
    for (int count : row) {
        if (count >= static_cast<int>(multiplicities.size())) {
            std::nth_element(row.begin(), row.begin() + cap, row.end(), std::greater<int>());
            return std::accumulate(row.begin(), row.begin() + cap, 0);
        }
        if (count > 0) {
            ++multiplicities[count];
            ++occupied;
            largest = std::max(largest, count);
            total += count;
        }
    }
    if (occupied <= cap) {
        return total;
    }
    int retained = 0;
    for (int count = largest; cap > 0; --count) {
        const int use = std::min(cap, multiplicities[count]);
        retained += count * use;
        cap -= use;
    }
    return retained;
}

int largest_counts_fast(const Counts& row, int cap) {
    int total = 0;
    int at_least_one = 0;
    int at_least_two = 0;
    int at_least_three = 0;
    int at_least_four = 0;
    for (int count : row) {
        total += count;
        at_least_one += count >= 1;
        at_least_two += count >= 2;
        at_least_three += count >= 3;
        at_least_four += count >= 4;
    }
    if (at_least_one <= cap) {
        return total;
    }
    if (at_least_two <= cap) {
        return total - (at_least_one - cap);
    }
    if (at_least_three <= cap) {
        return total - (at_least_one - at_least_two) - 2 * (at_least_two - cap);
    }
    if (at_least_four <= cap) {
        return total - (at_least_one - at_least_two) - 2 * (at_least_two - at_least_three)
                     - 3 * (at_least_three - cap);
    }
    return largest_counts(row, cap);
}

template <Model model>
int support_score(const Counts& row, int cap) {
    if constexpr (model == Model::support_fast) {
        return largest_counts_fast(row, cap);
    }
    return largest_counts(row, cap);
}

template <Model model>
Profile phase_profile(const Histogram& histogram, int period, int cap) {
    Profile result;
    for (int phase = 0; phase < period; ++phase) {
        const auto& row = histogram[phase];
        if constexpr (model != Model::interval) {
            std::copy(row.begin(), row.end(), result.windows[phase].begin());
            result.maxima[phase] = support_score<model>(result.windows[phase], cap);
        } else {
            int hits = std::accumulate(row.begin(), row.begin() + cap, 0);
            result.windows[phase][0] = hits;
            result.maxima[phase] = hits;
            for (int start = 1; start <= palette - cap; ++start) {
                hits += row[start + cap - 1] - row[start - 1];
                result.windows[phase][start] = hits;
                result.maxima[phase] = std::max(result.maxima[phase], hits);
            }
        }
        result.total += result.maxima[phase];
    }
    return result;
}

template <Model model>
Profile physical_profile(const Case& packet, const std::vector<int>& panels, const Origins& starts) {
    Histogram histogram{};
    for (int panel : panels) {
        const auto& tape = packet.tapes[panel];
        for (std::size_t t = 0; t < tape.size(); ++t) {
            ++histogram[(t + starts[panel]) % packet.period][tape[t]];
        }
    }
    return phase_profile<model>(histogram, packet.period, packet.cap);
}

template <Model model>
int store_joined(const Counts& left, const Counts& right, Counts& output, int cap) {
    if constexpr (model != Model::interval) {
        for (int k = 0; k < padded_windows; ++k) {
            output[k] = left[k] + right[k];
        }
        return support_score<model>(output, cap);
    } else {
        std::uint16_t maximum = 0;
        for (int k = 0; k < padded_windows; ++k) {
            output[k] = left[k] + right[k];
            maximum = std::max(maximum, output[k]);
        }
        return maximum;
    }
}

template <Model model>
int joined_maximum(const Counts& left, const Counts& right, int cap) {
    if constexpr (model != Model::interval) {
        Counts merged;
        return store_joined<model>(left, right, merged, cap);
    } else {
        std::uint16_t maximum = 0;
        for (int k = 0; k < padded_windows; ++k) {
            maximum = std::max(maximum, static_cast<std::uint16_t>(left[k] + right[k]));
        }
        return maximum;
    }
}

struct Optimum {
    int retained;
    Origins origins;
    std::uint64_t checked = 0;
    std::uint64_t pruned = 0;
    std::uint64_t improved = 0;
};

template <Model model>
Optimum optimize(const Case& packet) {
    const int n = static_cast<int>(packet.tapes.size());
    const int period = packet.period;
    std::vector<int> order(n);
    std::iota(order.begin(), order.end(), 0);
    Optimum result{physical_profile<model>(packet, order, packet.supplied).total, packet.supplied};

    std::vector<Profile> locals(n);
    for (int panel = 0; panel < n; ++panel) {
        locals[panel] = physical_profile<model>(packet, {panel}, Origins{});
    }
    std::stable_sort(order.begin() + 1, order.end(), [&](int a, int b) {
        return packet.tapes[a].size() > packet.tapes[b].size();
    });

    std::array<int, max_panels + 1> residual{};
    std::array<std::uint64_t, max_panels> suffix_tuples{};
    for (int depth = n - 1; depth >= 0; --depth) {
        residual[depth] = residual[depth + 1] + locals[order[depth]].total;
        suffix_tuples[depth] = power(period, n - depth - 1);
    }
    std::array<Profile, max_panels + 1> states{};
    Origins starts{};
    std::function<void(int)> visit = [&](int depth) {
        const int panel = order[depth];
        const Profile& local = locals[panel];
        const Profile& prior = states[depth];
        Profile& merged = states[depth + 1];
        const int next_residual = residual[depth + 1];
        const int coarse = prior.total + local.total + next_residual;
        for (int start = 0; start < (depth == 0 ? 1 : period); ++start) {
            ++result.checked;
            int upper = coarse;
            for (int phase = 0; phase < period && upper > result.retained; ++phase) {
                const int residue = (phase - start + period) % period;
                merged.maxima[phase] = store_joined<model>(
                    prior.windows[phase], local.windows[residue], merged.windows[phase], packet.cap);
                upper += merged.maxima[phase] - prior.maxima[phase] - local.maxima[residue];
            }
            if (upper <= result.retained) {
                result.pruned += suffix_tuples[depth];
                continue;
            }
            starts[panel] = start;
            merged.total = upper - next_residual;
            if (depth + 1 == n) {
                ++result.improved;
                result.retained = merged.total;
                result.origins = starts;
            } else {
                visit(depth + 1);
            }
        }
    };
    visit(0);
    assert(result.pruned + result.improved == power(period, n - 1));
    return result;
}

template <Model model>
std::vector<Profile> half_profiles(const Case& packet, int parity) {
    const int n = static_cast<int>(packet.tapes.size());
    std::vector<int> panels;
    for (int panel = parity; panel < n; panel += 2) {
        panels.push_back(panel);
    }
    const int free = static_cast<int>(panels.size()) - (parity == 0 ? 1 : 0);
    std::vector<Profile> table;
    const std::uint64_t size = power(packet.period, free);
    table.reserve(size);
    for (std::uint64_t code = 0; code < size; ++code) {
        std::uint64_t remaining = code;
        Origins starts{};
        for (int panel : panels) {
            if (panel != 0) {
                starts[panel] = remaining % packet.period;
                remaining /= packet.period;
            }
        }
        assert(remaining == 0);
        table.push_back(physical_profile<model>(packet, panels, starts));
    }
    return table;
}

struct Replay {
    bool valid = false;
    std::uint64_t covered = 0;
    std::uint64_t merged = 0;
    std::uint64_t domain = 0;
};

template <Model model>
Replay split_replay(const Case& packet) {
    Replay result;
    const int n = static_cast<int>(packet.tapes.size());
    std::vector<int> panels(n);
    std::iota(panels.begin(), panels.end(), 0);
    if (physical_profile<model>(packet, panels, packet.supplied).total != packet.target) {
        return result;
    }

    const auto left = half_profiles<model>(packet, 0);
    const auto right = half_profiles<model>(packet, 1);
    result.domain = left.size() * right.size();
    assert(result.domain == power(packet.period, n - 1));
    std::vector<std::size_t> order(right.size());
    std::iota(order.begin(), order.end(), 0);
    std::stable_sort(order.begin(), order.end(), [&](std::size_t a, std::size_t b) {
        return right[a].total > right[b].total;
    });
    for (const Profile& a : left) {
        for (std::size_t j = 0; j < order.size(); ++j) {
            const Profile& b = right[order[j]];
            int upper = a.total + b.total;
            if (upper <= packet.target) {
                result.covered += order.size() - j;
                break;
            }
            ++result.merged;
            ++result.covered;
            for (int phase = packet.period - 1; phase >= 0 && upper > packet.target; --phase) {
                const int combined = joined_maximum<model>(a.windows[phase], b.windows[phase],
                                                            packet.cap);
                upper += combined - a.maxima[phase] - b.maxima[phase];
            }
            if (upper > packet.target) {
                return result;
            }
        }
    }
    result.valid = result.covered == result.domain;
    return result;
}
}  // namespace

int main(int argc, char** argv) {
    if ((argc != 2 && argc != 3) ||
        (std::string(argv[1]) != "optimize" && std::string(argv[1]) != "replay") ||
        (argc == 3 && std::string(argv[2]) != "support" && std::string(argv[2]) != "support_fast")) {
        return 2;
    }
    const bool solve = std::string(argv[1]) == "optimize";
    const bool interval = argc == 2;
    const bool fast = argc == 3 && std::string(argv[2]) == "support_fast";
    std::ios::sync_with_stdio(false);
    int count;
    std::cin >> count;
    for (int row = 0; row < count; ++row) {
        Case packet;
        int panels;
        std::cin >> packet.period >> packet.cap >> panels >> packet.target;
        assert(packet.period >= 2 && packet.period <= max_period);
        assert(packet.cap >= 1 && packet.cap <= palette);
        assert(panels >= 2 && panels <= max_panels);
        packet.tapes.resize(panels);
        for (int panel = 0; panel < panels; ++panel) {
            std::cin >> packet.supplied[panel];
            assert(packet.supplied[panel] >= 0 && packet.supplied[panel] < packet.period);
        }
        assert(packet.supplied[0] == 0);
        for (auto& tape : packet.tapes) {
            std::size_t length;
            std::cin >> length;
            tape.resize(length);
            for (int& rank : tape) {
                std::cin >> rank;
                assert(rank >= 0 && rank < palette);
            }
        }
        assert(std::cin.good());
        if (solve) {
            const auto optimum = interval ? optimize<Model::interval>(packet)
                                 : fast ? optimize<Model::support_fast>(packet)
                                        : optimize<Model::support>(packet);
            std::cout << optimum.retained << ' ' << optimum.checked << ' '
                      << optimum.pruned << ' ' << optimum.improved;
            for (int panel = 0; panel < panels; ++panel) {
                std::cout << ' ' << optimum.origins[panel];
            }
        } else {
            const auto replay = interval ? split_replay<Model::interval>(packet)
                                : fast ? split_replay<Model::support_fast>(packet)
                                       : split_replay<Model::support>(packet);
            std::cout << replay.valid << ' ' << replay.covered << ' ' << replay.domain
                      << ' ' << replay.merged;
        }
        std::cout << '\n';
    }
}
