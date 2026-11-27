// Complete lazy origin search for the synthetic width-four card puzzle.
// A pull arc dest -> source means deck_after[dest] = deck_before[(source+1)%n].
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cassert>
#include <csignal>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <numeric>
#include <set>
#include <string>
#include <sys/time.h>
#include <tuple>
#include <vector>

#ifdef __APPLE__
#include <pthread.h>
#endif

namespace {
constexpr int MaxCards = 83;
constexpr int MaxLevels = 4096;
using Mask = __uint128_t;
using Reasons = std::bitset<MaxLevels>;
using Points = std::array<int, MaxCards>;

Mask bit(int p) { return Mask{1} << p; }
int count(Mask bits) {
    return std::popcount(static_cast<uint64_t>(bits)) + std::popcount(static_cast<uint64_t>(bits >> 64));
}
int first(Mask bits) {
    const auto low = static_cast<uint64_t>(bits);
    return low ? std::countr_zero(low) : 64 + std::countr_zero(static_cast<uint64_t>(bits >> 64));
}
double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}
double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }

enum Phase { Build, Trace, Branch, Touch, Watch, Unwind, Finish, PhaseCount };
volatile std::sig_atomic_t phase = Build;
volatile std::sig_atomic_t samples[PhaseCount]{};
void sample(int) {
    const auto index = phase;
    samples[index] = samples[index] + 1;
}
void profile() {
    struct sigaction action{};
    action.sa_handler = sample;
    action.sa_flags = SA_RESTART;
    sigemptyset(&action.sa_mask);
    assert(sigaction(SIGPROF, &action, nullptr) == 0);
    itimerval timer{};
    timer.it_value.tv_usec = timer.it_interval.tv_usec = 10000;
    assert(setitimer(ITIMER_PROF, &timer, nullptr) == 0);
}

struct Row {
    Points pull, inverse, level{};
    std::array<Mask, MaxCards> allowed{};
    Mask used = 0, moved = 0, required = 0;
    std::vector<int> assigned_levels, active;
    std::vector<Points> menus;
    std::array<std::array<uint16_t, MaxCards>, 4> matches{};
    Points active_index;
    uint16_t remaining = 0;
    int policy = -1;  // -1 free; 0 exact support; 1 fully pinned.

    Row() {
        pull.fill(-1);
        inverse.fill(-1);
        active_index.fill(-1);
    }

    void put(int dest, int src, int decision) {
        assert(pull[dest] < 0 && inverse[src] < 0);
        pull[dest] = src;
        inverse[src] = dest;
        used |= bit(src);
        level[dest] = decision;
        if (dest != src) moved |= bit(dest) | bit(src);
        if (decision) assigned_levels.push_back(decision);
        if (policy == 0 && active_index[dest] >= 0) remaining &= matches[active_index[dest]][src];
    }

    void undo(int dest, int src, Mask prior_moved, uint16_t prior_remaining) {
        if (level[dest]) assigned_levels.pop_back();
        pull[dest] = inverse[src] = -1;
        level[dest] = 0;
        used &= ~bit(src);
        moved = prior_moved;
        remaining = prior_remaining;
    }

    Mask domain(int dest) const {
        if (policy == 0) {
            Mask values = 0;
            for (int src : active)
                if (remaining & matches[active_index[dest]][src]) values |= bit(src);
            return values;
        }
        assert(policy == -1);
        const Mask support = moved | required;
        const Mask here = bit(dest);
        const Mask next_support = support | here;
        const int width = count(next_support);
        Mask candidates = 0;
        if (width < 4) candidates = allowed[dest];
        if (width == 4) candidates = allowed[dest] & next_support;
        candidates &= ~here;
        if (!(support & here)) candidates |= allowed[dest] & here;
        return candidates & ~used;
    }

    // Unconditional position constraints and earlier read decisions are the
    // only possible reasons a candidate is missing from this row.
    void explain(Reasons& reasons) const {
        for (int decision : assigned_levels) reasons.set(decision);
    }

    void init(int n) {
        const Mask all = bit(n) - 1;
        std::fill_n(allowed.begin(), n, all);
    }

