// Grow synthetic W4 puzzle rows from the reset, without proposal menus.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <numeric>
#include <tuple>
#include <vector>
#include <pthread.h>

namespace {
constexpr int Cards = 83;
using Bits = __uint128_t;
using Deck = std::array<int, Cards>;

Bits bit(int p) { return Bits{1} << p; }
int size(Bits b) { return std::popcount(uint64_t(b)) + std::popcount(uint64_t(b >> 64)); }
int take(Bits& b) {
    assert(b);
    const uint64_t low = uint64_t(b);
    const int p = low ? std::countr_zero(low) : 64 + std::countr_zero(uint64_t(b >> 64));
    b &= b - 1;
    return p;
}
double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }
double awake() {
    timespec t{};
    clock_gettime(CLOCK_UPTIME_RAW, &t);
    return t.tv_sec + t.tv_nsec * 1e-9;
}
uint64_t choose(int n, int k) {
    if (k > n) return 0;
    uint64_t v = 1;
    for (int i = 1; i <= k; ++i) v = v * (n - i + 1) / i;
    return v;
}

template<class Range>
void array_json(std::ostream& out, const Range& range) {
    out << '[';
    const char* comma = "";
    for (const auto& v : range) {
        out << comma << v;
        comma = ",";
    }
    out << ']';
}

struct Move {
    Deck pull;
    explicit Move(int n) {
        pull.fill(-1);
        std::iota(pull.begin(), pull.begin() + n, 0);
    }
};

struct Partial {
    Deck pull;
    Bits changed = 0, used = 0;

    Partial() { pull.fill(-1); }
    Bits choices(int dest, Bits all) const {
        const Bits required = changed | bit(dest);
        const int width = size(required);
        Bits sources = width < 4 ? all : width == 4 ? required : 0;
        if (!(changed & bit(dest))) sources |= bit(dest);
        return sources & ~used;
    }
};

struct Cell { int letter, glyph; };
struct Node {
    int parent, tick, known, glyph, letter = -1;
    std::vector<int> children;
    Partial wildcard;
};
struct Stage {
    int row = -1;
    std::vector<int> lengths;
    std::vector<Node> nodes;
    std::vector<int> events;
    int cells = 0, endpoints = 0, withheld = 0;
    bool contradiction = false;
};
struct Origin {
    int stationary, glyph;
    Bits touched;
    int dest = -1;
    Deck from_source;
};

struct Inspection {
    std::array<Bits, Cards> by_row{};
    Bits rows = 0;

    void see(int row, int dest) {
        rows |= bit(row);
        by_row[row] |= bit(dest);
    }
    void merge(const Inspection& other) {
        rows |= other.rows;
        for (Bits rest = other.rows; rest;) {
            const int x = take(rest);
            by_row[x] |= other.by_row[x];
        }
    }
    void forget(int row) {
        rows &= ~bit(row);
        by_row[row] = 0;
    }
};

// A failed subtree can be reused for any move agreeing on the pulls that
// subtree consulted. Unread pull cells never distinguish these completions.
struct Rejection {
    Bits inspected, changed;
    std::array<int, 4> sources{};

    Rejection(Bits inspected, const Deck& move, int n) : inspected(inspected), changed(0) {
        int i = 0;
        for (int p = 0; p < n; ++p) {
            if ((inspected & bit(p)) && move[p] != p) {
                changed |= bit(p);
                sources[i++] = move[p];
            }
        }
    }
    bool matches(Bits support, const Deck& move) const {
        if ((support & inspected) != changed) return false;
        int i = 0;
        for (Bits rest = changed; rest;) if (sources[i++] != move[take(rest)]) return false;
        return true;
    }
};

struct Frontier {
    Deck sample;
    std::array<Bits, Cards> arcs;
    Bits mandatory = 0, optional = 0;
    std::vector<Bits> touches;
    std::vector<Rejection> rejected;
    uint64_t learned = 0, projection_skips = 0;
    uint64_t upper = 0, tested = 0, viable = 0;
    int n;

    Frontier(int n, Bits all) : sample(Move(n).pull), n(n) { arcs.fill(all); }

    void learn(Bits inspected) {
        constexpr size_t Cache = 256;
        Rejection reject(inspected, sample, n);
        if (rejected.size() < Cache) rejected.push_back(reject);
        else rejected[learned % Cache] = reject;
        ++learned;
    }

