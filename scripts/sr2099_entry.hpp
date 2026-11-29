// Scramble-restart search for synthetic two-mover sheets.
#include "sr2099_k24.hpp"

namespace jm_job {
using sm2092::Input;
using sm2092::Timer;

constexpr double RestartCPU = 7;
constexpr double ShadowCPU = 6;
constexpr int SeedsPerArm = 3;
constexpr int EliteCount = 3;
constexpr int Sweeps = 3;

struct State {
    Deck deck, move;
    int score = sm2092::NoScore;
};

bool better(const State& a, const State& b) {
    return std::tie(a.score, a.move, a.deck) < std::tie(b.score, b.move, b.deck);
}

class SearchPair {
    const Input& in;
    Packet& packet;
    const Timer& timer;
    const Deck original;
    std::mt19937_64 rng;
    std::set<Deck> cache;
    std::vector<State> elite;
    State best;
    int epoch = 0, steps = 0, hits = 0;
    uint64_t move_scores = 0;

    State repair(const Deck& move, double cap, bool shadow = false) {
        Key key{};
        key.reset = original;
        key.readers[Space] = in.space;
        key.push = in.space_push;
        const double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
        const auto [deck, value] = sr_k24(packet, key, in.seed, start, cap, timer.deadline,
                                         'K', 24, shadow ? -1 : in.extra, inverse(move));
        return {deck, move, value};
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
        trace(tag, best);
    }

    bool expired() const {
        return best.score == 0 || timer.expired() || timer.cpu() >= timer.budget - .02;
    }

    void judge(const Deck& move, const char* tag) {
        if (expired()) return;
        if (cache.contains(move)) {
            ++hits;
            return;
        }
        const double began = timer.cpu();
        const double cap = std::min(RestartCPU, timer.budget - began - .01);
        if (cap <= 0) return;
        const auto state = repair(move, cap);
        cache.insert(move);
        std::cout << "restart " << epoch << ' ' << state.score << ' ' << timer.cpu() - began << ' '
                  << tag;
        for (int p : move) std::cout << ' ' << p;
        std::cout << '\n';
        if (elite.size() < EliteCount || better(state, elite.back())) {
            elite.push_back(state);
            std::sort(elite.begin(), elite.end(), better);
            if (elite.size() > EliteCount) elite.pop_back();
        }
        offer(tag, state);
    }

    std::vector<sm2092::Candidate> starts(const Deck& deck) {
        Input variant = in;
        variant.seed += 1100009ULL * epoch;
        Timer seed_timer = timer;
        seed_timer.budget = std::min(timer.budget, timer.cpu() + 3);
        std::vector<sm2092::Candidate> result;
        for (char arm : {'S', 'R'}) {
            if (expired()) break;
            auto pools = sm2092::seeds(variant, deck, arm, 0, seed_timer);
            std::vector<sm2092::Candidate> stratum;
            for (auto& rows : pools) {
                if (!rows.empty())
                    stratum.push_back(*std::min_element(rows.begin(), rows.end(), sm2092::better));
            }
            std::sort(stratum.begin(), stratum.end(), sm2092::better);
            result.insert(result.end(), stratum.begin(),
                          stratum.begin() + std::min(stratum.size(), size_t(SeedsPerArm)));
        }
        return result;
    }

    Deck kick(Deck move) {
        std::vector<int> active;
        for (int p = 0; p < N; ++p)
            if (move[p] != p) active.push_back(p);
        std::uniform_int_distribution<size_t> pick(0, active.size() - 1);
        for (int i = 0; i < 4; ++i) {
            const int a = active[pick(rng)], b = active[pick(rng)];
            if (a == b || move[a] == b || move[b] == a) continue;
            std::swap(move[a], move[b]);
            if (in.anchor(move[in.wrap(in.extra - 1)])) std::swap(move[a], move[b]);
        }
        return move;
    }

    void walk(const Deck& deck, std::vector<sm2092::Candidate> pool) {
        std::sort(pool.begin(), pool.end(), sm2092::better);
        for (const auto& seed : pool) {
            if (expired()) return;
            judge(seed.push, "seed");
        }
        for (int sweep = 0; sweep < Sweeps; ++sweep) {
            bool changed = false;
            for (auto& current : pool) {
                if (expired()) return;
                auto next = jm2096::descend(in, deck, current, 1, [&] { return expired(); },
                                            move_scores, steps);
                if (next.score >= current.score) continue;
                judge(next.push, "move");
                current = next;
                changed = true;
            }
            if (!changed) break;
        }
    }

public:
    SearchPair(const Input& input, Packet& body, const Timer& clock, const Deck& deck)
        : in(input), packet(body), timer(clock), original(deck), rng(in.seed),
          best{deck, sm2092::identity()} {}

    void fixed(const Deck& deck, int width) {
        const auto move = sm2092::random_move(in, width, rng);
        offer("fixed-seed", {deck, move, in.value(deck, move)});
        const double cap = timer.budget - timer.cpu() - .01;
        if (cap > 0)
            offer("fixed-repair", repair(move, cap));
    }

    void joint(const Deck& deck) {
        Deck shadow = deck;
        for (epoch = 0; !expired(); ++epoch) {
            if (epoch == 1) {
                const double cap = std::min(ShadowCPU, timer.budget - timer.cpu() - .01);
                if (cap > 0) shadow = repair(sm2092::identity(), cap, true).deck;
            }
            const auto retained = elite;
            const auto& anchor = epoch % 3 == 0 || retained.empty() ? deck
                               : epoch % 3 == 1 ? shadow : retained.front().deck;
            auto pool = starts(anchor);
            if (pool.empty() && !expired()) {
                const auto move = sm2092::random_move(in, 4 + epoch % 9, rng);
                pool.push_back({move, in.value(anchor, move), 0});
            }
            walk(anchor, std::move(pool));
            for (const auto& state : retained) {
                if (expired()) break;
                const auto move = kick(state.move);
                walk(state.deck, {{state.move, state.score, 0}, {move, in.value(state.deck, move), 0}});
            }
        }
    }

    void finish() {
        if (best.score == sm2092::NoScore) throw std::runtime_error("no scramble-restart proposal");
        trace("final", best);
        if (best.score == 0) {
            const auto p1 = inverse(in.space_push), p2 = inverse(best.move);
            tr2087::Score score(N, Letters, Lines, in.word, in.bounds.data(), in.glyphs.data(),
                                p1.data(), in.space, p2.data(), in.extra);
            std::vector<int> path;
            if (score(best.deck, 0, &path) != 0)
                throw std::runtime_error("restart result does not replay");
            tr_name(packet, path, score.complete_bank(path), in.seed, [&] { return timer.expired(); });
        }
        std::cout << "restart-totals " << cache.size() << ' ' << hits << ' ' << move_scores
                  << ' ' << steps << '\n';
        std::cout << "cpu " << timer.cpu() << '\n';
    }
};
} // namespace jm_job
