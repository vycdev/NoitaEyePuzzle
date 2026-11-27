// Infer the moved positions of each synthetic W4 puzzle row before checking its permutations.
#define main cd1917_standalone_main
#include "pi1920_inner.inc"
#undef main

#include <deque>
#include <map>
#include <sstream>
#include <unordered_map>

namespace {

constexpr int RouteLimit = 6;
constexpr uint64_t FirstNodeCap = 4096;
constexpr uint64_t LeafNodeCap = 16384;
constexpr uint64_t CoreNodeCap = 4096;
constexpr int DeferredInterval = 32;
constexpr uint32_t EmptySet = 0x0fffffff;  // four unused 7-bit slots (127)
constexpr uint32_t Unassigned = std::numeric_limits<uint32_t>::max();
using Rows = uint64_t;

Rows row_bit(int row) { return Rows{1} << row; }

uint32_t pack(Mask positions) {
    uint32_t key = EmptySet;
    for (int shift = 0; positions; shift += 7, positions &= positions - 1) {
        key ^= (127 ^ first(positions)) << shift;
    }
    return key;
}

Mask unpack(uint32_t key) {
    Mask positions = 0;
    while ((key & 127) != 127) {
        positions |= bit(key & 127);
        if (!(key >>= 7)) break;
    }
    return positions;
}

struct Frame {
    int mode;
    std::vector<int> values;
};

struct Event {
    int letter, glyph;
};

struct Puzzle {
    int n, a;
    std::vector<int> sites, reset, origins, frequency;
    std::vector<Frame> fixed;
    std::vector<std::vector<Event>> bodies;
    std::string message_wire;
    bool inconsistent = false;

    explicit Puzzle(std::istream& input) {
        int body_count;
        input >> n >> a >> body_count;
        assert(input && n >= 2 && n <= MaxCards && a >= 1 && a <= 63 && a <= n && body_count > 0);
        sites.resize(a);
        reset.resize(n);
        origins.resize(n);
        frequency.resize(a);
        fixed.resize(a);
        for (int& site : sites) input >> site;
        for (int p = 0; p < n; ++p) {
            input >> reset[p];
            origins.at(reset[p]) = p;
        }
        for (auto& frame : fixed) {
            input >> frame.mode;
            int width = frame.mode == 1 ? n : 0;
            if (frame.mode == 0) input >> width;
            frame.values.resize(width);
            for (int& value : frame.values) input >> value;
        }
        // Merge known letters across bodies with a common ciphertext prefix.
        using Prefix = std::map<int, int>;
        std::vector<Prefix> children(1);
        std::vector<int> known(1, -1);
        std::vector<std::vector<int>> references;
        std::ostringstream raw;
        for (int b = 0; b < body_count; ++b) {
            int length;
            input >> length;
            raw << length << '\n';
            references.emplace_back();
            int vertex = 0;
            for (int i = 0; i < length; ++i) {
                int letter, glyph;
                input >> letter >> glyph;
                assert(input && letter >= -1 && letter < a && glyph >= 0 && glyph < n);
                raw << letter << ' ' << glyph << '\n';
                const auto [it, added] = children[vertex].try_emplace(glyph, static_cast<int>(children.size()));
                vertex = it->second;
                if (added) {
                    children.emplace_back();
                    known.push_back(-1);
                }
                if (i == 0) {
                    const auto site = std::find(sites.begin(), sites.end(), origins[glyph]);
                    if (site == sites.end()) inconsistent = true;
                    else {
                        const int observed = static_cast<int>(site - sites.begin());
                        inconsistent |= letter >= 0 && letter != observed;
                        letter = observed;
                    }
                }
                if (letter >= 0) {
                    inconsistent |= known[vertex] >= 0 && known[vertex] != letter;
                    known[vertex] = letter;
                    ++frequency[letter];
                }
                references.back().push_back(vertex);
            }
        }
        message_wire = std::move(raw).str();
        std::istringstream messages(message_wire);
        for (const auto& body : references) {
            int length, original;
            messages >> length;
            bodies.emplace_back(length);
            for (int i = 0; i < length; ++i) {
                auto& event = bodies.back()[i];
                messages >> original >> event.glyph;
                event.letter = known[body[i]];
            }
        }
    }

