#pragma once

// Exact one-card insertion and deletion neighbors of the second move.
namespace jm2096 {
using sm2092::Row;

template<class Offer, class Expired>
void width_neighbors(const sm2092::Input& in, const Row& push, int size, Offer offer, Expired expired) {
    const auto reverse = sm2092::inverse(push, in.n);
    for (int source = 0; source < in.n && !expired(); ++source) {
        const int dest = push[source];
        if (dest == source) continue;
        // Removing one member of a 2-cycle would also fix its partner.
        if (size > sm2092::MinSize && push[dest] != source) {
            auto trial = push;
            trial[reverse[source]] = dest;
            trial[source] = source;
            offer(trial);
        }
        if (size >= sm2092::MaxSize) continue;
        // Every growth by one via a destination swap splits an active edge.
        for (int fresh = 0; fresh < in.n; ++fresh) {
            if (push[fresh] != fresh) continue;
            auto trial = push;
            trial[source] = fresh;
            trial[fresh] = dest;
            offer(trial);
        }
    }
}

template<class Expired>
sm2092::Candidate descend(const sm2092::Input& in, const Row& deck, sm2092::Candidate current,
                           int sweeps, Expired expired, uint64_t& tests, int& changes) {
    const int emitted = in.wrap(in.extra - 1);
    for (int iteration = 0; iteration < sweeps && current.score && !expired(); ++iteration) {
        auto best = current;
        const auto& row = current.push;
        const auto reverse = sm2092::inverse(row, in.n);
        const auto stop = [&] { return best.score == 0 || expired(); };
        const auto offer = [&](const Row& trial) {
            if (in.anchor(trial[emitted]) || best.score == 0) return;
            ++tests;
            const int score = in.value(deck, trial);
            if (score < best.score) best = {trial, score, current.depth};
        };
        width_neighbors(in, row, sm2092::width(row, in.n), offer, stop);
        for (int a = 0; a < in.n - 1 && !stop(); ++a) {
            for (int b = a + 1; b < in.n; ++b) {
                const bool active_a = row[a] != a, active_b = row[b] != b;
                if (!active_a && !active_b) continue;
                auto trial = row;
                if (active_a && active_b) {
                    if (row[a] == b || row[b] == a) continue;
                    std::swap(trial[a], trial[b]);
                } else {
                    const int old = active_a ? a : b, fresh = active_a ? b : a;
                    trial[reverse[old]] = fresh;
                    trial[fresh] = row[old];
                    trial[old] = old;
                }
                offer(trial);
            }
        }
        if (best.score >= current.score) break;
        ++changes;
        current = best;
    }
    return current;
}
} // namespace jm2096
