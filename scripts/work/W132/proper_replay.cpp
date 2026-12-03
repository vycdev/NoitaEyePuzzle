// Enumerate the full-column proper-subgraph completions without equality closure.
#include "projection_core.hpp"

#include <map>

class ProperReplay {
    const Packet &input;
    const Catalog &catalog;
    const Budget &budget;
    std::ostream &coverage, &candidates;
    std::map<Column, std::vector<Candidate>> cache;
    PairTables pair_tables;
    std::uint64_t orbits = 0, populated = 0, complete = 0, tested_pairs = 0;

    void run_orbit(const Column &anchor) {
        budget.check();
        SupportLists supports;
        const Mask occupied = column_mask(anchor);
        bool has_domains = true;
        for (int missing = 0; missing < 4; ++missing) {
            Column key = anchor;
            key[missing] = -1;
            if (missing == 1) key[0] = -1;
            auto [entry, inserted] = cache.try_emplace(key);
            if (inserted) entry->second = square_support(input, catalog, key);
            for (const Candidate &candidate : entry->second) {
                if (!(candidate.ids & occupied)) supports[missing].push_back(candidate);
            }
            has_domains &= !supports[missing].empty();
        }
        const auto initial = complete;
        if (has_domains) {
            ++populated;
            for (int edge = 0; edge < 6; ++edge) {
                const auto [a, b] = square_pairs[edge];
                const auto &left = supports[a];
                const auto &right = supports[b];
                pair_tables[edge].reset(int(left.size()), int(right.size()));
                for (int i = 0; i < int(left.size()); ++i) {
                    for (int j = 0; j < int(right.size()); ++j) {
                        ++tested_pairs;
                        if (!(left[i].ids & right[j].ids) &&
                            cross_square(input, catalog, left[i], right[j], a, b)) {
                            pair_tables[edge].mark(i, j, true);
                        }
                    }
                }
            }
            visit_joins(pair_tables, int(supports[0].size()), 63, [&](const Index &indices) {
                ++complete;
                if ((complete & 255) == 1) budget.check();
                candidates << "{\"anchor\":";
                print_column(candidates, anchor, 4);
                candidates << ",\"columns\":[";
                for (int missing = 0; missing < 4; ++missing) {
                    if (missing) candidates << ',';
                    print_column(candidates, supports[missing][indices[missing]].column, 4);
                }
                candidates << "]}\n";
                return false;
            });
        }
        coverage << "{\"anchor\":";
        print_column(coverage, anchor, 4);
        coverage << ",\"leaves\":" << complete - initial << ",\"support\":[";
        for (int missing = 0; missing < 4; ++missing) {
            if (missing) coverage << ',';
            std::uint64_t sum = 0, square_sum = 0;
            for (const Candidate &candidate : supports[missing]) {
                auto code = candidate_code(candidate);
                sum += code;
                square_sum += code * code;
            }
            coverage << '[' << supports[missing].size() << ',' << sum << ',' << square_sum << ']';
        }
        coverage << "]}\n";
        ++orbits;
    }

public:
    ProperReplay(const Packet &packet, const Catalog &table, const Budget &time,
                 std::ostream &record, std::ostream &leaves)
        : input(packet), catalog(table), budget(time), coverage(record), candidates(leaves) {
        assert(input.rows == 4);
    }

    void run() {
        std::string status = "EXHAUSTED";
        try {
            if (input.supplied[0] >= 0) {
                run_orbit(input.supplied);
            } else {
                for (int a = 0; a < input.choices; ++a) {
                    for (int b = 0; b < input.choices; ++b) {
                        if (map_bit(a) == map_bit(b)) continue;
                        const Mask used = map_bit(a) | map_bit(b);
                        for (int c = 0; c < input.choices; ++c) {
                            if (map_bit(c) & used) continue;
                            const Mask first_three = used | map_bit(c);
                            for (int d = c + 1; d < input.choices; ++d) {
                                if (!(map_bit(d) & first_three)) run_orbit({a, b, c, d});
                            }
                        }
                    }
                }
            }
        } catch (const Capped &) {
            status = "UNKNOWN";
        }
        coverage.flush();
        candidates.flush();
        if (!coverage || !candidates) throw std::runtime_error("incomplete proper-graph replay write");
        std::cout << "{\"status\":\"" << status << "\",\"orbits\":" << orbits << ",\"populated\":"
                  << populated << ",\"completed_square_placements\":" << complete
                  << ",\"tested_pairs\":" << tested_pairs << ",\"cpu_s\":" << budget.elapsed() << "}\n";
    }
};

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    Packet input;
    Budget time{std::clock(), input.seconds};
    Catalog catalog(input.choices, argv[1]);
    std::ofstream coverage(argv[2]), candidates(argv[3]);
    if (!coverage || !candidates) return 2;
    ProperReplay(input, catalog, time, coverage, candidates).run();
}
