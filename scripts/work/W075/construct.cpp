// Bounded construction of shared-chart witnesses with independent pair slots.
#include "chart_native.hpp"

#include <array>
#include <cstdlib>
#include <iomanip>
#include <iostream>
#include <random>

using Placement = std::vector<Edge>;

struct Candidate { int from, to, new_active; std::uint64_t score; };

struct Construct {
    const int labels, chart_count;
    const Maps maps;
    Budget budget;
    std::mt19937 random;
    Equality equal;
    std::vector<int> degree;
    std::vector<unsigned> used;
    Placement placement, best;
    std::vector<std::vector<int>> charts;
    int deepest = 0;
    int restart_nodes = 0;
    bool exact_pass = false, exhausted = false;
    std::uint64_t nodes = 0, restarts = 0, leaves = 0, coloring_nodes = 0, coloring_caps = 0;

    Construct(int n, int k, Maps arrows, double seconds, unsigned seed)
        : labels(n), chart_count(k), maps(std::move(arrows)), budget{std::clock(), seconds}, random(seed),
          equal(n, k), degree(k), used(k), placement(maps.size(), {-1, -1}), best(placement) {}

    void set_pair(int map, int from, int to, bool add) {
        placement[map] = add ? Edge{from, to} : Edge{-1, -1};
        int delta = add ? 1 : -1;
        degree[from] += delta;
        degree[to] += delta;
        used[from] ^= 1u << to;
        used[to] ^= 1u << from;
    }

    std::vector<Edge> available(int active) const {
        std::vector<Edge> pairs;
        for (int i = 0; i < active; ++i) {
            for (int j = i + 1; j < std::min(active + 1, chart_count); ++j) {
                if (used[i] & (1u << j)) continue;
                pairs.emplace_back(i, j);
                pairs.emplace_back(j, i);
            }
        }
        if (active + 1 < chart_count) pairs.emplace_back(active, active + 1);
        return pairs;
    }

    std::vector<Candidate> options(int map, const std::vector<Edge> &pairs, int active, std::size_t stop) {
        std::vector<Candidate> result;
        const auto checkpoint = equal.mark();
        const auto before = equal.equal_vertex_pairs();
        const unsigned jitter = std::array<unsigned, 4>{20, 80, 200, 500}[restarts % 4];
        for (auto [from, to] : pairs) {
            if (equal.add(from, to, maps[map])) {
                auto score = equal.equal_vertex_pairs() - before + 4 * (degree[from] + degree[to]);
                score += random() % jitter;
                result.push_back({from, to, std::max({active, from + 1, to + 1}), score});
            }
            equal.rewind(checkpoint);
            if (result.size() > stop) break;
        }
        return result;
    }

    bool search(int depth, int active) {
        if (!exact_pass && restart_nodes >= 600) return false;
        ++restart_nodes;
        if ((++nodes & 31) == 1) budget.check();
        if (depth > deepest) {
            deepest = depth;
            best = placement;
        }
        if (depth == int(maps.size())) {
            ++leaves;
            Budget leaf{std::clock(), std::min(0.25, budget.limit - budget.elapsed())};
            Coloring color(labels, chart_count, equal, leaf);
            try {
                charts = color.finish();
            } catch (const Capped &) {
                ++coloring_caps;
                budget.check();
            }
            coloring_nodes += color.nodes;
            return !charts.empty();
        }

        std::vector<int> pending;
        for (int map = 0; map < int(maps.size()); ++map) {
            if (placement[map].first < 0) pending.push_back(map);
        }
        std::shuffle(pending.begin(), pending.end(), random);
        if (pending.size() > 6) pending.resize(6);
        const auto pairs = available(active);
        std::vector<Candidate> candidates;
        int selected = -1;
        for (int map : pending) {
            auto choices = options(map, pairs, active, selected < 0 ? pairs.size() : candidates.size());
            if (choices.empty()) return false;
            if (selected < 0 || choices.size() < candidates.size()) {
                selected = map;
                candidates = std::move(choices);
            }
        }
        std::stable_sort(candidates.begin(), candidates.end(), [](const auto &a, const auto &b) {
            return a.score < b.score;
        });
        const auto checkpoint = equal.mark();
        for (auto [from, to, updated_active, _] : candidates) {
            if (!equal.add(from, to, maps[selected])) std::abort();
            set_pair(selected, from, to, true);
            if (search(depth + 1, updated_active)) return true;
            equal.rewind(checkpoint);
            set_pair(selected, from, to, false);
            if (!exact_pass && restart_nodes >= 600) break;
        }
        return false;
    }

