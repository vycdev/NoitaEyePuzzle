// BESTTAIL on synthetic L1249 puzzle spans. Legality core from step 1437.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <limits>
#include <map>
#include <queue>
#include <numeric>
#include <stdexcept>
#include <string>
#include <time.h>
#include <type_traits>
#include <vector>

using std::max;
using std::min;
#include "mb1405_moves.h"
#include "mv1401_matching.h"

namespace {
using Mask = uint32_t;
using Line = std::vector<int>;
constexpr int Alphabet = 27;
constexpr int FiveGramModulus = 14348907;

Mask flag(int x) { return Mask(1) << x; }
int first(Mask mask) { return __builtin_ctz(mask); }
int count(Mask mask) { return __builtin_popcount(mask); }
double awake() { return double(clock_gettime_nsec_np(CLOCK_UPTIME_RAW)) * 1e-9; }
struct TimeLimit {};
struct NodeLimit {};
struct FrontierLimit {};

struct Edge {
    uint32_t parent;
    uint8_t letter, depth;
};
struct Pending {
    double upper, sum;
    uint32_t id;
    int code, compact;
};
struct Priority {
    const std::vector<Edge>* edges;
    int goal;

    bool operator()(const Pending& lhs, const Pending& rhs) const {
        if (lhs.upper != rhs.upper) return lhs.upper < rhs.upper;
        const int l = (*edges)[lhs.id].depth, r = (*edges)[rhs.id].depth;
        if ((l == goal) != (r == goal)) return l == goal;
        if (l != r) return l < r;
        if (l == goal) {
            uint32_t x = lhs.id, y = rhs.id;
            bool later = false;
            while (x != y) {
                const auto& a = (*edges)[x];
                const auto& b = (*edges)[y];
                if (a.letter != b.letter) later = a.letter > b.letter;
                x = a.parent;
                y = b.parent;
            }
            return later;
        }
        return lhs.id > rhs.id;
    }
};
struct Applied {
    uint32_t id;
    size_t mark;
    bool attached;
};

struct Step {
    int before, after, glyph, letter = -1, link = -1;
    bool transport = false;
};
struct Change { int index; Mask old; };

class Tail {
    int n, a, messages, target, start, width;
    uint64_t max_nodes;
    static constexpr int Top = 20;
    static constexpr size_t FrontierBytes = size_t(2) << 30;
    static constexpr int FourGramModulus = 531441;
    static constexpr double NoBound = std::numeric_limits<double>::infinity();
    double deadline, started;
    Mask full;
    Line readers, reader_names, incumbent_q;
    std::vector<Line> incumbent_t, text, cipher, paths;
    std::vector<Line> hidden;
    std::vector<Step> steps;
    std::vector<std::map<int, int>> trie;
    std::vector<std::vector<int>> adjacent;
    std::vector<Mask> domain;
    std::vector<Change> trail;
    std::vector<int> agenda;
    std::vector<uint8_t> queued, enabled;
    std::vector<uint64_t> scheduled_epoch;
    std::vector<uint8_t> cached_matching;
    size_t head = 0;
    uint64_t epoch = 1;
    MoveDomains<Mask> moves;
    Line first_solution_q;
    std::vector<Line> first_solution_t;
    std::ofstream fills;
    const double* model;
    double best_score, root_seconds = 0;
    Line best_q;
    std::vector<Line> best_t;
    Line best_tail, row_counts;
    Line forced_tail;
    std::vector<Mask> allowed;
    std::vector<Edge> edges{{0, 0, 0}};
    std::vector<Applied> active;
    std::vector<double> relaxed, post_terms;
    std::ofstream probes;
    double open_bound = NoBound, in_flight = NoBound, pad = 0, root_bound = NoBound;
    double before_sum = 0, dp_seconds = 0;
    int context_count = 1, hidden_count = 0, start_code = 0, start_compact = 0;
    uint64_t queue_peak = 0, replayed = 0;
    uint64_t nodes = 0, key_nodes = 0, operations = 0;
    int depth = 0, fillings = 0, open_names = 0, open_arcs = 0;

    int at(int perm, int slot, bool inverse = false) const {
        return perm * 2 * n + (inverse ? n : 0) + slot;
    }
    int perm_count() const { return int(adjacent.size()); }

