// Exhaustive one-transposition supplied-menu diagnostic, relative order four.
#include <array>
#include <cmath>
#include <cstddef>
#include <iomanip>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
constexpr int ring = 83;
constexpr int pair_count = ring * ring;
constexpr int triple_count = pair_count * ring;
constexpr std::array<int, 3> drifts{1, -1, 3};
using Ranks = std::vector<int>;

int mod(int value) {
    return (value + 4 * ring) % ring;
}

Ranks read_ranks(int width) {
    Ranks body(width);
    for (int& value : body) {
        if (!(std::cin >> value) || value < 0 || value >= ring) {
            throw std::runtime_error("Invalid rank");
        }
    }
    return body;
}

Ranks read_body() {
    int width;
    if (!(std::cin >> width) || width < 4) {
        throw std::runtime_error("Invalid body width");
    }
    return read_ranks(width);
}

int key(int a, int b, int c) {
    return (a * ring + b) * ring + c;
}

std::vector<double> train() {
    std::vector<int> counts(triple_count), prefix(pair_count);
    int runes;
    if (!(std::cin >> runes) || runes != 25) {
        throw std::runtime_error("Expected exactly 25 training runes");
    }
    for (int rune = 0; rune < runes; ++rune) {
        const auto text = read_body();
        for (std::size_t t = 0; t + 3 < text.size(); ++t) {
            const int a = text[t];
            const int index = key(mod(text[t + 1] - a), mod(text[t + 2] - a), mod(text[t + 3] - a));
            ++counts[index];
            ++prefix[index / ring];
        }
    }
    std::vector<double> result(triple_count);
    for (int index = 0; index < triple_count; ++index) {
        result[index] = std::log((counts[index] + 1.0) / (prefix[index / ring] + ring));
    }
    return result;
}

double score(const std::vector<double>& model, const Ranks& body, const Ranks& chart, int drift) {
    double total = 0;
    for (std::size_t t = 0; t + 3 < body.size(); ++t) {
        const int a = chart[body[t]];
        total += model[key(mod(chart[body[t + 1]] - a - drift),
                           mod(chart[body[t + 2]] - a - 2 * drift),
                           mod(chart[body[t + 3]] - a - 3 * drift))];
    }
    return total;
}
}

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::cout << std::setprecision(17);
    const auto model = train();
    int packets;
    if (!(std::cin >> packets) || packets < 1) {
        return 2;
    }
    for (int packet = 0; packet < packets; ++packet) {
        int chart_count, body_count;
        if (!(std::cin >> chart_count >> body_count) || chart_count < 1 || body_count != 6) {
            throw std::runtime_error("Expected six held-out bodies");
        }
        std::vector<Ranks> charts, bodies;
        for (int i = 0; i < chart_count; ++i) {
            charts.push_back(read_ranks(ring));
        }
        for (int i = 0; i < body_count; ++i) {
            bodies.push_back(read_body());
        }
        for (const auto& chart : charts) {
            for (int drift : drifts) {
                double earlier = 0, later = 0;
                for (int i = 0; i < 3; ++i) {
                    earlier += score(model, bodies[i], chart, drift);
                    later += score(model, bodies[i + 3], chart, drift);
                }
                std::cout << later << ' ' << earlier + later << '\n';
            }
        }
    }
}
