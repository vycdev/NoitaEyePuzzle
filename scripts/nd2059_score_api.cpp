// Expose the supplied-site build to the independent Python recount.
#include "nd2059_fixed_scorer.hpp"

extern "C" {
void* nd_create(int n, int k, int bodies, int word, const int* bounds, const int* glyphs,
                const int* move, int space) {
    return new nd_score::Scorer(n, k, bodies, word, 1, bounds, glyphs, move, space);
}
void nd_destroy(void* handle) { delete static_cast<nd_score::Scorer*>(handle); }
int nd_score_deck(void* handle, const uint8_t* deck, int mode) {
    auto& scorer = *static_cast<nd_score::Scorer*>(handle);
    return (mode == 0 ? scorer.cold(deck) : mode == 1 ? scorer.base(deck)
                                                    : scorer.alternative(deck)).score;
}
}
