// Necessary checks on a proposed Noita opening space schedule.
#include <algorithm>
#include <array>
#include <cstdint>
#include <vector>

using Bits = __uint128_t;
constexpr int cards_max = 83;
constexpr int clocks_max = 24;
constexpr int bodies_max = 9;

static Bits bit(int x) { return Bits(1) << x; }

static int count(Bits set) {
    return __builtin_popcountll(uint64_t(set)) + __builtin_popcountll(uint64_t(set >> 64));
}

static int first(Bits set) {
    return uint64_t(set) ? __builtin_ctzll(uint64_t(set)) : 64 + __builtin_ctzll(uint64_t(set >> 64));
}

static Bits rotate(Bits set, int shift, int n, Bits all) {
    shift = (shift + n) % n;
    return ((set << shift) | (set >> (n - shift))) & all;
}

static Bits adjacent(Bits set, int n, Bits all) {
    return rotate(set, 1, n, all) | rotate(set, -1, n, all);
}

struct Anchor {
    int parent, origin, incoming;
    uint32_t history;
    std::array<int16_t, clocks_max> children;
    std::array<uint32_t, cards_max> reads;
    std::array<int8_t, cards_max> pin;
    std::array<int8_t, clocks_max> occupant;

    void init(int p, int t, int g, uint32_t h) {
        parent = p;
        origin = t;
        incoming = g;
        history = h;
        children.fill(-1);
        reads.fill(0);
        pin.fill(-1);
        occupant.fill(-1);
    }
};

struct Pin { int anchor, glyph, clock; };

struct Move {
    std::array<int, cards_max> to, from;
    Bits in = 0, out = 0;

    Move() {
        to.fill(-1);
        from.fill(-1);
    }

    bool assign(int src, int dst) {
        if ((to[src] >= 0 && to[src] != dst) || (from[dst] >= 0 && from[dst] != src))
            return false;
        if (src == dst)
            out |= bit(src);
        else
            in |= bit(src) | bit(dst);
        to[src] = dst;
        from[dst] = src;
        return !(in & out);
    }
};

static Bits blocked(const Anchor& anchor, int glyph, Bits prohibited, int n, Bits all) {
    uint32_t times = anchor.reads[glyph];
    if (anchor.pin[glyph] >= 0)
        times ^= uint32_t(1) << anchor.pin[glyph];
    Bits result = 0;
    while (times) {
        result |= rotate(prohibited, __builtin_ctz(times), n, all);
        times &= times - 1;
    }
    return result;
}

static bool denied(const Anchor& anchor, int glyph, int x, const uint32_t* forbidden,
                   int k) {
    const int other = x < k ? anchor.occupant[x] : -1;
    if (other >= 0 && other != glyph)
        return true;
    const int pin = anchor.pin[glyph];
    return pin >= 0 ? pin != x : bool(anchor.reads[glyph] & forbidden[x]);
}

static Bits tail_sites(const Anchor& a, const Anchor& b, int x, int n) {
    uint32_t events = a.history | b.history;
    const uint32_t difference = a.history ^ b.history;
    if (!difference)
        return 0;
    // Shared moves before the first disagreement define the common reference deck.
    events &= ~(uint32_t(difference & -difference) - 1);
    Bits result = 0;
    while (events) {
        const int clock = __builtin_ctz(events);
        result |= bit((x - clock - 1 + n) % n);
        events &= events - 1;
    }
    return result;
}

