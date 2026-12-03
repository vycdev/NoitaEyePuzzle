#include "hall.hpp"

#include <cassert>
#include <iostream>

int main() {
    int cells = 0;
    int infeasible = 0;
    for (int ca = 1; ca <= 3; ++ca)
    for (int cb = 1; cb <= 3; ++cb)
    for (int cc = 1; cc <= 3; ++cc)
    for (int d0 = 1; d0 <= 7; ++d0)
    for (int d1 = 1; d1 <= 7; ++d1)
    for (int d2 = 1; d2 <= 7; ++d2)
    for (int d3 = 1; d3 <= 7; ++d3) {
        const std::vector<int> quota = {ca, cb, cc};
        Domains original{};
        original[0] = Domain(d0);
        original[1] = Domain(d1);
        original[2] = Domain(d2);
        original[3] = Domain(d3);
        Domains brute{};
        bool witnessed = false;
        for (int a = 0; a < 3; ++a)
        for (int b = 0; b < 3; ++b)
        for (int c = 0; c < 3; ++c)
        for (int d = 0; d < 3; ++d) {
            const std::array<int, 4> key{a, b, c, d};
            std::array<int, 3> used{};
            bool valid = true;
            for (int glyph = 0; glyph < 4; ++glyph) {
                const int value = key[glyph];
                if (!original[glyph].test(value) || ++used[value] > quota[value]) {
                    valid = false;
                    break;
                }
            }
            if (!valid) continue;
            witnessed = true;
            for (int glyph = 0; glyph < 4; ++glyph) brute[glyph].set(key[glyph]);
        }
        Domains native = original;
        bool changed = false;
        assert(hall::supported(native, quota, changed) == witnessed);
        assert(hall::slots_feasible(original, quota) == witnessed);
        if (witnessed) {
            assert(native == brute && changed == (native != original));
        } else {
            ++infeasible;
        }
        ++cells;
    }
    std::cout << "{\"graphs\":" << cells << ",\"infeasible\":" << infeasible << "}\n";
}
