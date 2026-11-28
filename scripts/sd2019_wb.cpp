// Exact shared-reader propagation and bounded Separator16 puzzle searches.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <pthread/qos.h>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

#ifndef WB_CARDS
#define WB_CARDS 83
#endif
#ifndef WB_READERS
#define WB_READERS 27
#endif

namespace {
constexpr int Cards = WB_CARDS;
constexpr int Readers = WB_READERS;
constexpr int Cells = 1027;
using Deck = std::array<int, Cards>;  // Search decks map glyph to reset site.
using Sites = std::array<int, Cells>;
using Mask = __uint128_t;
using RNG = std::mt19937_64;

int wrap(int p) { return p < 0 ? p + Cards : p >= Cards ? p - Cards : p; }
Mask bit(int p) { return Mask{1} << p; }
constexpr Mask All = (Mask{1} << Cards) - 1;

int count(Mask mask) {
    return __builtin_popcountll(static_cast<uint64_t>(mask)) +
           __builtin_popcountll(static_cast<uint64_t>(mask >> 64));
}
Mask next_sites(Mask mask) {
    return ((mask << 1) & All) | (mask >> (Cards - 1));
}
Mask prev_sites(Mask mask) {
    return (mask >> 1) | ((mask & 1) << (Cards - 1));
}

bool partial_bank(Mask sites, int forbidden) {
    return !(sites & (next_sites(sites) | bit(forbidden))) && count(sites) <= Readers;
}

bool bank_exists(Mask sites, int forbidden) {
    if (!partial_bank(sites, forbidden)) return false;
    Mask free = All & ~(sites | next_sites(sites) | prev_sites(sites) | bit(forbidden));
    int capacity = count(sites);
    // Each run of free sites is a path when the cycle is cut at the forbidden site.
    for (int k = 1; capacity < Readers && k < Cards; ++k) {
        if (free & bit(wrap(forbidden + k))) {
            ++capacity;
            ++k;
        }
    }
    return capacity >= Readers;
}

Deck identity() {
    Deck deck{};
    std::iota(deck.begin(), deck.end(), 0);
    return deck;
}

Deck inverse(const Deck& deck) {
    Deck other{};
    for (int i = 0; i < Cards; ++i) other[deck[i]] = i;
    return other;
}

double seconds(clockid_t clock) {
    return clock_gettime_nsec_np(clock) * 1e-9;
}

struct Timer {
    double start = seconds(CLOCK_PROCESS_CPUTIME_ID);
    double cpu_cap = 0;
    double deadline = 0;

    double used() const { return seconds(CLOCK_PROCESS_CPUTIME_ID) - start; }
    bool awake_over() const { return seconds(CLOCK_UPTIME_RAW) >= deadline; }
    bool over() const { return used() >= cpu_cap || awake_over(); }
};

struct Packet {
    std::vector<std::vector<int>> bodies;
    std::vector<std::pair<int, int>> edges;
    std::vector<int> glyphs;
    std::vector<int> flags;

    void read() {
        int body_count, edge_count;
        std::cin >> body_count >> edge_count;
        bodies.resize(body_count);
        for (auto& body : bodies) {
            int n;
            std::cin >> n;
            for (int t = 0; t < n; ++t) {
                int glyph;
                std::cin >> glyph;
                body.push_back(int(glyphs.size()));
                glyphs.push_back(glyph);
            }
        }
        if (glyphs.size() > Cells) throw std::runtime_error("too many ciphertext cells");
        edges.resize(edge_count);
        for (auto& [a, b] : edges) std::cin >> a >> b;
        flags.assign(glyphs.size(), -1);
    }
};

struct Move {
    Deck pull{};
    Deck push{};
    std::vector<std::pair<int, int>> arcs;

    explicit Move(const Deck& row) : pull(row), push(inverse(row)) {
        for (int dest = 0; dest < Cards; ++dest) {
            if (row[dest] != dest) arcs.emplace_back(dest, row[dest]);
        }
    }

