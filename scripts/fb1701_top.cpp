// Per-body score bounds for the two free rows of the practice puzzle.
// The legal-key traversal is inherited from tk1693_top.cpp.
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
    uint64_t* metrics;
    double deadline, floor;
    const double* ceilings;
    double* floor_evidence;
    bool floor_possible = false;
    int body_count[Bodies]{};
    double body_initial[Bodies]{}, suffix_ceiling[Letters+1]{};
    bool timed = false, impossible = false;
    int trail_size = 0, depth_limit = 0;
    int schedule[Letters]{};
    int body_of[Letters]{};
    int free_row[Alphabet]{};
    int start_history[Bodies]{};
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

    bool floor_prune(int body, double total) {
        if (!body_count[body]) return false;
        const double bound = total / body_count[body] + Roundoff;
        if (bound >= floor) return false;
        floor_evidence[0] = std::max(floor_evidence[0], bound);
        ++metrics[4];
        return true;
    }

    bool optimistic(int depth, int history, double sum) {
        const int p = schedule[depth], body = body_of[p];
        if (!body_count[body]) return false;
        double bound = sum + suffix_ceiling[depth];
        if (floor_prune(body, bound)) return true;
        const int span = std::min(4, offsets[body+1]-p);
        int code = history;
        int source = History;
        for (int j = 0; j < span; ++j) {
            source /= Alphabet;
            if (ends[p+j]) bound += std::min(ceilings[p+j], maxima[4-j][code]) - ceilings[p+j];
            code %= source;
        }
        return floor_prune(body, bound);
    }

    void walk(int depth, int history, double sum,
              int at = -1, int position = 0) {
        if (floor_possible || expired()) return;
        const int mark = trail_size;
        while (depth < depth_limit) {
            if (at < 0 && optimistic(depth, history, sum)) break;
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
                for (int delta = 0; delta < n && !timed && !floor_possible; ++delta) {
                    const int target = delta ? (delta <= source ? delta-1 : delta) : source;
                    if (row.set(source, target)) {
                        ++metrics[1];
                        walk(depth, history, sum, at+1, target);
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

            const int code = history*Alphabet+symbol;
            if (ends[p]) sum += gram[code];
            history = code % History;
            if (p+1 == offsets[body+1]) {
                if (floor_prune(body, sum)) { revert(mark); return; }
                if (depth+1 < depth_limit) {
                    const int next = body_of[schedule[depth+1]];
                    history = start_history[next];
                    sum = body_initial[next];
                }
            }
            ++depth;
            if ((depth & 63) == 0 && expired()) break;
        }
        if (depth == depth_limit && !timed) {
            ++metrics[3];
            floor_possible = true;
        }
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
                const int code = history*Alphabet+x;
                if (ends[start]) body_initial[b] += gram[code];
                history = code % History;
                for (int g = 0; g < n; ++g) state[g] = stock[x*n+state[g]];
            }
            start_history[b] = history;
            for (int p = offsets[b]; p < end; ++p) body_count[b] += ends[p];
            if (start == end && floor_prune(b, body_initial[b])) { impossible = true; return; }
            for (int p = start; p < end; ++p) {
                body_of[p] = b;
                schedule[depth_limit++] = p;
            }
            for (int g = 0; g < n; ++g) track[b][g] = {static_cast<int16_t>(start), state[g]};
        }
        for (int depth = depth_limit-1; depth >= 0; --depth) {
            const int p = schedule[depth];
            suffix_ceiling[depth] = ends[p] ? ceilings[p] : 0;
            if (depth+1 < depth_limit && body_of[p] == body_of[schedule[depth+1]])
                suffix_ceiling[depth] += suffix_ceiling[depth+1];
        }
    }

    void start() {
        const int body = depth_limit ? body_of[schedule[0]] : 0;
        walk(0, start_history[body], body_initial[body]);
    }

    bool bind(int row, const Byte* values) {
        for (int old = 0; old < n; ++old) {
            if (values[old] != 255 && !rows[row].set((old+n-1)%n, values[old])) return false;
        }
        return true;
    }
};
}

extern "C" int fb1701_floor(
        int n, int a, int bodies, const int* offsets, const int* order,
        const Byte* reset, const Byte* reader, const Byte* stock, const Byte* pair,
        const Byte* cipher, const Byte* fixed, const Byte* units, const Byte* seeds, int seed_count,
        const Byte* input, int input_count, const double* gram, const double** maxima,
        const Byte* ends, const double* ceilings, double floor, double* evidence,
        double deadline, uint64_t* metrics) {
    if (n < 1 || n > Cards || a > Alphabet || bodies > Bodies || offsets[bodies] > Letters) return -1;
    Search s{};
    s.n = n; s.a = a; s.bodies = bodies; s.size = offsets[bodies];
    s.offsets = offsets; s.reset = reset; s.reader = reader; s.stock = stock; s.pair = pair;
    s.cipher = cipher; s.fixed = fixed; s.gram = gram; s.maxima = maxima;
    s.ends = ends; s.ceilings = ceilings; s.floor = floor; s.floor_evidence = evidence;
    s.metrics = metrics; s.deadline = deadline;
    s.initialize(order);
    if (s.impossible || !s.bind(0, units) || !s.bind(1, units+n)) return 0;
    const Row required[2] = {s.rows[0], s.rows[1]};
    if (input_count >= 0) {
        for (int i = 0; i < input_count && !s.timed && !s.floor_possible; ++i) {
            s.rows[0] = required[0];
            s.rows[1] = required[1];
            const auto* choices = input+i*2*n;
            if (!s.bind(0, choices) || !s.bind(1, choices+n)) return -2;
            ++metrics[6];
            s.start();
        }
    } else if (seed_count >= 0) {
        for (int i = 0; i < seed_count && !s.timed && !s.floor_possible; ++i) {
            s.rows[0] = required[0];
            s.rows[1] = required[1];
            if (!s.bind(0, seeds+i*n)) continue;
            ++metrics[6];
            s.start();
        }
    } else {
        if (s.bind(0, seeds)) s.start();
    }
    if (s.floor_possible) return 3;
    return s.timed || now() >= deadline ? 2 : 0;
}
