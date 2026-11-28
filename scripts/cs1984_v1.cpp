// Step 1982's membership search with fixed, space-relative cube facts.
// The existing site, support and push fields carry the literals. Only the
// root receipt changes. The search and glyph propagation remain unchanged.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <limits>
#include <map>
#include <memory>
#include <numeric>
#include <optional>
#include <random>
#include <stdexcept>
#include <string>
#include <tuple>
#include <unordered_map>
#include <utility>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif

namespace {
using Mask = __uint128_t;
constexpr int Cards = 83;
constexpr int Letters = 27;
constexpr int OrdinaryClue = -2;
constexpr unsigned char Normal = 1, Space = 2, Either = 3;
using Domains = std::array<Mask, Cards>;
using Slots = std::array<int, Cards>;

Mask bit(int p) { return Mask{1} << p; }

int count(Mask m) {
    return std::popcount(static_cast<uint64_t>(m)) +
           std::popcount(static_cast<uint64_t>(m >> 64));
}

int take(Mask& m) {
    assert(m);
    const uint64_t low = static_cast<uint64_t>(m);
    const int p = low ? std::countr_zero(low) :
        64 + std::countr_zero(static_cast<uint64_t>(m >> 64));
    m &= m - 1;
    return p;
}

int first(Mask m) { return take(m); }
bool one(Mask m) { return m && !(m & (m - 1)); }

double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }
double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

std::string decimal(Mask value) {
    std::string digits;
    do {
        digits += static_cast<char>('0' + value % 10);
        value /= 10;
    } while (value);
    std::reverse(digits.begin(), digits.end());
    return digits;
}

Mask product(int n, int k) {
    Mask result = 1;
    for (int i = 0; i < k; ++i)
        result *= n - i;
    return result;
}

template <typename Collection>
void array_json(std::ostream& out, const Collection& value) {
    bool comma = false;
    out << '[';
    for (const auto& x : value) {
        if (comma)
            out << ',';
        comma = true;
        out << x;
    }
    out << ']';
}

struct Event {
    int parent, glyph, clue, clock;
    std::vector<int> children;
    int subtree = 1;
};

struct State {
    Domains reset{};
    Domains names{}, move_domains{};
    Slots push{};
    Mask possible_sites{}, required_sites{}, bound_reads{};
    Mask possible_move{}, required_move{};
    std::vector<unsigned char> action;
};

struct CribEdge {
    int other;
    Slots destination;
};

struct CribOption {
    std::vector<int> positions;
    Mask occupied_reset = 0, occupied_sites = 0, blocked_sites = 0;
};

struct CribComponent {
    std::vector<int> variables;
    std::vector<CribOption> options;
};

struct OpeningPair {
    int first_name, second_name, lead, tail;
    bool same_glyph, crosses_space;

    auto operator<=>(const OpeningPair&) const = default;
};

struct Snapshot {
    bool available = false;
    std::vector<int> reset_sizes, name_sizes, move_sizes;
    uint64_t bank_count = 0;
    int connected = 0, last_clock = -1, forced = 0, spaces = 0;
    int reset_bits = 0, required_sites = 0, possible_sites = 0, bound_read_sites = 0;
    int required_move = 0, possible_move = 0, learned_arrows = 0;
    uint64_t node = 0;
};

bool augment(int v, const Domains& domains, Slots& owner, Mask& seen) {
    Mask available = domains[v] & ~seen;
    while (available) {
        const int p = take(available);
        const Mask b = bit(p);
        if (seen & b)
            continue;
        seen |= b;
        if (owner[p] < 0 || augment(owner[p], domains, owner, seen)) {
            owner[p] = v;
            return true;
        }
    }
    return false;
}

bool matching(Domains& domains, int variables, int n, bool filter, Slots* result = nullptr) {
    Slots order{}, owner{}, pos{};
    std::iota(order.begin(), order.begin() + variables, 0);
    std::stable_sort(order.begin(), order.begin() + variables,
        [&](int x, int y) { return count(domains[x]) < count(domains[y]); });
    owner.fill(-1);
    Mask used = 0;
    for (int i = 0; i < variables; ++i) {
        const int v = order[i];
        if (Mask free = domains[v] & ~used) {
            const int p = first(free);
            used |= bit(p);
            owner[p] = v;
        } else {
            Mask seen = 0;
            if (!augment(v, domains, owner, seen))
                return false;
            // An augmenting path preserves every previously occupied slot.
            used |= seen & ~used;
        }
    }
    for (int p = 0; p < n; ++p)
        if (owner[p] >= 0)
            pos[owner[p]] = p;
    if (result)
        *result = pos;
    if (filter) {
        assert(variables == n);
        // In a perfect matching an alternative edge survives exactly when it
        // lies on an alternating cycle relative to the chosen matching.
        Domains reach{};
        for (int p = 0; p < n; ++p)
            reach[p] = domains[owner[p]];
        for (int mid = 0; mid < n; ++mid) {
            const Mask via = bit(mid);
            for (int p = 0; p < n; ++p)
                if (reach[p] & via)
                    reach[p] |= reach[mid];
        }
        for (int v = 0; v < n; ++v) {
            Mask scan = domains[v];
            const Mask back = bit(pos[v]);
            while (scan) {
                const int p = take(scan);
                if (!(reach[p] & back))
                    domains[v] &= ~bit(p);
            }
        }
    }
    return true;
}

class Solver {
public:
    Solver(std::istream& in, std::ostream& output, double cpu_cap, double deadline,
           uint64_t key_limit, std::ostream& progress)
        : out(output), log(progress), cap(cpu_cap), stop_at(deadline),
          max_mechanics(key_limit), start_cpu(cpu()), start_awake(awake()) {
        int messages;
        in >> n >> a >> width >> messages;
        if (!in || n < 3 || n > Cards || a < 2 || a > Letters || 2 * a > n ||
            width < 0 || width > n || messages < 1)
            throw std::runtime_error("invalid puzzle packet header");
        full = bit(n) - 1;
        highest = bit(n - 1);
        initial.possible_sites = initial.possible_move = full;
        initial.push.fill(-1);
        initial.reset.fill(full);
        initial.names.fill(full);
        initial.move_domains.fill(full);
        for (int x = 0; x < a; ++x) {
            const int p = slot(in, n);
            if (p >= 0)
                initial.names[x] = bit(p);
        }
        for (int p = 0; p < n; ++p) {
            const int g = slot(in, n);
            if (g < 0)
                continue;
            if (!(initial.reset[g] & bit(p)))
                static_impossible = true;
            initial.reset[g] = bit(p);
        }
        for (int dst = 0; dst < n; ++dst) {
            const int source = slot(in, n);
            if (source < 0)
                continue;
            if (initial.push[source] >= 0)
                static_impossible = true;
            initial.push[source] = dst;
        }
        initial.required_move = read_mask(in);
        const Mask excluded = read_mask(in);
        if (initial.required_move & excluded)
            throw std::runtime_error("contradictory supplied support membership");
        initial.possible_move = full & ~excluded;
        for (int p = 0; p < n; ++p)
            supplied_arrows += initial.push[p] >= 0 && initial.push[p] != p;
        const bool rotation_free = !initial.required_move && !excluded &&
            std::all_of(initial.push.begin(), initial.push.begin() + n, [](int p) { return p < 0; }) &&
            std::all_of(initial.reset.begin(), initial.reset.begin() + n,
                        [&](Mask d) { return d == full; }) &&
            std::all_of(initial.names.begin(), initial.names.begin() + a,
                        [&](Mask d) { return d == full; });
        if (rotation_free && max_mechanics == 1)
            initial.names[a - 1] = bit(0);
        lines.resize(messages);
        for (auto& line : lines) {
            int length;
            in >> length;
            if (!in || length < 1)
                throw std::runtime_error("empty or invalid message");
            int parent = -1;
            for (int t = 0; t < length; ++t) {
                int clue;
                if (!(in >> clue) || clue < OrdinaryClue || clue >= a)
                    throw std::runtime_error("invalid opening clue");
                const int glyph = slot(in, n);
                if (glyph < 0)
                    throw std::runtime_error("missing glyph");
                auto& children = parent < 0 ? roots : events[parent].children;
                auto hit = std::find_if(children.begin(), children.end(),
                    [&](int i) { return events[i].glyph == glyph; });
                int id = static_cast<int>(events.size());
                if (hit == children.end()) {
                    children.push_back(id);
                    events.push_back({parent, glyph, clue, t, {}, 1});
                    ++frequency[glyph];
                } else {
                    id = *hit;
                    int& prior = events[id].clue;
                    if ((clue >= 0 && prior >= 0 && clue != prior) ||
                        (clue == OrdinaryClue && prior == a - 1) ||
                        (prior == OrdinaryClue && clue == a - 1))
                        static_impossible = true;
                    if (clue >= 0 || (clue == OrdinaryClue && prior == -1))
                        prior = clue;
                }
                line.push_back(id);
                parent = id;
            }
        }
        for (int id = static_cast<int>(events.size()) - 1; id >= 0; --id)
            if (events[id].parent >= 0)
                events[events[id].parent].subtree += events[id].subtree;
        initial.action.assign(events.size(), Either);
        for (size_t id = 0; id < events.size(); ++id)
            if (events[id].clue != -1) {
                ++crib_cells;
                initial.action[id] = events[id].clue == a - 1 ? Space : Normal;
            }
        ranks.resize((a + 1) * (a + 1) * a);
        for (int& x : ranks)
            if (!(in >> x))
                throw std::runtime_error("missing scoring table");
        build_bridges(in);
        std::string extra;
        if (in >> extra)
            throw std::runtime_error("unexpected trailing puzzle packet data");

        for (int g = 0; g < n; ++g)
            glyph_order.push_back(g);
        std::stable_sort(glyph_order.begin(), glyph_order.end(),
                         [&](int x, int y) { return frequency[x] > frequency[y]; });
        for (auto* workspace : {&viable, &ordinary, &separator, &after, &read_sites})
            workspace->resize(events.size());
        motion.resize(events.size());
        regular_run.resize(events.size());
        physical_position.resize(events.size());
        candidate_footprints.resize(n);
        if (!static_impossible) {
            build_crib();
            build_opening_pairs();
        }
    }

