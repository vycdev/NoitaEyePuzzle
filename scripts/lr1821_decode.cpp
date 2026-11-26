#include <array>
#include <cstdint>

namespace {
constexpr int cards = 83;
constexpr int letters = 27;

using Deck = std::array<int, cards>;
struct Move {
    std::array<int, 4> from{}, to{};
    int size = 0;
};

int shifted(int site, int clock) {
    const int index = site + clock;
    return index < cards ? index : index - cards;
}

void advance(const Move& move, int& clock, Deck& deck, Deck& positions) {
    clock = shifted(clock, 1);
    std::array<int, 4> moved{};
    for (int i = 0; i < move.size; ++i)
        moved[i] = deck[shifted(move.from[i], clock)];
    for (int i = 0; i < move.size; ++i) {
        const int destination = shifted(move.to[i], clock);
        deck[destination] = moved[i];
        positions[moved[i]] = destination;
    }
}
}  // namespace

// Known reads anchor the prefix by transposing conflicting glyphs locally.
// After the cut each move is exact, and a read at a non-reader site ends that message.
extern "C" int lr1821_decode(const int* boundaries, const int* cuts, const int* sites,
                            const int* crib, const int* ciphertext, const int* reset,
                            const int* rows, std::int8_t* suffix, int* corrections) {
    Deck initial{}, reading{};
    reading.fill(-1);
    for (int i = 0; i < cards; ++i) initial[reset[i]] = i;
    std::array<Move, letters> moves{};
    for (int row = 0; row < letters; ++row) {
        reading[sites[row]] = row;
        auto& move = moves[row];
        for (int to = 0; to < cards; ++to) {
            const int from = rows[row * cards + to];
            if (from == to) continue;
            if (move.size == 4) return -1;
            move.from[move.size] = from;
            move.to[move.size++] = to;
        }
    }
    for (int m = 0; m < 9; ++m) {
        Deck deck{}, positions = initial;
        for (int i = 0; i < cards; ++i) deck[i] = reset[i];
        int clock = 0;
        corrections[m] = 0;
        for (int t = boundaries[m]; t < cuts[m]; ++t) {
            const int letter = crib[t];
            const int glyph = ciphertext[t];
            const int site = shifted(sites[letter], clock);
            const int current = positions[glyph];
            if (current != site) {
                const int displaced = deck[site];
                deck[current] = displaced;
                deck[site] = glyph;
                positions[displaced] = current;
                positions[glyph] = site;
                ++corrections[m];
            }
            advance(moves[letter], clock, deck, positions);
        }
        int t = cuts[m];
        for (; t < boundaries[m + 1]; ++t) {
            const int site = (positions[ciphertext[t]] - clock + cards) % cards;
            const int letter = reading[site];
            if (letter < 0) break;
            suffix[t] = static_cast<std::int8_t>(letter);
            advance(moves[letter], clock, deck, positions);
        }
        for (; t < boundaries[m + 1]; ++t) suffix[t] = -1;
    }
    return 0;
}
