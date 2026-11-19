// Upper bounds for the four-letter score used by R2 in the card puzzle.
#pragma once

#include <array>
#include <limits>
#include <iomanip>

struct R2Table {
    static constexpr int radix = 27;
    static constexpr int contexts = radix * radix * radix;
    static constexpr std::array<int, 5> power = {1, 27, 729, 19683, 531441};
    static constexpr std::array<int, 5> broad = {1, 28, 784, 21952, 614656};
    std::array<std::vector<double>, 5> wildcard;
    std::array<std::vector<double>, 4> suffix;
    std::vector<double> scores;

    static int offset(int order) {
        int result = 0;
        for (int i = 1; i < order; ++i) result += power[i];
        return result;
    }

    void init(const std::vector<double>& source, int alphabet, int max_length,
              const std::vector<int>& perm) {
        scores = source;
        for (int order = 1; order <= 4; ++order) {
            int off = offset(order);
            auto& values = wildcard[order];
            values.resize(broad[order]);
            for (int i = 0; i < broad[order]; ++i) {
                int code = i, plain = 0, place = -1;
                for (int j = 0; j < order; ++j) {
                    int x = code % 28;
                    code /= 28;
                    if (x == 27) { place = j; break; }
                    plain += perm[x] * power[j];
                }
                if (place < 0) {
                    values[i] = source[off + plain];
                } else {
                    double best = -std::numeric_limits<double>::infinity();
                    const int start = i - 27 * broad[place];
                    for (int x = 0; x < alphabet; ++x)
                        best = std::max(best, values[start + x * broad[place]]);
                    values[i] = best;
                }
            }
            for (int i = 0; i < power[order]; ++i) {
                int code = i, index = 0;
                for (int j = 0; j < order; ++j) {
                    index += code % radix * broad[j];
                    code /= radix;
                }
                scores[off + i] = values[index];
            }
        }
        for (int order = 0; order <= 3; ++order)
            suffix[order].resize((max_length + 1) * power[order]);
        // V[k,h] = max_x (score(h,x) + V[k-1,shift(h,x)]).
        for (int k = 1; k <= max_length; ++k) {
            for (int order = 0; order <= 3; ++order) {
                const int next = std::min(order + 1, 3), off = offset(order + 1);
                const double* previous = suffix[next].data() + (k - 1) * power[next];
                double* current = suffix[order].data() + k * power[order];
                for (int h = 0; h < power[order]; ++h) {
                    double best = -std::numeric_limits<double>::infinity();
                    const int shifted = (h * radix) % power[next];
                    for (int x = 0; x < alphabet; ++x)
                        best = std::max(best, scores[off + h * radix + x] + previous[shifted + x]);
                    current[h] = best;
                }
            }
        }
    }

    double window(const Mask* domains, int order) const {
        int combinations = 1, approximate = 0;
        for (int j = 0; j < order; ++j) {
            Mask choices = domains[order - 1 - j];
            combinations *= pc(choices);
            approximate += (pc(choices) == 1 ? bit(choices) : 27) * broad[j];
        }
        if (combinations > 64) return wildcard[order][approximate];
        return exact_window(domains, order, offset(order), 0);
    }

    double exact_window(const Mask* domains, int left, int off, int code) const {
        if (!left) return scores[off + code];
        double best = -std::numeric_limits<double>::infinity();
        for (Mask choices = *domains; choices; choices &= choices - 1)
            best = std::max(best, exact_window(domains + 1, left - 1, off, code * radix + bit(choices)));
        return best;
    }

    double free_suffix(int length, int context, int history) const {
        int order = std::min(context, 3);
        return suffix[order][length * power[order] + history];
    }
};

struct R2Bounds {
    enum Mode { Off, Prune, Shadow, Probe };
    Mode mode = Off;
    R2Table model, shuffled;
    std::string permutation_path;
    std::ofstream log, toy;
    std::vector<int> initial, prefix;
    std::vector<std::array<int, 32>> last_use;
    int unknown = 0;
    Mask reader_mask = 0, all_letters = 0;
    double rounding = 0;
    uint64_t calls = 0, pruned = 0, planted_pruned = 0;
    static constexpr double floor = -2.46;

