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
constexpr int Width = Cards >= 17 ? 16 : Cards;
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

Readout trace(const Packet& input, const Deck& initial, const Move& move, int space) {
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
            if (is_space) {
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

struct Audit {
    uint64_t single = 0, triples = 0, disjoint = 0, legal = 0, ties = 0;
    uint64_t proposals = 0, starts = 0, nodes = 0, prefix_leaves = 0, anchor_sites = 0;
    int max_neighbor = -1, anchored_glyphs = 0;
    bool exhaustive = false, bad_hot = false;
    double search_cpu = 0;
    Winner counterexample;
};

bool equivalent(const Packet& input, const Readout& reference, const Readout& other, int space) {
    Deck names, reverse;
    names.fill(-1);
    reverse.fill(-1);
    names[space] = reverse[space] = space;
    for (size_t i = 0; i < input.glyphs.size(); ++i) {
        const int a = reference.sites[i];
        const int b = other.sites[i];
        if ((names[a] >= 0 && names[a] != b) || (reverse[b] >= 0 && reverse[b] != a)) return false;
        names[a] = b;
        reverse[b] = a;
    }
    return true;
}

void exact_neighbours(const Packet& input, const Deck& truth, const Move& move,
                      int planted_space, int planted_score, const Paths& paths,
                      const Timer& timer, Audit& counts) {
    const auto allowed = paths.domains(input, planted_space, move.forbidden(planted_space));
    // With five distinct supplied space glyphs, at least one stays in place in every
    // neighbour and pins the space site. Otherwise check all sites by exact replay.
    const bool pinned = count(paths.space_glyphs) >= 5;
    Deck trial = truth;
    auto inspect = [&](int a, int b, int c, int d) {
        if (pinned && !(allowed[a][trial[a]] && allowed[b][trial[b]] &&
                        allowed[c][trial[c]] && allowed[d][trial[d]])) return;
        const int begin = pinned ? planted_space : 0;
        const int end = pinned ? planted_space + 1 : Cards;
        int best = -1;
        for (int s = begin; s < end; ++s) {
            const auto read = trace(input, trial, move, s);
            if (!read.disagreements && bank_exists(read.occupied, move.forbidden(s))) {
                const Fitness value = evaluate(input, move, s, read);
                best = std::max(best, value.match);
                if (value.match >= planted_score)
                    counts.counterexample.update(trial, move, s, value);
            }
        }
        counts.legal += best >= 0;
        counts.ties += best >= planted_score;
        counts.max_neighbor = std::max(counts.max_neighbor, best);
    };
    for (int a = 0; a < Cards; ++a) {
        if (timer.awake_over()) return;
        for (int b = a + 1; b < Cards; ++b) {
            std::swap(trial[a], trial[b]);
            inspect(a, b, a, b);
            ++counts.single;
            for (int c = b + 1; c < Cards; ++c) {
                std::swap(trial[b], trial[c]);
                inspect(a, b, c, c);
                std::swap(trial[b], trial[c]);
                std::swap(trial[a], trial[c]);
                inspect(a, b, c, c);
                std::swap(trial[a], trial[c]);
                counts.triples += 2;
                for (int d = c + 1; d < Cards; ++d) {
                    std::swap(trial[c], trial[d]);
                    inspect(a, b, c, d);
                    std::swap(trial[c], trial[d]);
                    std::swap(trial[a], trial[b]);

                    std::swap(trial[a], trial[c]);
                    std::swap(trial[b], trial[d]);
                    inspect(a, b, c, d);
                    std::swap(trial[b], trial[d]);
                    std::swap(trial[a], trial[c]);

                    std::swap(trial[a], trial[d]);
                    std::swap(trial[b], trial[c]);
                    inspect(a, b, c, d);
                    std::swap(trial[b], trial[c]);
                    std::swap(trial[a], trial[d]);
                    counts.disjoint += 3;
                    std::swap(trial[a], trial[b]);
                }
            }
            std::swap(trial[a], trial[b]);
        }
    }
    counts.exhaustive = true;
}

void swap_two(Deck& deck, RNG& rng) {
    const int a = rng() % Cards;
    int b = rng() % (Cards - 1);
    if (b >= a) ++b;
    std::swap(deck[a], deck[b]);
}

void hot_search(const Packet& input, const Deck& truth, const Move& move,
                int space, Fitness planted, const Timer& timer, RNG& rng,
                Winner& win, Audit& counts) {
    constexpr int Restarts = 8;
    const auto reference = trace(input, truth, move, space);
    const double started = timer.used();
    const double allowance = timer.cpu_cap - 0.01;
    for (int restart = 0; restart < Restarts && !timer.awake_over(); ++restart) {
        ++counts.starts;
        const double stop = started + allowance * (restart + 1) / Restarts;
        Deck deck = truth;
        for (int j = 0; j < restart; ++j) swap_two(deck, rng);
        Fitness score = evaluate(input, move, space, trace(input, deck, move, space));
        auto inspect = [&](const Deck& candidate, const Readout& reads, Fitness value) {
            win.update(candidate, move, space, value);
            if (value.match >= planted.match && !equivalent(input, reference, reads, space)) {
                counts.bad_hot = true;
                counts.counterexample.update(candidate, move, space, value);
            }
        };
        inspect(deck, trace(input, deck, move, space), score);
        double now = timer.used();
        while (now < stop && !timer.awake_over()) {
            const double fraction = std::max(0.0, (stop - now) / (allowance / Restarts));
            const double temperature = 8 + 140 * fraction;
            for (int k = 0; k < 64; ++k) {
                Deck trial = deck;
                swap_two(trial, rng);
                const auto reads = trace(input, trial, move, space);
                const auto value = evaluate(input, move, space, reads);
                ++counts.proposals;
                inspect(trial, reads, value);
                const int delta = value.guidance - score.guidance;
                if (delta >= 0 || std::generate_canonical<double, 53>(rng) < std::exp(delta / temperature)) {
                    deck = trial;
                    score = value;
                }
            }
            now = timer.used();
        }
    }
    counts.search_cpu = timer.used() - started;
}

struct Placement {
    int slot;
    Mask sites;
};

struct PrefixSearch {
    const Packet& input;
    const Move& move;
    const Timer& timer;
    Winner& win;
    Audit& counts;
    std::array<std::vector<Placement>, Cards> domains;
    Deck deck{};
    int space = 0;
    int forbidden = 0;

    bool descend(Mask slots, Mask bank) {
        if (++counts.nodes % 64 == 0 && timer.over()) return false;
        if (slots == All) {
            ++counts.prefix_leaves;
            win.update(deck, move, space, evaluate(input, move, space, trace(input, deck, move, space)));
            return true;
        }
        int chosen = -1;
        int smallest = Cards + 1;
        std::array<Placement, Cards> options{};
        for (int g = 0; g < Cards; ++g) {
            if (deck[g] >= 0) continue;
            std::array<Placement, Cards> live{};
            int size = 0;
            for (const auto p : domains[g]) {
                if (!(slots & bit(p.slot)) && partial_bank(bank | p.sites, forbidden))
                    live[size++] = p;
            }
            if (size == 0) return true;
            if (size < smallest) {
                chosen = g;
                smallest = size;
                options = live;
                if (size == 1) break;
            }
        }
        for (int i = 0; i < smallest; ++i) {
            const auto p = options[i];
            const Mask next = bank | p.sites;
            if (!bank_exists(next, forbidden)) continue;
            deck[chosen] = p.slot;
            if (!descend(slots | bit(p.slot), next)) return false;
        }
        deck[chosen] = -1;
        return true;
    }

    void run(const Paths& paths, RNG& rng) {
        auto random = identity();
        std::shuffle(random.begin(), random.end(), rng);
        bool completed = true;
        for (int s = 0; s < Cards; ++s) {
            if (timer.over()) {
                completed = false;
                break;
            }
            bool consistent;
            deck = paths.anchors(input, s, consistent);
            if (!consistent) continue;
            ++counts.anchor_sites;
            Mask used = 0;
            for (int p : deck) {
                if (p >= 0) used |= bit(p);
            }
            counts.anchored_glyphs = count(used);
            auto tentative = deck;
            auto iterator = random.begin();
            for (int& p : tentative) {
                if (p >= 0) continue;
                while (used & bit(*iterator)) ++iterator;
                p = *iterator++;
            }
            space = s;
            forbidden = move.forbidden(s);
            win.update(tentative, move, s, evaluate(input, move, s, trace(input, tentative, move, s)));

            const auto allowed = paths.domains(input, s, forbidden);
            Mask bank = bit(s);
            bool possible = true;
            for (int g = 0; g < Cards; ++g) {
                domains[g].clear();
                if (deck[g] >= 0) {
                    if (!allowed[g][deck[g]]) possible = false;
                    bank |= allowed[g][deck[g]];
                    continue;
                }
                for (int p : random) {
                    if (!(used & bit(p)) && allowed[g][p]) domains[g].push_back({p, allowed[g][p]});
                }
            }
            if (possible && bank_exists(bank, forbidden) && !descend(used, bank)) {
                completed = false;
                break;
            }
        }
        if (counts.anchor_sites == 0)
            win.update(random, move, 0, evaluate(input, move, 0, trace(input, random, move, 0)));
        counts.exhaustive = completed;
    }
};

Deck random_move(RNG& rng) {
    auto sites = identity();
    std::shuffle(sites.begin(), sites.end(), rng);
    auto values = sites;
    do {
        std::shuffle(values.begin(), values.begin() + Width, rng);
    } while ([&] {
        for (int k = 0; k < Width; ++k) if (sites[k] == values[k]) return true;
        return false;
    }());
    auto row = identity();
    for (int i = 0; i < Width; ++i) row[sites[i]] = values[i];
    return row;
}

Deck mutate_move(const Deck& row, RNG& rng) {
    const int a = rng() % Cards;
    int b = rng() % (Cards - 1);
    if (b >= a) ++b;
    auto candidate = row;
    if (row[a] != a && row[b] != b && row[a] != b && row[b] != a && (rng() & 1))
        std::swap(candidate[a], candidate[b]);
    else {
        // Conjugation changes support without changing the support size.
        const auto rename = [&](int p) { return p == a ? b : p == b ? a : p; };
        for (int p = 0; p < Cards; ++p) candidate[rename(p)] = rename(row[p]);
    }
    return candidate;
}

int early_consistency(const Packet& input, const Deck& deck) {
    std::array<int, Cards> hits{};
    for (const auto& body : input.bodies) {
        const int horizon = std::min(34, int(body.size()));
        for (int t = 0; t < horizon; ++t) {
            const int site = wrap(deck[input.glyphs[body[t]]] - t);
            hits[site] += 1 + (horizon - t) / 6;
        }
    }
    int merit = 0;
    for (int p = 0; p < Cards; ++p) {
        const int h = std::min(35, hits[p]);
        merit += h * h - 18 * std::min(h, hits[wrap(p + 1)]);
    }
    return merit;
}

void withheld(const Packet& input, const Timer& timer, RNG& rng, Winner& win, Audit& counts) {
    constexpr int Restarts = 20;
    for (int r = 0; r < Restarts && !timer.awake_over(); ++r) {
        ++counts.starts;
        Deck deck = identity();
        std::shuffle(deck.begin(), deck.end(), rng);
        if (r > 0 && r % 2 == 0) {
            deck = win.deck;
            for (int k = 0; k < 4; ++k) swap_two(deck, rng);
        } else {
            int early = early_consistency(input, deck);
            for (int k = 0; k < 16000; ++k) {
                if (k % 256 == 0 && timer.over()) break;
                auto trial = deck;
                swap_two(trial, rng);
                const int score = early_consistency(input, trial);
                const double temperature = 40.0 + 125.0 * (16000 - k) / 16000.0;
                if (score >= early || std::generate_canonical<double, 53>(rng) <
                                         std::exp((score - early) / temperature)) {
                    deck = trial;
                    early = score;
                }
            }
        }
        Move move(r > 0 && r % 2 == 0 ? win.row : random_move(rng));
        int space = r > 0 && r % 2 == 0 ? win.space : rng() % Cards;
        Fitness score = evaluate(input, move, space, trace(input, deck, move, space));
        win.update(deck, move, space, score);
        const double stop = timer.cpu_cap * (r + 1) / Restarts;
        double now = timer.used();
        while (now < stop && !timer.awake_over()) {
            const double fraction = std::max(0.0, (stop - now) / (timer.cpu_cap / Restarts));
            const double temperature = 5 + 95 * fraction * fraction;
            for (int k = 0; k < 64; ++k) {
                Deck trial = deck;
                Move next = move;
                int s = space;
                const unsigned proposal = rng() % 100;
                if (proposal < 64)
                    swap_two(trial, rng);
                else if (proposal < 95)
                    next = Move(mutate_move(move.pull, rng));
                else
                    s = rng() % Cards;
                const auto value = evaluate(input, next, s, trace(input, trial, next, s));
                ++counts.proposals;
                win.update(trial, next, s, value);
                const int delta = value.guidance - score.guidance;
                if (delta >= 0 || std::generate_canonical<double, 53>(rng) < std::exp(delta / temperature)) {
                    deck = trial;
                    move = next;
                    space = s;
                    score = value;
                }
            }
            now = timer.used();
        }
    }
}

void print_key(const Winner& row) {
    std::cout << row.score.match << ' ' << row.score.guidance << ' ' << row.score.raw << ' '
              << row.score.wrong_flags << ' ' << row.space << '\n';
    for (int x : inverse(row.deck)) std::cout << x << ' ';
    std::cout << '\n';
    for (int x : row.row) std::cout << x << ' ';
    std::cout << '\n';
}

void run(const std::string& mode) {
    Timer timer;
    uint64_t seed;
    std::cin >> seed >> timer.cpu_cap >> timer.deadline;
    Packet input;
    input.read();
    Deck initial = identity();
    Deck row = identity();
    if (mode == "fixed" || mode == "free" || mode == "oracle")
        for (int& x : initial) std::cin >> x;
    if (mode != "blind")
        for (int& x : row) std::cin >> x;
    if (mode == "fixed" || mode == "oracle" || mode == "ceiling")
        for (int& flag : input.flags) std::cin >> flag;
    if (!std::cin) throw std::runtime_error("incomplete solver packet");
    initial = inverse(initial);
    const Move move(row);
    RNG rng(seed);
    Winner selected;
    Audit audit;
    if (mode == "blind") {
        withheld(input, timer, rng, selected, audit);
    } else if (mode == "ceiling") {
        PrefixSearch{input, move, timer, selected, audit, {}}.run(Paths(input, move), rng);
    } else {
        const Paths paths(input, move);
        int correct_space = -1;
        for (int s = 0; s < Cards; ++s) {
            if (!paths.spaces.empty() && paths.charts[paths.spaces[0]][initial[input.glyphs[paths.spaces[0]]]] != s)
                continue;
            const auto reads = trace(input, initial, move, s);
            const auto fit = evaluate(input, move, s, reads);
            selected.update(initial, move, s, fit);
            if (fit.match >= 0) correct_space = s;
        }
        if (mode == "oracle" && correct_space >= 0) {
            const Fitness planted = selected.score;
            exact_neighbours(input, initial, move, correct_space, planted.match, paths, timer, audit);
            hot_search(input, initial, move, correct_space, planted, timer, rng, selected, audit);
        }
    }
    std::cout << std::setprecision(12) << timer.used() << ' ' << timer.awake_over() << ' '
              << audit.single << ' ' << audit.triples << ' ' << audit.disjoint << ' '
              << audit.legal << ' ' << audit.ties << ' ' << audit.max_neighbor << ' '
              << audit.proposals << ' ' << audit.starts << ' ' << audit.nodes << ' '
              << audit.prefix_leaves << ' ' << audit.anchor_sites << ' '
              << audit.anchored_glyphs << ' ' << audit.exhaustive << ' ' << audit.bad_hot << ' ' << audit.search_cpu << '\n';
    print_key(selected);
    if (audit.counterexample.score.match >= 0) print_key(audit.counterexample);
}
}  // namespace

int main() {
    try {
        pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::string mode;
        while (std::cin >> mode) run(mode);
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