    bool prunes(Bits support) {
        if (std::any_of(rejected.rbegin(), rejected.rend(), [&](const Rejection& reject) {
                return reject.matches(support, sample);
            })) {
            ++projection_skips;
            return true;
        }
        return false;
    }

    void finalize() {
        constexpr int derangements[] = {1, 0, 1, 2, 9};
        for (int d = 0; d < n; ++d) {
            if (!arcs[d]) return;
            if (!(arcs[d] & bit(d))) mandatory |= bit(d);
            if (arcs[d] & ~bit(d)) optional |= bit(d);
        }
        for (Bits clause : touches) {
            clause &= optional;
            if (!clause) return;
            if (size(clause) == 1) mandatory |= clause;
        }
        optional &= ~mandatory;
        for (int k = size(mandatory); k <= 4; ++k)
            upper += derangements[k] * choose(size(optional), k - size(mandatory));
    }
};

struct Prefix {
    Deck q, reverse, origin_event;
    int bound_count = 0, peak_bound = 0;
    uint64_t wildcard_trials = 0;
    explicit Prefix(const Deck& supplied, int n) : q(supplied) {
        reverse.fill(-1);
        origin_event.fill(-1);
        for (int p = 0; p < n; ++p) {
            if (q[p] < 0) continue;
            reverse[q[p]] = p;
            ++bound_count;
        }
        peak_bound = bound_count;
    }
};

struct Outcome {
    bool found = false;
    Inspection conflict;
};
struct Progress {
    int rows = -1, checked_stage = -1, slots = -1;
    std::vector<Deck> moves;
    Deck q{};
};
struct StageStats {
    uint64_t visits = 0, max_upper = 0, min_upper = UINT64_MAX;
    uint64_t tested = 0, prefix_viable = 0, rejected = 0, wildcard_trials = 0;
    uint64_t learned = 0, projection_skips = 0;
    int last_mandatory = 0, max_slots = 0;
};

class Growth {
public:
    Growth(std::istream& in, double cap, double deadline)
        : started(cpu()), started_awake(awake()), cap(cap), deadline(deadline) {
        int bodies;
        in >> n >> a >> bodies;
        assert(2 <= n && n <= Cards && 1 <= a && a <= n && bodies > 0);
        all = bit(n) - 1;
        sites.resize(a);
        for (int& p : sites) in >> p;
        supplied.fill(-1);
        Bits glyphs = 0;
        for (int p = 0; p < n; ++p) {
            in >> supplied[p];
            if (supplied[p] >= 0) {
                assert(supplied[p] < n && !(glyphs & bit(supplied[p])));
                glyphs |= bit(supplied[p]);
            }
        }
        moves.assign(a, Move(n));
        earliest.assign(a, INT32_MAX);
        for (int x = 0; x < a; ++x) {
            int mode;
            in >> mode;
            if (mode == -1) {
                order.push_back(x);
                continue;
            }
            assert(mode == 1);
            Bits seen = 0;
            int changed = 0;
            for (int p = 0; p < n; ++p) {
                int& source = moves[x].pull[p];
                in >> source;
                assert(0 <= source && source < n && !(seen & bit(source)));
                seen |= bit(source);
                changed += source != p;
            }
            assert(changed <= (x == 0 ? 0 : 4));
            pinned |= bit(x);
        }
        for (int body = 0; body < bodies; ++body) {
            int length;
            in >> length;
            lines.emplace_back(length);
            for (int t = 0; t < length; ++t) {
                auto& read = lines.back()[t];
                in >> read.letter >> read.glyph;
                assert(-1 <= read.letter && read.letter < a && 0 <= read.glyph && read.glyph < n);
                if (read.letter >= 0) earliest[read.letter] = std::min(earliest[read.letter], t);
            }
        }
        assert(in && (pinned & bit(0)));
        std::stable_sort(order.begin(), order.end(), [this](int l, int r) {
            return earliest[l] < earliest[r];
        });
        Bits grown = pinned;
        stages.emplace_back(segment(-1, grown));
        for (int row : order) {
            grown |= bit(row);
            stages.emplace_back(segment(row, grown));
        }
        totals.resize(stages.size());
    }