    template<class Solver>
    void init(Solver& s) {
        if (mode == Off) return;
        const int n = s.n;
        std::vector<int> identity(27), perm(27);
        std::iota(identity.begin(), identity.end(), 0);
        perm = identity;
        if (!permutation_path.empty()) {
            std::ifstream in(permutation_path);
            for (int& x : perm) in >> x;
            auto check = perm;
            std::sort(check.begin(), check.end());
            if (!in || check != identity) throw std::runtime_error("invalid R2 letter permutation");
        }

        const auto& clues = s.knowntext;
        int max_length = 0;
        initial.resize(clues.size());
        prefix.resize(clues.size());
        last_use.resize(clues.size());
        std::vector<std::array<int, 32>> children(s.adj.size());
        for (auto& row : children) row.fill(-1);
        for (const auto& edge : s.links) children[edge.b][edge.f] = edge.c;
        for (std::size_t b = 0; b < clues.size(); ++b) {
            const auto& row = clues[b];
            const int length = int(row.size());
            unknown += std::count(row.begin(), row.end(), -1);
            max_length = std::max(max_length, length);
            initial[b] = s.a;
            while (prefix[b] + 1 < length && row[prefix[b]] >= 0 && row[prefix[b] + 1] >= 0) {
                initial[b] = children[initial[b]][row[prefix[b]++]];
                if (initial[b] < 0) throw std::runtime_error("missing R2 prefix state");
            }

            std::array<int, 32> last;
            last.fill(-1);
            for (int t = 0; t < length; ++t) last[s.fullcipher[b][t]] = t;
            last_use[b] = last;
        }
        for (int r : s.readers) reader_mask |= Mask(1) << r;
        all_letters = (Mask(1) << s.a) - 1;
        double magnitude = 0;
        for (double x : ::lp) {
            if (!std::isfinite(x)) throw std::runtime_error("non-finite R2 score");
            magnitude = std::max(magnitude, std::abs(x));
        }
        // Double sums in both the evaluator and bound use at most N terms, with
        // one final division. This exceeds their combined error bound.
        const double terms = unknown + 1.0;
        rounding = 16 * std::numeric_limits<double>::epsilon() * magnitude * terms * terms;
        model.init(::lp, s.a, max_length, mode == Shadow ? identity : perm);
        if (mode == Shadow) shuffled.init(::lp, s.a, max_length, perm);
        if (mode == Prune && !permutation_path.empty()) ::lp = model.scores;
        if (mode == Shadow || mode == Probe) {
            log.open(s.out + ".rb.tsv");
            if (!log) throw std::runtime_error("cannot open R2 observation log");
            log << std::setprecision(17);
        }
    }

    template<class Solver>
    void advance(Solver& s, std::array<Mask, 32>& positions, Mask emit, int glyph,
                 const std::array<int, 32>& last, int t) const {
        std::array<Mask, 32> other{};
        Mask emitted_next = 0;
        const int n = s.n;
        const Mask others = s.full & ~(Mask(1) << glyph);
        Mask inputs = 0;
        for (Mask g = others; g; g &= g - 1)
            if (last[bit(g)] > t) inputs |= positions[bit(g)];
        for (Mask possible = emit; possible; possible &= possible - 1) {
            int reader = bit(possible), x = ::lookup[reader];
            const Mask* inv = s.d.data() + s.ix(x, 0, true);
            emitted_next |= inv[reader];
            for (Mask p = inputs & ~(Mask(1) << reader); p; p &= p - 1)
                other[bit(p)] |= inv[bit(p)];
        }
        if (last[glyph] > t) positions[glyph] = emitted_next;
        for (Mask g = others; g; g &= g - 1)
            if (last[bit(g)] > t)
                positions[bit(g)] = domain_union(other.data(), positions[bit(g)], s.full);
    }

