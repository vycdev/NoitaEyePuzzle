// Minimum-degree exact cover over a phase-legal, lexicographically ordered catalogue.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <iomanip>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

constexpr int labels_max = 83;
constexpr int cuts_max = 12;
constexpr int bag_cap = 5;
constexpr uint64_t proof_limit = 128ULL << 20;

using Bag = std::array<uint8_t, bag_cap + 1>;
using Values = std::array<int64_t, cuts_max>;

struct Mask {
    uint64_t low = 0, high = 0;

    void insert(unsigned label) {
        if (label < 64) low |= uint64_t{1} << label;
        else high |= uint64_t{1} << (label - 64);
    }

    bool has(unsigned label) const {
        return label < 64 ? (low >> label) & 1 : (high >> (label - 64)) & 1;
    }

    bool disjoint(Mask other) const {
        return ((low & other.low) | (high & other.high)) == 0;
    }

    Mask difference(Mask other) const {
        return {low & ~other.low, high & ~other.high};
    }
};

struct Row {
    Mask mask;
    Bag bag;
    uint8_t cost;
    uint8_t detail = 0;
    bool enabled = true;
};

struct Inequality {
    int64_t price, scale;
    std::array<int64_t, labels_max> weights{};
};

struct Problem {
    int n, slots, limit, cut_count;
    int detail_low = 0, detail_high = 0;
    int minimum_charge = 0, maximum_charge = 0;
    int conditional_label = -1, required_role = -1;
    bool exact_exceptions = false, glyph_mass = false;
    Mask full;
    std::array<Inequality, cuts_max> cuts;
    Values totals{};
    std::vector<Row> rows;
    std::vector<std::vector<int32_t>> row_weights;

    static uint64_t record_key(const Bag& bag) {
        uint64_t key = 0;
        for (auto value : bag) key = (key << 8) | value;
        return key;
    }

    Problem(const char* setup, const char* strict_path, const char* catalogue_path, int limit)
        : limit(limit) {
        std::ifstream input(setup);
        input >> n >> slots >> cut_count;
        assert(input && n > 0 && n <= labels_max && slots > 0 && slots <= n);
        assert(cut_count >= 0 && cut_count <= cuts_max && limit >= 0 && limit <= slots);
        for (int a = 0; a < n; ++a) full.insert(a);
        row_weights.resize(cut_count);
        for (int j = 0; j < cut_count; ++j) {
            auto& cut = cuts[j];
            input >> cut.price >> cut.scale;
            assert(cut.scale >= 0 && cut.scale <= 10'000'000);
            assert(cut.price >= -10'000'000 && cut.price <= 10'000'000);
            for (int a = 0; a < n; ++a) {
                input >> cut.weights[a];
                assert(cut.weights[a] >= -10'000'000 && cut.weights[a] <= 10'000'000);
                totals[j] += cut.weights[a];
            }
        }
        assert(input);
        std::unordered_set<uint64_t> finer_strict;
        std::string option;
        if (input >> option) {
            exact_exceptions = true;
            if (option == "role") {
                input >> conditional_label >> required_role;
                assert(input && conditional_label >= 0 && conditional_label < n &&
                       (required_role == 0 || required_role == 1));
            } else {
                input >> detail_low >> detail_high;
                assert(input && detail_low >= 0 && detail_low <= detail_high && detail_high <= n);
                if (option == "mass") {
                    glyph_mass = true;
                    assert(cut_count > 0 && cuts[0].price == -1 && cuts[0].scale == 4);
                    for (int a = 0; a < n; ++a)
                        assert(cuts[0].weights[a] == 0 || cuts[0].weights[a] == 1);
                } else {
                    assert(option == "demotion");
                    std::string path;
                    input >> std::quoted(path);
                    std::ifstream finer(path, std::ios::binary);
                    assert(input && finer);
                    for (Bag bag; finer.read(reinterpret_cast<char*>(bag.data()), 6);)
                        assert(finer_strict.insert(record_key(bag)).second);
                    assert(finer.eof() && finer.gcount() == 0);
                }
            }
        } else {
            assert(input.eof());
        }

        const auto key = [](const Bag& bag) {
            // Place an end marker smaller than any glyph, for tuple-preorder.
            std::array<int, bag_cap> k{};
            for (int i = 0; i < bag[0]; ++i) k[i] = bag[i + 1] + 1;
            return k;
        };
        std::ifstream strict(strict_path, std::ios::binary);
        std::ifstream catalogue(catalogue_path, std::ios::binary);
        assert(strict && catalogue);
        Bag strict_bag{};
        bool have_strict = bool(strict.read(reinterpret_cast<char*>(strict_bag.data()), 6));
        std::array<int, bag_cap> last{};
        int cheapest_exception = bag_cap;
        for (Bag bag; catalogue.read(reinterpret_cast<char*>(bag.data()), 6);) {
            assert(bag[0] >= 1 && bag[0] <= bag_cap);
            auto order = key(bag);
            assert(last < order);
            last = order;
            Row row{Mask{}, bag, 1};
            if (have_strict && bag == strict_bag) {
                row.cost = 0;
                have_strict = bool(strict.read(reinterpret_cast<char*>(strict_bag.data()), 6));
            }
            for (int i = 1; i <= bag[0]; ++i) {
                assert(bag[i] < n && (i == 1 || bag[i - 1] < bag[i]));
                row.mask.insert(bag[i]);
            }
            for (int i = bag[0] + 1; i <= bag_cap; ++i) assert(bag[i] == 255);
            if (conditional_label >= 0 && row.mask.has(conditional_label))
                row.enabled = row.cost == required_role;
            if (row.cost) {
                row.detail = glyph_mass ? bag[0] : finer_strict.count(record_key(bag));
                cheapest_exception = std::min<int>(cheapest_exception, row.detail);
                maximum_charge = std::max<int>(maximum_charge, row.detail);
            }
            for (int j = 0; j < cut_count; ++j) {
                const auto& cut = cuts[j];
                int32_t weight = 0;
                for (int i = 1; i <= bag[0]; ++i) weight += cut.weights[bag[i]];
                assert(!row.enabled || weight + cut.price <= cut.scale * row.cost);
                row_weights[j].push_back(weight);
            }
            rows.push_back(row);
        }
        assert(catalogue.eof() && catalogue.gcount() == 0);
        assert(!have_strict && strict.eof() && strict.gcount() == 0);
        if (maximum_charge) minimum_charge = cheapest_exception;
    }
};

