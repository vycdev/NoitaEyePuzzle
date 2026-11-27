// Separator-row practice reader. The shared read trie and lazy backward pulls
// specialize cd1917; the reset-name binding specializes dw1923. Reader sites
// are also bound lazily here and ordinary rows have one common fixed action.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <string>
#include <tuple>
#include <vector>
#ifdef __APPLE__
#include <pthread.h>
#endif

namespace {
using Mask = __uint128_t;
constexpr int MaxCards = 83;
constexpr int MaxLetters = 27;

Mask bit(int site) { return Mask{1} << site; }
int count(Mask mask) {
    return std::popcount(static_cast<uint64_t>(mask))
         + std::popcount(static_cast<uint64_t>(mask >> 64));
}
int first(Mask mask) {
    const auto low = static_cast<uint64_t>(mask);
    return low ? std::countr_zero(low) : 64 + std::countr_zero(static_cast<uint64_t>(mask >> 64));
}
double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }
double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

template<class Collection>
void array_json(std::ostream& out, const Collection& values) {
    out << '[';
    bool comma = false;
    for (const auto& value : values) {
        if (comma)
            out << ',';
        comma = true;
        out << value;
    }
    out << ']';
}

struct Read {
    int parent, glyph, known, clock, body;
    std::vector<int> children;
    int letter = -1;
    int last_separator = -1;

    Read(int parent, int glyph, int known, int clock, int body)
        : parent(parent), glyph(glyph), known(known), clock(clock), body(body) {}
};

class Reader {
public:
    Reader(std::istream& input, std::ostream& keys, double cap, double deadline, int limit)
        : out(keys), cpu_start(cpu()), awake_start(awake()), cap(cap), deadline(deadline),
          key_limit(limit) {
        int bodies;
        input >> n >> a >> width >> bodies;
        assert(4 <= n && n <= MaxCards && 2 <= a && a <= MaxLetters && 2 * a <= n);
        assert(2 <= width && width <= n && bodies > 0);
        all = bit(n) - 1;
        separator = a - 1;
        sites.fill(-1);
        by_site.fill(-1);
        reset.fill(-1);
        origin.fill(-1);
        pull.fill(-1);
        inverse.fill(-1);
        for (int x = 0; x < a; ++x) {
            for (int y = 0; y < a; ++y)
                relations[x][y] = x == y ? bit(0) : all & ~(bit(0) | bit(1) | bit(n - 1));
        }

        std::vector<int> fixed_sites(a);
        for (int& p : fixed_sites)
            input >> p;
        for (int p = 0; p < n; ++p) {
            int glyph;
            input >> glyph;
            if (glyph >= 0)
                invalid |= bind_reset(p, glyph) < 0;
        }
        for (int p = 0; p < n; ++p) {
            int x;
            input >> x;
            if (x >= 0) {
                if (!(arc_choices(p) & bit(x)))
                    invalid = true;
                else
                    put_arc(p, x);
            }
        }

        reads.emplace_back(-1, -1, -1, -1, -1);
        for (int b = 0; b < bodies; ++b) {
            int length;
            input >> length;
            assert(length > 0 && length <= 256);
            lines.emplace_back();
            int parent = 0;
            for (int t = 0; t < length; ++t) {
                int x, glyph;
                input >> x >> glyph;
                assert(input && -1 <= x && x < a && 0 <= glyph && glyph < n);
                int edge = -1;
                for (int candidate : reads[parent].children) {
                    if (reads[candidate].glyph == glyph)
                        edge = candidate;
                }
                if (edge < 0) {
                    edge = static_cast<int>(reads.size());
                    reads[parent].children.push_back(edge);
                    reads.emplace_back(parent, glyph, x, t, b);
                } else if (x >= 0) {
                    if (reads[edge].known >= 0 && reads[edge].known != x)
                        invalid = true;
                    reads[edge].known = x;
                }
                lines.back().push_back(edge);
                parent = edge;
            }
        }

        const int contexts = (a + 1) * (a + 1);
        ranking.resize(contexts);
        language_scores.resize(contexts);
        for (int i = 0; i < contexts; ++i) {
            for (int x = 0; x < a; ++x) {
                input >> language_scores[i][x];
                ranking[i][x] = x;
            }
            std::stable_sort(ranking[i].begin(), ranking[i].begin() + a, [&](int x, int y) {
                return language_scores[i][x] > language_scores[i][y];
            });
        }
        assert(input);
        crib_intervals();
        for (int x = 0; x < a; ++x) {
            const int p = x == 0 && fixed_sites[x] < 0 ? 0 : fixed_sites[x];
            if (p >= 0) {
                if (site_choices(x) & bit(p))
                    put_site(x, p);
                else
                    invalid = true;
            }
        }
        invalid |= !reader_room();
        order.resize(reads.size() - 1);
        std::iota(order.begin(), order.end(), 1);
        std::stable_sort(order.begin(), order.end(), [&](int lhs, int rhs) {
            const Read& x = reads[lhs];
            const Read& y = reads[rhs];
            return std::tuple(x.clock, x.known < 0, x.body) < std::tuple(y.clock, y.known < 0, y.body);
        });
    }

