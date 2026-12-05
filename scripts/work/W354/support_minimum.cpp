// Exact phase-support optimization and split-product replay.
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
constexpr int max_period = 10;
constexpr int max_panels = 9;
constexpr int palette = 83;

struct GlyphSet {
    std::uint64_t low = 0;
    std::uint64_t high = 0;

    void insert(int rank) {
        assert(rank >= 0 && rank < palette);
        if (rank < 64) {
            low |= std::uint64_t{1} << rank;
        } else {
            high |= std::uint64_t{1} << (rank - 64);
        }
    }

    int size() const {
        return __builtin_popcountll(low) + __builtin_popcountll(high);
    }
};

GlyphSet operator|(GlyphSet a, GlyphSet b) {
    return {a.low | b.low, a.high | b.high};
}

using Phases = std::array<GlyphSet, max_period>;
using Origins = std::array<int, max_panels>;
using Tapes = std::vector<std::vector<int>>;

struct Case {
    int period;
    int target;
    Tapes tapes;
};

std::uint64_t power(int base, int exponent) {
    std::uint64_t value = 1;
    for (int i = 0; i < exponent; ++i) {
        value *= base;
    }
    return value;
}

int maximum(const Phases& groups, int period) {
    int peak = 0;
    for (int phase = 0; phase < period; ++phase) {
        peak = std::max(peak, groups[phase].size());
    }
    return peak;
}

struct Optimum {
    int common;
    int best;
    Origins witness{};
    std::uint64_t checked = 0;
    std::uint64_t pruned = 0;
    std::uint64_t improved = 0;
};

Optimum optimize(const Case& packet) {
    const auto& tapes = packet.tapes;
    const int period = packet.period;
    const int count = static_cast<int>(tapes.size());
    std::vector<int> order(count);
    std::iota(order.begin(), order.end(), 0);
    std::stable_sort(order.begin() + 1, order.end(), [&](int a, int b) {
        return tapes[a].size() > tapes[b].size();
    });

    std::vector<std::vector<Phases>> shifted(count, std::vector<Phases>(period));
    Phases aligned{};
    for (int panel = 0; panel < count; ++panel) {
        Phases local{};
        const auto& tape = tapes[panel];
        for (std::size_t t = 0; t < tape.size(); ++t) {
            local[t % period].insert(tape[t]);
        }
        for (int phase = 0; phase < period; ++phase) {
            aligned[phase] = aligned[phase] | local[phase];
            for (int start = 0; start < period; ++start) {
                shifted[panel][start][(phase + start) % period] = local[phase];
            }
        }
    }

    const int common = maximum(aligned, period);
    Optimum result{common, common};
    Origins origins{};
    std::function<void(int, const Phases&)> visit = [&](int depth, const Phases& prior) {
        const int panel = order[depth];
        for (int start = 0; start < (depth == 0 ? 1 : period); ++start) {
            ++result.checked;
            Phases joined{};
            int peak = 0;
            for (int phase = 0; phase < period; ++phase) {
                joined[phase] = prior[phase] | shifted[panel][start][phase];
                peak = std::max(peak, joined[phase].size());
                if (peak >= result.best) {
                    break;
                }
            }
            if (peak >= result.best) {
                result.pruned += power(period, count - depth - 1);
                continue;
            }
            origins[panel] = start;
            if (depth + 1 == count) {
                ++result.improved;
                result.best = peak;
                result.witness = origins;
            } else {
                visit(depth + 1, joined);
            }
        }
    };
    visit(0, Phases{});
    assert(result.pruned + result.improved == power(period, count - 1));
    return result;
}

struct Half {
    Phases groups{};
    Origins origins{};
};

std::vector<Half> make_half(const Case& packet, int parity) {
    const int period = packet.period;
    const auto& tapes = packet.tapes;
    std::vector<int> panels;
    for (int panel = parity; panel < static_cast<int>(tapes.size()); panel += 2) {
        panels.push_back(panel);
    }
    const int free = static_cast<int>(panels.size()) - (parity == 0 ? 1 : 0);
    std::vector<Half> choices(power(period, free));
    for (std::size_t code = 0; code < choices.size(); ++code) {
        Half& choice = choices[code];
        std::size_t suffix = code;
        for (int panel : panels) {
            const int start = (panel == 0) ? 0 : static_cast<int>(suffix % period);
            if (panel != 0) {
                suffix /= period;
            }
            choice.origins[panel] = start;
            const auto& tape = tapes[panel];
            for (std::size_t t = 0; t < tape.size(); ++t) {
                choice.groups[(t + start) % period].insert(tape[t]);
            }
        }
        assert(suffix == 0);
    }
    return choices;
}

struct Replay {
    bool exact = false;
    Origins witness{};
    std::uint64_t combined = 0;
    std::uint64_t combinations = 0;
};

Replay split_replay(const Case& packet) {
    const auto left = make_half(packet, 0);
    const auto right = make_half(packet, 1);
    Replay result;
    result.combinations = left.size() * right.size();
    assert(result.combinations == power(packet.period, packet.tapes.size() - 1));
    for (const Half& a : left) {
        for (const Half& b : right) {
            ++result.combined;
            int phase = 0;
            int peak = 0;
            const int reject_at = packet.target + (result.exact ? 0 : 1);
            for (; phase < packet.period; ++phase) {
                const int size = (a.groups[phase] | b.groups[phase]).size();
                peak = std::max(peak, size);
                if (size >= reject_at) {
                    break;
                }
            }
            if (phase != packet.period) {
                continue;
            }
            if (peak < packet.target) {
                result.exact = false;
                return result;
            }
            result.exact = true;
            for (std::size_t panel = 0; panel < packet.tapes.size(); ++panel) {
                result.witness[panel] = a.origins[panel] + b.origins[panel];
            }
        }
    }
    return result;
}
}  // namespace

int main(int argc, char** argv) {
    if (argc != 2 || (std::string(argv[1]) != "optimize" &&
                      std::string(argv[1]) != "replay")) {
        return 2;
    }
    const bool solve = std::string(argv[1]) == "optimize";
    std::ios::sync_with_stdio(false);
    int cases;
    std::cin >> cases;
    for (int row = 0; row < cases; ++row) {
        Case packet;
        int panels;
        std::cin >> packet.period >> panels >> packet.target;
        assert(packet.period >= 2 && packet.period <= max_period);
        assert(panels >= 2 && panels <= max_panels);
        packet.tapes.resize(panels);
        for (auto& tape : packet.tapes) {
            std::size_t length;
            std::cin >> length;
            tape.resize(length);
            for (int& rank : tape) {
                std::cin >> rank;
            }
        }
        assert(std::cin.good());
        Origins witness;
        if (solve) {
            const auto result = optimize(packet);
            std::cout << result.common << ' ' << result.best << ' ' << result.checked << ' '
                      << result.pruned << ' ' << result.improved;
            witness = result.witness;
        } else {
            const auto result = split_replay(packet);
            std::cout << result.exact << ' ' << result.combined << ' ' << result.combinations;
            witness = result.witness;
        }
        for (int panel = 0; panel < panels; ++panel) {
            std::cout << ' ' << witness[panel];
        }
        std::cout << '\n';
    }
}
