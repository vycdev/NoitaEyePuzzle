#include "matching.hpp"

#include <algorithm>
#include <cstdio>
#include <ctime>
#include <vector>

namespace {
using namespace w315;

struct Site {
    int index;
    int removed;
    Graph allows;
};

class Catalog {
public:
    Catalog(int period, int later, const SiteMask* demand, SiteMask anchor, SiteMask start_rank,
            int record_limit,
            double seconds, std::FILE* proof)
        : rows(period - 1), start_rank(start_rank), record_limit(record_limit), proof(proof),
          deadline(std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)) {
        const Mask all = bit(later) - 1;
        start.fill(all);
        for (int address = 0; address < period; ++address) {
            if (!(anchor & site_bit(address))) {
                sites.push_back({address, 0, start});
            }
        }
        for (int row = 0; row < rows; ++row) {
            for (int label = 0; label < later; ++label) {
                const auto shifted = shift(demand[label], row + 1, period);
                for (auto& site : sites) {
                    if (shifted & site_bit(site.index)) {
                        site.allows[row] &= ~bit(label);
                        ++site.removed;
                    }
                }
            }
        }
        std::sort(sites.begin(), sites.end(), [](const Site& a, const Site& b) {
            return a.removed == b.removed ? a.index < b.index : a.removed > b.removed;
        });
        for (int n = 0; n <= static_cast<int>(sites.size()); ++n) {
            choose[n][0] = choose[n][n] = 1;
            for (int k = 1; k < n; ++k) {
                choose[n][k] = choose[n - 1][k - 1] + choose[n - 1][k];
            }
        }
    }

    int run(int omissions) {
        Matching matching;
        matching.repair(start, rows);
        if (!omissions) {
            return record(0, 0, 1);
        }
        return visit(0, omissions, 0, start, matching);
    }

    std::array<SiteMask, 5> stats{};

private:
    int record(SiteMask prefix, Mask hall, SiteMask count) {
        // Marginal Hall sets have at most 36 rows. Zero marks a full support.
        const SiteMask entry[] = {prefix, static_cast<SiteMask>(hall)};
        if (std::fwrite(entry, sizeof(entry), 1, proof) != 1) {
            return -2;
        }
        stats[1] += count;
        ++stats[2];
        if (!hall) {
            ++stats[3];
            if (stats[3] >= 250000) {
                return -1;
            }
        }
        return stats[2] >= record_limit ? -1 : 0;
    }

    int visit(int begin, int omissions, SiteMask prefix, const Graph& graph,
              const Matching& matching) {
        const int n = static_cast<int>(sites.size());
        for (int i = begin; i <= n - omissions; ++i) {
            const auto count = choose[n - i - 1][omissions - 1];
            if (rank + count <= start_rank) {
                rank += count;
                continue;
            }
            if ((stats[0]++ & 2047) == 0 && std::clock() >= deadline) {
                return -1;
            }
            const auto& allowed = sites[i].allows;
            Graph reduced;
            for (int row = 0; row < rows; ++row) {
                reduced[row] = graph[row] & allowed[row];
            }
            const auto extended = prefix | site_bit(i);
            Mask hall = capacity_failure(reduced, rows);
            Matching retained = matching;
            if (!hall && omissions <= 4) {
                hall = retained.repair(reduced, rows);
                stats[4] += hall != 0;
            }
            if (hall || omissions == 1) {
                if (rank < start_rank) {
                    return -2;
                }
                const auto code = record(extended, hall, count);
                rank += count;
                if (code) {
                    return code;
                }
            } else if (const int code = visit(i + 1, omissions - 1, extended, reduced, retained)) {
                return code;
            }
        }
        return 0;
    }

    int rows;
    SiteMask start_rank;
    SiteMask record_limit;
    SiteMask rank = 0;
    std::FILE* proof;
    std::clock_t deadline;
    Graph start;
    std::vector<Site> sites;
    SiteMask choose[max_period + 1][max_period + 1]{};
};
}  // namespace

extern "C" int catalog_search(int period, int later, int cap, const std::uint64_t* demand,
                              std::uint64_t anchor, std::uint64_t start_rank, int record_limit,
                              double seconds,
                              std::uint64_t* stats, const char* path) {
    using namespace w315;
    if (period < 2 || period > max_period || later < period - 1 || later >= max_labels
        || cap < 0 || cap > period || record_limit < 1 || seconds <= 0) {
        return -2;
    }
    std::fill_n(stats, 5, 0);
    auto* proof = std::fopen(path, "wb");
    if (!proof) {
        return -2;
    }
    int code = 0;
    if (width(anchor) <= cap) {
        Catalog search(period, later, demand, anchor, start_rank, record_limit, seconds, proof);
        code = search.run(period - cap);
        std::copy(search.stats.begin(), search.stats.end(), stats);
    }
    return std::fclose(proof) == 0 ? code : -2;
}