    void run(std::ostream& status) {
        if (!invalid)
            visit(0);
        const bool exhausted = !capped && keys < key_limit;
        status << std::setprecision(12)
               << "{\"status\":\"" << (keys ? "KEY" : capped ? "CAPPED" : "KEYLESS")
               << "\",\"witnesses\":" << keys << ",\"exhausted\":" << (exhausted ? "true" : "false")
               << ",\"solver_cpu_seconds\":" << cpu() - cpu_start
               << ",\"awake_seconds\":" << awake() - awake_start
               << ",\"read_events\":" << order.size() << ",\"peak_reads\":" << max_reads
               << ",\"peak_clock\":" << max_clock << ",\"origins_traced\":" << traces
               << ",\"arc_choices\":" << arc_nodes << ",\"reader_choices\":" << reader_nodes
               << ",\"letter_trials\":" << letter_nodes
               << ",\"peak_bound_reset\":" << max_reset << ",\"peak_moved_slots\":" << max_moved
               << ",\"static_reject\":" << (invalid ? "true" : "false") << "}\n";
    }

private:
    std::ostream& out;
    const double cpu_start, awake_start, cap, deadline;
    const int key_limit;
    int n = 0, a = 0, width = 0, separator = 0;
    int keys = 0, max_reads = 0, max_clock = -1, max_reset = 0, max_moved = 0, bound_reset = 0;
    uint64_t polls = 0, traces = 0, arc_nodes = 0, reader_nodes = 0, letter_nodes = 0;
    bool invalid = false, capped = false;
    Mask all = 0, used_sites = 0, used_arcs = 0, fixed = 0, moved = 0;
    std::array<int, MaxCards> reset{}, origin{}, pull{}, inverse{}, by_site{};
    std::array<int, MaxLetters> sites{};
    std::array<std::array<Mask, MaxLetters>, MaxLetters> relations{};
    std::vector<Read> reads;
    std::vector<std::vector<int>> lines;
    std::vector<int> order;
    std::vector<std::array<int, MaxLetters>> ranking, language_scores;

    int circular(int position) const {
        const int reduced = position % n;
        return reduced >= 0 ? reduced : reduced + n;
    }

    bool stop() {
        if (keys >= key_limit || capped)
            return true;
        if ((++polls & 2047) == 1)
            capped = cpu() - cpu_start >= cap || awake() >= deadline;
        return capped;
    }

    void crib_intervals() {
        for (const auto& line : lines) {
            for (size_t start = 0; start < line.size(); ++start) {
                const Read& left = reads[line[start]];
                if (left.known < 0)
                    continue;
                for (size_t stop = start + 1; stop < line.size(); ++stop) {
                    const Read& prior = reads[line[stop - 1]];
                    const Read& right = reads[line[stop]];
                    if (prior.known < 0 || prior.known == separator)
                        break;
                    if (right.known < 0)
                        continue;
                    const int diff = circular(left.clock - right.clock);
                    const int reverse = circular(-diff);
                    const bool equal = left.glyph == right.glyph;
                    relations[left.known][right.known] &= equal ? bit(diff) : all & ~bit(diff);
                    relations[right.known][left.known] &= equal ? bit(reverse) : all & ~bit(reverse);
                }
            }
        }
        for (int x = 0; x < a; ++x) {
            for (int y = 0; y < a; ++y)
                invalid |= relations[x][y] == 0;
        }
    }

    Mask site_choices(int letter) const {
        Mask possible = all;
        for (int x = 0; x < a; ++x) {
            const int p = sites[x];
            if (x == letter || p < 0)
                continue;
            const Mask allowed = relations[x][letter];
            const Mask shifted = p == 0 ? allowed
                : ((allowed << p) | (allowed >> (n - p))) & all;
            possible &= shifted;
        }
        return possible & ~used_sites;
    }

    void put_site(int x, int p) {
        assert(sites[x] < 0 && by_site[p] < 0);
        sites[x] = p;
        by_site[p] = x;
        used_sites |= bit(p);
    }