    void run(std::ostream& stats, std::ostream& key) {
        const auto outcome = grow(0, pinned);
        if (outcome.found) write_key(key);
        stats.precision(12);
        stats << "{\"status\":\"" << (outcome.found ? "KEY" : capped ? "CAPPED" : "KEYLESS")
              << "\",\"cap_reason\":\"" << cap_reason
              << "\",\"solver_cpu_seconds\":" << cpu() - started
              << ",\"awake_seconds\":" << awake() - started_awake
              << ",\"prefix_calls\":" << prefix_calls << ",\"read_trials\":" << read_trials
              << ",\"backjumps\":" << backjumps << ",\"skipped_levels\":" << skipped_levels
              << ",\"max_free_rows\":" << max_free << ",\"deepest_attempted_stage\":" << deepest
              << ",\"last_attempted_stage\":" << last_stage << ",\"last_backjump_origin\":" << jump_from
              << ",\"last_backjump_target\":" << jump_to
              << ",\"peak\":{\"rows\":" << best.rows << ",\"stage\":" << best.checked_stage
              << ",\"bound_slots\":" << best.slots << ",\"q_partial\":";
        array_json(stats, std::vector<int>(best.q.begin(), best.q.begin() + n));
        stats << ",\"moves\":[";
        for (size_t i = 0; i < best.moves.size(); ++i) {
            if (i) stats << ',';
            array_json(stats, std::vector<int>(best.moves[i].begin(), best.moves[i].begin() + n));
        }
        stats << "]},\"row_order\":";
        array_json(stats, order);
        stats << ",\"stages\":[";
        for (size_t i = 0; i < stages.size(); ++i) {
            if (i) stats << ',';
            const auto& s = stages[i];
            const auto& t = totals[i];
            stats << "{\"stage\":" << i << ",\"row\":" << s.row
                  << ",\"segment_cells\":" << s.cells << ",\"boundary_reads\":" << s.endpoints
                  << ",\"withheld_cells\":" << s.withheld << ",\"unique_events\":" << s.events.size()
                  << ",\"visits\":" << t.visits << ",\"max_frontier_upper\":" << t.max_upper
                  << ",\"min_frontier_upper\":" << (t.visits ? t.min_upper : 0)
                  << ",\"last_mandatory_slots\":" << t.last_mandatory
                  << ",\"tested\":" << t.tested << ",\"prefix_viable\":" << t.prefix_viable
                  << ",\"rejected\":" << t.rejected << ",\"wildcard_arc_trials\":" << t.wildcard_trials
                  << ",\"learned_projections\":" << t.learned << ",\"projection_skips\":" << t.projection_skips
                  << ",\"max_bound_slots\":" << t.max_slots << ",\"segment_lengths\":";
            array_json(stats, s.lengths);
            stats << '}';
        }
        stats << "]}\n";
    }

private:
    double started, started_awake, cap, deadline;
    int n = 0, a = 0, deepest = -1, last_stage = -1, jump_from = -1, jump_to = -1, max_free = 0;
    bool capped = false;
    const char* cap_reason = "";
    uint64_t polls = 0, read_trials = 0, prefix_calls = 0, backjumps = 0, skipped_levels = 0;
    Bits all = 0, pinned = 0;
    Deck supplied, result_q;
    std::vector<int> sites, earliest, order;
    std::vector<Move> moves;
    std::vector<std::vector<Cell>> lines;
    std::vector<Stage> stages;
    std::vector<StageStats> totals;
    std::vector<std::vector<int>> result_text;
    Progress best;

    int advance(int source) const { return source + 1 == n ? 0 : source + 1; }
    Bits future_sources(int p) const { return bit(p == 0 ? n - 1 : p - 1); }
    int apply(int row, int dest, Inspection& inspect) const {
        if (!(pinned & bit(row))) inspect.see(row, dest);
        return advance(moves[row].pull[dest]);
    }
    void explain(const Stage& stage, int event, Inspection& inspect) const {
        if (event < 0) return;  // Supplied reset label.
        const auto& read = stage.nodes[event];
        int p = sites[read.known];
        for (int parent = read.parent; parent; parent = stage.nodes[parent].parent)
            p = apply(stage.nodes[parent].known, p, inspect);
    }