    void check_time() const {
        if (awake() >= deadline) throw TimeLimit{};
    }
    void schedule(int id) {
        if (!queued[id]) {
            queued[id] = true;
            agenda.push_back(id);
        }
    }
    void changed(int perm) {
        if (scheduled_epoch[perm] == epoch) return;
        scheduled_epoch[perm] = epoch;
        schedule(perm);
        for (int link : adjacent[perm]) if (enabled[link]) schedule(perm_count() + link);
    }
    void clear_agenda() {
        while (head < agenda.size()) queued[agenda[head++]] = false;
        agenda.clear();
        head = 0;
        ++epoch;
    }
    bool restrict_to(int index, Mask allowed) {
        const Mask old = domain[index];
        const Mask keep = old & allowed;
        if (keep == old) return keep != 0;
        trail.push_back({index, old});
        domain[index] = keep;
        const int perm = index / (2 * n);
        const bool inverse = index % (2 * n) >= n;
        const int slot = index % n;
        changed(perm);
        for (Mask removed = old ^ keep; removed; removed &= removed - 1) {
            const int opposite = at(perm, first(removed), !inverse);
            trail.push_back({opposite, domain[opposite]});
            domain[opposite] &= ~flag(slot);
            if (!domain[opposite]) return false;
        }
        return keep != 0;
    }
    void undo(size_t mark) {
        clear_agenda();
        while (trail.size() > mark) {
            const auto change = trail.back();
            trail.pop_back();
            domain[change.index] = change.old;
        }
    }
    bool permutation(int perm) {
        if (perm < a) {
            moves.sync(perm, &domain[at(perm, 0)]);
            for (int slot = 0; slot < n; ++slot) {
                if (!restrict_to(at(perm, slot), moves.support(perm, slot))) return false;
            }
            return true;
        }
        for (bool inverse : {false, true}) {
            for (int slot = 0; slot < n; ++slot) {
                const Mask options = domain[at(perm, slot, inverse)];
                if (count(options) != 1) continue;
                const int image = first(options);
                Mask rivals = domain[at(perm, image, !inverse)] & ~flag(slot);
                for (; rivals; rivals &= rivals - 1) {
                    if (!restrict_to(at(perm, first(rivals), inverse), ~flag(image))) return false;
                }
            }
        }
        const Mask* f = &domain[at(perm, 0)];
        const Mask* inv = f + n;
        int live = 0, minimum = n;
        bool isolated = true;
        for (int slot = 0; slot < n; ++slot) {
            if (!f[slot] || !inv[slot]) return false;
            if (count(f[slot]) > 1) {
                ++live;
                minimum = std::min(minimum, count(f[slot]));
            } else if (inv[first(f[slot])] != flag(slot)) {
                isolated = false;
            }
            if (count(inv[slot]) > 1) minimum = std::min(minimum, count(inv[slot]));
            else if (f[first(inv[slot])] != flag(slot)) isolated = false;
        }
        if (isolated && (!live || minimum > live / 2)) return true;
        Matching<Mask> matching(f, inv, n, full);
        if (!matching.solve(cached_matching.data() + perm * n)) return false;
        for (int slot = 0; slot < n; ++slot) {
            if (!restrict_to(at(perm, slot), matching.component[slot])) return false;
        }
        return true;
    }
    Mask reached(const Mask* forward, const Mask* inverse, Mask origins, Mask targets) const {
        if (origins == full) return targets;
        Mask remaining = origins, missing = targets;
        for (int i = 0; i < 3 && remaining && missing; ++i) {
            missing &= ~forward[first(remaining)];
            remaining &= remaining - 1;
        }
        for (Mask bits = missing; remaining && bits; bits &= bits - 1) {
            const int slot = first(bits);
            if (inverse[slot] & remaining) missing ^= flag(slot);
        }
        return targets & ~missing;
    }
    // For C = B o F, propagate both endpoint glyph domains and the
    // supported arcs of the shared letter action. The inverse pass tracks
    // each named glyph across appearances as well as the forward slot pass.
    bool compose(int b, bool bi, int f, bool fi, int c, bool ci) {
        const int ib = at(b, 0, bi), iff = at(f, 0, fi), ic = at(c, 0, ci);
        const Mask* bp = &domain[ib];
        const Mask* bn = &domain[at(b, 0, !bi)];
        const Mask* fp = &domain[iff];
        const Mask* fn = &domain[at(f, 0, !fi)];
        const Mask* cp = &domain[ic];
        const Mask* cn = &domain[at(c, 0, !ci)];
        Mask prior_choices = 0, prior_slots = 0, keep = 0, united = 0;
        for (int p = 0; p < n; ++p) {
            const Mask choices = fp[p], slots = cp[p];
            if (choices != prior_choices || slots != prior_slots) {
                prior_choices = choices;
                prior_slots = slots;
                keep = reached(bn, bp, slots, choices);
                united = reached(bp, bn, choices, slots);
            }
            if (keep != choices && !restrict_to(iff + p, keep)) return false;
            if (united != slots && !restrict_to(ic + p, united)) return false;
        }
        prior_choices = prior_slots = united = 0;
        for (int p = 0; p < n; ++p) {
            const Mask choices = fn[p], slots = bp[p];
            if (choices != prior_choices || slots != prior_slots) {
                prior_choices = choices;
                prior_slots = slots;
                united = reached(cp, cn, choices, slots);
            }
            if (united != slots && !restrict_to(ib + p, united)) return false;
        }
        return true;
    }
    bool propagate() {
        while (head < agenda.size()) {
            const int id = agenda[head++];
            queued[id] = false;
            ++epoch;
            if ((++operations & 255) == 0) check_time();
            if (id < perm_count()) {
                if (!permutation(id)) return false;
            } else {
                const auto& step = steps[id - perm_count()];
                if (!compose(step.before, false, step.letter, false, step.after, false) ||
                    !compose(step.letter, true, step.before, true, step.after, true)) return false;
            }
        }
        clear_agenda();
        return true;
    }

