#pragma once

#include <utility>

namespace pr2058 {

using Pair = std::pair<int, int>;

template<int Cards, int Readers, int Bodies>
class Peel {
    using Replay = dh2050::Replay<Cards, Readers, Bodies>;
    using Ranking = ew2057::Ranking<Cards, Readers, Bodies>;
public:
    using Deck = dh2050::Slots<Cards>;
    static constexpr int Swaps = Cards * (Cards - 1) / 2;
    const std::vector<typename Replay::Cell>& cells;
    const Deck& push;
    int space;

    struct Step {
        Pair positions;
        int depth;
        int rank;
    };
    struct State {
        Deck deck;
        int depth;
        std::vector<Step> path;
    };
    struct Result {
        State state;
        const char* stop;
        int rankings = 0;
        int replays = 0;
    };

    auto read(const Deck& deck) const {
        Deck inverse{};
        for (int p = 0; p < Cards; ++p) inverse[deck[p]] = p;
        return ec2055::replay<Cards, Readers, Bodies>(cells, inverse, push, space, false);
    }

    template<class Expired>
    Ranking rank(const Deck& deck, Expired&& expired) const {
        return ew2057::rank<Cards, Readers, Bodies>(cells, deck, push, space, expired);
    }

    static std::vector<Pair> ordered_swaps(const Ranking& ranking) {
        // Use the step 2057 integer representation of normalized votes.
        const int direct_sum = std::accumulate(ranking.direct.begin(), ranking.direct.end(), 0);
        Deck scores{};
        for (int p = 0; p < Cards; ++p)
            scores[p] = std::max(1, 2 * ranking.ties) * ranking.direct[p]
                      + direct_sum * ranking.endpoints[p];
        std::vector<Pair> pairs;
        pairs.reserve(Swaps);
        for (int a = 0; a < Cards; ++a)
            for (int b = a + 1; b < Cards; ++b) pairs.emplace_back(a, b);
        const auto score = [&](Pair p) { return scores[p.first] + scores[p.second]; };
        std::stable_sort(pairs.begin(), pairs.end(), [&](Pair a, Pair b) { return score(a) > score(b); });
        return pairs;
    }

    static bool better(const State& a, const State& b) {
        if (a.depth != b.depth) return a.depth > b.depth;
        return std::lexicographical_compare(a.path.begin(), a.path.end(), b.path.begin(), b.path.end(),
            [](const Step& x, const Step& y) { return x.positions < y.positions; });
    }

    template<class Expired>
    Result run(const Deck& initial, int k, int beam, int limit, Expired&& expired) const {
        const int complete = static_cast<int>(cells.size());
        Result result{{initial, read(initial).depth, {}}, "swap-cap"};
        if (result.state.depth == complete) {
            result.stop = "complete";
            return result;
        }
        std::vector<State> frontier{result.state};
        k = std::min(k, Swaps);
        for (int level = 0; level < limit; ++level) {
            std::vector<State> next;
            for (const auto& parent : frontier) {
                if (expired()) {
                    result.stop = "time-cap";
                    return result;
                }
                const auto ranking = rank(parent.deck, expired);
                ++result.rankings;
                if (ranking.capped || expired()) {
                    result.stop = "time-cap";
                    return result;
                }
                const auto pairs = ordered_swaps(ranking);
                for (int i = 0; i < k; ++i) {
                    if (expired()) {
                        result.stop = "time-cap";
                        return result;
                    }
                    auto deck = parent.deck;
                    const auto [a, b] = pairs[i];
                    std::swap(deck[a], deck[b]);
                    const int after = read(deck).depth;
                    ++result.replays;
                    if (after <= parent.depth) continue;
                    State child{deck, after, parent.path};
                    child.path.push_back({pairs[i], after, i + 1});
                    next.push_back(std::move(child));
                }
            }
            if (next.empty()) {
                result.stop = "no-improvement";
                return result;
            }
            std::sort(next.begin(), next.end(), better);
            frontier.clear();
            for (auto& child : next) {
                if (std::any_of(frontier.begin(), frontier.end(),
                                [&](const State& saved) { return saved.deck == child.deck; })) continue;
                frontier.push_back(std::move(child));
                if (static_cast<int>(frontier.size()) == beam) break;
            }
            if (better(frontier.front(), result.state)) result.state = frontier.front();
            if (result.state.depth == complete) {
                result.stop = "complete";
                return result;
            }
        }
        return result;
    }
};

}  // namespace pr2058
