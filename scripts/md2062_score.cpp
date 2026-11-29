// Evaluate both puzzle-key neighborhoods using the archived fixed-space score.
#include "nd2059_fixed_scorer.hpp"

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

    Scorer scorer(const int* move) const {
        return Scorer(cards, readers, bodies, word, 1, bounds.data(), glyphs.data(), move, space);
    }
};
}

extern "C" {
void* md_create(int cards, int readers, int bodies, int word, int space,
                const int* bounds, const int* glyphs) {
    return new Packet{cards, readers, bodies, word, space, {bounds, bounds + bodies + 1},
                      {glyphs, glyphs + bounds[bodies]}};
}

void md_destroy(void* handle) { delete static_cast<Packet*>(handle); }

int md_score(void* handle, const uint8_t* deck, const int* move) {
    return static_cast<Packet*>(handle)->scorer(move).cold(deck).score;
}

// For pull m, swapping values a,b in m is (a b)∘m. Right composition is
// the same set in another order, since m∘t = (m∘t∘m⁻¹)∘m.
int md_sweep(void* handle, const uint8_t* deck, const int* move, int joint,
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
    for (int a = 0; a < n - 1; ++a) {
        if (expired()) return done;
        for (int b = a + 1; b < n; ++b) {
            std::swap(trial[inverse[a]], trial[inverse[b]]);
            scores[done++] = packet.scorer(trial.data()).cold(deck).score;
            std::swap(trial[inverse[a]], trial[inverse[b]]);
        }
    }
    if (joint) {
        auto scorer = packet.scorer(move);
        scorer.base(deck);
        Chart alternate{};
        std::copy_n(deck, n, alternate.begin());
        for (int a = 0; a < n - 1; ++a) {
            if (expired()) return done;
            for (int b = a + 1; b < n; ++b) {
                std::swap(alternate[a], alternate[b]);
                scores[done++] = scorer.alternative(alternate.data()).score;
                std::swap(alternate[a], alternate[b]);
            }
        }
    }
    return done;
}
}
