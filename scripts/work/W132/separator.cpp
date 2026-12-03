// Full-column support enumeration and rollback join.
#include "model.hpp"

#include <iomanip>
#include <map>

class SquareTable {
    int choices;
    std::vector<Mask> endings;

    int index(int a, int b, int c) const { return (a * choices + b) * choices + c; }

public:
    std::uint64_t checked = 0, viable = 0;

    SquareTable(const Packet &input, const Budget &budget, const std::string &filename)
        : choices(input.choices), endings(choices * choices * choices) {
        std::ofstream dump(filename, std::ios::binary);
        if (!dump) throw std::runtime_error("cannot write square catalog");
        Equality equal(input.labels, 4);
        for (int a = 0; a < choices; ++a) {
            budget.check();
            for (int b = 0; b < choices; ++b) {
                if (map_bit(a) == map_bit(b)) continue;
                if (!equal.add(0, 2, input.directed[a]) ||
                    !equal.add(1, 2, input.directed[b])) std::abort();
                auto mark = equal.mark();
                const Mask first_maps = map_bit(a) | map_bit(b);
                for (int c = a; c < choices; ++c) {
                    if (first_maps & map_bit(c)) continue;
                    bool first_edge = equal.add(0, 3, input.directed[c]);
                    auto next = equal.mark();
                    for (int d = 0; d < choices; ++d) {
                        if ((first_maps | map_bit(c)) & map_bit(d)) continue;
                        const bool ok = first_edge && equal.add(1, 3, input.directed[d]);
                        equal.rewind(next);
                        ++checked;
                        viable += ok;
                        dump.put(char(ok));
                        if (ok) {
                            endings[index(a, b, c)] |= Mask{1} << d;
                            endings[index(c, d, a)] |= Mask{1} << b;
                        }
                    }
                    equal.rewind(mark);
                }
                equal.rewind(0);
            }
        }
        dump.close();
        if (!dump) throw std::runtime_error("incomplete square catalog write");
    }

    Mask next(int a, int b, int c) const { return endings[index(a, b, c)]; }

    bool allows(int a, int b, int c, int d) const {
        return next(a, b, c) & (Mask{1} << d);
    }
};

struct Counts {
    std::uint64_t nodes = 0, map_prunes = 0, square_prunes = 0, closure_prunes = 0;
    std::uint64_t dead_domains = 0, leaves = 0, color_nodes = 0;
    int depth = 0;

    Counts &operator+=(const Counts &other) {
        nodes += other.nodes;
        map_prunes += other.map_prunes;
        square_prunes += other.square_prunes;
        closure_prunes += other.closure_prunes;
        dead_domains += other.dead_domains;
        leaves += other.leaves;
        color_nodes += other.color_nodes;
        depth = std::max(depth, other.depth);
        return *this;
    }
};

void print_counts(std::ostream &out, const Counts &counts) {
    out << ",\"nodes\":" << counts.nodes << ",\"map_prunes\":" << counts.map_prunes
        << ",\"square_prunes\":" << counts.square_prunes
        << ",\"closure_prunes\":" << counts.closure_prunes
        << ",\"dead_domains\":" << counts.dead_domains
        << ",\"leaves\":" << counts.leaves << ",\"color_nodes\":" << counts.color_nodes
        << ",\"depth\":" << counts.depth;
}

class Separator {
    using Domains = std::array<std::vector<const Candidate *>, row_limit>;

    const Packet &input;
    const Budget &budget;
    const SquareTable &squares;
    std::ostream &checkpoint;
    const bool proper;
    Equality equal;
    std::map<Column, std::vector<Candidate>> cache;
    std::array<Column, row_limit> selected{};
    Column anchor{};
    std::vector<std::vector<int>> charts;
    Counts counts, total;
    std::uint64_t completed = 0, entered = 0, populated = 0;
    std::uint64_t local_trials = 0, local_rejected = 0, local_viable = 0;

    bool add_column(Equality &state, int chart, const Column &column) const {
        const int to = chart == input.full() ? 0 : chart;
        for (int row = 0; row < input.rows; ++row) {
            if (column[row] >= 0 && !state.add(row + 1, to, input.directed[column[row]])) {
                return false;
            }
        }
        return true;
    }

