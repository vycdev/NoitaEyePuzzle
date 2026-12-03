// Independent full-column audit on the transposed graph.
// Uses literal arrow adjacency and graph traversal for equality closure.
#include "model.hpp"

#include <iomanip>
#include <map>

class Walk {
    using Adjacency = std::array<int, chart_limit>;
    const Packet &input;
    const int vertex_count;
    std::array<Adjacency, chart_limit * max_alphabet> edges;
    std::array<int, chart_limit * max_alphabet> degrees{};
    std::array<int, chart_limit * max_alphabet> color{};
    std::array<int, chart_limit * max_alphabet> predecessor{};
    int group = 0;

    static int from_chart(int vertex, int labels) { return vertex / labels; }

    void edge(int a, int b) {
        edges[a][degrees[a]++] = b;
        edges[b][degrees[b]++] = a;
    }

    void column(int column, const Column &choices) {
        for (int row = 0; row < input.rows; ++row) {
            if (choices[row] < 0) continue;
            // Under transposition the chosen row-to-column map is read
            // backwards from the left (old column) to the right (old row).
            for (const auto &[y, x] : input.directed[choices[row] ^ 1]) {
                edge(column * input.labels + y, (input.rows + 1 + row) * input.labels + x);
            }
        }
    }

    std::vector<int> path(int from, int to) const {
        std::vector<int> first, second;
        for (int a = from; a >= 0; a = predecessor[a]) first.push_back(a);
        for (int b = to; b >= 0; b = predecessor[b]) second.push_back(b);
        int common = -1;
        while (!first.empty() && !second.empty() && first.back() == second.back()) {
            common = first.back();
            first.pop_back();
            second.pop_back();
        }
        assert(common >= 0);
        first.push_back(common);
        first.insert(first.end(), second.rbegin(), second.rend());
        return first;
    }

public:
    explicit Walk(const Packet &packet) : input(packet), vertex_count(input.labels * input.charts) {}

    bool trial(const Column &anchor, const std::array<Column, row_limit> &columns,
               unsigned placed, std::vector<int> *certificate = nullptr) {
        std::fill_n(degrees.begin(), vertex_count, 0);
        std::fill_n(color.begin(), vertex_count, -1);
        column(0, anchor);
        for (unsigned pending = placed; pending; pending &= pending - 1) {
            int missing = std::countr_zero(pending);
            column(missing + 1, columns[missing]);
        }
        group = 0;
        for (int start = 0; start < vertex_count; ++start) {
            if (color[start] >= 0 || degrees[start] == 0) continue;
            std::array<int, chart_limit> label_at_chart;
            label_at_chart.fill(-1);
            std::array<int, chart_limit> queue;
            int first = 0, last = 0;
            queue[last++] = start;
            color[start] = group;
            predecessor[start] = -1;
            label_at_chart[from_chart(start, input.labels)] = start;
            while (first < last) {
                int a = queue[first++];
                for (int i = 0; i < degrees[a]; ++i) {
                    int b = edges[a][i];
                    if (color[b] == group) continue;
                    assert(color[b] == -1);
                    predecessor[b] = a;
                    int &same_chart = label_at_chart[from_chart(b, input.labels)];
                    if (same_chart >= 0) {
                        if (certificate) *certificate = path(same_chart, b);
                        return false;
                    }
                    same_chart = b;
                    color[b] = group;
                    queue[last++] = b;
                }
            }
            ++group;
        }
        return true;
    }
};

class DirectSquares {
    using Image = std::array<int, max_alphabet>;

    const int choices;
    const int labels;
    std::vector<Image> products;
    std::vector<std::int8_t> cache;

    int key(int a, int b) const { return a * choices + b; }

    bool same_where_defined(const Image &a, const Image &b) const {
        for (int x = 0; x < labels; ++x) {
            if (a[x] >= 0 && b[x] >= 0 && a[x] != b[x]) return false;
        }
        return true;
    }

public:
    explicit DirectSquares(const Packet &input)
        : choices(input.choices), labels(input.labels), products(choices * choices),
          cache(products.size() * products.size(), -1) {
        std::vector<Image> maps(choices);
        for (std::size_t i = 0; i < maps.size(); ++i) {
            maps[i].fill(-1);
            for (const auto &[x, y] : input.directed[i]) maps[i][x] = y;
        }
        for (int a = 0; a < choices; ++a) {
            for (int b = 0; b < choices; ++b) {
                auto &image = products[key(a, b)];
                for (int x = 0; x < labels; ++x) {
                    int y = maps[a][x];
                    image[x] = y < 0 ? -1 : maps[b][y];
                }
            }
        }
    }

