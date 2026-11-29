// Rank one full replay with the supplied move and space site.
#pragma once

#define EC2055_TOY
#include "ec2055_probe.hpp"
#undef EC2055_TOY

namespace ew2057 {

template<int Cards, int Readers, int Bodies>
struct Ranking {
    ec2055::Failure<Cards, Readers, Bodies> miss;
    dh2050::Slots<Cards> order{}, direct{}, endpoints{};
    int best = 0, ties = 0, trials = 0;
    bool capped = false;
};

template<int Cards, int Readers, int Bodies, class Expired>
Ranking<Cards, Readers, Bodies> rank(
    const std::vector<typename dh2050::Replay<Cards, Readers, Bodies>::Cell>& cells,
    const dh2050::Slots<Cards>& reset, const dh2050::Slots<Cards>& push, int space,
    Expired&& expired
) {
    Ranking<Cards, Readers, Bodies> result;
    std::iota(result.order.begin(), result.order.end(), 0);
    dh2050::Slots<Cards> at{};
    for (int p = 0; p < Cards; ++p) at[reset[p]] = p;
    const auto read = [&] { return ec2055::replay<Cards, Readers, Bodies>(cells, at, push, space, false); };
    auto& miss = result.miss;
    miss = read();
    result.best = miss.depth;
    if (miss.origin < 0) return result;

    for (int p : miss.recent) if (p >= 0) result.direct[p] = 1;
    for (int p : miss.neighbors) if (p >= 0) result.direct[p] += 2;
    result.direct[miss.origin] += 4;

    for (int p = 0; p < Cards - 1; ++p) {
        if (expired()) {
            result.capped = true;
            break;
        }
        for (int q = p + 1; q < Cards; ++q) {
            std::swap(at[reset[p]], at[reset[q]]);
            const int depth = read().depth;
            std::swap(at[reset[p]], at[reset[q]]);
            ++result.trials;
            if (depth < result.best || depth < miss.depth + 2) continue;
            if (depth > result.best) {
                result.best = depth;
                result.endpoints.fill(0);
                result.ties = 0;
            }
            ++result.ties;
            ++result.endpoints[p];
            ++result.endpoints[q];
        }
    }
    if (result.capped) {
        result.best = miss.depth;
        result.ties = 0;
        result.endpoints.fill(0);
    }

    // Depth mass cancels for a single branch. Cross-multiply the two
    // normalized vectors so exact ties retain ascending position order.
    const int sum = std::accumulate(result.direct.begin(), result.direct.end(), 0);
    auto score = [&](int p) {
        return std::max(1, 2 * result.ties) * result.direct[p] + sum * result.endpoints[p];
    };
    std::stable_sort(result.order.begin(), result.order.end(), [&](int p, int q) {
        return score(p) > score(q);
    });
    return result;
}

}  // namespace ew2057