    std::vector<Candidate> build_support(const Column &key) {
        budget.check();
        std::vector<int> active;
        for (int row = 0; row < row_limit; ++row) {
            if (key[row] >= 0) active.push_back(row);
        }
        Equality local(input.labels, input.charts);
        if (!add_column(local, input.full(), key)) std::abort();
        const auto mark = local.mark();
        Mask forbidden = column_mask(key);
        const int row0 = active[0], row1 = active[1];
        const int row2 = active.size() == 3 ? active[2] : -1;
        std::vector<Candidate> supports;
        Column column;
        column.fill(-1);

        auto retain = [&] {
            ++local_trials;
            if (add_column(local, input.full() + 1, column)) {
                supports.emplace_back(column);
                ++local_viable;
            } else {
                ++local_rejected;
            }
            local.rewind(mark);
        };
        for (int a = 0; a < input.choices; ++a) {
            if (map_bit(a) & forbidden) continue;
            column[row0] = a;
            for (Mask seconds = squares.next(key[row0], key[row1], a); seconds;) {
                int b = take_first(seconds);
                if (map_bit(b) & forbidden) continue;
                column[row1] = b;
                if (row2 < 0) {
                    retain();
                    continue;
                }
                Mask last = squares.next(key[row0], key[row2], a) &
                            squares.next(key[row1], key[row2], b);
                while (last) {
                    int c = take_first(last);
                    if (map_bit(c) & forbidden) continue;
                    column[row2] = c;
                    retain();
                }
            }
        }
        return supports;
    }

    bool square_supported(int first, const Column &a, int second, const Column &b) const {
        std::array<int, 2> rows{};
        int count = 0;
        for (int row = 0; row < input.rows; ++row) {
            if (row != first && row != second && a[row] >= 0 && b[row] >= 0) rows[count++] = row;
        }
        if (count < 2) return true;
        return squares.allows(a[rows[0]], a[rows[1]], b[rows[0]], b[rows[1]]);
    }

    bool color() {
        ++counts.leaves;
        Coloring coloring(input.labels, input.charts, equal, budget);
        charts = coloring.finish();
        counts.color_nodes += coloring.nodes;
        if (charts.empty()) return false;
        std::rotate(charts.begin(), charts.begin() + 1, charts.begin() + input.rows + 1);
        return true;
    }

    bool join(const Domains &domains, unsigned pending, int depth) {
        if ((++counts.nodes & 127) == 1) budget.check();
        counts.depth = std::max(counts.depth, depth);
        if (!pending) return color();
        int best = -1;
        for (unsigned options = pending; options; options &= options - 1) {
            int missing = std::countr_zero(options);
            if (domains[missing].empty()) return false;
            if (best < 0 || domains[missing].size() < domains[best].size()) best = missing;
        }
        const unsigned rest = pending & ~(1u << best);
        const auto mark = equal.mark();
        Domains next;
        for (const Candidate *choice : domains[best]) {
            if (!add_column(equal, input.column(best), choice->column)) {
                ++counts.closure_prunes;
                equal.rewind(mark);
                continue;
            }
            bool dead = false;
            for (unsigned options = rest; options; options &= options - 1) {
                int missing = std::countr_zero(options);
                next[missing].clear();
                for (const Candidate *other : domains[missing]) {
                    if (choice->ids & other->ids) {
                        ++counts.map_prunes;
                    } else if (!square_supported(best, choice->column, missing, other->column)) {
                        ++counts.square_prunes;
                    } else {
                        next[missing].push_back(other);
                    }
                }
                if (next[missing].empty()) {
                    dead = true;
                    ++counts.dead_domains;
                    break;
                }
            }
            selected[best] = choice->column;
            if (!dead && join(next, rest, depth + 1)) return true;
            equal.rewind(mark);
        }
        return false;
    }

    bool run_orbit() {
        budget.check();
        ++entered;
        counts = Counts{};
        Domains domains;
        Mask occupied = column_mask(anchor);
        bool has_domains = true;
        for (int missing = 0; missing < input.rows; ++missing) {
            Column key = anchor;
            key[missing] = -1;
            if (proper && missing == 1) key[0] = -1;
            auto [entry, inserted] = cache.try_emplace(key);
            if (inserted) entry->second = build_support(key);
            for (const Candidate &candidate : entry->second) {
                if (candidate.ids & occupied) continue;
                if (!input.forced.empty() && candidate.column != input.forced[missing]) continue;
                domains[missing].push_back(&candidate);
            }
            has_domains &= !domains[missing].empty();
        }
        if (has_domains) ++populated;
        if (!add_column(equal, input.full(), anchor)) std::abort();
        bool found = join(domains, (1u << input.rows) - 1, 0);
        total += counts;
        ++completed;
        print_checkpoint(domains, found);
        equal.rewind(0);
        return found;
    }