    std::string wire(const std::vector<uint32_t>& assignment) const {
        std::ostringstream out;
        out << n << ' ' << a << ' ' << bodies.size() << '\n';
        for (int value : sites) out << value << ' ';
        out << '\n';
        for (int value : reset) out << value << ' ';
        out << '\n';
        for (int x = 0; x < a; ++x) {
            const auto& row = fixed[x];
            if (row.mode == -1 && assignment[x] != Unassigned) {
                Mask active = unpack(assignment[x]);
                out << "0 " << count(active);
                for (; active; active &= active - 1) out << ' ' << first(active);
            } else {
                out << row.mode;
                if (row.mode == 0) out << ' ' << row.values.size();
                for (int pos : row.values) out << ' ' << pos;
            }
            out << '\n';
        }
        out << message_wire;
        return std::move(out).str();
    }
};

struct ShortRoute {
    int start, end;
    std::vector<int> actions;
    Rows used;
};

struct Layer {
    Mask stationary = 0;
    std::array<Mask, MaxCards> active{};
};

struct Clause {
    std::vector<std::pair<int, Mask>> literals;
    Rows used;
};

struct Domain {
    std::array<Mask, MaxCards> arcs{};
    std::array<int, MaxCards> weights{};
    std::vector<Layer> projections;
    std::vector<Mask> unary_touches;
    std::vector<uint32_t> candidates;
    Mask must = 0, dont = 0, fixed_support = 0;
    bool fixed = false;
    uint64_t size = 0;
};

class PositionSearch {
public:
    PositionSearch(Puzzle puzzle, std::ostream& keys, double cap, double pilot, double deadline,
                   bool enumerate, std::string pilot_path)
        : puzzle(std::move(puzzle)), keys(keys), cap(cap), pilot(pilot), deadline(deadline),
          enumerate(enumerate), pilot_path(std::move(pilot_path)), started(cpu()), awake_start(awake()),
          n(this->puzzle.n), a(this->puzzle.a), all(bit(n) - 1), domains(a), assignment(a, Unassigned),
          routes_at_row(a), clauses_at_row(a), nogoods_at_depth(a) {}

    void run(bool prepare_only) {
        prepare();
        if (prepare_only || impossible || interrupted) return;
        if (rank.empty()) {
            leaf(FirstNodeCap, 0);
        } else {
            visit(0, 0);
        }
        while (!deferred.empty() && !stop()) retry();
    }

    void receipt(std::ostream& out) const {
        const char* status = interrupted ? "CAPPED" : witnesses ? (enumerate ? "ENUMERATED" : "KEY") : "KEYLESS";
        out.precision(12);
        out << "{\"status\":\"" << status
            << "\",\"stop_reason\":\"" << (pilot_rejected ? "pilot-projection" : interrupted ? "budget" : "finished")
            << "\",\"solver_cpu_seconds\":" << cpu() - started << ",\"awake_seconds\":" << awake() - awake_start
            << ",\"route_prep_cpu_seconds\":" << route_cpu << ",\"candidate_cpu_seconds\":" << candidate_cpu
            << ",\"candidate_ranking_cpu_seconds\":" << ranking_cpu << ",\"inner_cpu_seconds\":" << inner_cpu
            << ",\"inner_build_cpu_seconds\":" << inner_build_cpu << ",\"outer_local_cpu_seconds\":" << local_cpu
            << ",\"proof_inner_cpu_seconds\":" << proof_cpu << ",\"inner_calls\":" << inner_calls
            << ",\"inner_proof_calls\":" << proof_calls << ",\"inner_capped\":" << inner_capped
            << ",\"inner_keyless\":" << inner_keyless << ",\"inner_arc_trials\":" << arc_trials
            << ",\"inner_max_reads\":" << max_reads << ",\"inner_max_read_clock\":" << max_clock
            << ",\"inner_max_static_routes\":" << max_routes << ",\"keys\":" << witnesses
            << ",\"outer_assignments\":" << assignments << ",\"rows_decided\":" << max_decisions
            << ",\"rows_decided_at_witness\":" << witness_depth << ",\"nogoods\":" << nogoods
            << ",\"route_nogoods\":" << route_nogoods << ",\"shortened_inner_nogoods\":" << shortened
            << ",\"backjumps\":" << backjumps << ",\"nogood_hits\":" << nogood_hits
            << ",\"pending_leaves\":" << deferred.size() << ",\"leaf_retries\":" << retries
            << ",\"root_branches_closed\":" << root_closed << ",\"short_routes\":" << routes.size()
            << ",\"touch_clauses\":" << clauses.size() << ",\"inference_keyless\":"
            << (impossible ? "true" : "false") << ",\"row_order\":";
        array_json(out, rank);
        out << ",\"attempts_by_depth\":";
        array_json(out, attempts_by_depth);
        out << ",\"candidate_counts\":[";
        for (int x = 0; x < a; ++x) out << (x ? "," : "") << domains[x].size;
        out << "],\"mandatory_positions\":[";
        for (int x = 0; x < a; ++x) {
            if (x) out << ',';
            print_mask(out, domains[x].must);
        }
        out << "],\"forbidden_positions\":[";
        for (int x = 0; x < a; ++x) {
            if (x) out << ',';
            print_mask(out, domains[x].dont);
        }
        out << "],\"starting_slots_consulted\":";
        print_mask(out, consulted);
        out << ",\"inner_samples_10ms\":[";
        for (int i = 0; i < PhaseCount; ++i) out << (i ? "," : "") << inner_samples[i];
        out << "]}\n";
    }