    void run() {
        if (!static_impossible) {
            space_unresolved = initial.names[a - 1];
            search(std::make_unique<State>(initial), 0);
            if (!interrupted && !limited)
                space_unresolved = 0;
        }
    }

    void receipt(std::ostream& row) const {
        row << std::setprecision(12)
            << "{\"status\":\"" << (interrupted ? "CAPPED" : limited ? "KEY_LIMIT" :
                                     mechanics ? "EXHAUSTED_WITH_KEYS" : "KEYLESS")
            << "\",\"cap_reason\":\"" << cap_reason << "\",\"exhausted\":"
            << (!interrupted && !limited ? "true" : "false")
            << ",\"cpu_seconds\":" << cpu() - start_cpu
            << ",\"awake_seconds\":" << awake() - start_awake
            << ",\"tree_cells\":" << events.size()
            << ",\"nodes\":" << nodes << ",\"conflicts\":" << conflicts
            << ",\"glyph_passes\":" << glyph_passes << ",\"rounds\":" << rounds
            << ",\"hall_calls\":" << hall_calls << ",\"hall_rejects\":" << hall_rejects
            << ",\"actions_forced\":" << forced_actions << ",\"motion_ties\":" << motion_ties
            << ",\"reader_values_removed\":" << reader_values_removed
            << ",\"reader_propagation_conflicts\":" << reader_conflicts
            << ",\"crib_cells\":" << crib_cells
            << ",\"crib_reset_values_removed\":" << crib_removed
            << ",\"root_candidate_space_sites\":" << count(root_space_domain)
            << ",\"space_sites_with_keys\":" << count(space_keyed)
            << ",\"unresolved_space_sites\":" << count(space_unresolved)
            << ",\"candidate_space_sites_left\":" << count(space_keyed | space_unresolved)
            << ",\"crib_component_options\":";
        std::vector<size_t> option_counts;
        for (const auto& component : crib_components)
            option_counts.push_back(component.options.size());
        array_json(row, option_counts);
        row
            << ",\"peak_bound_read_sites\":" << peak_bound_reads
            << ",\"supplied_move_arrows\":" << supplied_arrows
            << ",\"supplied_support_size\":" << count(initial.required_move)
            << ",\"supplied_excluded_size\":" << n - count(initial.possible_move)
            << ",\"bridge_groups\":" << bridges.size()
            << ",\"bridge_conflicts\":" << bridge_conflicts
            << ",\"membership_nodes\":" << membership_nodes
            << ",\"space_probes\":" << space_probes
            << ",\"opening_pair_constraints\":" << opening_pairs.size()
            << ",\"peak_learned_move_arrows\":" << peak_learned_arrows
            << ",\"move_values_removed_by_paths\":" << move_path_removals
            << ",\"phase_cpu_seconds\":{\"move\":" << phase_move
            << ",\"glyph_paths\":" << phase_glyph
            << ",\"relative_bridges\":" << phase_bridge
            << ",\"reader_footprints\":" << phase_readers
            << ",\"site_crib_motion_reset_hall\":" << phase_other << '}'
            << ",\"first_key_cpu_seconds\":" << first_key_cpu
            << ",\"decision_counts\":";
        array_json(row, decisions);
        row << ",\"max_depth\":" << peak_depth << ",\"mechanical_keys\":" << mechanics
            << ",\"labelled_keys\":\"" << decimal(labelled_keys)
            << "\",\"distinct_text_orbits_counted\":" << text_orbits.size()
            << ",\"distinct_texts_at_least\":\"" << decimal(distinct_texts)
            << "\",\"exact_text_count\":" << (!orbits_truncated && !interrupted && !limited
                                                ? "true" : "false")
            << ",\"count_saturated\":" << (count_saturated ? "true" : "false")
            << ",\"saved_witnesses\":" << saved << ",\"root\":";
        snapshot_json(row, root_snapshot);
        row << ",\"deepest_prefix\":";
        snapshot_json(row, best_prefix);
        row << ",\"most_forced_actions\":";
        snapshot_json(row, best_forced);
        row << ",\"tightest_reset\":";
        snapshot_json(row, best_reset);
        row << "}\n";
    }

private:
    std::ostream& out;
    std::ostream& log;
    const double cap, stop_at;
    const uint64_t max_mechanics;
    const double start_cpu, start_awake;
    double next_progress = 60;
    int n{}, a{}, width{};
    Mask full{}, highest{};
    State initial;
    Slots frequency{};
    std::vector<int> glyph_order, roots, ranks, motion, regular_run;
    std::vector<Event> events;
    std::vector<std::vector<int>> lines;
    std::vector<Mask> viable, ordinary, separator, after, read_sites;
    std::vector<std::array<unsigned char, Cards>> physical_position;
    std::vector<Domains> candidate_footprints;
    std::vector<CribComponent> crib_components;
    std::vector<OpeningPair> opening_pairs;
    // For component i, option p, component j, the mask of compatible j options.
    std::vector<std::vector<std::vector<Mask>>> crib_compatibility;
    int crib_cells = 0;
    uint64_t crib_removed = 0;
    Mask root_space_domain{}, space_unresolved{}, space_keyed{};
    std::array<uint64_t, 6> decisions{};
    uint64_t nodes = 0, conflicts = 0, rounds = 0, glyph_passes = 0, hall_calls = 0,
             hall_rejects = 0, forced_actions = 0, motion_ties = 0, mechanics = 0,
             saved = 0;
    int peak_depth = 0, best_score = std::numeric_limits<int>::min();
    int peak_bound_reads = 0, supplied_arrows = 0, peak_learned_arrows = 0;
    Slots move_touches{};
    std::vector<Mask> support_demands;
    uint64_t move_path_removals = 0;
    uint64_t bridge_conflicts = 0, membership_nodes = 0, space_probes = 0;
    bool static_bridge_impossible = false;
    double phase_bridge = 0;
    Mask bridge_required{}, bridge_excluded{};
    std::array<double, Cards> relative_score{}, membership_weight{};

    struct RelativeReader {
        int component, offset;
    };
    struct BridgeFactor {
        int left_offset, right_offset;
        bool equal, reversed;
    };
    struct BridgeCandidate {
        int left, right;
        Mask required, excluded;
        std::vector<std::pair<int, int>> arrows;
    };
    struct Bridge {
        int left, right;
        std::vector<BridgeFactor> factors;
        std::vector<BridgeCandidate> candidates;
    };
    std::vector<RelativeReader> relative_readers;
    std::vector<Mask> relative_domains;
    std::vector<Bridge> bridges;

    double phase_move = 0, phase_glyph = 0, phase_readers = 0, phase_other = 0;
    uint64_t reader_values_removed = 0, reader_conflicts = 0;
    double first_key_cpu = 0;
    bool static_impossible = false, interrupted = false, limited = false,
         count_saturated = false, orbits_truncated = false;
    std::string cap_reason;
    Mask labelled_keys = 0, distinct_texts = 0;
    std::unordered_map<std::string, Mask> text_orbits;
    Snapshot root_snapshot, best_prefix, best_forced, best_reset;

    static int slot(std::istream& in, int bound) {
        int x;
        if (!(in >> x) || x < -1 || x >= bound)
            throw std::runtime_error("invalid puzzle coordinate");
        return x;
    }

    Mask read_mask(std::istream& in) const {
        int size;
        if (!(in >> size) || size < 0 || size > n)
            throw std::runtime_error("invalid coordinate set size");
        Mask positions = 0;
        for (int i = 0; i < size; ++i) {
            const int p = slot(in, n);
            if (p < 0 || (positions & bit(p)))
                throw std::runtime_error("invalid coordinate set member");
            positions |= bit(p);
        }
        return positions;
    }

    Mask rotate(Mask positions, int by) const {
        return ((positions << by) & full) | (positions >> (n - by));
    }

