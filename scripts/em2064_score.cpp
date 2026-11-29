// Score supplied-space Separator keys and their transposition neighborhoods.
#if EM2064_ARCHIVED
#include "nd2059_fixed_scorer.hpp"
#else
#include "em2064_scorer.hpp"
#endif
#include "em2064_bank.hpp"
#include <time.h>

namespace {
using nd_score::Chart;
using nd_score::Scorer;

double seconds(clockid_t clock) {
    timespec now{};
    clock_gettime(clock, &now);
    return now.tv_sec + 1e-9 * now.tv_nsec;
}

struct Packet {
    int cards, readers, bodies, word, space;
    std::vector<int> bounds, glyphs;

    bool legal_width(const int* move) const {
        if (cards != 83) return true;
        int width = 0;
        for (int p = 0; p < cards; ++p) width += (move[p] != p);
        return width >= 2 && width <= 35;
    }

    Scorer scorer(const int* move) const {
        return Scorer(cards, readers, bodies, word, 1, bounds.data(), glyphs.data(), move, space);
    }

    int score(const uint8_t* deck, const int* move) const {
        return legal_width(move) ? scorer(move).cold(deck).score : -1;
    }
};
}

extern "C" {
// Keep the step 2062 packet interface for the independent literal audit.
void* md_create(int cards, int readers, int bodies, int word, int space,
                const int* bounds, const int* glyphs) {
    return new Packet{cards, readers, bodies, word, space, {bounds, bounds + bodies + 1},
                      {glyphs, glyphs + bounds[bodies]}};
}

void md_destroy(void* handle) { delete static_cast<Packet*>(handle); }

int md_score(void* handle, const uint8_t* deck, const int* move) {
    return static_cast<Packet*>(handle)->score(deck, move);
}

int em_bank(const int* sites, int length, const int* counts, int target) {
    return exact_bank_weight(sites, length, counts, target);
}

// Flags 1 and 4 enumerate left and right compositions. These produce identical
// sets, so the search uses flag 1 only. Flag 2 enumerates starting-deck swaps.
int em_sweep(void* handle, const uint8_t* deck, const int* move, int flags,
             double cpu_end, double awake_end, int* scores) {
    const auto& packet = *static_cast<Packet*>(handle);
    const int n = packet.cards;
    std::array<int, nd_score::MaxCards> trial{}, inverse{};
    std::copy_n(move, n, trial.begin());
    for (int p = 0; p < n; ++p) inverse[move[p]] = p;
    const auto expired = [&] {
        return seconds(CLOCK_PROCESS_CPUTIME_ID) >= cpu_end || seconds(CLOCK_UPTIME_RAW) >= awake_end;
    };
    int done = 0;
    for (int direction : {1, 4}) {
        if (!(flags & direction)) continue;
        for (int a = 0; a < n - 1; ++a) {
            if (expired()) return done;
            for (int b = a + 1; b < n; ++b) {
                const int p = direction == 1 ? inverse[a] : a;
                const int q = direction == 1 ? inverse[b] : b;
                std::swap(trial[p], trial[q]);
                scores[done++] = packet.score(deck, trial.data());
                std::swap(trial[p], trial[q]);
            }
        }
    }
    if (flags & 2) {
        auto scorer = packet.scorer(move);
        scorer.base(deck);
        Chart alternate{};
        std::copy_n(deck, n, alternate.begin());
        const bool legal = packet.legal_width(move);
        for (int a = 0; a < n - 1; ++a) {
            if (expired()) return done;
            for (int b = a + 1; b < n; ++b) {
                std::swap(alternate[a], alternate[b]);
                scores[done++] = legal ? scorer.alternative(alternate.data()).score : -1;
                std::swap(alternate[a], alternate[b]);
            }
        }
    }
    return done;
}

int md_sweep(void* handle, const uint8_t* deck, const int* move, int joint,
             double cpu_end, double awake_end, int* scores) {
    return em_sweep(handle, deck, move, joint ? 3 : 1, cpu_end, awake_end, scores);
}
}