    void audit(std::istream& truth, std::ostream& out) const {
        out << "{\"rows\":[";
        for (int x = 0; x < a; ++x) {
            int len;
            truth >> len;
            Mask truth_support = 0;
            for (int i = 0; i < len; ++i) {
                int p;
                truth >> p;
                truth_support |= bit(p);
            }
            assert(truth);
            const Domain& domain = domains[x];
            const bool survived = !impossible && !interrupted && (domain.fixed
                ? truth_support == domain.fixed_support
                : std::find(domain.candidates.begin(), domain.candidates.end(), pack(truth_support))
                    != domain.candidates.end());
            out << (x ? "," : "") << "{\"row\":" << x
                << ",\"candidates\":" << domain.size << ",\"survived\":" << (survived ? "true" : "false") << '}';
        }
        out << "]}\n";
    }

private:
    Puzzle puzzle;
    std::ostream& keys;
    double cap, pilot, deadline;
    bool enumerate;
    std::string pilot_path;
    double started, awake_start;
    int n, a;
    Mask all;
    std::vector<Domain> domains;
    std::vector<uint32_t> assignment;
    std::vector<int> rank;
    std::vector<ShortRoute> routes;
    std::vector<Clause> clauses;
    std::vector<std::vector<int>> routes_at_row, clauses_at_row;
    using Nogood = std::vector<std::pair<int, uint32_t>>;
    std::vector<std::unordered_multimap<uint32_t, Nogood>> nogoods_at_depth;
    struct Deferred { std::vector<uint32_t> rows; uint64_t budget; };
    std::deque<Deferred> deferred;
    bool impossible = false, interrupted = false, pilot_written = false, pilot_rejected = false;
    uint64_t witnesses = 0, assignments = 0, root_closed = 0, arc_trials = 0, retries = 0;
    uint64_t inner_calls = 0, proof_calls = 0, inner_capped = 0, inner_keyless = 0;
    uint64_t nogoods = 0, route_nogoods = 0, shortened = 0, backjumps = 0, nogood_hits = 0;
    int projection_depth = 0;
    int max_decisions = 0, witness_depth = -1, max_reads = 0, max_clock = -1, max_routes = 0;
    double route_cpu = 0, candidate_cpu = 0, ranking_cpu = 0, inner_cpu = 0;
    double inner_build_cpu = 0, local_cpu = 0, proof_cpu = 0;
    std::array<int, PhaseCount> inner_samples{};
    std::vector<uint64_t> attempts_by_depth;
    Mask consulted = 0;

    int rot(int p, int delta) const { return (p + delta + n) % n; }
    Mask advanced(Mask positions) const { return (positions >> 1) | ((positions & 1) << (n - 1)); }

    static void print_mask(std::ostream& out, Mask mask) {
        std::vector<int> values;
        for (; mask; mask &= mask - 1) values.push_back(first(mask));
        array_json(out, values);
    }

