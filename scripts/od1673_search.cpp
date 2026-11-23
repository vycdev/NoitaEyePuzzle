// Exact lazy search for synthetic W4 practice prefixes.
// A pull cell T[x][site] supplies old site (T[x][site] + 1) % n.
#include <algorithm>
#include <array>
#include <bit>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>

#ifdef __APPLE__
#include <pthread.h>
#endif

namespace {
constexpr int MaxCards = 32;
constexpr int MaxDepth = 2048;
constexpr int LearnWidth = 6;
constexpr int LearnSlots = 4;
constexpr int MoveLiterals = MaxCards * MaxCards * MaxCards;
using Mask = uint32_t;
using Reasons = std::bitset<MaxDepth>;

double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

Mask bit(int site) { return Mask{1} << site; }

struct Row {
    std::array<int, MaxCards> pull, reason{};
    Mask used = 0, support = 0;

    Row() { pull.fill(-1); }

    Mask domain(int site, Mask all) const {
        Mask candidates = all & ~used;
        const Mask here = bit(site);
        const bool required = support & here;
        const int room = 4 - std::popcount(support) - !required;
        if (room < 0) return candidates & here;
        if (room == 0) candidates &= support | here;
        return candidates;
    }

    void put(int site, int source, int depth) {
        assert(pull[site] < 0 && !(used & bit(source)));
        pull[site] = source;
        reason[site] = depth;
        used |= bit(source);
        if (site != source) support |= bit(site) | bit(source);
    }

    void undo(int site, int source, Mask before) {
        pull[site] = -1;
        reason[site] = 0;
        used &= ~bit(source);
        support = before;
    }
};

struct Cell {
    int origin = -1;
    int parent = -1;
    int reason = 0;
};

struct Deck {
    int parent;
    int letter;
    std::array<int, MaxCards> child;
    std::array<Cell, MaxCards> cells{};

    Deck(int earlier, int move) : parent(earlier), letter(move) { child.fill(-1); }
};

struct Read {
    int body, clock, letter, glyph, priority;
};

struct Binding {
    int peer = -1;
    int proof = -1;
};

struct Result {
    bool found = false;
    Reasons conflict;
};

struct Choice {
    int literal = -1;
};

struct Nogood {
    std::array<uint16_t, LearnWidth - 1> other{};
    uint8_t size = 0;
};

struct Bucket {
    std::array<Nogood, LearnSlots> entries{};
    unsigned next = 0;
};

template<class Range>
void array_json(std::ostream& out, const Range& range) {
    const char* delim = "[";
    for (auto value : range) {
        out << delim << value;
        delim = ",";
    }
    out << (delim[0] == '[' ? "[]" : "]");
}

class Search {
public:
    Search(std::istream& input, double deadline, std::string mode, std::ostream& output)
        : deadline(deadline), mode(std::move(mode)), output(output) {
        int bodies, count;
        input >> n >> a >> bodies;
        assert(2 <= n && n <= MaxCards && 1 <= a && a <= n && 1 <= bodies);
        all = n == MaxCards ? ~Mask{0} : bit(n) - 1;
        rows.resize(a);
        readers.resize(a);
        letters.resize(bodies);
        state.resize(bodies);
        for (auto& site : readers) input >> site;
        input >> count;
        for (int i = 0; i < count; ++i) {
            int site, glyph;
            input >> site >> glyph;
            if (names[site].peer >= 0 || origins[glyph].peer >= 0) invalid = true;
            names[site] = {glyph, -1};
            origins[glyph] = {site, -1};
        }
        input >> count;
        for (int i = 0; i < count; ++i) {
            int x, site, source;
            input >> x >> site >> source;
            Row& row = rows[x];
            if (row.pull[site] >= 0 || !(row.domain(site, all) & bit(source))) invalid = true;
            else row.put(site, source, 0);
        }
        std::array<int, MaxCards> frequency{};
        for (int body = 0; body < bodies; ++body) {
            int len, previous = -1;
            input >> len;
            letters[body].resize(len, -1);
            for (int t = 0; t < len; ++t) {
                int x, glyph;
                input >> x >> glyph;
                assert(input && -1 <= x && x < a && 0 <= glyph && glyph < n);
                masked |= x < 0;
                if (x >= 0) ++frequency[x];
                reads.push_back({body, t, x, glyph, previous});
                previous = x;
            }
        }
        for (auto& read : reads) {
            read.priority = read.priority < 0 ? 0 : frequency[read.priority];
        }
        std::sort(reads.begin(), reads.end(), [](const Read& left, const Read& right) {
            if (left.clock != right.clock) return left.clock < right.clock;
            if (left.priority != right.priority) return left.priority > right.priority;
            return left.body < right.body;
        });
        decks.emplace_back(-1, -1);
        for (int site = 0; site < n; ++site) decks[0].cells[site].origin = site;
        route.reserve(reads.size());
        depth_nodes.resize(reads.size() + n * a + 1);
        read_nodes.resize(reads.size() + 1);
        if (!masked) learned.resize(MoveLiterals);
    }

