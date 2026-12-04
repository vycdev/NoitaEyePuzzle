// Enumerate every anchored support of the requested size and test exact matching.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <utility>
#include <vector>

namespace {

using Mask = std::uint64_t;
constexpr int max_length = 62;

struct Placement {
    Mask uses;
    Mask origin;
};

struct SupportSearch {
    int length;
    std::clock_t deadline;
    std::vector<std::vector<Placement>> placements;
    std::array<Mask, max_length> available{};
    std::array<int, max_length> owner{};
    std::array<int, max_length> order{};
    Mask visited = 0;
    std::uint64_t examined = 0;
    std::uint64_t nonempty = 0;
    int* solution;

    bool augment(int label) {
        Mask choices = available[label] & ~visited;
        while (choices) {
            const int origin = __builtin_ctzll(choices);
            const Mask bit = Mask{1} << origin;
            visited |= bit;
            if (owner[origin] < 0 || augment(owner[origin])) {
                owner[origin] = label;
                return true;
            }
            choices &= ~visited;
        }
        return false;
    }

    bool matches(Mask support) {
        for (int label : order) {
            if (label >= length) {
                break;
            }
            Mask choices = 0;
            for (const auto& entry : placements[label]) {
                if (!(entry.uses & ~support)) {
                    choices |= entry.origin;
                }
            }
            if (!choices) {
                return false;
            }
            available[label] = choices;
        }
        ++nonempty;
        owner.fill(-1);
        for (int label : order) {
            if (label >= length) {
                break;
            }
            visited = 0;
            if (!augment(label)) {
                return false;
            }
        }
        for (int origin = 0; origin < length; ++origin) {
            solution[owner[origin]] = origin;
        }
        return true;
    }

    int complete(Mask support, Mask remaining, int needed) {
        if (needed == 0) {
            if ((examined++ & 255) == 0 && std::clock() >= deadline) {
                --examined;
                return -1;
            }
            return matches(support) ? 1 : 0;
        }
        while (__builtin_popcountll(remaining) >= needed) {
            const Mask lowest = remaining & (Mask{0} - remaining);
            remaining ^= lowest;
            const int result = complete(support | lowest, remaining, needed - 1);
            if (result != 0) {
                return result;
            }
        }
        return 0;
    }
};

}  // namespace

extern "C" int enumerate_supports(int length, int ceiling, int anchor, const Mask* residues,
                                  double seconds, int* origins, std::uint64_t* stats) {
    if (!(1 <= length && length <= max_length && 0 <= anchor && anchor < length &&
          0 <= ceiling && ceiling <= length)) {
        return -2;
    }
    stats[0] = stats[1] = 0;
    const Mask fixed = residues[anchor];
    const int needed = ceiling - __builtin_popcountll(fixed);
    if (needed < 0) {
        return 0;
    }
    const Mask mask = (Mask{1} << length) - 1;
    SupportSearch search{length, std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC),
                         std::vector<std::vector<Placement>>(length)};
    search.solution = origins;
    for (int label = 0; label < max_length; ++label) {
        search.order[label] = label;
    }
    for (int label = 0; label < length; ++label) {
        const int low = label == anchor ? 0 : 1;
        const int high = label == anchor ? 1 : length;
        for (int origin = low; origin < high; ++origin) {
            const Mask shifted = ((residues[label] << origin) |
                                  (residues[label] >> (length - origin))) & mask;
            if (__builtin_popcountll(shifted | fixed) <= ceiling) {
                search.placements[label].push_back({shifted, Mask{1} << origin});
            }
        }
    }
    std::stable_sort(search.order.begin(), search.order.begin() + length, [&](int left, int right) {
        const auto key = [&](int label) {
            return std::pair{search.placements[label].size(), -__builtin_popcountll(residues[label])};
        };
        return key(left) < key(right);
    });
    const int result = search.complete(fixed, mask & ~fixed, needed);
    stats[0] = search.examined;
    stats[1] = search.nonempty;
    return result;
}
