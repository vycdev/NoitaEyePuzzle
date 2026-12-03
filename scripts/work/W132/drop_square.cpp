// Test whether deleting one full-column square weakens the sufficient set.
#include "projection_core.hpp"

#include <map>

struct AnchoredSquare {
    int missing, first, second;
    auto operator<=>(const AnchoredSquare &) const = default;
};

using Rule = std::pair<unsigned, AnchoredSquare>;

unsigned rename_edges(unsigned mask, const Index &permutation) {
    unsigned result = 0;
    for (int i = 0; i < 6; ++i) {
        if (!(mask & (1u << i))) continue;
        auto [a, b] = square_pairs[i];
        auto [x, y] = std::minmax(permutation[a], permutation[b]);
        int index = int(std::find(square_pairs.begin(), square_pairs.end(), Edge(x, y)) -
                        square_pairs.begin());
        assert(index < 6);
        result |= 1u << index;
    }
    return result;
}

Rule representative(const Rule &rule) {
    auto [mask, drop] = rule;
    Rule minimum = rule;
    Index permutation{0, 1, 2, 3};
    do {
        auto [a, b] = std::minmax(permutation[drop.first], permutation[drop.second]);
        Rule transformed{rename_edges(mask, permutation), {permutation[drop.missing], a, b}};
        minimum = std::min(minimum, transformed);
    } while (std::next_permutation(permutation.begin(), permutation.end()));
    return minimum;
}

void print_rule(const Rule &rule) {
    const auto [mask, drop] = rule;
    std::cout << '[' << mask << ',' << drop.missing << ',' << drop.first << ',' << drop.second << ']';
}

struct Case {
    Rule rule;
    int group;
};

struct Outcome {
    Rule representative;
    int members = 0;
    std::uint64_t tests = 0, empty = 0;
    int solved_at = 0;
    Rule rule;
    Column anchor;
    std::array<Column, 4> columns;
};

class Ablation {
    const Packet &input;
    const Catalog &catalog;
    const Budget &budget;
    std::ostream &checkpoint;
    std::vector<Outcome> outcomes;
    std::map<AnchoredSquare, std::vector<Case>> menus;
    Column anchor;
    int orbit_count = 0, witnessed = 0;
    std::uint64_t pair_checks = 0;
    PairTables pair_tables;

    void make_menus() {
        std::map<Rule, int> groups;
        for (unsigned mask = 0; mask < 64; ++mask) {
            Rule check{mask, {0, 1, 2}};
            if (representative(check).first != 15) continue;
            for (int missing = 0; missing < 4; ++missing) {
                for (auto [r, s] : square_pairs) {
                    if (missing == r || missing == s) continue;
                    AnchoredSquare drop{missing, r, s};
                    Rule rule{mask, drop};
                    Rule canonical = representative(rule);
                    auto [it, inserted] = groups.try_emplace(canonical, int(outcomes.size()));
                    if (inserted) {
                        Outcome fresh{};
                        fresh.representative = canonical;
                        outcomes.push_back(fresh);
                    }
                    ++outcomes[it->second].members;
                    menus[drop].push_back({rule, it->second});
                }
            }
        }
        assert(menus.size() == 12);
    }

    std::vector<Candidate> relaxed(const AnchoredSquare &drop) const {
        int center = -1;
        for (int row = 0; row < 4; ++row) {
            if (row != drop.missing && row != drop.first && row != drop.second) center = row;
        }
        assert(center >= 0);
        std::vector<Candidate> result;
        const Mask occupied = column_mask(anchor);
        Column column;
        column.fill(-1);

        for (int choice = 0; choice < input.choices; ++choice) {
            if (map_bit(choice) & occupied) continue;
            column[center] = choice;
            for (Mask first = catalog.next(anchor[center], anchor[drop.first], choice); first;) {
                int a = take_first(first);
                if (map_bit(a) & occupied) continue;
                column[drop.first] = a;
                Mask second = catalog.next(anchor[center], anchor[drop.second], choice);
                while (second) {
                    int b = take_first(second);
                    if (map_bit(b) & (occupied | map_bit(a))) continue;
                    column[drop.second] = b;
                    result.emplace_back(column);
                }
            }
        }
        return result;
    }

    void mark_pairs(const SupportLists &lists, unsigned required) {
        for (int edge = 0; edge < 6; ++edge) {
            auto [a, b] = square_pairs[edge];
            const auto &left = lists[a];
            const auto &right = lists[b];
            pair_tables[edge].reset(int(left.size()), int(right.size()));
            for (int i = 0; i < int(left.size()); ++i) {
                for (int j = 0; j < int(right.size()); ++j) {
                    ++pair_checks;
                    if (!(left[i].ids & right[j].ids)) {
                        bool passes = (required & (1u << edge)) &&
                                      cross_square(input, catalog, left[i], right[j], a, b);
                        pair_tables[edge].mark(i, j, passes);
                    }
                }
            }
        }
    }

