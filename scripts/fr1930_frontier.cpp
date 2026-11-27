// Cache exact W4 move domains for a synthetic deck puzzle.
// The wire format, finite move law and per-message lookahead come from ff1926-v1.
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <memory>
#include <numeric>
#include <optional>
#include <string>
#include <utility>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#include <time.h>
#endif

namespace {
constexpr int MaxCards = 120;
constexpr int LookAhead = 128;
constexpr int UnknownLimit = 96;
constexpr uint8_t Unused = 255;
using Points = std::array<uint8_t, MaxCards>;
using ArcMap = std::array<int, MaxCards>;

double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }

double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

struct Move {
    std::array<uint8_t, 4> dest{Unused, Unused, Unused, Unused};
    std::array<uint8_t, 4> source{Unused, Unused, Unused, Unused};

    bool operator==(const Move&) const = default;

    int operator[](int p) const {
        for (int k = 0; k < 4 && dest[k] != Unused; ++k) {
            if (dest[k] == p) return source[k];
            if (dest[k] > p) break;
        }
        return p;
    }
};
static_assert(sizeof(Move) == 8);

struct Deck {
    Points cards{}, index{};
    int offset = 0;

    explicit Deck(const std::vector<int>& q) {
        for (int p = 0; p < int(q.size()); ++p) {
            cards[p] = q[p];
            index[q[p]] = p;
        }
    }

    int physical(int p, int n) const {
        p += offset;
        return p < n ? p : p - n;
    }

    int position(int glyph, int n) const {
        const int p = index[glyph] - offset;
        return p >= 0 ? p : p + n;
    }

    void advance(const Move& row, int n) {
        if (++offset == n) offset = 0;
        std::array<uint8_t, 4> changed;
        int count = 0;
        for (; count < 4 && row.dest[count] != Unused; ++count)
            changed[count] = cards[physical(row.source[count], n)];
        for (int k = 0; k < count; ++k) {
            const int p = physical(row.dest[k], n);
            cards[p] = changed[k];
            index[changed[k]] = p;
        }
    }
};

struct Read { int known, glyph; };
struct Anchor {
    int body, tick, row;
    Deck deck;
    std::vector<std::pair<int, int>> arcs;
};
struct Row {
    std::optional<Move> bound;
    std::vector<int> clamp;
    bool clamped = false;
};

using Anchors = std::vector<std::vector<Anchor>>;
using StopRows = std::bitset<MaxCards>;

struct Domain {
    // An unanchored domain represents all legal moves implicitly. Once the
    // first anchor arrives its catalogue is shared by every descendant.
    uint64_t count = 0;
    std::shared_ptr<const std::vector<Move>> catalogue;
    std::shared_ptr<const std::vector<uint64_t>> live;
    StopRows stops;
};
using Domains = std::vector<Domain>;

struct Snapshot {
    int last_row, depth;
    Move move;
    std::vector<int64_t> counts;
    std::vector<size_t> anchors;
};

template<class Range>
void array_json(std::ostream& out, const Range& values) {
    out << '[';
    bool comma = false;
    for (const auto& v : values) {
        if (comma) out << ',';
        out << v;
        comma = true;
    }
    out << ']';
}

uint64_t choose(int n, int k) {
    if (n < k) return 0;
    uint64_t result = 1;
    for (int i = 0; i < k; ++i) result = result * (n - i) / (i + 1);
    return result;
}

struct Slots {
    std::vector<int> mandatory, optional;
    ArcMap required;
    bool impossible = false;

    uint64_t upper_bound(bool clamped) const {
        constexpr std::array<int, 5> derangements{1, 0, 1, 2, 9};
        if (impossible || mandatory.size() > 4) return 0;
        uint64_t result = 0;
        for (int k = int(mandatory.size()); k <= 4; ++k) {
            if (clamped && k != int(mandatory.size())) break;
            result += derangements[k] * choose(int(optional.size()), k - int(mandatory.size()));
        }
        return result;
    }
};