    bool stop(bool force = false) {
        if (capped) return true;
        if (!force && (++polls & 1023) != 0) return false;
        if (cpu() - started >= cap) cap_reason = "CPU";
        else if (awake() >= deadline) cap_reason = "AWAKE";
        capped = cap_reason[0] != 0;
        return capped;
    }

    Stage segment(int row, Bits grown) const {
        Stage stage;
        stage.row = row;
        stage.nodes.push_back(Node{-1, -1, -1, -1, -1, {}, {}});
        for (const auto& line : lines) {
            int parent = 0, tick = 0;
            for (; tick < int(line.size()); ++tick) {
                const auto [x, glyph] = line[tick];
                int event = -1;
                for (int id : stage.nodes[parent].children)
                    if (stage.nodes[id].glyph == glyph) event = id;
                if (event < 0) {
                    event = int(stage.nodes.size());
                    stage.nodes[parent].children.push_back(event);
                    stage.nodes.push_back(Node{parent, tick, x, glyph, -1, {}, {}});
                } else if (x >= 0) {
                    int& previous = stage.nodes[event].known;
                    if (previous >= 0 && previous != x) stage.contradiction = true;
                    previous = x;
                }
                if (x >= 0 && !(grown & bit(x))) {
                    ++stage.endpoints;
                    break;
                }
                ++stage.cells;
                stage.withheld += x < 0;
                parent = event;
            }
            stage.lengths.push_back(tick);
        }
        for (int id = 1; id < int(stage.nodes.size()); ++id) {
            stage.events.push_back(id);
        }
        std::stable_sort(stage.events.begin(), stage.events.end(), [&](int l, int r) {
            const auto& x = stage.nodes[l];
            const auto& y = stage.nodes[r];
            return std::pair(x.tick, x.known < 0) < std::pair(y.tick, y.known < 0);
        });
        return stage;
    }

    // Trace known-only reset paths with the new row stationary. A disagreement
    // forces at least one of the stationary paths to touch a changed slot.
    // If exactly one occurrence is crossed, its pull is a direct arc constraint.
    Frontier filter(const Stage& stage, Bits grown, Inspection& inspect) const {
        Frontier front(n, all);
        if (stage.contradiction) return front;
        const int x = stage.row;
        std::vector<Origin> origins;
        Deck constant_slot, constant_glyph, constant_event;
        constant_slot.fill(-1);
        constant_glyph.fill(-1);
        constant_event.fill(-1);
        for (int p = 0; p < n; ++p) {
            if (supplied[p] >= 0) {
                constant_slot[p] = supplied[p];
                constant_glyph[supplied[p]] = p;
            }
        }
        for (int id : stage.events) {
            const auto& event = stage.nodes[id];
            if (event.known < 0) continue;
            int p = sites[event.known], dest = -1, before = -1, occurrences = 0;
            Bits trace = 0;
            bool known = true;
            for (int parent = event.parent; parent; parent = stage.nodes[parent].parent) {
                const int letter = stage.nodes[parent].known;
                if (letter < 0 || !(grown & bit(letter))) {
                    known = false;
                    break;
                }
                if (letter == x) {
                    trace |= bit(p);
                    dest = p;
                    before = stage.nodes[parent].parent;
                    ++occurrences;
                }
                p = letter == x ? advance(p) : apply(letter, p, inspect);
            }
            if (!known) continue;
            if (occurrences == 0) {
                const int occupied = constant_slot[p] >= 0 && constant_slot[p] != event.glyph
                    ? p : constant_glyph[event.glyph] != p ? constant_glyph[event.glyph] : -1;
                if (occupied >= 0) {
                    inspect = {};
                    explain(stage, id, inspect);
                    explain(stage, constant_event[occupied], inspect);
                    return front;
                }
                constant_slot[p] = event.glyph;
                constant_glyph[event.glyph] = p;
                constant_event[p] = id;
            }
            Origin origin{p, event.glyph, trace, occurrences == 1 ? dest : -1, {}};
            if (occurrences == 1) {
                for (int source = 0; source < n; ++source) {
                    int slot = advance(source);
                    for (int parent = before; parent; parent = stage.nodes[parent].parent)
                        slot = apply(stage.nodes[parent].known, slot, inspect);
                    origin.from_source[source] = slot;
                }
            }
            origins.push_back(origin);
        }
        Deck by_origin, by_glyph;
        by_origin.fill(-1);
        by_glyph.fill(-1);
        for (int i = 0; i < int(origins.size()); ++i) {
            const auto& z = origins[i];
            if (z.dest >= 0) {
                Bits kept = 0;
                for (int src = 0; src < n; ++src) {
                    const int p = z.from_source[src];
                    if ((constant_glyph[z.glyph] < 0 || constant_glyph[z.glyph] == p) &&
                        (constant_slot[p] < 0 || constant_slot[p] == z.glyph)) kept |= bit(src);
                }
                front.arcs[z.dest] &= kept;
            }
            auto compare = [&](int old) {
                if (old >= 0) front.touches.push_back(z.touched | origins[old].touched);
            };
            const int old_origin = by_origin[z.stationary], old_glyph = by_glyph[z.glyph];
            if (old_origin >= 0 && origins[old_origin].glyph != z.glyph) compare(old_origin);
            if (old_glyph >= 0 && origins[old_glyph].stationary != z.stationary) compare(old_glyph);
            by_origin[z.stationary] = by_glyph[z.glyph] = i;
        }
        // Consecutive known reads provide a pull constraint even past a hole.
        for (int id : stage.events) {
            const auto& r = stage.nodes[id];
            const auto& p = stage.nodes[r.parent];
            if (p.known != x || r.known < 0) continue;
            const Bits equal = future_sources(sites[p.known]);
            front.arcs[sites[r.known]] &= p.glyph == r.glyph ? equal : all ^ equal;
        }
        std::sort(front.touches.begin(), front.touches.end());
        front.touches.erase(std::unique(front.touches.begin(), front.touches.end()), front.touches.end());
        front.finalize();
        return front;
    }

