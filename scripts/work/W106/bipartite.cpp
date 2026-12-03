// Fixed bipartite chart graphs, using W075's rollback and exact coloring.
#include "../W075/chart_native.hpp"

#include <array>
#include <cstdlib>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>

constexpr int max_choices = 36;
constexpr int max_paths = max_choices * max_choices;

struct PathSet {
    std::array<Mask, (max_paths + 63) / 64> words{};

    void add(int path) { words[path / 64] |= Mask{1} << (path % 64); }
    bool has(int path) const { return (words[path / 64] >> (path % 64)) & 1; }

    int count() const {
        int result = 0;
        for (Mask word : words) result += std::popcount(word);
        return result;
    }

    int take(int &word) {
        while (word < int(words.size()) && !words[word]) ++word;
        if (word == int(words.size())) return -1;
        return word * 64 + take_first(words[word]);
    }

    PathSet intersect(const PathSet &other) const {
        PathSet result;
        for (int i = 0; i < int(words.size()); ++i) result.words[i] = words[i] & other.words[i];
        return result;
    }
};

using Domains = std::vector<Mask>;
using Square = std::array<int, 4>;  // upper-left, lower-left, upper-right, lower-right

struct Study {
    int labels, left, right, chart_count, orientations, slot_count;
    Budget budget;
    Maps directed;
    std::vector<Edge> slots;
    std::vector<std::vector<int>> incidence;
    std::vector<Square> squares;
    std::vector<int> shared_columns, column_predecessor;
    std::vector<PathSet> by_key, by_rank;
    std::vector<int> path_keys, path_flips, chosen_paths;
    std::vector<int> assignment, solution;
    std::vector<std::vector<int>> charts;
    std::array<std::uint64_t, 10> slab_nodes{}, slab_conflicts{}, slab_small{};
    std::array<std::uint64_t, 8> repair_subsets{};
    std::uint64_t local_cases = 0, local_viable = 0, slab_leaves = 0;
    std::uint64_t row_symmetry = 0, column_placements = 0, complete_nodes = 0;
    std::uint64_t closure_dead = 0, domain_dead = 0, matching_dead = 0;
    std::uint64_t color_leaves = 0, color_nodes = 0;
    int max_slab = 0, max_placed = 0, repair_radius = -1;
    bool catalog_complete = false, interchangeable_rows = true;

    Study(int n, int rows, int cols, Maps maps, std::vector<Edge> graph, double cpu)
        : labels(n), left(rows), right(cols), chart_count(rows + cols),
          orientations(2 * int(maps.size())), slot_count(int(graph.size())),
          budget{std::clock(), cpu}, slots(std::move(graph)),
          incidence(left, std::vector<int>(right, -1)),
          by_key(orientations * orientations), assignment(slot_count, -1) {
        for (const auto &map : maps) {
            directed.push_back(map);
            directed.push_back({});
            for (auto [x, y] : map) directed.back().emplace_back(y, x);
        }
        for (int i = 0; i < slot_count; ++i) {
            auto [row, chart] = slots[i];
            incidence[row][chart - left] = i;
        }
        for (int col = 0; col < right; ++col) {
            bool upper = incidence[0][col] >= 0, lower = incidence[1][col] >= 0;
            if (upper && lower) shared_columns.push_back(col);
            interchangeable_rows &= upper == lower;
        }
        assert(shared_columns.size() >= 2);
        column_predecessor.assign(shared_columns.size(), -1);
        for (int c = 0; c < int(shared_columns.size()); ++c) {
            for (int earlier = 0; earlier < c; ++earlier) {
                bool same = true;
                for (int row = 2; row < left; ++row) {
                    if ((incidence[row][shared_columns[c]] < 0) !=
                        (incidence[row][shared_columns[earlier]] < 0)) same = false;
                }
                if (same) column_predecessor[c] = earlier;
            }
        }
        for (int a = 0; a < left; ++a) {
            for (int b = a + 1; b < left; ++b) {
                for (int c = 0; c < right; ++c) {
                    for (int d = c + 1; d < right; ++d) {
                        Square square{incidence[a][c], incidence[b][c], incidence[a][d], incidence[b][d]};
                        if (*std::min_element(square.begin(), square.end()) >= 0) squares.push_back(square);
                    }
                }
            }
        }
    }

