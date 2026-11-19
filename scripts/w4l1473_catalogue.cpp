// Export the rows admitted by the pinned native L1249 implementation.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
using std::min;
using std::max;
#include "mb1405_moves.h"

int main() {
    constexpr int n = 29;
    MoveDomains<uint64_t> moves;
    moves.build(n, 2);
    std::array<uint64_t, n> masks;
    masks.fill((uint64_t(1) << n) - 1);
    moves.sync(1, masks.data(), true);
    unsigned count = 0;
    moves.visit_rows(1, [&](MoveRow row) {
        for (int i = 0; i < n; ++i) std::cout << row[i] << (i + 1 == n ? '\n' : ' ');
        ++count;
        return false;
    });
    return count == moves.universe && count == moves.count(1) ? 0 : 1;
}
