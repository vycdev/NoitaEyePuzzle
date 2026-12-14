// Independent physical scorer. Input observations are in clock order.
// No inverse lookup, modular shift table, selected advance or reader output.
#include <algorithm>
#include <cstdint>
#include <numeric>
#include <functional>

extern "C" void recount(const uint8_t* obs, const int* stop, int clocks,
                        const uint8_t* decks, int n, int* result) {
    for (int i=0; i<n; ++i) {
        const auto* base = decks + 83*i;
        int best = 0;
        for (int step=1; step<=82; ++step) {
            uint8_t deck[83];
            int counts[83] = {};
            std::copy_n(base,83,deck);
            int k = 0;
            for (int t=0; t<clocks; ++t) {
                if (t) std::rotate(deck,deck+step,deck+83);
                while (k<stop[t]) {
                    auto pos = std::find(deck,deck+83,obs[k++]);
                    if (pos == deck+83) { result[i] = -1; return; }
                    ++counts[pos-deck];
                }
            }
            std::sort(counts,counts+83,std::greater<int>());
            best = std::max(best,std::accumulate(counts,counts+27,0));
        }
        result[i]=best;
    }
}