    bool permits(int a, int b, int c, int d) {
        int p = key(a, b), q = key(c, d);
        if (p > q) std::swap(p, q);
        auto &answer = cache[p * products.size() + q];
        if (answer >= 0) return answer;
        // Test the diagonal two-step paths in both directions. A conflict
        // is exactly a nonidentity four-step walk from one of four charts.
        answer =
            same_where_defined(products[key(a, b ^ 1)], products[key(c, d ^ 1)]) &&
            same_where_defined(products[key(b, a ^ 1)], products[key(d, c ^ 1)]) &&
            same_where_defined(products[key(a ^ 1, c)], products[key(b ^ 1, d)]) &&
            same_where_defined(products[key(c ^ 1, a)], products[key(d ^ 1, b)]);
        return answer;
    }
};

class Audit {
    const Packet &input;
    const Budget &budget;
    std::ostream &checkpoint;
    Walk walk;
    DirectSquares squares;
    std::map<Column, std::vector<Candidate>> cache;
    std::array<Column, row_limit> selected{};
    Column anchor{};
    std::uint64_t completed = 0, entered = 0, local_trials = 0;
    std::uint64_t local_prunes = 0, distinct_prunes = 0, walk_prunes = 0;
    std::uint64_t join_trials = 0, leaves = 0, populated = 0, color_nodes = 0;
    std::vector<int> witness;
    Column witness_anchor;
    std::array<Column, row_limit> witness_columns;
    unsigned witness_placed = 0;
    std::vector<std::vector<int>> charts;

    void remember(const Column &full, const std::array<Column, row_limit> &columns,
                  unsigned placed) {
        if (!witness.empty()) return;
        if (walk.trial(full, columns, placed, &witness)) std::abort();
        witness_anchor = full;
        witness_columns = columns;
        witness_placed = placed;
    }

    void add_local(const Column &key, int missing, const std::vector<int> &rows,
                   int index, Mask used, Column &value, std::vector<Candidate> &supports) {
        if (index == int(rows.size())) {
            ++local_trials;
            std::array<Column, row_limit> columns{};
            columns[missing] = value;
            if (walk.trial(key, columns, 1u << missing)) {
                supports.emplace_back(value);
            } else {
                ++local_prunes;
                remember(key, columns, 1u << missing);
            }
            return;
        }
        const int row = rows[index];
        for (int choice = input.choices - 1; choice >= 0; --choice) {
            if (map_bit(choice) & used) continue;
            bool viable = true;
            if (input.labels != 3) {
                for (int j = 0; j < index && viable; ++j) {
                    const int earlier = rows[j];
                    viable = squares.permits(key[earlier], key[row], value[earlier], choice);
                }
            }
            if (!viable) continue;
            value[row] = choice;
            add_local(key, missing, rows, index + 1, used | map_bit(choice), value, supports);
        }
    }

    bool color() {
        ++leaves;
        Equality equal(input.labels, input.charts);
        auto add = [&](int chart, const Column &column) {
            for (int row = 0; row < input.rows; ++row) {
                if (column[row] >= 0 &&
                    !equal.add(chart, input.rows + 1 + row, input.directed[column[row] ^ 1])) {
                    std::abort();
                }
            }
        };
        add(0, anchor);
        for (int missing = 0; missing < input.rows; ++missing) {
            add(missing + 1, selected[missing]);
        }
        Coloring coloring(input.labels, input.charts, equal, budget);
        charts = coloring.finish();
        color_nodes += coloring.nodes;
        return !charts.empty();
    }

    using Domains = std::array<std::vector<const Candidate *>, row_limit>;

    bool join(const Domains &domains, int depth, Mask used) {
        if (depth == input.rows) return color();
        // Reverse missing-row order, with no cross-column square prune.
        const int missing = input.rows - 1 - depth;
        for (const Candidate *candidate : domains[missing]) {
            if ((++join_trials & 255) == 1) budget.check();
            if (candidate->ids & used) {
                ++distinct_prunes;
                continue;
            }
            selected[missing] = candidate->column;
            const unsigned placed = ((1u << input.rows) - 1) ^ ((1u << missing) - 1);
            if (!walk.trial(anchor, selected, placed)) {
                ++walk_prunes;
                remember(anchor, selected, placed);
                continue;
            }
            if (join(domains, depth + 1, used | candidate->ids)) return true;
        }
        return false;
    }

