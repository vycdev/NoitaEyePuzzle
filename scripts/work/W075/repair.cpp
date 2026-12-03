// Exhaust assignments near the 45 ways to merge a ten-chart placement.
#include "chart_native.hpp"

#include <array>
#include <cstdlib>
#include <iomanip>
#include <iostream>

using Placement = std::vector<Edge>;
constexpr int merged_charts = 9;

struct Repair {
    const int labels;
    const Maps maps;
    const int map_count;
    const Mask full;
    Budget budget;
    Equality equal;
    Placement placement, base;
    std::array<unsigned, merged_charts> occupied{};
    std::vector<unsigned> visit_stamp;
    unsigned stamp = 0;
    std::vector<std::vector<int>> charts;
    int exact_radius = -1, active_radius = -1, active_merge = -1;
    std::vector<std::array<std::uint64_t, 4>> rounds;
    std::uint64_t subsets = 0, refill_nodes = 0, full_layouts = 0, coloring_nodes = 0;

    Repair(int n, Maps packet, double limit)
        : labels(n), maps(std::move(packet)), map_count(int(maps.size())), full((Mask{1} << map_count) - 1),
          budget{std::clock(), limit}, equal(n, merged_charts), placement(map_count),
          visit_stamp(Mask{1} << map_count) {}

    Mask obstruction(Mask kept) const {
        std::array<std::array<int, merged_charts>, merged_charts> owner;
        for (auto &row : owner) row.fill(-1);
        for (Mask bits = kept; bits;) {
            int map = take_first(bits);
            auto [a, b] = base[map];
            if (a == b) return Mask{1} << map;
            if (owner[a][b] >= 0) return (Mask{1} << map) | (Mask{1} << owner[a][b]);
            owner[a][b] = owner[b][a] = map;
        }

        const int vertices = merged_charts * labels;
        std::vector<std::vector<Edge>> graph(vertices);
        for (Mask bits = kept; bits;) {
            int map = take_first(bits);
            auto [from, to] = base[map];
            for (auto [x, y] : maps[map]) {
                int a = from * labels + x, b = to * labels + y;
                graph[a].emplace_back(b, map);
                graph[b].emplace_back(a, map);
            }
        }
        std::vector<int> parent(vertices, -2), incoming(vertices, -1), height(vertices, 0), pending;
        pending.reserve(vertices);
        for (int root = 0; root < vertices; ++root) {
            if (parent[root] != -2 || graph[root].empty()) continue;
            std::array<int, merged_charts> encounter;
            encounter.fill(-1);
            parent[root] = -1;
            pending.clear();
            pending.push_back(root);
            for (std::size_t next = 0; next < pending.size(); ++next) {
                int node = pending[next];
                int chart = node / labels;
                if (encounter[chart] >= 0) {
                    int a = node, b = encounter[chart];
                    Mask path = 0;
                    while (a != b) {
                        if (height[a] < height[b]) std::swap(a, b);
                        path |= Mask{1} << incoming[a];
                        a = parent[a];
                    }
                    return path;
                }
                encounter[chart] = node;
                for (auto [other, map] : graph[node]) {
                    if (parent[other] != -2) continue;
                    parent[other] = node;
                    height[other] = height[node] + 1;
                    incoming[other] = map;
                    pending.push_back(other);
                }
            }
        }
        return 0;
    }

    void set_pair(int map, int a, int b, bool add) {
        placement[map] = add ? Edge{a, b} : Edge{-1, -1};
        occupied[a] ^= 1u << b;
        occupied[b] ^= 1u << a;
    }

    bool refill(Mask missing) {
        if ((++refill_nodes & 63) == 1) budget.check();
        if (!missing) {
            ++full_layouts;
            Coloring color(labels, merged_charts, equal, budget);
            charts = color.finish();
            coloring_nodes += color.nodes;
            return !charts.empty();
        }
        const auto checkpoint = equal.mark();
        const std::uint64_t before = equal.equal_vertex_pairs();
        struct Option { Edge pair; std::uint64_t cost; };
        int selected = -1;
        std::vector<Option> best;
        for (Mask bits = missing; bits;) {
            int map = take_first(bits);
            std::vector<Option> options;
            for (int a = 0; a < merged_charts; ++a) {
                for (int b = 0; b < merged_charts; ++b) {
                    if (a == b || occupied[a] & (1u << b)) continue;
                    if (equal.add(a, b, maps[map])) {
                        options.push_back({{a, b}, equal.equal_vertex_pairs() - before});
                    }
                    equal.rewind(checkpoint);
                    if (selected >= 0 && options.size() >= best.size()) break;
                }
                if (selected >= 0 && options.size() >= best.size()) break;
            }
            if (options.empty()) return false;
            if (selected < 0 || options.size() < best.size()) {
                selected = map;
                best = std::move(options);
            }
        }

        std::stable_sort(best.begin(), best.end(), [&](const Option &x, const Option &y) {
            if ((x.pair == base[selected]) != (y.pair == base[selected])) return x.pair == base[selected];
            return x.cost < y.cost;
        });
        for (const auto &option : best) {
            auto [a, b] = option.pair;
            if (!equal.add(a, b, maps[selected])) std::abort();
            set_pair(selected, a, b, true);
            if (refill(missing ^ (Mask{1} << selected))) return true;
            set_pair(selected, a, b, false);
            equal.rewind(checkpoint);
        }
        return false;
    }