    int new_deck() {
        const int id = perm_count();
        adjacent.emplace_back();
        return id;
    }
    void attach(int id, int x) {
        auto& step = steps[id];
        step.letter = x;
        // A dynamic link is attached to its current letter for just this
        // subtree; its endpoints are permanent trie links.
        adjacent[x].push_back(id);
        enabled[id] = true;
        schedule(perm_count() + id);
    }
    bool observe(const Step& step, int x) {
        return restrict_to(at(step.before, step.glyph, true), flag(readers[x]));
    }
    Line preferred_names() {
        bool preferred = true;
        for (int slot = 0; slot < n; ++slot) preferred &= bool(domain[at(a, slot)] & flag(incumbent_q[slot]));
        if (preferred) return incumbent_q;
        Matching<Mask> matching(&domain[at(a, 0)], &domain[at(a, 0, true)], n, full);
        if (!matching.solve(cached_matching.data() + a * n)) throw std::logic_error("name matching vanished");
        return Line(matching.row_to_col.begin(), matching.row_to_col.begin() + n);
    }
    Line preferred_row(int x) {
        bool preferred = true;
        for (int slot = 0; slot < n; ++slot) {
            preferred &= bool(domain[at(x, slot)] & flag((incumbent_t[x][slot] + 1) % n));
        }
        if (preferred) return incumbent_t[x];
        moves.sync(x, &domain[at(x, 0)]);
        const MoveRow row = moves.first(x);
        Line result(n);
        for (int slot = 0; slot < n; ++slot) result[slot] = row[slot];
        return result;
    }
    bool replay(const Line& names, const std::vector<Line>& rows) const {
        for (int m = 0; m < messages; ++m) {
            Line deck = names, next(n);
            for (int i = 0; i < int(text[m].size()); ++i) {
                const int x = text[m][i];
                if (deck[readers[x]] != cipher[m][i]) return false;
                for (int site = 0; site < n; ++site) next[site] = deck[(rows[x][site] + 1) % n];
                deck.swap(next);
            }
        }
        return true;
    }

