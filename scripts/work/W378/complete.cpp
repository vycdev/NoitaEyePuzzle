// Complete a projected field system, using one nonzero linear form per
// within-panel inequality. CPU time is checked in both search phases.
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <random>
#include <utility>
#include <vector>

using Term = std::pair<int, int>;
using Clause = std::vector<Term>;

struct Problem {
    int prime, variables;
    std::vector<Clause> clauses;
    std::vector<std::vector<Term>> incidence;
    std::vector<int> preferred, normalized;
    std::vector<std::vector<int>> quotient;
    std::vector<int> base_weights;

    int mod(int value) const {
        int result = value % prime;
        return result < 0 ? result + prime : result;
    }

    void read() {
        int count, fixed;
        std::cin >> prime >> variables >> count >> fixed;
        preferred.resize(variables);
        for (auto &value : preferred) std::cin >> value;
        normalized.assign(variables, -1);
        for (int i = 0; i < fixed; ++i) {
            int variable;
            std::cin >> variable;
            normalized[variable] = 1;
        }
        incidence.resize(variables);
        clauses.resize(count);
        base_weights.assign(count, 1);
        for (int row = 0; row < count; ++row) {
            int length;
            std::cin >> length;
#ifdef W378_WEIGHTED
            std::cin >> base_weights[row];
            assert(base_weights[row] > 0);
#endif
            assert(length > 0);
            for (int j = 0; j < length; ++j) {
                int variable, coefficient;
                std::cin >> variable >> coefficient;
                assert(variable >= 0 && variable < variables);
                assert(coefficient > 0 && coefficient < prime);
                clauses[row].emplace_back(variable, coefficient);
                incidence[variable].emplace_back(row, coefficient);
            }
        }
        assert(std::cin);
        quotient.assign(prime, std::vector<int>(prime));
        for (int coefficient = 1; coefficient < prime; ++coefficient) {
            for (int value = 0; value < prime; ++value) {
                quotient[coefficient][mod(-coefficient * value)] = value;
            }
        }
    }

    bool check(const std::vector<int> &values) const {
        for (const auto &clause : clauses) {
            int sum = 0;
            for (auto [variable, coefficient] : clause) sum += coefficient * values[variable];
            if (mod(sum) == 0) return false;
        }
        return true;
    }
};

double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }

struct Local {
    const Problem &problem;
    std::mt19937 random;
    uint64_t steps = 0;
    int best_unsatisfied = std::numeric_limits<int>::max();
    std::vector<int> best;
    int best_weight = std::numeric_limits<int>::max();

    int choose(int limit) {
        return std::uniform_int_distribution<int>(0, limit - 1)(random);
    }

    bool run(double deadline, std::vector<int> &answer) {
        const auto &[prime, variables, clauses, incidence, preferred, normalized, quotient,
                     base_weights] = problem;
        if (clauses.empty()) {
            answer = preferred;
            return true;
        }

        for (int restart = 0; cpu() < deadline; ++restart) {
            std::vector<int> values = restart == 0 ? preferred : best;
            for (int variable = 0; variable < variables; ++variable) {
                if (normalized[variable] >= 0) {
                    values[variable] = normalized[variable];
                } else if (values[variable] < 0 || (restart > 0 && choose(100) < 15 + restart % 55)) {
                    values[variable] = choose(prime);
                }
            }

            std::vector<int> sums(clauses.size()), weights(base_weights);
            std::vector<int> violated, slots(clauses.size(), -1);
            auto add = [&](int row) {
                slots[row] = static_cast<int>(violated.size());
                violated.push_back(row);
            };
            auto remove = [&](int row) {
                int last = violated.back();
                violated[slots[row]] = last;
                slots[last] = slots[row];
                violated.pop_back();
                slots[row] = -1;
            };
            for (int row = 0; row < int(clauses.size()); ++row) {
                for (auto [variable, coefficient] : clauses[row]) {
                    sums[row] += coefficient * values[variable];
                }
                sums[row] = problem.mod(sums[row]);
                if (!sums[row]) add(row);
            }

            int since_weight_change = 0;
            const int restart_limit = 12000 + (restart % 8) * 4000;
            for (int step = 0; step < restart_limit; ++step) {
                int unsatisfied = static_cast<int>(violated.size());
                int weight = unsatisfied;
#ifdef W378_WEIGHTED
                weight = 0;
                for (int row : violated) weight += base_weights[row];
#endif
                if (weight < best_weight) {
                    best_weight = weight;
                    best_unsatisfied = unsatisfied;
                    best = values;
                }
                if (!unsatisfied) {
                    answer = values;
                    return true;
                }
                if ((steps++ & 127) == 0 && cpu() >= deadline) return false;
                int violated_row;
#ifdef W378_WEIGHTED
                int ticket = choose(weight);
                violated_row = violated.back();
                for (int row : violated) {
                    ticket -= base_weights[row];
                    if (ticket < 0) {
                        violated_row = row;
                        break;
                    }
                }
#else
                violated_row = violated[choose(unsatisfied)];
#endif
                const auto &clause = clauses[violated_row];

                int best_cost = std::numeric_limits<int>::max();
                int selected = -1, displacement = 0, ties = 0;
                for (auto [variable, ignored] : clause) {
                    if (normalized[variable] >= 0) continue;
                    std::vector<int> costs(prime);
                    for (auto [row, coefficient] : incidence[variable]) {
                        costs[quotient[coefficient][sums[row]]] += weights[row];
                    }
                    for (int change = 1; change < prime; ++change) {
                        int cost = costs[change] - costs[0];
                        if (cost < best_cost) {
                            best_cost = cost;
                            selected = variable;
                            displacement = change;
                            ties = 1;
                        } else if (cost == best_cost && choose(++ties) == 0) {
                            selected = variable;
                            displacement = change;
                        }
                    }
                }
                if (selected < 0) return false;
                if (best_cost >= 0 && ++since_weight_change >= 3) {
                    for (int row : violated) weights[row] += base_weights[row];
                    since_weight_change = 0;
                    if (choose(50) == 0) {
                        for (int row = 0; row < int(weights.size()); ++row) {
                            weights[row] = base_weights[row] + weights[row] / 2;
                        }
                    }
                } else if (best_cost < 0) {
                    since_weight_change = 0;
                }
                if (choose(200) == 0) displacement = 1 + choose(prime - 1);
                values[selected] = problem.mod(values[selected] + displacement);
                for (auto [row, coefficient] : incidence[selected]) {
                    int old = sums[row];
                    sums[row] = problem.mod(old + coefficient * displacement);
                    if (old == 0 && sums[row] != 0) remove(row);
                    if (old != 0 && sums[row] == 0) add(row);
                }
            }
        }
        return false;
    }
};

