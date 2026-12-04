// Maximum compatible set of independently originated tracks under one chart.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace {
constexpr int track_count = 9;
constexpr int alphabet = 83;
constexpr int opening = 24;
using Mapping = std::array<int, alphabet>;
using Bodies = std::array<std::string, track_count>;

struct Row {
    int track, start;
    std::string_view word;
};

struct Edge {
    int source, destination;
    Mapping forward, inverse;
    std::vector<std::pair<int, int>> arrows;
};

struct Result {
    int count = 0;
    int moved = 0;
    std::vector<int> best;
    std::vector<int> strict;
    std::uint64_t nodes = 0;
};

class Graph {
public:
    explicit Graph(const Bodies& bodies, int width) {
        std::map<std::string, std::vector<int>> signatures;
        for (int i = 0; i < track_count; ++i) {
            for (int s = opening; s + width <= static_cast<int>(bodies[i].size()); ++s) {
                std::string_view word = std::string_view(bodies[i]).substr(s, width);
                std::string signature;
                Mapping previous;
                previous.fill(-1);
                for (int p = 0; p < width; ++p) {
                    int& first = previous[static_cast<unsigned char>(word[p])];
                    if (first < 0) {
                        first = p;
                    }
                    signature.push_back(static_cast<char>(first));
                }
                signatures[signature].push_back(static_cast<int>(rows.size()));
                rows.push_back({i, s, word});
            }
        }
        for (const auto& entry : signatures) {
            const auto& group = entry.second;
            for (int first : group) {
                for (int second : group) {
                    if (first != second) {
                        make_edge(first, second, width);
                    }
                }
            }
        }
        const std::size_t chunks = (edges.size() + 63) / 64;
        adjacent.assign(edges.size(), std::vector<std::uint64_t>(chunks));
        degrees.assign(edges.size(), 0);
        for (std::size_t i = 0; i < edges.size(); ++i) {
            for (std::size_t j = i + 1; j < edges.size(); ++j) {
                if (!agree(edges[i], edges[j])) {
                    continue;
                }
                adjacent[i][j / 64] |= std::uint64_t(1) << (j % 64);
                adjacent[j][i / 64] |= std::uint64_t(1) << (i % 64);
                ++degrees[i];
                ++degrees[j];
                ++pair_count;
            }
        }
    }

    void solve() {
        std::vector<int> candidates;
        for (std::size_t i = 0; i < edges.size(); ++i) {
            candidates.push_back(static_cast<int>(i));
        }
        std::stable_sort(candidates.begin(), candidates.end(),
                         [this](int a, int b) { return degrees[a] < degrees[b]; });
        std::vector<int> chosen;
        search(candidates, chosen, 0);
    }

    void emit() const {
        std::cout << rows.size() << ' ' << edges.size() << ' ' << pair_count << ' '
                  << result.nodes << ' ' << result.count << ' ' << result.moved << ' '
                  << result.strict.size();
        emit_path(result.best);
        emit_path(result.strict);
        std::cout << '\n';
    }

private:
    std::vector<Row> rows;
    std::vector<Edge> edges;
    std::vector<std::vector<std::uint64_t>> adjacent;
    std::vector<int> degrees;
    std::uint64_t pair_count = 0;
    Result result;

    void make_edge(int first, int second, int width) {
        Edge edge{first, second, {}, {}, {}};
        edge.forward.fill(-1);
        edge.inverse.fill(-1);
        for (int p = 0; p < width; ++p) {
            int a = static_cast<unsigned char>(rows[first].word[p]);
            int b = static_cast<unsigned char>(rows[second].word[p]);
            if (edge.forward[a] < 0) {
                edge.forward[a] = b;
                edge.inverse[b] = a;
                edge.arrows.emplace_back(a, b);
            }
            assert(edge.forward[a] == b && edge.inverse[b] == a);
        }
        edges.push_back(std::move(edge));
    }

    bool agree(const Edge& a, const Edge& b) const {
        if (rows[a.source].track == rows[b.source].track ||
            rows[a.destination].track == rows[b.destination].track) {
            return false;
        }
        for (const auto& [x, y] : a.arrows) {
            if ((b.forward[x] >= 0 && b.forward[x] != y) ||
                (b.inverse[y] >= 0 && b.inverse[y] != x)) {
                return false;
            }
        }
        return true;
    }

    bool moved(int edge) const {
        return rows[edges[edge].source].track != rows[edges[edge].destination].track;
    }

    bool diverse(const std::vector<int>& path) const {
        std::vector<std::string_view> distinct;
        for (const int index : path) {
            const auto word = rows[edges[index].source].word;
            if (std::find(distinct.begin(), distinct.end(), word) == distinct.end()) {
                distinct.push_back(word);
            }
        }
        return distinct.size() >= 7;
    }

    void search(std::vector<int>& candidates, std::vector<int>& chosen, int moves) {
        ++result.nodes;
        const int size = static_cast<int>(chosen.size());
        if (std::pair(size, moves) > std::pair(result.count, result.moved)) {
            result.count = size;
            result.moved = moves;
            result.best = chosen;
        }
        if (result.strict.empty() && size == track_count && moves >= 3 && diverse(chosen)) {
            result.strict = chosen;
        }
        while (!candidates.empty()) {
            unsigned sources = 0, destinations = 0, moving = 0;
            for (const int index : candidates) {
                const int from = rows[edges[index].source].track;
                const int to = rows[edges[index].destination].track;
                sources |= 1U << from;
                destinations |= 1U << to;
                if (from != to) {
                    moving |= 1U << from;
                }
            }
            const int add = std::min(__builtin_popcount(sources), __builtin_popcount(destinations));
            const int move_bound = moves + std::min(add, __builtin_popcount(moving));
            const bool can_improve = std::pair(size + add, move_bound) > std::pair(result.count, result.moved);
            const bool can_qualify = result.strict.empty() && size + add == track_count && move_bound >= 3;
            if (!can_improve && !can_qualify) {
                return;
            }
            const int next = candidates.back();
            candidates.pop_back();
            const auto& linked = adjacent[next];
            std::vector<int> retained;
            for (const auto other : candidates) {
                if ((linked[other / 64] >> (other % 64)) & 1U) {
                    retained.push_back(other);
                }
            }
            chosen.push_back(next);
            search(retained, chosen, moves + moved(next));
            chosen.pop_back();
        }
    }

    void emit_path(const std::vector<int>& path) const {
        for (int index : path) {
            const auto& edge = edges[index];
            const auto& lhs = rows[edge.source];
            const auto& rhs = rows[edge.destination];
            std::cout << ' ' << lhs.track << ' ' << lhs.start << ' ' << rhs.track << ' ' << rhs.start;
        }
    }
};
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int width;
    while (std::cin >> width) {
        assert(width >= 1 && width <= 25);
        Bodies bodies;
        for (auto& body : bodies) {
            int length;
            std::cin >> length;
            assert(length >= opening + width);
            body.resize(length);
            for (char& cell : body) {
                int label;
                std::cin >> label;
                assert(label >= 0 && label < alphabet);
                cell = static_cast<char>(label);
            }
        }
        if (!std::cin) {
            return 1;
        }
        Graph graph(bodies, width);
        graph.solve();
        graph.emit();
    }
}
