// With an unordered slot per observed map, search a supplied simple chart graph.
#include "chart_native.hpp"

#include <array>
#include <iomanip>
#include <iostream>
#include <string>

using Domains = std::vector<Mask>;
using Triangle = std::array<int, 3>;

struct Solve {
    int alphabet, chart_count, orientations;
    Maps directed;
    std::vector<Edge> slots;
    std::vector<Triangle> triangles;
    std::vector<int> triangle_degree;
    std::vector<std::vector<int>> slot_of;
    std::vector<std::vector<Mask>> support;
    Budget budget;
    std::vector<std::vector<int>> charts;
    std::vector<int> answer;
    std::uint64_t nodes = 0, dead = 0, color_leaves = 0, color_nodes = 0, hall_dead = 0;
    std::uint64_t triangle_tuples = 0;
    int automorphisms = 0, anchor_orbits = 0, max_fixed = 0;

    Solve(int labels, int count, Maps maps, std::vector<Edge> edges, double cpu)
        : alphabet(labels), chart_count(count), orientations(2 * int(maps.size())),
          slots(std::move(edges)), triangle_degree(slots.size()),
          slot_of(count, std::vector<int>(count, -1)),
          support(orientations, std::vector<Mask>(orientations)), budget{std::clock(), cpu} {
        for (const auto &map : maps) {
            directed.push_back(map);
            directed.push_back({});
            for (auto [x, y] : map) directed.back().emplace_back(y, x);
        }
        for (int i = 0; i < int(slots.size()); ++i) {
            auto [a, b] = slots[i];
            slot_of[a][b] = slot_of[b][a] = i;
        }
        for (int a = 0; a < chart_count; ++a) {
            for (int b = a + 1; b < chart_count; ++b) {
                for (int c = b + 1; c < chart_count; ++c) {
                    Triangle triangle{slot_of[a][b], slot_of[b][c], slot_of[a][c]};
                    if (*std::min_element(triangle.begin(), triangle.end()) < 0) continue;
                    triangles.push_back(triangle);
                    for (int slot : triangle) ++triangle_degree[slot];
                }
            }
        }
    }

    void precompute_triangles() {
        if (triangles.empty()) return;
        Equality equal(alphabet, 3);
        for (int a = 0; a < orientations; ++a) {
            budget.check();
            if (!equal.add(0, 1, directed[a])) std::abort();
            auto after_a = equal.mark();
            for (int b = 0; b < orientations; ++b) {
                if (b / 2 == a / 2) continue;
                if (!equal.add(1, 2, directed[b])) std::abort();
                auto after_b = equal.mark();
                for (int c = 0; c < orientations; ++c) {
                    if (c / 2 == a / 2 || c / 2 == b / 2) continue;
                    if (equal.add(0, 2, directed[c])) {
                        support[a][b] |= Mask{1} << c;
                        ++triangle_tuples;
                    }
                    equal.rewind(after_b);
                }
                equal.rewind(after_a);
            }
            equal.rewind(0);
        }
    }

    Domains initial_domains() {
        Domains domains(slots.size(), (Mask{1} << orientations) - 1);
        if (slots.empty()) return domains;
        std::vector<int> permutation(chart_count), representative(2 * slots.size());
        std::iota(permutation.begin(), permutation.end(), 0);
        std::iota(representative.begin(), representative.end(), 0);
        do {
            if (!std::all_of(slots.begin(), slots.end(), [&](Edge slot) {
                return slot_of[permutation[slot.first]][permutation[slot.second]] >= 0;
            })) continue;
            ++automorphisms;
            for (int i = 0; i < int(slots.size()); ++i) {
                auto [a, b] = slots[i];
                int x = permutation[a], y = permutation[b];
                int image = 2 * slot_of[x][y] + int(x > y);
                representative[2 * i] = std::min(representative[2 * i], image);
                representative[2 * i + 1] = std::min(representative[2 * i + 1], image ^ 1);
            }
        } while (std::next_permutation(permutation.begin(), permutation.end()));
        for (int i = 0; i < int(representative.size()); ++i) {
            if (i != representative[i]) domains[i / 2] &= ~(Mask{1} << (i % 2));
            else ++anchor_orbits;
        }
        return domains;
    }

    bool restrict_triangles(Domains &domains) const {
        for (auto [ab, bc, ac] : triangles) {
            std::array<Mask, 3> keep{};
            for (Mask left = domains[ab]; left;) {
                int a = take_first(left);
                for (Mask middle = domains[bc]; middle;) {
                    int b = take_first(middle);
                    Mask right = domains[ac] & support[a][b];
                    if (!right) continue;
                    keep[0] |= Mask{1} << a;
                    keep[1] |= Mask{1} << b;
                    keep[2] |= right;
                }
            }
            if (!keep[0]) return false;
            domains[ab] = keep[0];
            domains[bc] = keep[1];
            domains[ac] = keep[2];
        }
        return true;
    }

    bool restrict_unique(Domains &domains) const {
        for (int i = 0; i < int(slots.size()); ++i) {
            if (!domains[i]) return false;
            int map = std::countr_zero(domains[i]) / 2;
            Mask both = Mask{3} << (2 * map);
            if (domains[i] & ~both) continue;
            for (int j = 0; j < int(slots.size()); ++j) {
                if (i != j) domains[j] &= ~both;
            }
        }
        return std::all_of(domains.begin(), domains.end(), [](Mask domain) { return domain != 0; });
    }

