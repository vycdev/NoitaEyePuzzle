// Independent checker for a negative exact-cover decision. Pivot choice is supplied
// by the proof. Every legal sibling at each pivot must have a checked child proof.
#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

constexpr int label_limit = 83;
constexpr int bag_limit = 5;
using Glyphs = std::bitset<label_limit>;
using Packed = std::array<unsigned char, 6>;

void require(bool valid, const char* message) {
    if (!valid) throw std::runtime_error(message);
}

uint64_t code(Packed bag) {
    uint64_t value = 0;
    for (unsigned char part : bag) value = value * 256 + part;
    return value;
}

struct Column {
    Glyphs glyphs;
    Packed bag;
    int charge;
    int secondary = 0;
    bool allowed = true;
};

struct Constraint {
    int64_t slot_price, exception_cap;
    std::array<int64_t, label_limit> weights;
    std::vector<int64_t> column_charge;
};

struct Checker {
    int n = 0, bags = 0, budget = 0;
    int secondary_low = 0, secondary_high = 0;
    int secondary_minimum = 0, secondary_maximum = 0;
    bool exact = false, size_charge = false;
    std::vector<Column> columns;
    std::vector<Constraint> constraints;
    std::ifstream proof;
    std::clock_t deadline;
    uint64_t vertices = 0, scanned = 0;

    Checker(char** argv, std::clock_t begun)
        : budget(std::stoi(argv[4])), proof(argv[6], std::ios::binary),
          deadline(begun + std::stod(argv[5]) * CLOCKS_PER_SEC) {
        std::ifstream model(argv[1]);
        size_t count = 0;
        model >> n >> bags >> count;
        require(model.good() && proof.good() && n > 0 && n <= label_limit &&
                bags > 0 && bags <= n && count <= 12 && budget >= 0 && budget <= bags,
                "invalid model");
        constraints.resize(count);
        for (auto& c : constraints) {
            model >> c.slot_price >> c.exception_cap;
            require(c.exception_cap >= 0 && c.exception_cap <= 10'000'000 &&
                    c.slot_price >= -10'000'000 && c.slot_price <= 10'000'000,
                    "invalid coefficient");
            for (int a = 0; a < n; ++a) {
                model >> c.weights[a];
                require(c.weights[a] >= -10'000'000 && c.weights[a] <= 10'000'000,
                        "invalid weight");
            }
        }
        require(bool(model), "truncated model");

        std::unordered_set<uint64_t> strict;
        std::ifstream narrow(argv[2], std::ios::binary);
        for (Packed bag; narrow.read(reinterpret_cast<char*>(bag.data()), bag.size());)
            require(strict.insert(code(bag)).second, "duplicate strict record");
        require(narrow.eof() && narrow.gcount() == 0, "truncated strict catalogue");

        int restricted = -1, role = -1;
        std::unordered_set<uint64_t> alternative;
        std::string policy;
        if (model >> policy) {
            exact = true;
            if (policy == "role") {
                model >> restricted >> role;
                require(bool(model) && restricted >= 0 && restricted < n &&
                        (role == 0 || role == 1), "invalid role restriction");
            } else {
                model >> secondary_low >> secondary_high;
                require(bool(model) && secondary_low >= 0 && secondary_low <= secondary_high &&
                        secondary_high <= n, "invalid second-charge interval");
                if (policy == "mass") {
                    size_charge = true;
                    require(!constraints.empty() && constraints[0].slot_price == -1 &&
                            constraints[0].exception_cap == 4, "missing clique inequality");
                    for (int a = 0; a < n; ++a)
                        require(constraints[0].weights[a] == 0 || constraints[0].weights[a] == 1,
                                "invalid clique weight");
                } else {
                    require(policy == "demotion", "unknown charge");
                    std::string other;
                    model >> std::quoted(other);
                    std::ifstream file(other, std::ios::binary);
                    require(bool(model) && bool(file), "missing finer strict catalogue");
                    for (Packed bag; file.read(reinterpret_cast<char*>(bag.data()), bag.size());)
                        require(alternative.insert(code(bag)).second, "duplicate finer strict record");
                    require(file.eof() && file.gcount() == 0, "truncated finer strict catalogue");
                }
            }
        } else {
            require(model.eof(), "invalid model terminator");
        }

        std::ifstream wide(argv[3], std::ios::binary);
        std::array<int, bag_limit> previous{};
        bool seen_exception = false;
        for (Packed bag; wide.read(reinterpret_cast<char*>(bag.data()), bag.size());) {
            require(bag[0] > 0 && bag[0] <= bag_limit, "invalid bag size");
            Column col{Glyphs{}, bag, strict.erase(code(bag)) ? 0 : 1};
            std::array<int, bag_limit> key{};
            for (int i = 1; i <= bag_limit; ++i) {
                if (i <= bag[0]) {
                    unsigned a = bag[i];
                    require(a < static_cast<unsigned>(n) && (i == 1 || a > bag[i - 1]),
                            "glyph out of order or out of range");
                    col.glyphs.set(a);
                    key[i - 1] = a + 1;
                } else {
                    require(bag[i] == 255, "invalid padding");
                }
            }
            require(previous < key, "columns out of order");
            previous = key;
            if (col.charge) {
                col.secondary = size_charge ? bag[0] : alternative.count(code(bag));
                secondary_minimum = seen_exception ? std::min(secondary_minimum, col.secondary)
                                                    : col.secondary;
                secondary_maximum = std::max(secondary_maximum, col.secondary);
                seen_exception = true;
            }
            if (restricted >= 0) col.allowed = !col.glyphs.test(restricted) || col.charge == role;
            columns.push_back(col);

            for (auto& c : constraints) {
                int64_t weight = c.slot_price;
                for (int i = 1; i <= bag[0]; ++i) weight += c.weights[bag[i]];
                require(!col.allowed || weight <= col.charge * c.exception_cap,
                        "false column inequality");
                c.column_charge.push_back(weight);
            }
        }
        require(wide.eof() && wide.gcount() == 0 && strict.empty(),
                "invalid broad catalogue or absent strict record");
    }

