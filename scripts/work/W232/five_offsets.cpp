// Find injective origins for five labels within a common read-site ceiling.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>

namespace {

using Mask = std::uint64_t;
constexpr int arity = 5;

struct Orbits {
    int length;
    std::vector<std::vector<Mask>> shifted;

    bool place(const std::array<int, arity>& labels, int ceiling, int level, Mask used,
               Mask occupied, std::array<int, arity>& positions) const {
        if (level == arity) {
            return true;
        }
        const auto& row = shifted[labels[level]];
        for (int origin = 1; origin < length; ++origin) {
            const Mask bit = Mask{1} << origin;
            const Mask sites = used | row[origin];
            if (!(occupied & bit) && __builtin_popcountll(sites) <= ceiling) {
                positions[level] = origin;
                if (place(labels, ceiling, level + 1, sites, occupied | bit, positions)) {
                    return true;
                }
            }
        }
        return false;
    }
};

}  // namespace

extern "C" Orbits* new_five_orbits(int length, const Mask* residues) {
    auto* layout = new Orbits{length, std::vector<std::vector<Mask>>(length)};
    const Mask mask = (Mask{1} << length) - 1;
    for (int label = 0; label < length; ++label) {
        for (int shift = 0; shift < length; ++shift) {
            layout->shifted[label].push_back(
                ((residues[label] << shift) | (residues[label] >> (length - shift))) & mask);
        }
    }
    return layout;
}

extern "C" void drop_five_orbits(Orbits* layout) {
    delete layout;
}

extern "C" int place_five(const Orbits* layout, const int* labels, int ceiling, int* origins) {
    std::array<int, arity> order{0, 1, 2, 3, 4};
    std::sort(order.begin(), order.end(), [&](int a, int b) {
        const int left = __builtin_popcountll(layout->shifted[labels[a]][0]);
        const int right = __builtin_popcountll(layout->shifted[labels[b]][0]);
        return left == right ? a < b : left > right;
    });
    std::array<int, arity> sorted{};
    std::array<int, arity> positions{};
    for (int i = 0; i < arity; ++i) {
        sorted[i] = labels[order[i]];
    }
    const Mask fixed = layout->shifted[sorted[0]][0];
    if (__builtin_popcountll(fixed) > ceiling || !layout->place(sorted, ceiling, 1, fixed, 1, positions)) {
        return 0;
    }
    for (int i = 0; i < arity; ++i) {
        origins[order[i]] = positions[i];
    }
    return 1;
}