    bool stop() {
        if (interrupted || (witnesses && !enumerate)) return true;
        const double elapsed = cpu() - started;
        if (pilot > 0 && !pilot_written && elapsed >= pilot) {
            const uint64_t root_size = projection_depth < int(rank.size()) ? domains[rank[projection_depth]].size : 1;
            const double projection = elapsed * root_size / std::max<uint64_t>(1, root_closed);
            pilot_rejected = projection > 12000;
            std::ofstream out(pilot_path);
            out.precision(12);
            out << "{\"cpu_seconds\":" << elapsed << ",\"first_row_candidates\":" << root_size
                << ",\"first_row_branches_closed\":" << root_closed
                << ",\"first_branching_row\":" << (projection_depth < int(rank.size()) ? rank[projection_depth] : -1)
                << ",\"exhaustive_root_projection_cpu_seconds\":" << projection
                << ",\"rows_decided\":" << max_decisions << ",\"max_reads\":" << max_reads
                << ",\"root_projection_stopped\":" << (pilot_rejected ? "true" : "false") << "}\n";
            out.close();
            assert(out);
            pilot_written = true;
        }
        interrupted = pilot_rejected || elapsed >= cap || awake() >= deadline;
        return interrupted;
    }

    void add_touch(const std::vector<int>& actions, int normal, int offset,
                   std::set<std::vector<std::pair<int, Mask>>>& unique) const {
        std::vector<Mask> points(a);
        for (size_t i = 0; i < actions.size(); ++i) {
            points[actions[i]] |= bit(rot(normal, -((offset + int(i) + 1) % n)));
        }
        std::vector<std::pair<int, Mask>> literals;
        for (int x = 0; x < a; ++x) if (points[x]) literals.emplace_back(x, points[x]);
        unique.insert(std::move(literals));
    }

    void extract_routes() {
        std::set<std::tuple<int, int, std::vector<int>>> unique_routes;
        std::set<std::vector<std::pair<int, Mask>>> unique_touches;
        auto add_route = [&](const auto& actions, int start, int end, int offset) {
            if (actions.empty()) {
                impossible |= start != end;
                return;
            }
            unique_routes.emplace(start, end, actions);
            const int normalized_end = (end + actions.size()) % n;
            if (start != normalized_end) {
                add_touch(actions, start, offset, unique_touches);
                add_touch(actions, normalized_end, offset, unique_touches);
            }
        };
        for (const auto& line : puzzle.bodies) {
            for (int t = 0; t < int(line.size()); ++t) {
                const auto [x, glyph] = line[t];
                if (x < 0) continue;
                const int end = puzzle.sites[x];
                if (t == 0) {
                    consulted |= bit(puzzle.origins[glyph]);
                    add_route(std::vector<int>{}, puzzle.origins[glyph], end, 0);
                }
                std::vector<int> actions;
                for (int u = t - 1; u >= std::max(0, t - RouteLimit); --u) {
                    const auto [before, earlier_glyph] = line[u];
                    if (before < 0) break;
                    actions.insert(actions.begin(), before);
                    const int start = puzzle.sites[before];
                    if (u + 1 == t) {
                        const Mask source = bit(rot(start, -1));
                        domains[before].arcs[end] &= earlier_glyph == glyph ? source : all ^ source;
                    }
                    if (earlier_glyph == glyph) add_route(actions, start, end, 0);
                    if (earlier_glyph != glyph && start == rot(end, t - u)) {
                        add_touch(actions, start, 0, unique_touches);
                    }
                    if (u == 0) {
                        consulted |= bit(puzzle.origins[glyph]);
                        add_route(actions, puzzle.origins[glyph], end, 0);
                    }
                }
            }
        }
        for (const auto& [start, end, actions] : unique_routes) {
            Rows used = 0;
            for (int x : actions) used |= row_bit(x);
            const int id = static_cast<int>(routes.size());
            routes.push_back({start, end, actions, used});
            for (int x = 0; x < a; ++x) if (used & row_bit(x)) routes_at_row[x].push_back(id);
        }
        for (const auto& literals : unique_touches) {
            Rows used = 0;
            for (const auto& [x, positions] : literals) {
                (void)positions;
                used |= row_bit(x);
                clauses_at_row[x].push_back(static_cast<int>(clauses.size()));
            }
            clauses.push_back({literals, used});
        }
    }

    void tighten(Mask& target, Mask allowed, bool& changed) {
        const Mask next = target & allowed;
        changed |= target != next;
        target = next;
        impossible |= next == 0;
    }

    void restrict_source(Domain& domain, int src, Mask dest, bool& changed) {
        for (Mask other = all & ~dest; other; other &= other - 1) {
            tighten(domain.arcs[first(other)], all ^ bit(src), changed);
        }
    }

