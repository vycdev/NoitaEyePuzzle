// Search chart placements with a soft cost for equality collisions.
#include "chart_native.hpp"

#include <array>
#include <cmath>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <random>

constexpr int k = 9;
constexpr int edge_count = k * (k - 1) / 2;
constexpr int replicas = 8;
constexpr std::array<double, replicas> temperature{.12, .26, .50, .90, 1.5, 2.4, 4, 7};
using Layout = std::vector<int>;

struct Cost {
    int collisions = 0, pairs = 0;
    double value() const { return collisions + pairs / 4096.0; }
};

struct Search {
    struct State { Layout layout; Cost cost; };
    const int labels;
    const Maps maps;
    Budget budget;
    std::mt19937 random;
    std::uniform_real_distribution<double> chance;
    std::array<Edge, 2 * edge_count> orientation;
    int slot[k][k]{};
    std::vector<std::array<std::vector<Edge>, 2 * edge_count>> physical;
    std::array<State, replicas> states;
    State best{{}, {9999, 0}};
    std::vector<std::vector<int>> charts;
    Layout witness;
    std::uint64_t evaluations = 0, sweeps = 0, accepts = 0, zeros = 0, color_caps = 0, exchanges = 0;

    Search(int n, Maps packet, double limit, unsigned seed)
        : labels(n), maps(std::move(packet)), budget{std::clock(), limit}, random(seed), physical(maps.size()) {
        int next = 0;
        for (int a = 0; a < k; ++a) {
            for (int b = a + 1; b < k; ++b) {
                slot[a][b] = next;
                orientation[next++] = {a, b};
                slot[b][a] = next;
                orientation[next++] = {b, a};
            }
        }
        for (int m = 0; m < int(maps.size()); ++m) {
            for (int p = 0; p < int(orientation.size()); ++p) {
                auto [a, b] = orientation[p];
                for (auto [x, y] : maps[m]) physical[m][p].emplace_back(a * labels + x, b * labels + y);
            }
        }
    }

    Cost evaluate(const Layout &layout) {
        ++evaluations;
        std::array<int, k * max_alphabet> parent, size;
        std::array<unsigned, k * max_alphabet> mask;
        for (int i = 0; i < k * labels; ++i) {
            parent[i] = i;
            size[i] = 1;
            mask[i] = 1u << (i / labels);
        }
        auto root = [&](int v) {
            while (parent[v] != v) {
                parent[v] = parent[parent[v]];
                v = parent[v];
            }
            return v;
        };
        Cost cost;
        for (int m = 0; m < int(layout.size()); ++m) {
            if (layout[m] < 0) continue;
            for (auto [a, b] : physical[m][layout[m]]) {
                a = root(a);
                b = root(b);
                if (a == b) continue;
                if (size[a] < size[b]) std::swap(a, b);
                cost.collisions += std::popcount(mask[a] & mask[b]);
                cost.pairs += size[a] * size[b];
                parent[b] = a;
                size[a] += size[b];
                mask[a] |= mask[b];
            }
        }
        return cost;
    }

    Layout prepare(const std::vector<Edge> &initial) {
        Layout layout(maps.size(), -1);
        Mask used = 0;
        for (int i = 0; i < int(layout.size()); ++i) {
            auto [a, b] = initial[i];
            if (a < 0 || a == b) continue;
            int place = slot[a][b];
            if (used & (Mask{1} << (place / 2))) continue;
            used |= Mask{1} << (place / 2);
            layout[i] = place;
        }
        for (int i = 0; i < int(layout.size()); ++i) {
            if (layout[i] >= 0) continue;
            int chosen = -1;
            double least = 1e30;
            for (int place = 0; place < int(orientation.size()); ++place) {
                if (used & (Mask{1} << (place / 2))) continue;
                layout[i] = place;
                double cost = evaluate(layout).value();
                if (cost < least) {
                    least = cost;
                    chosen = place;
                }
            }
            layout[i] = chosen;
            used |= Mask{1} << (chosen / 2);
        }
        return layout;
    }

    Layout random_layout() {
        std::vector<int> pairs(edge_count);
        std::iota(pairs.begin(), pairs.end(), 0);
        std::shuffle(pairs.begin(), pairs.end(), random);
        Layout layout;
        for (int i = 0; i < int(maps.size()); ++i) layout.push_back(2 * pairs[i] + (random() & 1));
        return layout;
    }

    Layout mutate(Layout layout) {
        int i = random() % layout.size(), j = random() % layout.size();
        Mask used = 0;
        for (int index = 0; index < int(layout.size()); ++index) {
            if (index != i && index != j) used |= Mask{1} << (layout[index] / 2);
        }
        switch (random() % 4) {
        case 0:
            layout[i] ^= 1;
            break;
        case 1: {
            int proposal = random() % orientation.size();
            if (!(used & (Mask{1} << (proposal / 2))) &&
                (j == i || proposal / 2 != layout[j] / 2)) layout[i] = proposal;
            break;
        }
        case 2:
            if (i != j) {
                std::swap(layout[i], layout[j]);
                layout[i] ^= random() & 1;
                layout[j] ^= random() & 1;
            }
            break;
        case 3: {
            if (i == j) break;
            auto [a, b] = orientation[layout[i]];
            auto [c, d] = orientation[layout[j]];
            bool flip_i = random() & 1, flip_j = random() & 1;
            if (flip_i) std::swap(a, b);
            if (flip_j) std::swap(c, d);
            std::swap(b, d);
            if (a == b || c == d) break;
            if (flip_i) std::swap(a, b);
            if (flip_j) std::swap(c, d);
            int p = slot[a][b], q = slot[c][d];
            if (p / 2 != q / 2 && !(used & ((Mask{1} << (p / 2)) | (Mask{1} << (q / 2))))) {
                layout[i] = p;
                layout[j] = q;
            }
            break;
        }
        }
        return layout;
    }

