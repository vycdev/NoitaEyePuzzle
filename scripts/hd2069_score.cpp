// Test access to the exact scorer using the same prefix construction as the solver.
#include <time.h>

#include "hd2069_prefix.hpp"
#include "nd2059_fixed_scorer.hpp"

extern "C" {

void* hd_score_create(int cards, int readers, int bodies, int word, const int* bounds,
                      const int* glyphs, const int* pull, int site, int horizon) {
    const hd2069::Prefix prefix(bounds, glyphs, bodies, horizon);
    return new nd_score::Scorer(cards, readers, bodies, word, 1, prefix.bounds.data(),
                                prefix.glyphs.data(), pull, site);
}

void hd_score_destroy(void* handle) {
    delete static_cast<nd_score::Scorer*>(handle);
}

int hd_score(void* handle, const uint8_t* deck, int mode) {
    auto& scorer = *static_cast<nd_score::Scorer*>(handle);
    return (mode == 0 ? scorer.cold(deck) : mode == 1 ? scorer.base(deck)
                                                    : scorer.alternative(deck)).score;
}

double hd_sweep(void* handle, uint8_t* deck, int cards, int repeats, int* minimum) {
    timespec start{}, finish{};
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &start);
    for (int rep = 0; rep < repeats; ++rep) {
        const int initial = hd_score(handle, deck, 1);
        *minimum = initial;
        for (int i = 0; i + 1 < cards; ++i) {
            for (int j = i + 1; j < cards; ++j) {
                std::swap(deck[i], deck[j]);
                *minimum = std::min(*minimum, hd_score(handle, deck, 2));
                std::swap(deck[i], deck[j]);
            }
        }
    }
    clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &finish);
    return finish.tv_sec - start.tv_sec + 1e-9 * (finish.tv_nsec - start.tv_nsec);
}

}  // extern "C"