    template<class Solver>
    bool masks(Solver& s, std::size_t b, std::vector<Mask>& letters, const std::vector<int>& fixed) const {
        const auto& ciphertext = s.fullcipher[b];
        const int length = int(ciphertext.size()), n = s.n;
        letters.resize(length);
        std::array<Mask, 32> positions{};
        for (int g = 0; g < n; ++g) positions[g] = s.d[s.ix(initial[b], g, true)];
        for (int t = 0; t < length; ++t) {
            if (t < prefix[b]) { letters[t] = Mask(1) << fixed[t]; continue; }
            int glyph = ciphertext[t];
            Mask emit = positions[glyph] & reader_mask;
            if (fixed[t] >= 0) emit &= Mask(1) << s.readers[fixed[t]];
            if (!emit) return false;
            Mask names = 0;
            for (Mask left = emit; left; left &= left - 1) names |= Mask(1) << ::lookup[bit(left)];
            letters[t] = names;
            if (t + 1 < length) advance(s, positions, emit, glyph, last_use[b], t);
        }
        return true;
    }

    double score_message(const R2Table& table, const std::vector<int>& clues,
                         const std::vector<Mask>& letters) const {
        int first_free = 0, history = 0;
        double exact = 0;
        for (; first_free < int(letters.size()) && pc(letters[first_free]) == 1; ++first_free) {
            int x = bit(letters[first_free]), order = std::min(first_free + 1, 4);
            if (clues[first_free] < 0) exact += table.scores[table.offset(order) + history * 27 + x];
            history = (history * 27 + x) % table.contexts;
        }
        if (first_free == int(letters.size())) return exact;
        double local = exact;
        bool remaining_scored = true;
        for (int t = first_free; t < int(letters.size()); ++t) {
            if (clues[t] < 0) {
                int order = std::min(t + 1, 4);
                local += table.window(letters.data() + t + 1 - order, order);
            } else {
                remaining_scored = false;
            }
        }
        if (!remaining_scored) return local;
        // Preserve overlapping contexts in the fully relaxed continuation too.
        return std::min(local, exact + table.free_suffix(int(letters.size()) - first_free,
                                                         first_free, history));
    }

    template<class Solver>
    std::array<double, 2> upper(Solver& s, const std::vector<std::vector<int>>& decided,
                                bool real = true, bool permuted = false) {
        ++calls;
        double total[2] = {};
        std::vector<Mask> letters;
        std::vector<int> fixed;
        for (std::size_t b = 0; b < s.knowntext.size(); ++b) {
            const auto& clues = s.knowntext[b];
            fixed = clues;
            const auto& body = decided[b];
            bool complete = true;
            for (std::size_t t = 0; t < clues.size(); ++t) {
                if (t < body.size()) fixed[t] = body[t];
                if (fixed[t] < 0) complete = false;
            }
            // An empty propagated mask cannot harbour a legal completion.
            // Widen it for this experiment so cuts credit language only.
            if (complete || !masks(s, b, letters, fixed)) {
                letters.resize(clues.size());
                for (std::size_t t = 0; t < letters.size(); ++t)
                    letters[t] = fixed[t] < 0 ? all_letters : Mask(1) << fixed[t];
            }
            if (real) total[0] += score_message(model, clues, letters);
            if (permuted) total[1] += score_message(shuffled, clues, letters);
        }
        return {(total[0] + rounding) / std::max(unknown, 1),
                (total[1] + rounding) / std::max(unknown, 1)};
    }

    void output(const std::string& name) {
        if (mode == Off) return;
        if (log.is_open()) log.flush();
        if (toy.is_open()) toy.flush();
        std::ofstream f(name + ".rb.json");
        f << "{\"bound_calls\":" << calls << ",\"pruned\":" << pruned
          << ",\"planted_pruned\":" << planted_pruned << "}\n";
    }
};