    bool finish_setup(int n) {
        if (policy == 1) {
            for (int p = 0; p < n; ++p) {
                if (!(allowed[p] & bit(pull[p]))) return false;
                allowed[p] = bit(pull[p]);
            }
        }
        if (policy != 0) return true;
        for (int p = 0; p < n; ++p) {
            if (std::find(active.begin(), active.end(), p) != active.end()) continue;
            if (!(allowed[p] & bit(p))) return false;
            put(p, p, 0);
            allowed[p] = bit(p);
        }
        for (int i = 0; i < int(active.size()); ++i) active_index[active[i]] = i;
        auto perm = active;
        do {
            Points key = pull;
            bool valid = true;
            for (int i = 0; i < int(active.size()); ++i) {
                const int dest = active[i], src = perm[i];
                if (dest == src || !(allowed[dest] & bit(src))) valid = false;
                key[dest] = src;
            }
            if (valid) {
                const auto flag = uint16_t(1 << menus.size());
                for (int i = 0; i < int(active.size()); ++i) matches[i][perm[i]] |= flag;
                remaining |= flag;
                menus.push_back(key);
            }
        } while (std::next_permutation(perm.begin(), perm.end()));
        for (int p : active) allowed[p] = domain(p);
        return remaining != 0;
    }
};

struct Deck {
    int incoming = -1;
    int depth = 0;
    std::vector<int> outgoing;
};
struct Read {
    int parent, child, glyph, known, clock, body;
};
struct Route {
    std::vector<int> actions;
    std::vector<Mask> reachable;
    int start, target, reset_slot, width_score;
    size_t id;
};
struct WatchPoint {
    int cell, clock, pos;
};
struct WatchChange {
    int route;
    WatchPoint previous;
};
struct Result {
    bool found = false;
    Reasons conflict;
};

template<class Range>
void array_json(std::ostream& out, const Range& range) {
    const char* delimiter = "[";
    for (auto value : range) {
        out << delimiter << value;
        delimiter = ",";
    }
    out << (delimiter[0] == '[' ? "[]" : "]");
}

class Search {
public:
    Search(std::istream& in, std::ostream& keys, double cap, double pilot, double deadline, bool all_keys,
           std::string pilot_name)
        : keys(keys), cap(cap), pilot(pilot), deadline(deadline), all_keys(all_keys),
          pilot_name(std::move(pilot_name)), cpu_start(cpu()), awake_start(awake()) {
        int bodies;
        in >> n >> a >> bodies;
        assert(2 <= n && n <= MaxCards && 1 <= a && a <= n && bodies >= 1);
        all = bit(n) - 1;
        rows.resize(a);
        sites.resize(a);
        read_root.resize(n);
        reset.resize(n);
        active_nodes.resize(a);
        identity_nodes.resize(a);
        touch_at_row.resize(a);
        touch_at_cell.resize(a * n);
        watched.resize(a * n);
        for (int& site : sites) in >> site;
        assert(std::set<int>(sites.begin(), sites.end()).size() == sites.size());
        for (int p = 0; p < n; ++p) {
            in >> reset[p];
            assert(reset[p] >= 0 && reset[p] < n);
            read_root[reset[p]] = p;
        }
        assert(std::set<int>(reset.begin(), reset.end()).size() == reset.size());
        for (int x = 0; x < a; ++x) {
            Row& row = rows[x];
            row.init(n);
            int mode;
            in >> mode;
            row.policy = mode;
            if (mode == 0) {
                int k;
                in >> k;
                assert(0 <= k && k <= 4);
                row.active.resize(k);
                for (int& p : row.active) in >> p;
                assert(std::is_sorted(row.active.begin(), row.active.end()));
                assert(std::set<int>(row.active.begin(), row.active.end()).size() == row.active.size());
            }
            if (mode != 1) continue;
            for (int p = 0; p < n; ++p) {
                int src;
                in >> src;
                assert(0 <= src && src < n);
                if (row.inverse[src] >= 0) invalid = true;
                else row.put(p, src, 0);
            }
            if (count(row.moved) > (x ? 4 : 0)) invalid = true;
        }
        decks.emplace_back();
        for (int b = 0; b < bodies; ++b) {
            lines.emplace_back();
            int length, parent = 0;
            in >> length;
            for (int t = 0; t < length; ++t) {
                int x, glyph;
                in >> x >> glyph;
                assert(in && -1 <= x && x < a && 0 <= glyph && glyph < n);
                int edge = -1;
                for (int id : decks[parent].outgoing)
                    if (reads[id].glyph == glyph) edge = id;
                if (edge < 0) {
                    edge = static_cast<int>(reads.size());
                    const int child = static_cast<int>(decks.size());
                    decks[parent].outgoing.push_back(edge);
                    decks.push_back(Deck{edge, t + 1, {}});
                    reads.push_back(Read{parent, child, glyph, x, t, b});
                } else if (x >= 0) {
                    if (reads[edge].known >= 0 && reads[edge].known != x) invalid = true;
                    reads[edge].known = x;
                }
                lines.back().push_back(edge);
                parent = reads[edge].child;
            }
        }
        letters.resize(reads.size(), -1);
        letter_levels.resize(reads.size());
        order.resize(reads.size());
        std::iota(order.begin(), order.end(), 0);
        std::stable_sort(order.begin(), order.end(), [&](int left, int right) {
            const Read& p = reads[left];
            const Read& q = reads[right];
            return std::tuple(p.clock, p.known < 0, p.body) < std::tuple(q.clock, q.known < 0, q.body);
        });
        by_read.resize(reads.size() + 1);
        if (!invalid) prepare();
        build_cpu = cpu() - cpu_start;
        phase = Branch;
    }