    int key(int upper, int lower) const { return upper * orientations + lower; }
    Edge choices(int path) const { return {path / orientations, path % orientations}; }

    bool add_path(Equality &equal, int path, int column) const {
        auto [upper, lower] = choices(path);
        return equal.add(0, column, directed[upper]) && equal.add(1, column, directed[lower]);
    }

    void make_catalog(const std::string &filename) {
        std::ofstream dump;
        if (!filename.empty()) {
            dump.open(filename, std::ios::binary);
            if (!dump) std::abort();
        }
        Equality equal(labels, 4);
        std::vector<int> order;
        for (int a = 0; a < orientations; ++a) {
            for (int b = 0; b < orientations; ++b) {
                if (a / 2 != b / 2) order.push_back(key(a, b));
            }
        }
        for (int p : order) {
            budget.check();
            auto [a, b] = choices(p);
            if (!add_path(equal, p, 2)) std::abort();
            auto checkpoint = equal.mark();
            for (int q : order) {
                if (q <= p) continue;
                auto [c, d] = choices(q);
                if (a / 2 == c / 2 || a / 2 == d / 2 || b / 2 == c / 2 || b / 2 == d / 2) continue;
                ++local_cases;
                bool allowed = add_path(equal, q, 3);
                if (allowed) {
                    ++local_viable;
                    by_key[p].add(q);
                    by_key[q].add(p);
                }
                equal.rewind(checkpoint);
                if (dump.is_open()) dump.put(char(allowed));
            }
            equal.rewind(0);
        }
        if (dump.is_open()) {
            dump.close();
            if (!dump) std::abort();
        }
        std::vector<int> degree(by_key.size());
        for (int p : order) degree[p] = by_key[p].count();
        std::stable_sort(order.begin(), order.end(), [&](int a, int b) { return degree[a] > degree[b]; });
        path_keys = std::move(order);
        by_rank.resize(path_keys.size());
        path_flips.resize(path_keys.size());
        std::vector<int> rank(by_key.size(), -1);
        for (int i = 0; i < int(path_keys.size()); ++i) rank[path_keys[i]] = i;
        for (int i = 0; i < int(path_keys.size()); ++i) {
            int p = path_keys[i];
            auto [a, b] = choices(p);
            path_flips[i] = rank[key(b, a)];
            int word = 0;
            PathSet adjacent = by_key[p];
            for (int q; (q = adjacent.take(word)) >= 0;) by_rank[i].add(rank[q]);
        }
        catalog_complete = true;
    }

    bool add_slot(Equality &equal, int slot, int choice) const {
        auto [a, b] = slots[slot];
        return equal.add(a, b, directed[choice]);
    }

    bool square_allowed(const std::array<int, 4> &values) const {
        return by_key[key(values[0], values[1])].has(key(values[2], values[3]));
    }

    // Revise two unassigned slots when the other two slots of a square are fixed.
    bool revise_squares(Domains &domains) const {
        bool changed;
        do {
            changed = false;
            for (const auto &square : squares) {
                std::array<int, 4> values;
                std::array<int, 4> empty;
                int count = 0;
                for (int i = 0; i < 4; ++i) {
                    values[i] = assignment[square[i]];
                    if (values[i] < 0) empty[count++] = i;
                }
                if (count > 2) continue;
                if (count == 0) {
                    if (!square_allowed(values)) return false;
                    continue;
                }
                int x = empty[0], xslot = square[x];
                Mask keep_x = 0, keep_y = 0;
                if (count == 1) {
                    for (Mask options = domains[xslot]; options;) {
                        values[x] = take_first(options);
                        if (square_allowed(values)) keep_x |= Mask{1} << values[x];
                    }
                } else {
                    int y = empty[1], yslot = square[y];
                    for (Mask xoptions = domains[xslot]; xoptions;) {
                        values[x] = take_first(xoptions);
                        for (Mask yoptions = domains[yslot]; yoptions;) {
                            values[y] = take_first(yoptions);
                            if (square_allowed(values)) {
                                keep_x |= Mask{1} << values[x];
                                keep_y |= Mask{1} << values[y];
                            }
                        }
                    }
                    if (!keep_y) return false;
                    changed |= domains[yslot] != keep_y;
                    domains[yslot] = keep_y;
                }
                if (!keep_x) return false;
                changed |= domains[xslot] != keep_x;
                domains[xslot] = keep_x;
            }
        } while (changed);
        return true;
    }

