#include <algorithm>
#include <array>

namespace {
constexpr int cards = 83;
constexpr int alphabet = 27;
using Move = std::array<int, cards>;
using Key = std::array<Move, alphabet>;

// Suffix credit is the contiguous legal read from each supplied prefix.
// Prefix hits are counted independently, even after the first disagreement.
int score(const int* glyphs, const int* known, const int* lengths, int messages,
          const int* reset, const int* read_at, const Key& rows) {
    int prefix_hits = 0;
    int hidden_hits = 0;
    int offset = 0;
    for (int message = 0; message < messages; ++message) {
        Move positions;
        for (int site = 0; site < cards; ++site) positions[reset[site]] = site;
        bool clean = true;
        for (int t = 0; t < lengths[message]; ++t) {
            int observed = read_at[positions[glyphs[offset + t]]];
            int letter = known[offset + t];
            if (letter < 0) {
                if (!clean || observed < 0) break;
                letter = observed;
                ++hidden_hits;
            } else if (letter == observed) {
                ++prefix_hits;
            } else {
                clean = false;
            }
            for (int& site : positions) site = rows[letter][site];
        }
        offset += lengths[message];
    }
    return 1028 * prefix_hits + hidden_hits;
}

Move push_of(const int* row) {
    Move push;
    for (int site = 0; site < cards; ++site) push[(row[site] + 1) % cards] = site;
    return push;
}
}

extern "C" void b83_scores(const int* glyphs, const int* known, const int* lengths, int messages,
                           const int* reset, const int* readers, const int* base, const int* counts,
                           const int* menus, int* scores) {
    Key rows;
    Move read_at;
    read_at.fill(-1);
    for (int x = 0; x < alphabet; ++x) {
        read_at[readers[x]] = x;
        rows[x] = push_of(base + x * cards);
    }
    for (int x = 0; x < alphabet; ++x) {
        const Move original = rows[x];
        for (int i = 0; i < counts[x]; ++i) {
            rows[x] = push_of(menus);
            *scores++ = score(glyphs, known, lengths, messages, reset, read_at.data(), rows);
            menus += cards;
        }
        rows[x] = original;
    }
}