    void undo_site(int x, int p) {
        sites[x] = by_site[p] = -1;
        used_sites &= ~bit(p);
    }

    bool reader_room() const {
        assert(used_sites);
        const int anchor = first(used_sites);
        int previous = anchor;
        int room = count(used_sites);
        Mask rest = used_sites & ~bit(anchor);
        while (rest) {
            const int p = first(rest);
            room += (p - previous - 2) / 2;
            previous = p;
            rest &= rest - 1;
        }
        room += (anchor + n - previous - 2) / 2;
        return room >= a;
    }

    Mask arc_choices(int destination) const {
        const Mask d = bit(destination);
        const Mask support = moved | d;
        Mask choices = 0;
        if (count(support) < width)
            choices = all;
        else if (count(support) == width)
            choices = support;
        choices &= ~d;
        if (!(moved & d) && n - count(fixed) > width)
            choices |= d;
        return choices & ~used_arcs;
    }

    void put_arc(int d, int s) {
        assert(pull[d] < 0 && inverse[s] < 0);
        pull[d] = s;
        inverse[s] = d;
        used_arcs |= bit(s);
        if (d == s)
            fixed |= bit(d);
        else
            moved |= bit(d) | bit(s);
        max_moved = std::max(max_moved, count(moved));
    }

    void undo_arc(int d, int s, Mask old_moved, Mask old_fixed) {
        pull[d] = inverse[s] = -1;
        used_arcs &= ~bit(s);
        moved = old_moved;
        fixed = old_fixed;
    }

    int bind_reset(int site, int glyph) {
        if (reset[site] == glyph)
            return 0;
        if (reset[site] >= 0 || origin[glyph] >= 0)
            return -1;
        reset[site] = glyph;
        origin[glyph] = site;
        max_reset = std::max(max_reset, ++bound_reset);
        return 1;
    }

    int implied_site(const Read& read) const {
        if (origin[read.glyph] < 0)
            return -1;
        std::array<int, 256> ancestors;
        int length = 0;
        for (int last = reads[read.parent].last_separator; last >= 0;
             last = reads[reads[last].parent].last_separator)
            ancestors[length++] = last;
        int pos = origin[read.glyph], clock = 0;
        while (length) {
            const int when = reads[ancestors[--length]].clock;
            const int advanced = circular(pos - (when - clock) - 1);
            if (inverse[advanced] < 0)
                return -1;
            pos = inverse[advanced];
            clock = when + 1;
        }
        return circular(pos - (read.clock - clock));
    }

    int language_context(const Read& read) const {
        if (read.parent == 0)
            return a * (a + 1) + a;
        const Read& prior = reads[read.parent];
        const int prev = prior.parent == 0 ? a : reads[prior.parent].letter;
        return prev * (a + 1) + prior.letter;
    }

    void visit(int event) {
        if (stop())
            return;
        max_reads = std::max(max_reads, event);
        if (event == static_cast<int>(order.size())) {
            std::array<int, MaxCards> row;
            if (complete_row(row))
                finish_sites(row);
            return;
        }
        const int id = order[event];
        Read& read = reads[id];
        const int inferred = implied_site(read);
        if (read.known >= 0) {
            try_letter(event, id, read.known, inferred);
        } else if (inferred >= 0 && by_site[inferred] >= 0) {
            try_letter(event, id, by_site[inferred], inferred);
        } else {
            const int context = language_context(read);
            for (int i = 0; i < a && !stop(); ++i)
                try_letter(event, id, ranking[context][i], inferred);
        }
    }

    void try_letter(int event, int id, int letter, int inferred) {
        const int assigned = sites[letter];
        ++letter_nodes;
        if (assigned >= 0) {
            if (inferred < 0 || assigned == inferred)
                emit(event, id, letter, assigned);
            return;
        }
        Mask candidates = site_choices(letter);
        if (inferred >= 0)
            candidates &= bit(inferred);
        while (candidates && !stop()) {
            const int p = first(candidates);
            candidates &= candidates - 1;
            ++reader_nodes;
            put_site(letter, p);
            if (reader_room())
                emit(event, id, letter, p);
            undo_site(letter, p);
        }
    }

    void emit(int event, int id, int letter, int p) {
        Read& read = reads[id];
        read.letter = letter;
        const int last = reads[read.parent].last_separator;
        read.last_separator = letter == separator ? id : last;
        trace(event, last, read.clock, p, read.glyph);
        read.letter = read.last_separator = -1;
    }