class Frontier {
public:
    Frontier(std::istream& in, double seconds, double deadline)
        : start(cpu()), cap(seconds), end(deadline) {
        in >> n >> a >> bodies;
        assert(0 < n && n <= MaxCards && 0 < a && a <= n);
        sites.resize(a);
        reset.resize(n);
        for (int& site : sites) in >> site;
        site_row.fill(-1);
        for (int x = 0; x < a; ++x) {
            assert(0 <= sites[x] && sites[x] < n && site_row[sites[x]] == -1);
            site_row[sites[x]] = x;
        }
        for (int& glyph : reset) in >> glyph;
        rows.resize(a);
        for (Row& row : rows) {
            int policy;
            in >> policy;
            if (policy == 0) {
                int count;
                in >> count;
                assert(count >= 0 && count <= 4);
                row.clamped = true;
                row.clamp.resize(count);
                for (int& p : row.clamp) in >> p;
            } else if (policy == 1) {
                Move move;
                int count = 0;
                for (int p = 0; p < n; ++p) {
                    int source;
                    in >> source;
                    if (source == p) continue;
                    assert(count < 4);
                    move.dest[count] = p;
                    move.source[count++] = source;
                }
                row.bound = move;
                ++initially_fixed;
            } else {
                assert(policy == -1);
            }
        }
        messages.resize(bodies);
        for (auto& message : messages) {
            int length;
            in >> length;
            message.resize(length);
            for (Read& read : message) in >> read.known >> read.glyph;
        }
        assert(in);
    }

    void profile(std::ostream& out, const std::string& path) {
        const auto anchors = frontiers();
        out << "{\"lookahead\":" << LookAhead << ",\"unknown_cap\":" << UnknownLimit
            << ",\"rows\":[";
        bool comma = false;
        if (anchors) {
            for (int x = 0; x < a && !stop(true); ++x) {
                if (rows[x].bound) continue;
                if (comma) out << ',';
                comma = true;
                const double row_start = cpu();
                const auto& starts = (*anchors)[x];
                std::vector<uint64_t> first_failure(bodies + 1);
                const Slots slots = positions(x, {});
                if (starts.empty()) {
                    first_failure.back() = slots.upper_bound(rows[x].clamped);
                } else {
                    std::ofstream file(path + std::to_string(x) + ".bin", std::ios::binary);
                    assert(file);
                    enumerate(slots, [&](const Move& move) {
                        const int failure = failed_anchor(starts, move);
                        ++first_failure[failure];
                        if (failure == bodies)
                            file.write(reinterpret_cast<const char*>(&move), sizeof(move));
                        return true;
                    });
                    file.flush();
                    assert(file);
                }
                auto remaining = std::accumulate(first_failure.begin(), first_failure.end(), uint64_t(0));
                std::vector<uint64_t> counts;
                for (int m = 0; m < bodies; ++m) {
                    remaining -= first_failure[m];
                    counts.push_back(remaining);
                }
                out << "{\"row\":" << x << ",\"initial_candidates\":"
                    << slots.upper_bound(rows[x].clamped) << ",\"after_message\":";
                array_json(out, counts);
                out << ",\"count\":" << remaining << ",\"cpu_seconds\":" << cpu() - row_start
                    << ",\"implicit_all\":" << (starts.empty() ? "true" : "false")
                    << ",\"anchors\":[";
                for (size_t i = 0; i < starts.size(); ++i) {
                    if (i) out << ',';
                    const auto& anchor = starts[i];
                    out << "{\"message\":" << anchor.body << ",\"tick\":" << anchor.tick
                        << ",\"supplied\":"
                        << (messages[anchor.body][anchor.tick].known >= 0 ? "true" : "false")
                        << ",\"known_arcs\":[";
                    for (size_t k = 0; k < anchor.arcs.size(); ++k) {
                        if (k) out << ',';
                        const auto [dest, source] = anchor.arcs[k];
                        out << '[' << dest << ',' << source << ']';
                    }
                    out << "]}";
                }
                out << "]}";
            }
        }
        out << "],\"status\":\"" << (capped ? "CAPPED" : anchors ? "COMPLETE" : "START_CONFLICT")
            << "\",\"cpu_seconds\":" << cpu() - start << "}\n";
    }

