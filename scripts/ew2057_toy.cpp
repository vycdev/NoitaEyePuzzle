#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
#include "dh2050_replay.hpp"
#include "ew2057_probe.hpp"

constexpr int Readers = 4, Bodies = 2, Length = 21;

template<size_t N>
struct Oracle {
    using Deck = std::array<int, N>;
    struct Read { int site, origin; };
    int space;
    Deck push;
    std::vector<int> banks;
    std::array<int, Bodies * Length> glyphs{};

    Oracle(int s, Deck p) : space(s), push(p) {
        const int forbidden = push[(space + N - 1) % N];
        for (int a = 0; a < int(N); ++a)
            for (int b = a + 1; b < int(N); ++b)
                for (int c = b + 1; c < int(N); ++c) {
                    const int mask = (1 << a) | (1 << b) | (1 << c) | (1 << space);
                    if (a == space || b == space || c == space || (mask & (1 << forbidden)))
                        continue;
                    const int next = ((mask << 1) & ((1 << N) - 1)) | (mask >> (N - 1));
                    if (!(mask & next)) banks.push_back(mask);
                }
        assert(!banks.empty());
    }

    template<class T>
    void advance(std::array<T, N>& deck, int site) const {
        std::rotate(deck.begin(), deck.begin() + 1, deck.end());
        if (site == space) {
            const auto saved = deck;
            for (size_t i = 0; i < N; ++i) deck[push[i]] = saved[i];
        }
    }

    void plant(const Deck& reset, int trial) {
        const int mask = banks[(11 * trial + 3) % banks.size()];
        std::vector<int> sites;
        for (int s = 0; s < int(N); ++s) if (mask & (1 << s)) sites.push_back(s);
        for (int b = 0; b < Bodies; ++b) {
            Deck deck = reset;
            for (int t = 0; t < Length; ++t) {
                const int site = sites[(3 * t + t / 4 + b + trial) % Readers];
                glyphs[b * Length + t] = deck[site];
                advance(deck, site);
            }
        }
    }

    // Enumerate all legal banks and keep precisely those consistent with
    // the latest read. Physical rotation and permutation are literal.
    std::vector<Read> walk(const Deck& reset) const {
        auto viable = banks;
        std::array<Deck, Bodies> decks{reset, reset};
        std::vector<Read> prefix;
        for (int t = 0; t < Length; ++t)
            for (int b = 0; b < Bodies; ++b) {
                auto& deck = decks[b];
                const int g = glyphs[b * Length + t];
                const int s = int(std::find(deck.begin(), deck.end(), g) - deck.begin());
                const int origin = int(std::find(reset.begin(), reset.end(), g) - reset.begin());
                prefix.push_back({s, origin});
                std::erase_if(viable, [&](int mask) { return !(mask & (1 << s)); });
                if (viable.empty()) return prefix;
                advance(deck, s);
            }
        return prefix;
    }

    int depth(const std::vector<Read>& prefix) const {
        int required = 1 << space;
        for (const auto& read : prefix) required |= 1 << read.site;
        const bool complete = std::ranges::any_of(banks, [&](int b) { return (b & required) == required; });
        return int(prefix.size()) - !complete;
    }
};

template<int N>
void check() {
    using Replay = dh2050::Replay<N, Readers, Bodies>;
    using Deck = dh2050::Slots<N>;
    const auto unlimited = [] { return false; };
    std::array<int, 3> counts{};
    int scanned = 0;
    for (int trial = 0; trial < 18; ++trial) {
        const int space = (5 * trial) % N;
        Deck reset, push;
        std::iota(push.begin(), push.end(), 0);
        std::swap(push[(space + 3) % N], push[(space + 8) % N]);
        for (int i = 0; i < N; ++i) reset[i] = (3 * i + trial) % N;

        Oracle<N> oracle{space, push};
        oracle.plant(reset, trial);
        constexpr std::array<int, Bodies + 1> bounds{0, Length, 2 * Length};
        const auto cells = Replay::chronological(oracle.glyphs.data(), bounds.data());
        for (int swaps = 0; swaps <= 2; ++swaps) {
            auto corrupt = reset;
            for (int s = 0; s < swaps; ++s) {
                std::swap(corrupt[(trial + 3 * s) % N], corrupt[(trial + 5 + 3 * s) % N]);
            }
            const auto got = ew2057::rank<N, Readers, Bodies>(cells, corrupt, push, space, unlimited);
            const auto prefix = oracle.walk(corrupt);
            const int depth = oracle.depth(prefix);
            const bool complete = depth == Bodies * Length;
            assert(got.miss.depth == depth && got.miss.complete == complete && !got.capped);
            if (swaps == 0) assert(complete);
            Replay binder(cells, corrupt, push, space, false, 0);
            assert(complete == binder.run(corrupt, [](auto&, auto&, int) { return true; }, unlimited));
            assert(binder.stats.depth == depth);

            Deck expected, direct{}, endpoints{};
            std::iota(expected.begin(), expected.end(), 0);
            int best = depth;
            std::vector<std::pair<int, int>> winners;
            if (!complete) {
                const auto failed = prefix.back();
                std::set<int> recent;
                for (int j = std::max(0, depth - 8); j < depth; ++j) recent.insert(prefix[j].origin);
                for (int p : recent) ++direct[p];
                direct[failed.origin] += 4;
                for (int neighbor : {(failed.site + N - 1) % N, (failed.site + 1) % N}) {
                    const auto read = std::find_if(prefix.begin(), prefix.end() - 1,
                                                  [&](auto cell) { return cell.site == neighbor; });
                    if (read != prefix.end() - 1) direct[read->origin] += 2;
                }
                for (int a = 0; a < N - 1; ++a)
                    for (int b = a + 1; b < N; ++b) {
                        auto candidate = corrupt;
                        std::swap(candidate[a], candidate[b]);
                        const int d = oracle.depth(oracle.walk(candidate));
                        ++scanned;
                        if (d < depth + 2 || d < best) continue;
                        if (d > best) winners.clear();
                        best = d;
                        winners.emplace_back(a, b);
                    }
                for (auto [a, b] : winners) {
                    ++endpoints[a];
                    ++endpoints[b];
                }
                const int total = std::accumulate(direct.begin(), direct.end(), 0);
                const int count = int(winners.size());
                // Compare the sum of two fractions by a common denominator.
                std::sort(expected.begin(), expected.end(), [&](int a, int b) {
                    const int delta = (direct[a] - direct[b]) * (count ? 2 * count : 1)
                                    + (endpoints[a] - endpoints[b]) * total;
                    return delta ? delta > 0 : a < b;
                });
            }
            assert(got.direct == direct && got.endpoints == endpoints && got.order == expected);
            assert(got.best == best && got.ties == int(winners.size()));
            ++counts[swaps];
        }
    }
    std::cout << N << ' ' << counts[0] << ' ' << counts[1] << ' ' << counts[2] << ' ' << scanned << '\n';
}

int main() {
    check<13>();
    check<17>();
}
