// Exact W257 frontier: finite exceptional split, then a least-supported strict cover.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <string>
#include <unordered_set>
#include <vector>

using Mask = __uint128_t;
using Local = uint32_t;
constexpr Local impossible = std::numeric_limits<Local>::max();

int first(Mask mask) {
    auto low = static_cast<uint64_t>(mask);
    return low ? std::countr_zero(low)
               : 64 + std::countr_zero(static_cast<uint64_t>(mask >> 64));
}

int count(Mask mask) {
    return std::popcount(static_cast<uint64_t>(mask)) +
           std::popcount(static_cast<uint64_t>(mask >> 64));
}

Mask label_bit(int label) { return Mask{1} << label; }

struct Weight {
    int demand;
    std::vector<int> coefficients;
    std::vector<int> left, right;
};

struct Column {
    Mask labels;
    Local local;
};

struct Input {
    int n, strict_slots, group_count, optional_count;
    bool reverse_ties;
    std::vector<int> sizes, optional;
    std::vector<Weight> weights;
    std::vector<Column> columns;
    std::vector<std::vector<int>> incidence;
    std::vector<uint8_t> broad;
    Mask mandatory = 0;
    Local singleton = 0;
    bool at_most_one_optional = true;
    Local universe;
    int loose_size = 0;

    explicit Input(std::istream &in) {
        int weight_count, column_count, broad_count, order;
        in >> n >> strict_slots >> group_count >> optional_count >> weight_count >>
            column_count >> broad_count >> order;
        assert(in && 0 < n && n < 128 && optional_count <= 24 && group_count == 3);
        reverse_ties = order < 0;
        universe = (Local{1} << optional_count) - 1;
        sizes.resize(group_count);
        for (auto &size : sizes) {
            in >> size;
            loose_size += size;
        }
        assert(std::is_sorted(sizes.begin(), sizes.end()));
        std::vector<Local> index(n);
        optional.resize(optional_count);
        mandatory = (Mask{1} << n) - 1;
        for (int i = 0; i < optional_count; ++i) {
            int label;
            in >> label;
            assert(0 <= label && label < n && !index[label]);
            index[label] = Local{1} << i;
            optional[i] = label;
            mandatory ^= label_bit(label);
        }
        const int half = optional_count / 2;
        for (int i = 0; i < weight_count; ++i) {
            Weight row;
            in >> row.demand;
            row.coefficients.resize(n);
            for (auto &w : row.coefficients) in >> w;
            row.left.resize(Local{1} << half);
            row.right.resize(Local{1} << (optional_count - half));
            for (Local x = 1; x < row.left.size(); ++x) {
                row.left[x] = row.left[x & (x - 1)] +
                              row.coefficients[optional[std::countr_zero(x)]];
            }
            for (Local x = 1; x < row.right.size(); ++x) {
                row.right[x] = row.right[x & (x - 1)] +
                               row.coefficients[optional[half + std::countr_zero(x)]];
            }
            weights.push_back(std::move(row));
        }
        incidence.resize(n);
        broad.resize(Local{1} << optional_count);
        auto read_group = [&](int size) {
            assert(1 <= size && size <= 5);
            Column result{0, 0};
            for (int k = 0; k < size; ++k) {
                int label;
                in >> label;
                assert(in && 0 <= label && label < n && !(result.labels & label_bit(label)));
                result.labels |= label_bit(label);
                result.local |= index[label];
            }
            return result;
        };
        for (int i = 0; i < column_count; ++i) {
            int size;
            in >> size;
            auto column = read_group(size);
            for (Mask m = column.labels; m; m &= m - 1) {
                incidence[first(m)].push_back(i);
            }
            if (size == 1) singleton |= column.local;
            if (std::popcount(column.local) > 1) at_most_one_optional = false;
            columns.push_back(column);
        }
        for (int i = 0; i < broad_count; ++i) {
            int size;
            in >> size;
            auto group = read_group(size);
            assert(std::popcount(group.local) == size && broad[group.local] == 0);
            broad[group.local] = size;
        }
        for (auto &row : incidence) {
            // Try high-cardinality strict columns first. This order has no pruning role.
            std::stable_sort(row.begin(), row.end(), [&](int a, int b) {
                return count(columns[a].labels) > count(columns[b].labels);
            });
        }
    }

    bool passes_weights(Local mask) const {
        const int half = optional_count / 2;
        Local left = mask & ((Local{1} << half) - 1);
        Local right = mask >> half;
        return std::all_of(weights.begin(), weights.end(), [&](const Weight &row) {
            return row.left[left] + row.right[right] >= row.demand;
        });
    }

