// Exact one-suffix search for the synthetic L1249 deck puzzle.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <map>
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
struct FillLimit {};

struct Step {
    int before, after, glyph, letter = -1, link = -1;
    bool transport = false;
};
struct Change { int index; Mask old; };

class Tail {
    int n, a, messages, target, start, limit;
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
    void leaf() {
        if (!witness()) return;
        ++fillings;
        for (int i = start; i < int(text[target].size()); ++i) fills << text[target][i] << ' ';
        fills << '\n';
        const double candidate_score = score();
        if (candidate_score > best_score) {
            best_score = candidate_score;
            best_q = first_solution_q;
            best_t = first_solution_t;
            best_tail = text[target];
        }
        if (fillings >= limit) throw FillLimit{};
    }
    void search(int pos, int code) {
        check_time();
        ++nodes;
        depth = std::max(depth, pos - start);
        if (pos == int(text[target].size())) {
            leaf();
            return;
        }
        const int id = paths[target][pos];
        auto& step = steps[id];
        const int forced = forced_tail.empty() ? -1 : forced_tail[pos - start];
        if (step.letter >= 0) {
            if (forced >= 0 && forced != step.letter) return;
            text[target][pos] = step.letter;
            search(pos + 1, (code * Alphabet + step.letter) % FiveGramModulus);
            return;
        }
        const Mask sites = domain[at(step.before, step.glyph, true)];
        std::vector<std::pair<double, int>> options;
        for (Mask bits = sites; bits; bits &= bits - 1) {
            const int x = reader_names[first(bits)];
            if (x >= 0 && (forced < 0 || x == forced)) options.emplace_back(-term(pos, code, x), x);
        }
        std::sort(options.begin(), options.end());
        for (auto [priority, x] : options) {
            const size_t mark = trail.size();
            const bool observed = observe(step, x);
            if (observed && step.transport) attach(id, x);
            if (observed && propagate()) {
                text[target][pos] = x;
                search(pos + 1, (code * Alphabet + x) % FiveGramModulus);
            }
            if (enabled[id]) {
                enabled[id] = false;
                adjacent[x].pop_back();
                step.letter = -1;
            }
            undo(mark);
        }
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
    Tail(std::istream& in, const double* scores, const char* log, double end, int cap)
        : limit(cap), deadline(end), started(awake()), fills(log), model(scores) {
        in >> n >> a >> messages >> target >> start;
        if (!in || !fills || n < 2 || n > 29 || a < 1 || a > n ||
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
        if (!in || start > int(text[target].size())) throw std::runtime_error("invalid tail input");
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
                int code = 0;
                for (int i = 0; i < start; ++i) code = (code * Alphabet + text[target][i]) % FiveGramModulus;
                search(start, code);
            } else {
                status = "INCONSISTENT_FIXED";
            }
        } catch (const TimeLimit&) {
            status = "TIME";
        } catch (const FillLimit&) {
            status = "FILLINGS";
        }
        out << std::setprecision(17) << "{\"stop\":\"" << status
            << "\",\"elapsed\":" << awake() - started << ",\"root_seconds\":" << root_seconds
            << ",\"nodes\":" << nodes << ",\"key_nodes\":" << key_nodes
            << ",\"operations\":" << operations << ",\"max_depth\":" << depth
            << ",\"fillings\":" << fillings << ",\"unforced_names\":" << open_names
            << ",\"unforced_arcs\":" << open_arcs << ",\"best_S\":" << best_score;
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

extern "C" int ts1437_fill(const char* input, const char* output, const char* log,
                          const double* scores, double deadline, int cap) {
    std::ifstream in(input);
    std::ofstream out(output);
    try {
        Tail tail(in, scores, log, deadline, cap);
        tail.run(in, out);
        return out ? 0 : 2;
    } catch (const std::exception& error) {
        out << error.what() << '\n';
        return 1;
    }
}