    void propagate_row(Domain& domain, bool& changed) {
        std::array<Mask, MaxCards> inverse{};
        for (int p = 0; p < n; ++p) {
            const Mask options = domain.arcs[p];
            if (!options) {
                impossible = true;
                return;
            }
            const Mask stationary = bit(p);
            if (!(options & stationary)) domain.must |= stationary;
            if (options == stationary) domain.dont |= stationary;
            if (count(options) == 1) restrict_source(domain, first(options), stationary, changed);
            for (Mask sources = options; sources; sources &= sources - 1) inverse[first(sources)] |= stationary;
        }
        for (int p = 0; p < n; ++p) {
            const Mask dest = inverse[p];
            if (!dest) impossible = true;
            if (count(dest) == 1) tighten(domain.arcs[first(dest)], bit(p), changed);
        }
        if (count(domain.must) > 4 || (domain.must & domain.dont)) impossible = true;
        if (count(domain.must) == 4) {
            for (int p = 0; p < n; ++p) {
                tighten(domain.arcs[p], (domain.must & bit(p)) ? domain.must & ~bit(p) : bit(p), changed);
            }
        }
    }

    Mask next_positions(int x, Mask before, uint32_t key) const {
        const Domain& domain = domains[x];
        const Mask sources = advanced(before);
        if (key == Unassigned) {
            Mask next = 0;
            for (int p = 0; p < n; ++p) if (domain.arcs[p] & sources) next |= bit(p);
            return next;
        }
        const Mask moved = unpack(key);
        Mask next = sources & ~moved;
        for (Mask dest = moved; dest; dest &= dest - 1) {
            const int p = first(dest);
            if (domain.arcs[p] & sources & moved & ~bit(p)) next |= bit(p);
        }
        return next;
    }

    bool relaxed_route(const ShortRoute& route) const {
        Mask positions = bit(route.start);
        for (int x : route.actions) {
            positions = next_positions(x, positions, assignment[x]);
            if (!positions) return false;
        }
        return positions & bit(route.end);
    }

    void project(const ShortRoute& route, bool& changed, bool store) {
        const int length = static_cast<int>(route.actions.size());
        std::array<Mask, RouteLimit + 1> reach{};
        reach[0] = bit(route.start);
        for (int i = 0; i < length; ++i) {
            reach[i + 1] = next_positions(route.actions[i], reach[i], Unassigned);
        }
        if (!(reach[length] & bit(route.end))) {
            impossible = true;
            return;
        }
        Mask after = bit(route.end);
        for (int i = length - 1; i >= 0; --i) {
            auto& domain = domains[route.actions[i]];
            const Mask sources = advanced(reach[i]);
            Mask active_dest = 0, active_source = 0;
            Layer layer;
            for (Mask dest = after; dest; dest &= dest - 1) {
                const int p = first(dest);
                const Mask valid = domain.arcs[p] & sources;
                if (!valid) continue;
                active_dest |= bit(p);
                active_source |= valid;
                if (store) {
                    layer.stationary |= valid & bit(p);
                    layer.active[p] = valid & ~bit(p);
                }
            }
            if (!active_dest || !active_source) {
                impossible = true;
                return;
            }
            if (count(active_dest) == 1) tighten(domain.arcs[first(active_dest)], active_source, changed);
            if (count(active_source) == 1) restrict_source(domain, first(active_source), active_dest, changed);
            if (store && count(layer.stationary) <= 4) domain.projections.push_back(layer);
            after = ((active_source << 1) & all) | (active_source >> (n - 1));
        }
    }

    void constrain_touches(bool& changed, bool final) {
        for (const auto& clause : clauses) {
            std::pair<int, Mask> last;
            int possible = 0, alternatives = 0;
            bool met = false;
            for (const auto& [x, positions] : clause.literals) {
                const Domain& domain = domains[x];
                met |= (positions & domain.must) != 0;
                const Mask options = positions & ~domain.dont;
                if (!options) continue;
                last = {x, options};
                ++possible;
                alternatives += count(options);
            }
            if (met) continue;
            if (!possible) {
                impossible = true;
                return;
            }
            if (possible == 1 && count(last.second) == 1) {
                const auto [x, positions] = last;
                const int p = first(positions);
                tighten(domains[x].arcs[p], all ^ bit(p), changed);
            }
            if (!final) continue;
            if (possible == 1) domains[last.first].unary_touches.push_back(last.second);
            for (const auto& [x, positions] : clause.literals) {
                for (Mask bits = positions & ~domains[x].dont; bits; bits &= bits - 1) {
                    domains[x].weights[first(bits)] += 60 / alternatives;
                }
            }
        }
    }

