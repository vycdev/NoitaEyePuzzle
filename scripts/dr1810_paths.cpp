// Exact one-card paths after relaxing the unknown interior reader bank.
#include <algorithm>
#include <cstdint>
#include <vector>

namespace {
using Mask = __uint128_t;

Mask bit(int r) { return Mask(1) << r; }

Mask image(Mask input, const std::vector<Mask>& row) {
    Mask result = 0;
    while (input) {
        uint64_t low = uint64_t(input);
        int p = low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(uint64_t(input >> 64));
        result |= row[p];
        input &= input - 1;
    }
    return result;
}

void store(Mask value, uint64_t* result, int p) {
    result[2 * p] = uint64_t(value);
    result[2 * p + 1] = uint64_t(value >> 64);
}
}

extern "C" void dr_paths(int n, int span, int unread_only, const uint8_t* push0, uint64_t* same_out,
                         uint64_t* different_out, uint64_t* fork_same_out,
                         uint64_t* fork_different_out) {
    const Mask all = bit(n) - 1;
    std::vector<Mask> same(span), different(span);
    std::vector<Mask> fork_same(span * span), fork_different(span * span);
    for (int d = 0; d < n; ++d) {
        // Sites 0 and d are in the bank. A legal interior reader can be
        // either of those sites, but cannot be a cyclic neighbor of either.
        if (d == 1 || d == n - 1) continue;
        Mask excluded = bit(1) | bit(n - 1) | bit((d + 1) % n) | bit((d + n - 1) % n);
        std::vector<Mask> forward(n), backward(n);
        for (int r = 0; r < n; ++r) {
            if (excluded & bit(r)) continue;
            for (int p = 0; p < n; ++p) {
                if (unread_only && p == r) continue;
                int q = (push0[(p + n - r) % n] + r) % n;
                forward[p] |= bit(q);
                backward[q] |= bit(p);
            }
        }

        // Same ray: the first read and move are fixed, then every interior
        // glyph differs from the first. Gap 1 has no intervening update.
        Mask reached = bit(push0[0]);
        for (int g = 1; g < span; ++g) {
            if (reached & bit(d)) same[g] |= bit(d);
            if (reached & (all ^ bit(d))) different[g] |= bit(d);
            reached = image(reached, forward);
        }

        // Fork: initial positions are identified at the shared pre-read
        // deck. Compare preimages from the end observations on both arms.
        std::vector<Mask> a(span), b(span), b_other(span);
        a[0] = bit(0);
        b[0] = bit(d);
        b_other[0] = all ^ bit(d);
        for (int g = 1; g < span; ++g) {
            a[g] = image(a[g-1], backward);
            b[g] = image(b[g-1], backward);
            b_other[g] = image(b_other[g-1], backward);
        }
        for (int g = 0; g < span; ++g) {
            for (int h = 0; h < span; ++h) {
                int pos = g * span + h;
                if (a[g] & b[h]) fork_same[pos] |= bit(d);
                if (a[g] & b_other[h]) fork_different[pos] |= bit(d);
            }
        }
    }
    for (int g = 0; g < span; ++g) {
        store(same[g], same_out, g);
        store(different[g], different_out, g);
    }
    for (int pos = 0; pos < span * span; ++pos) {
        store(fork_same[pos], fork_same_out, pos);
        store(fork_different[pos], fork_different_out, pos);
    }
}