    void run(std::ostream& receipt) {
        if (!invalid && !stop_now()) static_read(0);
        phase = Finish;
        const char* status = capped ? "CAPPED" : witnesses ? (all_keys ? "ENUMERATED" : "KEY") : "KEYLESS";
        receipt.precision(12);
        receipt << "{\"status\":\"" << status << "\",\"solver_cpu_seconds\":" << cpu() - cpu_start
                << ",\"awake_seconds\":" << awake() - awake_start << ",\"build_cpu_seconds\":" << build_cpu
                << ",\"keys\":" << witnesses << ",\"nodes\":" << nodes << ",\"letter_trials\":" << letter_trials
                << ",\"trace_steps\":" << trace_steps << ",\"route_calls\":" << route_calls
                << ",\"corridor_rejections\":" << corridor_rejects << ",\"touch_rejections\":" << touch_rejects
                << ",\"watched_steps\":" << watched_steps << ",\"watched_conflicts\":" << watched_conflicts
                << ",\"backjumps\":" << backjumps << ",\"static_routes\":" << routes.size()
                << ",\"touch_clauses\":" << touches.size() << ",\"max_static_routes_matched\":" << max_static
                << ",\"unique_reads\":" << reads.size() << ",\"max_reads\":" << max_reads
                << ",\"max_read_clock\":" << max_clock
                << ",\"max_depth\":" << max_depth << ",\"invalid_before_search\":" << (invalid ? "true" : "false")
                << ",\"starting_slots_consulted\":";
        write_mask(receipt, consulted | build_consulted);
        receipt << ",\"trace_starting_slots\":";
        write_mask(receipt, consulted);
        receipt << ",\"preprocessing_starting_slots\":";
        write_mask(receipt, build_consulted);
        receipt << ",\"active_arc_trials_by_row\":";
        array_json(receipt, active_nodes);
        receipt << ",\"identity_arc_trials_by_row\":";
        array_json(receipt, identity_nodes);
        receipt << ",\"nodes_by_read\":";
        array_json(receipt, std::vector<uint64_t>(by_read.begin(), by_read.begin() + max_reads + 1));
        receipt << ",\"cpu_samples_10ms\":{\"build\":" << samples[Build] << ",\"trace\":" << samples[Trace]
                << ",\"branch\":" << samples[Branch] << ",\"touch\":" << samples[Touch]
                << ",\"watch\":" << samples[Watch]
                << ",\"unwind\":" << samples[Unwind] << ",\"finish\":" << samples[Finish] << "}}\n";
    }

private:
    std::ostream& keys;
    double cap, pilot, deadline;
    bool all_keys;
    std::string pilot_name;
    double cpu_start, awake_start, build_cpu = 0;
    bool capped = false, invalid = false, pilot_written = false;
    int n = 0, a = 0, depth = 0, max_depth = 0, max_static = 0, max_reads = 0, max_clock = -1;
    Mask all = 0, consulted = 0, build_consulted = 0;
    uint64_t witnesses = 0, nodes = 0, letter_trials = 0, trace_steps = 0, route_calls = 0;
    uint64_t corridor_rejects = 0, touch_rejects = 0, backjumps = 0, polls = 0;
    uint64_t watched_steps = 0, watched_conflicts = 0;
    std::vector<int> sites, reset, read_root, letters, letter_levels, order;
    std::vector<uint64_t> active_nodes, identity_nodes, by_read;
    std::vector<Deck> decks;
    std::vector<Read> reads;
    std::vector<Row> rows;
    std::vector<std::vector<int>> lines, touches, touch_at_row, touch_at_cell;
    std::vector<Route> routes;
    std::vector<std::vector<int>> watched;
    std::vector<WatchPoint> route_watches;
    std::vector<WatchChange> watch_trail;