    void build_bridges(std::istream& in) {
        int components, groups;
        if (!(in >> components >> groups) || components < 0 || components > a || groups < 0)
            throw std::runtime_error("invalid opening bridge header");
        for (int p = 0; p < n; ++p)
            if (!(in >> relative_score[p]) || !std::isfinite(relative_score[p]))
                throw std::runtime_error("invalid membership score");
        if (!components) {
            if (groups)
                throw std::runtime_error("opening bridges require reader components");
            return;
        }
        relative_readers.resize(a);
        for (auto& reader : relative_readers) {
            reader.component = slot(in, components);
            reader.offset = slot(in, n);
            if ((reader.component < 0) != (reader.offset < 0))
                throw std::runtime_error("invalid relative reader component");
        }
        if (relative_readers[a - 1].component != 0 || relative_readers[a - 1].offset != 0)
            throw std::runtime_error("relative components must anchor at space");
        for (int i = 0; i < components; ++i) {
            const Mask domain = read_mask(in);
            relative_domains.push_back(domain);
            static_bridge_impossible |= !domain;
        }
        for (int i = 0; i < groups; ++i) {
            Bridge bridge;
            bridge.left = slot(in, components);
            bridge.right = slot(in, components);
            int factors;
            if (!(in >> factors) || factors < 1 || bridge.left < 0 || bridge.right < bridge.left)
                throw std::runtime_error("invalid opening bridge");
            const Mask allowed = read_mask(in);
            for (int j = 0; j < factors; ++j) {
                const int left_offset = slot(in, n), right_offset = slot(in, n);
                int equal;
                if (!(in >> equal) || equal < 0 || equal > 1 || left_offset < 0 || right_offset < 0)
                    throw std::runtime_error("invalid opening bridge factor");
                // Offsets are in source/target order; negative direction is encoded separately.
                int reversed;
                if (!(in >> reversed) || reversed < 0 || reversed > 1)
                    throw std::runtime_error("invalid opening bridge direction");
                bridge.factors.push_back({left_offset, right_offset, equal != 0, reversed != 0});
            }
            Mask required = full, excluded = full;
            for (Mask left = relative_domains[bridge.left]; left;) {
                const int x = take(left);
                Mask right = bridge.left == bridge.right ? bit(x) : relative_domains[bridge.right];
                right &= rotate(allowed, x);
                while (right) {
                    const int y = take(right);
                    if (auto candidate = bridge_candidate(bridge, x, y)) {
                        required &= candidate->required;
                        excluded &= candidate->excluded;
                        bridge.candidates.push_back(std::move(*candidate));
                    }
                }
            }
            if (bridge.candidates.empty())
                static_bridge_impossible = true;
            bridge_required |= required;
            bridge_excluded |= excluded;
            bridges.push_back(std::move(bridge));
        }
        if ((bridge_required & bridge_excluded) || count(bridge_required) > width ||
            n - count(bridge_excluded) < width)
            static_bridge_impossible = true;
        static_impossible |= static_bridge_impossible;
    }

    std::optional<BridgeCandidate> bridge_candidate(const Bridge& bridge, int x, int y) const {
        BridgeCandidate candidate{x, y, 0, 0, {}};
        Slots push, pull;
        push.fill(-1);
        pull.fill(-1);
        auto coordinates = [&](const BridgeFactor& f) {
            const int first = (x + f.left_offset) % n, second = (y + f.right_offset) % n;
            return f.reversed ? std::pair{second, first} : std::pair{first, second};
        };
        for (const auto& factor : bridge.factors) {
            const auto [p, q] = coordinates(factor);
            if (factor.equal) {
                if ((push[p] >= 0 && push[p] != q) || (pull[q] >= 0 && pull[q] != p))
                    return std::nullopt;
                push[p] = q;
                pull[q] = p;
                if (p == q)
                    candidate.excluded |= bit(p);
                else
                    candidate.required |= bit(p) | bit(q);
            } else if (p == q) {
                candidate.required |= bit(p);
            }
        }
        if ((candidate.required & candidate.excluded) || count(candidate.required) > width ||
            n - count(candidate.excluded) < width)
            return std::nullopt;
        for (const auto& factor : bridge.factors)
            if (!factor.equal) {
                const auto [p, q] = coordinates(factor);
                if (push[p] == q)
                    return std::nullopt;
            }
        for (int p = 0; p < n; ++p)
            if (push[p] >= 0)
                candidate.arrows.emplace_back(p, push[p]);
        return candidate;
    }

    bool propagate_bridges(State& s, bool& changed) {
        if (relative_domains.empty())
            return true;
        auto& spaces = s.names[a - 1];
        Mask valid_space = 0;
        for (Mask scan = spaces; scan;) {
            const int p = take(scan);
            const Mask required = s.required_move | rotate(bridge_required, p);
            const Mask possible = s.possible_move & ~rotate(bridge_excluded, p);
            if (!(required & ~possible) && count(required) <= width && count(possible) >= width)
                valid_space |= bit(p);
        }
        changed |= spaces != valid_space;
        spaces = valid_space;
        if (!spaces || !one(spaces))
            return spaces != 0;
        const int space = first(spaces);
        const int inverse = (n - space) % n;
        Mask required = rotate(s.required_move, inverse) | bridge_required;
        Mask possible = rotate(s.possible_move, inverse) & ~bridge_excluded;
        auto reader_domains = relative_domains;
        for (int reader = 0; reader < a; ++reader) {
            const auto [component, offset] = relative_readers[reader];
            if (component < 0)
                continue;
            reader_domains[component] &= rotate(s.names[reader], (2 * n - space - offset) % n);
            if (!reader_domains[component])
                return false;
        }
        Slots absolute{};
        Domains move{};
        for (int p = 0; p < n; ++p) {
            absolute[p] = (p + space) % n;
            move[p] = rotate(s.move_domains[absolute[p]], inverse);
        }
        for (const auto& bridge : bridges) {
            const Mask left = reader_domains[bridge.left], right = reader_domains[bridge.right];
            Mask left_ok = 0, right_ok = 0;
            Mask must_enter = full, must_leave = full, can_enter = 0, common_sources = full;
            bool always_missing = true;
            const int spare = width - count(required);
            Domains target_union{};
            const BridgeCandidate* only = nullptr;
            int survivors = 0;
            for (const auto& candidate : bridge.candidates) {
                if (!(left & bit(candidate.left)) || !(right & bit(candidate.right)) ||
                    (candidate.required & ~possible) || (candidate.excluded & required) ||
                    count(candidate.required & ~required) > spare ||
                    count(possible & ~candidate.excluded) < width)
                    continue;
                bool compatible = true;
                Mask sources = 0;
                for (const auto& [p, q] : candidate.arrows) {
                    if (!(move[p] & bit(q))) {
                        compatible = false;
                        break;
                    }
                    sources |= bit(p);
                }
                if (!compatible)
                    continue;
                ++survivors;
                only = &candidate;
                left_ok |= bit(candidate.left);
                right_ok |= bit(candidate.right);
                must_enter &= candidate.required;
                must_leave &= candidate.excluded;
                const Mask missing = candidate.required & ~required;
                can_enter |= missing;
                always_missing &= missing != 0;
                common_sources &= sources;
                for (const auto& [p, q] : candidate.arrows)
                    target_union[p] |= bit(q);
            }
            if (!survivors)
                return false;
            reader_domains[bridge.left] = left_ok;
            reader_domains[bridge.right] = right_ok;
            required |= must_enter;
            possible &= ~must_leave;
            if (always_missing && !(can_enter & required))
                support_demands.push_back(rotate(can_enter, space));
            for (Mask scan = common_sources; scan;) {
                const int p = take(scan);
                move[p] &= target_union[p];
            }
            if (survivors == 1)
                for (const auto& factor : bridge.factors) {
                    if (factor.equal)
                        continue;
                    const int x = (only->left + factor.left_offset) % n;
                    const int y = (only->right + factor.right_offset) % n;
                    const auto [p, q] = factor.reversed ? std::pair{y, x} : std::pair{x, y};
                    move[p] &= ~bit(q);
                }
        }
        const Mask in_sites = rotate(required, space), out_sites = rotate(possible, space);
        changed |= s.required_move != in_sites || s.possible_move != out_sites;
        s.required_move = in_sites;
        s.possible_move = out_sites;
        for (int p = 0; p < n; ++p)
            if (!constrain_arrow(s, absolute[p], rotate(move[p], space), changed))
                return false;
        for (int reader = 0; reader < a; ++reader) {
            const auto [component, offset] = relative_readers[reader];
            if (component < 0)
                continue;
            const Mask reduced = s.names[reader] &
                rotate(reader_domains[component], (space + offset) % n);
            changed |= reduced != s.names[reader];
            s.names[reader] = reduced;
        }
        return true;
    }

    double space_priority(const State& s, int space) const {
        Mask relative = rotate(s.required_move, (n - space) % n);
        double priority = 2 * count(relative & bridge_required);
        while (relative)
            priority += relative_score[take(relative)];
        return priority;
    }

    int pick_member(const State& s) const {
        const int space = first(s.names[a - 1]);
        int best = -1;
        std::tuple<double, double, int, int> best_key;
        for (Mask candidates = s.possible_move & ~s.required_move; candidates;) {
            const int p = take(candidates);
            const int relative = (p + n - space) % n;
            const auto key = std::tuple{membership_weight[p], relative_score[relative],
                                        move_touches[p], -relative};
            if (best < 0 || key > best_key) {
                best = p;
                best_key = key;
            }
        }
        return best;
    }