    void solve(std::ostream& out, std::ostream& witnesses, bool every_key, std::ostream* trace_stream) {
        keys = &witnesses;
        all_keys = every_key;
        trace = trace_stream;
        search({}, {}, -1, 0);
        out << "{\"status\":\"" << (capped ? "CAPPED" : found ? "KEY" : "KEYLESS")
            << "\",\"keys\":" << found << ",\"solver_cpu_seconds\":" << cpu() - start
            << ",\"move_tests\":" << trials << ",\"search_nodes\":" << nodes
            << ",\"max_bound_rows\":" << max_depth << ",\"root_choice\":" << root_choice
            << ",\"root_choice_count\":" << root_count << ",\"order\":";
        array_json(out, winning_order);
        out << ",\"winning_candidate_counts\":";
        array_json(out, winning_counts);
        out << ",\"first_anchors\":" << first_anchors
            << ",\"refilters\":" << refilters << ",\"reused_domains\":" << reused_domains;
        out << ",\"sampled_binding_states\":";
        state_json(out, sampled);
        out << ",\"winning_binding_states\":";
        state_json(out, winning_states);
        out << "}\n";
    }

    void probe(std::ostream& out, int row) {
        const auto root = frontiers();
        auto domains = root ? refresh(*root, {}, {}, -1) : std::nullopt;
        std::vector<Snapshot> states;
        if (domains && row >= 0 && row < a && !rows[row].bound && (*domains)[row].count <= 32) {
            states.push_back(snapshot(*domains, *root, -1, Move{}));
            each_move(row, (*domains)[row], [&](const Move& move) {
                rows[row].bound = move;
                const auto child = frontiers();
                if (child) {
                    const auto narrowed = refresh(*child, *domains, *root, row);
                    if (narrowed) states.push_back(snapshot(*narrowed, *child, row, move));
                }
                rows[row].bound.reset();
                return !stop();
            });
        }
        out << "{\"status\":\"" << (capped ? "CAPPED" : states.empty() ? "NO_PROFILE" : "COMPLETE")
            << "\",\"solver_cpu_seconds\":" << cpu() - start << ",\"move_tests\":" << trials
            << ",\"states\":";
        state_json(out, states);
        out << "}\n";
    }

    void audit_path(std::ostream& out, std::istream& truth) {
        std::vector<Move> planted(a);
        for (Move& move : planted) {
            int changed = 0;
            for (int p = 0; p < n; ++p) {
                int source;
                truth >> source;
                if (source == p) continue;
                assert(changed < 4 && source >= 0 && source < n);
                move.dest[changed] = p;
                move.source[changed++] = source;
            }
        }
        assert(truth);
        Domains prior;
        Anchors prior_anchors;
        std::vector<Snapshot> states;
        int last = -1;
        size_t membership_checks = 0;
        bool passed = false;
        while (!stop(true)) {
            const auto anchors = frontiers();
            if (!anchors) break;
            auto domains = refresh(*anchors, prior, prior_anchors, last);
            if (!domains) break;
            states.push_back(snapshot(*domains, *anchors, last, last < 0 ? Move{} : planted[last]));
            bool valid = true;
            for (int x = 0; x < a && valid; ++x) {
                if (rows[x].bound) {
                    valid = *rows[x].bound == planted[x];
                    continue;
                }
                ++membership_checks;
                valid = contains(x, (*domains)[x], planted[x]);
            }
            if (!valid) break;
            const int winner = smallest(*domains);
            if (winner < 0) {
                passed = true;
                break;
            }
            rows[winner].bound = planted[winner];
            last = winner;
            prior = std::move(*domains);
            prior_anchors = std::move(*anchors);
        }
        out << "{\"status\":\"" << (capped ? "CAPPED" : passed ? "PASS" : "TRUTH_LOST")
            << "\",\"solver_cpu_seconds\":" << cpu() - start << ",\"move_tests\":" << trials
            << ",\"membership_checks\":" << membership_checks << ",\"states\":";
        state_json(out, states);
        out << "}\n";
    }

private:
    int n = 0, a = 0, bodies = 0, max_depth = 0, root_choice = -1, initially_fixed = 0;
    uint64_t root_count = 0, polls = 0, found = 0, trials = 0, nodes = 0;
    double start, cap, end;
    bool capped = false, all_keys = false;
    std::ostream* trace = nullptr;
    uint64_t first_anchors = 0, refilters = 0, reused_domains = 0;
    std::vector<Snapshot> history, sampled, winning_states;
    std::array<int, MaxCards + 1> sampled_at_depth{};
    std::vector<int> sites, reset, binding_order, winning_order;
    std::vector<uint64_t> binding_counts, winning_counts;
    ArcMap site_row;
    std::vector<Row> rows;
    std::vector<std::vector<Read>> messages;
    std::ostream* keys = nullptr;

