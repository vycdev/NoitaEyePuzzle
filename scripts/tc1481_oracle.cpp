// Exhaustive physical L1249 consistency oracle for two letters, seven cards.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <vector>

constexpr int cards = 7;
using Deck = std::array<int, cards>;
using Row = std::vector<int>;
using Rows = std::vector<Row>;

struct Names {
    Deck glyph_of_card, card_of_glyph;
    Names() {
        glyph_of_card.fill(-1);
        card_of_glyph.fill(-1);
    }
    bool bind(int card, int glyph) {
        if (glyph_of_card[card] != -1) return glyph_of_card[card] == glyph;
        if (card_of_glyph[glyph] != -1) return false;
        glyph_of_card[card] = glyph;
        card_of_glyph[glyph] = card;
        return true;
    }
};

bool consistent(const Rows& cipher, const Rows& fixed, const std::array<int, 2>& readers,
                const std::array<Deck, 2>& moves, const Deck& reset,
                size_t message, size_t time, Deck current, const Names& names) {
    if (message == cipher.size()) return true;
    if (time == cipher[message].size())
        return consistent(cipher, fixed, readers, moves, reset, message + 1, 0, reset, names);
    for (int a = 0; a < 2; ++a) {
        if (fixed[message][time] != -1 && fixed[message][time] != a) continue;
        Names next_names = names;
        if (!next_names.bind(current[readers[a]], cipher[message][time])) continue;
        Deck next;
        for (int s = 0; s < cards; ++s) next[moves[a][(s + 1) % cards]] = current[s];
        if (consistent(cipher, fixed, readers, moves, reset, message, time + 1, next, next_names))
            return true;
    }
    return false;
}

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    std::ifstream input(argv[1]);
    Deck identity;
    std::iota(identity.begin(), identity.end(), 0);
    std::vector<Deck> catalogue;
    Deck perm = identity;
    do {
        int moved = 0;
        bool involution = true;
        for (int s = 0; s < cards; ++s) {
            moved += s != perm[s];
            involution &= perm[perm[s]] == s;
        }
        if (moved == 0 || moved == 3 || (moved == 4 && involution)) catalogue.push_back(perm);
    } while (std::next_permutation(perm.begin(), perm.end()));
    if (catalogue.size() != 176) return 1;
    int count;
    if (!(input >> count)) return 2;
    std::cout << "{\"catalogue\":" << catalogue.size() << ",\"rows\":[";
    for (int k = 0; k < count; ++k) {
        int messages;
        input >> messages;
        Rows cipher(messages), fixed(messages);
        for (int b = 0; b < messages; ++b) {
            int length;
            input >> length;
            cipher[b].resize(length);
            fixed[b].resize(length);
            for (int& glyph : cipher[b]) input >> glyph;
            for (int& letter : fixed[b]) input >> letter;
        }
        bool witness = false;
        uint64_t visited = 0;
        for (int r = 1; r < cards && !witness; ++r) {
            for (const Deck& x : catalogue) {
                for (const Deck& y : catalogue) {
                    ++visited;
                    if (consistent(cipher, fixed, {0, r}, {x, y}, identity, 0, 0, identity, Names())) {
                        witness = true;
                        break;
                    }
                }
                if (witness) break;
            }
        }
        if (k != 0) std::cout << ',';
        std::cout << "{\"verdict\":\"" << (witness ? "NOT REFUTED" : "REFUTED")
                  << "\",\"keys_visited\":" << visited << '}';
    }
    std::cout << "]}\n";
}