    bool augment(const Domains &domains, int slot, Mask &seen, std::vector<int> &owned) const {
        for (Mask options = domains[slot]; options;) {
            int map = take_first(options) / 2;
            Mask both = Mask{3} << (2 * map);
            options &= ~both;
            if (seen & both) continue;
            seen |= both;
            if (owned[map] < 0 || augment(domains, owned[map], seen, owned)) {
                owned[map] = slot;
                return true;
            }
        }
        return false;
    }

    bool matching(const Domains &domains, const std::vector<int> &pending) const {
        std::vector<int> owned(orientations / 2, -1);
        for (int slot : pending) {
            Mask seen = 0;
            if (!augment(domains, slot, seen, owned)) return false;
        }
        return true;
    }

    int support_score(int slot, int choice, const Domains &domains) const {
        int score = 0;
        for (const auto &square : squares) {
            int fixed_here = -1, peer = -1;
            std::array<int, 4> values;
            int empty = 0;
            for (int i = 0; i < 4; ++i) {
                values[i] = assignment[square[i]];
                if (values[i] >= 0) continue;
                ++empty;
                if (square[i] == slot) fixed_here = i;
                else peer = i;
            }
            if (empty != 2 || fixed_here < 0) continue;
            values[fixed_here] = choice;
            for (Mask options = domains[square[peer]]; options;) {
                values[peer] = take_first(options);
                score += square_allowed(values);
            }
        }
        return score;
    }

    bool complete(Equality &equal, Mask available, int placed) {
        if ((++complete_nodes & 31) == 1) budget.check();
        max_placed = std::max(max_placed, placed);
        if (placed == slot_count) {
            ++color_leaves;
            Coloring coloring(labels, chart_count, equal, budget);
            charts = coloring.finish();
            color_nodes += coloring.nodes;
            if (charts.empty()) return false;
            solution = assignment;
            return true;
        }

        Domains domains(slot_count);
        std::vector<int> pending;
        auto checkpoint = equal.mark();
        for (int slot = 0; slot < slot_count; ++slot) {
            if (assignment[slot] >= 0) continue;
            pending.push_back(slot);
            for (Mask options = available; options;) {
                int choice = take_first(options);
                if (add_slot(equal, slot, choice)) domains[slot] |= Mask{1} << choice;
                equal.rewind(checkpoint);
            }
            if (!domains[slot]) {
                ++closure_dead;
                return false;
            }
        }
        if (!revise_squares(domains)) {
            ++domain_dead;
            return false;
        }
        std::stable_sort(pending.begin(), pending.end(), [&](int a, int b) {
            return std::popcount(domains[a]) < std::popcount(domains[b]);
        });
        if (!matching(domains, pending)) {
            ++matching_dead;
            return false;
        }

        int branch = pending.front(), support = -1;
        for (int slot : pending) {
            if (std::popcount(domains[slot]) > std::popcount(domains[branch])) break;
            int total = 0;
            for (Mask options = domains[slot]; options;) total += support_score(slot, take_first(options), domains);
            if (total > support) {
                branch = slot;
                support = total;
            }
        }
        std::vector<Edge> ranked;
        for (Mask options = domains[branch]; options;) {
            int choice = take_first(options);
            ranked.emplace_back(-support_score(branch, choice, domains), choice);
        }
        std::sort(ranked.begin(), ranked.end());
        for (auto [score, choice] : ranked) {
            (void)score;
            assignment[branch] = choice;
            if (!add_slot(equal, branch, choice)) std::abort();
            if (complete(equal, available & ~(Mask{3} << (2 * (choice / 2))), placed + 1)) return true;
            equal.rewind(checkpoint);
        }
        assignment[branch] = -1;
        return false;
    }