    void run(std::ostream& receipt) {
        const double begin = awake();
        next_progress = begin + 60;
        if (!invalid) advance(0);
        const double elapsed = awake() - begin;
        const char* status = capped ? "TIME_CAP" : keys ? (exhaustive() ? "EXHAUSTED" : "SAT") : "UNSAT";
        receipt.precision(12);
        receipt << "{\"status\":\"" << status << "\",\"keys\":" << keys
                << ",\"nodes\":" << nodes << ",\"calls\":" << calls
                << ",\"backjumps\":" << backjumps << ",\"largest_backjump\":" << largest_jump
                << ",\"read_conflicts\":" << conflicts << ",\"learned_records\":" << learned_count
                << ",\"learned_hits\":" << learned_hits << ",\"read_cells_traced\":" << traced
                << ",\"max_reads\":" << max_reads << ",\"max_depth\":" << max_depth
                << ",\"peak_cache_cells\":" << peak_cache << ",\"trie_decks\":" << decks.size()
                << ",\"invalid_pins\":" << (invalid ? "true" : "false")
                << ",\"engine_awake_seconds\":" << elapsed << ",\"letter_nodes\":";
        array_json(receipt, std::vector<uint64_t>(letter_nodes.begin(), letter_nodes.begin() + a));
        receipt << ",\"letter_deepest_depth\":";
        array_json(receipt, std::vector<int>(letter_depth.begin(), letter_depth.begin() + a));
        receipt << ",\"depth_nodes\":";
        array_json(receipt, std::vector<uint64_t>(depth_nodes.begin(), depth_nodes.begin() + max_depth + 1));
        receipt << ",\"read_index_nodes\":";
        array_json(receipt, std::vector<uint64_t>(read_nodes.begin(), read_nodes.begin() + max_reads + 1));
        receipt << "}\n";
    }

private:
    int n = 0, a = 0, depth = 0;
    Mask all = 0;
    double deadline, next_progress = 0;
    std::string mode;
    std::ostream& output;
    bool masked = false, invalid = false, capped = false;
    int max_reads = 0, max_depth = 0, largest_jump = 0;
    size_t peak_cache = 0;
    uint64_t keys = 0, calls = 0, nodes = 0, conflicts = 0, backjumps = 0;
    uint64_t traced = 0, learned_count = 0, learned_hits = 0;
    std::array<Choice, MaxDepth> choices{};
    std::array<Binding, MaxCards> names{}, origins{};
    std::array<uint64_t, MaxCards> letter_nodes{};
    std::array<int, MaxCards> letter_depth{};
    std::vector<int> readers, state, cache_trail;
    std::vector<std::pair<int, int>> route;
    std::vector<Row> rows;
    std::vector<Deck> decks;
    std::vector<Read> reads;
    std::vector<std::vector<int>> letters;
    std::vector<uint64_t> depth_nodes, read_nodes;
    std::vector<Bucket> learned;
    Reasons hidden;

    bool exhaustive() const { return mode == "all"; }

    bool stop() {
        if (capped || (keys && !exhaustive())) return true;
        if ((++calls & 4095) == 1) {
            const double now = awake();
            capped = now >= deadline;
            if (now >= next_progress) {
                std::cerr << "nodes=" << nodes << " backjumps=" << backjumps
                          << " max_reads=" << max_reads << " max_depth=" << max_depth << '\n';
                next_progress = now + 60;
            }
        }
        return capped;
    }

    int next_deck(int parent, int letter) {
        int child = decks[parent].child[letter];
        if (child < 0) {
            child = static_cast<int>(decks.size());
            decks[parent].child[letter] = child;
            decks.emplace_back(parent, letter);
        }
        return child;
    }

    Cell& cell(int id) { return decks[id / n].cells[id % n]; }

