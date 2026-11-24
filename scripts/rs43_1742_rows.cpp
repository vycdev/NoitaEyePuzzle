// Exhaustive local deck checks for one L1249 move row at a time.
#include <algorithm>
#include <array>
#include <cstdint>

namespace {
constexpr int max_cards = 83;
constexpr int max_letters = 27;
constexpr int max_messages = 9;
constexpr int score_base = 1028;

struct Move {
    std::array<uint8_t, 4> site{}, image{};
    int size = 0;
};

struct Deck {
    std::array<uint8_t, max_cards> cards{}, sites{};
    int offset = 0;

    int physical(int site, int n) const {
        int i = site + offset;
        return i < n ? i : i - n;
    }

    int read_site(int glyph, int n) const {
        int i = sites[glyph] - offset;
        return i >= 0 ? i : i + n;
    }

    void advance(const Move& move, int n) {
        if (++offset == n) offset = 0;
        uint8_t glyphs[4];
        for (int j = 0; j < move.size; ++j)
            glyphs[j] = cards[physical(move.image[j], n)];
        for (int j = 0; j < move.size; ++j) {
            int i = physical(move.site[j], n);
            cards[i] = glyphs[j];
            sites[glyphs[j]] = i;
        }
    }
};

struct Start {
    Deck deck;
    int at;
    int end;
};

class Replay {
public:
    Replay(int n, int a, int count, const int* readers, const int* crib, const int* cipher,
           const int* lengths, const int* reset, const int* incumbent, int suspect)
        : n(n), readers(readers), crib(crib), cipher(cipher), suspect(suspect) {
        lookup.fill(-1);
        for (int x = 0; x < a; ++x) {
            lookup[readers[x]] = x;
            Move& row = moves[x];
            for (int i = 0; i < n; ++i) {
                int j = incumbent[x*n+i];
                if (j == i) continue;
                row.site[row.size] = i;
                row.image[row.size++] = j;
            }
        }
        Deck initial;
        for (int i = 0; i < n; ++i) {
            initial.cards[i] = reset[i];
            initial.sites[reset[i]] = i;
        }
        int begin = 0;
        for (int m = 0; m < count; ++m) {
            Deck deck = initial;
            int end = begin + lengths[m];
            for (int at = begin; at < end; ++at) {
                int x = observe(deck, at, shared);
                if (x < 0 || at + 1 == end) break;
                if (x == suspect) {
                    starts[num_starts++] = {deck, at + 1, end};
                    break;
                }
                deck.advance(moves[x], n);
            }
            begin = end;
        }
    }

    int score(const Move& candidate) const {
        int result = shared;
        for (int m = 0; m < num_starts; ++m) {
            const Start& known = starts[m];
            Deck deck = known.deck;
            deck.advance(candidate, n);
            for (int at = known.at; at < known.end; ++at) {
                int x = observe(deck, at, result);
                if (x < 0 || at + 1 == known.end) break;
                deck.advance(x == suspect ? candidate : moves[x], n);
            }
        }
        return result;
    }

private:
    int observe(const Deck& deck, int at, int& score) const {
        int x = crib[at];
        int site = deck.read_site(cipher[at], n);
        if (x >= 0) {
            if (site == readers[x]) score += score_base;
        } else {
            x = lookup[site];
            if (x >= 0) ++score;
        }
        return x;
    }

    const int n;
    const int* readers;
    const int* crib;
    const int* cipher;
    const int suspect;
    int shared = 0;
    int num_starts = 0;
    std::array<Start, max_messages> starts;
    std::array<int, max_cards> lookup;
    std::array<Move, max_letters> moves;
};

using Mask = unsigned __int128;
} // namespace

extern "C" int rs43_rows(int n, int a, int messages, const int* readers, const int* crib,
                         const int* cipher, const int* lengths, const int* reset,
                         const int* incumbent, int suspect, const uint64_t* domain_low,
                         const uint64_t* domain_high, int capacity, uint8_t* coords,
                         int* scores, int* legal_count) {
    std::array<bool, max_cards> reader{};
    std::array<Mask, max_cards> domains{};
    Mask required = 0;
    for (int x = 0; x < a; ++x) reader[readers[x]] = true;
    for (int i = 0; i < n; ++i) {
        domains[i] = (Mask(domain_high[i]) << 64) | domain_low[i];
        if (!(domains[i] & (Mask(1) << i))) required |= Mask(1) << i;
    }
    const int forbidden = (readers[suspect] + n - 1) % n;
    Replay replay(n, a, messages, readers, crib, cipher, lengths, reset, incumbent, suspect);
    int count = 0;
    *legal_count = 0;
    const auto consider = [&](Move row) {
        int preimage = forbidden;
        for (int i = 0; i < row.size; ++i)
            if (row.image[i] == forbidden) preimage = row.site[i];
        if (reader[preimage]) return;
        ++*legal_count;

        Mask changed = 0;
        for (int i = 0; i < row.size; ++i) {
            if (!(domains[row.site[i]] & (Mask(1) << row.image[i]))) return;
            changed |= Mask(1) << row.site[i];
        }
        if (required & ~changed) return;

        if (count < capacity) {
            auto* target = coords + 8*count;
            std::fill(target, target + 8, n);
            std::copy_n(row.site.begin(), row.size, target);
            std::copy_n(row.image.begin(), row.size, target + 4);
            scores[count] = replay.score(row);
        }
        ++count;
    };

    consider({});
    if (suspect != 0) {
        for (uint8_t x = 0; x < n; ++x)
            for (uint8_t y = x + 1; y < n; ++y)
                for (uint8_t z = y + 1; z < n; ++z) {
                    consider({{x, y, z}, {y, z, x}, 3});
                    consider({{x, y, z}, {z, x, y}, 3});
                    for (uint8_t t = z + 1; t < n; ++t) {
                        consider({{x, y, z, t}, {y, x, t, z}, 4});
                        consider({{x, y, z, t}, {z, t, x, y}, 4});
                        consider({{x, y, z, t}, {t, z, y, x}, 4});
                    }
                }
    }
    return count;
}
