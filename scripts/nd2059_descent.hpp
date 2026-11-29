// Whole-message descent and the first-break comparison on practice decks.
#pragma once

namespace nd2059 {

template<int Cards>
class FixedScore {
    nd_score::Scorer scorer;

public:
    using Deck = dh2050::Slots<Cards>;

    FixedScore(int readers, int bodies, int word, const int* bounds, const int* glyphs,
               const int* pull, int space)
        : scorer(Cards, readers, bodies, word, 1, bounds, glyphs, pull, space) {}

    int operator()(const Deck& deck, int mode = 0) {
        nd_score::Chart input{};
        std::copy(deck.begin(), deck.end(), input.begin());
        const auto grade = mode == 0 ? scorer.cold(input.data())
                         : mode == 1 ? scorer.base(input.data()) : scorer.alternative(input.data());
        if (grade.score < 0) throw std::runtime_error("supplied site has no legal reader bank");
        return grade.score;
    }
};

template<int Cards>
struct Stage {
    using Deck = dh2050::Slots<Cards>;
    struct Step {
        pr2058::Pair pair;
        int score, depth, rank;
    };
    Deck deck;
    int initial_score, initial_depth;
    const char* stop = "time-cap";
    std::vector<Step> path{};
    int evaluations = 0, rankings = 0, looks = 0;
};

template<int Cards, int Readers, int Bodies, class Expired>
Stage<Cards> descend(const pr2058::Peel<Cards, Readers, Bodies>& peel, FixedScore<Cards>& score,
                     const typename FixedScore<Cards>::Deck& start, int max_sideways, Expired expired) {
    using Pair = pr2058::Pair;
    using Deck = dh2050::Slots<Cards>;
    int best = score(start, 1), sideways = 0;
    Stage<Cards> out{start, best, peel.read(start).depth};
    std::set<Deck> seen{start};
    while (best > 0 && !expired()) {
        int next_score = best;
        std::vector<Pair> choices;
        for (int a = 0; a < Cards - 1; ++a) {
            if (expired()) return out;
            for (int b = a + 1; b < Cards; ++b) {
                auto trial = out.deck;
                std::swap(trial[a], trial[b]);
                const int value = score(trial, 2);
                ++out.evaluations;
                if (value > next_score ||
                    (value == best && (sideways == max_sideways || seen.contains(trial)))) continue;
                if (value < next_score) {
                    choices.clear();
                    next_score = value;
                }
                choices.emplace_back(a, b);
            }
        }
        if (choices.empty()) {
            out.stop = sideways == max_sideways ? "sideways-cap" : "local-minimum";
            return out;
        }
        auto [a, b] = choices.front();
        int rank = 0;  // Votes are unnecessary when the best eligible score is unique.
        if (choices.size() > 1) {
            const auto votes = peel.rank(out.deck, expired);
            ++out.rankings;
            if (votes.capped || expired()) return out;
            const auto ordered = peel.ordered_swaps(votes);
            const auto selected = std::find_if(ordered.begin(), ordered.end(), [&](Pair pair) {
                return std::binary_search(choices.begin(), choices.end(), pair);
            });
            std::tie(a, b) = *selected;
            rank = static_cast<int>(selected - ordered.begin()) + 1;
        }
        if (expired()) return out;
        if (next_score < best) {
            sideways = 0;
            seen.clear();
        } else {
            ++sideways;
        }
        std::swap(out.deck[a], out.deck[b]);
        seen.insert(out.deck);
        best = score(out.deck, 1);
        if (best != next_score) throw std::runtime_error("incremental score disagrees with full replay");
        out.path.push_back({{a, b}, best, peel.read(out.deck).depth, rank});
    }
    if (best == 0) out.stop = "score-zero";
    return out;
}

template<int Cards, int Readers, int Bodies, class Expired>
Stage<Cards> lookahead(const pr2058::Peel<Cards, Readers, Bodies>& peel, FixedScore<Cards>& score,
                       const typename FixedScore<Cards>::Deck& start, int k, int limit, Expired expired) {
    using Deck = dh2050::Slots<Cards>;
    using Step = typename Stage<Cards>::Step;
    int depth = peel.read(start).depth;
    const int complete = static_cast<int>(peel.cells.size());
    Stage<Cards> out{start, score(start), depth};
    const auto menu = [&](const Deck& deck) {
        ++out.rankings;
        const auto votes = peel.rank(deck, expired);
        if (votes.capped || expired()) return std::vector<pr2058::Pair>{};
        auto ordered = peel.ordered_swaps(votes);
        ordered.resize(std::min(k, static_cast<int>(ordered.size())));
        return ordered;
    };
    while (depth < complete && static_cast<int>(out.path.size()) < limit) {
        const auto first_menu = menu(out.deck);
        if (first_menu.empty()) return out;
        auto selected = out.deck;
        std::vector<Step> path;
        int maximum = depth;
        const auto consider = [&](const Deck& deck, std::vector<Step> route) {
            const int after = route.back().depth;
            if (after > maximum || (after == maximum && after > depth && route.size() < path.size())) {
                selected = deck;
                maximum = after;
                path = std::move(route);
            }
        };
        for (int i = 0; i < static_cast<int>(first_menu.size()); ++i) {
            if (expired()) return out;
            const auto [a, b] = first_menu[i];
            auto middle = out.deck;
            std::swap(middle[a], middle[b]);
            const int middle_depth = peel.read(middle).depth;
            ++out.looks;
            const Step first{{a, b}, -1, middle_depth, i + 1};
            consider(middle, {first});
            if (middle_depth == complete || static_cast<int>(out.path.size()) + 2 > limit) continue;
            const auto second_menu = menu(middle);
            if (second_menu.empty()) return out;
            for (int j = 0; j < static_cast<int>(second_menu.size()); ++j) {
                const auto [c, d] = second_menu[j];
                auto final = middle;
                std::swap(final[c], final[d]);
                const int end_depth = peel.read(final).depth;
                ++out.looks;
                consider(final, {first, {{c, d}, -1, end_depth, j + 1}});
            }
        }
        if (expired()) return out;
        if (path.empty()) {
            out.stop = "no-depth-improvement";
            return out;
        }
        for (auto step : path) {
            const auto [a, b] = step.pair;
            std::swap(out.deck[a], out.deck[b]);
            step.score = score(out.deck);
            out.path.push_back(step);
        }
        if (selected != out.deck) throw std::runtime_error("lookahead path deck mismatch");
        depth = maximum;
    }
    out.stop = depth == complete ? "complete" : "swap-cap";
    return out;
}
}  // namespace nd2059