    bool augment(const Domains &domains, int slot, Mask &seen, std::vector<int> &owned) const {
        Mask possible = domains[slot];
        while (possible) {
            int map = take_first(possible) / 2;
            Mask used = Mask{3} << (2 * map);
            if (seen & used) continue;
            seen |= used;
            if (owned[map] == -1 || augment(domains, owned[map], seen, owned)) {
                owned[map] = slot;
                return true;
            }
        }
        return false;
    }

    bool perfect_matching(const Domains &domains) const {
        std::vector<int> owned(slots.size(), -1), order(slots.size());
        std::iota(order.begin(), order.end(), 0);
        std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
            return std::popcount(domains[a]) < std::popcount(domains[b]);
        });
        for (int slot : order) {
            Mask seen = 0;
            if (!augment(domains, slot, seen, owned)) return false;
        }
        return true;
    }

    bool restrict_equalities(Domains &domains, Equality &equal) {
        equal.rewind(0);
        int fixed = 0;
        for (int i = 0; i < int(slots.size()); ++i) {
            if (!std::has_single_bit(domains[i])) continue;
            auto [x, y] = slots[i];
            if (!equal.add(x, y, directed[std::countr_zero(domains[i])])) return false;
            ++fixed;
        }
        max_fixed = std::max(max_fixed, fixed);
        auto checkpoint = equal.mark();
        for (int i = 0; i < int(slots.size()); ++i) {
            if (std::has_single_bit(domains[i])) continue;
            auto [x, y] = slots[i];
            Mask allowed = 0;
            for (Mask domain = domains[i]; domain;) {
                int choice = take_first(domain);
                if (equal.add(x, y, directed[choice])) allowed |= Mask{1} << choice;
                equal.rewind(checkpoint);
            }
            if (!allowed) return false;
            domains[i] = allowed;
        }
        return true;
    }

    bool search(Domains domains) {
        if ((++nodes & 31) == 1) budget.check();
        Equality equal(alphabet, chart_count);
        Domains previous;
        do {
            previous = domains;
            if (!restrict_unique(domains) || !restrict_triangles(domains) || !restrict_equalities(domains, equal)) {
                ++dead;
                return false;
            }
        } while (domains != previous);
        if (!perfect_matching(domains)) {
            ++hall_dead;
            return false;
        }

        int branch = -1;
        for (int i = 0; i < int(slots.size()); ++i) {
            if (std::has_single_bit(domains[i])) continue;
            if (branch < 0 || std::popcount(domains[i]) < std::popcount(domains[branch]) ||
                (std::popcount(domains[i]) == std::popcount(domains[branch]) &&
                 triangle_degree[i] > triangle_degree[branch])) branch = i;
        }
        if (branch < 0) {
            ++color_leaves;
            Coloring colors(alphabet, chart_count, equal, budget);
            charts = colors.finish();
            color_nodes += colors.nodes;
            if (charts.empty()) return false;
            for (Mask domain : domains) answer.push_back(std::countr_zero(domain));
            return true;
        }
        for (Mask candidates = domains[branch]; candidates;) {
            domains[branch] = Mask{1} << take_first(candidates);
            if (search(domains)) return true;
        }
        return false;
    }

    void output(const std::string &status) const {
        std::cout << "{\"status\":\"" << status << "\",\"nodes\":" << nodes
                  << ",\"dead\":" << dead << ",\"hall_dead\":" << hall_dead
                  << ",\"max_fixed\":" << max_fixed << ",\"color_leaves\":" << color_leaves
                  << ",\"color_nodes\":" << color_nodes << ",\"triangles\":" << triangles.size()
                  << ",\"triangle_tuples\":" << triangle_tuples << ",\"automorphisms\":" << automorphisms
                  << ",\"anchor_orbits\":" << anchor_orbits << ",\"cpu_s\":" << std::setprecision(9) << budget.elapsed();
        if (status == "SAT") {
            std::vector<Edge> pairs(answer.size());
            for (int i = 0; i < int(answer.size()); ++i) {
                auto [x, y] = slots[i];
                if (answer[i] & 1) std::swap(x, y);
                pairs[answer[i] / 2] = {x, y};
            }
            std::cout << ",\"witness\":{\"pairs\":[";
            for (int i = 0; i < int(pairs.size()); ++i) {
                auto [x, y] = pairs[i];
                std::cout << (i ? "," : "") << '[' << x << ',' << y << ']';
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
    int labels, chart_count, map_count;
    double seconds;
    while (std::cin >> labels >> chart_count >> map_count >> seconds) {
        assert(labels > 0 && labels <= max_alphabet && chart_count <= 7 && map_count <= 31);
        Maps maps(map_count);
        std::vector<Edge> slots(map_count);
        for (auto &[x, y] : slots) std::cin >> x >> y;
        for (auto &map : maps) {
            int size;
            std::cin >> size;
            map.resize(size);
            for (auto &[x, y] : map) std::cin >> x >> y;
        }
        Solve solver(labels, chart_count, std::move(maps), std::move(slots), seconds);
        std::string status;
        try {
            solver.precompute_triangles();
            status = solver.search(solver.initial_domains()) ? "SAT" : "UNSAT";
        } catch (const Capped &) {
            status = "UNKNOWN";
        }
        solver.output(status);
        std::cout.flush();
    }
}