// 0: retained; positive codes locate the first proved contradiction.
extern "C" int sm1968_check(const uint8_t* glyphs, const uint32_t* masks,
                            int bodies, int k, int n, int width, int alphabet) {
    const Bits all = bit(n) - 1;
    std::array<Anchor, bodies_max * clocks_max + 1> anchors;
    std::array<Pin, bodies_max * clocks_max> pins;
    int anchors_used = 1, pins_used = 0;
    anchors[0].init(-1, 0, -1, 0);
    for (int i = 0; i < bodies; ++i) {
        int h = 0;
        for (int t = 0; t < k; ++t) {
            Anchor& a = anchors[h];
            const int g = glyphs[i * k + t];
            a.reads[g] |= uint32_t(1) << t;
            if (!(masks[i] & (uint32_t(1) << t)))
                continue;
            if ((a.pin[g] >= 0 && a.pin[g] != t) ||
                (a.occupant[t] >= 0 && a.occupant[t] != g))
                return 1;
            if (a.pin[g] < 0) {
                a.pin[g] = t;
                a.occupant[t] = g;
                pins[pins_used++] = {h, g, t};
            }
            if (a.children[t] < 0) {
                a.children[t] = anchors_used++;
                anchors[a.children[t]].init(h, t + 1, g, a.history | (uint32_t(1) << t));
            }
            h = a.children[t];
        }
    }

    Move move;
    Bits bank = 1, ages = 0, q_options = all;
    for (int p = 0; p < pins_used; ++p) {
        const auto [h, glyph, clock] = pins[p];
        auto reads = anchors[h].reads[glyph];
        while (reads) {
            bank |= bit((clock - __builtin_ctz(reads) + n) % n);
            reads &= reads - 1;
        }
    }
    const Bits neighbors = adjacent(bank, n, all);
    if ((bank & neighbors) || count(bank) > alphabet)
        return 1;
    const Bits prohibited = neighbors | 1;
    uint32_t forbidden[cards_max]{};
    for (int t = 0; t < k; ++t) {
        for (Bits bits = rotate(prohibited, t, n, all); bits; bits &= bits - 1)
            forbidden[first(bits)] |= uint32_t(1) << t;
    }

    // Exact arcs when the same card has pinned coordinates across a direct edge.
    for (int h = 1; h < anchors_used; ++h) {
        const auto& b = anchors[h];
        const auto& a = anchors[b.parent];
        const int origin = b.origin;
        const int g = b.incoming;
        q_options &= ~rotate(blocked(b, g, prohibited, n, all), -origin, n, all);
        ages |= Bits(b.reads[g]) >> origin;
        int moved_cards = 0;
        for (int glyph = 0; glyph < n; ++glyph) {
            if (b.pin[glyph] >= 0) {
                const int dst = (b.pin[glyph] - origin + n) % n;
                if (glyph != g)
                    q_options &= ~bit(dst);
                if (a.pin[glyph] >= 0) {
                    const int src = (a.pin[glyph] - origin + n) % n;
                    if (!move.assign(src, dst))
                        return 2;
                }
            }
            if (a.reads[glyph] & adjacent(b.reads[glyph], n, all)) {
                ++moved_cards;
                if (a.pin[glyph] >= 0)
                    move.in |= bit((a.pin[glyph] - origin + n) % n);
                if (b.pin[glyph] >= 0)
                    move.in |= bit((b.pin[glyph] - origin + n) % n);
            }
        }
        if (moved_cards > width || (move.in & move.out))
            return 2;
    }
    if (ages & adjacent(ages, n, all))
        return 1;

    // Each exact arc must also work on all other history edges with pinned endpoints.
    for (int src = 0; src < n; ++src) {
        const int dst = move.to[src];
        if (dst < 0)
            continue;
        for (int h = 1; h < anchors_used; ++h) {
            const auto& b = anchors[h];
            const auto& a = anchors[b.parent];
            const int x = (src + b.origin) % n, y = (dst + b.origin) % n;
            const int g = x < k ? a.occupant[x] : -1, other = y < k ? b.occupant[y] : -1;
            if ((g >= 0 && denied(b, g, y, forbidden, k)) ||
                (other >= 0 && denied(a, other, x, forbidden, k)))
                return 2;
        }
    }

    std::vector<Bits> clauses;
    // At a fixed rotating coordinate, a conflict requires a touch on either tail.
    for (int p = 0; p < pins_used; ++p) {
        const auto [h, glyph, x] = pins[p];
        for (int j = 0; j < anchors_used; ++j) {
            if (j == h)
                continue;
            const auto& b = anchors[j];
            if (!denied(b, glyph, x, forbidden, k))
                continue;
            const Bits sites = tail_sites(anchors[h], b, x, n) & ~move.out;
            if (!sites)
                return 3;
            if (sites & move.in)
                continue;
            if (count(sites) == 1)
                move.in |= sites;
            else
                clauses.push_back(sites);
        }
    }
    // A disjoint family of uncovered clauses consumes one separate moved site each.
    std::stable_sort(clauses.begin(), clauses.end(), [](Bits a, Bits b) { return count(a) < count(b); });
    Bits disjoint = 0;
    int lower_bound = count(move.in);
    for (Bits sites : clauses) {
        if (!(sites & (disjoint | move.in))) {
            disjoint |= sites;
            ++lower_bound;
        }
    }
    if (lower_bound > width || count(move.out) > n - width)
        return 3;

    // Check the single shared image q of the emitted space card at physical site -1.
    const int source = n - 1;
    if (move.to[source] >= 0)
        q_options &= bit(move.to[source]);
    for (Bits bits = ages; bits; bits &= bits - 1)
        q_options &= ~rotate(neighbors, first(bits), n, all);
    while (q_options) {
        const int q = first(q_options);
        q_options &= q_options - 1;
        if (move.from[q] >= 0 && move.from[q] != source)
            continue;
        if (q == source) {
            if ((move.in & bit(q)) || count(move.out | bit(q)) > n - width)
                continue;
        } else {
            const Bits extra = bit(source) | bit(q);
            if ((move.out & extra) || count(move.in | extra) > width)
                continue;
        }
        if (count(bank) + count(ages) > alphabet) {
            Bits combined = bank;
            for (Bits bits = ages; bits; bits &= bits - 1)
                combined |= bit((q - first(bits) + n) % n);
            if (count(combined) > alphabet)
                continue;
        }
        return 0;
    }
    return 4;
}
