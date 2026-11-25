// Full-bank version of the SITEPATH endpoint likelihood.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <tuple>
#include <vector>

namespace {
struct Hop {
    int row, clock, direction;
};
struct Path {
    int a, b, t, u;
    bool equal;
    int distance;
    uint32_t row_mask;
    std::vector<Hop> hops;
};
struct Evidence {
    int a, b, count, size;
    std::array<int, 12> edges;
};
struct Vote {
    int stamp = 0, count = 0, avoid = 0;
    double weight = 0;
};

class Scorer {
    const int n, letters;
    std::vector<Path> paths;
    std::vector<std::vector<int>> owner_paths;
    std::vector<int> learning_paths;
    std::vector<Evidence> evidence;
    std::vector<Vote> votes;
    std::vector<std::vector<int>> touched;
    std::vector<int> forward, backward;
    std::vector<double> confidence, survival, hazard, vote_weight;
    int stamp = 0;

    int mod(int v) const { return v < 0 ? v + n : v >= n ? v - n : v; }
    int edge(int row, int source, int destination) const {
        return (row * n + source) * (n + 1) + destination;
    }
    int required(const Hop& hop, int start, int end) const {
        int source = mod(start - hop.clock), destination = mod(end - hop.clock);
        if (hop.direction < 0) std::swap(source, destination);
        return edge(hop.row, source, destination);
    }
    Vote& access(int id, bool track) {
        auto& v = votes[id];
        if (v.stamp != stamp) v = Vote{stamp};
        if (track && !v.count) touched[id / (n * (n + 1))].push_back(id);
        return v;
    }
    Vote get(int id) const {
        const auto& v = votes[id];
        return v.stamp == stamp ? v : Vote{};
    }
    double grade(int row, int source, int destination) const {
        const auto v = get(edge(row, source, destination));
        return v.weight - 1.5 * (v.avoid + get(edge(row, source, n)).avoid);
    }
    void prepare(const uint8_t* bank) {
        evidence.clear();
        for (int i : learning_paths) {
            const auto& p = paths[i];
            const int start = mod(bank[p.a] + p.t), end = mod(bank[p.b] + p.u);
            Evidence item{p.a, p.b, 0, static_cast<int>(p.hops.size()), {}};
            const auto& h = p.hops.front();
            if (p.hops.size() == 1) {
                if (!p.equal && start != end) {
                    item.edges[0] = required(h, start, end);
                    item.count = -1;
                }
                if (p.equal && start == end) {
                    item.edges[0] = edge(h.row, mod(start - h.clock), n);
                    item.count = -1;
                }
            }
            if (p.equal && start != end) {
                for (const auto& hop : p.hops) item.edges[item.count++] = required(hop, start, end);
                std::sort(item.edges.begin(), item.edges.begin() + item.count);
                const auto last = std::unique(item.edges.begin(), item.edges.begin() + item.count);
                item.count = static_cast<int>(last - item.edges.begin());
            }
            if (item.count) evidence.push_back(item);
        }
    }
    uint32_t learn(int withheld) {
        ++stamp;
        uint32_t enabled = 0;
        for (auto& row : touched) row.clear();
        std::fill(confidence.begin(), confidence.end(), 0.0);
        for (const auto& item : evidence) {
            if (item.a == withheld || item.b == withheld) continue;
            if (item.count < 0) {
                ++access(item.edges[0], false).avoid;
                continue;
            }
            for (int j = 0; j < item.count; ++j) {
                auto& v = access(item.edges[j], true);
                ++v.count;
                v.weight += vote_weight[item.size];
            }
        }
        using Edge = std::pair<int, int>;
        for (int row = 0; row < letters; ++row) {
            if (touched[row].empty()) continue;
            std::vector<Edge> edges, swaps;
            for (int id : touched[row]) {
                auto v = get(id);
                const int a = id / (n + 1) % n, b = id % (n + 1);
                if ((v.count >= 2 || v.weight >= 2) && grade(row, a, b) > 0) {
                    edges.emplace_back(a, b);
                    swaps.emplace_back(std::min(a, b), std::max(a, b));
                }
            }
            std::sort(swaps.begin(), swaps.end());
            swaps.erase(std::unique(swaps.begin(), swaps.end()), swaps.end());
            double best = 0.;
            std::vector<Edge> selected;
            auto consider = [&](double penalty, std::initializer_list<Edge> chain) {
                // Match Python 3.12 sum's compensated accumulation for option ties.
                double high = 0., low = 0.;
                for (auto [a, b] : chain) {
                    const double value = grade(row, a, b), next = high + value;
                    low += std::abs(high) >= std::abs(value) ? (high - next) + value : (value - next) + high;
                    high = next;
                }
                double strength = high + low;
                if (penalty == .18 && strength <= 0) return;
                strength -= penalty;
                if (strength > best || (strength == best && strength > 0 &&
                    std::lexicographical_compare(selected.begin(), selected.end(), chain.begin(), chain.end()))) {
                    selected.assign(chain);
                    best = strength;
                }
            };
            for (auto it = swaps.begin(); it != swaps.end(); ++it) {
                const auto [a, b] = *it;
                consider(.18, {{a, b}, {b, a}});
                for (auto jt = it + 1; jt != swaps.end(); ++jt) {
                    const auto [c, d] = *jt;
                    if (a != c && a != d && b != c && b != d)
                        consider(.36, {{a, b}, {b, a}, {c, d}, {d, c}});
                }
            }
            for (auto [a, b] : edges) {
                for (int c = 0; c < n; ++c) {
                    if (a != c && b != c && (get(edge(row, b, c)).weight || get(edge(row, c, a)).weight))
                        consider(.45, {{a, b}, {b, c}, {c, a}});
                }
            }
            if (best <= 0) continue;
            confidence[row] = std::min(.95, best / (best + .75));
            enabled |= uint32_t{1} << row;
            for (int i = 0; i < n; ++i) forward[row*n+i] = backward[row*n+i] = i;
            for (auto [a, b] : selected) {
                forward[row*n+a] = b;
                backward[row*n+b] = a;
            }
        }
        return enabled;
    }

public:
    Scorer(int cards, int a, int size, const int32_t* meta, const int32_t* hops)
        : n(cards), letters(a), owner_paths(a), votes(a*n*(n+1)), touched(a),
          forward(a*n), backward(a*n), confidence(a), survival(25), hazard(25), vote_weight(25) {
        for (int i = 1; i <= 24; ++i) {
            survival[i] = std::pow(1. - 4. / n, i);
            hazard[i] = (1 - survival[i]) / n;
            vote_weight[i] = i == 1 ? 2. : 1. / std::sqrt(i);
        }
        for (int i = 0; i < size; ++i, meta += 8) {
            auto p = Path{meta[0], meta[1], meta[2] % n, meta[3] % n, meta[4] != 0, meta[5], 0, {}};
            const int32_t* next_hop = hops + 3 * meta[6];
            for (int j = 0; j < meta[7]; ++j, next_hop += 3) {
                p.hops.push_back({next_hop[0], next_hop[1] % n, next_hop[2]});
                p.row_mask |= uint32_t{1} << next_hop[0];
            }
            if (p.hops.empty()) continue;
            const int index = static_cast<int>(paths.size());
            if (p.distance <= 12 && (p.equal || p.hops.size() == 1)) learning_paths.push_back(index);
            owner_paths[p.a].push_back(index);
            if (p.a != p.b) owner_paths[p.b].push_back(index);
            paths.push_back(std::move(p));
        }
    }

