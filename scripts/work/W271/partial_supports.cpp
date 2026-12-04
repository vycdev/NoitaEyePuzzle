#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <vector>

namespace {
using Mask = std::uint64_t;
constexpr int rows_max = 64;
constexpr int period_max = 37;
using Domains = std::array<Mask, rows_max>;

int width(Mask mask) { return __builtin_popcountll(mask); }
int index(Mask mask) { return __builtin_ctzll(mask); }
Mask bit(int value) { return Mask{1} << value; }

struct Matching {
    std::array<int, rows_max> owner;
    std::array<int, rows_max> assigned;
    Matching() {
        owner.fill(-1);
        assigned.fill(-1);
    }
};

class Search {
public:
    Search(int period, int later, const Mask* demand, Mask anchor, bool from_labels, double seconds,
           int* solution)
        : period(period), from_labels(from_labels),
          row_count(from_labels ? later : period - 1),
          col_count(from_labels ? period - 1 : later),
          deadline(std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)),
          solution(solution) {
        const Mask columns = col_count == 64 ? ~Mask{0} : bit(col_count) - 1;
        start_domains.fill(columns);
        for (int site = 0; site < period; ++site) {
            survives[site].fill(columns);
            if (anchor & bit(site)) {
                continue;
            }
            candidates.push_back(site);
            if (from_labels) {
                for (int label = 0; label < later; ++label) {
                    for (int origin = 1; origin < period; ++origin) {
                        if (demand[label] & bit((site + period - origin) % period)) {
                            survives[site][label] &= ~bit(origin - 1);
                        }
                    }
                }
            } else {
                for (int label = 0; label < later; ++label) {
                    for (Mask ticks = demand[label]; ticks; ticks &= ticks - 1) {
                        const int origin = (site + period - index(ticks)) % period;
                        if (origin != 0) {
                            survives[site][origin - 1] &= ~bit(label);
                        }
                    }
                }
            }
        }
        // Opposite deterministic site priorities give a different cover of
        // partial exclusion subtrees in the two matching orientations.
        std::sort(candidates.begin(), candidates.end(), [&](int a, int b) {
            auto edges = [&](int site) {
                int total = 0;
                for (int row = 0; row < row_count; ++row) {
                    total += width(survives[site][row]);
                }
                return total;
            };
            const int a_edges = edges(a), b_edges = edges(b);
            if (a_edges == b_edges) {
                return from_labels ? a > b : a < b;
            }
            return from_labels ? a_edges > b_edges : a_edges < b_edges;
        });
        for (int n = 0; n <= period; ++n) {
            counts[n][0] = counts[n][n] = 1;
            for (int k = 1; k < n; ++k) {
                counts[n][k] = counts[n - 1][k - 1] + counts[n - 1][k];
            }
        }
    }

    int run(int omissions) {
        Matching matching;
        if (!repair(start_domains, matching)) {
            return -2;
        }
        return visit(0, omissions, start_domains, matching);
    }

    std::uint64_t nodes = 0;
    std::uint64_t pruned = 0;
    std::uint64_t rejected_supports = 0;

private:
    bool augment(int row, const Domains& domains, Matching& matching, Mask& visited) const {
        for (Mask choices = domains[row] & ~visited; choices; choices = domains[row] & ~visited) {
            const int col = index(choices);
            visited |= bit(col);
            const int previous = matching.owner[col];
            if (previous < 0 || augment(previous, domains, matching, visited)) {
                matching.owner[col] = row;
                matching.assigned[row] = col;
                return true;
            }
        }
        return false;
    }

    bool repair(const Domains& domains, Matching& matching) const {
        Mask possible = 0;
        int available_rows = 0;
        int filled = 0;
        for (int row = 0; row < row_count; ++row) {
            const Mask edges = domains[row];
            possible |= edges;
            available_rows += edges != 0;
            const int col = matching.assigned[row];
            if (col >= 0) {
                if (edges & bit(col)) {
                    ++filled;
                } else {
                    matching.assigned[row] = -1;
                    matching.owner[col] = -1;
                }
            }
        }
        const int goal = period - 1;
        if (available_rows < goal || width(possible) < goal) {
            return false;
        }
        for (int row = 0; row < row_count && filled < goal; ++row) {
            if (matching.assigned[row] >= 0 || !domains[row]) {
                continue;
            }
            Mask visited = 0;
            if (augment(row, domains, matching, visited)) {
                ++filled;
            } else if (!from_labels) {
                // In this orientation every row is a mandatory origin.
                return false;
            }
        }
        return filled == goal;
    }

    int visit(int begin, int omissions, const Domains& domains, const Matching& matching) {
        if (omissions == 0) {
            for (int origin = 1; origin < period; ++origin) {
                solution[origin] = from_labels ? matching.owner[origin - 1]
                                               : matching.assigned[origin - 1];
            }
            return 1;
        }
        const int count = static_cast<int>(candidates.size());
        for (int i = begin; i <= count - omissions; ++i) {
            if ((nodes++ & 1023) == 0 && std::clock() >= deadline) {
                return -1;
            }
            const auto& allowed = survives[candidates[i]];
            Domains reduced;
            for (int row = 0; row < row_count; ++row) {
                reduced[row] = domains[row] & allowed[row];
            }
            Matching retained = matching;
            if (!repair(reduced, retained)) {
                ++pruned;
                rejected_supports += counts[count - i - 1][omissions - 1];
                continue;
            }
            const int answer = visit(i + 1, omissions - 1, reduced, retained);
            if (answer != 0) {
                return answer;
            }
        }
        return 0;
    }

    int period;
    bool from_labels;
    int row_count;
    int col_count;
    std::clock_t deadline;
    int* solution;
    Domains start_domains;
    std::array<Domains, period_max> survives;
    std::vector<int> candidates;
    std::uint64_t counts[period_max + 1][period_max + 1]{};
};
}  // namespace

extern "C" int partial_supports(int period, int later, int cap, const Mask* demand, Mask anchor,
                                int direction, double seconds, std::uint64_t* stats, int* solution) {
    if (period < 2 || period > period_max || later < period - 1 || later > rows_max ||
        cap < 0 || cap > period) {
        return -2;
    }
    stats[0] = stats[1] = stats[2] = 0;
    if (width(anchor) > cap) {
        return 0;
    }
    Search search(period, later, demand, anchor, direction != 0, seconds, solution);
    const int answer = search.run(period - cap);
    stats[0] = search.nodes;
    stats[1] = search.pruned;
    stats[2] = search.rejected_supports;
    return answer;
}
