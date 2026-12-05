// Backward RUP with explicit reason tracking. A separate forward checker
// consumes the selected learned clauses in their original order.
#include <algorithm>
#include <charconv>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <vector>

using ClauseId = int;
constexpr ClauseId no_reason = -1;

struct Clause {
    std::vector<int> literals;
    std::vector<int> original;
    bool active = true;
    bool needed = false;
    int seen = 0;
};

class Derivation {
public:
    explicit Derivation(int variables)
        : value_(variables + 1), reason_(variables + 1, no_reason), watches_(2 * variables) {}

    ClauseId add(std::vector<int> literals, bool learned) {
        const auto id = static_cast<ClauseId>(clauses_.size());
        auto original = learned ? literals : std::vector<int>{};
        clauses_.push_back({std::move(literals), std::move(original)});
        const auto& row = clauses_.back().literals;
        if (row.size() < 2) {
            units_.push_back(id);
        } else {
            watches_[slot(row[0])].push_back(id);
            watches_[slot(row[1])].push_back(id);
        }
        return id;
    }

    void mark_empty(ClauseId goal) {
        if (goal < 0 || !clauses_[goal].literals.empty()) {
            throw std::runtime_error("missing closing empty clause");
        }
        clauses_[goal].needed = true;
    }

    int reduce(ClauseId base, std::ostream& out) {
        const auto size = static_cast<ClauseId>(clauses_.size());
        int count = 0;
        for (auto id = size; id-- > base;) {
            clauses_[id].active = false;
            if (clauses_[id].needed) {
                if (!rup(clauses_[id].original)) {
                    throw std::runtime_error("RUP failure at original addition " + std::to_string(id - base + 1));
                }
                ++count;
            }
        }
        for (auto id = base; id < size; ++id) {
            if (clauses_[id].needed) {
                for (int lit : clauses_[id].original) {
                    out << lit << ' ';
                }
                out << "0\n";
            }
        }
        return count;
    }

private:
    static int slot(int lit) { return 2 * (std::abs(lit) - 1) + (lit < 0); }

    int value(int lit) const {
        return value_[std::abs(lit)] * (lit > 0 ? 1 : -1);
    }

    bool assign(int lit, ClauseId cause) {
        const auto var = std::abs(lit);
        if (value_[var]) {
            return value(lit) > 0;
        }
        value_[var] = lit > 0 ? 1 : -1;
        reason_[var] = cause;
        trail_.push_back(lit);
        return true;
    }

    void include_reasons(ClauseId conflict) {
        ++generation_;
        agenda_.clear();
        agenda_.push_back(conflict);
        while (!agenda_.empty()) {
            const auto id = agenda_.back();
            agenda_.pop_back();
            auto& clause = clauses_[id];
            if (clause.seen == generation_) {
                continue;
            }
            if (!clause.active) {
                throw std::runtime_error("found a dependency on an unavailable clause");
            }
            clause.seen = generation_;
            clause.needed = true;
            for (int lit : clause.literals) {
                if (value(lit) < 0) {
                    const auto reason = reason_[std::abs(lit)];
                    if (reason != no_reason) {
                        agenda_.push_back(reason);
                    }
                }
            }
        }
    }

