#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>

namespace {
using Bits = std::uint64_t;

int count(Bits value) {
    return __builtin_popcountll(value);
}

class Orbit {
public:
    Orbit(int length, int labels, const Bits* residues)
        : length(length), labels(labels), rotated(labels), sizes(labels),
          pair_minima(labels * labels), triple_minima(labels * labels * labels, -1) {
        const Bits full = (Bits{1} << length) - 1;
        for (int label = 0; label < labels; ++label) {
            sizes[label] = count(residues[label]);
            for (int shift = 0; shift < length; ++shift) {
                rotated[label][shift] = ((residues[label] << shift) |
                    (residues[label] >> (length - shift))) & full;
            }
        }
        for (int a = 0; a < labels; ++a) {
            for (int b = a + 1; b < labels; ++b) {
                int best = length;
                for (int shift = 1; shift < length; ++shift) {
                    best = std::min(best, count(rotated[a][0] | rotated[b][shift]));
                }
                pair_minima[a * labels + b] = best;
            }
        }
    }

    int pair_min(int a, int b) const {
        return pair_minima[a * labels + b];
    }

    int triple_min(int a, int b, int c) {
        auto& stored = triple_minima[(a * labels + b) * labels + c];
        if (stored >= 0) {
            return stored;
        }
        const int lower = std::max({pair_min(a, b), pair_min(a, c), pair_min(b, c)});
        int best = length;
        for (int s = 1; s < length && best > lower; ++s) {
            const Bits ab = rotated[a][0] | rotated[b][s];
            if (count(ab) >= best) {
                continue;
            }
            for (int t = 1; t < length && best > lower; ++t) {
                if (t != s) {
                    best = std::min(best, count(ab | rotated[c][t]));
                }
            }
        }
        return stored = best;
    }

    int quartet(const int* chosen, int budget, int* origins) {
        int omitted = 3;
        int strongest = -1;
        for (int skip = 0; skip < 4; ++skip) {
            const auto group = triangle(chosen, skip);
            const int minimum = triple_min(group[0], group[1], group[2]);
            if (minimum > budget) {
                return -1;
            }
            if (minimum > strongest) {
                strongest = minimum;
                omitted = skip;
            }
        }
        const auto group = triangle(chosen, omitted);
        const auto [a, b, c] = group;
        const int d = chosen[omitted];
        for (int s = 1; s < length; ++s) {
            const Bits ab = rotated[a][0] | rotated[b][s];
            if (count(ab) > budget) {
                continue;
            }
            for (int t = 1; t < length; ++t) {
                if (t == s) {
                    continue;
                }
                const Bits abc = ab | rotated[c][t];
                const int used = count(abc);
                if (used > budget) {
                    continue;
                }
                const bool room = used + sizes[d] <= budget;
                for (int u = 1; u < length; ++u) {
                    if (u == s || u == t || (!room && count(abc | rotated[d][u]) > budget)) {
                        continue;
                    }
                    const std::array<int, 3> other_origins = {0, s, t};
                    for (int i = 0, j = 0; i < 4; ++i) {
                        origins[i] = i == omitted ? u : other_origins[j++];
                    }
                    const int anchor = origins[0];
                    for (int i = 0; i < 4; ++i) {
                        origins[i] = (origins[i] - anchor + length) % length;
                    }
                    return count(abc | rotated[d][u]);
                }
            }
        }
        return -1;
    }

private:
    static std::array<int, 3> triangle(const int* chosen, int omit) {
        std::array<int, 3> group{};
        for (int i = 0, j = 0; i < 4; ++i) {
            if (i != omit) {
                group[j++] = chosen[i];
            }
        }
        return group;
    }

    const int length;
    const int labels;
    std::vector<std::array<Bits, 63>> rotated;
    std::vector<int> sizes;
    std::vector<int> pair_minima;
    std::vector<std::int8_t> triple_minima;
};
}

extern "C" {
void* orbit_new(int length, int labels, const Bits* residues) {
    return new Orbit(length, labels, residues);
}

void orbit_delete(void* handle) {
    delete static_cast<Orbit*>(handle);
}

int orbit_pair(void* handle, int a, int b) {
    return static_cast<Orbit*>(handle)->pair_min(a, b);
}

int orbit_triple(void* handle, int a, int b, int c) {
    return static_cast<Orbit*>(handle)->triple_min(a, b, c);
}

int orbit_quartet(void* handle, const int* labels, int budget, int* origins) {
    return static_cast<Orbit*>(handle)->quartet(labels, budget, origins);
}
}