    // Match one read by pulling its origin back through the partly bound deck.
    // An ungrown letter chooses its actual read site, then uses a per-edge W4
    // partial permutation. Sharing only the edge (not the letter) is a relaxation.
    bool trace(Stage& stage, Prefix& state, Bits grown, int event, int parent, int slot,
               Inspection& inspect) {
        if (stop()) return false;
        for (; parent; parent = stage.nodes[parent].parent) {
            auto& previous = stage.nodes[parent];
            assert(previous.letter >= 0);
            if (grown & bit(previous.letter)) {
                slot = apply(previous.letter, slot, inspect);
                continue;
            }
            auto& wild = previous.wildcard;
            if (wild.pull[slot] >= 0) {
                slot = advance(wild.pull[slot]);
                continue;
            }

            Bits options = wild.choices(slot, all);
            const Bits old_changed = wild.changed;
            auto try_source = [&](int source) {
                ++state.wildcard_trials;
                wild.pull[slot] = source;
                wild.used |= bit(source);
                if (source != slot) wild.changed |= bit(source) | bit(slot);
                const bool found = trace(stage, state, grown, event, previous.parent, advance(source),
                                         inspect);
                if (!found) {
                    wild.pull[slot] = -1;
                    wild.used &= ~bit(source);
                    wild.changed = old_changed;
                }
                return found;
            };
            if ((options & bit(slot)) && try_source(slot)) return true;
            options &= ~bit(slot);
            while (options && !capped) if (try_source(take(options))) return true;
            return false;
        }

        const int glyph = stage.nodes[stage.events[event]].glyph;
        if (state.q[slot] == glyph) return read_event(stage, state, grown, event + 1, inspect);
        if (state.q[slot] >= 0 || state.reverse[glyph] >= 0) return false;
        state.q[slot] = glyph;
        state.reverse[glyph] = slot;
        state.peak_bound = std::max(state.peak_bound, ++state.bound_count);
        if (read_event(stage, state, grown, event + 1, inspect)) return true;
        state.q[slot] = state.reverse[glyph] = -1;
        --state.bound_count;
        return false;
    }