    Mask full_mask(Local local) const {
        Mask result = 0;
        for (; local; local &= local - 1) {
            result |= label_bit(optional[std::countr_zero(local)]);
        }
        return result;
    }
};

template <typename Match>
bool choose_group(Local pool, int size, Local chosen, Match &match) {
    if (!size) return match(chosen);
    while (std::popcount(pool) >= size) {
        Local bit = pool & -pool;
        pool ^= bit;
        if (choose_group(pool, size - 1, chosen | bit, match)) return true;
    }
    return false;
}

struct Timeout {};

struct Frontier {
    const Input &input;
    const std::clock_t deadline;
    // Values are first groups of cached splits, or impossible. Zero means unvisited.
    std::vector<Local> pair, accepted, extension;
    uint64_t pair_checks = 0;
    uint64_t candidates = 0, weight_pass = 0, exceptional_pass = 0;
    bool complete = false;

    Frontier(const Input &in, double seconds)
        : input(in), deadline(std::clock() + seconds * CLOCKS_PER_SEC),
          pair(Local{1} << in.optional_count), accepted(pair.size()),
          extension(pair.size(), impossible) {}

    void check_time() const {
        if (std::clock() >= deadline) throw Timeout{};
    }

    Local two_groups(Local set) {
        Local &cached = pair[set];
        if (cached) return cached;
        if ((++pair_checks & 1023) == 0) check_time();
        cached = impossible;
        auto found = [&](Local a) {
            if (input.broad[a] != input.sizes[1] ||
                input.broad[set ^ a] != input.sizes[2]) return false;
            cached = a;
            return true;
        };
        // Same-sized complements are interchangeable, so fix the lowest label in the first.
        Local fixed = input.sizes[1] == input.sizes[2] ? set & -set : 0;
        choose_group(set ^ fixed, input.sizes[1] - (fixed != 0), fixed, found);
        return cached;
    }

    Local three_groups(Local set) {
        Local small = impossible;
        auto found = [&](Local a) {
            if (input.broad[a] != input.sizes[0] || two_groups(set ^ a) == impossible) return false;
            small = a;
            return true;
        };
        Local fixed = input.sizes[0] == input.sizes[2] ? set & -set : 0;
        choose_group(set ^ fixed, input.sizes[0] - (fixed != 0), fixed, found);
        return small;
    }

    void enumerate() {
        auto check = [&](Local loose) {
            if ((++candidates & 1023) == 0) check_time();
            if (!input.passes_weights(loose)) return false;
            ++weight_pass;
            Local first_group = three_groups(loose);
            if (first_group != impossible) {
                ++exceptional_pass;
                accepted[loose] = first_group;
                extension[input.universe ^ loose] = loose;
            }
            return false;
        };
        choose_group(input.universe, input.loose_size, 0, check);
        // Downward closure of eligible strict masks, storing a completing loose set.
        for (Local strict = input.universe; strict; --strict) {
            if ((strict & 65535) == 0) check_time();
            if (extension[strict] == impossible) continue;
            for (Local bits = strict; bits; bits &= bits - 1) {
                Local child = strict ^ (bits & -bits);
                if (extension[child] == impossible) extension[child] = extension[strict];
            }
        }
        complete = true;
    }

    Local completing(Local strict, Local forbidden_strict) const {
        Local candidate = extension[strict];
        if (candidate == impossible || !(forbidden_strict & ~candidate)) return candidate;
        Local available = input.universe & ~(strict | forbidden_strict);
        Local answer = impossible;
        auto found = [&](Local extra) {
            Local loose = forbidden_strict | extra;
            if (!accepted[loose]) return false;
            answer = loose;
            return true;
        };
        int needed = input.loose_size - std::popcount(forbidden_strict);
        if (needed >= 0) choose_group(available, needed, 0, found);
        return answer;
    }

    std::array<Mask, 3> groups(Local loose) {
        Local first_group = accepted[loose];
        assert(first_group != 0);
        Local second_group = two_groups(loose ^ first_group);
        assert(second_group != impossible);
        return {input.full_mask(first_group), input.full_mask(second_group),
                input.full_mask(loose ^ first_group ^ second_group)};
    }
};

struct State {
    Mask left;
    Local deferred;
    int slots;
    bool operator==(const State &) const = default;
};

