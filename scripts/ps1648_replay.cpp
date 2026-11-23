// Re-encrypt each distinct one-row practice reading using the full forward deck.
#include <algorithm>
#include <array>
#include <cstdint>

namespace {
constexpr int cards = 29;
constexpr int letters = 27;
using Deck = std::array<std::uint8_t, cards>;
using Rows = std::array<Deck, letters>;

bool permutation(const Deck& values) {
    Deck sorted = values;
    std::sort(sorted.begin(), sorted.end());
    for (int i = 0; i < cards; ++i) {
        if (sorted[i] != i) return false;
    }
    return true;
}
}

extern "C" int ps1648_replay(
        const std::uint8_t* reset, const std::uint8_t* advances,
        const std::uint8_t* sites, const std::uint8_t* cipher,
        const std::uint8_t* fixed, const std::uint8_t* known,
        const int* lengths, int weak, const std::uint8_t* changed_rows,
        const std::uint8_t* replacements, const std::uint8_t* readings, int count) {
    Deck initial;
    std::copy_n(reset, cards, initial.begin());
    if (!permutation(initial)) return -1;
    Rows pulls;
    for (int x = 0; x < letters; ++x) {
        std::copy_n(advances + x * cards, cards, pulls[x].begin());
        if (!permutation(pulls[x])) return -1;
    }
    for (int candidate = 0; candidate < count; ++candidate) {
        Rows steps = pulls;
        const int changed = changed_rows[candidate];
        if (changed != 255) {
            if (changed >= letters) return -1;
            Deck row;
            std::copy_n(replacements + candidate * cards, cards, row.begin());
            if (!permutation(row)) return -1;
            int width = 0;
            for (int k = 0; k < cards; ++k) width += row[k] != k;
            if (width > 4) return -1;
            steps[changed] = row;
        }
        for (auto& row : steps) {
            for (auto& source : row) source = (source + 1) % cards;
        }
        int at = 0;
        for (int body = 0; body < 9; ++body) {
            Deck deck = initial;
            const auto* text = body == weak ? readings + candidate * lengths[weak] : fixed + at;
            for (int i = 0; i < lengths[body]; ++i, ++at) {
                const auto x = text[i];
                if (x >= letters || (known[at] != 255 && known[at] != x)
                        || deck[sites[x]] != cipher[at]) return candidate * 9 + body;
                Deck next;
                const auto& step = steps[x];
                for (int k = 0; k < cards; ++k) next[k] = deck[step[k]];
                deck = next;
            }
        }
    }
    return count * 9;
}