    bool place_slab(int index, Mask used_paths, std::vector<int> &column_paths) {
        int width = int(shared_columns.size());
        if (index == width) {
            if ((++column_placements & 31) == 1) budget.check();
            return start_completion();
        }
        int column = shared_columns[index], prior = column_predecessor[index];
        int begin = (prior < 0) ? 0 : column_paths[prior] + 1;
        int still_equal = std::count(column_predecessor.begin() + index + 1, column_predecessor.end(), index);
        for (int i = begin; i < width - still_equal; ++i) {
            Mask bit = Mask{1} << i;
            if (used_paths & bit) continue;
            auto [a, b] = choices(path_keys[chosen_paths[i]]);
            column_paths[index] = i;
            assignment[incidence[0][column]] = a;
            assignment[incidence[1][column]] = b;
            if (place_slab(index + 1, used_paths | bit, column_paths)) return true;
        }
        assignment[incidence[0][column]] = -1;
        assignment[incidence[1][column]] = -1;
        return false;
    }

    bool start_completion() {
        Equality equal(labels, chart_count);
        Mask available = (Mask{1} << orientations) - 1;
        int placed = 0;
        for (int slot = 0; slot < slot_count; ++slot) {
            int choice = assignment[slot];
            if (choice < 0) continue;
            Mask bit = Mask{1} << choice;
            if (!(available & bit) || !add_slot(equal, slot, choice)) return false;
            available &= ~(Mask{3} << (2 * (choice / 2)));
            ++placed;
        }
        return complete(equal, available, placed);
    }

    bool find_slab(Equality &equal, PathSet candidates, int depth) {
        if ((++slab_nodes[depth] & 127) == 1) budget.check();
        max_slab = std::max(max_slab, depth);
        int width = int(shared_columns.size());
        if (depth == width) {
            ++slab_leaves;
            std::vector<int> column_paths(width);
            return place_slab(0, 0, column_paths);
        }
        if (candidates.count() < width - depth) {
            ++slab_small[depth];
            return false;
        }
        auto checkpoint = equal.mark();
        int word = 0;
        for (int path; (path = candidates.take(word)) >= 0;) {
            int first = chosen_paths.empty() ? path : chosen_paths.front();
            if (interchangeable_rows && path_flips[path] < first) {
                ++row_symmetry;
                continue;
            }
            PathSet next = candidates.intersect(by_rank[path]);
            if (next.count() < width - depth - 1) {
                ++slab_small[depth + 1];
                continue;
            }
            if (add_path(equal, path_keys[path], left + depth)) {
                chosen_paths.push_back(path);
                if (find_slab(equal, next, depth + 1)) return true;
                chosen_paths.pop_back();
            } else {
                ++slab_conflicts[depth + 1];
            }
            equal.rewind(checkpoint);
        }
        return false;
    }

    bool solve(bool forced) {
        if (forced) return start_completion();
        PathSet all;
        for (int rank = 0; rank < int(path_keys.size()); ++rank) all.add(rank);
        Equality equal(labels, chart_count);
        return find_slab(equal, all, 0);
    }

    bool release_slots(const std::vector<int> &fixed, int begin, int count) {
        if (count == 0) {
            if ((++repair_subsets[repair_radius] & 31) == 1) budget.check();
            return start_completion();
        }
        for (int i = begin; i <= int(fixed.size()) - count; ++i) {
            int slot = fixed[i], saved = assignment[slot];
            assignment[slot] = -1;
            if (release_slots(fixed, i + 1, count - 1)) return true;
            assignment[slot] = saved;
        }
        return false;
    }

    bool repair(int minimum, int maximum) {
        assert(minimum >= 0 && minimum <= maximum && maximum < int(repair_subsets.size()));
        std::vector<int> fixed;
        for (int slot = 0; slot < slot_count; ++slot) {
            if (assignment[slot] >= 0) fixed.push_back(slot);
        }
        for (int radius = minimum; radius <= maximum; ++radius) {
            repair_radius = radius;
            if (release_slots(fixed, 0, radius)) return true;
        }
        return false;
    }