    bool legal_support(const Domain& domain, Mask moved) const {
        if ((moved & domain.dont) || (domain.must & ~moved)) return false;
        for (Mask options : domain.unary_touches) if (!(options & moved)) return false;
        for (const Layer& layer : domain.projections) {
            if (layer.stationary & ~moved) continue;
            bool compatible = false;
            for (Mask dest = moved; dest && !compatible; dest &= dest - 1) {
                compatible = (layer.active[first(dest)] & moved) != 0;
            }
            if (!compatible) return false;
        }
        std::array<int, 4> positions{}, perm{};
        int size = 0;
        for (Mask bits = moved; bits; bits &= bits - 1) {
            const int p = first(bits);
            if (!(domain.arcs[p] & moved & ~bit(p))) return false;
            perm[size] = positions[size] = p;
            ++size;
        }
        do {
            bool valid = true;
            for (int i = 0; i < size; ++i) {
                if (positions[i] == perm[i] || !(domain.arcs[positions[i]] & bit(perm[i]))) {
                    valid = false;
                    break;
                }
            }
            if (valid) return true;
        } while (std::next_permutation(perm.begin(), perm.begin() + size));
        return false;
    }

    void combinations(Domain& domain, Mask available, Mask moved, int left) {
        if (!left) {
            if (legal_support(domain, moved)) domain.candidates.push_back(pack(moved));
            return;
        }
        for (; count(available) >= left; available &= available - 1) {
            const Mask here = available & -available;
            combinations(domain, available ^ here, moved | here, left - 1);
            if (interrupted) return;
        }
    }

    void prepare() {
        impossible = puzzle.inconsistent;
        if (impossible) consulted = all;
        const double prep = cpu();
        for (int x = 0; x < a; ++x) {
            auto& domain = domains[x];
            std::fill_n(domain.arcs.begin(), n, all);
            const Frame& frame = puzzle.fixed[x];
            if (frame.mode == -1) continue;
            domain.fixed = true;
            if (frame.mode == 0) {
                for (int p : frame.values) domain.fixed_support |= bit(p);
                for (int p = 0; p < n; ++p) domain.arcs[p] = domain.fixed_support & bit(p)
                    ? domain.fixed_support & ~bit(p) : bit(p);
            } else {
                for (int p = 0; p < n; ++p) {
                    domain.arcs[p] = bit(frame.values[p]);
                    if (p != frame.values[p]) domain.fixed_support |= bit(p);
                }
            }
            domain.size = 1;
        }
        if (impossible) {
            route_cpu = cpu() - prep;
            return;
        }
        extract_routes();
        bool changed;
        do {
            changed = false;
            for (auto& domain : domains) propagate_row(domain, changed);
            if (impossible) break;
            for (const auto& route : routes) {
                project(route, changed, false);
                if (impossible) break;
            }
            if (!impossible) constrain_touches(changed, false);
        } while (changed && !impossible && !stop());
        if (!impossible && !interrupted) {
            for (const auto& route : routes) project(route, changed, true);
            constrain_touches(changed, true);
        }
        route_cpu = cpu() - prep;
        if (impossible || interrupted) return;
        for (int x = 0; x < a; ++x) {
            Domain& domain = domains[x];
            if (domain.fixed) continue;
            const double start = cpu();
            const int forced = count(domain.must);
            for (int width : {0, 2, 3, 4}) {
                if (width >= forced) combinations(domain, all & ~(domain.must | domain.dont),
                                                  domain.must, width - forced);
            }
            candidate_cpu += cpu() - start;
            domain.size = domain.candidates.size();
            if (!domain.size) impossible = true;
            rank.push_back(x);
            if (stop()) return;
        }
        std::sort(rank.begin(), rank.end(), [&](int x, int y) {
            return std::tuple(domains[x].size, -puzzle.frequency[x], x) <
                   std::tuple(domains[y].size, -puzzle.frequency[y], y);
        });
        attempts_by_depth.resize(rank.size());
        while (projection_depth < int(rank.size()) && domains[rank[projection_depth]].size == 1) {
            ++projection_depth;
        }
    }

