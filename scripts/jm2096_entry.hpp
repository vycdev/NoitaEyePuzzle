#pragma once

// Two-component search over the synthetic deck and the second mover.
#include "tr2087_escape.hpp"
#include "tr2087_naming.hpp"

namespace jm_job {
using sm2092::Input;
using sm2092::Timer;
using Peel = pr2058::Peel<N, Letters, Lines>;

struct State {
    Deck deck, move;  // Physical deck and the second mover's push.
    int score = sm2092::NoScore;
};

bool better(const State& a, const State& b) {
    return std::tie(a.score, a.move, a.deck) < std::tie(b.score, b.move, b.deck);
}

struct Totals {
    uint64_t deck_scores = 0, move_scores = 0;
    int deck_swaps = 0, move_steps = 0, kick_count = 0;
};

class SearchPair {
    const Input& in;
    const Packet& packet;
    const Timer& timer;
    decltype(HoleReplay::chronological(nullptr, nullptr)) chronological;
    Peel peel;
    std::mt19937_64 rng;
    Totals trials;
    State best;
    int epoch = 0;

    template<class Expired>
    State repair(State state, int kicks, Expired expired, bool shadow = false) {
        const auto p1 = inverse(in.space_push), p2 = inverse(state.move);
        tr2087::Score score(N, Letters, Lines, in.word, in.bounds.data(), in.glyphs.data(),
                           p1.data(), in.space, p2.data(), shadow ? -1 : in.extra);
        if (!score.legal) throw std::runtime_error("illegal deck-repair start");
        state.score = score(state.deck);
        const auto descend = [&](const Deck& deck) {
            return nd2059::descend(peel, score, deck, 20, expired);
        };
        const auto accept = [&](const auto& branch) {
            state.deck = branch.deck;
            state.score = branch.path.empty() ? branch.initial_score : branch.path.back().score;
            trials.deck_swaps += branch.path.size();
        };
        const auto first = descend(state.deck);
        trials.deck_scores += first.evaluations;
        accept(first);
        dh2050::Slots<N> order{};
        bool ranked = false;
        std::uniform_int_distribution<int> kick_size(2, 4), pick(0, 23), other(0, 22);
        for (int kick = 0; kick < kicks && state.score && !expired(); ++kick) {
            if (!ranked) {
                const auto votes = peel.rank(state.deck, expired);
                if (votes.capped || expired()) break;
                order = votes.order;
                ranked = true;
            }
            auto start = state.deck;
            for (int i = 0, count = kick_size(rng); i < count; ++i) {
                const int a = pick(rng), b = other(rng);
                std::swap(start[order[a]], start[order[b + (b >= a)]]);
            }
            ++trials.kick_count;
            const auto branch = descend(start);
            trials.deck_scores += branch.evaluations;
            if (expired()) break;
            const int value = branch.path.empty() ? branch.initial_score : branch.path.back().score;
            if (value <= state.score) {
                ranked = branch.deck == state.deck;
                accept(branch);
            }
        }
        if (state.score != score(state.deck)) throw std::runtime_error("deck repair mismatch");
        return state;
    }

    template<class Expired>
    State move_down(State state, int sweeps, Expired expired) {
        const auto candidate = jm2096::descend(in, state.deck, {state.move, state.score, 0},
                                               sweeps, expired, trials.move_scores, trials.move_steps);
        return {state.deck, candidate.push, candidate.score};
    }

    void trace(const char* tag, const State& state) const {
        std::cout << tag << ' ' << epoch << ' ' << state.score << ' ' << timer.cpu();
        for (int value : state.deck) std::cout << ' ' << value;
        for (int value : state.move) std::cout << ' ' << value;
        std::cout << '\n';
    }

    void offer(const char* tag, const State& state) {
        if (!better(state, best)) return;
        best = state;
        trace(tag, state);
    }

    static void keep(std::vector<State>& batch, size_t count) {
        std::sort(batch.begin(), batch.end(), better);
        batch.erase(std::unique(batch.begin(), batch.end(), [](const State& a, const State& b) {
            return a.deck == b.deck && a.move == b.move;
        }), batch.end());
        if (batch.size() > count) batch.resize(count);
    }

    template<class Expired>
    std::vector<State> starts(const Deck& deck, Expired expired, int rotation) {
        Timer seed_timer = timer;
        seed_timer.budget = std::min(timer.budget, timer.cpu() + 3);
        Input variant = in;
        variant.seed += 1100009ULL * rotation;
        std::vector<State> batch;
        auto add = [&](const auto& pools, int per_width) {
            for (int size = 4; size <= 12; ++size) {
                auto rows = pools[size];
                std::sort(rows.begin(), rows.end(), sm2092::better);
                for (size_t i = 0; i < std::min(rows.size(), size_t(per_width)); ++i)
                    batch.push_back({deck, rows[i].push, rows[i].score});
            }
        };
        add(sm2092::seeds(variant, deck, 'S', 0, seed_timer), 1);
        if (!expired()) add(sm2092::seeds(variant, deck, 'R', 0, seed_timer), 1);
        return batch;
    }

