// Literal modular placement and an exact partition of the impossible origin tuples.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>

namespace {
using Mask = std::uint64_t;
constexpr int max_arity = 5;

struct Orbits {
    int period;
    std::vector<std::vector<Mask>> shifted;

    Orbits(int period, int count, const std::uint8_t* presence)
        : period(period), shifted(count, std::vector<Mask>(period)) {
        for (int label = 0; label < count; ++label) {
            for (int tick = 0; tick < period; ++tick) {
                if (!presence[label * period + tick]) {
                    continue;
                }
                for (int origin = 0; origin < period; ++origin) {
                    shifted[label][origin] |= Mask{1} << ((tick + origin) % period);
                }
            }
        }
    }

    bool visit(const int* order, int arity, int ceiling, int depth, Mask used,
               Mask sites, std::uint64_t* blocked) const {
        if (__builtin_popcountll(sites) > ceiling) {
            if (blocked != nullptr) {
                ++blocked[depth - 1];
            }
            return false;
        }
        if (depth == arity) {
            return true;
        }
        for (int origin = period - 1; origin >= 1; --origin) {
            const Mask bit = Mask{1} << origin;
            if (!(used & bit) &&
                visit(order, arity, ceiling, depth + 1, used | bit,
                      sites | shifted[order[depth]][origin], blocked)) {
                return true;
            }
        }
        return false;
    }

    bool fits(const int* labels, int arity, int ceiling, bool opposite,
              std::uint64_t* blocked) const {
        std::array<int, max_arity> order{};
        std::copy_n(labels, arity, order.begin());
        if (opposite) {
            // Anchor the largest label, independent of the width-ranked primary pass.
            std::reverse(order.begin(), order.begin() + arity);
        } else {
            std::sort(order.begin(), order.begin() + arity, [&](int a, int b) {
                const int width_a = __builtin_popcountll(shifted[a][0]);
                const int width_b = __builtin_popcountll(shifted[b][0]);
                return width_a != width_b ? width_a > width_b : a > b;
            });
        }
        return visit(order.data(), arity, ceiling, 1, 1, shifted[order[0]][0], blocked);
    }
};
}  // namespace

extern "C" {
Orbits* literal_new(int period, int count, const std::uint8_t* presence) {
    return new Orbits(period, count, presence);
}

void literal_delete(Orbits* layout) {
    delete layout;
}

int literal_fits(const Orbits* layout, const int* labels, int arity, int ceiling,
                 int opposite, std::uint64_t* blocked) {
    return layout->fits(labels, arity, ceiling, opposite != 0, blocked);
}
}