    // If the route reaches a cached origin, memoize all intervening cells
    // with their proof parent and move decision. Otherwise return the first
    // unknown pull cell as the complement of its encoded row/site.
    int resolve(int deck, int site) {
        route.clear();
        int id = deck * n + site;
        while (cell(id).origin < 0) {
            ++traced;
            const Deck& current = decks[deck];
            const Row& row = rows[current.letter];
            const int source = row.pull[site];
            if (source < 0) return ~(current.letter * n + site);
            route.emplace_back(id, row.reason[site]);
            site = source + 1 == n ? 0 : source + 1;
            deck = current.parent;
            id = deck * n + site;
        }
        const int origin = cell(id).origin;
        for (auto step = route.rbegin(); step != route.rend(); ++step) {
            cell(step->first) = {origin, id, step->second};
            id = step->first;
            cache_trail.push_back(id);
        }
        peak_cache = std::max(peak_cache, cache_trail.size());
        return id;
    }

    void rollback(size_t size) {
        while (cache_trail.size() > size) {
            cell(cache_trail.back()) = Cell{};
            cache_trail.pop_back();
        }
    }

    void add_proof(Reasons& reasons, int proof) {
        for (; proof >= 0; proof = cell(proof).parent) {
            const int level = cell(proof).reason;
            if (level) reasons.set(level);
        }
    }

    void learn(const Reasons& reasons) {
        if (masked) return;
        const size_t count = reasons.count();
        if (count < 2 || count > LearnWidth) return;
        int anchor = depth;
        while (!reasons[anchor]) --anchor;
        auto& bucket = learned[choices[anchor].literal];
        Nogood& entry = bucket.entries[bucket.next++ % LearnSlots];
        entry.size = static_cast<uint8_t>(count - 1);
        size_t index = 0;
        for (int level = anchor - 1; index < count - 1; --level) {
            if (reasons[level]) entry.other[index++] = choices[level].literal;
        }
        ++learned_count;
    }

    bool blocked(int literal, Reasons& conflict) {
        if (masked) return false;
        const auto& bucket = learned[literal];
        if (!bucket.next) return false;
        for (const Nogood& entry : bucket.entries) {
            if (!entry.size) continue;
            bool matches = true;
            for (int i = 0; i < entry.size; ++i) {
                const int code = entry.other[i], move_cell = code / MaxCards;
                const Row& row = rows[move_cell / n];
                if (row.pull[move_cell % n] != code % MaxCards) {
                    matches = false;
                    break;
                }
            }
            if (matches) {
                conflict.set(depth);
                for (int i = 0; i < entry.size; ++i) {
                    const int move_cell = entry.other[i] / MaxCards;
                    const int level = rows[move_cell / n].reason[move_cell % n];
                    if (level) conflict.set(level);
                }
                ++learned_hits;
                return true;
            }
        }
        return false;
    }

    Result advance(int event) {
        if (stop()) return {};
        max_reads = std::max(max_reads, event);
        if (event == static_cast<int>(reads.size())) {
            if (exhaustive()) finish_all(0);
            else finish_one();
            return {true, {}};
        }
        const Read& read = reads[event];
        if (read.letter >= 0) return emit(event, read.letter);

        // Historical tiny inputs also contain holes. Branch only over their
        // distinct reader sites, and include their choices in read conflicts.
        Result combined;
        ++depth;
        assert(depth < MaxDepth);
        hidden.set(depth);
        const size_t trail = cache_trail.size();
        for (int x = 0; x < a; ++x) {
            const Result result = emit(event, x);
            rollback(trail);
            combined.found |= result.found;
            combined.conflict |= result.conflict;
            if (capped) break;
        }
        hidden.reset(depth);
        combined.conflict.reset(depth--);
        return combined;
    }

    Result emit(int event, int letter) {
        if (stop()) return {};
        const Read& read = reads[event];
        const int proof = resolve(state[read.body], readers[letter]);
        if (proof < 0) return branch(event, letter, ~proof);
        const int origin = cell(proof).origin;
        const Binding named = names[origin], located = origins[read.glyph];
        int other_proof = -1;
        bool collision = false;
        if (named.peer >= 0 && named.peer != read.glyph) {
            collision = true;
            other_proof = named.proof;
        } else if (located.peer >= 0 && located.peer != origin) {
            collision = true;
            other_proof = located.proof;
        }
        if (collision) {
            ++conflicts;
            Result result{false, hidden};
            add_proof(result.conflict, proof);
            add_proof(result.conflict, other_proof);
            learn(result.conflict);
            return result;
        }
        const bool fresh = named.peer < 0;
        if (fresh) {
            names[origin] = {read.glyph, proof};
            origins[read.glyph] = {origin, proof};
        }
        const int parent = state[read.body];
        state[read.body] = next_deck(parent, letter);
        letters[read.body][read.clock] = letter;
        const Result result = advance(event + 1);
        state[read.body] = parent;
        if (fresh) {
            names[origin] = {};
            origins[read.glyph] = {};
        }
        return result;
    }

