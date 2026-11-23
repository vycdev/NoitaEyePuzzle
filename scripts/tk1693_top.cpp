// Exact score bounds for the two free rows of the practice puzzle.
#include <algorithm>
#include <array>
#include <bit>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <limits>
#include <time.h>

namespace {
using Byte = uint8_t;
constexpr int Cards = 29, Letters = 1027, Bodies = 9, Alphabet = 27;
constexpr int History = 27 * 27 * 27 * 27;
constexpr double Missing = -std::numeric_limits<double>::infinity();
constexpr double Roundoff = 1e-8;

double now() {
    timespec stamp{};
    clock_gettime(CLOCK_UPTIME_RAW, &stamp);
    return stamp.tv_sec + stamp.tv_nsec * 1e-9;
}

struct Row {
    std::array<Byte, Cards> image;
    uint32_t taken = 0, displaced = 0;
    Row() { image.fill(255); }

    bool set(int source, int target) {
        if (image[source] != 255) return image[source] == target;
        const auto bit = 1u << target;
        if (taken & bit) return false;
        const auto support = displaced | (source == target ? 0 : (1u << source) | bit);
        if (std::popcount(support) > 4) return false;
        image[source] = target;
        taken |= bit;
        displaced = support;
        return true;
    }

    void complete(int n, Byte* push) const {
        uint32_t unused_dest = displaced & ~taken;
        // Close the directed paths inside the mandatory support. Each unmatched
        // destination and each unmatched source lies in a disjoint set.
        for (int i = 0; i < n; ++i) {
            int target = image[i];
            if (target == 255) {
                target = i;
                if (displaced & (1u << i)) {
                    target = std::countr_zero(unused_dest);
                    unused_dest &= unused_dest - 1;
                }
            }
            push[(i+1)%n] = target;
        }
    }
};

struct Track {
    int16_t after;
    Byte position;
};
struct Change {
    Track* slot;
    Track previous;
};

struct Search {
    int n, a, bodies, size;
    const int* offsets;
    const Byte *reset, *reader, *stock, *pair, *cipher, *fixed;
    const double* gram;
    const double** maxima;
    const Byte* ends;
    Byte* variable;
    const Byte* possible;
    Byte* reference;
    Byte* leaders;
    Byte* keys;
    double* scores;
    uint64_t* metrics;
    double deadline;
    bool mask, has_reference, timed = false, impossible = false, constant_difference = false;
    int scored = 0, last_unknown = -1, trail_size = 0, depth_limit = 0;
    int suffix_count[Letters+1]{}, schedule[Letters]{};
    int body_of[Letters]{};
    int free_row[Alphabet]{};
    int start_history[Bodies]{};
    double best_term = 0, static_sum = 0;
    Byte text[Letters]{};
    Track track[Bodies][Cards]{};
    Change trail[Letters]{};
    Row rows[2];

    void revert(int mark) {
        while (trail_size > mark) {
            const auto& change = trail[--trail_size];
            *change.slot = change.previous;
        }
    }

    bool expired() {
        if ((++metrics[0] & 4095) == 0 && now() >= deadline) timed = true;
        return timed;
    }

    void update_last() {
        while (last_unknown >= 0) {
            const auto p = schedule[last_unknown];
            if (possible[p] && !variable[p]) break;
            --last_unknown;
        }
    }

    void save_key(int index) {
        for (int r = 0; r < 2; ++r) rows[r].complete(n, keys+index*2*n+r*n);
    }

    double exact_score() const {
        double total = 0;
        for (int p = 0; p < size; ++p) {
            if (!ends[p]) continue;
            int code = 0;
            for (int q = p-4; q <= p; ++q) code = code*Alphabet+text[q];
            total += gram[code];
        }
        return scored ? total / scored : 0;
    }

