// Independent physical replay of Separator practice decks.
#include <algorithm>
#include <array>
#include <numeric>

extern "C" int mw1977_replay(int n, int length, const int* reset, const int* move,
                            const int* spaces, int* decks) {
    if (n < 2 || n > 83 || length < 0)
        return 0;
    std::copy_n(reset, n, decks);
    for (int t = 0; t < length; ++t) {
        const int* before = decks + t * n;
        int* after = decks + (t + 1) * n;
        for (int site = 0; site < n; ++site) {
            const int source = spaces[t] ? move[site] : site;
            after[site] = before[(source + 1) % n];
        }
    }
    return 1;
}

#include <cstdint>
#include <functional>
#include <vector>

namespace {
using Mask = __uint128_t;
Mask bit(int i) { return Mask{1} << i; }

int size(Mask mask) {
    return __builtin_popcountll(static_cast<uint64_t>(mask)) +
           __builtin_popcountll(static_cast<uint64_t>(mask >> 64));
}

bool adjacent(Mask mask, int n) {
    return (mask & (mask >> 1)) || ((mask & 1) && (mask & bit(n - 1)));
}

bool extend_bank(Mask used, int n, int readers, Mask* bank = nullptr) {
    if (adjacent(used, n) || size(used) > readers)
        return false;
    Mask chosen = used;
    // Site zero is occupied, so the available coordinates form a path.
    for (int s = 2; size(chosen) < readers && s < n - 1; ++s)
        if (!(chosen & (bit(s - 1) | bit(s) | bit(s + 1))))
            chosen |= bit(s);
    if (bank)
        *bank = chosen;
    return size(chosen) == readers;
}

struct Cell {
    int deck, glyph;
};
struct Edge {
    Cell own, other;
};
struct Option {
    Mask coordinates, readers;
    std::vector<std::pair<int, int>> assignments;
};
}

// Exact projection with all copied-cell space flags supplied. A candidate move
// determines each edge's coordinate bijection; an anchor coordinate determines
// an entire connected glyph component.
extern "C" int mw1977_known_move(int n, int readers, int messages, int pair_count,
                                 const int* lengths, const int* spaces, const int* pairs,
                                 const int* move, int* reset, int* sites) {
    std::vector<int> offsets(messages + 1), clocks(messages + 1);
    for (int m = 0; m < messages; ++m) {
        offsets[m + 1] = offsets[m] + lengths[m] + 1;
        clocks[m + 1] = clocks[m] + lengths[m];
    }
    std::vector<int> deck(offsets.back() * n), inverse(deck.size()), deck_space(offsets.back());
    std::array<int, 83> identity{};
    std::iota(identity.begin(), identity.end(), 0);
    for (int m = 0; m < messages; ++m) {
        mw1977_replay(n, lengths[m], identity.data(), move, spaces + clocks[m],
                      deck.data() + offsets[m] * n);
        for (int t = 0; t < lengths[m]; ++t) {
            const int step = offsets[m] + t;
            deck_space[step] = spaces[clocks[m] + t];
            for (int p = 0; p < n; ++p)
                inverse[step * n + deck[step * n + p]] = p;
        }
    }
    std::array<std::vector<Edge>, 83> graph;
    for (int k = 0; k < pair_count; ++k) {
        const int* edge = pairs + 6 * k;
        const Cell a{offsets[edge[0]] + edge[1], edge[2]};
        const Cell b{offsets[edge[3]] + edge[4], edge[5]};
        graph[a.glyph].push_back({a, b});
        graph[b.glyph].push_back({b, a});
        if (deck_space[a.deck] != deck_space[b.deck])
            return 0;
    }
    std::array<bool, 83> visited{};
    std::vector<std::vector<Option>> options;
    for (int root = 0; root < n; ++root) {
        if (visited[root] || graph[root].empty())
            continue;
        std::vector<int> connected{root};
        visited[root] = true;
        for (size_t j = 0; j < connected.size(); ++j)
            for (const auto& edge : graph[connected[j]]) {
                const int next = edge.other.glyph;
                if (!visited[next]) {
                    visited[next] = true;
                    connected.push_back(next);
                }
            }

        auto& group = options.emplace_back();
        for (int p = 0; p < n; ++p) {
            std::array<int, 83> coordinate;
            coordinate.fill(-1);
            coordinate[root] = p;
            Mask used = bit(p), bank = 1;
            bool valid = true;
            for (const int g : connected) {
                for (const auto& edge : graph[g]) {
                    const int slot = inverse[edge.own.deck * n + coordinate[g]];
                    const int v = deck[edge.other.deck * n + slot];
                    int& assigned = coordinate[edge.other.glyph];
                    if ((slot == 0) != static_cast<bool>(deck_space[edge.own.deck]) ||
                        (assigned >= 0 ? assigned != v : (used & bit(v)) != 0)) {
                        valid = false;
                        break;
                    }
                    bank |= bit(slot);
                    used |= bit(v);
                    assigned = v;
                }
                if (!valid)
                    break;
            }
            if (valid && extend_bank(bank, n, readers)) {
                auto& item = group.emplace_back(Option{used, bank, {}});
                for (const int g : connected)
                    item.assignments.emplace_back(coordinate[g], g);
            }
        }
        if (group.empty())
            return 0;
    }

    std::sort(options.begin(), options.end(),
              [](const auto& a, const auto& b) { return a.size() < b.size(); });
    std::fill_n(reset, n, -1);
    const std::function<bool(size_t, Mask, Mask)> combine = [&](size_t index, Mask used, Mask bank) {
        if (index == options.size()) {
            Mask complete;
            if (!extend_bank(bank, n, readers, &complete))
                return false;
            for (int p = 0; p < n; ++p)
                sites[p] = (complete & bit(p)) != 0;
            return true;
        }
        for (const auto& option : options[index]) {
            if ((used & option.coordinates) || !extend_bank(bank | option.readers, n, readers))
                continue;
            if (combine(index + 1, used | option.coordinates, bank | option.readers)) {
                for (const auto& [position, glyph] : option.assignments)
                    reset[position] = glyph;
                return true;
            }
        }
        return false;
    };
    if (!combine(0, 0, 1))
        return 0;
    std::array<bool, 83> seen{};
    for (int p = 0; p < n; ++p)
        if (reset[p] >= 0)
            seen[reset[p]] = true;
    int next = 0;
    for (int p = 0; p < n; ++p)
        if (reset[p] < 0) {
            while (seen[next])
                ++next;
            reset[p] = next++;
        }
    return 1;
}