    void order_candidates(int x) {
        Domain& domain = domains[x];
        if (!std::any_of(domain.weights.begin(), domain.weights.end(), [](int weight) { return weight != 0; })) {
            return;
        }
        const double start = cpu();
        const int max_score = 4 * *std::max_element(domain.weights.begin(), domain.weights.end());
        std::vector<std::vector<uint32_t>> buckets(max_score + 1);
        for (uint32_t key : domain.candidates) {
            int score = 0;
            for (Mask moved = unpack(key); moved; moved &= moved - 1) score += domain.weights[first(moved)];
            buckets[score].push_back(key);
        }
        auto iter = domain.candidates.begin();
        for (auto bucket = buckets.rbegin(); bucket != buckets.rend(); ++bucket) {
            iter = std::copy(bucket->begin(), bucket->end(), iter);
        }
        ranking_cpu += cpu() - start;
    }

    Rows local_conflict(int x, Rows decided) const {
        for (int id : clauses_at_row[x]) {
            const Clause& clause = clauses[id];
            bool met = false;
            for (const auto& [row, positions] : clause.literals) {
                const auto& domain = domains[row];
                const Mask options = assignment[row] == Unassigned
                    ? domain.fixed ? domain.fixed_support : all & ~domain.dont
                    : unpack(assignment[row]);
                if (options & positions) {
                    met = true;
                    break;
                }
            }
            if (!met) return clause.used & decided;
        }
        for (int id : routes_at_row[x]) {
            if (!relaxed_route(routes[id])) return routes[id].used & decided;
        }
        return 0;
    }

    enum class CheckStatus { Key, Keyless, Capped };
    struct Check { CheckStatus status; Rows traced; std::string keys; uint64_t witnesses; };

    Check check(uint64_t node_cap, bool all_keys, bool proof) {
        if (stop()) return {CheckStatus::Capped, 0, {}, 0};
        const double start = cpu();
        const double checkpoint = !pilot_written && pilot > 0 && start - started < pilot
            ? std::min(cap, pilot) : cap;
        std::istringstream wire(puzzle.wire(assignment));
        std::ostringstream discarded, output;
        pi_node_limit = node_cap;
        pi_trace_rows = pi_failed_corridors = 0;
        std::array<int, PhaseCount> before{};
        for (int i = 0; i < PhaseCount; ++i) before[i] = samples[i];
        phase = Build;
        Search inner(wire, output, std::max(0.0, checkpoint - (cpu() - started)), 0, deadline, all_keys, "");
        inner.run(discarded);
        for (int i = 0; i < PhaseCount; ++i) inner_samples[i] += samples[i] - before[i];
        ++inner_calls;
        arc_trials += inner.nodes;
        max_reads = std::max(max_reads, inner.max_reads);
        max_clock = std::max(max_clock, inner.max_clock);
        max_routes = std::max(max_routes, inner.max_static);
        consulted |= inner.consulted | inner.build_consulted;
        const double elapsed = cpu() - start;
        inner_cpu += elapsed;
        inner_build_cpu += inner.build_cpu;
        if (proof) {
            ++proof_calls;
            proof_cpu += elapsed;
        }
        if (inner.capped) {
            ++inner_capped;
            return {CheckStatus::Capped, pi_trace_rows, {}, 0};
        }
        if (inner.witnesses) {
            return {CheckStatus::Key, pi_trace_rows, std::move(output).str(), inner.witnesses};
        }
        ++inner_keyless;
        return {CheckStatus::Keyless, pi_failed_corridors ? pi_failed_corridors : pi_trace_rows, {}, 0};
    }

    void accept(const Check& check, int depth) {
        keys << check.keys;
        assert(keys);
        witnesses += check.witnesses;
        witness_depth = depth;
    }

    Rows minimize(Rows decided, Rows trace, int depth) {
        // Trace masks only propose assumptions to drop. The native exhaustive
        // recheck is the certificate that the remaining assumptions suffice.
        Rows core = decided;
        auto test = [&](Rows trial) {
            std::vector<std::pair<int, uint32_t>> removed;
            for (Rows drop = decided & ~trial; drop; drop &= drop - 1) {
                const int row = std::countr_zero(drop);
                removed.emplace_back(row, assignment[row]);
                assignment[row] = Unassigned;
            }
            const Check result = check(CoreNodeCap, false, true);
            for (const auto& [row, key] : removed) assignment[row] = key;
            if (result.status == CheckStatus::Keyless) core = trial;
        };
        const Rows candidate = trace & core;
        if (candidate != core) test(candidate);
        if (core && !stop()) {
            for (int k = depth - 1; k >= 0; --k) {
                if (!(core & row_bit(rank[k]))) continue;
                test(core & ~row_bit(rank[k]));
                break;
            }
        }
        shortened += core != decided;
        return core;
    }