    void output(const std::string &status) const {
        auto vector_json = [](const auto &values) {
            std::cout << '[';
            for (std::size_t i = 0; i < values.size(); ++i) std::cout << (i ? "," : "") << values[i];
            std::cout << ']';
        };
        std::cout << "{\"status\":\"" << status << "\",\"cpu_s\":" << std::setprecision(9) << budget.elapsed()
                  << ",\"catalog_complete\":" << (catalog_complete ? "true" : "false")
                  << ",\"squares\":" << squares.size() << ",\"local_cases\":" << local_cases
                  << ",\"local_viable\":" << local_viable << ",\"max_slab\":" << max_slab
                  << ",\"slab_leaves\":" << slab_leaves << ",\"row_symmetry\":" << row_symmetry
                  << ",\"column_placements\":" << column_placements << ",\"max_placed\":" << max_placed
                  << ",\"complete_nodes\":" << complete_nodes << ",\"closure_dead\":" << closure_dead
                  << ",\"domain_dead\":" << domain_dead << ",\"matching_dead\":" << matching_dead
                  << ",\"color_leaves\":" << color_leaves << ",\"color_nodes\":" << color_nodes
                  << ",\"slab_nodes\":";
        vector_json(slab_nodes);
        std::cout << ",\"slab_conflicts\":";
        vector_json(slab_conflicts);
        std::cout << ",\"slab_small\":";
        vector_json(slab_small);
        if (repair_radius >= 0) {
            std::cout << ",\"repair_radius\":" << repair_radius << ",\"repair_subsets\":";
            vector_json(repair_subsets);
        }
        if (status == "SAT") {
            std::vector<Edge> pairs(orientations / 2, {-1, -1});
            for (int i = 0; i < slot_count; ++i) {
                auto [a, b] = slots[i];
                if (solution[i] & 1) std::swap(a, b);
                pairs[solution[i] / 2] = {a, b};
            }
            std::cout << ",\"witness\":{\"pairs\":[";
            for (int i = 0; i < int(pairs.size()); ++i) {
                auto [a, b] = pairs[i];
                std::cout << (i ? "," : "") << '[' << a << ',' << b << ']';
            }
            std::cout << "],\"charts\":[";
            for (std::size_t i = 0; i < charts.size(); ++i) {
                if (i) std::cout << ',';
                vector_json(charts[i]);
            }
            std::cout << "]}";
        }
        std::cout << "}\n" << std::flush;
    }
};

int main(int argc, char **argv) {
    std::string dump = argc > 1 ? argv[1] : "";
    std::string mode = argc > 2 ? argv[2] : "";
    int repair_radius = argc > 3 ? std::stoi(argv[3]) : -1;
    int repair_start = argc > 4 ? std::stoi(argv[4]) : 0;
    int extra_maps = mode == "--subset" ? 1 : mode == "--subset-two" ? 2 :
                     mode == "--subset-three" ? 3 : 0;
    if (!mode.empty() && extra_maps == 0) return 2;
    int labels, left, right, count, forced;
    double seconds;
    while (std::cin >> labels >> left >> right >> count >> seconds >> forced) {
        assert(labels > 0 && labels <= max_alphabet && left >= 2 && left + right <= 10);
        assert(right >= 2 && count - extra_maps >= 4 && count <= 18);
        Maps maps(count);
        std::vector<Edge> slots(count - extra_maps);
        for (auto &[x, y] : slots) std::cin >> x >> y;
        for (auto &map : maps) {
            int length;
            std::cin >> length;
            map.resize(length);
            for (auto &[x, y] : map) std::cin >> x >> y;
        }
        Study solver(labels, left, right, std::move(maps), std::move(slots), seconds);
        if (forced) for (int &choice : solver.assignment) std::cin >> choice;
        std::string result;
        try {
            solver.make_catalog(dump);
            if (repair_radius >= 0) assert(forced);
            bool found = repair_radius >= 0 ? solver.repair(repair_start, repair_radius) : solver.solve(forced);
            result = found ? "SAT" : "UNSAT";
        } catch (const Capped &) {
            result = "UNKNOWN";
        }
        solver.output(result);
    }
}