    // Once all emissions are chosen, find one legal completion. Prefer the
    // incumbent's surviving arcs, but never freeze an unsupported choice.
    // If a trial completion fails, split a shared key arc on a failed glyph's
    // path; unobserved perturbations can remain domains until key completion.
    bool witness() {
        ++key_nodes;
        check_time();
        Line names = preferred_names();
        std::vector<Line> rows;
        for (int x = 0; x < a; ++x) rows.push_back(preferred_row(x));

        int pivot = -1, narrowest = n + 1;
        auto consider = [&](int index) {
            const int width = count(domain[index]);
            if (width > 1 && width < narrowest) {
                pivot = index;
                narrowest = width;
            }
        };
        std::vector<Line> push(a, Line(n));
        for (int x = 0; x < a; ++x) for (int s = 0; s < n; ++s) {
            push[x][(rows[x][s] + 1) % n] = s;
        }
        Line initial(n);
        for (int s = 0; s < n; ++s) initial[names[s]] = s;
        int failures = 0;
        for (int m = 0; m < messages && narrowest > 2; ++m) {
            Line positions = initial;
            for (int i = 0; i < int(text[m].size()); ++i) {
                const int glyph = cipher[m][i];
                const int x = text[m][i];
                if (positions[glyph] != readers[x]) {
                    ++failures;
                    // Trace backwards from the failed read through the
                    // currently chosen rows. Any satisfying key differs on
                    // this path or on the initial glyph-to-slot assignment.
                    int site = readers[x];
                    for (int j = i - 1; j >= 0; --j) {
                        const int prior = text[m][j];
                        consider(at(prior, site));
                        site = (rows[prior][site] + 1) % n;
                    }
                    consider(at(a, site));
                    if (narrowest == 2) break;
                }
                for (int& site : positions) site = push[x][site];
            }
        }
        if (!failures) {
            if (!replay(names, rows)) throw std::logic_error("glyph replay disagrees with deck replay");
            first_solution_q = std::move(names);
            first_solution_t = std::move(rows);
            return true;
        }
        if (pivot < 0) return false;
        const int perm = pivot / (2 * n), slot = pivot % n;
        const int preferred = perm == a ? names[slot] : (rows[perm][slot] + 1) % n;
        const size_t mark = trail.size();
        for (Mask allowed : {flag(preferred), ~flag(preferred)}) {
            const bool found = restrict_to(pivot, allowed) && propagate() && witness();
            undo(mark);
            if (found) return true;
        }
        return false;
    }

    double term(int position, int code, int x) const {
        int off = 0, level_size = Alphabet;
        for (int i = 0; i < std::min(position, 4); ++i) {
            off += level_size;
            level_size *= Alphabet;
        }
        return model[off + (code * Alphabet + x) % FiveGramModulus];
    }
    double score() const {
        double sum = 0;
        int letters = 0;
        for (int m = 0; m < messages; ++m) {
            int code = 0;
            for (int i = 0; i < int(text[m].size()); ++i) {
                const int x = text[m][i];
                if (hidden[m][i]) {
                    sum += term(i, code, x);
                    ++letters;
                }
                code = (code * Alphabet + x) % FiveGramModulus;
            }
        }
        return sum / std::max(1, letters);
    }

