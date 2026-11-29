// Small native interface for no-search grades and independent replay checks.
#include "tq2094_scorer.hpp"

extern "C" {
void* tq_create(int n, int readers, int bodies, int space, const int* bounds,
                const int* glyphs, const int* move, int weight, int count, const int* pairs) {
    auto* scorer = new nd_score::Scorer(n, readers, bodies, 20, 1, bounds, glyphs, move, space);
    std::vector<tq2094::Pair> links;
    for (int i = 0; i < count; ++i) links.emplace_back(pairs[2 * i], pairs[2 * i + 1]);
    scorer->set_ties(weight, links);
    return scorer;
}

int tq_score(void* handle, const uint8_t* deck, int mode) {
    auto& scorer = *static_cast<nd_score::Scorer*>(handle);
    if (mode == 0) return scorer.cold(deck).score;
    if (mode == 1) return scorer.base(deck).score;
    return scorer.alternative(deck).score;
}

void tq_destroy(void* handle) { delete static_cast<nd_score::Scorer*>(handle); }
}