    void learn(Rows core, bool from_route) {
        ++nogoods;
        route_nogoods += from_route;
        if (!core) return;
        Nogood items;
        int deepest = 0;
        for (int j = 0; j < int(rank.size()); ++j) {
            const int row = rank[j];
            if (!(core & row_bit(row))) continue;
            assert(assignment[row] != Unassigned);
            items.emplace_back(row, assignment[row]);
            deepest = j;
        }
        const uint32_t key = items.back().second;
        nogoods_at_depth[deepest].emplace(key, std::move(items));
    }

    bool seen_nogood(int depth, uint32_t support) {
        const auto [begin, end] = nogoods_at_depth[depth].equal_range(support);
        for (auto it = begin; it != end; ++it) {
            if (std::all_of(it->second.begin(), it->second.end(), [&](const auto& pair) {
                return assignment[pair.first] == pair.second;
            })) {
                ++nogood_hits;
                return true;
            }
        }
        return false;
    }

    void leaf(uint64_t cap_nodes, int depth) {
        Check result = check(cap_nodes, enumerate, false);
        if (result.status == CheckStatus::Key) accept(result, depth);
        if (result.status == CheckStatus::Capped && !stop()) {
            const uint64_t doubled = cap_nodes > UINT64_MAX / 2 ? UINT64_MAX : 2 * cap_nodes;
            deferred.push_back({assignment, doubled});
        }
    }

    void retry() {
        Deferred trial = std::move(deferred.front());
        deferred.pop_front();
        assignment.swap(trial.rows);
        ++retries;
        leaf(trial.budget, static_cast<int>(rank.size()));
        assignment.swap(trial.rows);
    }

    struct Visit { bool jump = false; Rows conflict = 0; };

    Visit visit(int depth, Rows decided) {
        if (stop()) return {};
        const int x = rank[depth];
        if (!ordered[x]) {
            order_candidates(x);
            ordered[x] = true;
        }
        const Rows current = decided | row_bit(x);
        const bool is_leaf = depth + 1 == int(rank.size());
        for (uint32_t key : domains[x].candidates) {
            if (stop()) break;
            assignment[x] = key;
            ++assignments;
            ++attempts_by_depth[depth];
            max_decisions = std::max(max_decisions, depth + 1);
            const double start_local = cpu();
            const bool known_bad = seen_nogood(depth, key);
            const Rows route = known_bad ? 0 : local_conflict(x, current);
            local_cpu += cpu() - start_local;
            Visit returned;
            if (route) {
                learn(route, true);
                returned = {true, route};
            } else if (!known_bad) {
                Check result = check(is_leaf ? LeafNodeCap : FirstNodeCap, is_leaf && enumerate, false);
                if (result.status == CheckStatus::Key) {
                    if (!enumerate || is_leaf) accept(result, depth + 1);
                    else returned = visit(depth + 1, current);
                } else if (result.status == CheckStatus::Keyless) {
                    const Rows core = minimize(current, result.traced, depth + 1);
                    learn(core, false);
                    returned = {true, core};
                } else if (!stop()) {
                    if (is_leaf) {
                        deferred.push_back({assignment, 2 * LeafNodeCap});
                        if (deferred.size() >= DeferredInterval) retry();
                    } else {
                        returned = visit(depth + 1, current);
                    }
                }
            }
            assignment[x] = Unassigned;
            if (returned.jump && !(returned.conflict & row_bit(x))) {
                ++backjumps;
                return returned;
            }
            if (depth == projection_depth && !stop() && deferred.empty()) ++root_closed;
        }
        return {};
    }

    std::array<bool, 64> ordered{};
};

}  // namespace

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    if (argc != 10) return 2;
    const std::string mode = argv[1];
    if (mode != "first" && mode != "all" && mode != "audit") return 2;
    std::ifstream input(argv[2]);
    std::ofstream keys(argv[3]), receipt(argv[4]);
    if (!input || !keys || !receipt) return 2;
    const double cap = std::stod(argv[5]);
    const double pilot = std::stod(argv[6]);
    const double deadline = std::stod(argv[7]);
    profile();
    PositionSearch search(Puzzle(input), keys, cap, pilot, deadline, mode == "all", argv[8]);
    search.run(mode == "audit");
    search.receipt(receipt);
    if (mode == "audit") {
        std::ifstream truth(argv[9]);
        assert(truth);
        search.audit(truth, keys);
    }
    keys.flush();
    receipt.flush();
    return keys && receipt ? 0 : 2;
}