    Mask left(Mask m) const { return ((m << 1) & full) | (m >> (n - 1)); }
    Mask right(Mask m) const { return (m >> 1) | ((m & 1) ? highest : 0); }
    Mask neighbors(Mask m) const { return left(m) | right(m); }

    void build_opening_pairs() {
        for (const auto& end : events) {
            if (end.clue < 0)
                continue;
            int space_clock = -1;
            for (int parent = end.parent; parent >= 0; parent = events[parent].parent) {
                const auto& start = events[parent];
                if (initial.action[parent] == Either)
                    break;
                if (initial.action[parent] == Space) {
                    if (space_clock >= 0)
                        break;
                    space_clock = start.clock;
                }
                if (start.clue < 0)
                    continue;
                const bool same_glyph = start.glyph == end.glyph;
                if (!same_glyph && start.clue != end.clue)
                    continue;
                if (space_clock < 0) {
                    opening_pairs.push_back({start.clue, end.clue,
                        (end.clock - start.clock) % n, 0, same_glyph, false});
                } else {
                    opening_pairs.push_back({start.clue, end.clue,
                        (space_clock - start.clock + 1) % n,
                        (end.clock - space_clock - 1) % n, same_glyph, true});
                }
            }
        }
        std::sort(opening_pairs.begin(), opening_pairs.end());
        opening_pairs.erase(std::unique(opening_pairs.begin(), opening_pairs.end()),
                            opening_pairs.end());
    }

    void build_crib() {
        std::vector<std::vector<CribEdge>> graph(n + a);
        std::vector<Slots> motion_at(events.size());
        for (size_t v = 0; v < events.size(); ++v) {
            const auto& event = events[v];
            auto& table = motion_at[v];
            const int parent = event.parent;
            if (parent < 0) {
                std::iota(table.begin(), table.begin() + n, 0);
            } else {
                if (initial.action[parent] == Either || motion_at[parent][0] < 0) {
                    table[0] = -1;
                    continue;
                }
                for (int p = 0; p < n; ++p) {
                    const int advanced = (motion_at[parent][p] + n - 1) % n;
                    table[p] = initial.action[parent] == Space ? initial.push[advanced] : advanced;
                    if (table[p] < 0) {
                        table[0] = -1;
                        break;
                    }
                }
            }
            if (event.clue < 0 || table[0] < 0)
                continue;
            Slots inverse{};
            for (int p = 0; p < n; ++p)
                inverse[table[p]] = p;
            const int name = n + event.clue;
            graph[event.glyph].push_back({name, table});
            graph[name].push_back({event.glyph, inverse});
        }

        // Every edge is a bijection. Once a starting reset position is chosen,
        // all sites and reset positions in its component are determined.
        std::vector<bool> seen(n + a);
        for (int root = 0; root < n; ++root) {
            if (seen[root] || graph[root].empty())
                continue;
            CribComponent component;
            auto& order = component.variables;
            order.push_back(root);
            seen[root] = true;
            for (size_t i = 0; i < order.size(); ++i)
                for (const auto& edge : graph[order[i]])
                    if (!seen[edge.other]) {
                        seen[edge.other] = true;
                        order.push_back(edge.other);
                    }
            for (int p = 0; p < n; ++p) {
                std::vector<int> values(n + a, -1);
                values[root] = p;
                CribOption option;
                bool valid = true;
                for (const int variable : order) {
                    const int value = values[variable];
                    const Mask flag = bit(value);
                    option.positions.push_back(value);
                    if (variable < n) {
                        valid &= (initial.reset[variable] & flag) && !(option.occupied_reset & flag);
                        option.occupied_reset |= flag;
                    } else {
                        valid &= (initial.names[variable - n] & flag) &&
                                 !((option.occupied_sites | option.blocked_sites) & flag);
                        option.occupied_sites |= flag;
                        option.blocked_sites |= neighbors(flag);
                    }
                    for (const auto& edge : graph[variable]) {
                        const int destination = edge.destination[value];
                        int& other = values[edge.other];
                        valid &= other < 0 || other == destination;
                        other = destination;
                    }
                    if (!valid)
                        break;
                }
                if (valid)
                    component.options.push_back(std::move(option));
            }
            if (component.options.empty())
                static_impossible = true;
            crib_components.push_back(std::move(component));
        }

        const size_t size = crib_components.size();
        crib_compatibility.resize(size);
        for (size_t i = 0; i < size; ++i) {
            const auto& left = crib_components[i].options;
            auto& table = crib_compatibility[i];
            table.assign(left.size(), std::vector<Mask>(size));
            for (size_t p = 0; p < left.size(); ++p) {
                for (size_t j = 0; j < size; ++j) {
                    if (i == j)
                        continue;
                    const auto& right = crib_components[j].options;
                    for (size_t q = 0; q < right.size(); ++q)
                        if (!(left[p].occupied_reset & right[q].occupied_reset) &&
                            !((left[p].occupied_sites | left[p].blocked_sites) &
                              right[q].occupied_sites))
                            table[p][j] |= bit(static_cast<int>(q));
                }
            }
        }
    }

    bool propagate_crib(State& s, bool& changed) {
        const size_t size = crib_components.size();
        std::vector<Mask> active(size);
        auto domain = [&](int variable) -> Mask& {
            return variable < n ? s.reset[variable] : s.names[variable - n];
        };
        for (size_t i = 0; i < size; ++i) {
            const auto& component = crib_components[i];
            for (size_t p = 0; p < component.options.size(); ++p) {
                const auto& option = component.options[p];
                if ((option.occupied_sites & ~s.possible_sites) ||
                    (option.blocked_sites & s.required_sites))
                    continue;
                size_t v = 0;
                while (v < component.variables.size() &&
                       (domain(component.variables[v]) & bit(option.positions[v])))
                    ++v;
                if (v == component.variables.size())
                    active[i] |= bit(static_cast<int>(p));
            }
            if (!active[i])
                return false;
        }
        bool reduced;
        do {
            reduced = false;
            for (size_t i = 0; i < size; ++i) {
                Mask candidates = active[i];
                while (candidates) {
                    const int p = take(candidates);
                    const auto& table = crib_compatibility[i][p];
                    for (size_t j = 0; j < size; ++j)
                        if (i != j && !(table[j] & active[j])) {
                            active[i] &= ~bit(p);
                            reduced = true;
                            break;
                        }
                }
                if (!active[i])
                    return false;
            }
        } while (reduced);
        for (size_t i = 0; i < size; ++i) {
            const auto& component = crib_components[i];
            std::vector<Mask> supported(component.variables.size());
            Mask common_sites = full;
            while (active[i]) {
                const auto& option = component.options[take(active[i])];
                common_sites &= option.occupied_sites;
                for (size_t v = 0; v < supported.size(); ++v)
                    supported[v] |= bit(option.positions[v]);
            }
            for (size_t v = 0; v < supported.size(); ++v) {
                const int variable = component.variables[v];
                Mask& prior = domain(variable);
                if (prior != supported[v]) {
                    if (variable < n)
                        crib_removed += count(prior & ~supported[v]);
                    prior = supported[v];
                    changed = true;
                }
            }
            s.bound_reads |= common_sites;
            changed |= bool(common_sites & ~s.required_sites);
            s.required_sites |= common_sites;
        }
        peak_bound_reads = std::max(peak_bound_reads, count(s.bound_reads));
        return true;
    }

    int capacity(Mask available) const {
        if (available == full)
            return n / 2;
        // Cut at a missing position, then greedily take alternating sites
        // from every contiguous run. Each run is an independent path.
        const int cut = first(full & ~available);
        if (cut != n - 1)
            available = (available >> (cut + 1)) | ((available << (n - cut - 1)) & full);
        int slots = 0;
        while (available) {
            const int p = take(available);
            available &= ~bit(p + 1);
            ++slots;
        }
        return slots;
    }

    bool stop() {
        if (interrupted || limited)
            return true;
        const double spent = cpu() - start_cpu;
        if (spent >= cap || awake() >= stop_at) {
            interrupted = true;
            cap_reason = spent >= cap ? "CPU" : "AWAKE";
        } else if (spent >= next_progress) {
            log << "{\"cpu_seconds\":" << spent << ",\"nodes\":" << nodes
                << ",\"mechanical_keys\":" << mechanics << ",\"connected_prefix_cells\":"
                << best_prefix.connected << "}\n" << std::flush;
            next_progress += 60;
        }
        return interrupted;
    }

    bool hall(Domains& d, int k, bool filter = false, Slots* result = nullptr) {
        ++hall_calls;
        if (matching(d, k, n, filter, result))
            return true;
        ++hall_rejects;
        return false;
    }

    uint64_t banks(Mask possible, Mask required) const {
        uint64_t total = 0;
        for (int first_bit = 0; first_bit <= 1; ++first_bit) {
            if ((first_bit && !(possible & 1)) || (!first_bit && (required & 1)))
                continue;
            std::array<uint64_t, Letters + 1> prev_zero{}, prev_one{};
            (first_bit ? prev_one : prev_zero)[first_bit] = 1;
            for (int p = 1; p < n; ++p) {
                std::array<uint64_t, Letters + 1> next_zero{}, next_one{};
                if (!(required & bit(p)))
                    for (int k = 0; k <= a; ++k)
                        next_zero[k] = prev_zero[k] + prev_one[k];
                if ((possible & bit(p)) && !(first_bit && p == n - 1))
                    for (int k = 1; k <= a; ++k)
                        next_one[k] = prev_zero[k - 1];
                prev_zero = next_zero;
                prev_one = next_one;
            }
            total += prev_zero[a] + prev_one[a];
        }
        return total;
    }

