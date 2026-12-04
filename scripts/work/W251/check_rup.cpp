// Standalone reverse unit propagation checker for DIMACS plus an additions-only proof.
// The final clause's implication reasons also identify a sound premise/proof slice.
#include <algorithm>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <utility>
#include <vector>

namespace {

constexpr int no_clause = -1;

struct Clause {
    std::vector<int> literals;
    std::vector<int> dependencies;
};

class Checker {
public:
    explicit Checker(int variables)
        : values(variables + 1), reasons(variables + 1, no_clause), watches(2 * variables) {}

    int add(std::vector<int> literals, std::vector<int> dependencies = {}) {
        std::unordered_set<int> unique;
        for (int literal : literals) {
            if (literal == 0 || literal <= -static_cast<int>(values.size()) ||
                literal >= static_cast<int>(values.size()) || !unique.insert(literal).second) {
                throw std::runtime_error("invalid clause or repeated literal");
            }
        }
        const int id = static_cast<int>(clauses.size());
        clauses.push_back({std::move(literals), std::move(dependencies)});
        const auto& row = clauses.back().literals;
        if (row.empty()) {
            empty = id;
        } else if (row.size() == 1) {
            units.push_back(id);
        } else {
            watches[slot(row[0])].push_back(id);
            watches[slot(row[1])].push_back(id);
        }
        return id;
    }

    std::vector<int> reverse_unit_propagation(const std::vector<int>& proposed) {
        for (int literal : trail) {
            values[std::abs(literal)] = 0;
            reasons[std::abs(literal)] = no_clause;
        }
        trail.clear();
        if (empty != no_clause) {
            return {empty};
        }
        for (int id : units) {
            const int literal = clauses[id].literals[0];
            if (!assign(literal, id)) {
                return antecedents(id);
            }
        }
        for (int literal : proposed) {
            if (literal == 0 || literal <= -static_cast<int>(values.size()) ||
                literal >= static_cast<int>(values.size())) {
                throw std::runtime_error("proof literal is outside the DIMACS frame");
            }
            if (!assign(-literal, no_clause)) {
                return antecedents(reasons[std::abs(literal)]);
            }
        }
        for (std::size_t next = 0; next < trail.size(); ++next) {
            const int false_literal = -trail[next];
            auto& watching = watches[slot(false_literal)];
            for (std::size_t i = 0; i < watching.size();) {
                const int id = watching[i];
                auto& row = clauses[id].literals;
                if (row[0] == false_literal) {
                    std::swap(row[0], row[1]);
                }
                if (row[1] != false_literal) {
                    throw std::runtime_error("inconsistent watched literal");
                }
                const int other = row[0];
                if (value(other) > 0) {
                    ++i;
                    continue;
                }
                auto replacement = std::find_if(row.begin() + 2, row.end(),
                                                [&](int lit) { return value(lit) >= 0; });
                if (replacement != row.end()) {
                    std::swap(row[1], *replacement);
                    watches[slot(row[1])].push_back(id);
                    watching[i] = watching.back();
                    watching.pop_back();
                } else {
                    if (!assign(other, id)) {
                        return antecedents(id);
                    }
                    ++i;
                }
            }
        }
        throw std::runtime_error("proof addition failed reverse unit propagation");
    }

    std::pair<std::vector<int>, std::vector<int>> slice(int first_proof, int closing) const {
        std::vector<bool> used(clauses.size());
        std::vector<int> work{closing};
        while (!work.empty()) {
            const int id = work.back();
            work.pop_back();
            if (!used[id]) {
                used[id] = true;
                const auto& parents = clauses[id].dependencies;
                work.insert(work.end(), parents.begin(), parents.end());
            }
        }
        std::vector<int> base;
        std::vector<int> learned;
        for (int id = 0; id < static_cast<int>(used.size()); ++id) {
            if (used[id]) {
                (id < first_proof ? base : learned).push_back(id < first_proof ? id : id - first_proof);
            }
        }
        return {base, learned};
    }

private:
    static int slot(int literal) {
        return 2 * (std::abs(literal) - 1) + (literal < 0);
    }

    int value(int literal) const {
        return literal > 0 ? values[literal] : -values[-literal];
    }

    bool assign(int literal, int clause) {
        const int prior = value(literal);
        if (prior != 0) {
            return prior > 0;
        }
        const int var = std::abs(literal);
        values[var] = literal > 0 ? 1 : -1;
        reasons[var] = clause;
        trail.push_back(literal);
        return true;
    }

    std::vector<int> antecedents(int conflict) const {
        if (conflict == no_clause) {
            return {};
        }
        std::unordered_set<int> seen{conflict};
        std::vector<int> result{conflict};
        for (std::size_t next = 0; next < result.size(); ++next) {
            for (int literal : clauses[result[next]].literals) {
                const int reason = reasons[std::abs(literal)];
                if (reason != no_clause && seen.insert(reason).second) {
                    result.push_back(reason);
                }
            }
        }
        return result;
    }

    std::vector<int> values;
    std::vector<int> reasons;
    std::vector<int> trail;
    std::vector<std::vector<int>> watches;
    std::vector<Clause> clauses;
    std::vector<int> units;
    int empty = no_clause;
};

std::vector<int> read_row(const std::string& line) {
    std::istringstream input(line);
    std::vector<int> literals;
    int literal = 0;
    while (input >> literal) {
        if (literal == 0) {
            std::string trailing;
            if (input >> trailing) {
                break;
            }
            return literals;
        }
        literals.push_back(literal);
    }
    throw std::runtime_error("clause lacks exactly one terminal zero");
}

void print_list(const std::vector<int>& indices) {
    std::cout << '[';
    for (std::size_t i = 0; i < indices.size(); ++i) {
        if (i != 0) {
            std::cout << ',';
        }
        std::cout << indices[i];
    }
    std::cout << ']';
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) {
            throw std::runtime_error("usage: check_rup model.cnf additions.rup");
        }
        std::ifstream base(argv[1]);
        std::ifstream proof(argv[2]);
        if (!base || !proof) {
            throw std::runtime_error("failed to open CNF or proof");
        }
        std::string p, cnf, line;
        int variables, count;
        if (!(base >> p >> cnf >> variables >> count) || p != "p" || cnf != "cnf" ||
            variables < 1 || count < 0) {
            throw std::runtime_error("invalid DIMACS header");
        }
        std::getline(base, line);
        Checker checker(variables);
        for (int i = 0; i < count; ++i) {
            if (!std::getline(base, line)) {
                throw std::runtime_error("too few DIMACS clauses");
            }
            checker.add(read_row(line));
        }
        if (std::getline(base, line)) {
            throw std::runtime_error("too many DIMACS clauses");
        }
        int additions = 0;
        int closing = no_clause;
        while (std::getline(proof, line)) {
            if (closing != no_clause) {
                throw std::runtime_error("additional rows after the empty clause");
            }
            auto clause = read_row(line);
            auto parents = checker.reverse_unit_propagation(clause);
            const bool final = clause.empty();
            const int id = checker.add(std::move(clause), std::move(parents));
            if (final) {
                closing = id;
            }
            ++additions;
        }
        if (closing == no_clause) {
            throw std::runtime_error("proof lacks the closing empty clause");
        }
        const auto [used_base, used_proof] = checker.slice(count, closing);
        std::cout << "{\"additions\":" << additions << ",\"premise_indices\":";
        print_list(used_base);
        std::cout << ",\"proof_indices\":";
        print_list(used_proof);
        std::cout << "}\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