    bool orbit() {
        budget.check();
        ++entered;
        Domains domains;
        const Mask occupied = column_mask(anchor);
        bool has_domains = true;
        for (int missing = 0; missing < input.rows; ++missing) {
            Column key = anchor;
            key[missing] = -1;
            auto [entry, inserted] = cache.try_emplace(key);
            if (inserted) {
                std::vector<int> rows;
                for (int row = input.rows - 1; row >= 0; --row) {
                    if (row != missing) rows.push_back(row);
                }
                Column value;
                value.fill(-1);
                add_local(key, missing, rows, 0, column_mask(key), value, entry->second);
            }
            for (const Candidate &candidate : entry->second) {
                if (candidate.ids & occupied) continue;
                if (!input.forced.empty() && candidate.column != input.forced[missing]) continue;
                domains[missing].push_back(&candidate);
            }
            has_domains &= !domains[missing].empty();
        }
        populated += has_domains;
        const auto initial_leaves = leaves;
        const bool found = has_domains && join(domains, 0, occupied);
        ++completed;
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
        checkpoint << ",\"leaves\":" << leaves - initial_leaves
                   << ",\"sat\":" << (found ? "true" : "false") << "}\n";
        checkpoint.flush();
        if (!checkpoint) throw std::runtime_error("incomplete audit checkpoint write");
        return found;
    }

    bool pick_ids(int row, int first, Column ids) {
        if (row == input.rows) {
            for (unsigned flips = 0; flips < (1u << input.rows); ++flips) {
                for (int k = 0; k < input.rows; ++k) {
                    anchor[k] = 2 * ids[k] + ((flips >> k) & 1u);
                }
                if (orbit()) return true;
            }
            return false;
        }
        for (int id = first; id <= input.maps - input.rows + row; ++id) {
            ids[row] = id;
            if (pick_ids(row + 1, id + 1, ids)) return true;
        }
        return false;
    }

public:
    Audit(const Packet &spec, const Budget &time, std::ostream &coverage)
        : input(spec), budget(time), checkpoint(coverage), walk(input), squares(input) {
        anchor.fill(-1);
        for (auto &value : selected) value.fill(-1);
    }

    void run() {
        std::string status;
        try {
            if (input.supplied[0] >= 0) anchor = input.supplied;
            bool found = input.supplied[0] >= 0 ? orbit() : pick_ids(0, 0, anchor);
            status = found ? "SAT" : "EXHAUSTED";
        } catch (const Capped &) {
            status = "UNKNOWN";
        }
        std::cout << "{\"status\":\"" << status << "\",\"completed\":" << completed
                  << ",\"entered\":" << entered << ",\"populated\":" << populated
                  << ",\"cached\":" << cache.size() << ",\"local_trials\":" << local_trials
                  << ",\"local_prunes\":" << local_prunes << ",\"distinct_prunes\":" << distinct_prunes
                  << ",\"walk_prunes\":" << walk_prunes << ",\"leaves\":" << leaves
                  << ",\"join_trials\":" << join_trials << ",\"color_nodes\":" << color_nodes
                  << ",\"cpu_s\":" << std::setprecision(9) << budget.elapsed();
        if (!witness.empty()) {
            std::cout << ",\"collision\":{\"anchor\":";
            print_column(std::cout, witness_anchor, input.rows);
            std::cout << ",\"columns\":[";
            bool first = true;
            for (int missing = 0; missing < input.rows; ++missing) {
                if (!(witness_placed & (1u << missing))) continue;
                if (!first) std::cout << ',';
                first = false;
                std::cout << '[' << missing << ',';
                print_column(std::cout, witness_columns[missing], input.rows);
                std::cout << ']';
            }
            std::cout << "],\"vertices\":[";
            for (std::size_t i = 0; i < witness.size(); ++i) {
                if (i) std::cout << ',';
                std::cout << '[' << witness[i] / input.labels << ',' << witness[i] % input.labels << ']';
            }
            std::cout << "]}";
        }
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
    if (argc != 2) return 2;
    Packet input;
    Budget budget{std::clock(), input.seconds};
    std::ofstream checkpoint(argv[1]);
    if (!checkpoint) return 2;
    Audit(input, budget, checkpoint).run();
}