    bool prepare_sites(State& s, bool& changed) {
        const auto before = std::pair{s.possible_sites, s.required_sites};
        Mask singles = 0;
        for (int x = 0; x < a; ++x) {
            if (!s.names[x])
                return false;
            if (one(s.names[x])) {
                if (singles & s.names[x])
                    return false;
                singles |= s.names[x];
            }
        }
        s.required_sites |= singles;
        const int fixed = count(s.required_sites);
        if ((s.required_sites & ~s.possible_sites) || (s.required_sites & left(s.required_sites)) ||
            fixed > a)
            return false;
        s.possible_sites &= ~neighbors(s.required_sites);
        if (fixed == a)
            s.possible_sites = s.required_sites;
        if (fixed + capacity(s.possible_sites & ~s.required_sites) < a)
            return false;
        if (count(s.possible_sites) == a)
            s.required_sites = s.possible_sites;
        changed |= before != std::pair{s.possible_sites, s.required_sites};
        for (int x = 0; x < a; ++x) {
            const Mask own = one(s.names[x]) ? s.names[x] : 0;
            const Mask available = s.possible_sites & (~singles | own);
            const Mask reduced = s.names[x] & available;
            if (!reduced)
                return false;
            changed |= reduced != s.names[x];
            s.names[x] = reduced;
        }
        return singles == s.possible_sites || hall(s.names, a);
    }

    struct Move {
        Domains forward{}, backward{};
        Mask affected{};
        bool complete = false;

        Mask apply(Mask mask, const Domains& table, Mask full) const {
            if (!mask || mask == full)
                return mask;
            Mask result = mask & ~affected;
            mask &= affected;
            while (mask && result != full) {
                const int p = take(mask);
                result |= table[p];
            }
            return result;
        }
    };

    bool prepare_move(State& s, Move& move, bool& changed) {
        Mask occupied = 0;
        for (int p = 0; p < n; ++p) {
            if (!(s.move_domains[p] & bit(p)))
                s.required_move |= bit(p);
            const int dst = s.push[p];
            if (dst < 0)
                continue;
            if (occupied & bit(dst))
                return false;
            occupied |= bit(dst);
            if (p == dst)
                s.possible_move &= ~bit(p);
            else
                s.required_move |= bit(p) | bit(dst);
        }
        if ((s.required_move & ~s.possible_move) || count(s.required_move) > width ||
            count(s.possible_move) < width)
            return false;
        if (count(s.possible_move) == width)
            s.required_move = s.possible_move;
        if (count(s.required_move) == width)
            s.possible_move = s.required_move;
        const int spare = width - count(s.required_move);
        for (int p = 0; p < n; ++p) {
            const Mask here = bit(p);
            if (s.push[p] >= 0) {
                move.forward[p] = bit(s.push[p]) & s.move_domains[p];
                if (!move.forward[p])
                    return false;
                continue;
            }
            Mask d = !(s.required_move & here) && !(occupied & here) ? here : 0;
            if (s.possible_move & here) {
                Mask off = (s.possible_move & ~occupied) & ~here;
                if (spare == 1 && !(s.required_move & here))
                    off &= s.required_move;
                d |= off;
            }
            move.forward[p] = d & s.move_domains[p];
            if (!move.forward[p])
                return false;
        }
        move.affected = s.possible_move;
        bool square_search = false;
        for (int p = 0; p < n; ++p)
            square_search |= !one(move.forward[p]);
        if (square_search && !hall(move.forward, n, true))
            return false;
        move.complete = true;
        int arrows = 0;
        for (int p = 0; p < n; ++p) {
            Mask targets = move.forward[p];
            changed |= s.move_domains[p] != targets;
            s.move_domains[p] = targets;
            if (one(targets)) {
                const int dst = first(targets);
                arrows += p != dst;
                changed |= s.push[p] != dst;
                s.push[p] = dst;
            } else {
                move.complete = false;
            }
            while (targets)
                move.backward[take(targets)] |= bit(p);
        }
        peak_learned_arrows = std::max(peak_learned_arrows, arrows - supplied_arrows);
        // In the all-singleton case a duplicate would leave an empty column.
        for (int p = 0; p < n; ++p)
            if (!move.backward[p])
                return false;
        return true;
    }

    bool forced_motion(State& s, bool& changed) {
        std::unordered_map<int, std::vector<int>> groups;
        std::unordered_map<int, int> successors;
        for (size_t v = 0; v < events.size(); ++v) {
            const int parent = events[v].parent;
            if (parent < 0) {
                motion[v] = 1;
                regular_run[v] = 0;
            } else if (motion[parent] && s.action[parent] != Either) {
                const int edge = 2 * motion[parent] + (s.action[parent] == Space);
                motion[v] = successors.try_emplace(edge, 2 + successors.size()).first->second;
                regular_run[v] = s.action[parent] == Space ? 0 : regular_run[parent] + 1;
            } else {
                motion[v] = 0;
                regular_run[v] = 0;
            }
            if (!motion[v])
                continue;
            groups[motion[v]].push_back(static_cast<int>(v));
        }
        for (const auto& [id, group] : groups) {
            (void)id;
            if (group.size() < 2)
                continue;
            std::array<unsigned char, Cards> branch{};
            branch.fill(Either);
            int forced_glyph = -1;
            Slots named_glyph{}, glyph_name{};
            named_glyph.fill(-1);
            glyph_name.fill(-1);
            for (const int v : group) {
                const int g = events[v].glyph, name = events[v].clue;
                branch[g] &= s.action[v];
                if (!branch[g])
                    return false;
                if (name >= 0) {
                    if ((named_glyph[name] >= 0 && named_glyph[name] != g) ||
                        (glyph_name[g] >= 0 && glyph_name[g] != name))
                        return false;
                    named_glyph[name] = g;
                    glyph_name[g] = name;
                }
                if (branch[g] == Space) {
                    if (forced_glyph >= 0 && forced_glyph != g)
                        return false;
                    forced_glyph = g;
                }
            }
            for (const int v : group) {
                const int g = events[v].glyph;
                const unsigned char reduced = forced_glyph < 0 || forced_glyph == g ?
                    branch[g] : Normal;
                if (s.action[v] != reduced) {
                    s.action[v] = reduced;
                    changed = true;
                    ++motion_ties;
                }
            }
        }
        return true;
    }

    bool constrain_arrow(State& s, int p, Mask allowed, bool& changed) {
        const Mask before = s.move_domains[p];
        s.move_domains[p] &= allowed;
        if (s.move_domains[p] != before) {
            move_path_removals += count(before & ~s.move_domains[p]);
            changed = true;
        }
        return s.move_domains[p] != 0;
    }

    bool propagate_opening_pairs(State& s, bool& changed) {
        for (const auto& pair : opening_pairs) {
            Mask& starters = s.names[pair.first_name];
            Mask& finishers = s.names[pair.second_name];
            const bool same_reader = pair.first_name == pair.second_name;
            Mask start_ok = 0, finish_ok = 0, arrow_targets = 0;
            for (Mask scan = starters; scan;) {
                const int start = take(scan);
                const int src = (start + n - pair.lead) % n;
                const Mask images = pair.crosses_space ? s.move_domains[src] : bit(src);
                Mask targets = 0;
                if (same_reader) {
                    const Mask expected = bit((start + pair.tail) % n);
                    targets = images & (pair.same_glyph ? expected : ~expected);
                    if (targets)
                        finish_ok |= bit(start);
                } else {
                    // For distinct readers this pair was selected for a glyph return.
                    const Mask allowed = finishers & ~(bit(start) | neighbors(bit(start)));
                    for (Mask scan_images = images; scan_images;) {
                        const int dst = take(scan_images);
                        const Mask finish = bit((dst + n - pair.tail) % n);
                        if (allowed & finish) {
                            finish_ok |= finish;
                            targets |= bit(dst);
                        }
                    }
                }
                if (targets) {
                    start_ok |= bit(start);
                    arrow_targets |= targets;
                }
            }
            if (!start_ok || !finish_ok)
                return false;
            changed |= starters != start_ok || finishers != finish_ok;
            starters = start_ok;
            finishers = finish_ok;
            if (pair.crosses_space && one(start_ok)) {
                const int src = (first(start_ok) + n - pair.lead) % n;
                if (!constrain_arrow(s, src, arrow_targets, changed))
                    return false;
                ++move_touches[src];
            }
        }
        return true;
    }