    bool invalid(int remaining, int k, int exceptions) const {
        return exceptions < 0 || remaining < k || remaining > bag_limit * k;
    }

    bool invalid_secondary(int k, int e, int lower, int upper, int64_t clique) const {
        if (!exact) return false;
        if (e > k || e * secondary_maximum < lower || e * secondary_minimum > upper) return true;
        return size_charge && clique + e > upper;
    }

    bool replay(Glyphs open, int k, int exceptions, int lower, int upper,
                const std::vector<uint32_t>& parent) {
        ++vertices;
        if ((vertices & 255) == 1 && std::clock() >= deadline) return false;
        int decision = proof.get();
        require(decision != EOF, "missing proof node");
        const int remaining = static_cast<int>(open.count());
        std::array<int64_t, 12> balances{};
        for (size_t j = 0; j < constraints.size(); ++j) {
            const auto& c = constraints[j];
            balances[j] = k * c.slot_price;
            for (int a = 0; a < n; ++a) {
                if (open.test(a)) balances[j] += c.weights[a];
            }
        }
        if (decision >= 240) {
            if (decision == 240) {
                require(invalid(remaining, k, exceptions), "false slot cut");
            } else if (decision == 241 + static_cast<int>(constraints.size())) {
                require(invalid_secondary(k, exceptions, lower, upper, balances[0]),
                        "false exact charge cut");
            } else {
                size_t index = decision - 241;
                require(index < constraints.size(), "unknown arithmetic cut");
                require(balances[index] > std::min(k, exceptions) *
                        constraints[index].exception_cap, "false weighted cut");
            }
            return true;
        }
        require(k > 0 && decision < n && open.test(decision), "invalid split or uncovered solution");
        require(!invalid(remaining, k, exceptions), "invalid branch state");

        std::vector<uint32_t> live;
        for (uint32_t id : parent) {
            if ((++scanned & 65535) == 0 && std::clock() >= deadline) return false;
            const auto& col = columns[id];
            if (!col.allowed || (col.glyphs & open) != col.glyphs) continue;
            const int child_allowance = exceptions - col.charge;
            if (invalid(remaining - col.bag[0], k - 1, child_allowance)) continue;
            const int64_t child_clique = size_charge ?
                balances[0] - constraints[0].column_charge[id] : 0;
            if (invalid_secondary(k - 1, child_allowance, lower - col.secondary,
                                  upper - col.secondary, child_clique))
                continue;
            bool passes = true;
            for (size_t j = 0; j < constraints.size(); ++j) {
                const auto& c = constraints[j];
                if (balances[j] > c.column_charge[id] +
                        std::min(k - 1, child_allowance) * c.exception_cap) {
                    passes = false;
                    break;
                }
            }
            if (passes) live.push_back(id);
        }
        for (uint32_t id : live) {
            const auto& col = columns[id];
            if (col.glyphs.test(decision) &&
                !replay(open ^ col.glyphs, k - 1, exceptions - col.charge,
                        lower - col.secondary, upper - col.secondary, live))
                return false;
        }
        return true;
    }

    bool run() {
        std::vector<uint32_t> all(columns.size());
        std::iota(all.begin(), all.end(), 0);
        Glyphs labels;
        for (int a = 0; a < n; ++a) labels.set(a);
        if (!replay(labels, bags, budget, secondary_low, secondary_high, all)) return false;
        require(proof.get() == EOF && proof.eof(), "trailing proof bytes");
        return true;
    }
};

int main(int argc, char** argv) {
    if (argc != 7) {
        std::cerr << "usage: check_proof setup strict.bin broad.bin exceptions CPU-seconds proof\n";
        return 2;
    }
    const auto start = std::clock();
    try {
        Checker checker(argv, start);
        bool done = checker.run();
        std::cout << (done ? "VERIFIED" : "UNKNOWN") << ' ' << checker.vertices << ' '
                  << checker.scanned << ' ' << double(std::clock() - start) / CLOCKS_PER_SEC << '\n';
        return done ? 0 : 3;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
