// Exhaustive 3-cycle menu and independent-replay packets.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int max_sites = 9;
constexpr int max_masks = 1 << max_sites;
constexpr std::array<int, 3> readers{0, 2, 4};
constexpr int reader_mask = (1 << 0) | (1 << 2) | (1 << 4);
constexpr int unlimited = 0;
using Row = std::array<int, max_sites>;
using Cycle = std::array<int, 3>;
using Mask = std::uint16_t;
using Routes = std::array<Mask, max_masks>;

struct Permutation {
    Row row;
    int id;
};

struct Menu {
    explicit Menu(int n) : n(n) {
        Row identity{};
        for (int site = 0; site < n; ++site) identity[site] = site;
        Row row = identity;
        do {
            inverse_rows.push_back(inverse(row));
            rows.push_back(row);
            for (int letter = 0; letter < 3; ++letter) {
                if (legal(rows.size() - 1, letter)) legal_rows[letter].push_back(row);
            }
        } while (std::next_permutation(row.begin(), row.begin() + n));

        for (int a = 0; a < n; ++a) {
            for (int b = a + 1; b < n; ++b) {
                for (int c = b + 1; c < n; ++c) {
                    masks.push_back((1 << a) | (1 << b) | (1 << c));
                }
            }
        }
        outside_map = identity;
        for (int site = 0; site < n; ++site) {
            if (!(reader_mask & (1 << site))) outside.push_back(site);
        }
        routes.resize(rows.size());
        for (std::size_t id = 0; id < rows.size(); ++id) {
            const auto &p = inverse_rows[id];
            for (Mask mask : masks) {
                Mask target = 0;
                for (unsigned source = mask; source; source &= source - 1) {
                    target |= 1 << p[__builtin_ctz(source)];
                }
                routes[id][mask] = target;
            }
        }
        for (const auto &row2 : legal_rows[2]) choices2.push_back(id(row2));
    }

    Row inverse(const Row &row) const {
        Row result{};
        for (int site = 0; site < n; ++site) result[row[site]] = site;
        return result;
    }

    int id(const Row &row) const {
        auto at = std::lower_bound(rows.begin(), rows.end(), row);
        assert(at != rows.end() && *at == row);
        return static_cast<int>(at - rows.begin());
    }

    bool legal(int id, int letter) const {
        return !(reader_mask & (1 << inverse_rows[id][readers[letter]]));
    }

    std::set<Cycle> orbit(const Cycle &cycle) const {
        std::set<Cycle> members;
        auto images = outside;
        do {
            Row renaming = outside_map;
            for (std::size_t j = 0; j < outside.size(); ++j) renaming[outside[j]] = images[j];
            Cycle image{renaming[cycle[0]], renaming[cycle[1]], renaming[cycle[2]]};
            std::rotate(image.begin(), std::min_element(image.begin(), image.end()), image.end());
            members.insert(image);
        } while (std::next_permutation(images.begin(), images.end()));
        return members;
    }

    int n;
    Row outside_map;
    std::vector<int> outside;
    std::vector<Mask> masks;
    std::vector<Row> rows;
    std::vector<Row> inverse_rows;
    std::array<std::vector<Row>, 3> legal_rows;
    std::vector<int> choices2;
    std::vector<Routes> routes;
};

class Reachability {
public:
    void set_actions(const Routes &route0, const Routes &route1, const Routes &route2) {
        routes_ = {&route0, &route1, &route2};
    }

    int lag(Mask root) {
        if (++epoch_ == 0) {
            stamps_.fill(0);
            ++epoch_;
        }
        return visit(root);
    }

    std::array<Mask, 3> edges(Mask state) const {
        std::array<Mask, 3> result{};
        for (int letter = 0; letter < 3; ++letter) {
            if (state & (1 << readers[letter])) result[letter] = (*routes_[letter])[state];
        }
        return result;
    }