    // The suffix Viterbi program relaxes shared key consistency, preserving
    // each position's root-supported letters and the exact frozen R2 context.
    void prepare_bound() {
        const double begin = awake();
        for (int i = 0; i < 4; ++i) context_count *= a;
        std::vector<int> model_context(context_count);
        for (int i = 1; i < context_count; ++i)
            model_context[i] = Alphabet * model_context[i / a] + i % a;
        allowed.resize(width);
        for (int d = 0; d < width; ++d) {
            const auto& step = steps[paths[target][start+d]];
            Mask options = letters(domain[at(step.before, step.glyph, true)]);
            if (step.letter >= 0) options &= flag(step.letter);
            if (!forced_tail.empty()) options &= flag(forced_tail[d]);
            allowed[d] = options;
        }
        double scale = 0;
        // Include short contexts, and all full-context terms for this alphabet.
        for (int pos = 0, contexts = 1; pos <= 4; ++pos, contexts *= a) {
            for (int i = 0; i < contexts; ++i) for (int x = 0; x < a; ++x) {
                const double value = term(pos, model_context[i], x);
                if (!std::isfinite(value)) throw std::logic_error("nonfinite R2 term");
                scale = std::max(scale, std::abs(value));
            }
            check_time();
        }
        // Cover differing summation orders of the relaxed tail and Python's
        // sequential whole-text total. For k terms each <= scale in magnitude,
        // the sequential error is <= gamma_k * k * scale, gamma_k = ku/(1-ku).
        // This padding covers both sums, one rounded division and subnormals.
        int total = 0;
        for (const auto& h : hidden)
            total += int(std::count(h.begin(), h.end(), 1));
        const double length = double(total + 8);
        pad = 16 * std::numeric_limits<double>::epsilon() * length * length *
              std::max(1.0, scale);

        for (int m = 0; m < messages; ++m) {
            int code = 0;
            for (int i = 0; i < int(text[m].size()); ++i) {
                if (m == target && i == start) break;
                const int x = text[m][i];
                if (hidden[m][i]) {
                    const double value = term(i, code, x);
                    if (m <= target) before_sum += value;
                    else post_terms.push_back(value);
                }
                code = (code * Alphabet + x) % FourGramModulus;
                if (m == target) start_compact = (start_compact * a + x) % context_count;
            }
            if (m == target) start_code = code;
        }
        hidden_count = std::max(1, total);
        // Include fixed later messages in one cached upper-bound sum. Exact
        // leaf totals still add those terms in their original Python order.
        post_sum = std::accumulate(post_terms.begin(), post_terms.end(), 0.0);
        relaxed.resize(size_t(width) * context_count);
        for (int d = width - 1; d >= 0; --d) {
            const int position = start+d;
            const int contexts = position >= 4 ? context_count : power(a, position);
            auto* row = &relaxed[size_t(d) * context_count];
            const auto* next = d+1 == width ? nullptr : row + context_count;
            const Mask mask = allowed[d];
            const int offset = model_offset(position);
            for (int c = 0; c < contexts; ++c) {
                double best = -NoBound;
                const double* terms = model + offset + Alphabet * model_context[c];
                int next_context = a * (c % (context_count / a));
                for (Mask bits = mask; bits; bits &= bits - 1) {
                    const int x = first(bits);
                    best = std::max(best, terms[x] + (next ? next[next_context+x] : 0.0));
                }
                row[c] = best;
                if ((c & 2047) == 0) check_time();
            }
        }
        dp_seconds = awake() - begin;
        root_bound = upper(before_sum, residual(0, start_compact));
    }

    std::ifstream probe_input;
    double post_sum = 0;

