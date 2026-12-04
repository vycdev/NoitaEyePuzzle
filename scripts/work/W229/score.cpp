// W229 reference-menu scorer. Input contains training runes and opaque menus.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstddef>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
constexpr int ring = 83;
constexpr int radix = 32;
constexpr int other_rank = radix - 1;
constexpr int relative_pair = ring * ring;
constexpr int relative_triple = relative_pair * ring;
constexpr int absolute_pair = radix * radix;
constexpr int absolute_triple = absolute_pair * radix;
constexpr int absolute_quad = absolute_triple * radix;
constexpr std::array<int, 3> drifts{1, -1, 3};

using Scores = std::array<double, 3>;
using Chart = std::array<int, ring>;

struct CountTable {
    const int base;
    std::vector<std::uint32_t> joint;
    std::vector<std::uint32_t> prefix;

    CountTable(int radix_value, int capacity)
        : base(radix_value), joint(capacity), prefix(capacity / base) {}

    void add(int gram) {
        ++joint[gram];
        ++prefix[gram / base];
    }

    double probability(int gram) const {
        return (joint[gram] + 1.0) / (prefix[gram / base] + ring);
    }
};

struct Models {
    CountTable relative3{ring, relative_pair};
    CountTable relative4{ring, relative_triple};
    CountTable absolute3{radix, absolute_triple};
    CountTable absolute4{radix, absolute_quad};

    std::vector<Scores> absolute_logs = std::vector<Scores>(absolute_quad);

    static int diff(int left, int first) {
        const int distance = left - first;
        return distance < 0 ? distance + ring : distance;
    }

    static Scores logs(double three, double four) {
        return {std::log(three), std::log(four), std::log((three + four) * 0.5)};
    }

    static int compressed(int coordinate) {
        // The entire orbit outside the source palette has zero corpus counts.
        return coordinate < 30 ? coordinate : other_rank;
    }

    void add_rune(const std::vector<int>& rune) {
        for (std::size_t pos = 2; pos < rune.size(); ++pos) {
            const int a = rune[pos - 2];
            const int b = rune[pos - 1];
            const int c = rune[pos];
            if (a >= 30 || b >= 30 || c >= 30) {
                throw std::runtime_error("Training text outside the declared alphabet");
            }
            relative3.add(diff(b, a) * ring + diff(c, a));
            const int triple = (a * radix + b) * radix + c;
            absolute3.add(triple);
            if (pos >= 3) {
                const int start = rune[pos - 3];
                relative4.add((diff(a, start) * ring + diff(b, start)) * ring + diff(c, start));
                absolute4.add(start * absolute_triple + triple);
            }
        }
    }

    void prepare_absolute_logs() {
        for (int gram = 0; gram < absolute_quad; ++gram) {
            absolute_logs[gram] = logs(absolute3.probability(gram % absolute_triple),
                                       absolute4.probability(gram));
        }
    }

    Scores relative(const std::vector<int>& values) const {
        Scores totals{};
        for (std::size_t pos = 3; pos < values.size(); ++pos) {
            const int a = values[pos - 3];
            const int b = values[pos - 2];
            const int c = values[pos - 1];
            const int d = values[pos];
            const int index_three = diff(c, b) * ring + diff(d, b);
            const int index_four = (diff(b, a) * ring + diff(c, a)) * ring + diff(d, a);
            const Scores terms = logs(relative3.probability(index_three),
                                      relative4.probability(index_four));
            for (std::size_t arm = 0; arm < totals.size(); ++arm) {
                totals[arm] += terms[arm];
            }
        }
        return totals;
    }

    Scores marginal(const std::vector<int>& values) const {
        std::array<Scores, ring> baselines{};
        std::array<int, 2 * ring> packed{};
        for (int i = 0; i < 2 * ring; ++i) {
            packed[i] = compressed(i % ring);
        }
        for (int base = 0; base < ring; ++base) {
            Scores& totals = baselines[base];
            int prefix = (packed[values[0] + base] * radix + packed[values[1] + base]) * radix
                       + packed[values[2] + base];
            for (std::size_t pos = 3; pos < values.size(); ++pos) {
                const int gram = prefix * radix + packed[values[pos] + base];
                const Scores& terms = absolute_logs[gram];
                for (std::size_t arm = 0; arm < totals.size(); ++arm) {
                    totals[arm] += terms[arm];
                }
                prefix = gram % absolute_triple;
            }
        }
        Scores totals{};
        for (std::size_t arm = 0; arm < totals.size(); ++arm) {
            double maximum = baselines.front()[arm];
            for (const Scores& values_at_base : baselines) {
                maximum = std::max(maximum, values_at_base[arm]);
            }
            double sum = 0;
            for (const Scores& values_at_base : baselines) {
                sum += std::exp(values_at_base[arm] - maximum);
            }
            totals[arm] = maximum + std::log(sum / ring);
        }
        return totals;
    }
};

std::vector<int> read_ranks() {
    int length;
    if (!(std::cin >> length) || length < 4) {
        throw std::runtime_error("Missing or short rank string");
    }
    std::vector<int> ranks(length);
    for (int& rank : ranks) {
        if (!(std::cin >> rank) || rank < 0 || rank >= ring) {
            throw std::runtime_error("Invalid rank");
        }
    }
    return ranks;
}

std::vector<int> dedrift(const std::vector<int>& body, const Chart& chart, int drift) {
    std::vector<int> values;
    values.reserve(body.size());
    int correction = 0;
    for (int glyph : body) {
        const int lifted = chart[glyph] + correction;
        values.push_back(lifted >= ring ? lifted - ring : lifted);
        correction = (correction - drift + ring) % ring;
    }
    return values;
}

void score_case(const Models& models) {
    int chart_count, body_count;
    if (!(std::cin >> chart_count >> body_count) || chart_count < 1 || body_count < 1) {
        throw std::runtime_error("Invalid menu dimensions");
    }
    std::vector<Chart> charts(chart_count);
    for (Chart& chart : charts) {
        std::array<bool, ring> seen{};
        for (int& value : chart) {
            if (!(std::cin >> value) || value < 0 || value >= ring || seen[value]) {
                throw std::runtime_error("Nonpermutation in supplied menu");
            }
            seen[value] = true;
        }
    }
    std::vector<std::vector<int>> bodies;
    for (int index = 0; index < body_count; ++index) {
        bodies.push_back(read_ranks());
    }
    for (const Chart& chart : charts) {
        for (int drift : drifts) {
            Scores relative_sums{}, absolute_sums{};
            for (const auto& body : bodies) {
                const auto values = dedrift(body, chart, drift);
                const auto relative = models.relative(values);
                const auto absolute = models.marginal(values);
                for (std::size_t arm = 0; arm < relative.size(); ++arm) {
                    relative_sums[arm] += relative[arm];
                    absolute_sums[arm] += absolute[arm];
                }
            }
            for (double score : relative_sums) {
                std::cout << score << ' ';
            }
            std::cout << absolute_sums[0] << ' ' << absolute_sums[1] << ' ' << absolute_sums[2] << '\n';
        }
    }
}
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cout << std::setprecision(17);
    Models models;
    int rune_count;
    if (!(std::cin >> rune_count) || rune_count < 1) {
        return 2;
    }
    for (int index = 0; index < rune_count; ++index) {
        models.add_rune(read_ranks());
    }
    models.prepare_absolute_logs();
    int case_count;
    if (!(std::cin >> case_count) || case_count < 0) {
        return 2;
    }
    for (int index = 0; index < case_count; ++index) {
        score_case(models);
    }
}