    int forward(int p) const { return p + 1 == n ? 0 : p + 1; }
    int backward(int p) const { return p == 0 ? n - 1 : p - 1; }
    double elapsed_cpu() const { return cpu() - cpu_start; }

    void write_mask(std::ostream& out, Mask mask) {
        std::vector<int> values;
        while (mask) {
            values.push_back(first(mask));
            mask &= mask - 1;
        }
        array_json(out, values);
    }

    bool stop_now() {
        if (capped || (witnesses && !all_keys)) return true;
        const double time = elapsed_cpu();
        if (!pilot_written && pilot > 0 && time >= pilot) {
            std::ofstream out(pilot_name);
            out.precision(12);
            out << "{\"solver_cpu_seconds\":" << time << ",\"nodes\":" << nodes
                << ",\"nodes_per_cpu_second\":" << nodes / time << ",\"linear_projected_nodes\":"
                << nodes * cap / time << ",\"max_reads\":" << max_reads
                << ",\"max_static_routes_matched\":" << max_static
                << ",\"max_read_clock\":" << max_clock << ",\"keys\":" << witnesses << "}\n";
            out.flush();
            assert(out);
            pilot_written = true;
        }
        capped = time >= cap || awake() >= deadline;
        return capped;
    }

    bool stop() {
        return capped || (witnesses && !all_keys) || ((++polls & 1023) == 1 && stop_now());
    }

    void forbid_adjacent_arcs() {
        for (const Read& r : reads) {
            const int parent_edge = decks[r.parent].incoming;
            if (r.known < 0 || parent_edge < 0) continue;
            const Read& parent = reads[parent_edge];
            if (parent.known < 0) continue;
            const Mask same = bit(backward(sites[parent.known]));
            rows[parent.known].allowed[sites[r.known]] &= r.glyph == parent.glyph ? same : (all ^ same);
        }
    }

    void make_touch(const std::vector<int>& actions, int offset, int normalized, std::set<std::vector<int>>& unique) {
        if (actions.size() > 32) return;
        std::vector<int> cells;
        for (int i = 0; i < int(actions.size()); ++i) {
            const int row = actions[i], p = (normalized + 2*n - (offset + i + 1) % n) % n;
            if (rows[row].policy == 0 && rows[row].active_index[p] >= 0) return;
            if (rows[row].policy == 1 && rows[row].pull[p] != p) return;
            if (rows[row].policy == -1 && (rows[row].allowed[p] & ~bit(p))) cells.push_back(row * n + p);
        }
        std::sort(cells.begin(), cells.end());
        cells.erase(std::unique(cells.begin(), cells.end()), cells.end());
        if (cells.empty()) invalid = true;
        else unique.insert(std::move(cells));
    }