    bool stop(bool force = false) {
        if (capped || (found && !all_keys)) return true;
        if (force || (++polls & 4095) == 1) capped = cpu() - start >= cap || awake() >= end;
        return capped;
    }

    int decode(const Deck& deck, const Read& read) const {
        if (read.known >= 0) {
            const int p = deck.physical(sites[read.known], n);
            return deck.cards[p] == read.glyph ? read.known : -1;
        }
        return site_row[deck.position(read.glyph, n)];
    }

    std::vector<std::pair<int, int>> known_arcs(const Anchor& anchor) const {
        // Pull a supplied site back to immediately after the candidate action.
        ArcMap route;
        std::iota(route.begin(), route.begin() + n, 0);
        std::vector<std::pair<int, int>> arcs;
        const auto& message = messages[anchor.body];
        for (int t = anchor.tick + 1; t < int(message.size()) && t <= anchor.tick + LookAhead; ++t) {
            const Read& read = message[t];
            if (read.known < 0) break;
            const int p = anchor.deck.position(read.glyph, n);
            arcs.emplace_back(route[sites[read.known]], p ? p - 1 : n - 1);
            if (!rows[read.known].bound) break;
            ArcMap next;
            for (int i = 0; i < n; ++i) {
                const int previous = (*rows[read.known].bound)[i] + 1;
                next[i] = route[previous == n ? 0 : previous];
            }
            std::copy_n(next.begin(), n, route.begin());
        }
        return arcs;
    }

    std::optional<Anchors> frontiers() const {
        Anchors result(a);
        for (int m = 0; m < bodies; ++m) {
            Deck deck(reset);
            for (int t = 0; t < int(messages[m].size()); ++t) {
                const int x = decode(deck, messages[m][t]);
                if (x < 0) return std::nullopt;
                if (!rows[x].bound) {
                    Anchor anchor{m, t, x, deck, {}};
                    anchor.arcs = known_arcs(anchor);
                    result[x].push_back(std::move(anchor));
                    break;
                }
                deck.advance(*rows[x].bound, n);
            }
        }
        return result;
    }

    bool consistent(const Anchor& anchor, const Move& move, StopRows* stops = nullptr) const {
        if (!stops)
            for (const auto [dest, source] : anchor.arcs)
                if (move[dest] != source) return false;
        Deck deck = anchor.deck;
        deck.advance(move, n);
        int unknown = 0;
        const auto& message = messages[anchor.body];
        for (int t = anchor.tick + 1; t < int(message.size()) && t <= anchor.tick + LookAhead; ++t) {
            const Read& read = message[t];
            if (read.known < 0 && ++unknown > UnknownLimit) break;
            const int x = decode(deck, read);
            if (x < 0) return false;
            if (x == anchor.row) deck.advance(move, n);
            else if (rows[x].bound) deck.advance(*rows[x].bound, n);
            else {
                if (stops) stops->set(x);
                break;
            }
        }
        return true;
    }

    int failed_anchor(const std::vector<Anchor>& anchors, const Move& move) {
        ++trials;
        for (const Anchor& anchor : anchors)
            if (!consistent(anchor, move)) return anchor.body;
        return bodies;
    }

    Slots positions(int x, const std::vector<Anchor>& anchors) const {
        const Row& row = rows[x];
        Slots slots;
        slots.required.fill(-1);
        std::array<bool, MaxCards> must_move{}, may_move{};
        std::fill_n(may_move.begin(), n, !row.clamped);
        for (int p : row.clamp) must_move[p] = may_move[p] = true;
        ArcMap inverse;
        inverse.fill(-1);
        for (const Anchor& anchor : anchors) {
            for (const auto [dest, source] : anchor.arcs) {
                if ((slots.required[dest] >= 0 && slots.required[dest] != source) ||
                    (inverse[source] >= 0 && inverse[source] != dest))
                    slots.impossible = true;
                slots.required[dest] = source;
                inverse[source] = dest;
                if (dest == source) may_move[dest] = false;
                else must_move[dest] = must_move[source] = true;
            }
        }
        for (int p = 0; p < n; ++p) {
            if (must_move[p]) {
                if (!may_move[p]) slots.impossible = true;
                slots.mandatory.push_back(p);
            } else if (may_move[p]) {
                slots.optional.push_back(p);
            }
        }
        return slots;
    }

