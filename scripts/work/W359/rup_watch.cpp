// RUP propagation adapted from W251's standalone watched-literal checker.
// The original clauses stay active. Proof deletions retire matching learned clauses.
#include <algorithm>
#include <charconv>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {

struct LiteralHash {
    std::size_t operator()(const std::vector<int>& literals) const {
        std::size_t hash = literals.size();
        for (int literal : literals) {
            hash = hash * 1000003 + static_cast<unsigned int>(literal);
        }
        return hash;
    }
};

struct Clause {
    std::vector<int> literals;
    bool active = true;
};

class Proof {
public:
    explicit Proof(int variables) : values(variables + 1), watching(2 * variables) {}

    void add(std::vector<int> literals, bool learned) {
        const auto id = clauses.size();
        if (learned) {
            lookup[literals].push_back(id);
        }
        clauses.push_back({std::move(literals), true});
        const auto& row = clauses.back().literals;
        if (row.empty()) {
            contradiction = true;
        } else if (row.size() == 1) {
            units.push_back(id);
        } else {
            watching[slot(row[0])].push_back(id);
            watching[slot(row[1])].push_back(id);
        }
    }

    bool discard(const std::vector<int>& literals) {
        auto found = lookup.find(literals);
        if (found == lookup.end()) {
            return false;
        }
        auto& gone = clauses[found->second.back()];
        gone.active = false;
        std::vector<int>().swap(gone.literals);
        found->second.pop_back();
        if (found->second.empty()) {
            lookup.erase(found);
        }
        return true;
    }

    bool rup(const std::vector<int>& proposed) {
        for (int assigned : trail) {
            values[std::abs(assigned)] = 0;
        }
        trail.clear();
        if (contradiction) {
            return true;
        }
        for (auto id : units) {
            if (clauses[id].active && !assign(clauses[id].literals[0])) {
                return true;
            }
        }
        for (int literal : proposed) {
            if (!assign(-literal)) {
                return true;
            }
        }
        for (std::size_t next = 0; next < trail.size(); ++next) {
            const int false_literal = -trail[next];
            auto& current = watching[slot(false_literal)];
            for (std::size_t entry = 0; entry < current.size();) {
                const auto id = current[entry];
                auto& clause = clauses[id];
                if (!clause.active) {
                    current[entry] = current.back();
                    current.pop_back();
                    continue;
                }
                auto& row = clause.literals;
                if (row[0] == false_literal) {
                    std::swap(row[0], row[1]);
                }
                if (row[1] != false_literal) {
                    throw std::runtime_error("inconsistent watched literal");
                }
                if (value(row[0]) > 0) {
                    ++entry;
                    continue;
                }
                const auto replacement = std::find_if(row.begin() + 2, row.end(),
                    [&](int literal) { return value(literal) >= 0; });
                if (replacement != row.end()) {
                    std::swap(row[1], *replacement);
                    watching[slot(row[1])].push_back(id);
                    current[entry] = current.back();
                    current.pop_back();
                } else {
                    if (!assign(row[0])) {
                        return true;
                    }
                    ++entry;
                }
            }
        }
        return false;
    }

private:
    static int slot(int literal) {
        return 2 * (std::abs(literal) - 1) + (literal < 0);
    }

    int value(int literal) const {
        return literal > 0 ? values[literal] : -values[-literal];
    }

    bool assign(int literal) {
        const int before = value(literal);
        if (before != 0) {
            return before > 0;
        }
        values[std::abs(literal)] = literal > 0 ? 1 : -1;
        trail.push_back(literal);
        return true;
    }

    std::vector<int> values, trail;
    std::vector<std::vector<std::size_t>> watching;
    std::vector<Clause> clauses;
    std::vector<std::size_t> units;
    std::unordered_map<std::vector<int>, std::vector<std::size_t>, LiteralHash> lookup;
    bool contradiction = false;
};

void space(std::string_view& text) {
    const auto at = text.find_first_not_of(" \t\r");
    text.remove_prefix(at == std::string_view::npos ? text.size() : at);
}

std::vector<int> literals(std::string_view text, int variables) {
    std::vector<int> result;
    space(text);
    while (!text.empty()) {
        int value = 0;
        const char* first = text.data();
        const char* last = first + text.size();
        const auto parsed = std::from_chars(first, last, value);
        if (parsed.ec != std::errc() || (parsed.ptr != last && *parsed.ptr != ' ' &&
                                       *parsed.ptr != '\t' && *parsed.ptr != '\r') ||
                value < -variables || value > variables) {
            throw std::runtime_error("malformed clause literal");
        }
        text.remove_prefix(static_cast<std::size_t>(parsed.ptr - first));
        space(text);
        if (value == 0 && text.empty()) {
            std::sort(result.begin(), result.end());
            result.erase(std::unique(result.begin(), result.end()), result.end());
            return result;
        }
        if (value == 0) {
            break;
        }
        result.push_back(value);
    }
    throw std::runtime_error("missing terminal zero");
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) {
            throw std::runtime_error("usage: rup_watch model.cnf proof.rup");
        }
        std::ifstream base(argv[1]);
        std::ifstream proof(argv[2]);
        std::string token, kind, line;
        int variables, count;
        if (!proof || !(base >> token >> kind >> variables >> count) ||
                token != "p" || kind != "cnf" || variables < 1 || count < 0) {
            throw std::runtime_error("invalid proof path or DIMACS header");
        }
        Proof checker(variables);
        std::getline(base, line);
        for (int i = 0; i < count; ++i) {
            if (!std::getline(base, line)) {
                throw std::runtime_error("truncated DIMACS file");
            }
            checker.add(literals(line, variables), false);
        }
        if (std::getline(base, line)) {
            throw std::runtime_error("trailing DIMACS clauses");
        }
        std::size_t additions = 0, deletions = 0, retired = 0;
        while (std::getline(proof, line)) {
            std::string_view text(line);
            space(text);
            if (text.empty()) {
                continue;
            }
            if (text.front() == 'd') {
                text.remove_prefix(1);
                ++deletions;
                retired += checker.discard(literals(text, variables));
                continue;
            }
            auto row = literals(text, variables);
            if (!checker.rup(row)) {
                throw std::runtime_error("RUP failure at addition " + std::to_string(additions + 1));
            }
            ++additions;
            if (row.empty()) {
                std::cout << "{\"additions\":" << additions << ",\"deletions\":" << deletions
                          << ",\"learned_deletions\":" << retired << "}\n";
                return 0;
            }
            checker.add(std::move(row), true);
        }
        throw std::runtime_error("proof lacks the closing empty clause");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
