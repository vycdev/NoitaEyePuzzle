// Exact support and matching scan, including labels outside a selected member.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>

namespace {
using Mask = std::uint64_t;
constexpr int max_period = 37;
constexpr int max_labels = 82;

int size(Mask sites) { return __builtin_popcountll(sites); }
int index(Mask single) { return __builtin_ctzll(single); }
Mask lowest(Mask sites) { return sites & (Mask{0} - sites); }
Mask highest(Mask sites) { return Mask{1} << (63 - __builtin_clzll(sites)); }

class Search {
public:
    Search(int period, int count, int anchor, const Mask* demands, bool alternate, double seconds,
           int* solution)
        : period(period), count(count), anchor(anchor), demand(demands), alternate(alternate),
          deadline(std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)),
          solution(solution), universe((Mask{1} << period) - 1) {
        if (!alternate) {
            for (int label = anchor + 1; label < count; ++label) {
                for (int origin = 1; origin < period; ++origin) {
                    for (Mask raw = demand[label]; raw; raw ^= lowest(raw)) {
                        shifted[label][origin] |= Mask{1} << ((index(raw) + origin) % period);
                    }
                }
            }
        }
    }

    int visit(Mask chosen, Mask available, int need) {
        if (need == 0) {
            if ((examined & 1023) == 0 && std::clock() >= deadline) {
                return -1;
            }
            ++examined;
            const bool found = alternate ? match_origins(chosen) : match_labels(chosen);
            return found ? 1 : 0;
        }
        while (size(available) >= need) {
            const Mask bit = alternate ? highest(available) : lowest(available);
            available ^= bit;
            const int answer = visit(chosen | bit, available, need - 1);
            if (answer != 0) {
                return answer;
            }
        }
        return 0;
    }

    std::uint64_t examined = 0;
    std::uint64_t built_graphs = 0;

private:
    // The primary traversal grows included sites. Match each eligible label
    // to an origin using displacement paths in the origin-owner table.
    bool assign_label(int label, Mask& visited, const std::array<Mask, max_labels>& domains,
                      std::array<int, max_period>& owners) const {
        for (Mask unvisited = domains[label] & ~visited; unvisited;
             unvisited = domains[label] & ~visited) {
            const Mask bit = lowest(unvisited);
            const int origin = index(bit);
            visited |= bit;
            if (owners[origin] < 0 || assign_label(owners[origin], visited, domains, owners)) {
                owners[origin] = label;
                return true;
            }
        }
        return false;
    }

    bool match_labels(Mask support) {
        std::array<Mask, max_labels> domains{};
        int possible = 0;
        for (int label = anchor + 1; label < count; ++label) {
            Mask origins = 0;
            for (int origin = 1; origin < period; ++origin) {
                if ((shifted[label][origin] & ~support) == 0) {
                    origins |= Mask{1} << origin;
                }
            }
            domains[label] = origins;
            possible += origins != 0;
            if (possible + count - label - 1 < period - 1) {
                return false;
            }
        }
        ++built_graphs;
        std::array<int, max_period> owners;
        owners.fill(-1);
        owners[0] = anchor;
        int filled = 1;
        for (int label = count - 1; label > anchor; --label) {
            Mask visited = 0;
            if (assign_label(label, visited, domains, owners) && ++filled == period) {
                std::copy_n(owners.begin(), period, solution);
                return true;
            }
        }
        return false;
    }

    // The alternate traversal grows the absent-site complement. Its
    // adjacency is constructed by moving absent sites back to label origin
    // zero. It augments in the opposite direction, from origin to label.
    using Adjacent = std::array<std::array<unsigned char, max_labels>, max_period>;

    bool assign_origin(int origin, const Adjacent& adjacent,
                       const std::array<int, max_period>& degrees,
                       std::array<bool, max_labels>& visited,
                       std::array<int, max_labels>& owners) const {
        for (int edge = 0; edge < degrees[origin]; ++edge) {
            const int label = adjacent[origin][edge];
            if (visited[label]) {
                continue;
            }
            visited[label] = true;
            if (owners[label] < 0 || assign_origin(owners[label], adjacent, degrees, visited, owners)) {
                owners[label] = origin;
                return true;
            }
        }
        return false;
    }

    bool match_origins(Mask absent) {
        Adjacent adjacent;
        std::array<int, max_period> degrees{};
        std::array<int, max_period> by_degree{};
        for (int origin = 1; origin < period; ++origin) {
            const Mask forbidden = ((absent >> origin) | (absent << (period - origin))) & universe;
            for (int label = count - 1; label > anchor; --label) {
                if ((forbidden & demand[label]) == 0) {
                    adjacent[origin][degrees[origin]++] = static_cast<unsigned char>(label);
                }
            }
            if (degrees[origin] == 0) {
                return false;
            }
            by_degree[origin] = origin;
        }
        ++built_graphs;
        std::stable_sort(by_degree.begin() + 1, by_degree.begin() + period,
                         [&](int a, int b) { return degrees[a] < degrees[b]; });
        std::array<int, max_labels> owners;
        owners.fill(-1);
        for (int position = 1; position < period; ++position) {
            std::array<bool, max_labels> visited{};
            if (!assign_origin(by_degree[position], adjacent, degrees, visited, owners)) {
                return false;
            }
        }
        solution[0] = anchor;
        for (int label = anchor + 1; label < count; ++label) {
            if (owners[label] >= 0) {
                solution[owners[label]] = label;
            }
        }
        return true;
    }

    int period;
    int count;
    int anchor;
    const Mask* demand;
    bool alternate;
    std::clock_t deadline;
    int* solution;
    Mask universe;
    std::array<std::array<Mask, max_period>, max_labels> shifted{};
};
}  // namespace

extern "C" int marginal_supports(int period, int count, int cap, int anchor, const Mask* demands,
                                   int alternate, double seconds, std::uint64_t* stats,
                                   int* solution) {
    if (!(2 <= period && period <= max_period && period <= count && count <= max_labels &&
          0 <= cap && cap <= period && 0 <= anchor && anchor <= count - period)) {
        return -2;
    }
    stats[0] = stats[1] = 0;
    const Mask fixed = demands[anchor];
    if (size(fixed) > cap) {
        return 0;
    }
    const Mask available = ((Mask{1} << period) - 1) & ~fixed;
    Search search(period, count, anchor, demands, alternate != 0, seconds, solution);
    const int needed = alternate ? period - cap : cap - size(fixed);
    const int code = search.visit(alternate ? 0 : fixed, available, needed);
    stats[0] = search.examined;
    stats[1] = search.built_graphs;
    return code;
}

extern "C" int constrained_supports(int period, int count, int cap, int anchor, const Mask* demands,
                                      Mask forced, int alternate, double seconds, std::uint64_t* stats,
                                      int* solution) {
    if (!(2 <= period && period <= max_period && period <= count && count <= max_labels &&
          0 <= cap && cap <= period && 0 <= anchor && anchor <= count - period)) {
        return -2;
    }
    const Mask universe = (Mask{1} << period) - 1;
    if ((demands[anchor] & ~forced) || (forced & ~universe) || size(forced) > cap) {
        return -2;
    }
    Search search(period, count, anchor, demands, alternate != 0, seconds, solution);
    const int needed = alternate ? period - cap : cap - size(forced);
    const int code = search.visit(alternate ? 0 : forced, universe & ~forced, needed);
    stats[0] = search.examined;
    stats[1] = search.built_graphs;
    return code;
}