struct StateHash {
    size_t operator()(const State &state) const {
        uint64_t upper = static_cast<uint64_t>(state.left >> 64);
        uint64_t lower = static_cast<uint64_t>(state.left);
        return lower ^ std::rotl(upper * 0x9e3779b97f4a7c15ULL, 27) ^
               (static_cast<uint64_t>(state.deferred) << 19) ^ state.slots;
    }
};

struct Solver {
    const Input &input;
    Frontier &frontier;
    static constexpr size_t cache_limit = 2'000'000;
    std::unordered_set<State, StateHash> failed;
    uint64_t nodes = 0, cached = 0, loose_prunes = 0, count_prunes = 0, empty_labels = 0;
    int root_label = -1;
    std::vector<int> root_branches;
    int root_finished = 0;
    std::vector<Mask> witness_strict;
    Local witness_loose = impossible;

    Solver(const Input &in, Frontier &remaining) : input(in), frontier(remaining) {}

    bool search(Mask left, Local used_optional, Local deferred, int slots, bool root = false) {
        if ((++nodes & 1023) == 0) frontier.check_time();
        const int labels = count(left) - input.loose_size + std::popcount(deferred);
        if (labels < slots || labels > 5 * slots || slots < 0) {
            ++count_prunes;
            return false;
        }
        if (input.at_most_one_optional &&
            slots < input.optional_count - input.loose_size - std::popcount(used_optional)) {
            ++count_prunes;
            return false;
        }
        if (frontier.completing(used_optional, deferred) == impossible) {
            ++loose_prunes;
            return false;
        }
        State state{left, deferred, slots};
        if (failed.contains(state)) {
            ++cached;
            return false;
        }

        Mask required = left & input.mandatory;
        if (input.at_most_one_optional && !required) {
            Local forbidden = input.universe & ~(input.singleton | used_optional);
            Local loose = frontier.completing(used_optional, forbidden | deferred);
            if (loose != impossible) {
                Local singles = input.universe & ~(used_optional | loose);
                assert(std::popcount(singles) == slots);
                witness_loose = loose;
                Mask physical = input.full_mask(singles);
                for (; physical; physical &= physical - 1) {
                    witness_strict.push_back(physical & -physical);
                }
                return true;
            }
            ++loose_prunes;
            return false;
        }

        Mask pivots = required ? required : left;
        int pivot = -1;
        std::vector<int> choices;
        bool can_defer = !required;
        for (; pivots; pivots &= pivots - 1) {
            int label = first(pivots);
            std::vector<int> list;
            if (slots) {
                for (int column : input.incidence[label]) {
                    if ((input.columns[column].labels & left) == input.columns[column].labels) {
                        list.push_back(column);
                    }
                    if (pivot != -1 && list.size() > choices.size()) break;
                }
            }
            if (pivot == -1 || list.size() < choices.size() ||
                (input.reverse_ties && list.size() == choices.size())) {
                pivot = label;
                choices = std::move(list);
            }
            if (choices.empty()) break;
        }
        if (pivot == -1) {
            witness_loose = deferred;
            assert(slots == 0 && std::popcount(deferred) == input.loose_size &&
                   frontier.accepted[deferred]);
            return true;
        }
        if (choices.empty() && !can_defer) ++empty_labels;
        if (root) {
            root_label = pivot;
            root_branches = choices;
            if (can_defer) root_branches.push_back(-1);
        }
        for (int id : choices) {
            auto column = input.columns[id];
            if (search(left ^ column.labels, used_optional | column.local, deferred, slots - 1)) {
                witness_strict.push_back(column.labels);
                return true;
            }
            if (root) ++root_finished;
        }
        if (can_defer) {
            auto found = std::find(input.optional.begin(), input.optional.end(), pivot);
            assert(found != input.optional.end());
            Local bit = Local{1} << (found - input.optional.begin());
            if (search(left ^ label_bit(pivot), used_optional, deferred | bit, slots)) return true;
            if (root) ++root_finished;
        }
        if (failed.size() < cache_limit) failed.insert(state);
        return false;
    }
};

void print_group(std::ostream &o, Mask group) {
    o << '[';
    for (bool comma = false; group; group &= group - 1, comma = true) {
        if (comma) o << ',';
        o << first(group);
    }
    o << ']';
}