    bool parse_probe(Line& prefix) {
        int length;
        if (!(probe_input >> length)) return false;
        if (length < 0 || length > width) throw std::logic_error("invalid probe length");
        prefix.resize(length);
        for (int& letter : prefix) probe_input >> letter;
        if (!probe_input) throw std::logic_error("truncated probe");
        return true;
    }
    static int power(int base, int exponent) {
        int result = 1;
        for (int i = 0; i < exponent; ++i) result *= base;
        return result;
    }
    static int model_offset(int position) {
        int offset = 0, scale = Alphabet;
        for (int i = 0; i < std::min(position, 4); ++i) {
            offset += scale;
            scale *= Alphabet;
        }
        return offset;
    }
    Mask letters(Mask sites) const {
        Mask options = 0;
        for (; sites; sites &= sites - 1) {
            const int x = reader_names[first(sites)];
            if (x >= 0) options |= flag(x);
        }
        return options;
    }
    double residual(int d, int c) const {
        return d == width ? 0.0 : relaxed[size_t(d) * context_count + c];
    }
    double upper(double sum, double remaining) const {
        return (sum + remaining + post_sum + pad) / hidden_count;
    }
    double complete_score(double sum) const {
        for (double value : post_terms) sum += value;
        return sum / hidden_count;
    }
    void backtrack() {
        const auto item = active.back();
        const auto& edge = edges[item.id];
        if (item.attached) {
            const int id = paths[target][start + edge.depth - 1];
            enabled[id] = false;
            adjacent[edge.letter].pop_back();
            steps[id].letter = -1;
        }
        undo(item.mark);
        active.pop_back();
    }
    bool materialize(uint32_t id) {
        // Move the reversible propagator to the longest common prefix with
        // the queue state, then apply only its missing observations.
        std::array<uint32_t, 256> missing;
        int needed = 0;
        while (id && (edges[id].depth > active.size() ||
                      active[edges[id].depth-1].id != id)) {
            missing[needed++] = id;
            id = edges[id].parent;
        }
        while (active.size() > edges[id].depth) backtrack();
        while (needed) {
            ++replayed;
            const uint32_t child = missing[--needed];
            const auto& edge = edges[child];
            const int position = start + edge.depth-1;
            const int step_id = paths[target][position];
            auto& step = steps[step_id];
            const bool forced = step.letter >= 0;
            const bool transport = !forced && step.transport;
            active.push_back({child, trail.size(), false});
            if (forced ? step.letter != edge.letter : !observe(step, edge.letter)) {
                backtrack();
                return false;
            }
            if (transport) {
                attach(step_id, edge.letter);
                active.back().attached = true;
            }
            if (!forced && !propagate()) {
                backtrack();
                return false;
            }
            text[target][position] = edge.letter;
        }
        return true;
    }
    Mask next_letters(int d, const Step& step, int x) const {
        const auto& next = steps[paths[target][start+d]];
        const Mask old_positions = domain[at(step.before, next.glyph, true)];
        const Mask new_positions = domain[at(next.before, next.glyph, true)];
        Mask candidates = allowed[d] & letters(new_positions), viable = 0;
        for (Mask bits = candidates; bits; bits &= bits - 1) {
            const int y = first(bits);
            if (old_positions & domain[at(x, readers[y])]) viable |= flag(y);
        }
        return viable;
    }
    Pending extend(const Pending& state, int d, const Step& step, int x) const {
        const int code = (state.code * Alphabet + x) % FourGramModulus;
        const int compact = (state.compact * a + x) % context_count;
        const double sum = state.sum + term(start+d, state.code, x);
        double bound;
        if (d+1 == width) {
            bound = complete_score(sum);
            if (bound > state.upper)
                throw std::logic_error("leaf exceeds parent bound");
        } else {
            double best = -NoBound;
            Mask next = next_letters(d+1, step, x);
            for (; next; next &= next - 1) {
                const int y = first(next);
                const int following = (compact * a + y) % context_count;
                best = std::max(best, term(start+d+1, code, y) + residual(d+2, following));
            }
            bound = std::min(state.upper, upper(sum, best));
        }
        return {bound, sum, uint32_t(edges.size()), code, compact};
    }
    void audit_bound() {
        if (!probes.is_open()) return;
        Line prefix;
        while (parse_probe(prefix)) {
            check_time();
            Pending state{root_bound, before_sum, 0, start_code, start_compact};
            for (int d = 0; d < int(prefix.size()); ++d) {
                const auto& step = steps[paths[target][start+d]];
                const int x = prefix[d];
                const Pending child = extend(state, d, step, x);
                edges.push_back({state.id, uint8_t(x), uint8_t(d+1)});
                state = child;
                if (!materialize(state.id)) throw std::logic_error("infeasible audit prefix");
            }
            probes << std::setprecision(17) << state.upper << '\n';
            while (!active.empty()) backtrack();
            edges.resize(1);
        }
    }
    void emit(double exact) {
        if (!witness()) return;
        if (score() != exact) throw std::logic_error("exact whole-text score differs");
        ++fillings;
        // Each line is a complete ranked witness, with the fixed exterior
        // reconstructed independently by the Python runner.
        fills << std::setprecision(17) << exact;
        for (int i = start; i < int(text[target].size()); ++i) fills << ' ' << text[target][i];
        for (int value : first_solution_q) fills << ' ' << value;
        for (const auto& row : first_solution_t)
            for (int value : row) fills << ' ' << value;
        fills << '\n';
        if (exact > best_score) {
            best_score = exact;
            best_q = first_solution_q;
            best_t = first_solution_t;
            best_tail = text[target];
        }
    }
    void best_first() {
        std::priority_queue<Pending, std::vector<Pending>, Priority> queue{Priority{&edges, width}};
        if (root_bound != -NoBound)
            queue.push({root_bound, before_sum, 0, start_code, start_compact});
        try {
            while (!queue.empty() && fillings < Top) {
                check_time();
                if (nodes >= max_nodes) throw NodeLimit{};
                queue_peak = std::max<uint64_t>(queue_peak, queue.size());
                const Pending state = queue.top();
                queue.pop();
                in_flight = state.upper;
                ++nodes;
                const int d = edges[state.id].depth;
                depth = std::max(depth, d);
                if (materialize(state.id)) {
                    if (d == width) emit(state.upper);
                    else {
                        const auto& step = steps[paths[target][start+d]];
                        Mask mask = allowed[d] & letters(domain[at(step.before, step.glyph, true)]);
                        if (step.letter >= 0) mask &= flag(step.letter);
                        for (; mask; mask &= mask - 1) {
                            const int x = first(mask);
                            const Pending child = extend(state, d, step, x);
                            if (child.upper == -NoBound) continue;
                            // Reserve headroom for vector growth as well as the
                            // Viterbi array, trail, solver library and Python host.
                            if (2 * (edges.size()*sizeof(Edge) +
                                     (queue.size()+1)*sizeof(Pending)) > FrontierBytes)
                                throw FrontierLimit{};
                            edges.push_back({state.id, uint8_t(x), uint8_t(d+1)});
                            queue.push(child);
                        }
                    }
                }
                in_flight = -NoBound;
            }
        } catch (...) {
            open_bound = queue.empty() ? in_flight : std::max(in_flight, queue.top().upper);
            throw;
        }
        open_bound = queue.empty() ? -NoBound : queue.top().upper;
    }