struct State {
    Mask open;
    int count, slots, exceptions;
    int detail_low, detail_high;
    Values weights;
};

struct Limit {
    const char* reason;
};

struct Search {
    const Problem& problem;
    std::clock_t stop;
    std::ofstream proof;
    uint64_t nodes = 0, scans = 0, bytes = 0;
    std::array<uint64_t, cuts_max + 2> rejected{};
    uint64_t empty_degree = 0;
    std::vector<uint32_t> path;

    Search(const Problem& problem, const char* proof_path, double seconds, std::clock_t start)
        : problem(problem), stop(start + seconds * CLOCKS_PER_SEC),
          proof(proof_path, std::ios::binary) {
        assert(proof);
    }

    void mark(int byte) {
        if (bytes >= proof_limit) throw Limit{"proof-size"};
        proof.put(static_cast<char>(byte));
        if (!proof) throw Limit{"proof-I/O"};
        ++bytes;
    }

    void tick() const {
        if (std::clock() >= stop) throw Limit{"cpu"};
    }

    int general_cut(int k, int count, int e, int low, int high, int64_t clique) const {
        if (e < 0 || count < k || count > bag_cap * k) return 0;
        if (problem.exact_exceptions &&
            (e > k || high < e * problem.minimum_charge || low > e * problem.maximum_charge ||
             (problem.glyph_mass && high < clique - (k - e))))
            return problem.cut_count + 1;
        return -1;
    }

    int cut(const State& state) const {
        const int e = std::min(state.slots, state.exceptions);
        const int why = general_cut(state.slots, state.count, state.exceptions,
                                    state.detail_low, state.detail_high, state.weights[0]);
        if (why >= 0) return why;
        for (int j = 0; j < problem.cut_count; ++j) {
            const auto& c = problem.cuts[j];
            if (state.weights[j] + state.slots * c.price > e * c.scale) return j + 1;
        }
        return -1;
    }