    bool read_event(Stage& stage, Prefix& state, Bits grown, int event, Inspection& inspect) {
        if (event == int(stage.events.size())) return !stop(true);
        if (stop()) return false;
        auto& r = stage.nodes[stage.events[event]];
        auto match = [&](int x) {
            ++read_trials;
            r.letter = x;
            return trace(stage, state, grown, event, r.parent, sites[x], inspect);
        };
        if (r.known >= 0) return match(r.known);
        // Try grown letters first. An unresolved letter may use any remaining
        // read site, even when it cannot yet use that letter's shared move.
        for (Bits group : {grown, (bit(a) - 1) & ~grown})
            while (group && !capped) if (match(take(group))) return true;
        return false;
    }

    bool prefix(Stage& stage, StageStats& totals, Bits grown, Prefix& state, Inspection& inspect) {
        ++prefix_calls;
        if (stage.contradiction) return false;
        bool fully_known = true;
        for (int id : stage.events) {
            auto& event = stage.nodes[id];
            event.letter = -1;
            // Failed recursion already rolls back every wildcard arc. Clear
            // arcs after a successful branch before this stage's next candidate.
            if (event.wildcard.used) event.wildcard = Partial{};
            if (event.known < 0) {
                fully_known = false;
                continue;
            }
            int p = sites[event.known], parent = event.parent;
            for (; parent; parent = stage.nodes[parent].parent) {
                const int x = stage.nodes[parent].known;
                if (x < 0 || !(grown & bit(x))) break;
                p = apply(x, p, inspect);
            }
            if (parent) {
                fully_known = false;
                continue;
            }
            const int glyph = event.glyph;
            if (state.q[p] == glyph) continue;
            const int occupied = state.q[p] >= 0 ? p : state.reverse[glyph];
            if (occupied >= 0) {
                totals.max_slots = std::max(totals.max_slots, state.bound_count);
                inspect = {};
                explain(stage, id, inspect);
                explain(stage, state.origin_event[occupied], inspect);
                return false;
            }
            state.q[p] = glyph;
            state.reverse[glyph] = p;
            state.origin_event[p] = id;
            state.peak_bound = ++state.bound_count;
        }
        if (fully_known) for (int id : stage.events) stage.nodes[id].letter = stage.nodes[id].known;
        const bool found = fully_known ? !stop() : read_event(stage, state, grown, 0, inspect);
        totals.wildcard_trials += state.wildcard_trials;
        totals.max_slots = std::max(totals.max_slots, state.peak_bound);
        return found;
    }

    void checkpoint(int depth, const Prefix& state) {
        if (std::pair(depth, state.bound_count) <= std::pair(best.checked_stage, best.slots)) return;
        best.rows = size(pinned) + depth;
        best.checked_stage = depth;
        best.slots = state.bound_count;
        best.q = state.q;
        best.moves.clear();
        for (int i = 0; i < depth; ++i) best.moves.push_back(moves[order[i]].pull);
    }

    void accept(const Stage& stage, const Prefix& state) {
        result_q = state.q;
        Bits spare = 0;
        for (int g = 0; g < n; ++g) if (state.reverse[g] < 0) spare |= bit(g);
        for (int p = 0; p < n; ++p) if (result_q[p] < 0) result_q[p] = take(spare);
        for (const auto& line : lines) {
            Deck deck = result_q;
            auto& text = result_text.emplace_back();
            int parent = 0;
            for (auto [known, glyph] : line) {
                int child = -1;
                for (int id : stage.nodes[parent].children)
                    if (stage.nodes[id].glyph == glyph) child = id;
                assert(child >= 0);
                const int x = stage.nodes[child].letter;
                assert(x >= 0 && (known < 0 || known == x) && deck[sites[x]] == glyph);
                text.push_back(x);
                Deck next;
                for (int p = 0; p < n; ++p) next[p] = deck[advance(moves[x].pull[p])];
                deck = next;
                parent = child;
            }
        }
    }

