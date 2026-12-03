// Meet-in-the-middle certificate using elementary squares and distinct map IDs.
#include "projection_core.hpp"

#include <map>

struct Feasible {
    int mask = -1;
    int passed = -1;
    Column anchor;
    std::array<Column, 4> columns;
};

class Projection {
    const Packet &input;
    const Budget &budget;
    const Catalog &catalog;
    std::ofstream &checkpoint;
    std::array<int, 64> groups{};
    std::array<Feasible, 64> certificates{};
    std::array<int, 64> group_trials{};
    std::uint64_t total = 0, populated = 0, pair_checks = 0;
    std::map<Column, std::vector<Candidate>> cache;
    PairTables pair_tables;
    Column anchor;

    static int edge_number(int a, int b) {
        if (a > b) std::swap(a, b);
        auto location = std::find(square_pairs.begin(), square_pairs.end(), Edge(a, b));
        assert(location != square_pairs.end());
        return int(location - square_pairs.begin());
    }

    void classify_masks() {
        for (int mask = 0; mask < 64; ++mask) {
            Index permutation{0, 1, 2, 3};
            groups[mask] = mask;
            do {
                int transformed = 0;
                for (int i = 0; i < 6; ++i) {
                    if (!(mask & (1 << i))) continue;
                    const auto [a, b] = square_pairs[i];
                    transformed |= 1 << edge_number(permutation[a], permutation[b]);
                }
                groups[mask] = std::min(groups[mask], transformed);
            } while (std::next_permutation(permutation.begin(), permutation.end()));
        }
    }

    void build_pairs(const SupportLists &lists) {
        for (int edge = 0; edge < 6; ++edge) {
            const auto [a, b] = square_pairs[edge];
            const auto &left = lists[a];
            const auto &right = lists[b];
            pair_tables[edge].reset(int(left.size()), int(right.size()));
            for (int i = 0; i < int(left.size()); ++i) {
                for (int j = 0; j < int(right.size()); ++j) {
                    ++pair_checks;
                    if (!(left[i].ids & right[j].ids)) {
                        pair_tables[edge].mark(i, j, cross_square(input, catalog, left[i], right[j], a, b));
                    }
                }
            }
        }
    }

    void remember(unsigned required, const SupportLists &lists, const Index &joined) {
        Feasible result;
        result.anchor = anchor;
        for (int col = 0; col < 4; ++col) result.columns[col] = lists[col][joined[col]].column;
        unsigned passed = 0;
        for (int edge = 0; edge < 6; ++edge) {
            const auto [a, b] = square_pairs[edge];
            if (cross_square(input, catalog, lists[a][joined[a]], lists[b][joined[b]], a, b)) passed |= 1u << edge;
        }
        assert((passed & required) == required);
        result.passed = int(passed);
        for (unsigned subset = passed;; subset = (subset - 1) & passed) {
            int group = groups[subset];
            if (certificates[group].mask == -1) {
                result.mask = int(subset);
                certificates[group] = result;
            }
            if (!subset) break;
        }
    }

    void orbit() {
        budget.check();
        ++total;
        SupportLists lists;
        const Mask occupied = column_mask(anchor);
        bool has_domains = true;
        for (int missing = 0; missing < input.rows; ++missing) {
            Column key = anchor;
            key[missing] = -1;
            auto [entry, inserted] = cache.try_emplace(key);
            if (inserted) entry->second = square_support(input, catalog, key);
            for (const Candidate &candidate : entry->second) {
                if (!(candidate.ids & occupied)) lists[missing].push_back(candidate);
            }
            has_domains &= !lists[missing].empty();
        }
        if (input.rows == 3) lists[3].emplace_back(Column{-1, -1, -1, -1});
        if (has_domains) {
            ++populated;
            build_pairs(lists);
            for (int mask = 63; mask >= 0; --mask) {
                int group = groups[mask];
                if (certificates[group].mask != -1) continue;
                ++group_trials[group];
                Index joined = join_halves(pair_tables, int(lists[0].size()), mask);
                if (joined[0] != -1) remember(mask, lists, joined);
            }
        }
        print_orbit(lists);
    }