    bool learn_at_space(State& s, const Move& move, int v, Mask incoming, bool& changed) {
        Mask targets = full;
        for (const int next : events[v].children)
            targets &= viable[next];
        if (targets == full)
            return true;
        targets &= move.apply(incoming, move.forward, full);
        if (!targets)
            return false;
        if (!(incoming & targets)) {
            // A trajectory with disjoint endpoints must touch the
            // permutation support at both ends.
            for (const Mask endpoint : {incoming, targets})
                if (!(endpoint & s.required_move))
                    support_demands.push_back(endpoint);
            for (Mask sources = incoming; sources;)
                ++move_touches[take(sources)];
        }
        if (one(incoming)) {
            const int p = first(incoming);
            if (!constrain_arrow(s, p, targets, changed))
                return false;
            ++move_touches[p];
        }
        if (one(targets)) {
            const Mask target = targets;
            Mask excluded = move.backward[first(target)] & ~incoming;
            while (excluded)
                if (!constrain_arrow(s, take(excluded), ~target, changed))
                    return false;
            // When the destination is needed by this glyph, every possible
            // predecessor is a useful move-row choice, even if unresolved.
            while (incoming)
                ++move_touches[take(incoming)];
        }
        return true;
    }

    bool propagate_support_demands(State& s, bool& changed) {
        if (support_demands.empty())
            return true;
        Mask required = s.required_move;
        for (Mask& demand : support_demands) {
            demand &= s.possible_move;
            if (!demand)
                return false;
            if (one(demand))
                required |= demand;
            const double weight = 1.0 / count(demand);
            for (Mask scan = demand; scan;)
                membership_weight[take(scan)] += weight;
        }
        std::sort(support_demands.begin(), support_demands.end(), [](Mask x, Mask y) {
            return std::pair{count(x), x} < std::pair{count(y), y};
        });
        Mask occupied = required;
        int minimum = count(required);
        for (const Mask demand : support_demands) {
            if (!(demand & occupied)) {
                ++minimum;
                occupied |= demand;
            }
        }
        if (minimum > width)
            return false;
        // The required sites and packed disjoint demands already use every
        // position in the support. No site outside their union can move.
        if (minimum == width && s.possible_move != occupied) {
            s.possible_move = occupied;
            changed = true;
        }
        changed |= required != s.required_move;
        s.required_move = required;
        return true;
    }

    bool glyph_pass(State& s, const Move& move, int g, bool& changed) {
        ++glyph_passes;
        const Mask sp = s.names[a - 1];
        // With several space coordinates viable, a card can avoid any one
        // of them on an ordinary read or on another card's space read.
        const Mask forced_space = one(sp) ? sp : 0;
        const Mask regular_sites = s.possible_sites & ~forced_space;
        for (int v = static_cast<int>(events.size()) - 1; v >= 0; --v) {
            const auto& node = events[v];
            Mask child = full;
            for (const int next : node.children)
                child &= viable[next];
            if (!child)
                return false;
            const bool reading = node.glyph == g;
            Mask o = reading ? regular_sites : full;
            if (node.clue >= 0 && node.clue != a - 1) {
                const Mask named = s.names[node.clue];
                if (reading)
                    o &= named;
                else if (one(named))
                    o &= ~named;
            }
            const Mask p = reading ? sp : (full ^ forced_space);
            const auto actions = s.action[v];
            ordinary[v] = actions & Normal ? left(child) & o : 0;
            separator[v] = actions & Space ?
                left(move.apply(child, move.backward, full)) & p : 0;
            viable[v] = ordinary[v] | separator[v];
            if (!viable[v])
                return false;
        }
        Mask root = s.reset[g];
        for (const int v : roots)
            root &= viable[v];
        if (!root)
            return false;
        changed |= root != s.reset[g];
        s.reset[g] = root;
        for (size_t v = 0; v < events.size(); ++v) {
            const auto& node = events[v];
            const Mask from = node.parent < 0 ? root : after[node.parent];
            const Mask o = from & ordinary[v], p = from & separator[v];
            const auto reduced = static_cast<unsigned char>((o ? Normal : 0) | (p ? Space : 0));
            if (!reduced)
                return false;
            if (s.action[v] != reduced) {
                s.action[v] = reduced;
                changed = true;
                ++forced_actions;
            }
            if (!node.children.empty()) {
                const Mask advanced = right(p);
                if (!move.complete && reduced == Space &&
                    !learn_at_space(s, move, static_cast<int>(v), advanced, changed))
                    return false;
                after[v] = right(o) | move.apply(advanced, move.forward, full);
            }
            if (node.glyph == g) {
                read_sites[v] = o | p;
                if (!o) {
                    const Mask possible_space = s.names[a - 1] & p;
                    if (!possible_space)
                        return false;
                    changed |= possible_space != s.names[a - 1];
                    s.names[a - 1] = possible_space;
                }
                if (node.clue >= 0) {
                    const Mask named = s.names[node.clue] & read_sites[v];
                    if (!named)
                        return false;
                    changed |= named != s.names[node.clue];
                    s.names[node.clue] = named;
                }
                if (one(read_sites[v])) {
                    s.bound_reads |= read_sites[v];
                    if (!(s.required_sites & read_sites[v])) {
                        s.required_sites |= read_sites[v];
                        changed = true;
                    }
                    peak_bound_reads = std::max(peak_bound_reads, count(s.bound_reads));
                }
            }
        }
        return true;
    }

    bool reader_footprints(State& s, bool& changed) {
        // A resolved motion prefix maps each candidate reset position to a
        // whole footprint of read sites, even before that glyph is assigned.
        std::array<std::vector<int>, Cards> hits;
        for (size_t v = 0; v < events.size(); ++v) {
            if (!motion[v])
                continue;
            const int parent = events[v].parent;
            auto& here = physical_position[v];
            if (parent < 0) {
                std::iota(here.begin(), here.begin() + n, 0);
            } else {
                const auto& previous = physical_position[parent];
                const bool move = s.action[parent] == Space;
                for (int p = 0; p < n; ++p) {
                    if (previous[p] == n) {
                        here[p] = n;
                        continue;
                    }
                    const int next = previous[p] ? previous[p] - 1 : n - 1;
                    here[p] = move && s.push[next] < 0 ? n : move ? s.push[next] : next;
                }
            }
            hits[events[v].glyph].push_back(static_cast<int>(v));
        }

        const Mask space = s.names[a - 1];
        const Mask required = s.required_sites | (one(space) ? space : 0);
        if ((required & neighbors(required)) || count(required) > a)
            return false;
        const Mask allowed = s.possible_sites & ~neighbors(required);
        if (required & ~allowed)
            return false;
        const int spare = a - count(required);
        if (capacity(allowed & ~required) < spare)
            return false;
        struct Obligation { int glyph, minimum; Mask reachable; };
        std::vector<Obligation> needs;
        Mask bound = s.bound_reads;
        auto prune = [&](int g, int p) {
            s.reset[g] &= ~bit(p);
            ++reader_values_removed;
            changed = true;
        };
        for (const int g : glyph_order) {
            if (hits[g].empty())
                continue;
            Mask candidates = s.reset[g], common = full, reachable = 0;
            int minimum = a;
            while (candidates) {
                const int p = take(candidates);
                Mask footprint = 0;
                for (const int v : hits[g])
                    if (physical_position[v][p] < n)
                        footprint |= bit(physical_position[v][p]);
                const Mask fresh = footprint & ~required;
                const int extra = count(fresh);
                if ((footprint & ~allowed) || (fresh & neighbors(fresh)) || extra > spare ||
                    (extra > 1 && capacity((allowed & ~required) &
                                          ~(fresh | neighbors(fresh))) < spare - extra)) {
                    prune(g, p);
                    continue;
                }
                candidate_footprints[g][p] = fresh;
                common &= footprint;
                reachable |= fresh;
                minimum = std::min(minimum, extra);
            }
            if (!s.reset[g])
                return false;
            bound |= common;
            if (minimum)
                needs.push_back({g, minimum, reachable});
        }

        // Demands with disjoint reachable sites cannot share readers. Their
        // minima sum, and fixing a candidate can shrink the room they share.
        std::stable_sort(needs.begin(), needs.end(), [](const auto& x, const auto& y) {
            return count(x.reachable) < count(y.reachable);
        });
        Mask packed_sites = 0;
        int packed_minimum = 0;
        std::vector<Obligation> packed;
        for (const auto& need : needs) {
            if (need.reachable & packed_sites)
                continue;
            packed_sites |= need.reachable;
            packed_minimum += need.minimum;
            packed.push_back(need);
        }
        if (packed_minimum > spare)
            return false;
        if (!packed.empty() && packed_minimum + 2 >= spare) {
            for (const int g : glyph_order) {
                if (hits[g].empty() || one(s.reset[g]))
                    continue;
                Mask candidates = s.reset[g];
                while (candidates) {
                    const int p = take(candidates);
                    const Mask fresh = candidate_footprints[g][p];
                    int extra = count(fresh);
                    for (const auto& need : packed)
                        if (need.glyph != g)
                            extra += std::max(0, need.minimum - count(fresh & need.reachable));
                    if (extra > spare)
                        prune(g, p);
                }
                if (!s.reset[g])
                    return false;
            }
        }
        s.bound_reads = bound;
        peak_bound_reads = std::max(peak_bound_reads, count(bound));
        const Mask expanded = required | bound;
        changed |= expanded != s.required_sites;
        s.required_sites = expanded;
        return !(expanded & neighbors(expanded)) && count(expanded) <= a;
    }

