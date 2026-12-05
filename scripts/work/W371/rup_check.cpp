// Independent text proof replay. No SAT solver code is linked into this checker.
#include <algorithm>
#include <fstream>
#include <iostream>
#include <limits>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

using Clause = std::vector<int>;

void require(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

struct ClauseHash {
    std::size_t operator()(const Clause& row) const {
        std::size_t hash = 0;
        for (int lit : row) {
            hash ^= std::hash<int>{}(lit) + 0x9e3779b9 + (hash << 6) + (hash >> 2);
        }
        return hash;
    }
};

void canonical(Clause& row) {
    std::sort(row.begin(), row.end());
    row.erase(std::unique(row.begin(), row.end()), row.end());
}

class Checker {
public:
    explicit Checker(int variables) : values(variables + 1), watches(2 * variables + 2) {}

    void add(Clause row) {
        if (root_conflict) return;
        const auto boundary = std::stable_partition(row.begin(), row.end(), [this](int lit) {
            return value(lit) != -1;
        });
        const auto available = boundary - row.begin();
        if (available == 0) {
            root_conflict = true;
            return;
        }
        // Satisfied root clauses stay satisfied during proof assumptions.
        if (std::any_of(row.begin(), boundary, [this](int lit) { return value(lit) == 1; })) return;
        if (row.size() > 1) {
            watches[index(row[0])].push_back(clauses.size());
            watches[index(row[1])].push_back(clauses.size());
        }
        if (available == 1) {
            const int forced = row[0];
            const auto before = trail.size();
            if (row.size() > 1) clauses.push_back(std::move(row));
            root_conflict = !assign(forced) || !propagate(before);
        } else {
            clauses.push_back(std::move(row));
        }
    }

    bool rup(const Clause& row) {
        if (root_conflict) return true;
        const auto before = trail.size();
        bool possible = true;
        for (int lit : row) {
            if (!assign(-lit)) {
                possible = false;
                break;
            }
        }
        if (possible) possible = propagate(before);
        while (trail.size() > before) {
            values[std::abs(trail.back())] = 0;
            trail.pop_back();
        }
        return !possible;
    }

private:
    std::vector<signed char> values;
    std::vector<std::vector<std::size_t>> watches;
    std::vector<Clause> clauses;
    Clause trail;
    bool root_conflict = false;

    static std::size_t index(int lit) { return 2 * static_cast<std::size_t>(std::abs(lit)) + (lit < 0); }
    int value(int lit) const { return (lit < 0 ? -1 : 1) * values[std::abs(lit)]; }

    bool assign(int lit) {
        const auto previous = value(lit);
        if (previous != 0) return previous == 1;
        values[std::abs(lit)] = lit < 0 ? -1 : 1;
        trail.push_back(lit);
        return true;
    }

    bool propagate(std::size_t cursor) {
        while (cursor < trail.size()) {
            const int falsified = -trail[cursor++];
            auto& watching = watches[index(falsified)];
            std::size_t i = 0;
            while (i < watching.size()) {
                auto& row = clauses[watching[i]];
                if (row[0] == falsified) std::swap(row[0], row[1]);
                require(row[1] == falsified, "invalid watch");
                if (value(row[0]) == 1) {
                    ++i;
                    continue;
                }
                const auto next = std::find_if(row.begin() + 2, row.end(), [this](int lit) {
                    return value(lit) != -1;
                });
                if (next != row.end()) {
                    std::iter_swap(row.begin() + 1, next);
                    watches[index(row[1])].push_back(watching[i]);
                    watching[i] = watching.back();
                    watching.pop_back();
                } else {
                    if (!assign(row[0])) return false;
                    ++i;
                }
            }
        }
        return true;
    }
};

Clause read_row(std::istream& line, int bound) {
    Clause row;
    int lit;
    while (line >> lit && lit != 0) {
        require(lit >= -bound && lit <= bound, "literal out of range");
        row.push_back(lit);
    }
    require(line && lit == 0, "unterminated clause");
    std::string extra;
    require(!(line >> extra), "extra token after terminator");
    return row;
}

int main(int argc, char** argv) {
    try {
        require(argc == 3, "usage: rup_check FORMULA.cnf PROOF.drat");
        std::ifstream input(argv[1]);
        std::ifstream proof(argv[2]);
        require(input.good() && proof.good(), "missing input");
        std::string text, prefix, format;
        int variables, count;
        require(bool(std::getline(input, text)), "missing DIMACS header");
        std::istringstream header(text);
        require(bool(header >> prefix >> format >> variables >> count) && prefix == "p" &&
                format == "cnf" && variables > 0 && variables < 10000000 && count >= 0, "bad DIMACS header");
        const int marker = variables + 1;
        Checker checker(marker);
        std::unordered_set<Clause, ClauseHash> axioms;
        const auto base = [&checker, &axioms](Clause row) {
            canonical(row);
            checker.add(row);
            axioms.insert(std::move(row));
        };
        Clause registry;
        for (int i = 1; i <= marker; ++i) registry.push_back(i);
        base(registry);
        base({marker});
        int loaded = 0;
        while (std::getline(input, text)) {
            std::istringstream line(text);
            base(read_row(line, variables));
            ++loaded;
        }
        require(loaded == count, "DIMACS clause count mismatch");
        Clause mapping(marker + 1);
        bool initialized = false;
        std::size_t initial = 0, derived = 0, deleted = 0;
        while (std::getline(proof, text)) {
            if (text.empty() || text[0] == 'c') continue;
            const char mode = text[0];
            std::istringstream line(text);
            if (mode == 'i' || mode == 'd') line.get();
            auto row = read_row(line, marker);
            if (!initialized) {
                require(mode == 'i' && row.size() == static_cast<unsigned>(marker), "missing registration");
                for (int i = 0; i < marker; ++i) {
                    const int backend = std::abs(row[i]);
                    require(mapping[backend] == 0, "duplicate registration");
                    mapping[backend] = (row[i] < 0 ? -1 : 1) * (i + 1);
                }
                initialized = true;
            }
            for (int& lit : row) lit = lit < 0 ? -mapping[-lit] : mapping[lit];
            canonical(row);
            if (mode == 'i') {
                require(axioms.count(row) == 1, "foreign base clause");
                ++initial;
            } else if (mode == 'd') {
                // Keeping deletions is sound for reverse unit propagation.
                ++deleted;
            } else {
                if (!checker.rup(row)) {
                    throw std::runtime_error("not RUP at derived clause " + std::to_string(derived + 1));
                }
                ++derived;
                if (row.empty()) {
                    std::cout << "{\"input_lines\":" << initial << ",\"derived_lines\":" << derived
                              << ",\"ignored_deletions\":" << deleted << "}\n";
                    return 0;
                }
                checker.add(std::move(row));
            }
        }
        require(false, "missing checked empty clause");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
