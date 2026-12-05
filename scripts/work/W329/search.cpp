#include "../../naming951_engine.cpp"
#include <ctime>

namespace {
constexpr int cards = 83;
constexpr int letters = 27;
constexpr int bodies = 9;
constexpr int packet_size = 1027;

int decode_body(const int* ciphertext, int length, const int* initial_sites,
                const int* actions, signed char* plaintext) {
    std::array<int, cards> positions;
    std::copy_n(initial_sites, cards, positions.begin());
    int rolling_sum = 0;
    for (int t = 0; t < length; ++t) {
        int reader = bank[positions[ciphertext[t]]];
        if (reader < 0) {
            return t;
        }
        int letter = (reader - rolling_sum % letters + letters) % letters;
        plaintext[t] = letter;
        rolling_sum += letter + 1;

        if (t < 3) {
            for (int& position : positions) {
                position = (position + cards - 1) % cards;
            }
        } else {
            int delayed = plaintext[t - 3];
            const int* action = actions + delayed * cards;
            for (int& position : positions) {
                position = action[position];
            }
            rolling_sum -= delayed + 1;
        }
    }
    return length;
}
}

// Every output row is a naming/origin pair. Return only fully processed rows.
extern "C" int warmups329(const int* ciphertext, const int* namings, int map_count,
                           const int* origins, int origin_count, const int* word,
                           double cpu_cap, unsigned char* depths,
                           unsigned char* warmups, signed char* plaintext) {
    const std::clock_t start = std::clock();
    int deck[cards], pulls[letters * cards], actions[letters * cards];
    expand932(word, 1, 0, deck, pulls);
    for (int letter = 0; letter < letters; ++letter) {
        for (int next = 0; next < cards; ++next) {
            int previous = pulls[letter * cards + next];
            actions[letter * cards + previous] = next;
        }
    }
    int row = 0;
    for (int name = 0; name < map_count; ++name) {
        for (int o = 0; o < origin_count; ++o) {
            if (double(std::clock() - start) / CLOCKS_PER_SEC >= cpu_cap) {
                return row;
            }
            int initial_sites[cards];
            for (int site = 0; site < cards; ++site) {
                int label = namings[name * cards + deck[(site + origins[o]) % cards]];
                initial_sites[label] = site;
            }
            for (int body = 0; body < bodies; ++body) {
                int offset = offs[body];
                bool passes = true;
                for (int t = 0; t < 4; ++t) {
                    int site = initial_sites[ciphertext[offset + t]];
                    passes &= bank[(site + cards - t) % cards] >= 0;
                }
                warmups[row * bodies + body] = passes;
                depths[row * bodies + body] = decode_body(
                    ciphertext + offset, lens[body], initial_sites, actions,
                    plaintext + row * packet_size + offset);
            }
            ++row;
        }
    }
    return row;
}
