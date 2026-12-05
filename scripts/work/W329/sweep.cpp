// Reuse the pinned word expansion and forward-position decoder. Scan only the
// three changed bodies; the Python driver caches every unchanged family.
#include "search.cpp"

extern "C" int sweep329(const int* ciphertext, const int* namings, int map_count,
                        int family, int shift, const int* word, double cpu_cap,
                        unsigned char* depths, unsigned char* warmups) {
    const std::clock_t start = std::clock();
    int deck[cards], pulls[letters * cards], forward[letters * cards];
    expand932(word, 1, 0, deck, pulls);
    for (int letter = 0; letter < letters; ++letter) {
        for (int site = 0; site < cards; ++site) {
            int previous = pulls[letter * cards + site];
            forward[letter * cards + previous] = site;
        }
    }
    int row = 0;
    signed char plaintext[136];
    for (int name = 0; name < map_count; ++name) {
        for (int origin : {0, shift}) {
            if (double(std::clock() - start) / CLOCKS_PER_SEC >= cpu_cap) {
                return row;
            }
            int sites[cards];
            for (int i = 0; i < cards; ++i) {
                int label = namings[name * cards + deck[(i + origin) % cards]];
                sites[label] = i;
            }
            int offset = 0;
            for (int b = 0; b < 3; ++b) {
                int length = lens[3 * family + b];
                bool passes = true;
                for (int t = 0; t < 4; ++t) {
                    int site = sites[ciphertext[offset + t]];
                    passes &= bank[(site + cards - t) % cards] >= 0;
                }
                warmups[3 * row + b] = passes;
                depths[3 * row + b] = decode_body(ciphertext + offset, length, sites,
                                                   forward, plaintext);
                offset += length;
            }
            ++row;
        }
    }
    return row;
}