    bool check(const State &state) {
        if (state.cost.collisions < best.cost.collisions ||
            (state.cost.collisions == best.cost.collisions && state.cost.pairs < best.cost.pairs)) best = state;
        if (state.cost.collisions) return false;
        ++zeros;
        Equality equal(labels, k);
        for (int map = 0; map < int(maps.size()); ++map) {
            auto [a, b] = orientation[state.layout[map]];
            if (!equal.add(a, b, maps[map])) std::abort();
        }
        Budget leaf{std::clock(), std::min(.25, budget.limit - budget.elapsed())};
        Coloring coloring(labels, k, equal, leaf);
        try {
            charts = coloring.finish();
        } catch (const Capped &) {
            ++color_caps;
            budget.check();
        }
        if (charts.empty()) return false;
        witness = state.layout;
        return true;
    }

    void run(const std::vector<std::vector<Edge>> &starts) {
        std::vector<State> seeds;
        for (const auto &start : starts) {
            auto layout = prepare(start);
            seeds.push_back({layout, evaluate(layout)});
            if (check(seeds.back())) return;
        }
        std::stable_sort(seeds.begin(), seeds.end(), [](const auto &a, const auto &b) {
            return a.cost.value() < b.cost.value();
        });
        std::size_t next_seed = 0;
        while (true) {
            budget.check();
            for (int i = 0; i < replicas; ++i) {
                if (i < 3 && !seeds.empty()) states[i] = seeds[next_seed++ % seeds.size()];
                else if (i == 3 && !best.layout.empty()) states[i] = best;
                else {
                    auto layout = random_layout();
                    states[i] = {layout, evaluate(layout)};
                }
                if (check(states[i])) return;
            }
            for (int repeat = 0; repeat < 8192; ++repeat) {
                ++sweeps;
                if ((sweeps & 31) == 1) budget.check();
                for (int i = 0; i < replicas; ++i) {
                    auto layout = mutate(states[i].layout);
                    if (layout == states[i].layout) continue;
                    Cost cost = evaluate(layout);
                    if (!cost.collisions && check({layout, cost})) return;
                    double penalty = cost.value() - states[i].cost.value();
                    if (penalty > 0 && chance(random) >= std::exp(-penalty / temperature[i])) continue;
                    states[i] = {std::move(layout), cost};
                    ++accepts;
                    if (cost.collisions) check(states[i]);
                }
                if ((sweeps & 63) != 0) continue;
                for (int i = (sweeps / 64) % 2; i + 1 < replicas; i += 2) {
                    double penalty = (1 / temperature[i] - 1 / temperature[i + 1]) *
                                     (states[i + 1].cost.value() - states[i].cost.value());
                    if (penalty <= 0 || chance(random) < std::exp(-penalty)) {
                        std::swap(states[i], states[i + 1]);
                        ++exchanges;
                    }
                }
            }
        }
    }

    void print_layout(const Layout &layout) const {
        std::cout << '[';
        for (int i = 0; i < int(layout.size()); ++i) {
            auto [a, b] = orientation[layout[i]];
            std::cout << (i ? ",[" : "[") << a << ',' << b << ']';
        }
        std::cout << ']';
    }

    void print() const {
        std::cout << "{\"status\":\"" << (charts.empty() ? "UNKNOWN" : "SAT") << "\",\"best_collisions\":"
                  << best.cost.collisions << ",\"best_vertex_pairs\":" << best.cost.pairs
                  << ",\"best_layout\":";
        print_layout(best.layout);
        std::cout << ",\"evaluations\":" << evaluations << ",\"sweeps\":" << sweeps
                  << ",\"accepts\":" << accepts << ",\"zero_collision_layouts\":" << zeros
                  << ",\"coloring_caps\":" << color_caps << ",\"exchanges\":" << exchanges
                  << ",\"cpu_s\":" << std::setprecision(9) << budget.elapsed();
        if (!charts.empty()) {
            std::cout << ",\"witness\":{\"pairs\":";
            print_layout(witness);
            std::cout << ",\"charts\":[";
            for (int i = 0; i < int(charts.size()); ++i) {
                std::cout << (i ? ",[" : "[");
                for (int j = 0; j < int(charts[i].size()); ++j) std::cout << (j ? "," : "") << charts[i][j];
                std::cout << ']';
            }
            std::cout << "]}";
        }
        std::cout << "}\n";
    }
};

int main() {
    int labels, map_count, starts;
    double budget;
    unsigned seed;
    if (!(std::cin >> labels >> map_count >> starts >> budget >> seed)) return 1;
    Maps packet(map_count);
    for (auto &arrows : packet) {
        int count;
        std::cin >> count;
        arrows.resize(count);
        for (auto &[x, y] : arrows) std::cin >> x >> y;
    }
    std::vector<std::vector<Edge>> starting(starts, std::vector<Edge>(map_count));
    for (auto &pairs : starting) {
        for (auto &[x, y] : pairs) std::cin >> x >> y;
    }
    Search search(labels, std::move(packet), budget, seed);
    try { search.run(starting); }
    catch (const Capped &) {}
    search.print();
}
