// Independently decide support by removing origins when read sites are excluded.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <vector>

namespace {

using Bits = std::uint64_t;
constexpr int capacity = 62;
using Domains = std::array<Bits, capacity>;

struct BranchSearch {
    int length;
    std::clock_t deadline;
    int* origins;
    std::array<Domains, capacity> excluded_domains{};
    std::vector<int> free_sites;
    std::uint64_t nodes = 0;
    std::uint64_t empty = 0;
    std::uint64_t match_calls = 0;
    std::uint64_t assignment_nodes = 0;

    int place(const Domains& domains, Bits pending, Bits occupied) {
        if ((assignment_nodes++ & 255) == 0 && std::clock() >= deadline) {
            return -1;
        }
        if (!pending) {
            return 1;
        }
        int label = -1;
        Bits choices = 0;
        int best = length + 1;
        for (Bits scan = pending; scan; scan &= scan - 1) {
            const int candidate = __builtin_ctzll(scan);
            const Bits available = domains[candidate] & ~occupied;
            const int size = __builtin_popcountll(available);
            if (!size) {
                return 0;
            }
            if (size < best) {
                best = size;
                label = candidate;
                choices = available;
            }
        }
        pending ^= Bits{1} << label;
        for (; choices; choices &= choices - 1) {
            const int origin = __builtin_ctzll(choices);
            const int result = place(domains, pending, occupied | (Bits{1} << origin));
            if (result != 0) {
                origins[label] = origin;
                return result;
            }
        }
        return 0;
    }

    bool remove(Domains& domains, int site) {
        for (int label = 0; label < length; ++label) {
            domains[label] &= ~excluded_domains[site][label];
            if (!domains[label]) {
                ++empty;
                return false;
            }
        }
        return true;
    }

    int branch(int index, int need, const Domains& domains) {
        if ((nodes++ & 255) == 0 && std::clock() >= deadline) {
            return -1;
        }
        const int remaining = static_cast<int>(free_sites.size()) - index;
        if (!need || need == remaining) {
            Domains final = domains;
            if (!need) {
                for (int i = index; i < static_cast<int>(free_sites.size()); ++i) {
                    if (!remove(final, free_sites[i])) {
                        return 0;
                    }
                }
            }
            ++match_calls;
            return place(final, (Bits{1} << length) - 1, 0);
        }
        Domains without = domains;
        if (remove(without, free_sites[index])) {
            const int result = branch(index + 1, need, without);
            if (result != 0) {
                return result;
            }
        }
        return branch(index + 1, need - 1, domains);
    }
};

}  // namespace

extern "C" int branch_supports(int length, int ceiling, int anchor, const Bits* residues,
                               double seconds, int* origins, std::uint64_t* stats) {
    if (!(1 <= length && length <= capacity && 0 <= anchor && anchor < length &&
          0 <= ceiling && ceiling <= length)) {
        return -2;
    }
    const Bits fixed = residues[anchor];
    const int need = ceiling - __builtin_popcountll(fixed);
    std::fill(stats, stats + 4, 0);
    if (need < 0) {
        return 0;
    }
    BranchSearch search{length, std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC), origins};
    Domains domains{};
    for (int label = 0; label < length; ++label) {
        for (int origin = 0; origin < length; ++origin) {
            if ((label == anchor) != (origin == 0)) {
                continue;
            }
            Bits used = 0;
            for (Bits scan = residues[label]; scan; scan &= scan - 1) {
                const int site = (__builtin_ctzll(scan) + origin) % length;
                used |= Bits{1} << site;
            }
            if (__builtin_popcountll(fixed | used) > ceiling) {
                continue;
            }
            domains[label] |= Bits{1} << origin;
            for (Bits scan = used & ~fixed; scan; scan &= scan - 1) {
                search.excluded_domains[__builtin_ctzll(scan)][label] |= Bits{1} << origin;
            }
        }
        if (!domains[label]) {
            stats[1] = 1;
            return 0;
        }
    }
    std::array<int, capacity> impact{};
    for (int site = 0; site < length; ++site) {
        if (!(fixed & (Bits{1} << site))) {
            search.free_sites.push_back(site);
            for (int label = 0; label < length; ++label) {
                impact[site] += __builtin_popcountll(search.excluded_domains[site][label]);
            }
        }
    }
    std::stable_sort(search.free_sites.begin(), search.free_sites.end(),
                     [&](int first, int second) { return impact[first] > impact[second]; });
    const int result = search.branch(0, need, domains);
    stats[0] = search.nodes;
    stats[1] = search.empty;
    stats[2] = search.match_calls;
    stats[3] = search.assignment_nodes;
    return result;
}