    bool initialize(std::istream& in) {
        int forced_size;
        if (!(in >> forced_size) ||
            (forced_size != 0 && forced_size != int(text[target].size()) - start)) {
            throw std::runtime_error("invalid membership query");
        }
        forced_tail.resize(forced_size);
        for (int& letter : forced_tail) in >> letter;
        for (int x = 0; x <= a; ++x) {
            schedule(x);
            for (int site = 0; site < n; ++site) {
                Mask allowed;
                in >> allowed;
                if (!restrict_to(at(x, site), allowed)) return false;
            }
        }
        for (int id = 0; id < int(steps.size()); ++id) {
            const int x = steps[id].letter;
            if (x < 0) continue;
            if (!observe(steps[id], x)) return false;
            if (steps[id].transport) attach(id, x);
        }
        if (!in) throw std::runtime_error("invalid tail input");
        if (!propagate()) return false;
        trail.clear();
        for (int x = 0; x < a; ++x) {
            moves.sync(x, &domain[at(x, 0)], true);
            row_counts.push_back(int(moves.count(x)));
            for (int s = 0; s < n; ++s) open_arcs += count(domain[at(x, s)]) > 1;
        }
        for (int s = 0; s < n; ++s) open_names += count(domain[at(a, s)]) > 1;
        return true;
    }

public:
    Tail(std::istream& in, const double* scores, const char* log, double end, uint64_t cap,
         const char* probe_source, const char* probe_target)
        : max_nodes(cap), deadline(end), started(awake()), fills(log), model(scores) {
        if (*probe_source) {
            probe_input.open(probe_source);
            probes.open(probe_target);
            if (!probe_input || !probes) throw std::runtime_error("invalid bound probe paths");
        }
        in >> n >> a >> messages >> target >> start;
        if (!in || !fills || n < 2 || n > 29 || a < 1 || a > n || a > Alphabet ||
            target < 0 || target >= messages || start < 0) {
            throw std::runtime_error("invalid tail dimensions or log path");
        }
        auto line = [&](int length) {
            Line values(length);
            for (int& value : values) in >> value;
            return values;
        };
        full = flag(n) - 1;
        readers = line(a);
        reader_names.assign(n, -1);
        for (int x = 0; x < a; ++x) reader_names.at(readers[x]) = x;
        incumbent_q = line(n);
        for (int x = 0; x < a; ++x) incumbent_t.push_back(line(n));
        for (int m = 0; m < messages; ++m) {
            int length;
            in >> length;
            cipher.push_back(line(length));
            text.push_back(line(length));
            hidden.push_back(line(length));
        }
        width = int(text[target].size()) - start;
        if (!in || width < 1 || width > 255) throw std::runtime_error("invalid tail input");
        best_score = score();
        best_q = incumbent_q;
        best_t = incumbent_t;
        best_tail = text[target];

        adjacent.resize(a);
        const int reset = new_deck();
        trie.resize(1);
        for (int m = 0; m < messages; ++m) {
            int node = reset;
            paths.emplace_back();
            for (int i = 0; i < int(text[m].size()); ++i) {
                const int glyph = cipher[m][i];
                auto [it, inserted] = trie[node - a].try_emplace(glyph, int(steps.size()));
                const int id = it->second;
                if (inserted) {
                    const int next = new_deck();
                    steps.push_back({node, next, glyph});
                    trie.emplace_back();
                }
                auto& step = steps[id];
                step.transport |= i + 1 < int(text[m].size());
                if (m != target || i < start) {
                    const int letter = text[m][i];
                    if (step.letter >= 0 && step.letter != letter) {
                        throw std::runtime_error("fixed emission disagrees on shared ciphertext prefix");
                    }
                    step.letter = letter;
                }
                paths.back().push_back(id);
                node = step.after;
            }
        }
        for (int id = 0; id < int(steps.size()); ++id) {
            adjacent[steps[id].before].push_back(id);
            adjacent[steps[id].after].push_back(id);
        }
        domain.assign(2 * n * perm_count(), full);
        queued.resize(perm_count() + steps.size());
        enabled.resize(steps.size());
        scheduled_epoch.resize(perm_count());
        cached_matching.assign(perm_count() * n, 255);
        moves.build(n, a);
    }