    bool rup(const std::vector<int>& proposed) {
        for (int lit : trail_) {
            value_[std::abs(lit)] = 0;
            reason_[std::abs(lit)] = no_reason;
        }
        trail_.clear();

        for (int lit : proposed) {
            if (!assign(-lit, no_reason)) {
                return true;  // A tautology is RUP from its conflicting assumptions.
            }
        }
        for (const auto id : units_) {
            const auto& clause = clauses_[id];
            if (clause.active && (clause.literals.empty() || !assign(clause.literals[0], id))) {
                include_reasons(id);
                return true;
            }
        }
        for (std::size_t next = 0; next < trail_.size(); ++next) {
            const int falsified = -trail_[next];
            auto& watch = watches_[slot(falsified)];
            for (std::size_t index = 0; index < watch.size();) {
                const auto id = watch[index];
                auto& clause = clauses_[id];
                if (!clause.active) {
                    watch[index] = watch.back();
                    watch.pop_back();
                    continue;
                }
                auto& literals = clause.literals;
                if (literals[0] == falsified) {
                    std::swap(literals[0], literals[1]);
                }
                if (literals[1] != falsified) {
                    throw std::runtime_error("a watched literal lost its clause");
                }
                if (value(literals[0]) > 0) {
                    ++index;
                    continue;
                }
                const auto alternate = std::find_if(literals.begin() + 2, literals.end(),
                                                     [&](int lit) { return value(lit) >= 0; });
                if (alternate != literals.end()) {
                    std::swap(literals[1], *alternate);
                    watches_[slot(literals[1])].push_back(id);
                    watch[index] = watch.back();
                    watch.pop_back();
                } else {
                    if (!assign(literals[0], id)) {
                        include_reasons(id);
                        return true;
                    }
                    ++index;
                }
            }
        }
        return false;
    }

    std::vector<Clause> clauses_;
    std::vector<int> value_, trail_;
    std::vector<ClauseId> reason_, units_, agenda_;
    std::vector<std::vector<ClauseId>> watches_;
    int generation_ = 0;
};

static std::vector<int> parse(std::string_view line, int variables) {
    std::vector<int> row;
    while (true) {
        const auto start = line.find_first_not_of(" \t\r");
        if (start == std::string_view::npos) {
            throw std::runtime_error("missing terminal zero");
        }
        line.remove_prefix(start);
        int literal = 0;
        const auto end = line.data() + line.size();
        const auto result = std::from_chars(line.data(), end, literal);
        if (result.ec != std::errc{} || literal < -variables || literal > variables) {
            throw std::runtime_error("invalid clause literal");
        }
        line.remove_prefix(static_cast<std::size_t>(result.ptr - line.data()));
        if (literal == 0) {
            if (line.find_first_not_of(" \t\r") != std::string_view::npos) {
                throw std::runtime_error("data after terminal zero");
            }
            std::sort(row.begin(), row.end());
            row.erase(std::unique(row.begin(), row.end()), row.end());
            return row;
        }
        if (!line.empty() && line[0] != ' ' && line[0] != '\t' && line[0] != '\r') {
            throw std::runtime_error("missing separating whitespace");
        }
        row.push_back(literal);
    }
}

int main(int argc, char** argv) {
    try {
        if (argc != 4) {
            throw std::runtime_error("usage: rup_trim formula.cnf proof.rup trimmed.rup");
        }
        std::ifstream base(argv[1]), proof(argv[2]);
        std::ofstream output(argv[3]);
        std::string first, second, line;
        int variables, count;
        if (!proof || !output || !(base >> first >> second >> variables >> count) ||
            first != "p" || second != "cnf" || variables < 1 || count < 0) {
            throw std::runtime_error("invalid input path or DIMACS header");
        }
        Derivation graph(variables);
        std::getline(base, line);
        for (int i = 0; i < count; ++i) {
            if (!std::getline(base, line)) {
                throw std::runtime_error("truncated DIMACS file");
            }
            graph.add(parse(line, variables), false);
        }
        if (std::getline(base, line)) {
            throw std::runtime_error("trailing DIMACS data");
        }
        int additions = 0;
        int deletions = 0;
        ClauseId empty = no_reason;
        while (std::getline(proof, line)) {
            const auto start = line.find_first_not_of(" \t\r");
            if (start == std::string::npos) {
                continue;
            }
            if (line[start] == 'd') {
                ++deletions;
                continue;
            }
            auto row = parse(line, variables);
            const bool last = row.empty();
            const auto id = graph.add(std::move(row), true);
            ++additions;
            if (last) {
                empty = id;
                break;
            }
        }
        graph.mark_empty(empty);
        const auto kept = graph.reduce(count, output);
        if (!output) {
            throw std::runtime_error("failed to write selected clauses");
        }
        std::cout << "{\"original_additions\":" << additions << ",\"kept_additions\":" << kept
                  << ",\"ignored_deletions\":" << deletions << "}\n";
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