struct Exact {
    const Problem &problem;
    std::vector<int> values, degrees, missing, sums, forbidden, remaining;
    uint64_t nodes = 0;
    bool capped = false;
    double deadline;
    const std::vector<int> &preferred;

    Exact(const Problem &problem, double deadline, const std::vector<int> &preferred)
        : problem(problem), values(problem.variables, -1), degrees(problem.variables),
          missing(problem.clauses.size()), sums(problem.clauses.size()),
          forbidden(problem.variables * problem.prime),
          remaining(problem.variables, problem.prime), deadline(deadline), preferred(preferred) {
        for (int row = 0; row < int(problem.clauses.size()); ++row) {
            const auto &clause = problem.clauses[row];
            missing[row] = static_cast<int>(clause.size());
            if (clause.size() == 1) block(clause[0].first, 0);
            for (auto [variable, coefficient] : clause) {
                degrees[variable] += clause.size() <= 2 ? 4 : 1;
            }
        }
        for (int variable = 0; variable < problem.variables; ++variable) {
            int fixed = problem.normalized[variable];
            if (fixed < 0) continue;
            for (int value = 0; value < problem.prime; ++value) {
                if (value != fixed) block(variable, value);
            }
        }
    }

    void block(int variable, int value) {
        if (forbidden[variable * problem.prime + value]++ == 0) --remaining[variable];
    }

    bool run() {
        if ((nodes++ & 127) == 0 && cpu() >= deadline) {
            capped = true;
            return false;
        }
        int variable = -1;
        for (int i = 0; i < problem.variables; ++i) {
            if (values[i] >= 0) continue;
            if (remaining[i] == 0) return false;
            if (variable == -1 || remaining[i] < remaining[variable] ||
                (remaining[i] == remaining[variable] && degrees[i] > degrees[variable])) {
                variable = i;
            }
        }
        if (variable == -1) return true;

        int initial = std::max(preferred[variable], 0);
        std::vector<int> changes;
        changes.reserve(problem.incidence[variable].size());
        for (int add = 0; add < problem.prime; ++add) {
            int value = (initial + add) % problem.prime;
            if (forbidden[variable * problem.prime + value] != 0) continue;
            values[variable] = value;
            for (auto [row, coefficient] : problem.incidence[variable]) {
                sums[row] += coefficient * value;
                if (--missing[row] != 1) continue;
                for (auto [other, slope] : problem.clauses[row]) {
                    if (values[other] >= 0) continue;
                    int disallowed = problem.quotient[slope][problem.mod(sums[row])];
                    block(other, disallowed);
                    changes.push_back(other * problem.prime + disallowed);
                    break;
                }
            }
            if (run()) return true;
            for (int index : changes) {
                if (--forbidden[index] == 0) ++remaining[index / problem.prime];
            }
            changes.clear();
            for (auto [row, coefficient] : problem.incidence[variable]) {
                sums[row] -= coefficient * value;
                ++missing[row];
            }
            values[variable] = -1;
            if (capped) return false;
        }
        return false;
    }
};