int main(int argc, char **argv) {
    if (argc != 5 && (argc != 6 || std::string(argv[5]) != "classify")) {
        std::cerr << "usage: frontier menu cpu_seconds receipt utc_from_date_u [classify]\n";
        return 2;
    }
    const bool classify = argc == 6;
    auto start = std::clock();
    std::ifstream in(argv[1]);
    Input input(in);
    Frontier frontier(input, std::stod(argv[2]));
    Solver solver(input, frontier);
    std::string status = "UNKNOWN";
    double classified_cpu = 0;
    try {
        frontier.enumerate();
        classified_cpu = double(std::clock() - start) / CLOCKS_PER_SEC;
        const Mask all = (Mask{1} << input.n) - 1;
        if (classify) {
            status = "CLASSIFIED";
        } else {
            bool fit = solver.search(all, 0, 0, input.strict_slots, true);
            status = fit ? "SAT" : "UNSAT";
        }
    } catch (const Timeout &) {
        // Root counts are exact only once the complete local-frontier table exists.
    }
    double elapsed = double(std::clock() - start) / CLOCKS_PER_SEC;
    std::ofstream out(argv[3]);
    out << "{\n  \"utc\":\"" << argv[4] << "\",\n  \"status\":\"" << status << "\","
        << "\n  \"cpu_seconds\":" << elapsed << ",\n  \"classification_cpu\":" << classified_cpu
        << ",\n  \"frontier_complete\":" << (frontier.complete ? "true" : "false")
        << ",\n  \"loose_candidates\":" << frontier.candidates
        << ",\n  \"weight_pass\":" << frontier.weight_pass
        << ",\n  \"exceptional_pass\":" << frontier.exceptional_pass
        << ",\n  \"two_bag_masks_tested\":" << frontier.pair_checks
        << ",\n  \"strict_nodes\":" << solver.nodes
        << ",\n  \"cache_hits\":" << solver.cached
        << ",\n  \"cache_size\":" << solver.failed.size()
        << ",\n  \"loose_prunes\":" << solver.loose_prunes
        << ",\n  \"count_prunes\":" << solver.count_prunes
        << ",\n  \"empty_required_labels\":" << solver.empty_labels
        << ",\n  \"root_label\":" << solver.root_label
        << ",\n  \"root_branches_completed\":" << solver.root_finished
        << ",\n  \"root_branches\":[";
    bool comma = false;
    for (int id : solver.root_branches) {
        if (comma) out << ',';
        comma = true;
        print_group(out, id == -1 ? 0 : input.columns[id].labels);
    }
    out << "],\n  \"strict_bags\":[";
    comma = false;
    for (Mask bag : solver.witness_strict) {
        if (comma) out << ',';
        comma = true;
        print_group(out, bag);
    }
    out << "],\n  \"exceptional_bags\":[";
    if (status == "SAT") {
        assert(solver.witness_strict.size() == static_cast<size_t>(input.strict_slots));
        comma = false;
        for (Mask bag : frontier.groups(solver.witness_loose)) {
            if (comma) out << ',';
            comma = true;
            print_group(out, bag);
        }
    }
    out << ']';
    if (classify && frontier.complete) {
        Local interface = 0;
        for (const auto &col : input.columns) {
            if (count(col.labels) > 1) interface |= col.local;
        }
        struct Pattern { uint64_t count = 0; Mask either = 0, every = 0; };
        assert(std::popcount(interface) <= 16);
        std::vector<Pattern> patterns(Local{1} << std::popcount(interface));
        for (Local loose = 0; loose <= input.universe; ++loose) {
            if (!frontier.accepted[loose]) continue;
            Local code = 0;
            Local position = 1;
            for (Local set = interface; set; set &= set - 1, position <<= 1) {
                if (loose & (set & -set)) code |= position;
            }
            auto &pattern = patterns[code];
            Mask labels = input.full_mask(loose);
            pattern.every = pattern.count++ ? pattern.every & labels : labels;
            pattern.either |= labels;
        }
        out << ",\n  \"patterns\":[";
        comma = false;
        for (size_t code = 0; code < patterns.size(); ++code) {
            auto &pattern = patterns[code];
            if (!pattern.count) continue;
            if (comma) out << ',';
            comma = true;
            out << "\n    {\"mask\":" << code << ",\"count\":" << pattern.count << ",\"union\":";
            print_group(out, pattern.either);
            out << ",\"intersection\":";
            print_group(out, pattern.every);
            out << '}';
        }
        out << "\n  ]";
    }
    out << "\n}\n";
    std::cout << status << " cpu=" << elapsed << " subsets=" << frontier.candidates
              << " weights=" << frontier.weight_pass << " splits=" << frontier.exceptional_pass
              << " nodes=" << solver.nodes << " root_finished=" << solver.root_finished
              << '/' << solver.root_branches.size() << '\n';
}