    void trace(int event, int last, int clock, int site, int glyph) {
        if (stop())
            return;
        ++traces;
        if (last < 0) {
            const int p = circular(site + clock);
            const int bound = bind_reset(p, glyph);
            if (bound < 0)
                return;
            max_clock = std::max(max_clock, reads[order[event]].clock);
            visit(event + 1);
            if (bound > 0) {
                reset[p] = origin[glyph] = -1;
                --bound_reset;
            }
            return;
        }
        const Read& edge = reads[last];
        const int destination = circular(site + clock - edge.clock - 1);
        const int next = reads[edge.parent].last_separator;
        if (pull[destination] >= 0) {
            trace(event, next, edge.clock, circular(pull[destination] + 1), glyph);
            return;
        }
        Mask choices = arc_choices(destination);
        if (next < 0 && origin[glyph] >= 0)
            choices &= bit(circular(origin[glyph] - edge.clock - 1));
        const Mask old_moved = moved, old_fixed = fixed;
        while (choices && !stop()) {
            const int source = choices & bit(destination) ? destination : first(choices);
            choices &= ~bit(source);
            ++arc_nodes;
            put_arc(destination, source);
            trace(event, next, edge.clock, circular(source + 1), glyph);
            undo_arc(destination, source, old_moved, old_fixed);
        }
    }

    bool complete_row(std::array<int, MaxCards>& row) const {
        row = pull;
        std::vector<int> spare, ends, starts;
        for (int p = 0; p < n; ++p) {
            if (moved & bit(p)) {
                if (row[p] < 0)
                    ends.push_back(p);
                if (inverse[p] < 0)
                    starts.push_back(p);
            } else if (row[p] < 0 && inverse[p] < 0) {
                spare.push_back(p);
            }
        }
        assert(ends.size() == starts.size());
        const int extra = width - count(moved);
        assert(extra >= 0);
        if (extra > static_cast<int>(spare.size()) || (extra == 1 && ends.empty()))
            return false;
        if (ends.empty() && extra) {
            for (int j = 0; j < extra; ++j)
                row[spare[j]] = spare[(j + 1) % extra];
        } else if (!ends.empty()) {
            int from = ends.front();
            for (int j = 0; j < extra; ++j) {
                row[from] = spare[j];
                from = spare[j];
            }
            row[from] = starts.front();
            for (size_t j = 1; j < ends.size(); ++j)
                row[ends[j]] = starts[j];
        }
        for (int p = 0; p < n; ++p) {
            if (row[p] < 0)
                row[p] = p;
        }
        return true;
    }

    bool finish_sites(const std::array<int, MaxCards>& row) {
        if (stop())
            return false;
        int next = -1;
        Mask domain = 0;
        for (int x = 0; x < a; ++x) {
            if (sites[x] >= 0)
                continue;
            const Mask choices = site_choices(x);
            if (next < 0 || count(choices) < count(domain)) {
                domain = choices;
                next = x;
            }
        }
        if (next < 0) {
            write_key(row);
            return true;
        }
        while (domain && !stop()) {
            const int p = first(domain);
            domain &= domain - 1;
            put_site(next, p);
            const bool found = reader_room() && finish_sites(row);
            undo_site(next, p);
            if (found)
                return true;
        }
        return false;
    }

    void write_key(const std::array<int, MaxCards>& row) {
        ++keys;
        std::vector<int> q(reset.begin(), reset.begin() + n);
        int glyph = 0;
        for (int& slot : q) {
            if (slot >= 0)
                continue;
            while (origin[glyph] >= 0)
                ++glyph;
            slot = glyph++;
        }
        out << "{\"q\":";
        array_json(out, q);
        out << ",\"sites\":";
        array_json(out, std::vector<int>(sites.begin(), sites.begin() + a));
        out << ",\"separator_row\":";
        array_json(out, std::vector<int>(row.begin(), row.begin() + n));
        out << ",\"plaintext\":[";
        int score = 0;
        bool comma = false;
        for (const auto& line : lines) {
            if (comma)
                out << ',';
            comma = true;
            std::vector<int> text;
            for (int id : line) {
                const auto& read = reads[id];
                text.push_back(read.letter);
                score += language_scores[language_context(read)][read.letter];
            }
            array_json(out, text);
        }
        out << "],\"language_score\":" << score << "}\n";
        out.flush();
    }
};
} // namespace

int main(int argc, char** argv) {
#ifdef __APPLE__
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
#endif
    if (argc != 7)
        return 2;
    std::ifstream input(argv[1]);
    std::ofstream keys(argv[2]), status(argv[3]);
    if (!input || !keys || !status)
        return 2;
    Reader reader(input, keys, std::stod(argv[4]), std::stod(argv[5]), std::stoi(argv[6]));
    reader.run(status);
}