    void run() {
        while (true) {
            budget.check();
            ++restarts;
            restart_nodes = 0;
            equal.rewind(0);
            std::fill(placement.begin(), placement.end(), Edge{-1, -1});
            std::fill(degree.begin(), degree.end(), 0);
            std::fill(used.begin(), used.end(), 0);
            if (!equal.add(0, 1, maps[0])) std::abort();
            set_pair(0, 0, 1, true);
            int depth = 1, active = 2;

            if (restarts % 2 == 0 && deepest >= 8) {
                std::vector<int> fragments;
                for (int map = 1; map < int(best.size()); ++map) {
                    if (best[map].first >= 0) fragments.push_back(map);
                }
                std::shuffle(fragments.begin(), fragments.end(), random);
                const auto keep = 4 + random() % 9;
                if (fragments.size() > keep) fragments.resize(keep);
                std::vector<int> renamed(chart_count, -1);
                renamed[0] = 0;
                renamed[1] = 1;
                for (int map : fragments) {
                    auto [from, to] = best[map];
                    if (renamed[from] < 0) renamed[from] = active++;
                    if (renamed[to] < 0) renamed[to] = active++;
                    if (!equal.add(renamed[from], renamed[to], maps[map])) std::abort();
                    set_pair(map, renamed[from], renamed[to], true);
                    ++depth;
                }
            }
            if (search(depth, active)) return;
        }
    }

    void run_anchored(const Placement &anchors) {
        exact_pass = true;
        int depth = 0, active = 0;
        unsigned charts_used = 0;
        for (int map = 0; map < int(anchors.size()); ++map) {
            auto [a, b] = anchors[map];
            if (a < 0) continue;
            if (a == b || used[a] & (1u << b) || !equal.add(a, b, maps[map])) std::abort();
            set_pair(map, a, b, true);
            ++depth;
            active = std::max({active, a + 1, b + 1});
            charts_used |= (1u << a) | (1u << b);
        }
        if (std::popcount(charts_used) != active) std::abort();
        exhausted = !search(depth, active) && !coloring_caps;
    }

    void print_pairs(const Placement &pairs) const {
        std::cout << '[';
        for (int i = 0; i < int(pairs.size()); ++i) {
            if (i) std::cout << ',';
            auto [x, y] = pairs[i];
            if (x < 0) std::cout << "null";
            else std::cout << '[' << x << ',' << y << ']';
        }
        std::cout << ']';
    }

    void output() const {
        std::cout << "{\"status\":\"" << (!charts.empty() ? "SAT" : (exhausted ? "EXHAUSTED" : "UNKNOWN"))
                  << "\",\"nodes\":" << nodes << ",\"restarts\":" << restarts
                  << ",\"depth\":" << deepest << ",\"leaves\":" << leaves
                  << ",\"coloring_nodes\":" << coloring_nodes << ",\"coloring_caps\":" << coloring_caps
                  << ",\"cpu_s\":" << std::setprecision(9) << budget.elapsed()
                  << ",\"deepest_collision_free_assignment\":";
        print_pairs(best);
        if (!charts.empty()) {
            std::cout << ",\"witness\":{\"pairs\":";
            print_pairs(placement);
            std::cout << ",\"charts\":[";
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
    int labels, chart_count, maps;
    unsigned seed;
    double seconds;
    if (!(std::cin >> labels >> chart_count >> maps >> seconds >> seed)) return 1;
    Maps packet(maps);
    for (auto &arrows : packet) {
        int size;
        std::cin >> size;
        arrows.resize(size);
        for (auto &[x, y] : arrows) std::cin >> x >> y;
    }
    Placement anchors(maps, {-1, -1});
    bool anchored = bool(std::cin >> anchors[0].first >> anchors[0].second);
    if (anchored) {
        for (int i = 1; i < maps; ++i) std::cin >> anchors[i].first >> anchors[i].second;
    }
    Construct solver(labels, chart_count, std::move(packet), seconds, seed);
    try {
        if (anchored) solver.run_anchored(anchors);
        else solver.run();
    }
    catch (const Capped &) {}
    solver.output();
}