    int prospective_cut(const State& state, uint32_t id, const Row& row) const {
        const int k = state.slots - 1;
        const int count = state.count - row.bag[0];
        const int e = std::min(k, state.exceptions - row.cost);
        const int64_t clique = problem.glyph_mass ?
            state.weights[0] - problem.row_weights[0][id] : 0;
        const int why = general_cut(k, count, state.exceptions - row.cost,
                                    state.detail_low - row.detail, state.detail_high - row.detail,
                                    clique);
        if (why >= 0) return why;
        for (int j = 0; j < problem.cut_count; ++j) {
            const auto& c = problem.cuts[j];
            if (state.weights[j] - problem.row_weights[j][id] + k * c.price > e * c.scale)
                return j + 1;
        }
        return -1;
    }

    State after(const State& state, uint32_t id) const {
        const auto& row = problem.rows[id];
        State child = {state.open.difference(row.mask), state.count - row.bag[0],
                       state.slots - 1, state.exceptions - row.cost,
                       state.detail_low - row.detail, state.detail_high - row.detail, state.weights};
        for (int j = 0; j < problem.cut_count; ++j)
            child.weights[j] -= problem.row_weights[j][id];
        return child;
    }

    bool visit(const State& state, const std::vector<uint32_t>& candidates) {
        ++nodes;
        if ((nodes & 255) == 1) tick();
        const int reason = cut(state);
        if (reason >= 0) {
            ++rejected[reason];
            mark(240 + reason);
            return false;
        }
        if (state.slots == 0) return true;

        std::array<uint32_t, labels_max> degrees{};
        std::vector<uint32_t> options;
        options.reserve(candidates.size() / 2);
        // Keep catalogue order when compacting the child domain.
        unsigned steps = 0;
        for (uint32_t id : candidates) {
            if ((++steps & 65535) == 0) tick();
            const auto& row = problem.rows[id];
            if (!row.enabled || !row.mask.disjoint(problem.full.difference(state.open))) continue;
            const int why = prospective_cut(state, id, row);
            if (why >= 0) {
                ++rejected[why];
                continue;
            }
            options.push_back(id);
            for (int i = 1; i <= row.bag[0]; ++i) ++degrees[row.bag[i]];
        }
        scans += steps;
        int pivot = -1;
        uint32_t least = std::numeric_limits<uint32_t>::max();
        for (int a = 0; a < problem.n; ++a) {
            if (state.open.has(a) && degrees[a] < least) {
                least = degrees[a];
                pivot = a;
            }
        }
        assert(pivot >= 0);
        mark(pivot);
        if (!least) ++empty_degree;
        else {
            for (uint32_t id : options) {
                if (!problem.rows[id].mask.has(pivot)) continue;
                path.push_back(id);
                if (visit(after(state, id), options)) return true;
                path.pop_back();
            }
        }
        return false;
    }

    void report(const char* status, std::clock_t start) const {
        std::cout << status << ' ' << nodes << ' ' << scans << ' ' << bytes << ' ' << empty_degree
                  << ' ' << double(std::clock() - start) / CLOCKS_PER_SEC << '\n';
        for (int j = 0; j <= problem.cut_count + int(problem.exact_exceptions); ++j)
            std::cout << rejected[j] << ' ';
        std::cout << '\n';
        if (!path.empty()) {
            for (uint32_t id : path) std::cout << id << ' ';
            std::cout << '\n';
        }
    }
};

int main(int argc, char** argv) {
    if (argc != 7) {
        std::cerr << "usage: search setup strict.bin broad.bin exceptions CPU-seconds proof\n";
        return 2;
    }
    const auto start = std::clock();
    const Problem problem(argv[1], argv[2], argv[3], std::stoi(argv[4]));
    Search search(problem, argv[6], std::stod(argv[5]), start);
    std::vector<uint32_t> candidates;
    for (uint32_t id = 0; id < problem.rows.size(); ++id) candidates.push_back(id);
    const State root{problem.full, problem.n, problem.slots, problem.limit,
                     problem.detail_low, problem.detail_high, problem.totals};
    try {
        const bool found = search.visit(root, candidates);
        search.proof.close();
        assert(search.proof);
        search.report(found ? "YES" : "NO", start);
    } catch (const Limit& cap) {
        search.path.clear();
        search.report("UNKNOWN", start);
        std::cerr << cap.reason << '\n';
    }
}
