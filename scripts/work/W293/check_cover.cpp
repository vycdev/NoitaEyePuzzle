// Independent checker. No matching algorithm or code from the cover producer.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdio>
#include <ctime>
#include <vector>

namespace {
using Mask = std::uint64_t;
constexpr int maximum = 37;
using Graph = std::array<Mask, maximum>;
using Table = std::array<std::array<std::uint64_t, maximum + 1>, maximum + 1>;

Mask bit(int n) { return Mask{1} << n; }
int width(Mask n) { return __builtin_popcountll(n); }
int low(Mask n) { return __builtin_ctzll(n); }

struct Site {
    int address;
    int surviving_edges;
    Graph allows;
};

Table binomial(int length) {
    Table choose{};
    for (int n = 0; n <= length; ++n) {
        choose[n][0] = choose[n][n] = 1;
        for (int k = 1; k < n; ++k) {
            choose[n][k] = choose[n - 1][k - 1] + choose[n - 1][k];
        }
    }
    return choose;
}

std::vector<Site> ordered_sites(int period, int later, const Mask* demand, Mask anchor, int mode) {
    std::vector<Site> sites;
    for (int address = 0; address < period; ++address) {
        if (anchor & bit(address)) {
            continue;
        }
        Site site{address, 0, {}};
        for (int label = 0; label < later; ++label) {
            for (int origin = 1; origin < period; ++origin) {
                bool forbidden = false;
                for (Mask ticks = demand[label]; ticks; ticks &= ticks - 1) {
                    if ((origin + low(ticks)) % period == address) {
                        forbidden = true;
                        break;
                    }
                }
                if (!forbidden) {
                    site.allows[origin - 1] |= bit(label);
                    ++site.surviving_edges;
                }
            }
        }
        sites.push_back(site);
    }
    std::sort(sites.begin(), sites.end(), [mode](const Site& left, const Site& right) {
        if (left.surviving_edges == right.surviving_edges) {
            return mode ? left.address > right.address : left.address < right.address;
        }
        return mode ? left.surviving_edges > right.surviving_edges
                    : left.surviving_edges < right.surviving_edges;
    });
    return sites;
}

struct Interval {
    std::uint64_t begin;
    std::uint64_t count;
};

Interval suffix_interval(Mask prefix, int candidates, int remaining, const Table& choose) {
    int start = 0;
    std::uint64_t rank = 0;
    for (; prefix; prefix &= prefix - 1) {
        const int position = low(prefix);
        rank += choose[candidates - start][remaining] - choose[candidates - position][remaining];
        start = position + 1;
        --remaining;
    }
    return {rank, choose[candidates - start][remaining]};
}

int verify(std::FILE* file, int period, int later, int cap, const Mask* demand, Mask anchor,
           int mode, int terminal, Mask witness, double seconds, std::uint64_t* stats) {
    stats[0] = stats[1] = 0;
    if (width(anchor) > cap) {
        return terminal == 0 && std::fgetc(file) == EOF && !std::ferror(file) ? 0 : -2;
    }
    const auto deadline = std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    const auto sites = ordered_sites(period, later, demand, anchor, mode);
    const int candidates = static_cast<int>(sites.size());
    const int omit = period - cap;
    const auto choose = binomial(period);
    const auto all_supports = choose[candidates][omit];
    const Mask site_bits = bit(candidates) - 1;
    const Mask origin_bits = bit(period - 1) - 1;
    std::array<Graph, maximum + 1> levels{};
    levels[0].fill(later == 64 ? ~Mask{0} : bit(later) - 1);
    Mask last = 0;
    Mask record[2];
    for (;;) {
        const auto bytes = std::fread(record, 1, sizeof(record), file);
        if (!bytes && std::feof(file)) {
            break;
        }
        if (bytes != sizeof(record) || std::ferror(file)) {
            return -2;
        }
        if ((stats[1] & 1023) == 0 && std::clock() >= deadline) {
            return -1;
        }
        const Mask prefix = record[0];
        const Mask deficient = record[1];
        if (!prefix || (prefix & ~site_bits) || width(prefix) > omit ||
            !deficient || (deficient & ~origin_bits)) {
            return -2;
        }
        const auto interval = suffix_interval(prefix, candidates, omit, choose);
        if (interval.begin != stats[0] || !interval.count || interval.count > all_supports - stats[0]) {
            return -3;
        }
        // Rebuild every adjacency from literal shifts. Prefixes often share
        // earlier exclusions, so keep the graphs for the last record's path.
        const Mask changed = last ^ prefix;
        if (!changed) {
            return -3;
        }
        const Mask shared_bits = bit(low(changed)) - 1;
        int depth = width(prefix & shared_bits);
        for (Mask rest = prefix & ~shared_bits; rest; rest &= rest - 1) {
            const auto& allows = sites[low(rest)].allows;
            for (int origin = 0; origin < period - 1; ++origin) {
                levels[depth + 1][origin] = levels[depth][origin] & allows[origin];
            }
            ++depth;
        }
        Mask neighbors = 0;
        for (Mask rows = deficient; rows; rows &= rows - 1) {
            neighbors |= levels[depth][low(rows)];
        }
        if (width(neighbors) >= width(deficient)) {
            return -4;
        }
        last = prefix;
        stats[0] += interval.count;
        ++stats[1];
    }
    if (terminal == 0 && stats[0] != all_supports) {
        return -3;
    }
    if (terminal == 1) {
        if ((witness & ~site_bits) || width(witness) != omit) {
            return -2;
        }
        const auto interval = suffix_interval(witness, candidates, omit, choose);
        if (interval.begin != stats[0] || interval.count != 1) {
            return -3;
        }
        Mask physical = 0;
        for (Mask rest = witness; rest; rest &= rest - 1) {
            physical |= bit(sites[low(rest)].address);
        }
        stats[2] = physical;
    }
    return 0;
}
}  // namespace

extern "C" int check_cover(int period, int later, int cap, const Mask* demand, Mask anchor,
                           int mode, int terminal, Mask witness, double seconds,
                           std::uint64_t* stats, const char* path) {
    if (period < 2 || period > maximum || later < period - 1 || later > 64 ||
        cap < 0 || cap > period || terminal < -1 || terminal > 1) {
        return -2;
    }
    auto* file = std::fopen(path, "rb");
    if (!file) {
        return -2;
    }
    const int code = verify(file, period, later, cap, demand, anchor, mode, terminal, witness,
                            seconds, stats);
    return std::fclose(file) == 0 ? code : -2;
}