    void add_route(std::vector<int> actions, int start, int target, int slot, int base,
                   std::set<std::vector<int>>& unique_touches) {
        if (actions.empty()) {
            if (start != target) invalid = true;
            return;
        }
        const int begin_shifted = (start + base) % n;
        const int end_shifted = (target + base + int(actions.size())) % n;
        if (begin_shifted != end_shifted) {
            make_touch(actions, base, begin_shifted, unique_touches);
            make_touch(actions, base, end_shifted, unique_touches);
        }
        routes.push_back({std::move(actions), {}, start, target, slot, 0, routes.size()});
    }

    void make_routes() {
        std::set<std::vector<int>> unique_touches;
        std::set<std::pair<int, int>> seen;
        for (const auto& line : lines) {
            Points last_glyph, last_slot;
            last_glyph.fill(-1);
            last_slot.fill(-1);
            std::vector<int> known;
            int base = 0;
            for (int id : line) {
                const Read& r = reads[id];
                if (r.known < 0) {
                    base = r.clock + 1;
                    known.clear();
                    last_glyph.fill(-1);
                    last_slot.fill(-1);
                    continue;
                }
                const int target = sites[r.known], shifted = (target + r.clock) % n;
                if (base == 0 && seen.emplace(-1, id).second) {
                    const int p = read_root[r.glyph];
                    build_consulted |= bit(p);
                    add_route(known, p, target, p, 0, unique_touches);
                }
                const int earlier = last_glyph[r.glyph];
                if (earlier >= 0 && seen.emplace(earlier, id).second) {
                    const Read& end = reads[earlier];
                    add_route(std::vector<int>(known.begin() + end.clock - base, known.end()),
                              sites[end.known], target, -1, end.clock, unique_touches);
                }
                const int same_slot = last_slot[shifted];
                if (same_slot >= 0 && reads[same_slot].glyph != r.glyph) {
                    const int begin = reads[same_slot].clock;
                    make_touch(std::vector<int>(known.begin() + begin - base, known.end()),
                               begin, shifted, unique_touches);
                }
                last_glyph[r.glyph] = last_slot[shifted] = id;
                known.push_back(r.known);
            }
        }
        bool changed;
        do {
            changed = false;
            for (const auto& clause : unique_touches) {
                int candidate = -1, available = 0;
                bool satisfied = false;
                for (int cell : clause) {
                    const Row& row = rows[cell / n];
                    const int p = cell % n;
                    if (row.required & bit(p)) {
                        satisfied = true;
                        break;
                    }
                    if (row.domain(p) & ~bit(p)) {
                        candidate = cell;
                        ++available;
                    }
                }
                if (satisfied || available > 1) continue;
                if (!available) {
                    invalid = true;
                    return;
                }
                rows[candidate / n].required |= bit(candidate % n);
                changed = true;
            }
        } while (changed);
        for (Row& row : rows) if (count(row.required) > 4) invalid = true;
        for (const auto& clause : unique_touches) {
            const auto forced = [&](int cell) { return bool(rows[cell / n].required & bit(cell % n)); };
            if (std::any_of(clause.begin(), clause.end(), forced)) continue;
            const int id = static_cast<int>(touches.size());
            touches.push_back(clause);
            int last = -1;
            for (int cell : clause) {
                touch_at_cell[cell].push_back(id);
                if (cell / n != last) touch_at_row[cell / n].push_back(id);
                last = cell / n;
            }
        }
        for (Row& row : rows) {
            if (row.policy != -1) continue;
            for (int p = 0; p < n; ++p) row.allowed[p] = row.domain(p);
        }
    }

