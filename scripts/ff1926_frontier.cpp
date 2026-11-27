// Enumerate W4 moves where a synthetic puzzle deck is exactly known.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <limits>
#include <numeric>
#include <optional>
#include <string>
#include <tuple>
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

    void solve(std::ostream& out, std::ostream& witnesses, bool every_key) {
        keys = &witnesses;
        all_keys = every_key;
        search();
        out << "{\"status\":\"" << (capped ? "CAPPED" : found ? "KEY" : "KEYLESS")
            << "\",\"keys\":" << found << ",\"solver_cpu_seconds\":" << cpu() - start
            << ",\"move_tests\":" << trials << ",\"search_nodes\":" << nodes
            << ",\"max_bound_rows\":" << max_depth << ",\"root_choice\":" << root_choice
            << ",\"root_choice_count\":" << root_count << ",\"order\":";
        array_json(out, winning_order);
        out << ",\"winning_candidate_counts\":";
        array_json(out, winning_counts);
        out << "}\n";
    }

private:
    int n = 0, a = 0, bodies = 0, max_depth = 0, root_choice = -1;
    uint64_t root_count = 0, polls = 0, found = 0, trials = 0, nodes = 0;
    double start, cap, end;
    bool capped = false, all_keys = false;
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

    std::optional<std::vector<std::vector<Anchor>>> frontiers() const {
        std::vector<std::vector<Anchor>> result(a);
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

    bool consistent(const Anchor& anchor, const Move& move) const {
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
            else break;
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

    void search() {
        if (stop(true)) return;
        ++nodes;
        max_depth = std::max(max_depth, int(binding_order.size()));
        const auto anchors = frontiers();
        if (!anchors) return;
        std::vector<std::tuple<uint64_t, int, Slots>> active;
        for (int x = 0; x < a; ++x) {
            if ((*anchors)[x].empty()) continue;
            auto slots = positions(x, (*anchors)[x]);
            active.emplace_back(slots.upper_bound(rows[x].clamped), x, std::move(slots));
        }
        std::sort(active.begin(), active.end(), [](const auto& left, const auto& right) {
            return std::tie(std::get<0>(left), std::get<1>(left)) <
                   std::tie(std::get<0>(right), std::get<1>(right));
        });
        if (active.empty()) {
            complete(0);
            return;
        }
        // Compare exact surviving counts. Once a row exceeds the current
        // smallest domain it cannot win. Ties choose the smaller row index.
        int winner = -1;
        size_t best = std::numeric_limits<size_t>::max();
        std::vector<Move> options;
        for (const auto& [upper, x, slots] : active) {
            if (upper == 0) return;
            std::vector<Move> moves;
            const bool done = enumerate(slots, [&](const Move& move) {
                if (failed_anchor((*anchors)[x], move) == bodies) {
                    moves.push_back(move);
                    if (moves.size() > best || (moves.size() == best && x > winner)) return false;
                }
                return true;
            });
            if (capped) return;
            if (!done) continue;
            if (moves.empty()) return;
            winner = x;
            best = moves.size();
            options = std::move(moves);
        }
        assert(winner >= 0);
        if (binding_order.empty()) {
            root_choice = winner;
            root_count = best;
        }
        binding_order.push_back(winner);
        binding_counts.push_back(best);
        for (const Move& move : options) {
            rows[winner].bound = move;
            search();
            if (stop()) break;
        }
        rows[winner].bound.reset();
        binding_counts.pop_back();
        binding_order.pop_back();
    }

    void complete(int x) {
        if (stop()) return;
        while (x < a && rows[x].bound) ++x;
        if (x == a) {
            witness();
            return;
        }
        enumerate(positions(x, {}), [&](const Move& move) {
            rows[x].bound = move;
            complete(x + 1);
            rows[x].bound.reset();
            return !stop();
        });
    }

    void witness() {
        if (!found++) {
            winning_order = binding_order;
            winning_counts = binding_counts;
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
    if (argc != 7) return 2;
    std::ifstream input(argv[2]);
    std::ofstream receipt(argv[3]);
    if (!input || !receipt) return 2;
    Frontier run(input, std::stod(argv[5]), std::stod(argv[6]));
    const std::string mode(argv[1]);
    if (mode == "profile") {
        run.profile(receipt, argv[4]);
    } else if (mode == "first" || mode == "all") {
        std::ofstream keys(argv[4]);
        if (!keys) return 2;
        run.solve(receipt, keys, mode == "all");
        keys.flush();
        if (!keys) return 2;
    } else {
        return 2;
    }
    receipt.flush();
    return receipt ? 0 : 2;
}
