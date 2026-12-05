// Verify a RUP trace using persistent root propagation and optional learned deletions.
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

using Clause = std::vector<int>;

struct ClauseHash {
    std::size_t operator()(const Clause& clause) const {
        std::size_t value = clause.size();
        for (int literal : clause) {
            value = value * 1000003 + static_cast<unsigned int>(literal);
        }
        return value;
    }
};

struct Entry {
    Clause literals;
    bool active = true;
};

class Propagation {
public:
    explicit Propagation(int variables) : values(variables + 1), watching(2 * variables) {}

    std::size_t add(const Clause& original) {
        const auto id = entries.size();
        if (contradiction) {
            return no_entry;
        }
        Clause clause;
        for (int literal : original) {
            if (value(literal) > 0) {
                return no_entry;
            }
            if (value(literal) == 0) {
                clause.push_back(literal);
            }
        }
        if (clause.empty()) {
            contradiction = true;
        } else if (clause.size() == 1) {
            const auto prior = trail.size();
            contradiction = !assign(clause.front()) || !propagate(prior);
        } else {
            watching[slot(clause[0])].push_back(id);
            watching[slot(clause[1])].push_back(id);
            entries.push_back({std::move(clause), true});
            return id;
        }
        return no_entry;
    }

    bool erase(std::size_t id) {
        if (id == no_entry || !entries[id].active) {
            return false;
        }
        entries[id].active = false;
        Clause().swap(entries[id].literals);
        return true;
    }

    bool proves(const Clause& candidate) {
        if (contradiction) {
            return true;
        }
        const auto at_root = trail.size();
        bool consistent = true;
        for (int literal : candidate) {
            if (!assign(-literal)) {
                consistent = false;
                break;
            }
        }
        if (consistent) {
            consistent = propagate(at_root);
        }
        for (std::size_t i = at_root; i < trail.size(); ++i) {
            values[std::abs(trail[i])] = 0;
        }
        trail.resize(at_root);
        return !consistent;
    }

    static constexpr std::size_t no_entry = static_cast<std::size_t>(-1);

private:
    static std::size_t slot(int literal) {
        return 2 * (std::abs(literal) - 1) + (literal < 0);
    }

    int value(int literal) const {
        return literal > 0 ? values[literal] : -values[-literal];
    }

    bool assign(int literal) {
        const int before = value(literal);
        if (before) {
            return before > 0;
        }
        values[std::abs(literal)] = literal > 0 ? 1 : -1;
        trail.push_back(literal);
        return true;
    }

    bool propagate(std::size_t cursor) {
        while (cursor < trail.size()) {
            const int invalid = -trail[cursor++];
            auto& current = watching[slot(invalid)];
            for (std::size_t i = 0; i < current.size();) {
                const auto id = current[i];
                auto& entry = entries[id];
                if (!entry.active) {
                    current[i] = current.back();
                    current.pop_back();
                    continue;
                }
                auto& row = entry.literals;
                if (row[0] == invalid) {
                    std::swap(row[0], row[1]);
                }
                if (row[1] != invalid) {
                    throw std::runtime_error("inconsistent watched literal");
                }
                if (value(row[0]) > 0) {
                    ++i;
                    continue;
                }
                auto substitute = std::find_if(row.begin() + 2, row.end(),
                    [&](int literal) { return value(literal) >= 0; });
                if (substitute != row.end()) {
                    std::swap(row[1], *substitute);
                    watching[slot(row[1])].push_back(id);
                    current[i] = current.back();
                    current.pop_back();
                    continue;
                }
                if (!assign(row[0])) {
                    return false;
                }
                ++i;
            }
        }
        return true;
    }

    std::vector<int> values, trail;
    std::vector<Entry> entries;
    std::vector<std::vector<std::size_t>> watching;
    bool contradiction = false;
};

void trim(std::string_view& text) {
    auto begin = text.find_first_not_of(" \t\r");
    text.remove_prefix(begin == std::string_view::npos ? text.size() : begin);
}

Clause parse(std::string_view line, int variables) {
    Clause row;
    trim(line);
    while (!line.empty()) {
        int literal = 0;
        const auto read = std::from_chars(line.data(), line.data() + line.size(), literal);
        if (read.ec != std::errc{} || literal < -variables || literal > variables) {
            throw std::runtime_error("invalid clause literal");
        }
        line.remove_prefix(read.ptr - line.data());
        if (!line.empty() && line.front() != ' ' && line.front() != '\t' && line.front() != '\r') {
            throw std::runtime_error("missing clause separator");
        }
        trim(line);
        if (literal == 0 && line.empty()) {
            std::sort(row.begin(), row.end());
            row.erase(std::unique(row.begin(), row.end()), row.end());
            return row;
        }
        if (literal == 0) {
            break;
        }
        row.push_back(literal);
    }
    throw std::runtime_error("missing end-of-clause zero");
}

}  // namespace

int main(int argc, char** argv) {
    try {
        if (argc != 3) {
            throw std::runtime_error("usage: root_rup input.cnf proof.rup");
        }
        std::ifstream formula(argv[1]);
        std::ifstream proof(argv[2]);
        std::string header, format, line;
        int variables, count;
        if (!(formula >> header >> format >> variables >> count) || !proof ||
            header != "p" || format != "cnf" || variables < 1 || count < 0) {
            throw std::runtime_error("invalid formula or proof");
        }
        Propagation checker(variables);
        std::getline(formula, line);
        for (int i = 0; i < count; ++i) {
            if (!std::getline(formula, line)) {
                throw std::runtime_error("truncated formula");
            }
            checker.add(parse(line, variables));
        }
        if (std::getline(formula, line)) {
            throw std::runtime_error("unlisted formula clause");
        }
        std::unordered_map<Clause, std::vector<std::size_t>, ClauseHash> learned;
        std::vector<Clause> retired;
        std::size_t checked = 0, deletions = 0, restored = 0, switched = 0;
        while (std::getline(proof, line)) {
            std::string_view text(line);
            trim(text);
            if (text.empty()) {
                continue;
            }
            if (text.front() == 'd') {
                text.remove_prefix(1);
                ++deletions;
                auto row = parse(text, variables);
                if (switched == 0) {
                    auto found = learned.find(row);
                    if (found != learned.end()) {
                        if (checker.erase(found->second.back())) {
                            retired.push_back(std::move(row));
                        }
                        found->second.pop_back();
                        if (found->second.empty()) {
                            learned.erase(found);
                        }
                    }
                }
                continue;
            }
            auto row = parse(text, variables);
            if (!checker.proves(row)) {
                if (switched == 0 && !retired.empty()) {
                    switched = checked + 1;
                    restored = retired.size();
                    for (const auto& previous : retired) {
                        checker.add(previous);
                    }
                    retired.clear();
                    learned.clear();
                }
                if (!checker.proves(row)) {
                    throw std::runtime_error("RUP failure at addition " + std::to_string(checked + 1));
                }
            }
            ++checked;
            if (row.empty()) {
                std::cout << "{\"additions\":" << checked << ",\"deletions\":" << deletions
                          << ",\"restored\":" << restored << ",\"switch_at\":" << switched << "}\n";
                return 0;
            }
            const auto id = checker.add(row);
            if (switched == 0) {
                learned[std::move(row)].push_back(id);
            }
        }
        throw std::runtime_error("proof lacks a checked closing empty clause");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