    void print_orbit(const SupportLists &lists) {
        checkpoint << "{\"anchor\":";
        print_column(checkpoint, anchor, input.rows);
        checkpoint << ",\"support\":[";
        for (int missing = 0; missing < input.rows; ++missing) {
            if (missing) checkpoint << ',';
            std::uint64_t sum = 0, square_sum = 0;
            for (const Candidate &candidate : lists[missing]) {
                std::uint64_t code = candidate_code(candidate);
                sum += code;
                square_sum += code * code;
            }
            checkpoint << '[' << lists[missing].size() << ',' << sum << ',' << square_sum << ']';
        }
        checkpoint << "]}\n";
    }

    void enumerate(int row, int first) {
        if (row == input.rows) {
            orbit();
            return;
        }
        for (int choice = first; choice < input.choices; ++choice) {
            anchor[row] = choice;
            enumerate(row + 1, (choice / 2 + 1) * 2);
        }
    }

public:
    Projection(const Packet &packet, const Budget &time, const Catalog &table, std::ofstream &out)
        : input(packet), budget(time), catalog(table), checkpoint(out) {
        anchor.fill(-1);
        classify_masks();
    }

    void run() {
        std::string status = "EXHAUSTED";
        try {
            enumerate(0, 0);
        } catch (const Capped &) {
            status = "UNKNOWN";
        }
        checkpoint.close();
        if (!checkpoint) throw std::runtime_error("incomplete projection checkpoint write");
        std::cout << "{\"status\":\"" << status << "\",\"orbits\":" << total
                  << ",\"populated\":" << populated << ",\"pair_checks\":" << pair_checks
                  << ",\"cpu_s\":" << budget.elapsed() << ",\"groups\":[";
        bool first = true;
        for (int mask = 0; mask < 64; ++mask) {
            if (groups[mask] != mask) continue;
            if (!first) std::cout << ',';
            first = false;
            const auto &saved = certificates[mask];
            const auto orbit = std::count(groups.begin(), groups.end(), mask);
            std::cout << "{\"group\":" << mask << ",\"members\":" << orbit
                      << ",\"tried\":" << group_trials[mask] << ",\"witness\":";
            if (saved.mask == -1) {
                std::cout << "null}";
                continue;
            }
            std::cout << "{\"required\":" << saved.mask << ",\"passed\":" << saved.passed
                      << ",\"anchor\":";
            print_column(std::cout, saved.anchor, input.rows);
            std::cout << ",\"columns\":[";
            for (int i = 0; i < input.rows; ++i) {
                if (i) std::cout << ',';
                print_column(std::cout, saved.columns[i], input.rows);
            }
            std::cout << "]}}";
        }
        std::cout << "]}\n";
    }
};

void join_tests() {
    Index sizes;
    while (std::cin >> sizes[0] >> sizes[1] >> sizes[2] >> sizes[3]) {
        PairTables pair_tables;
        for (int edge = 0; edge < 6; ++edge) {
            const auto [a, b] = square_pairs[edge];
            pair_tables[edge].reset(sizes[a], sizes[b]);
            for (int i = 0; i < sizes[a]; ++i) {
                for (int j = 0, state; j < sizes[b]; ++j) {
                    std::cin >> state;
                    if (state) pair_tables[edge].mark(i, j, state == 2);
                }
            }
        }
        Mask passed = 0;
        for (unsigned test = 0; test < 64; ++test) {
            if (join_halves(pair_tables, sizes[0], test)[0] >= 0) passed |= Mask{1} << test;
        }
        std::cout << passed << '\n';
    }
}

int main(int argc, char **argv) {
    if (argc == 2 && std::string(argv[1]) == "--join-test") {
        join_tests();
        return 0;
    }
    if (argc != 3) return 2;
    Packet input;
    Budget budget{std::clock(), input.seconds};
    Catalog catalog(input.choices, argv[1]);
    std::ofstream checkpoint(argv[2]);
    if (!checkpoint) return 2;
    Projection(input, budget, catalog, checkpoint).run();
}
