#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <set>
#include <stdexcept>
#include <vector>

namespace {

constexpr std::array<int, 9> lengths{99, 103, 118, 102, 137, 124, 119, 120, 114};
constexpr int scored_begin = 25;
constexpr int alphabet = 83;
using Panel = std::vector<unsigned char>;
using Packet = std::array<Panel, lengths.size()>;

Packet read(std::istream& input) {
    Packet packet;
    std::set<int> support;
    for (std::size_t j = 0; j < packet.size(); ++j) {
        auto& panel = packet[j];
        panel.resize(lengths[j]);
        if (!input.read(reinterpret_cast<char*>(panel.data()), lengths[j])) {
            throw std::runtime_error("Truncated replay packet");
        }
        if (panel.front() != 66) throw std::runtime_error("Wrong marker");
        for (int i = 1; i < scored_begin; ++i) {
            const int expected = (i - 1) / 2 + ((i % 2 == 0) ? 41 : 0);
            if (panel[i] != expected) throw std::runtime_error("Wrong synthetic head");
        }
        for (std::size_t i = 1; i < panel.size(); ++i) {
            if (panel[i] >= alphabet || panel[i] == panel[i - 1]) {
                throw std::runtime_error("Out-of-range label or double");
            }
            support.insert(panel[i]);
        }
    }
    if (support.size() != alphabet) throw std::runtime_error("Incomplete palette");
    return packet;
}

using EdgeList = std::vector<int>;

EdgeList sorted_edges(const Panel& panel) {
    EdgeList edges;
    edges.reserve(panel.size() - 1);
    for (std::size_t i = 1; i < panel.size(); ++i) {
        edges.push_back(128 * panel[i - 1] + panel[i]);
    }
    std::sort(edges.begin(), edges.end());
    return edges;
}

int repeat_by_diagonal(const Packet& packet) {
    int longest = 0;
    for (const auto& panel : packet) {
        for (int step = 1 + longest; step + scored_begin + longest < static_cast<int>(panel.size()); ++step) {
            int run = 0;
            for (std::size_t i = scored_begin + step; i < panel.size(); ++i) {
                run = panel[i] == panel[i - step] ? run + 1 : 0;
                longest = std::max(longest, std::min(run, step));
            }
        }
    }
    return longest;
}

long double glyph_probability(int state, int rank, int previous) {
    const bool rank_is_lower = rank < 41;
    const bool previous_is_lower = previous < 41;
    // State 0 favors the 41-rank lower half and state 1 the 42-rank upper half.
    if (state == 0) return (rank_is_lower ? 3.0L : 1.0L) / (165 - (previous_is_lower ? 3 : 1));
    return (rank_is_lower ? 1.0L : 3.0L) / (167 - (previous_is_lower ? 1 : 3));
}

long double backward(const Panel& panel, long double rate) {
    std::array<long double, 2> next{1, 1};
    for (int i = static_cast<int>(panel.size()) - 1; i >= scored_begin; --i) {
        std::array<long double, 2> current;
        for (int state = 0; state < 2; ++state) {
            current[state] = glyph_probability(state, panel[i], panel[i - 1])
                * ((1 - rate) * next[state] + rate * next[1 - state]);
        }
        next = current;
    }
    return std::log((next[0] + next[1]) / 2);
}

std::array<long double, 3> likelihood(const Packet& packet) {
    std::array<long double, 3> result{};
    for (const auto& panel : packet) {
        result[0] += backward(panel, 1.0L / 100);
        result[1] += backward(panel, 1.0L / 10);
        result[2] += backward(panel, 11.0L / 200);
    }
    return result;
}

void replay(std::istream& input, std::ostream& out) {
    const Packet parent = read(input);
    std::array<EdgeList, 9> edges;
    for (std::size_t j = 0; j < edges.size(); ++j) edges[j] = sorted_edges(parent[j]);
    const int observed = repeat_by_diagonal(parent);
    std::array<int, 137> hist{};
    ++hist[observed];
    int moved = 0;
    for (int b = 0; b < 199; ++b) {
        const auto candidate = read(input);
        for (std::size_t j = 0; j < candidate.size(); ++j) {
            if (candidate[j].back() != parent[j].back() || sorted_edges(candidate[j]) != edges[j]) {
                throw std::runtime_error("Independent endpoint/bigram audit failed");
            }
            for (std::size_t i = scored_begin; i < candidate[j].size(); ++i) {
                moved += candidate[j][i] != parent[j][i];
            }
        }
        ++hist[repeat_by_diagonal(candidate)];
    }
    int maximum = static_cast<int>(hist.size()) - 1;
    while (hist[maximum] == 0) --maximum;
    int larger = 0;
    for (int k = observed + 1; k <= maximum; ++k) larger += hist[k];
    const auto scores = likelihood(parent);
    const long double peak = std::max(scores[0], scores[1]);
    const long double ratio = peak - scores[2] + std::log(
        (std::exp(scores[0] - peak) + std::exp(scores[1] - peak)) / 2);
    out << observed << '\t' << larger << '\t' << hist[observed] - 1 << '\t' << maximum
        << '\t' << hist[maximum] << '\t' << moved << '\t' << scores[0] << '\t'
        << scores[1] << '\t' << scores[2] << '\t' << ratio << '\n';
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) throw std::runtime_error("Usage: replay PACKETS.bin REPLAY.tsv");
        std::ifstream input(argv[1], std::ios::binary);
        std::ofstream out(argv[2]);
        out << std::setprecision(17);
        out << "repeat\tlarger\tties\tmax_repeat\tat_max\tmoved_cells\t"
            << "log_p_slow\tlog_p_fast\tlog_p_fixed\tlog_lr\n";
        for (int i = 0; i < 288; ++i) replay(input, out);
        if (input.peek() != std::char_traits<char>::eof()) throw std::runtime_error("Extra data");
        out.close();
        if (!out) throw std::runtime_error("Replay write failed");
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