    // The same propagation workspace serves every DFS level. Keep its
    // temporary stack frame out of the recursive search frame.
    [[gnu::noinline]] bool propagate(State& s, Move& move) {
        bool changed;
        do {
            ++rounds;
            changed = false;
            move = Move{};
            move_touches.fill(0);
            support_demands.clear();
            membership_weight.fill(0);
            if (stop())
                return false;
            double begin = cpu();
            const bool legal_bridges = propagate_bridges(s, changed);
            phase_bridge += cpu() - begin;
            if (!legal_bridges) {
                ++bridge_conflicts;
                return false;
            }
            begin = cpu();
            const bool legal_move = prepare_move(s, move, changed);
            phase_move += cpu() - begin;
            if (!legal_move)
                return false;
            begin = cpu();
            bool consistent = prepare_sites(s, changed) &&
                (crib_components.empty() || propagate_crib(s, changed)) &&
                propagate_opening_pairs(s, changed) && forced_motion(s, changed);
            if (consistent) {
                const auto previous = s.reset;
                consistent = hall(s.reset, n, true);
                changed |= s.reset != previous;
            }
            phase_other += cpu() - begin;
            if (!consistent)
                return false;
            begin = cpu();
            for (int i = 0; i < n; ++i) {
                if ((i % 8 == 0 && stop()) || !glyph_pass(s, move, glyph_order[i], changed)) {
                    phase_glyph += cpu() - begin;
                    return false;
                }
            }
            phase_glyph += cpu() - begin;
            begin = cpu();
            const bool legal_support = propagate_support_demands(s, changed);
            phase_move += cpu() - begin;
            if (!legal_support)
                return false;
            if (s.required_sites != s.possible_sites) {
                begin = cpu();
                consistent = reader_footprints(s, changed);
                phase_readers += cpu() - begin;
                if (!consistent) {
                    ++reader_conflicts;
                    return false;
                }
            }
        } while (changed);
        return true;
    }

    Snapshot snapshot(const State& s, const Move& move) const {
        Snapshot shot;
        shot.available = true;
        shot.node = nodes;
        shot.required_sites = count(s.required_sites);
        shot.possible_sites = count(s.possible_sites);
        shot.bound_read_sites = count(s.bound_reads);
        shot.required_move = count(s.required_move);
        shot.possible_move = count(s.possible_move);
        shot.bank_count = banks(s.possible_sites, s.required_sites);
        for (int g = 0; g < n; ++g) {
            const int size = count(s.reset[g]);
            shot.reset_sizes.push_back(size);
            shot.reset_bits += size;
            shot.move_sizes.push_back(count(move.forward[g]));
            shot.learned_arrows += s.push[g] >= 0 && s.push[g] != g;
        }
        shot.learned_arrows -= supplied_arrows;
        for (int x = 0; x < a; ++x)
            shot.name_sizes.push_back(count(s.names[x]));
        for (size_t v = 0; v < events.size(); ++v)
            if (s.action[v] != Either) {
                ++shot.forced;
                shot.spaces += s.action[v] == Space;
                if (motion[v]) {
                    ++shot.connected;
                    shot.last_clock = std::max(shot.last_clock, events[v].clock);
                }
            }
        return shot;
    }

    static void snapshot_json(std::ostream& out, const Snapshot& s) {
        if (!s.available) {
            out << "null";
            return;
        }
        out << "{\"search_node\":" << s.node << ",\"connected_prefix_cells\":" << s.connected
            << ",\"last_connected_clock_0_based\":" << s.last_clock
            << ",\"forced_actions\":" << s.forced << ",\"forced_spaces\":" << s.spaces
            << ",\"reset_domain_total\":" << s.reset_bits
            << ",\"required_reader_sites\":" << s.required_sites
            << ",\"possible_reader_sites\":" << s.possible_sites
            << ",\"bound_read_sites\":" << s.bound_read_sites
            << ",\"banks_consistent_with_membership_bounds\":" << s.bank_count
            << ",\"learned_move_arrows\":" << s.learned_arrows
            << ",\"required_move_support\":" << s.required_move
            << ",\"possible_move_support\":" << s.possible_move
            << ",\"reset_sizes_by_glyph\":";
        array_json(out, s.reset_sizes);
        out << ",\"named_site_domain_sizes\":";
        array_json(out, s.name_sizes);
        out << ",\"move_destination_domain_sizes\":";
        array_json(out, s.move_sizes);
        out << '}';
    }

    void inspect(const State& s, const Move& move, int depth) {
        int connected = 0, forced = 0, tightness = 0;
        for (size_t v = 0; v < events.size(); ++v) {
            forced += s.action[v] != Either;
            connected += motion[v] && s.action[v] != Either;
        }
        for (int g = 0; g < n; ++g)
            tightness += count(s.reset[g]);
        const bool prefix = !best_prefix.available || connected > best_prefix.connected;
        const bool actions = !best_forced.available || forced > best_forced.forced;
        const bool reset = !best_reset.available || tightness < best_reset.reset_bits;
        if (depth && !prefix && !actions && !reset)
            return;
        Snapshot shot = snapshot(s, move);
        if (!depth)
            root_snapshot = shot;
        if (prefix)
            best_prefix = shot;
        if (actions)
            best_forced = shot;
        if (reset)
            best_reset = std::move(shot);
    }

    int name_score(const Slots& lookup, const std::vector<std::vector<int>>& reads) const {
        int value = 0;
        for (const auto& line : reads) {
            int x = a, y = a;
            for (const int site : line) {
                const int label = lookup[site];
                value += ranks[((a + 1) * x + y) * a + label];
                x = y;
                y = label;
            }
        }
        return value;
    }

    void increment(Mask& target, Mask value) {
        if (value > ~Mask{0} - target) {
            count_saturated = true;
            target = ~Mask{0};
        } else {
            target += value;
        }
    }

    Mask lift_key_count(int unused_glyphs, int free_names) {
        Mask result = product(free_names, free_names);
        for (int i = 2; i <= unused_glyphs; ++i) {
            if (result > ~Mask{0} / i) {
                count_saturated = true;
                return ~Mask{0};
            }
            result *= i;
        }
        return result;
    }

    void witness(State& s) {
        Slots origin{};
        if (!hall(s.reset, n, false, &origin))
            throw std::logic_error("terminal reset has no Hall completion");
        Slots q{}, pull{}, names{}, lookup{};
        names.fill(-1);
        lookup.fill(-1);
        for (int g = 0; g < n; ++g)
            q[origin[g]] = g;
        for (int p = 0; p < n; ++p)
            pull[s.push[p]] = p;
        const int space = first(s.names[a - 1]);
        auto bind = [&](int x, int p) {
            if ((names[x] >= 0 && names[x] != p) || (lookup[p] >= 0 && lookup[p] != x))
                return false;
            names[x] = p;
            lookup[p] = x;
            return true;
        };
        for (int x = 0; x < a; ++x)
            if (one(initial.names[x]) && !bind(x, first(initial.names[x])))
                throw std::logic_error("terminal supplied name conflict");
        if (!bind(a - 1, space))
            throw std::logic_error("terminal space site conflict");
        std::vector<std::vector<int>> reads;
        for (const auto& line : lines) {
            Slots deck = q;
            auto& word = reads.emplace_back();
            for (const int v : line) {
                const auto& evt = events[v];
                const int p = static_cast<int>(
                    std::find(deck.begin(), deck.begin() + n, evt.glyph) - deck.begin());
                if (p == n || !(s.required_sites & bit(p)) ||
                    s.action[v] != (p == space ? Space : Normal))
                    throw std::logic_error("terminal key failed physical motion");
                if (evt.clue >= 0 && !bind(evt.clue, p))
                    throw std::logic_error("terminal key failed supplied letter");
                word.push_back(p);
                Slots prior = deck;
                for (int k = 0; k < n; ++k)
                    deck[k] = prior[((p == space ? pull[k] : k) + 1) % n];
            }
        }
        std::vector<int> free_labels, free_slots;
        for (int x = 0; x < a; ++x)
            if (names[x] < 0)
                free_labels.push_back(x);
        for (int p = 0; p < n; ++p)
            if ((s.required_sites & bit(p)) && lookup[p] < 0)
                free_slots.push_back(p);
        if (free_labels.size() != free_slots.size())
            throw std::logic_error("terminal name cardinality");
        Slots unnamed{};
        unnamed.fill(-1);
        std::string orbit;
        int free_readers = 0;
        for (const auto& word : reads)
            for (const int p : word) {
                if (lookup[p] < 0 && unnamed[p] < 0)
                    unnamed[p] = a + free_readers++;
                orbit += static_cast<char>(lookup[p] >= 0 ? lookup[p] : unnamed[p]);
            }
        int unused_glyphs = 0;
        for (int g = 0; g < n; ++g)
            unused_glyphs += !frequency[g] && !one(initial.reset[g]);
        const Mask key_mass = lift_key_count(unused_glyphs, free_labels.size());
        const Mask orbit_mass = product(free_labels.size(), free_readers);
        increment(labelled_keys, key_mass);
        if (text_orbits.size() < 8192) {
            const auto [it, inserted] = text_orbits.emplace(std::move(orbit), orbit_mass);
            if (inserted)
                increment(distinct_texts, orbit_mass);
            else if (it->second != orbit_mass)
                throw std::logic_error("equivalent names produced conflicting orbit sizes");
        } else {
            orbits_truncated = true;
        }
        ++mechanics;
        space_keyed |= bit(space);
        if (mechanics == 1)
            first_key_cpu = cpu() - start_cpu;
        for (size_t i = 0; i < free_labels.size(); ++i)
            lookup[free_slots[i]] = free_labels[i];
        int score = name_score(lookup, reads);
        Slots best = lookup;
        if (score && free_slots.size() > 1) {
            std::mt19937_64 rng(1950 + mechanics);
            for (int attempt = 0, current = score; attempt < 4096; ++attempt) {
                if (attempt % 64 == 0 && stop())
                    break;
                const int p = free_slots[rng() % free_slots.size()];
                const int qsite = free_slots[rng() % free_slots.size()];
                if (p == qsite)
                    continue;
                std::swap(lookup[p], lookup[qsite]);
                const int next = name_score(lookup, reads);
                const double heat = 11000 * std::pow(0.01, (attempt % 1024) / 1023.0);
                const double draw = std::generate_canonical<double, 53>(rng);
                if (next >= current || draw < std::exp((next - current) / heat))
                    current = next;
                else
                    std::swap(lookup[p], lookup[qsite]);
                if (current > score) {
                    score = current;
                    best = lookup;
                }
            }
        }
        {
            for (int p = 0; p < n; ++p)
                if (best[p] >= 0)
                    names[best[p]] = p;
            out << "{\"q\":";
            array_json(out, std::vector<int>(q.begin(), q.begin() + n));
            out << ",\"sites\":";
            array_json(out, std::vector<int>(names.begin(), names.begin() + a));
            out << ",\"separator_row\":";
            array_json(out, std::vector<int>(pull.begin(), pull.begin() + n));
            out << ",\"plaintext\":[";
            bool comma = false;
            for (auto& word : reads) {
                if (comma)
                    out << ',';
                comma = true;
                for (int& p : word)
                    p = best[p];
                array_json(out, word);
            }
            out << "],\"language_score\":" << score
                << ",\"labelled_key_mass\":\"" << decimal(key_mass)
                << "\",\"text_orbit_mass\":\"" << decimal(orbit_mass) << "\"}\n" << std::flush;
            ++saved;
        }
        best_score = std::max(best_score, score);
        if (max_mechanics && mechanics >= max_mechanics)
            limited = true;
    }