    void leaf() {
        ++metrics[3];
        if (mask) {
            if (!has_reference) {
                std::copy_n(text, size, reference);
                has_reference = true;
                save_key(0);
            } else {
                for (int p = 0; p < size; ++p) {
                    if (text[p] != reference[p]) {
                        if (!possible[p]) { metrics[8] = 1; timed = true; return; }
                        variable[p] = 1;
                    }
                }
            }
            constant_difference = false;
            update_last();
            return;
        }
        const double value = exact_score();
        if (value < scores[1]) return;
        for (int index = 0; index < 2; ++index) {
            if (scores[index] != Missing && !std::memcmp(text, leaders+index*size, size))
                return;
        }
        if (value > scores[0]) {
            scores[1] = scores[0];
            std::copy_n(leaders, size, leaders+size);
            std::copy_n(keys, 2*n, keys+2*n);
            scores[0] = value;
            std::copy_n(text, size, leaders);
            save_key(0);
        } else if (value > scores[1]) {
            scores[1] = value;
            std::copy_n(text, size, leaders+size);
            save_key(1);
        }
    }

    bool prune(int depth, double sum, int history, bool dirty) {
        if (mask) {
            if (has_reference && !dirty && !constant_difference && depth > last_unknown) {
                ++metrics[5];
                return true;
            }
            return false;
        }
        if (scores[1] == Missing || !scored) return false;
        double bound = sum + suffix_count[depth] * best_term;
        if (bound / scored + Roundoff < scores[1]) {
            ++metrics[4];
            return true;
        }
        if (depth < depth_limit) {
            int p = schedule[depth], body = body_of[p];
            int span = std::min(4, offsets[body+1]-p);
            int code = history;
            int source = History;
            for (int j = 0; j < span; ++j) {
                source /= Alphabet;
                if (ends[p+j]) bound += maxima[4-j][code] - best_term;
                code %= source;
            }
        }
        if (bound / scored + Roundoff < scores[1]) {
            ++metrics[4];
            return true;
        }
        return false;
    }

    void walk(int depth, int history, double sum, bool dirty,
              int at = -1, int position = 0) {
        if (expired()) return;
        const int mark = trail_size;
        while (depth < depth_limit) {
            if (prune(depth, sum, history, dirty)) break;
            const int p = schedule[depth], body = body_of[p], glyph = cipher[p];
            auto& entry = track[body][glyph];
            if (at < 0) { at = entry.after; position = entry.position; }
            for (; at < p; ++at) {
                const auto x = text[at];
                const int r = free_row[x];
                if (r < 0) {
                    position = stock[x*n+position];
                    continue;
                }
                const int source = position ? position-1 : n-1;
                auto& row = rows[r];
                const auto bound = row.image[source];
                if (bound != 255) { position = bound; continue; }

                const Row before = row;
                for (int delta = 0; delta < n && !timed; ++delta) {
                    const int target = delta ? (delta <= source ? delta-1 : delta) : source;
                    if (row.set(source, target)) {
                        ++metrics[1];
                        walk(depth, history, sum, dirty, at+1, target);
                        row = before;
                    }
                }
                revert(mark);
                return;
            }
            at = -1;
            const auto symbol = reader[position];
            if (symbol == 255 || (fixed[p] != 255 && symbol != fixed[p])) {
                ++metrics[2];
                break;
            }
            text[p] = symbol;
            trail[trail_size++] = {&entry, entry};
            entry = {static_cast<int16_t>(p), static_cast<Byte>(position)};

            if (mask) {
                dirty |= has_reference && possible[p] && !variable[p] && symbol != reference[p];
            } else {
                const int code = history*Alphabet+symbol;
                if (ends[p]) sum += gram[code];
                history = code % History;
            }
            ++depth;
            if (p+1 == offsets[body+1] && depth < depth_limit)
                history = start_history[body_of[schedule[depth]]];
            if ((depth & 63) == 0 && expired()) break;
        }
        if (depth == depth_limit && !timed) leaf();
        revert(mark);
    }