    // Static layered reachability deliberately ignores correlations between
    // multiple occurrences of a row. Every real route remains in the corridor.
    bool corridor(Route& route) {
        route.reachable.push_back(bit(route.start));
        for (int x : route.actions) {
            const Mask previous = route.reachable.back();
            if (previous == all) {
                route.reachable.push_back(all);
                continue;
            }
            const Mask sources = (previous >> 1) | ((previous & 1) << (n-1));
            Mask next = 0;
            for (int p = 0; p < n; ++p) {
                if (rows[x].allowed[p] & sources) next |= bit(p);
            }
            route.reachable.push_back(next);
        }
        if (!(route.reachable.back() & bit(route.target))) return false;
        Mask after = bit(route.target);
        for (int i = int(route.actions.size()) - 1; i >= 0; --i) {
            const Mask before = route.reachable[i];
            const Mask sources = (before >> 1) | ((before & 1) << (n-1));
            Mask merged = 0;
            int worst = 0;
            while (after) {
                const int p = first(after);
                after &= after - 1;
                const Mask values = rows[route.actions[i]].allowed[p] & sources;
                worst = std::max(worst, count(values));
                merged |= values;
            }
            route.width_score += std::max(0, worst - 1);
            after = ((merged << 1) & all) | (merged >> (n-1));
            route.reachable[i] = after;
        }
        return true;
    }

    void prepare() {
        forbid_adjacent_arcs();
        for (auto& row : rows) if (!row.finish_setup(n)) invalid = true;
        if (invalid) return;
        make_routes();
        if (invalid) return;
        for (auto& route : routes) if (!corridor(route)) invalid = true;
        std::stable_sort(routes.begin(), routes.end(), [](const Route& p, const Route& q) {
            return std::tuple(p.width_score, p.actions.size(), p.reset_slot < 0, p.id) <
                   std::tuple(q.width_score, q.actions.size(), q.reset_slot < 0, q.id);
        });
        for (int i = 0; i < int(routes.size()); ++i) {
            const Route& route = routes[i];
            const WatchPoint next = watch_route(route, int(route.actions.size()) - 1, route.target);
            route_watches.push_back(next);
            if (next.cell >= 0) watched[next.cell].push_back(i);
            if (next.cell == -2) invalid = true;
        }
    }

    WatchPoint watch_route(const Route& route, int clock, int pos) {
        for (; clock >= 0; --clock) {
            ++watched_steps;
            const int x = route.actions[clock], source = rows[x].pull[pos];
            if (source < 0) return {x*n + pos, clock, pos};
            pos = forward(source);
            if (!(route.reachable[clock] & bit(pos))) return {-2, clock, pos};
        }
        return {pos == route.start ? -1 : -2, -1, pos};
    }

    int update_watches(int cell) {
        auto& bucket = watched[cell];
        while (!bucket.empty()) {
            const int index = bucket.back();
            const WatchPoint old = route_watches[index];
            const WatchPoint next = watch_route(routes[index], old.clock, old.pos);
            if (next.cell == -2) return index;
            watch_trail.push_back({index, old});
            bucket.pop_back();
            route_watches[index] = next;
            if (next.cell >= 0) watched[next.cell].push_back(index);
        }
        return -1;
    }

    void rollback_watches(size_t mark) {
        while (watch_trail.size() > mark) {
            const WatchChange change = watch_trail.back();
            watch_trail.pop_back();
            const int cell = route_watches[change.route].cell;
            if (cell >= 0) {
                assert(watched[cell].back() == change.route);
                watched[cell].pop_back();
            }
            route_watches[change.route] = change.previous;
            watched[change.previous.cell].push_back(change.route);
        }
    }

    void explain_route(int index, Reasons& conflict) const {
        const Route& route = routes[index];
        int pos = route.target;
        for (int i = int(route.actions.size()) - 1; i >= 0; --i) {
            const Row& row = rows[route.actions[i]];
            assert(row.pull[pos] >= 0);
            if (row.level[pos]) conflict.set(row.level[pos]);
            pos = forward(row.pull[pos]);
            if (!(route.reachable[i] & bit(pos))) return;
        }
    }

    bool touch_possible(int id) const {
        for (int cell : touches[id]) {
            const Row& row = rows[cell / n];
            const int p = cell % n;
            if ((row.moved & bit(p)) || (row.pull[p] < 0 && count(row.moved | row.required) < 4)) return true;
        }
        return false;
    }