    void print_checkpoint(const Domains &domains, bool found) {
        checkpoint << "{\"anchor\":";
        print_column(checkpoint, anchor, input.rows);
        checkpoint << ",\"support\":[";
        for (int missing = 0; missing < input.rows; ++missing) {
            if (missing) checkpoint << ',';
            std::uint64_t sum = 0, square_sum = 0;
            for (const Candidate *candidate : domains[missing]) {
                std::uint64_t code = candidate_code(*candidate);
                sum += code;
                square_sum += code * code;
            }
            checkpoint << '[' << domains[missing].size() << ',' << sum << ',' << square_sum << ']';
        }
        checkpoint << ']';
        if (input.labels == 3) {
            checkpoint << ",\"exact_support\":[";
            for (int missing = 0; missing < input.rows; ++missing) {
                if (missing) checkpoint << ',';
                checkpoint << '[';
                bool first = true;
                for (const Candidate *candidate : domains[missing]) {
                    if (!first) checkpoint << ',';
                    first = false;
                    checkpoint << candidate_code(*candidate);
                }
                checkpoint << ']';
            }
            checkpoint << ']';
        }
        checkpoint << ",\"sat\":" << (found ? "true" : "false");
        print_counts(checkpoint, counts);
        checkpoint << "}\n";
        checkpoint.flush();
        if (!checkpoint) throw std::runtime_error("incomplete orbit checkpoint write");
    }

    bool enumerate(int row, int start, Mask ids) {
        if (row == input.rows) return run_orbit();
        for (int choice = start; choice < input.choices; ++choice) {
            if (ids & map_bit(choice)) continue;
            anchor[row] = choice;
            int next = !proper || row == 2 ? choice + 1 : 0;
            if (enumerate(row + 1, next, ids | map_bit(choice))) return true;
        }
        return false;
    }

public:
    Separator(const Packet &packet, const Budget &time, const SquareTable &table,
              std::ostream &coverage, bool remove_one)
        : input(packet), budget(time), squares(table), checkpoint(coverage), proper(remove_one),
          equal(input.labels, input.charts) {
        anchor.fill(-1);
    }

    void run() {
        std::string status;
        try {
            if (input.supplied[0] >= 0) anchor = input.supplied;
            bool found = input.supplied[0] >= 0 ? run_orbit() : enumerate(0, 0, 0);
            status = found ? "SAT" : "EXHAUSTED";
        } catch (const Capped &) {
            status = "UNKNOWN";
            if (entered != completed) total += counts;
        }
        std::cout << "{\"status\":\"" << status << "\",\"completed\":" << completed
                  << ",\"entered\":" << entered << ",\"populated\":" << populated
                  << ",\"cached\":" << cache.size() << ",\"local_trials\":" << local_trials
                  << ",\"local_rejected\":" << local_rejected << ",\"local_viable\":" << local_viable
                  << ",\"square_cases\":" << squares.checked << ",\"square_viable\":" << squares.viable
                  << ",\"cpu_s\":" << std::setprecision(9) << budget.elapsed();
        print_counts(std::cout, total);
        if (status == "SAT") {
            std::cout << ",\"anchor\":";
            print_column(std::cout, anchor, input.rows);
            std::cout << ",\"columns\":[";
            for (int missing = 0; missing < input.rows; ++missing) {
                if (missing) std::cout << ',';
                print_column(std::cout, selected[missing], input.rows);
            }
            std::cout << "],\"charts\":";
            print_charts(charts);
        }
        std::cout << "}\n";
    }
};

int main(int argc, char **argv) {
    const bool proper = argc == 4 && std::string(argv[3]) == "--proper";
    if (argc != 3 && !proper) return 2;
    Packet input;
    if (proper && input.rows != 4) return 2;
    Budget budget{std::clock(), input.seconds};
    try {
        SquareTable squares(input, budget, argv[1]);
        std::ofstream checkpoint(argv[2]);
        if (!checkpoint) return 2;
        Separator(input, budget, squares, checkpoint, proper).run();
    } catch (const Capped &) {
        std::cout << "{\"status\":\"UNKNOWN\",\"stage\":\"squares\",\"cpu_s\":"
                  << budget.elapsed() << "}\n";
    }
}