    template<class Visit>
    bool support_moves(const Slots& slots, const std::vector<int>& chosen, Visit& visit) {
        Move move;
        const auto end = std::merge(slots.mandatory.begin(), slots.mandatory.end(),
                                    chosen.begin(), chosen.end(), move.dest.begin());
        const size_t width = end - move.dest.begin();
        auto values = move.dest;
        do {
            if (stop()) return false;
            bool legal = true;
            for (size_t i = 0; i < width; ++i) {
                const int dest = move.dest[i], source = values[i], required = slots.required[dest];
                if (dest == source || (required >= 0 && source != required)) {
                    legal = false;
                    break;
                }
                move.source[i] = source;
            }
            if (legal && !visit(move)) return false;
        } while (std::next_permutation(values.begin(), values.begin() + width));
        return true;
    }

    template<class Visit>
    bool combinations(const Slots& slots, int needed, int begin, std::vector<int>& chosen, Visit& visit) {
        if (!needed) return support_moves(slots, chosen, visit);
        const int last = int(slots.optional.size()) - needed;
        for (int i = begin; i <= last; ++i) {
            chosen.push_back(slots.optional[i]);
            const bool more = combinations(slots, needed - 1, i + 1, chosen, visit);
            chosen.pop_back();
            if (!more) return false;
        }
        return true;
    }

    template<class Visit>
    bool enumerate(const Slots& slots, Visit visit) {
        if (slots.impossible || slots.mandatory.size() > 4) return true;
        std::vector<int> chosen;
        chosen.reserve(4);
        for (int width : {0, 2, 3, 4}) {
            const int needed = width - int(slots.mandatory.size());
            if (needed >= 0 && !combinations(slots, needed, 0, chosen, visit)) return false;
        }
        return true;
    }

    // Check all moves in the shared catalogue, or only the live bits when
    // a previous binding shrank it. Returning false leaves the parent intact.
    template<class Visit>
    bool each_index(const Domain& domain, Visit visit) {
        if (!domain.live) {
            for (size_t i = 0; i < domain.catalogue->size(); ++i)
                if (!visit(i)) return false;
        } else {
            for (size_t word = 0; word < domain.live->size(); ++word) {
                uint64_t pending = (*domain.live)[word];
                while (pending) {
                    const size_t i = 64 * word + std::countr_zero(pending);
                    if (!visit(i)) return false;
                    pending &= pending - 1;
                }
            }
        }
        return true;
    }

    template<class Visit>
    bool each_move(int x, const Domain& domain, Visit visit) {
        if (!domain.catalogue) return enumerate(positions(x, {}), visit);
        return each_index(domain, [&](size_t i) {
            return visit((*domain.catalogue)[i]);
        });
    }

    bool survives(const std::vector<Anchor>& anchors, const Move& move, StopRows& collected) {
        StopRows stopped;
        ++trials;
        for (const Anchor& anchor : anchors)
            if (!consistent(anchor, move, &stopped)) return false;
        collected |= stopped;
        return true;
    }

    static bool same_starts(const std::vector<Anchor>& a, const std::vector<Anchor>& b) {
        if (a.size() != b.size()) return false;
        for (size_t i = 0; i < a.size(); ++i)
            if (a[i].body != b[i].body || a[i].tick != b[i].tick) return false;
        return true;
    }

    bool filter_arcs(const Slots& slots, int required_moves, const Move& move) const {
        int seen = 0;
        for (int k = 0; k < 4 && move.dest[k] != Unused; ++k) {
            const int mandated = slots.required[move.dest[k]];
            if (mandated < 0) continue;
            if (mandated != move.source[k]) return false;
            ++seen;
        }
        return seen == required_moves;
    }