    int blocked_touch(int x, int p, int source, Mask old) {
        if (rows[x].policy != -1) return -1;
        const std::vector<int>* clauses = nullptr;
        if (p == source) clauses = &touch_at_cell[x * n + p];
        else if (count(old | rows[x].required) < 4 && count(rows[x].moved | rows[x].required) == 4)
            clauses = &touch_at_row[x];
        if (!clauses) return -1;
        for (int id : *clauses) if (!touch_possible(id)) return id;
        return -1;
    }

    Result static_read(int index) {
        while (index < int(routes.size()) && route_watches[index].cell == -1) {
            if (routes[index].reset_slot >= 0) consulted |= bit(routes[index].reset_slot);
            ++index;
        }
        max_static = std::max(max_static, index);
        if (stop()) return {};
        if (index == int(routes.size())) return chronological(0);
        const Route& route = routes[index];
        if (route.reset_slot >= 0) consulted |= bit(route.reset_slot);
        return match(index, 0, -1, int(route.actions.size()) - 1, route.target, route.start, {});
    }

    Result chronological(int event) {
        max_reads = std::max(max_reads, event);
        if (stop()) return {};
        if (event == int(order.size())) {
            phase = Finish;
            if (all_keys) enumerate(0);
            else finish_one();
            return {true, {}};
        }
        const Read& read = reads[order[event]];
        if (read.known >= 0) return emit(event, read.known, 0);
        Result combined;
        const int level = ++depth;
        max_depth = std::max(max_depth, depth);
        for (int x = 0; x < a; ++x) {
            ++letter_trials;
            Result part = emit(event, x, level);
            if (stop()) break;
            if (!part.found && !part.conflict[level]) {
                ++backjumps;
                --depth;
                return part;
            }
            combined.found |= part.found;
            combined.conflict |= part.conflict;
        }
        combined.conflict.reset(level);
        --depth;
        return combined;
    }

    Result emit(int event, int x, int choice) {
        const int id = order[event];
        const Read& read = reads[id];
        letters[id] = x;
        letter_levels[id] = choice;
        Reasons proof;
        if (choice) proof.set(choice);
        return match(-1, event, read.parent, read.clock - 1, sites[x], read_root[read.glyph], proof);
    }

    Result match(int index, int event, int deck, int clock, int pos, int start, Reasons proof) {
        phase = Trace;
        ++route_calls;
        if (stop()) return {};
        const Route* route = index < 0 ? nullptr : &routes[index];
        for (; clock >= 0; --clock) {
            ++trace_steps;
            int x, parent = -1;
            if (route) {
                x = route->actions[clock];
            } else {
                const int edge = decks[deck].incoming;
                x = letters[edge];
                parent = reads[edge].parent;
                if (letter_levels[edge]) proof.set(letter_levels[edge]);
            }
            Row& row = rows[x];
            const int source = row.pull[pos];
            if (source < 0) {
                const Mask prior = route ? route->reachable[clock] : (clock ? all : bit(start));
                const Mask admissible = (prior >> 1) | ((prior & 1) << (n-1));
                return branch(index, event, parent, clock, pos, start, x, admissible, proof);
            }
            if (row.level[pos]) proof.set(row.level[pos]);
            pos = forward(source);
            deck = parent;
            if (route && !(route->reachable[clock] & bit(pos))) {
                ++corridor_rejects;
                return {false, proof};
            }
        }
        if (!route) consulted |= bit(pos) | bit(start);
        if (pos != start) return {false, proof};
        if (route) return static_read(index + 1);
        max_clock = std::max(max_clock, reads[order[event]].clock);
        return chronological(event + 1);
    }

