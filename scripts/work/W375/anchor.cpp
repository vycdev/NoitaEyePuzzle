#include "../W315/matching.hpp"

#include <cstdio>
#include <ctime>

namespace {
using namespace w315;
using Word = std::uint64_t;

Mask reachable(const Graph& graph, const Matching& matching, int start, int forbidden, Mask incident) {
    Mask reached = bit(start);
    Mask todo = reached;
    Mask checked_labels = bit(forbidden);
    while (todo) {
        const int row = low(todo);
        todo &= todo - 1;
        const Mask choices = graph[row] & ~checked_labels;
        checked_labels |= choices;
        for (Mask members = choices; members; members &= members - 1) {
            const int taken = matching.owner[low(members)];
            if (taken < 0) {
                return incident;
            }
            if (!(reached & bit(taken))) {
                todo |= bit(taken);
                reached |= bit(taken);
            }
        }
    }
    return reached & incident;
}

void count_anchors(int period, int n, Word support, const Word* ranked_ticks, Word* counts) {
    Graph graph{};
    std::array<Mask, max_labels> incidence{};
    for (int origin = 0; origin < period; ++origin) {
        for (int rank = 0; rank < n; ++rank) {
            if (!(shift(ranked_ticks[rank], origin, period) & ~support)) {
                graph[origin] |= bit(rank);
                incidence[rank] |= bit(origin);
            }
        }
    }
    Matching match;
    for (int rank = 0; rank <= n - period; ++rank) {
        if (!incidence[rank]) {
            continue;
        }
        if (match.repair(graph, period)) {
            break;
        }
        const int previous = match.owner[rank];
        const Mask admissible = previous < 0 ? incidence[rank]
              : reachable(graph, match, previous, rank, incidence[rank]);
        counts[rank] += width(admissible);
        for (Mask rows = incidence[rank]; rows; rows &= rows - 1) {
            graph[low(rows)] &= ~bit(rank);
        }
    }
}
}  // namespace

extern "C" int reanchor(int period, int n, const std::uint64_t* ticks, const char* bank_path,
                        double seconds, std::uint64_t* counts, std::uint64_t* visited) {
    if (period < 2 || period > w315::max_period || n < period || n > w315::max_labels || seconds <= 0) {
        return -2;
    }
    auto* file = std::fopen(bank_path, "rb");
    if (!file) {
        return -2;
    }
    const auto deadline = std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    std::array<std::uint64_t, 3> bank{};
    std::size_t bytes = 0;
    int status = 0;
    while ((bytes = std::fread(bank.data(), 1, sizeof(bank), file)) == sizeof(bank)) {
        if (((*visited) & 511) == 0 && std::clock() >= deadline) {
            status = -1;
            break;
        }
        count_anchors(period, n, bank[0], ticks, counts);
        ++*visited;
    }
    if (status == 0 && (bytes || !std::feof(file))) {
        status = -2;
    }
    return std::fclose(file) ? -2 : status;
}