    void initialize(const int* order) {
        std::fill_n(free_row, Alphabet, -1);
        free_row[pair[0]] = 0;
        free_row[pair[1]] = 1;
        for (int j = 0; j < bodies; ++j) {
            const int b = order[j];
            const int end = offsets[b+1];
            int start = offsets[b], history = 0;
            Byte state[Cards];
            std::copy_n(reset, n, state);
            // A completely known prefix preceding either free move is common
            // to every partial assignment. Verify and apply it once.
            for (; start < end && fixed[start] != 255; ++start) {
                const auto x = fixed[start];
                if (reader[state[cipher[start]]] != x) { impossible = true; return; }
                if (free_row[x] >= 0) break;
                text[start] = x;
                constant_difference |= has_reference && possible[start] && !variable[start] && x != reference[start];
                const int code = history*Alphabet+x;
                if (!mask && ends[start]) { static_sum += gram[code]; ++scored; }
                history = code % History;
                for (int g = 0; g < n; ++g) state[g] = stock[x*n+state[g]];
            }
            start_history[b] = history;
            for (int p = start; p < end; ++p) {
                body_of[p] = b;
                schedule[depth_limit++] = p;
            }
            for (int g = 0; g < n; ++g) track[b][g] = {static_cast<int16_t>(start), state[g]};
        }
        last_unknown = depth_limit-1;
        if (mask) update_last();
        else {
            best_term = maxima[0][0];
            for (int p = depth_limit-1; p >= 0; --p)
                suffix_count[p] = suffix_count[p+1] + ends[schedule[p]];
            scored += suffix_count[0];
        }
    }

    void start() {
        walk(0, depth_limit ? start_history[body_of[schedule[0]]] : 0, static_sum, false);
    }

    bool bind(int row, const Byte* values) {
        for (int old = 0; old < n; ++old) {
            if (values[old] != 255 && !rows[row].set((old+n-1)%n, values[old])) return false;
        }
        return true;
    }
};
}

extern "C" int tk1693_top(
        int n, int a, int bodies, const int* offsets, const int* order,
        const Byte* reset, const Byte* reader, const Byte* stock, const Byte* pair,
        const Byte* cipher, const Byte* fixed, const Byte* units, const Byte* seeds, int seed_count,
        const Byte* input, int input_count, const double* gram, const double** maxima,
        const Byte* ends, const Byte* possible, Byte* variable, Byte* reference,
        Byte* leaders, Byte* keys, double* scores, int mask, int has_reference,
        double deadline, uint64_t* metrics) {
    if (n < 1 || n > Cards || a > Alphabet || bodies > Bodies || offsets[bodies] > Letters) return -1;
    Search s{};
    s.n = n; s.a = a; s.bodies = bodies; s.size = offsets[bodies];
    s.offsets = offsets; s.reset = reset; s.reader = reader; s.stock = stock; s.pair = pair;
    s.cipher = cipher; s.fixed = fixed; s.gram = gram; s.maxima = maxima;
    s.ends = ends; s.variable = variable; s.possible = possible; s.reference = reference;
    s.leaders = leaders; s.keys = keys; s.scores = scores; s.metrics = metrics;
    s.deadline = deadline; s.mask = mask; s.has_reference = has_reference;
    s.initialize(order);
    if (s.impossible || !s.bind(0, units) || !s.bind(1, units+n)) return 0;
    const Row required[2] = {s.rows[0], s.rows[1]};
    if (input_count >= 0) {
        for (int i = 0; i < input_count && !s.timed; ++i) {
            s.rows[0] = required[0];
            s.rows[1] = required[1];
            const auto* choices = input+i*2*n;
            if (!s.bind(0, choices) || !s.bind(1, choices+n)) return -2;
            ++metrics[6];
            s.start();
        }
    } else if (seed_count >= 0) {
        for (int i = 0; i < seed_count && !s.timed; ++i) {
            s.rows[0] = required[0];
            s.rows[1] = required[1];
            if (!s.bind(0, seeds+i*n)) continue;
            ++metrics[6];
            s.start();
        }
    } else {
        if (s.bind(0, seeds)) s.start();
    }
    metrics[7] = s.has_reference;
    if (metrics[8]) return -3;
    return s.timed || now() >= deadline ? 2 : 0;
}