    void run(std::istream& in, std::ostream& out) {
        std::string status = "EXHAUSTED";
        try {
            if (initialize(in)) {
                root_seconds = awake() - started;
                prepare_bound();
                audit_bound();
                best_first();
                if (fillings == Top && open_bound != -NoBound) status = "TOP20";
            } else {
                status = "INCONSISTENT_FIXED";
            }
        } catch (const TimeLimit&) {
            status = "TIME";
        } catch (const NodeLimit&) {
            status = "NODES";
        } catch (const FrontierLimit&) {
            status = "FRONTIER_MEMORY";
        }
        out << std::setprecision(17) << "{\"stop\":\"" << status
            << "\",\"elapsed\":" << awake() - started << ",\"root_seconds\":" << root_seconds
            << ",\"nodes\":" << nodes << ",\"key_nodes\":" << key_nodes
            << ",\"operations\":" << operations << ",\"max_depth\":" << depth
            << ",\"fillings\":" << fillings << ",\"unforced_names\":" << open_names
            << ",\"unforced_arcs\":" << open_arcs << ",\"best_S\":" << best_score
            << ",\"dp_seconds\":" << dp_seconds << ",\"replayed_prefix_edges\":" << replayed
            << ",\"frontier_peak\":" << queue_peak << ",\"frontier_edges\":" << edges.size()
            << ",\"root_bound\":";
        if (std::isfinite(root_bound)) out << root_bound; else out << "null";
        out << ",\"open_bound\":";
        if (std::isfinite(open_bound)) out << open_bound; else out << "null";
        out << ",\"gap\":";
        if (open_bound == -NoBound && status != "INCONSISTENT_FIXED") out << '0';
        else if (std::isfinite(open_bound)) out << std::max(0.0, open_bound-best_score);
        else out << "null";
        auto array = [&](const Line& row) {
            out << '[';
            for (int i = 0; i < int(row.size()); ++i) {
                if (i) out << ',';
                out << row[i];
            }
            out << ']';
        };
        out << ",\"row_counts\":";
        array(row_counts);
        out << ",\"q\":";
        array(best_q);
        out << ",\"T\":[";
        for (int x = 0; x < a; ++x) {
            if (x) out << ',';
            array(best_t[x]);
        }
        out << "],\"line\":";
        array(best_tail);
        out << "}\n";
    }
};
}

extern "C" int bt1440_fill(const char* input, const char* output, const char* log,
                           const double* scores, double deadline, uint64_t cap,
                           const char* probe_input, const char* probe_output) {
    std::ifstream in(input);
    std::ofstream out(output);
    try {
        Tail tail(in, scores, log, deadline, cap, probe_input, probe_output);
        tail.run(in, out);
        return out ? 0 : 2;
    } catch (const std::exception& error) {
        out << error.what() << '\n';
        return 1;
    }
}