    std::optional<Domains> refresh(const Anchors& anchors, const Domains& prior,
                                   const Anchors& prior_anchors, int last) {
        Domains next(a);
        for (int x = 0; x < a; ++x) {
            if (rows[x].bound) continue;
            if (stop(true)) return std::nullopt;
            const auto& starts = anchors[x];
            auto& domain = next[x];
            if (starts.empty()) {
                assert(prior.empty() || !prior[x].catalogue);
                domain.count = positions(x, {}).upper_bound(rows[x].clamped);
                continue;
            }
            const Domain* previous = prior.empty() ? nullptr : &prior[x];
            if (previous && previous->catalogue && !previous->stops.test(last) &&
                same_starts(starts, prior_anchors[x])) {
                // The newly bound row was beyond every retained continuation
                // and none of this row's exact starting states changed.
                ++reused_domains;
                domain = *previous;
                continue;
            }
            const auto slots = positions(x, starts);
            const auto upper = slots.upper_bound(rows[x].clamped);
            if (!upper) continue;
            if (!previous || !previous->catalogue) {
                ++first_anchors;
                auto catalogue = std::make_shared<std::vector<Move>>();
                catalogue->reserve(static_cast<size_t>(upper));
                enumerate(slots, [&](const Move& move) {
                    if (survives(starts, move, domain.stops)) catalogue->push_back(move);
                    return true;
                });
                domain.count = catalogue->size();
                domain.catalogue = std::move(catalogue);
            } else {
                ++refilters;
                domain.catalogue = previous->catalogue;
                auto live = std::make_shared<std::vector<uint64_t>>((domain.catalogue->size() + 63) / 64);
                int required_moves = 0;
                for (int p = 0; p < n; ++p)
                    required_moves += slots.required[p] >= 0 && slots.required[p] != p;
                each_index(*previous, [&](size_t i) {
                    if (stop()) return false;
                    const Move& move = (*domain.catalogue)[i];
                    if (filter_arcs(slots, required_moves, move) && survives(starts, move, domain.stops)) {
                        (*live)[i / 64] |= uint64_t(1) << (i % 64);
                        ++domain.count;
                    }
                    return true;
                });
                domain.live = domain.count == previous->count ? previous->live : std::move(live);
            }
            if (capped) return std::nullopt;
        }
        return next;
    }

    int smallest(const Domains& domains) const {
        int winner = -1;
        for (int x = 0; x < a; ++x) {
            if (rows[x].bound) continue;
            if (winner < 0 || domains[x].count < domains[winner].count) winner = x;
        }
        return winner;
    }

    bool contains(int x, const Domain& domain, const Move& move) {
        if (!domain.catalogue) {
            if (domain.count == 0) return false;
            const auto& row = rows[x];
            if (!row.clamped) return true;
            const auto end = std::find(move.dest.begin(), move.dest.end(), Unused);
            return std::equal(row.clamp.begin(), row.clamp.end(), move.dest.begin(), end);
        }
        bool found_move = false;
        each_index(domain, [&](size_t i) {
            if (stop()) return false;
            found_move = (*domain.catalogue)[i] == move;
            return !found_move;
        });
        return found_move;
    }

    Snapshot snapshot(const Domains& domains, const Anchors& anchors, int last, const Move& move) const {
        const int depth = std::count_if(rows.begin(), rows.end(), [](const Row& row) {
            return row.bound.has_value();
        }) - initially_fixed;
        Snapshot state{last, depth, move, {}, {}};
        for (int x = 0; x < a; ++x) {
            state.counts.push_back(rows[x].bound ? -1 : static_cast<int64_t>(domains[x].count));
            state.anchors.push_back(anchors[x].size());
        }
        return state;
    }

    static void state_json(std::ostream& out, const std::vector<Snapshot>& states) {
        out << '[';
        for (size_t i = 0; i < states.size(); ++i) {
            if (i) out << ',';
            const auto& state = states[i];
            out << "{\"row\":" << state.last_row << ",\"depth\":" << state.depth << ",\"move\":[";
            for (int k = 0; k < 4 && state.move.dest[k] != Unused; ++k) {
                if (k) out << ',';
                out << '[' << int(state.move.dest[k]) << ',' << int(state.move.source[k]) << ']';
            }
            out << "],\"domains\":";
            array_json(out, state.counts);
            out << ",\"anchor_counts\":";
            array_json(out, state.anchors);
            out << '}';
        }
        out << ']';
    }