    Result branch(int event, int letter, int move_cell) {
        const int x = move_cell / n, site = move_cell % n;
        Row& row = rows[x];
        const Mask domain = row.domain(site, all);
        assert(domain);
        Result combined;
        if (domain != all) {
            // Earlier assignments in the row justify every omitted value.
            for (int level : row.reason) {
                if (level) combined.conflict.set(level);
            }
        }
        Mask remaining = domain;
        const Mask support_before = row.support;
        const size_t trail = cache_trail.size();
        ++depth;
        assert(depth < MaxDepth);
        while (remaining) {
            const int source = remaining & bit(site) ? site : std::countr_zero(remaining);
            remaining &= ~bit(source);
            const int literal = move_cell * MaxCards + source;
            choices[depth] = {literal};
            ++nodes;
            ++letter_nodes[x];
            ++depth_nodes[depth];
            ++read_nodes[event];
            max_depth = std::max(max_depth, depth);
            letter_depth[x] = std::max(letter_depth[x], depth);
            row.put(site, source, depth);
            Result result;
            if (!blocked(literal, result.conflict)) result = emit(event, letter);
            row.undo(site, source, support_before);
            rollback(trail);
            if (capped || (keys && !exhaustive())) {
                --depth;
                return result;
            }
            if (!result.found && !result.conflict[depth]) {
                assert(!combined.found);
                if (remaining) {
                    ++backjumps;
                    int target = depth - 1;
                    while (target && !result.conflict[target]) --target;
                    largest_jump = std::max(largest_jump, depth - target);
                }
                --depth;
                return result;
            }
            combined.found |= result.found;
            combined.conflict |= result.conflict;
        }
        combined.conflict.reset(depth--);
        return combined;
    }

    void output_key(const std::vector<int>& q) {
        ++keys;
        output << "{\"q\":";
        array_json(output, q);
        output << ",\"T\":[";
        for (int x = 0; x < a; ++x) {
            if (x) output << ',';
            array_json(output, std::vector<int>(rows[x].pull.begin(), rows[x].pull.begin() + n));
        }
        output << "],\"plaintext\":[";
        for (size_t b = 0; b < letters.size(); ++b) {
            if (b) output << ',';
            array_json(output, letters[b]);
        }
        output << "]}\n";
    }

    void finish_names() {
        std::vector<int> q(n), blanks, unused;
        for (int site = 0; site < n; ++site) {
            q[site] = names[site].peer;
            if (q[site] < 0) blanks.push_back(site);
            if (origins[site].peer < 0) unused.push_back(site);
        }
        assert(blanks.size() == unused.size());
        do {
            for (size_t i = 0; i < blanks.size(); ++i) q[blanks[i]] = unused[i];
            output_key(q);
        } while (exhaustive() && !stop() && std::next_permutation(unused.begin(), unused.end()));
    }

    void finish_all(int index) {
        if (stop()) return;
        while (index < a*n && rows[index / n].pull[index % n] >= 0) ++index;
        if (index == a*n) {
            finish_names();
            return;
        }
        const int site = index % n;
        Row& row = rows[index / n];
        const Mask support_before = row.support;
        Mask remaining = row.domain(site, all);
        while (remaining && !capped) {
            const int source = std::countr_zero(remaining);
            remaining &= remaining - 1;
            row.put(site, source, 0);
            finish_all(index + 1);
            row.undo(site, source, support_before);
        }
    }

    void finish_one() {
        const auto saved = rows;
        for (Row& row : rows) {
            // Close each open nonstationary path using only its endpoints,
            // then make every site outside those paths stationary.
            for (int start = 0; start < n; ++start) {
                if (!(row.support & bit(start)) || (row.used & bit(start))) continue;
                int end = start;
                while (row.pull[end] >= 0) end = row.pull[end];
                row.put(end, start, 0);
            }
            for (int site = 0; site < n; ++site) {
                if (row.pull[site] < 0) row.put(site, site, 0);
            }
        }
        finish_names();
        std::copy(saved.begin(), saved.end(), rows.begin());
    }
};
}  // namespace

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    if (argc != 6) return 2;
    const std::string mode = argv[1];
    if (mode != "first" && mode != "all") return 2;
    std::ifstream in(argv[2]);
    std::ofstream keys(argv[3]), receipt(argv[4]);
    if (!in || !keys || !receipt) return 2;
    Search search(in, std::stod(argv[5]), mode, keys);
    search.run(receipt);
    keys.flush();
    receipt.flush();
    return keys && receipt ? 0 : 2;
}
