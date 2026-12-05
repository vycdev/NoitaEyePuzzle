// Fixed-cardinality upper-witness search for the frozen run-pair inventory.
#include <algorithm>
#include <array>
#include <bitset>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <random>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int max_columns = 300;
constexpr int max_cards = 83;
constexpr int max_runs = 10;

using Mask = std::bitset<max_columns>;

struct Column {
    int id, from, to;
};

struct MoveArc {
    int to, x, y, next;
};

struct Run {
    std::vector<Column> columns;
    std::vector<std::pair<int, int>> reflection_conflicts;
};

struct Problem {
    int prime, ncolumns;
    std::vector<Run> runs;
    std::vector<std::pair<int, int>> menu;
    std::array<std::uint64_t, max_runs> affected{};
    std::array<int, max_columns> owner{};

    Problem() {
        int nruns;
        std::cin >> prime >> ncolumns >> nruns;
        assert(prime <= max_cards && ncolumns <= max_columns && nruns <= max_runs);
        runs.resize(nruns);
        owner.fill(-1);
        for (int i = 0; i < nruns; ++i) {
            auto& run = runs[i];
            int count;
            std::cin >> count;
            run.columns.resize(count);
            for (auto& edge : run.columns) {
                std::cin >> edge.id >> edge.from >> edge.to;
                if (owner[edge.id] != -1 && owner[edge.id] != i) {
                    owner[edge.id] = -2;  // Shared columns are allowed in audit mode.
                } else {
                    owner[edge.id] = i;
                }
            }
            for (int a = 0; a < count; ++a) {
                for (int b = a + 1; b < count; ++b) {
                    const auto e = run.columns[a], f = run.columns[b];
                    if (e.from == f.from && e.to == f.to) continue;
                    const bool fixed = e.from == e.to && f.from == f.to;
                    const bool link = (e.to == f.from && e.from != f.to)
                                      || (f.to == e.from && f.from != e.to);
                    if (fixed || link) run.reflection_conflicts.emplace_back(e.id, f.id);
                }
            }
            menu.emplace_back(i, i);
        }
        for (int a = 0; a < nruns; ++a) {
            for (int b = a + 1; b < nruns; ++b) menu.emplace_back(a, b);
        }
        for (std::size_t i = 0; i < menu.size(); ++i) {
            affected[menu[i].first] |= 1ULL << i;
            affected[menu[i].second] |= 1ULL << i;
        }
    }

    bool forced_rotation(int r, const Mask& deleted) const {
        // Every input in this program must admit a rotation before deletion.
        // Thus a retained partial map forces rotation exactly when reflection
        // is ruled out by a still-present two-column obstruction.
        return std::any_of(runs[r].reflection_conflicts.begin(), runs[r].reflection_conflicts.end(),
                           [&](const auto& pair) { return !deleted[pair.first] && !deleted[pair.second]; });
    }

    int residue(int value) const {
        value %= prime;
        return value < 0 ? value + prime : value;
    }

    bool collision(int left, int right, const Mask& deleted) const {
        if (left == right || !forced_rotation(left, deleted) || !forced_rotation(right, deleted)) {
            return false;  // A single eligible run has a rotation embedding by premise.
        }
        std::array<int, max_cards> head, component, potential_x{}, potential_y{};
        std::array<MoveArc, 2 * max_columns> arcs;
        int size = 0;
        bool moved = false;
        head.fill(-1);
        component.fill(-1);
        auto add = [&](int from, int to, int x, int y) {
            arcs[size] = {to, x, y, head[from]};
            head[from] = size++;
        };
        auto install = [&](int r, int x, int y) {
            for (const auto& col : runs[r].columns) {
                if (!deleted[col.id]) {
                    moved = moved || col.from != col.to;
                    add(col.from, col.to, x, y);
                    add(col.to, col.from, -x, -y);
                }
            }
        };
        install(left, 1, 0);
        install(right, 0, 1);
        int cycle_x = 0, cycle_y = 0, rank = 0;
        std::array<int, max_cards> queue;
        for (int root = 0; root < prime; ++root) {
            if (component[root] >= 0 || head[root] < 0) continue;
            component[root] = root;
            int end = 1;
            queue[0] = root;
            for (int i = 0; i < end; ++i) {
                const int from = queue[i];
                for (int j = head[from]; j >= 0; j = arcs[j].next) {
                    const auto& arc = arcs[j];
                    const int x = potential_x[from] + arc.x;
                    const int y = potential_y[from] + arc.y;
                    if (component[arc.to] < 0) {
                        component[arc.to] = root;
                        potential_x[arc.to] = x;
                        potential_y[arc.to] = y;
                        queue[end++] = arc.to;
                        continue;
                    }
                    const int dx = x - potential_x[arc.to], dy = y - potential_y[arc.to];
                    if (!rank && (residue(dx) || residue(dy))) {
                        rank = 1;
                        cycle_x = dx;
                        cycle_y = dy;
                    } else if (rank == 1 && residue(dx * cycle_y - dy * cycle_x)) {
                        return moved;  // Both offsets vanish.
                    }
                }
            }
        }
        std::array<int, max_cards> keys{};
        for (int card = 0; card < prime; ++card) {
            if (component[card] < 0) continue;
            keys[card] = rank ? residue(potential_x[card] * cycle_y - potential_y[card] * cycle_x)
                              : prime * residue(potential_x[card]) + residue(potential_y[card]);
            for (int earlier = 0; earlier < card; ++earlier) {
                if (component[card] == component[earlier] && keys[card] == keys[earlier]) return true;
            }
        }
        return false;
    }