    void trace_counts(uint64_t parent, int last, const Domains* domains, int unavailable) {
        if (!trace) return;
        auto count = [&](int x) -> int64_t {
            if (x >= a || rows[x].bound) return -1;
            return domains ? static_cast<int64_t>((*domains)[x].count) : unavailable;
        };
        const std::array<int64_t, 4> record{static_cast<int64_t>(parent), last, count(21), count(23)};
        const Move move = last < 0 ? Move{} : *rows[last].bound;
        trace->write(reinterpret_cast<const char*>(record.data()), sizeof(record));
        trace->write(reinterpret_cast<const char*>(&move), sizeof(move));
    }

    void search(const Domains& prior, const Anchors& prior_anchors, int last, uint64_t parent) {
        if (stop(true)) return;
        const uint64_t node = ++nodes;
        const int depth = int(binding_order.size());
        max_depth = std::max(max_depth, depth);
        const auto anchors = frontiers();
        if (!anchors) {
            trace_counts(parent, last, nullptr, -2);
            return;
        }
        const auto domains = refresh(*anchors, prior, prior_anchors, last);
        trace_counts(parent, last, domains ? &*domains : nullptr, -3);
        if (!domains) return;
        const int winner = smallest(*domains);
        if (trace) {
            history.push_back(snapshot(*domains, *anchors, last, last < 0 ? Move{} : *rows[last].bound));
            if (sampled_at_depth[depth]++ < 12) sampled.push_back(history.back());
        }
        if (winner < 0) {
            witness();
        } else if ((*domains)[winner].count) {
            const auto& domain = (*domains)[winner];
            if (depth == 0) {
                root_choice = winner;
                root_count = domain.count;
            }
            binding_order.push_back(winner);
            binding_counts.push_back(domain.count);
            each_move(winner, domain, [&](const Move& move) {
                rows[winner].bound = move;
                search(*domains, *anchors, winner, node);
                return !stop();
            });
            rows[winner].bound.reset();
            binding_counts.pop_back();
            binding_order.pop_back();
        }
        if (trace) history.pop_back();
    }

    void witness() {
        if (!found++) {
            winning_order = binding_order;
            winning_counts = binding_counts;
            winning_states = history;
        }
        *keys << "{\"q\":";
        array_json(*keys, reset);
        *keys << ",\"T\":[";
        std::vector<int> dense(n);
        for (int x = 0; x < a; ++x) {
            if (x) *keys << ',';
            for (int p = 0; p < n; ++p) dense[p] = (*rows[x].bound)[p];
            array_json(*keys, dense);
        }
        *keys << "],\"plaintext\":[";
        for (int m = 0; m < bodies; ++m) {
            if (m) *keys << ',';
            Deck deck(reset);
            std::vector<int> word;
            for (const Read& read : messages[m]) {
                const int x = decode(deck, read);
                assert(x >= 0);
                word.push_back(x);
                deck.advance(*rows[x].bound, n);
            }
            array_json(*keys, word);
        }
        *keys << "]}\n";
    }
};
} // namespace

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    if (argc < 7 || argc > 8) return 2;
    std::ifstream input(argv[2]);
    std::ofstream receipt(argv[3]);
    if (!input || !receipt) return 2;
    Frontier run(input, std::stod(argv[5]), std::stod(argv[6]));
    const std::string mode(argv[1]);
    if (mode == "profile") {
        run.profile(receipt, argv[4]);
    } else if (mode == "probe" && argc == 8) {
        run.probe(receipt, std::stoi(argv[7]));
    } else if (mode == "audit" && argc == 8) {
        std::ifstream truth(argv[7]);
        if (!truth) return 2;
        run.audit_path(receipt, truth);
    } else if (mode == "first" || mode == "all" || mode == "diagnostic") {
        std::ofstream keys(argv[4]);
        if (!keys) return 2;
        std::ofstream trace;
        if (mode == "diagnostic") {
            trace.open(std::string(argv[3]) + ".counts.bin", std::ios::binary);
            if (!trace) return 2;
        }
        run.solve(receipt, keys, mode == "all", mode == "diagnostic" ? &trace : nullptr);
        if (trace.is_open()) {
            trace.flush();
            if (!trace) return 2;
        }
        keys.flush();
        if (!keys) return 2;
    } else {
        return 2;
    }
    receipt.flush();
    return receipt ? 0 : 2;
}