    State move_kick(State state) {
        // Keep some destinations while scrambling a few assignments on the same
        // support. Width can change again on the next exact downhill sweep.
        std::vector<int> active;
        for (int p = 0; p < N; ++p)
            if (state.move[p] != p) active.push_back(p);
        std::uniform_int_distribution<size_t> pick(0, active.size() - 1);
        for (int i = 0; i < 4; ++i) {
            const int a = active[pick(rng)], b = active[pick(rng)];
            if (a == b || state.move[a] == b || state.move[b] == a) continue;
            std::swap(state.move[a], state.move[b]);
            if (in.anchor(state.move[in.wrap(in.extra - 1)])) std::swap(state.move[a], state.move[b]);
        }
        state.score = in.value(state.deck, state.move);
        return state;
    }

public:
    SearchPair(const Input& input, const Packet& body, const Timer& clock, const Deck& deck)
        : in(input), packet(body), timer(clock),
          chronological(HoleReplay::chronological(body.glyphs.data(), body.bounds.data())),
          peel(chronological, in.space_push, in.space),
          rng(in.seed), best{deck, identity()} {}

    void fixed(const Deck& deck, int width) {
        const auto move = sm2092::random_move(in, width, rng);
        State start{deck, move, in.value(deck, move)};
        offer("fixed-seed", start);
        const auto expired = [&] { return timer.expired(); };
        offer("fixed-repair", repair(start, std::numeric_limits<int>::max(), expired));
    }

    void joint(const Deck& deck) {
        // Leave time for the very first fallback seed even on a tiny diagnostic cap.
        const auto expired = [&] { return timer.expired(); };
        Deck shadow = deck;
        std::vector<State> queue;
        for (epoch = 0; !expired() && best.score != 0; ++epoch) {
            if (epoch == 1 || epoch % 4 == 2) {
                const double limit = timer.cpu() + (epoch == 1 ? 6 : 12);
                shadow = repair({epoch == 1 ? deck : shadow, identity()}, epoch == 1 ? 4 : 16, [&] {
                    return expired() || timer.cpu() >= limit;
                }, true).deck;
            }
            const Deck cold = epoch % 4 == 0 ? deck : epoch % 4 == 1 || epoch % 4 == 2 ? shadow : best.deck;
            auto seeds = starts(cold, expired, epoch);
            if (best.score != sm2092::NoScore) {
                seeds.push_back(best);
                seeds.push_back(move_kick(best));
            }
            for (const auto& seed : seeds) offer("seed", seed);
            keep(seeds, epoch == 0 ? 18 : 12);
            if (best.score == 0 || expired()) break;
            for (auto& state : seeds) {
                state = move_down(state, epoch == 0 ? 4 : 6, expired);
                offer("move", state);
                if (best.score == 0 || expired()) break;
            }
            queue.insert(queue.end(), seeds.begin(), seeds.end());
            keep(queue, 12);
            if (best.score == 0 || expired()) break;

            std::vector<State> survivors;
            int branch = 0;
            for (auto state : queue) {
                const int rank = branch++;
                const int rounds = rank < 4 ? 4 : 1;
                for (int j = 0; j < rounds && state.score && !expired(); ++j) {
                    const int previous = state.score;
                    const double limit = timer.cpu() + (rank < 4 ? 5 : 2);
                    state = repair(state, rank < 4 ? 4 : 0, [&] {
                        return expired() || timer.cpu() >= limit;
                    });
                    offer("deck", state);
                    state = move_down(state, 8, expired);
                    offer("move", state);
                    if (state.score >= previous) break;
                }
                survivors.push_back(state);
                if (best.score == 0 || expired()) break;
            }
            queue = std::move(survivors);
            keep(queue, 6);
            if (best.score == 0 || expired()) break;
            // Frozen independent kicks at the incumbent between seed batches.
            const double limit = timer.cpu() + 12;
            offer("deck-kick", repair(best, 24, [&] { return expired() || timer.cpu() >= limit; }));
        }
    }

    void finish() {
        trace("final", best);
        if (best.score == 0) {
            const auto p1 = inverse(in.space_push), p2 = inverse(best.move);
            tr2087::Score score(N, Letters, Lines, in.word, in.bounds.data(), in.glyphs.data(),
                               p1.data(), in.space, p2.data(), in.extra);
            std::vector<int> path;
            if (score(best.deck, 0, &path) != 0) throw std::runtime_error("joint result does not replay");
            tr_name(packet, path, score.complete_bank(path), in.seed, [&] { return timer.expired(); });
        }
        std::cout << "totals " << trials.deck_scores << ' ' << trials.move_scores << ' '
                  << trials.deck_swaps << ' ' << trials.move_steps << ' ' << trials.kick_count << '\n';
        std::cout << "cpu " << timer.cpu() << '\n';
    }
};
} // namespace jm_job