    double score(const uint8_t* bank, double* by_letter) {
        double total = 0.;
        prepare(bank);
        for (int x = 0; x < letters; ++x) {
            if (owner_paths[x].empty()) {
                if (by_letter) by_letter[x] = 0.;
                continue;
            }
            const uint32_t enabled = learn(x);
            double value = 0., unique_weight = 0.;
            for (int i : owner_paths[x]) {
                const auto& p = paths[i];
                if (!(p.row_mask & enabled)) continue;
                const int start = mod(bank[p.a] + p.t), end = mod(bank[p.b] + p.u);
                int walk = start;
                double reliability = 1.;
                for (const auto& hop : p.hops) {
                    const double c = confidence[hop.row];
                    if (!c) continue;
                    reliability = std::min(reliability, c);
                    const int s = mod(walk - hop.clock);
                    const auto& rows = hop.direction > 0 ? forward : backward;
                    walk = mod(rows[hop.row*n+s] + hop.clock);
                }
                if (reliability == 1. || (start == end) == (walk == end)) continue;
                const auto length = p.hops.size();
                double pure = hazard[length] + survival[length] * (start == end);
                double informed = hazard[length] + survival[length] *
                    ((1 - reliability) * (start == end) + reliability * (walk == end));
                if (!p.equal) {
                    pure = 1. - pure;
                    informed = 1. - informed;
                }
                const double correction = std::log(informed) - std::log(pure);
                value += correction;
                unique_weight += (p.a == p.b ? 1. : .5) * correction;
            }
            if (by_letter) by_letter[x] = value;
            total += unique_weight;
        }
        return total;
    }
};
}  // namespace

extern "C" void* js1789_create(int n, int a, int count, const int32_t* meta, const int32_t* hops) {
    return new Scorer(n, a, count, meta, hops);
}
extern "C" void js1789_free(void* data) {
    delete static_cast<Scorer*>(data);
}
extern "C" void js1789_score(void* data, int a, int count, const uint8_t* banks,
                            double* scores, double* letters) {
    for (int i = 0; i < count; ++i)
        scores[i] = static_cast<Scorer*>(data)->score(banks + i*a, letters ? letters + i*a : nullptr);
}