    Result branch(int index, int event, int deck, int clock, int p, int start, int x, Mask admissible,
                  const Reasons& proof) {
        phase = Branch;
        Row& row = rows[x];
        Mask choices = row.domain(p) & admissible;
        Result combined{false, proof};
        if (choices != (admissible & row.allowed[p])) row.explain(combined.conflict);
        const int level = ++depth;
        max_depth = std::max(max_depth, depth);
        const Mask moved = row.moved;
        const uint16_t remaining = row.remaining;
        while (choices) {
            const int source = choices & bit(p) ? p : first(choices);
            choices &= ~bit(source);
            ++nodes;
            ++(source == p ? identity_nodes[x] : active_nodes[x]);
            ++by_read[event];
            const size_t mark = watch_trail.size();
            row.put(p, source, level);
            phase = Touch;
            const int conflict = blocked_touch(x, p, source, moved);
            Result part;
            if (conflict >= 0) {
                ++touch_rejects;
                for (int cell : touches[conflict]) rows[cell / n].explain(part.conflict);
            } else {
                phase = Watch;
                const int watch_conflict = update_watches(x*n + p);
                if (watch_conflict >= 0) {
                    ++watched_conflicts;
                    explain_route(watch_conflict, part.conflict);
                } else {
                    part = match(index, event, deck, clock - 1, forward(source), start, proof | Reasons{}.set(level));
                }
            }
            phase = Unwind;
            rollback_watches(mark);
            row.undo(p, source, moved, remaining);
            if (stop()) break;
            if (!part.found && !part.conflict[level]) {
                if (choices) ++backjumps;
                --depth;
                return part;
            }
            combined.found |= part.found;
            combined.conflict |= part.conflict;
        }
        combined.conflict.reset(level);
        --depth;
        return combined;
    }

    void output_key(const std::vector<Points>& moves) {
        ++witnesses;
        keys << "{\"q\":";
        array_json(keys, reset);
        keys << ",\"T\":[";
        for (int x = 0; x < a; ++x) {
            if (x) keys << ',';
            array_json(keys, std::vector<int>(moves[x].begin(), moves[x].begin() + n));
        }
        keys << "],\"plaintext\":[";
        for (size_t b = 0; b < lines.size(); ++b) {
            if (b) keys << ',';
            std::vector<int> word;
            for (int id : lines[b]) word.push_back(letters[id]);
            array_json(keys, word);
        }
        keys << "]}\n";
    }

    void finish_one() {
        std::vector<Points> moves;
        for (const Row& row : rows) {
            if (row.policy == 0) {
                assert(row.remaining);
                moves.push_back(row.menus[std::countr_zero(row.remaining)]);
                continue;
            }
            moves.push_back(row.pull);
            Points& completed = moves.back();
            // A partial injection consists of cycles and paths. Closing each
            // path adds no moved vertices. All other slots can stay put.
            for (int p = 0; p < n; ++p) {
                if (!(row.moved & bit(p)) || row.inverse[p] >= 0) continue;
                int end = p;
                while (completed[end] >= 0) end = completed[end];
                completed[end] = p;
            }
            for (int p = 0; p < n; ++p) if (completed[p] < 0) completed[p] = p;
        }
        output_key(moves);
    }

    void enumerate(int cell) {
        if (stop()) return;
        while (cell < a*n && rows[cell / n].pull[cell % n] >= 0) ++cell;
        if (cell == a*n) {
            std::vector<Points> moves;
            for (const Row& row : rows) moves.push_back(row.pull);
            output_key(moves);
            return;
        }
        Row& row = rows[cell / n];
        const int p = cell % n;
        const Mask moved = row.moved;
        const uint16_t remaining = row.remaining;
        Mask choices = row.domain(p);
        while (choices && !capped) {
            const int src = first(choices);
            choices &= choices - 1;
            row.put(p, src, 0);
            enumerate(cell + 1);
            row.undo(p, src, moved, remaining);
        }
    }
};
} // namespace

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    if (argc != 9) return 2;
    const std::string mode = argv[1];
    if (mode != "first" && mode != "all") return 2;
    std::ifstream input(argv[2]);
    std::ofstream keys(argv[3]), receipt(argv[4]);
    if (!input || !keys || !receipt) return 2;
    profile();
    Search search(input, keys, std::stod(argv[5]), std::stod(argv[6]), std::stod(argv[7]), mode == "all", argv[8]);
    search.run(receipt);
    keys.flush();
    receipt.flush();
    return keys && receipt ? 0 : 2;
}