    void complete_readers(State& s, Mask optional, int missing) {
        if (stop())
            return;
        if (!missing) {
            witness(s);
            return;
        }
        while (capacity(optional) >= missing && !stop()) {
            const int p = take(optional);
            s.required_sites |= bit(p);
            complete_readers(s, optional & ~neighbors(bit(p)), missing - 1);
            s.required_sites ^= bit(p);
        }
    }

    int pick_move_row(const Move& move, bool touched_only) const {
        int best = -1;
        for (int p = 0; p < n; ++p) {
            if (one(move.forward[p]) || (touched_only && !move_touches[p]))
                continue;
            if (best < 0 || std::pair{count(move.forward[p]), -move_touches[p]} <
                            std::pair{count(move.forward[best]), -move_touches[best]})
                best = p;
        }
        return best;
    }

    double remaining_support_log_count(const State& s) const {
        const int available = count(s.possible_move & ~s.required_move);
        const int missing = width - count(s.required_move);
        double log_count = 0;
        for (int i = 0; i < missing; ++i)
            log_count += std::log(double(available - i) / (i + 1));
        return log_count;
    }

    void branch_space(const State& s, int depth) {
        struct Probe {
            int site;
            std::unique_ptr<State> state;
            std::tuple<double, int, double, int> priority;
        };
        std::vector<Probe> survivors;
        for (Mask sites = s.names[a - 1]; sites && !stop();) {
            const int site = take(sites);
            const Mask candidate = bit(site);
            auto child = std::make_unique<State>(s);
            child->names[a - 1] = candidate;
            Move move;
            ++space_probes;
            ++nodes;
            if (!propagate(*child, move)) {
                if (!interrupted) {
                    ++conflicts;
                    space_unresolved &= ~candidate;
                }
                continue;
            }
            int reset_size = 0;
            for (int g = 0; g < n; ++g)
                if (frequency[g])
                    reset_size += count(child->reset[g]);
            const auto rank = std::tuple{-remaining_support_log_count(*child), -reset_size,
                                         space_priority(s, site), -site};
            survivors.push_back({site, std::move(child), rank});
        }
        std::sort(survivors.begin(), survivors.end(),
                  [](const Probe& x, const Probe& y) { return x.priority > y.priority; });
        for (auto& branch : survivors) {
            if (stop())
                break;
            ++decisions[0];
            search(std::move(branch.state), depth + 1);
            if (!interrupted && !limited)
                space_unresolved &= ~bit(branch.site);
        }
    }

    void search(std::unique_ptr<State> state, int depth) {
        if (stop())
            return;
        State& s = *state;
        ++nodes;
        peak_depth = std::max(depth, peak_depth);
        Move move;
        if (!propagate(s, move)) {
            if (!interrupted)
                ++conflicts;
            return;
        }
        if (!depth)
            space_unresolved = root_space_domain = s.names[a - 1];
        inspect(s, move, depth);
        auto visit = [&](int type, std::unique_ptr<State> child) {
            ++decisions[type];
            search(std::move(child), depth + 1);
        };

        if (!one(s.names[a - 1])) {
            branch_space(s, depth);
            return;
        }
        if (s.required_move != s.possible_move) {
            ++membership_nodes;
            const int p = pick_member(s);
            const Mask choice = bit(p);
            auto inside = std::make_unique<State>(s);
            inside->required_move |= choice;
            visit(5, std::move(inside));
            if (!stop()) {
                s.possible_move &= ~choice;
                visit(5, std::move(state));
            }
            return;
        }
        int action = -1, action_score = -1;
        for (size_t i = 0; i < events.size(); ++i) {
            if (s.action[i] != Either || !motion[i])
                continue;
            const auto& node = events[i];
            const int priority = 3 * node.subtree + 4 * frequency[node.glyph] +
                9 * (a - count(read_sites[i]));
            if (priority > action_score) {
                action_score = priority;
                action = static_cast<int>(i);
            }
        }
        int gvar = -1;
        for (const int g : glyph_order) {
            if (!frequency[g] || one(s.reset[g]))
                continue;
            if (gvar < 0 || count(s.reset[g]) < count(s.reset[gvar]))
                gvar = g;
        }
        const int touched = move.complete ? -1 : pick_move_row(move, true);
        // Decide a constrained row needed by a known space. At a terminal
        // read path, enumerate any untouched rows for exact key counts.
        const int move_row = gvar < 0 && action < 0 && touched < 0 && !move.complete ?
                             pick_move_row(move, false) : touched;
        if (move_row >= 0 && ((gvar < 0 && action < 0) ||
            (count(move.forward[move_row]) <= 8 && (gvar < 0 ||
                count(move.forward[move_row]) <= count(s.reset[gvar]))))) {
            Mask options = move.forward[move_row];
            const Mask fixed = options & bit(move_row);
            while (options && !stop()) {
                const int dst = (options & fixed) ? move_row : first(options);
                options &= ~bit(dst);
                auto child = std::make_unique<State>(s);
                child->push[move_row] = dst;
                visit(1, std::move(child));
            }
            return;
        }
        // Tight, frequently observed glyphs bind together distant events.
        // Otherwise pick a space decision on a shared motion prefix.
        if (gvar >= 0 && (action < 0 ||
                          (count(s.reset[gvar]) <= 3 && frequency[gvar] >= 3))) {
            Mask domain = s.reset[gvar];
            while (domain && !stop()) {
                auto child = std::make_unique<State>(s);
                child->reset[gvar] = bit(take(domain));
                visit(4, std::move(child));
            }
            return;
        }
        if (action >= 0) {
            const auto prefer = regular_run[action] >= 5 ? Space : Normal;
            auto child = std::make_unique<State>(s);
            child->action[action] = prefer;
            visit(3, std::move(child));
            s.action[action] = Either ^ prefer;
            visit(3, std::move(state));
            return;
        }
        complete_readers(s, s.possible_sites & ~s.required_sites,
                         a - count(s.required_sites));
    }
};
}

int main(int argc, char** argv) {
    if (argc != 8) {
        std::cerr << "cs1984-v1 packet keys receipt progress CPU-cap awake-deadline key-limit\n";
        return 2;
    }
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    try {
        std::ifstream input(argv[1]);
        std::ofstream output(argv[2]), receipt(argv[3]), progress(argv[4]);
        if (!input || !output || !receipt || !progress)
            throw std::runtime_error("could not open puzzle input or output");
        Solver solver(input, output, std::stod(argv[5]), std::stod(argv[6]),
                      std::stoull(argv[7]), progress);
        solver.run();
        solver.receipt(receipt);
    } catch (const std::exception& error) {
        std::cerr << "cs1984-v1: " << error.what() << '\n';
        return 1;
    }
}