    bool repair(Mask kept) {
        if (visit_stamp[kept] == stamp) return false;
        visit_stamp[kept] = stamp;
        if ((++subsets & 63) == 1) budget.check();
        const int removed = map_count - std::popcount(kept);
        Mask conflict = obstruction(kept);
        if (!conflict) {
            equal.rewind(0);
            occupied.fill(0);
            std::fill(placement.begin(), placement.end(), Edge{-1, -1});
            for (Mask bits = kept; bits;) {
                int map = take_first(bits);
                auto [a, b] = base[map];
                if (!equal.add(a, b, maps[map])) std::abort();
                set_pair(map, a, b, true);
            }
            if (refill(full ^ kept)) return true;
        }
        if (removed >= active_radius) return false;
        for (Mask choices = conflict ? conflict : kept; choices;) {
            int map = take_first(choices);
            if (repair(kept ^ (Mask{1} << map))) return true;
        }
        return false;
    }

    void run(const std::vector<Placement> &candidates, int radius) {
        for (active_radius = 0; active_radius <= radius; ++active_radius) {
            for (active_merge = 0; active_merge < int(candidates.size()); ++active_merge) {
                budget.check();
                base = candidates[active_merge];
                ++stamp;
                if (repair(full)) return;
            }
            exact_radius = active_radius;
            rounds.push_back({subsets, refill_nodes, full_layouts, coloring_nodes});
        }
    }

    void output(bool capped) const {
        std::cout << "{\"status\":\"" << (!charts.empty() ? "SAT" : (capped ? "UNKNOWN" : "FINISHED"))
                  << "\",\"completed_radius\":" << exact_radius << ",\"active_radius\":" << active_radius
                  << ",\"active_merge\":" << active_merge << ",\"subsets\":" << subsets
                  << ",\"refill_nodes\":" << refill_nodes << ",\"full_layouts\":" << full_layouts
                  << ",\"coloring_nodes\":" << coloring_nodes << ",\"cpu_s\":" << std::setprecision(9) << budget.elapsed()
                  << ",\"completed_radii_cumulative\":[";
        for (int i = 0; i < int(rounds.size()); ++i) {
            auto [s, r, f, c] = rounds[i];
            std::cout << (i ? ",[" : "[") << s << ',' << r << ',' << f << ',' << c << ']';
        }
        std::cout << ']';
        if (!charts.empty()) {
            std::cout << ",\"witness\":{\"pairs\":[";
            for (int i = 0; i < map_count; ++i) {
                auto [a, b] = placement[i];
                std::cout << (i ? ",[" : "[") << a << ',' << b << ']';
            }
            std::cout << "],\"charts\":[";
            for (int i = 0; i < int(charts.size()); ++i) {
                std::cout << (i ? ",[" : "[");
                for (int j = 0; j < int(charts[i].size()); ++j) {
                    std::cout << (j ? "," : "") << charts[i][j];
                }
                std::cout << ']';
            }
            std::cout << "]}";
        }
        std::cout << "}\n";
    }
};

int main() {
    int labels, map_count, radius, cases;
    double seconds;
    if (!(std::cin >> labels >> map_count >> radius >> cases >> seconds)) return 1;
    Maps packet(map_count);
    for (auto &arrows : packet) {
        int size;
        std::cin >> size;
        arrows.resize(size);
        for (auto &[x, y] : arrows) std::cin >> x >> y;
    }
    std::vector<Placement> candidates(cases, Placement(map_count));
    for (auto &pairs : candidates) {
        for (auto &[a, b] : pairs) std::cin >> a >> b;
    }
    Repair repair(labels, std::move(packet), seconds);
    bool capped = false;
    try { repair.run(candidates, radius); }
    catch (const Capped &) { capped = true; }
    repair.output(capped);
}