    std::uint64_t recensus(const Mask& deleted, std::uint64_t inspections, std::uint64_t previous = 0) const {
        previous &= ~inspections;
        while (inspections) {
            const int i = __builtin_ctzll(inspections);
            inspections &= inspections - 1;
            const auto [left, right] = menu[i];
            if (collision(left, right, deleted)) previous |= 1ULL << i;
        }
        return previous;
    }

    std::uint64_t recensus(const Mask& deleted) const {
        return recensus(deleted, (1ULL << menu.size()) - 1);
    }
};

Mask read_mask() {
    Mask mask;
    int count, column;
    std::cin >> count;
    while (count--) {
        std::cin >> column;
        mask.set(column);
    }
    return mask;
}

void print_mask(const Mask& mask, int n) {
    std::cout << mask.count();
    for (int c = 0; c < n; ++c) {
        if (mask[c]) std::cout << ' ' << c;
    }
    std::cout << std::endl;
}

std::vector<int> members(const Mask& mask, int n) {
    std::vector<int> cols;
    for (int i = 0; i < n; ++i) {
        if (mask[i]) cols.push_back(i);
    }
    return cols;
}

double seconds() {
    return static_cast<double>(std::clock()) / CLOCKS_PER_SEC;
}

void walk(const Problem& problem, std::vector<Mask> seeds, unsigned random_seed, double budget) {
    std::mt19937 rng(random_seed);
    const auto pick = [&](int size) { return static_cast<int>(rng() % size); };
    const auto random_unit = [&]() { return std::generate_canonical<double, 32>(rng); };
    const double limit = seconds() + budget;
    for (int c = 0; c < problem.ncolumns; ++c) assert(problem.owner[c] >= 0);
    for (const auto& mask : seeds) assert(!problem.recensus(mask));
    while (seeds.front().count()) {
        const auto degree = seeds.front().count() - 1;
        const double round_end = std::min(limit, seconds() + 13.0);
        std::vector<Mask> improvements;
        int closest = 55;
        std::uint64_t proposals = 0;
        do {
            Mask current = seeds[pick(static_cast<int>(seeds.size()))];
            auto removed = members(current, problem.ncolumns);
            const int unmask = pick(static_cast<int>(removed.size()));
            current.reset(removed[unmask]);
            removed.erase(removed.begin() + unmask);
            std::uint64_t violations = problem.recensus(current);
            int score = __builtin_popcountll(violations);
            for (int step = 0; score && step < 2400; ++step) {
                ++proposals;
                if (proposals % 256 == 0 && seconds() >= round_end) break;
                auto options = violations;
                for (int skipped = pick(score); skipped > 0; --skipped) options &= options - 1;
                const auto [first, second] = problem.menu[__builtin_ctzll(options)];
                const int source = pick(2) ? first : second;
                const auto& columns = problem.runs[source].columns;
                const int to_remove = pick(20) ? columns[pick(static_cast<int>(columns.size()))].id
                                               : pick(problem.ncolumns);
                if (current[to_remove] || removed.empty()) continue;
                const int element = pick(static_cast<int>(removed.size())), to_restore = removed[element];
                current.set(to_remove);
                current.reset(to_restore);
                const auto inspected = problem.affected[problem.owner[to_remove]]
                                       | problem.affected[problem.owner[to_restore]];
                const auto after = problem.recensus(current, inspected, violations);
                const int new_score = __builtin_popcountll(after);
                const double temperature = 0.18 + 1.65 * (2400 - step) / 2400.0;
                if (new_score <= score || random_unit() < std::exp((score - new_score) / temperature)) {
                    removed[element] = to_remove;
                    score = new_score;
                    violations = after;
                } else {
                    current.reset(to_remove);
                    current.set(to_restore);
                }
                closest = std::min(closest, score);
            }
            if (!score && std::find(improvements.begin(), improvements.end(), current) == improvements.end()) {
                assert(current.count() == degree && !problem.recensus(current));
                improvements.push_back(current);
                if (improvements.size() == 3) break;
            }
        } while (seconds() < round_end);
        std::cout << "budget " << degree << ' ' << proposals << ' ' << closest << ' '
                  << improvements.size() << std::endl;
        for (const auto& witness : improvements) print_mask(witness, problem.ncolumns);
        if (improvements.empty() || !degree || seconds() >= limit) break;
        seeds = std::move(improvements);
    }
}
}

int main(int argc, char** argv) {
    assert(argc >= 2);
    const Problem problem;
    int count;
    std::cin >> count;
    std::vector<Mask> masks;
    for (int i = 0; i < count; ++i) masks.push_back(read_mask());
    if (std::string(argv[1]) == "audit") {
        for (const auto& mask : masks) std::cout << problem.recensus(mask) << '\n';
    } else {
        assert(argc == 4 && std::string(argv[1]) == "walk");
        walk(problem, masks, static_cast<unsigned>(std::stoul(argv[2])), std::stod(argv[3]));
    }
}