    void print_graph(Mask root) const {
        std::array<bool, max_masks> seen{};
        std::vector<Mask> queue{root};
        seen[root] = true;
        for (std::size_t i = 0; i < queue.size(); ++i) {
            Mask state = queue[i];
            std::cout << ' ' << state;
            for (Mask target : edges(state)) {
                std::cout << ',' << target;
                if (target && !seen[target]) {
                    seen[target] = true;
                    queue.push_back(target);
                }
            }
        }
    }

private:
    int visit(Mask state) {
        if (!(state & reader_mask)) return 1;
        if (stamps_[state] == epoch_) return ranks_[state];
        stamps_[state] = epoch_;
        ranks_[state] = unlimited;
        int lag = 1;
        for (int letter = 0; letter < 3; ++letter) {
            if (!(state & (1 << readers[letter]))) continue;
            int tail = visit((*routes_[letter])[state]);
            if (tail == unlimited) return unlimited;
            lag = std::max(lag, tail + 1);
        }
        ranks_[state] = lag;
        return lag;
    }

    std::uint32_t epoch_ = 0;
    std::array<std::uint32_t, max_masks> stamps_{};
    std::array<int, max_masks> ranks_{};
    std::array<const Routes *, 3> routes_{};
};

void print_values(const Row &row, int n) {
    for (int site = 0; site < n; ++site) std::cout << row[site];
}

void census(const Menu &menu, const Cycle &cycle, std::size_t weight, int quota) {
    Reachability graph;
    Mask root = (1 << cycle[0]) | (1 << cycle[1]) | (1 << cycle[2]);
    std::map<int, std::uint64_t> histogram;
    int maximum = 0;
    std::uint64_t accepted = 0;
    for (const auto &row0 : menu.legal_rows[0]) {
        Row row1 = row0;
        for (int i = 0; i < 3; ++i) row1[cycle[i]] = row0[cycle[(i + 1) % 3]];
        int id0 = menu.id(row0);
        int id1 = menu.id(row1);
        if (!menu.legal(id1, 1)) continue;
        for (int id2 : menu.choices2) {
            graph.set_actions(menu.routes[id0], menu.routes[id1], menu.routes[id2]);
            ++accepted;
            int lag = graph.lag(root);
            bool first_cycle = lag == unlimited && !histogram.count(unlimited);
            ++histogram[lag];
            if (quota < 0 || accepted <= static_cast<std::uint64_t>(quota) || lag > maximum || first_cycle) {
                std::cout << "key " << accepted << ' ' << lag << ' ';
                print_values(row0, menu.n);
                std::cout << ' ';
                print_values(menu.rows[id2], menu.n);
                graph.print_graph(root);
                std::cout << '\n';
            }
            maximum = std::max(maximum, lag);
        }
    }
    std::cout << "hist " << weight << ' ' << accepted;
    for (const auto &[lag, count] : histogram) std::cout << ' ' << lag << ',' << count;
    std::cout << '\n';
}
}  // namespace

int main(int argc, char **argv) {
    assert(argc == 4);
    int n = std::stoi(argv[1]);
    bool labelled = std::string(argv[2]) == "labelled";
    assert(labelled || std::string(argv[2]) == "orbits");
    int quota = std::stoi(argv[3]);
    assert(n >= 5 && n <= 8);
    Menu menu(n);
    for (int a = 0; a < n; ++a) {
        for (int b = a + 1; b < n; ++b) {
            for (int c = b + 1; c < n; ++c) {
                for (Cycle cycle : {Cycle{a, b, c}, Cycle{a, c, b}}) {
                    auto orbit = menu.orbit(cycle);
                    if (!labelled && cycle != *orbit.begin()) continue;
                    std::cout << "cycle " << cycle[0] << cycle[1] << cycle[2] << '\n';
                    census(menu, cycle, labelled ? 1 : orbit.size(), quota);
                }
            }
        }
    }
}
