// Independent nine-chart refill: fixed graph slots and explicit BFS collisions.
#include "chart_native.hpp"

#include <array>
#include <cstdlib>
#include <iomanip>
#include <iostream>

class Refill {
    const int labels;
    const Maps &maps;
    const std::vector<Edge> &slots;
    const Budget &budget;
    std::vector<Edge> assignment;
    std::vector<bool> used;
    std::vector<std::vector<int>> adjacency;
    std::vector<unsigned> seen;
    unsigned iteration = 0;
    std::vector<int> pending;

    void add_arrow(int x, int y, bool attach) {
        if (attach) {
            adjacency[x].push_back(y);
            adjacency[y].push_back(x);
        } else {
            if (adjacency[x].back() != y || adjacency[y].back() != x) std::abort();
            adjacency[x].pop_back();
            adjacency[y].pop_back();
        }
    }

    void apply(int slot, int map, bool flip, bool attach) {
        auto [a, b] = slots[slot];
        if (flip) std::swap(a, b);
        const auto &arrows = maps[map];
        if (attach) {
            for (auto [x, y] : arrows) add_arrow(a * labels + x, b * labels + y, true);
        } else {
            for (auto arrow = arrows.rbegin(); arrow != arrows.rend(); ++arrow) {
                auto [x, y] = *arrow;
                add_arrow(a * labels + x, b * labels + y, false);
            }
        }
        assignment[slot] = attach ? Edge{map, flip} : Edge{-1, -1};
        used[map] = attach;
    }

    bool consistent() {
        ++iteration;
        for (int root = 0; root < int(adjacency.size()); ++root) {
            if (seen[root] == iteration || adjacency[root].empty()) continue;
            unsigned charts = 0;
            pending.clear();
            pending.push_back(root);
            seen[root] = iteration;
            for (std::size_t next = 0; next < pending.size(); ++next) {
                int vertex = pending[next];
                unsigned which = 1u << (vertex / labels);
                if (charts & which) return false;
                charts |= which;
                for (int other : adjacency[vertex]) {
                    if (seen[other] == iteration) continue;
                    seen[other] = iteration;
                    pending.push_back(other);
                }
            }
        }
        return true;
    }

    bool search() {
        if ((++nodes & 31) == 1) budget.check();
        int selected = -1;
        std::vector<Edge> best;
        for (int slot = 0; slot < int(slots.size()); ++slot) {
            if (assignment[slot].first >= 0) continue;
            std::vector<Edge> choices;
            for (int map = 0; map < int(maps.size()); ++map) {
                if (used[map]) continue;
                for (int flip = 0; flip < 2; ++flip) {
                    apply(slot, map, flip, true);
                    if (consistent()) choices.emplace_back(map, flip);
                    apply(slot, map, flip, false);
                }
                if (selected >= 0 && choices.size() >= best.size()) break;
            }
            if (choices.empty()) return false;
            if (selected < 0 || choices.size() < best.size()) {
                selected = slot;
                best = std::move(choices);
            }
        }
        if (selected < 0) return true;
        for (auto [map, flip] : best) {
            apply(selected, map, flip, true);
            if (search()) return true;
            apply(selected, map, flip, false);
        }
        return false;
    }

public:
    std::uint64_t nodes = 0;
    Refill(int n, const Maps &m, const std::vector<Edge> &s, const Budget &time)
        : labels(n), maps(m), slots(s), budget(time), assignment(slots.size(), {-1, -1}),
          used(maps.size()), adjacency(9 * n), seen(9 * n) {
        pending.reserve(adjacency.size());
    }

    bool run(const std::vector<std::array<int, 3>> &anchors) {
        for (auto [map, a, b] : anchors) {
            Edge edge{std::min(a, b), std::max(a, b)};
            auto slot = std::find(slots.begin(), slots.end(), edge);
            if (slot == slots.end() || used[map] || assignment[slot - slots.begin()].first >= 0) std::abort();
            apply(slot - slots.begin(), map, a > b, true);
        }
        return consistent() && search();
    }

    void print() const {
        std::vector<Edge> pairs(maps.size());
        for (int s = 0; s < int(slots.size()); ++s) {
            auto [map, flip] = assignment[s];
            auto [a, b] = slots[s];
            pairs[map] = flip ? Edge{b, a} : Edge{a, b};
        }
        std::cout << '[';
        for (int map = 0; map < int(maps.size()); ++map) {
            auto [a, b] = pairs[map];
            std::cout << (map ? ",[" : "[") << a << ',' << b << ']';
        }
        std::cout << ']';
    }
};

int main() {
    int labels, map_count, cases;
    double seconds;
    if (!(std::cin >> labels >> map_count >> cases >> seconds)) return 1;
    Maps maps(map_count);
    for (auto &arrows : maps) {
        int count;
        std::cin >> count;
        arrows.resize(count);
        for (auto &[x, y] : arrows) std::cin >> x >> y;
    }
    Budget budget{std::clock(), seconds};
    int rejected = 0, index = 0;
    std::uint64_t nodes = 0;
    std::string status = "EXHAUSTED";
    for (; index < cases; ++index) {
        try {
            budget.check();
            std::vector<Edge> slots(map_count);
            for (auto &[a, b] : slots) std::cin >> a >> b;
            int count;
            std::cin >> count;
            std::vector<std::array<int, 3>> anchors(count);
            for (auto &[id, a, b] : anchors) std::cin >> id >> a >> b;
            Refill refill(labels, maps, slots, budget);
            bool open = refill.run(anchors);
            nodes += refill.nodes;
            if (open) {
                status = "OPEN";
                std::cout << "{\"pairs\":";
                refill.print();
                std::cout << ',';
                break;
            }
            ++rejected;
        } catch (const Capped &) {
            status = "UNKNOWN";
            break;
        }
    }
    if (status != "OPEN") std::cout << '{';
    std::cout << "\"status\":\"" << status << "\",\"rejected\":" << rejected << ",\"case_index\":" << index
              << ",\"cases\":" << cases << ",\"nodes\":" << nodes << ",\"cpu_s\":"
              << std::setprecision(9) << budget.elapsed() << "}\n";
}
