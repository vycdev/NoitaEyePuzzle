// Full-bank version of the SITEPATH endpoint likelihood.
#include <algorithm>
#include <array>
#include <bit>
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
    int a, b, t, u, first, last;
    bool equal;
    int distance;
    uint32_t row_mask;
    std::vector<Hop> hops;
};
struct Evidence {
    int a, b, count, size;
    std::array<int, 12> edges;
};
struct RowEvidence {
    int a, b, event;
};
struct Plan {
    std::vector<int> events;
    std::vector<std::pair<int, int>> edges;
    double confidence = 0.;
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
    std::vector<std::vector<RowEvidence>> row_evidence;
    std::vector<Plan> plans;
    std::vector<int> active;
    std::vector<Vote> votes;
    std::vector<std::vector<int>> touched;
    std::vector<std::array<uint64_t, 2>> outgoing, incoming;
    std::vector<int> starts, ends;
    std::vector<const Plan*> active_plans;
    std::vector<int> text, sizes, reset_at, deck;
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
    void prepare() {
        for (auto& row : row_evidence) row.clear();
        for (int i : learning_paths) {
            const auto& p = paths[i];
            const int start = starts[i], end = ends[i];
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
            if (item.count < 0) {
                const int e = item.edges[0];
                row_evidence[e / (n * (n + 1))].push_back({p.a, p.b, e * 32});
            }
            for (int j = 0; j < item.count; ++j) {
                const int e = item.edges[j];
                row_evidence[e / (n * (n + 1))].push_back({p.a, p.b, e * 32 + item.size});
            }
        }
    }
    uint32_t learn(int withheld) {
        uint32_t enabled = 0;
        std::fill(confidence.begin(), confidence.end(), 0.0);
        using Edge = std::pair<int, int>;
        for (int row = 0; row < letters; ++row) {
            active.clear();
            bool positive = false;
            for (const auto& item : row_evidence[row]) {
                if (withheld != item.a && withheld != item.b) {
                    active.push_back(item.event);
                    positive |= (item.event % 32 != 0);
                }
            }
            if (!positive) continue;
            auto& cache = plans[withheld * letters + row];
            if (active != cache.events) {
                ++stamp;
                touched[row].clear();
                for (int event : active) {
                    const int id = event / 32, size = event % 32;
                    if (!size) {
                        ++access(id, false).avoid;
                    } else {
                        auto& v = access(id, true);
                        ++v.count;
                        v.weight += vote_weight[size];
                    }
                }
                std::vector<Edge> edges, swaps;
                std::fill(outgoing.begin(), outgoing.end(), std::array<uint64_t, 2>{});
                std::fill(incoming.begin(), incoming.end(), std::array<uint64_t, 2>{});
                for (int id : touched[row]) {
                    auto v = get(id);
                    const int a = id / (n + 1) % n, b = id % (n + 1);
                    outgoing[a][b / 64] |= uint64_t{1} << (b % 64);
                    incoming[b][a / 64] |= uint64_t{1} << (a % 64);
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
                    for (int word = 0; word < (n + 63) / 64; ++word) {
                        uint64_t candidates = outgoing[b][word] | incoming[a][word];
                        while (candidates) {
                            const int c = 64 * word + std::countr_zero(candidates);
                            candidates &= candidates - 1;
                            if (a != c && b != c) consider(.45, {{a, b}, {b, c}, {c, a}});
                        }
                    }
                }
                cache.confidence = best <= 0 ? 0. : std::min(.95, best / (best + .75));
                cache.events = active;
                cache.edges = std::move(selected);
            }
            if (!cache.confidence) continue;
            active_plans[row] = &cache;
            confidence[row] = cache.confidence;
            enabled |= uint32_t{1} << row;
        }
        return enabled;
    }

public:
    Scorer(int cards, int a, int size, const int32_t* meta, const int32_t* hops,
           const int32_t* all_text, int messages, const int32_t* lengths)
        : n(cards), letters(a), owner_paths(a), row_evidence(a), plans(a*a), votes(a*n*(n+1)), touched(a), outgoing(n), incoming(n),
          active_plans(a), sizes(lengths, lengths + messages), deck(n),
          confidence(a), survival(25), hazard(25), vote_weight(25) {
        int total = 0;
        for (int length : sizes) total += length;
        text.assign(all_text, all_text + total);
        reset_at.resize(total);
        for (int i = 1; i <= 24; ++i) {
            survival[i] = std::pow(1. - 4. / n, i);
            hazard[i] = (1 - survival[i]) / n;
            vote_weight[i] = i == 1 ? 2. : 1. / std::sqrt(i);
        }
        for (int i = 0; i < size; ++i, meta += 10) {
            auto p = Path{meta[0], meta[1], meta[2] % n, meta[3] % n, meta[8], meta[9],
                          meta[4] != 0, meta[5], 0, {}};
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

    void replay(const uint8_t* bank, uint32_t enabled) {
        int index = 0;
        for (int length : sizes) {
            for (int site = 0; site < n; ++site) deck[site] = site;
            for (int t = 0; t < length; ++t, ++index) {
                const int letter = text[index], clock = t % n;
                reset_at[index] = deck[mod(bank[letter] + clock)];
                if (!(enabled & (uint32_t{1} << letter))) continue;
                const int update = (clock + 1) % n;
                const auto& edges = active_plans[letter]->edges;
                int values[4];
                for (size_t j = 0; j < edges.size(); ++j)
                    values[j] = deck[mod(edges[j].first + update)];
                for (size_t j = 0; j < edges.size(); ++j)
                    deck[mod(edges[j].second + update)] = values[j];
            }
        }
    }

    double score(const uint8_t* bank, double* by_letter) {
        double total = 0.;
        starts.resize(paths.size());
        ends.resize(paths.size());
        for (size_t i = 0; i < paths.size(); ++i) {
            starts[i] = mod(bank[paths[i].a] + paths[i].t);
            ends[i] = mod(bank[paths[i].b] + paths[i].u);
        }
        prepare();
        for (int x = 0; x < letters; ++x) {
            if (owner_paths[x].empty()) {
                if (by_letter) by_letter[x] = 0.;
                continue;
            }
            const uint32_t enabled = learn(x);
            if (!enabled) {
                if (by_letter) by_letter[x] = 0.;
                continue;
            }
            replay(bank, enabled);
            double value = 0., unique_weight = 0.;
            for (int i : owner_paths[x]) {
                const auto& p = paths[i];
                const int start = starts[i], end = ends[i];
                const bool same = reset_at[p.first] == reset_at[p.last];
                if ((start == end) == same) continue;
                double reliability = 1.;
                uint32_t mask = p.row_mask & enabled;
                while (mask) {
                    reliability = std::min(reliability, confidence[std::countr_zero(mask)]);
                    mask &= mask - 1;
                }
                if (reliability == 1.) continue;
                const auto length = p.hops.size();
                double pure = hazard[length] + survival[length] * (start == end);
                double informed = hazard[length] + survival[length] *
                    ((1 - reliability) * (start == end) + reliability * same);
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

extern "C" void* bk1794_create(int n, int a, int count, const int32_t* meta,
                               const int32_t* hops, const int32_t* text, int messages,
                               const int32_t* lengths) {
    return new Scorer(n, a, count, meta, hops, text, messages, lengths);
}
extern "C" void js1789_free(void* data) {
    delete static_cast<Scorer*>(data);
}
extern "C" void js1789_score(void* data, int a, int count, const uint8_t* banks,
                            double* scores, double* letters) {
    for (int i = 0; i < count; ++i)
        scores[i] = static_cast<Scorer*>(data)->score(banks + i*a, letters ? letters + i*a : nullptr);
}

// The historical beam adds pair scores in assignment order, then sorts by
// descending score and the original parent/site index. Skip failed candidates
// immediately. Their scores would have been overwritten by negative infinity.
extern "C" int bk1794_beam(int n, int a, const int* order, int width, int kept,
                           const uint8_t* base, const int32_t* hard, const double* support,
                           uint8_t* output) {
    struct Candidate {
        double score;
        int index;
    };
    auto better = [](const Candidate& x, const Candidate& y) {
        return x.score != y.score ? x.score > y.score : x.index < y.index;
    };
    std::vector<uint8_t> banks(a), next_banks;
    for (int i = 0; i < kept; ++i) banks[i] = base ? base[order[i]] : 0;
    std::vector<double> costs(1, 0.0);
    std::vector<Candidate> candidates;
    for (int depth = kept; depth < a; ++depth) {
        candidates.clear();
        for (int parent = 0; parent < static_cast<int>(costs.size()); ++parent) {
            const auto* prefix = banks.data() + parent * a;
            for (int site = 0; site < n; ++site) {
                double score = costs[parent];
                int j = 0;
                for (; j < depth; ++j) {
                    int d = site - prefix[j];
                    if (d < 0) d += n;
                    const int index = (order[j] * a + order[depth]) * n + d;
                    if (d <= 1 || d >= n - 1 || hard[index]) break;
                    score += support[index];
                }
                if (j == depth) candidates.push_back({score, parent * n + site});
            }
        }
        if (candidates.empty()) return 0;
        if (static_cast<int>(candidates.size()) > width) {
            std::nth_element(candidates.begin(), candidates.begin() + width, candidates.end(), better);
            candidates.resize(width);
        }
        std::sort(candidates.begin(), candidates.end(), better);
        costs.resize(candidates.size());
        next_banks.resize(candidates.size() * a);
        for (size_t i = 0; i < candidates.size(); ++i) {
            const auto [score, index] = candidates[i];
            auto* bank = next_banks.data() + i * a;
            std::copy_n(banks.data() + (index / n) * a, depth, bank);
            bank[depth] = index % n;
            costs[i] = score;
        }
        banks.swap(next_banks);
    }
    for (size_t i = 0; i < costs.size(); ++i) {
        for (int j = 0; j < a; ++j) output[i * a + order[j]] = banks[i * a + j];
    }
    return static_cast<int>(costs.size());
}