    int forbidden(int space) const { return push[wrap(space - 1)]; }
};

struct Readout {
    Sites sites{};
    Mask occupied = 0;
    std::array<int, Cards> visits{};
    int disagreements = 0;
};

Readout trace(const Packet& input, const Deck& initial, const Move& move, int space,
              bool force_prefix = false) {
    Readout observed;
    observed.occupied = bit(space);
    auto reset = inverse(initial);
    std::array<int, Cards> clipboard{};
    for (const auto& body : input.bodies) {
        Deck positions = initial;
        Deck glyphs = reset;
        int phase = 0;
        for (int cell : body) {
            const int site = wrap(positions[input.glyphs[cell]] - phase);
            const bool is_space = site == space;
            observed.sites[cell] = site;
            observed.occupied |= bit(site);
            ++observed.visits[site];
            observed.disagreements += input.flags[cell] >= 0 && input.flags[cell] != is_space;
            phase = wrap(phase + 1);
            if (force_prefix && input.flags[cell] >= 0 ? input.flags[cell] == 1 : is_space) {
                size_t k = 0;
                for (auto arc : move.arcs) clipboard[k++] = glyphs[wrap(arc.second + phase)];
                k = 0;
                for (auto arc : move.arcs) {
                    const int p = wrap(arc.first + phase);
                    const int glyph = clipboard[k++];
                    glyphs[p] = glyph;
                    positions[glyph] = p;
                }
            }
        }
    }
    return observed;
}

struct Fitness {
    int match = -1;  // The exact objective is defined only for legal full replays.
    int guidance = -10000000;
    int raw = 0;
    int wrong_flags = 0;

    bool better_than(Fitness other) const {
        return match != other.match ? match > other.match : guidance > other.guidance;
    }
};

Fitness evaluate(const Packet& input, const Move& move, int space, const Readout& reads) {
    int pairs = 0;
    for (auto [a, b] : input.edges) pairs += reads.sites[a] == reads.sites[b];
    int adjacent = 0;
    int concentration = 0;
    for (int p = 0; p < Cards; ++p) {
        adjacent += std::min(reads.visits[p], reads.visits[wrap(p + 1)]);
        const int visits = std::min(30, reads.visits[p]);
        concentration += visits * visits;
    }
    const int forbidden = move.forbidden(space);
    const bool legal = !reads.disagreements && bank_exists(reads.occupied, forbidden);
    const int guidance = 12 * pairs + concentration / 8 - 8 * reads.disagreements
                       - 5 * adjacent - 8 * reads.visits[forbidden]
                       - 6 * std::max(0, count(reads.occupied) - Readers);
    return {legal ? pairs : -1, guidance, pairs, reads.disagreements};
}

struct Winner {
    Deck deck{}, row{};
    int space = 0;
    Fitness score{};

    void update(const Deck& positions, const Move& move, int site, Fitness candidate) {
        if (candidate.better_than(score)) *this = {positions, move.pull, site, candidate};
    }
};

struct Paths {
    // At a supplied prefix cell, where would a glyph at reset coordinate p be read?
    std::vector<Deck> charts;
    std::array<std::vector<int>, Cards> by_glyph;
    std::vector<int> spaces;
    Mask space_glyphs = 0;

    Paths(const Packet& input, const Move& move) : charts(input.glyphs.size()) {
        for (const auto& body : input.bodies) {
            Deck sites = identity();
            for (int cell : body) {
                const int flag = input.flags[cell];
                if (flag < 0) break;
                const int glyph = input.glyphs[cell];
                charts[cell] = sites;
                by_glyph[glyph].push_back(cell);
                if (flag) {
                    spaces.push_back(cell);
                    space_glyphs |= bit(glyph);
                }
                for (int& p : sites) {
                    p = wrap(p - 1);
                    if (flag) p = move.push[p];
                }
            }
        }
    }

    Deck anchors(const Packet& input, int space, bool& consistent) const {
        Deck known;
        known.fill(-1);
        Deck owned = known;
        consistent = true;
        for (int cell : spaces) {
            const int g = input.glyphs[cell];
            const int p = inverse(charts[cell])[space];
            if ((known[g] >= 0 && known[g] != p) || (owned[p] >= 0 && owned[p] != g)) {
                consistent = false;
                break;
            }
            known[g] = p;
            owned[p] = g;
        }
        return known;
    }

    std::array<std::array<Mask, Cards>, Cards> domains(const Packet& input,
                                                      int space, int forbidden) const {
        std::array<std::array<Mask, Cards>, Cards> allowed{};
        for (int g = 0; g < Cards; ++g) {
            for (int p = 0; p < Cards; ++p) {
                Mask reads = bit(space);
                for (int cell : by_glyph[g]) {
                    const int s = charts[cell][p];
                    if ((s == space) != input.flags[cell]) {
                        reads = 0;
                        break;
                    }
                    reads |= bit(s);
                }
                if (partial_bank(reads, forbidden)) allowed[g][p] = reads;
            }
        }
        return allowed;
    }
};

struct Placement {
    int slot;
    Mask sites;
};
}  // namespace
