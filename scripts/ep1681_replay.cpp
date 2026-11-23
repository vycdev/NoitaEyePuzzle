// Independent forward replay of each full reading in a one-row practice pool.
#include <algorithm>
#include <array>
#include <cstdint>

extern "C" int ep1681_replay(
        int n, int a, int bodies, const int* lengths,
        const std::uint8_t* reset, const std::uint8_t* advances,
        const std::uint8_t* sites, const std::uint8_t* cipher, const std::uint8_t* known,
        const std::uint8_t* changed_rows, const std::uint8_t* replacements,
        const std::uint8_t* readings, int count) {
    using Deck = std::array<std::uint8_t, 29>;
    using Rows = std::array<Deck, 29>;
    auto permutation = [n](const std::uint8_t* row) {
        Deck sorted{};
        std::copy_n(row, n, sorted.begin());
        std::sort(sorted.begin(), sorted.begin() + n);
        for (int i = 0; i < n; ++i) if (sorted[i] != i) return false;
        return true;
    };
    if (!permutation(reset)) return -1;
    auto rotate = [n](const std::uint8_t* row, Deck& out) {
        for (int i = 0; i < n; ++i) out[i] = row[i] + 1 == n ? 0 : row[i] + 1;
    };
    Rows pulls{};
    for (int row = 0; row < a; ++row) {
        const auto* values = advances + row * n;
        if (!permutation(values)) return -1;
        for (int i = 0, moved = 0; i < n; ++i)
            if (values[i] != i && ++moved > 4) return -1;
        rotate(values, pulls[row]);
    }
    for (int candidate = 0; candidate < count; ++candidate) {
        Rows steps = pulls;
        const int changed = changed_rows[candidate];
        if (changed != 255) {
            const auto* row = replacements + candidate * n;
            if (changed >= a || !permutation(row)) return -1;
            for (int i = 0, moved = 0; i < n; ++i)
                if (row[i] != i && ++moved > 4) return -1;
            rotate(row, steps[changed]);
        }
        int at = 0;
        for (int body = 0; body < bodies; ++body) {
            Deck deck{};
            std::copy_n(reset, n, deck.begin());
            for (int i = 0; i < lengths[body]; ++i, ++at) {
                const int x = *readings++;
                if (x >= a || (known[at] != 255 && known[at] != x)
                        || deck[sites[x]] != cipher[at]) return candidate * bodies + body;
                Deck next{};
                for (int k = 0; k < n; ++k) next[k] = deck[steps[x][k]];
                deck = next;
            }
        }
    }
    return count * bodies;
}