#ifdef W378_WEIGHTED
struct Neighborhood {
    const Problem &problem;
    std::mt19937 random;
    uint64_t attempts = 0, nodes = 0;

    bool run(const std::vector<int> &sample, double deadline, std::vector<int> &answer) {
        if (sample.empty()) return false;
        int dimension = problem.variables;
        std::vector<const Clause *> failed;
        for (const Clause &clause : problem.clauses) {
            int sum = 0;
            for (auto [variable, coefficient] : clause) sum += sample[variable] * coefficient;
            if (problem.mod(sum) == 0) failed.push_back(&clause);
        }
        if (failed.empty()) {
            answer = sample;
            return true;
        }

        for (int round = 0; round < 128 && cpu() < deadline; ++round) {
            std::vector<int> free_variables;
            for (int variable = 0; variable < dimension; ++variable) {
                if (problem.normalized[variable] < 0) free_variables.push_back(variable);
            }
            std::shuffle(free_variables.begin(), free_variables.end(), random);
            int widths[] = {3, 5, 8, 11};
            int width = std::min(int(free_variables.size()), widths[round % 4]);
            std::vector<bool> movable(dimension);
            int moved = 0;
            bool available = true;
            for (const Clause *clause : failed) {
                bool hit = false;
                for (auto [variable, coefficient] : *clause) hit |= movable[variable];
                if (hit) continue;
                auto first = std::find_if(free_variables.begin(), free_variables.end(), [&](int v) {
                    return std::any_of(clause->begin(), clause->end(),
                                       [&](Term term) { return term.first == v; });
                });
                if (moved == width || first == free_variables.end()) {
                    available = false;
                    break;
                }
                movable[*first] = true;
                ++moved;
            }
            if (!available) continue;
            for (int variable : free_variables) {
                if (moved == width) break;
                if (!movable[variable]) {
                    movable[variable] = true;
                    ++moved;
                }
            }

            Problem pinned = problem;
            for (int variable = 0; variable < dimension; ++variable) {
                if (!movable[variable]) pinned.normalized[variable] = sample[variable];
            }
            Exact exact(pinned, std::min(deadline, cpu() + 0.1), sample);
            ++attempts;
            bool feasible = exact.run();
            nodes += exact.nodes;
            if (feasible) {
                answer = exact.values;
                return true;
            }
        }
        return false;
    }
};
#endif

int main(int argc, char **argv) {
    assert(argc == 4);
    double local_seconds = std::stod(argv[1]);
    double exact_seconds = std::stod(argv[2]);
    unsigned seed = std::stoul(argv[3]);

    Problem problem;
    problem.read();
    Local local{problem, std::mt19937(seed), 0, std::numeric_limits<int>::max(), {},
                std::numeric_limits<int>::max()};
    std::vector<int> answer;
    bool feasible = local.run(cpu() + local_seconds, answer);
    uint64_t nodes = 0;
    bool capped = false;
    if (!feasible) {
#ifdef W378_WEIGHTED
        double settle = exact_seconds / 2;
#else
        double settle = exact_seconds;
#endif
        Exact exact(problem, cpu() + settle,
                    local.best.empty() ? problem.preferred : local.best);
        feasible = exact.run();
        nodes = exact.nodes;
        capped = exact.capped;
        if (feasible) answer = exact.values;
    }
#ifdef W378_WEIGHTED
    Neighborhood neighborhood{problem, std::mt19937(seed + 6637)};
    if (!feasible && capped) {
        feasible = neighborhood.run(local.best, cpu() + exact_seconds / 2, answer);
    }
#endif
    const char *status = feasible ? "FEASIBLE" : (capped ? "UNKNOWN" : "EXHAUSTED");
    std::cout << status << ' ' << local.steps << ' ' << nodes << ' '
              << local.best_unsatisfied << ' ' << cpu();
#ifdef W378_WEIGHTED
    std::cout << ' ' << local.best_weight << ' ' << neighborhood.attempts << ' ' << neighborhood.nodes;
#endif
    std::cout << '\n';
    if (feasible) {
        assert(problem.check(answer));
        for (int value : answer) std::cout << value << ' ';
        std::cout << '\n';
    }
#ifdef W378_DIAGNOSTIC
    if (!feasible && !local.best.empty()) {
        for (int value : local.best) std::cout << value << ' ';
        std::cout << '\n';
    }
#endif
}