    Outcome grow(int depth, Bits grown) {
        if (stop(true)) return {};
        deepest = std::max(deepest, depth);
        last_stage = depth;
        auto& stage = stages[depth];
        auto& stats = totals[depth];
        if (depth == 0) {
            ++stats.visits;
            stats.min_upper = stats.max_upper = 1;
            Prefix state(supplied, n);
            Inspection inspect;
            if (!prefix(stage, stats, grown, state, inspect)) return {};
            checkpoint(0, state);
            if (order.empty()) { accept(stage, state); return {true, {}}; }
            return grow(1, grown);
        }
        max_free = 1;
        Inspection conflict;
        auto front = filter(stage, grown | bit(stage.row), conflict);
        ++stats.visits;
        stats.max_upper = std::max(stats.max_upper, front.upper);
        stats.min_upper = std::min(stats.min_upper, front.upper);
        stats.last_mandatory = size(front.mandatory);
        if (!front.upper) return {false, conflict};

        const int row = stage.row;
        Outcome outcome;
        bool stopped_here = false;
        auto reject = [&](const Inspection& proof) {
            if (!(proof.rows & bit(row))) {
                ++skipped_levels;
                outcome = {false, proof};
                stopped_here = true;
                return true;
            }
            front.learn(proof.by_row[row]);
            conflict.merge(proof);
            return false;
        };
        auto attempt = [&]() {
            ++front.tested;
            Prefix state(supplied, n);
            Inspection tried;
            moves[row].pull = front.sample;
            if (!prefix(stage, stats, grown | bit(row), state, tried)) {
                ++stats.rejected;
                return capped || reject(tried);
            }
            ++front.viable;
            checkpoint(depth, state);
            if (depth == int(order.size())) {
                accept(stage, state);
                outcome.found = true;
                return true;
            }
            Outcome child = grow(depth + 1, grown | bit(row));
            if (child.found || capped) {
                outcome = child;
                return true;
            }
            if ((child.conflict.rows & bit(row)) && last_stage > depth) {
                ++backjumps;
                jump_from = last_stage;
                jump_to = depth;
            }
            return reject(child.conflict);
        };
        for (int k = std::max(0, size(front.mandatory)); k <= 4; ++k) {
            if (k == 1) continue;
            if (enumerate_supports(front, front.mandatory, front.optional,
                                   k - size(front.mandatory), attempt)) break;
        }
        stats.tested += front.tested;
        stats.prefix_viable += front.viable;
        stats.learned += front.learned;
        stats.projection_skips += front.projection_skips;
        if (outcome.found || capped || stopped_here) return outcome;
        // The surviving search and the incoming filter both contribute to the proof.
        conflict.forget(row);
        return {false, conflict};
    }

    template<class Attempt>
    bool enumerate_supports(Frontier& front, Bits support, Bits rest, int need, Attempt& attempt) {
        if (stop()) return true;
        if (need > 0) {
            while (size(rest) >= need) {
                const int p = take(rest);
                if (enumerate_supports(front, support | bit(p), rest, need - 1, attempt)) return true;
            }
            return false;
        }
        for (Bits touch : front.touches) if (!(touch & support)) return false;
        std::array<int, 4> cells{};
        int k = 0;
        for (Bits left = support; left;) cells[k++] = take(left);
        auto assigned = cells;
        do {
            bool legal = true;
            for (int i = 0; i < k; ++i)
                if (cells[i] == assigned[i] || !(front.arcs[cells[i]] & bit(assigned[i]))) legal = false;
            if (!legal) continue;
            for (int i = 0; i < k; ++i) front.sample[cells[i]] = assigned[i];
            const bool quit = !front.prunes(support) && attempt();
            for (int i = 0; i < k; ++i) front.sample[cells[i]] = cells[i];
            if (quit) return true;
        } while (std::next_permutation(assigned.begin(), assigned.begin() + k));
        return false;
    }

    void write_key(std::ostream& out) const {
        out << "{\"q\":";
        array_json(out, std::vector<int>(result_q.begin(), result_q.begin() + n));
        out << ",\"T\":[";
        for (int x = 0; x < a; ++x) {
            if (x) out << ',';
            const auto& row = moves[x].pull;
            array_json(out, std::vector<int>(row.begin(), row.begin() + n));
        }
        out << "],\"plaintext\":[";
        for (size_t i = 0; i < result_text.size(); ++i) {
            if (i) out << ',';
            array_json(out, result_text[i]);
        }
        out << "]}\n";
    }
};
} // namespace

int main(int argc, char** argv) {
    assert(argc == 6);
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
    std::ifstream input(argv[1]);
    std::ofstream stats(argv[2]), key(argv[3]);
    assert(input && stats && key);
    Growth solver(input, std::stod(argv[4]), std::stod(argv[5]));
    solver.run(stats, key);
}