    void print_support(const AnchoredSquare &drop, const std::vector<Candidate> &supports) {
        checkpoint << "{\"drop\":[" << drop.missing << ',' << drop.first << ',' << drop.second
                   << "],\"codes\":[";
        for (std::size_t i = 0; i < supports.size(); ++i) {
            if (i) checkpoint << ',';
            checkpoint << candidate_code(supports[i]);
        }
        checkpoint << "]}\n";
    }

    bool test_anchor() {
        budget.check();
        ++orbit_count;
        SupportLists ordinary;
        for (int missing = 0; missing < 4; ++missing) {
            Column key = anchor;
            key[missing] = -1;
            for (const Candidate &candidate : square_support(input, catalog, key)) {
                if (!(candidate.ids & column_mask(anchor))) ordinary[missing].push_back(candidate);
            }
        }
        for (const auto &[drop, menu] : menus) {
            unsigned required = 0;
            bool pending = false;
            for (const Case &entry : menu) {
                if (!outcomes[entry.group].solved_at) {
                    required |= entry.rule.first;
                    pending = true;
                }
            }
            if (!pending && input.supplied[0] < 0) continue;
            bool empty = false;
            for (int i = 0; i < 4; ++i) {
                if (i != drop.missing && ordinary[i].empty()) empty = true;
            }
            std::vector<Candidate> changes;
            if (!empty || input.supplied[0] >= 0) changes = relaxed(drop);
            if (input.supplied[0] >= 0) print_support(drop, changes);
            empty |= changes.empty();
            if (pending && !empty) {
                ordinary[drop.missing].swap(changes);
                mark_pairs(ordinary, required);
            }
            for (const Case &entry : menu) {
                Outcome &outcome = outcomes[entry.group];
                if (outcome.solved_at) continue;
                if (empty) {
                    ++outcome.empty;
                    continue;
                }
                ++outcome.tests;
                Index joined = join_halves(pair_tables, int(ordinary[0].size()), entry.rule.first);
                if (joined[0] == -1) continue;
                outcome.solved_at = orbit_count;
                outcome.rule = entry.rule;
                outcome.anchor = anchor;
                for (int i = 0; i < 4; ++i) outcome.columns[i] = ordinary[i][joined[i]].column;
                ++witnessed;
            }
            if (pending && !empty) ordinary[drop.missing].swap(changes);
        }
        return witnessed == int(outcomes.size());
    }

    bool visit(int row, int first) {
        if (row == 4) return test_anchor();
        for (int choice = first; choice < input.choices; ++choice) {
            anchor[row] = choice;
            if (visit(row + 1, (choice / 2 + 1) * 2)) return true;
        }
        return false;
    }

public:
    Ablation(const Packet &packet, const Catalog &table, const Budget &time, std::ostream &out)
        : input(packet), catalog(table), budget(time), checkpoint(out) {
        assert(input.rows == 4);
        make_menus();
    }

    void run() {
        std::string status;
        try {
            bool all_found;
            if (input.supplied[0] >= 0) {
                anchor = input.supplied;
                all_found = test_anchor();
            } else {
                all_found = visit(0, 0);
            }
            status = all_found ? "WITNESSES" : "EXHAUSTED";
        } catch (const Capped &) {
            status = "UNKNOWN";
        }
        checkpoint.flush();
        if (!checkpoint) throw std::runtime_error("incomplete ablation support write");
        std::cout << "{\"status\":\"" << status << "\",\"orbits\":" << orbit_count
                  << ",\"pair_checks\":" << pair_checks << ",\"cpu_s\":" << budget.elapsed()
                  << ",\"groups\":[";
        bool first = true;
        for (const Outcome &outcome : outcomes) {
            if (!first) std::cout << ',';
            first = false;
            std::cout << "{\"group\":";
            print_rule(outcome.representative);
            std::cout << ",\"members\":" << outcome.members << ",\"tests\":" << outcome.tests
                      << ",\"empty\":" << outcome.empty << ",\"witness\":";
            if (!outcome.solved_at) {
                std::cout << "null}";
                continue;
            }
            std::cout << "{\"at\":" << outcome.solved_at << ",\"rule\":";
            print_rule(outcome.rule);
            std::cout << ",\"anchor\":";
            print_column(std::cout, outcome.anchor, 4);
            std::cout << ",\"columns\":[";
            for (int i = 0; i < 4; ++i) {
                if (i) std::cout << ',';
                print_column(std::cout, outcome.columns[i], 4);
            }
            std::cout << "]}}";
        }
        std::cout << "]}\n";
    }
};

int main(int argc, char **argv) {
    if (argc != 3) return 2;
    Packet input;
    Budget time{std::clock(), input.seconds};
    Catalog catalog(input.choices, argv[1]);
    std::ofstream checkpoint(argv[2]);
    if (!checkpoint) return 2;
    Ablation(input, catalog, time, checkpoint).run();
}
