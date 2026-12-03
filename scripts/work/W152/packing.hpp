#ifndef W152_PACKING_HPP
#define W152_PACKING_HPP

#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <queue>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

constexpr int MAX_FIELD = 83;
using Pair = std::array<int, 2>;
using Arrows = std::array<std::vector<Pair>, 2>;

inline void require(bool valid, const char* message) {
    if (!valid) throw std::runtime_error(message);
}

inline int mod(int value, int p) {
    const int residue = value % p;
    return residue < 0 ? residue + p : residue;
}

struct Mask {
    uint64_t lo = 0;
    uint64_t hi = 0;

    void set(int bit) {
        if (bit < 64) lo |= uint64_t{1} << bit;
        else hi |= uint64_t{1} << (bit - 64);
    }

    bool has(int bit) const {
        return bit < 64 ? (lo >> bit) & 1 : (hi >> (bit - 64)) & 1;
    }

    bool any() const { return lo || hi; }
    int size() const { return __builtin_popcountll(lo) + __builtin_popcountll(hi); }

    int pop() {
        if (lo) {
            const int bit = __builtin_ctzll(lo);
            lo &= lo - 1;
            return bit;
        }
        const int bit = __builtin_ctzll(hi);
        hi &= hi - 1;
        return 64 + bit;
    }

    Mask operator&(Mask other) const { return {lo & other.lo, hi & other.hi}; }
    Mask operator|(Mask other) const { return {lo | other.lo, hi | other.hi}; }
    Mask without(Mask other) const { return {lo & ~other.lo, hi & ~other.hi}; }
    bool operator==(Mask other) const { return lo == other.lo && hi == other.hi; }
};

struct Edge {
    int from;
    int to;
    int map;
};

struct Arc {
    int label;
    int edge;
    bool forward;
};

struct Packet {
    int p;
    std::vector<int> labels;
    std::vector<Edge> edges;
    std::vector<std::vector<Arc>> neighbors;
    std::vector<int> inverses;
    std::vector<bool> square;

    Packet(int order, const std::vector<int>& alphabet, const Arrows& maps,
           const std::vector<int>& anchors = {})
        : p(order), labels(anchors), inverses(p), square(p) {
        require(static_cast<int>(alphabet.size()) == p &&
                std::is_sorted(alphabet.begin(), alphabet.end()) &&
                std::adjacent_find(alphabet.begin(), alphabet.end()) == alphabet.end(),
                "invalid alphabet");
        for (int a = 1; a < p; ++a) {
            square[a * a % p] = true;
            for (int b = 1; b < p; ++b) {
                if (a * b % p == 1) inverses[a] = b;
            }
        }
        for (const auto& map : maps) {
            for (const auto [from, to] : map) {
                labels.push_back(from);
                labels.push_back(to);
            }
        }
        std::sort(labels.begin(), labels.end());
        labels.erase(std::unique(labels.begin(), labels.end()), labels.end());
        for (const int label : alphabet) {
            if (labels.size() >= 2) break;
            if (std::find(labels.begin(), labels.end(), label) == labels.end()) {
                labels.push_back(label);
            }
        }
        std::sort(labels.begin(), labels.end());
        const auto rank = [&](int label) {
            require(std::binary_search(alphabet.begin(), alphabet.end(), label),
                    "arrow endpoint outside the alphabet");
            return static_cast<int>(
                std::lower_bound(labels.begin(), labels.end(), label) - labels.begin());
        };
        neighbors.resize(labels.size());
        for (int m = 0; m < 2; ++m) {
            for (const auto [x, y] : maps[m]) {
                const int from = rank(x), to = rank(y);
                const int i = static_cast<int>(edges.size());
                edges.push_back({from, to, m});
                neighbors[from].push_back({to, i, true});
                if (from != to) neighbors[to].push_back({from, i, false});
            }
        }
    }

    bool replay(Pair slopes, Pair shifts, const std::vector<int>& chart) const {
        if (chart.size() != labels.size()) return false;
        Mask occupied;
        for (int value : chart) {
            if (value < 0 || value >= p || occupied.has(value)) return false;
            occupied.set(value);
        }
        for (const auto [from, to, map] : edges) {
            if (chart[to] != (slopes[map] * chart[from] + shifts[map]) % p) return false;
        }
        return true;
    }
};

struct Gauge {
    int zero;
    int one;
    int intercept_map;
    int intercept;
};

inline Gauge choose_gauge(const Packet& packet, Pair slopes, bool reverse) {
    const auto first = std::find_if(packet.edges.begin(), packet.edges.end(),
                                    [](Edge edge) { return edge.from != edge.to; });
    if (first == packet.edges.end()) {
        const int last = static_cast<int>(packet.labels.size()) - 1;
        return reverse ? Gauge{last, last - 1, -1, 0} : Gauge{0, 1, -1, 0};
    }
    if (!reverse) return {first->from, first->to, first->map, 1};
    const auto last = std::find_if(packet.edges.rbegin(), packet.edges.rend(),
                                   [](Edge edge) { return edge.from != edge.to; });
    return {last->to, last->from, last->map, mod(-slopes[last->map], packet.p)};
}

struct Placement {
    Mask occupied;
    int root;
};

struct Domain {
    std::vector<int> labels;
    std::vector<Placement> placements;

    void add(Mask occupied, int root) {
        if (std::none_of(placements.begin(), placements.end(),
                         [&](const Placement& row) { return row.occupied == occupied; })) {
            placements.push_back({occupied, root});
        }
    }
};

struct Budget {
    double deadline;
    long long limit;
    long long nodes = 0;

    bool time_left() const {
        return static_cast<double>(std::clock()) / CLOCKS_PER_SEC < deadline;
    }

    bool enter() {
        if (nodes >= limit || ((nodes & 255) == 0 && !time_left())) return false;
        ++nodes;
        return true;
    }
};

struct Result {
    char status = 'I';
    Pair shifts{};
    std::vector<int> chart;
    long long intercepts = 0;
    long long packable_intercepts = 0;
};

Result solve_primary(const Packet&, Pair slopes, Budget&);
Result solve_cover(const Packet&, Pair slopes, Budget&);

struct CellResult {
    Result result;
    long long nodes = 0;
};

std::vector<CellResult> fixed_primary(const Packet&, Pair slopes, Gauge,
                                      const std::vector<Pair>& shifts, double deadline, long long cap);
std::vector<CellResult> fixed_cover(const Packet&, Pair slopes, Gauge,
                                    const std::vector<Pair>& shifts, double deadline, long long cap);

#endif
