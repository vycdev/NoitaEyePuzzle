// One physical traversal carries the body-floor, rank, and mask obligations.
#include <string>
#include <unordered_set>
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
    std::array<Byte, Cards> image, inverse;
    uint32_t taken = 0, displaced = 0;
    Row() { image.fill(255); inverse.fill(255); }

    bool set(int source, int target) {
        if (image[source] != 255) return image[source] == target;
        const auto bit = 1u << target;
        if (taken & bit) return false;
        const auto support = displaced | (source == target ? 0 : (1u << source) | bit);
        if (std::popcount(support) > 4) return false;
        image[source] = target;
        inverse[target] = source;
        taken |= bit;
        displaced = support;
        return true;
    }

    uint32_t destinations(int source, uint32_t all) const {
        const auto bit = 1u << source;
        const int remaining = 4 - std::popcount(displaced | bit);
        uint32_t targets = all;
        if (remaining <= 0) targets = (remaining ? 0 : displaced) | bit;
        return targets & ~taken;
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
    const Byte *rank_ends, *body_ends, *possible;
    const double *rank_ceiling, *body_ceiling;
    Byte *variable, *reference, *leaders, *fringe;
    double *scores, *bounds;
    uint64_t* metrics;
    double deadline, floor;
    int fringe_limit;
    bool has_reference, silence_only, floor_possible, timed = false, impossible = false;
    bool constant_difference = false;
    int scored = 0, last_unknown = -1, trail_size = 0, depth_limit = 0;
    int schedule[Letters]{}, body_of[Letters]{};
    int free_row[Alphabet]{}, start_history[Bodies]{}, reader_site[Alphabet]{};
    int body_count[Bodies]{};
    double rank_root = 0, body_root[Bodies]{};
    double rank_initial = 0, body_initial[Bodies]{};
    double fixed_body_upper = std::numeric_limits<double>::infinity();
    Byte stock_inverse[Alphabet][Cards]{};
    Byte text[Letters]{};
    Track track[Bodies][Cards]{};
    Change trail[Letters]{};
    Row rows[2];
    uint32_t all_cards;
    std::unordered_set<std::string> retained;

    void revert(int mark) {
        while (trail_size > mark) {
            const auto& change = trail[--trail_size];
            *change.slot = change.previous;
        }
    }

    void mark_open(int depth, double rank, int history) {
        double edge = rank;
        if (depth < depth_limit) {
            const int p = schedule[depth];
            edge += context_delta(rank_ends, rank_ceiling, p, body_of[p], history);
        }
        bounds[3] = std::max(bounds[3], edge / std::max(1, scored) + Roundoff);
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

    void save_key(Byte* witness) const {
        for (int r = 0; r < 2; ++r) rows[r].complete(n, witness+r*n);
    }

    void leaf(double body_upper, bool need_rank) {
        ++metrics[3];
        if (body_upper >= floor) {
            floor_possible = true;
            if (silence_only) return;
        }
        if (silence_only) return;
        if (!has_reference) {
            std::copy_n(text, size, reference);
            has_reference = true;
        } else {
            for (int p = 0; p < size; ++p) {
                if (text[p] == reference[p]) continue;
                if (!possible[p]) { metrics[8] = 1; timed = true; return; }
                variable[p] = 1;
            }
        }
        constant_difference = false;
        update_last();
        if (!need_rank) return;
        // Use the chronological accumulation used for the stock incumbents.
        double sum = 0;
        for (int p = 0; p < size; ++p) {
            if (!rank_ends[p]) continue;
            int code = 0;
            for (int q = p-4; q <= p; ++q) code = code*Alphabet+text[q];
            sum += gram[code];
        }
        const double rank = scored ? sum/scored : 0;
        if (rank + Roundoff < scores[1]) return;
        for (int i=0; i<2; ++i) {
            if (scores[i] != Missing && !std::memcmp(text, leaders+i*size, size)) return;
        }
        if (!retained.emplace(reinterpret_cast<char*>(text), size).second) return;
        if (metrics[9] == static_cast<uint64_t>(fringe_limit)) {
            metrics[12] = 1;
            timed = true;
            return;
        }
        auto* record = fringe + metrics[9]++ * (size+2*n);
        std::copy_n(text, size, record);
        save_key(record+size);
        if (rank > scores[0]) {
            scores[1] = scores[0];
            std::copy_n(leaders, size, leaders+size);
            scores[0] = rank;
            std::copy_n(text, size, leaders);
        } else if (rank > scores[1]) {
            scores[1] = rank;
            std::copy_n(text, size, leaders+size);
        }
    }

    // A sum over every non-supplied five-gram gives the original mathematical
    // rank: grams outside the final adaptive mask are identical across texts.
    double context_delta(const Byte* flags, const double* ceilings,
                         int p, int body, int history) const {
        const int span = std::min(4, offsets[body+1]-p);
        double delta = 0;
        int source = History;
        for (int j = 0; j < span; ++j) {
            source /= Alphabet;
            if (flags[p+j]) delta += std::min(ceilings[p+j], maxima[4-j][history]) - ceilings[p+j];
            history %= source;
        }
        return delta;
    }

    bool floor_prune(double upper) {
        if (upper >= floor) return false;
        bounds[0] = std::max(bounds[0], upper);
        ++metrics[10];
        return true;
    }

    // With a fixed emission, an already determined tail of the glyph path
    // fixes the last free arc's destination. A saturated row is identity
    // outside its support even before all such identities have been queried.
    uint32_t restrict_target(int p, int at, uint32_t choices) const {
        if (fixed[p] == 255 || !choices) return choices;
        int destination = reader_site[fixed[p]];
        for (int q = p-1; q > at; --q) {
            const int x = text[q], r = free_row[x];
            if (r < 0) {
                destination = stock_inverse[x][destination];
            } else {
                const auto& row = rows[r];
                int source = row.inverse[destination];
                if (source == 255) {
                    if (std::popcount(row.displaced) != 4 || (row.displaced & (1u << destination)))
                        return choices;
                    source = destination;
                }
                destination = (source+1) % n;
            }
        }
        return choices & (1u << destination);
    }

    void walk(int depth, int history, double rank, double body_score, double body_min,
              bool dirty, bool need_rank, bool need_floor, int at = -1, int position = 0) {
        if (silence_only && floor_possible) return;
        if (expired()) {
            if (need_rank) mark_open(depth, rank, history);
            return;
        }
        const int mark = trail_size;
        while (depth < depth_limit) {
            const int p = schedule[depth], body = body_of[p], glyph = cipher[p];
            if (at < 0) {
                if (need_floor && floor_possible) need_floor = false;
                if (need_floor && body_count[body]) {
                    const double optimistic = (body_score + context_delta(
                        body_ends, body_ceiling, p, body, history)) / body_count[body] + Roundoff;
                    if (floor_prune(std::min(optimistic, body_min))) need_floor = false;
                }
                if (need_rank && scores[1] != Missing &&
                    (rank + context_delta(rank_ends, rank_ceiling, p, body, history)) /
                        std::max(1, scored) + Roundoff < scores[1]) {
                    need_rank = false;
                    ++metrics[4];
                }
            }
            const bool need_mask = !silence_only && (!has_reference || dirty ||
                                   constant_difference || depth <= last_unknown);
            if (!need_rank && !need_floor && !need_mask) {
                ++metrics[5];
                break;
            }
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
                const auto assigned = row.image[source];
                if (assigned != 255) { position = assigned; continue; }
                if (std::popcount(row.displaced) == 4 && !(row.displaced & (1u << source))) {
                    position = source;
                    continue;
                }

                auto choices = restrict_target(p, at, row.destinations(source, all_cards));
                const auto identity = 1u << source;
                const auto taken = row.taken, displaced = row.displaced;
                while (choices && !timed && !(silence_only && floor_possible)) {
                    const int target = choices & identity ? source : std::countr_zero(choices);
                    choices &= ~(1u << target);
                    if (!row.set(source, target)) { metrics[8] = 1; timed = true; break; }
                    ++metrics[1];
                    walk(depth, history, rank, body_score, body_min, dirty, need_rank,
                         need_floor && !floor_possible, at+1, target);
                    row.taken = taken;
                    row.displaced = displaced;
                    row.image[source] = row.inverse[target] = 255;
                }
                if (timed && choices && need_rank) mark_open(depth, rank, history);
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

            if (!silence_only)
                dirty |= has_reference && possible[p] && !variable[p] && symbol != reference[p];
            const int code = history*Alphabet+symbol;
            if (need_rank && rank_ends[p]) rank += gram[code] - rank_ceiling[p];
            if (need_floor && body_ends[p]) body_score += gram[code] - body_ceiling[p];
            history = code % History;
            if (p+1 == offsets[body+1]) {
                if (need_floor && body_count[body]) {
                    body_min = std::min(body_min, body_score/body_count[body] + Roundoff);
                    if (floor_prune(body_min)) need_floor = false;
                }
                if (depth+1 < depth_limit) {
                    const int next = body_of[schedule[depth+1]];
                    history = start_history[next];
                    body_score = body_root[next] + body_initial[next];
                }
            }
            ++depth;
            if ((depth & 63) == 0 && expired()) {
                if (need_rank) mark_open(depth, rank, history);
                break;
            }
        }
        if (depth == depth_limit && !timed) leaf(need_floor ? body_min : Missing, need_rank);
        revert(mark);
    }

    void initialize(const int* order) {
        all_cards = (1u << n) - 1;
        std::fill_n(free_row, Alphabet, -1);
        free_row[pair[0]] = 0;
        free_row[pair[1]] = 1;
        for (int g=0; g<n; ++g) {
            if (reader[g] != 255) reader_site[reader[g]] = g;
            for (int x=0; x<a; ++x) stock_inverse[x][stock[x*n+g]] = g;
        }
        for (int j = 0; j < bodies; ++j) {
            const int b = order[j];
            const int end = offsets[b+1];
            for (int p=offsets[b]; p<end; ++p) {
                scored += rank_ends[p];
                rank_root += rank_ceiling[p];
                body_count[b] += body_ends[p];
                body_root[b] += body_ceiling[p];
            }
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
                if (rank_ends[start]) rank_initial += gram[code] - rank_ceiling[start];
                if (body_ends[start]) body_initial[b] += gram[code] - body_ceiling[start];
                history = code % History;
                for (int g = 0; g < n; ++g) state[g] = stock[x*n+state[g]];
            }
            if (start == end && body_count[b])
                fixed_body_upper = std::min(fixed_body_upper,
                    (body_root[b]+body_initial[b])/body_count[b] + Roundoff);
            start_history[b] = history;
            for (int p = start; p < end; ++p) {
                body_of[p] = b;
                schedule[depth_limit++] = p;
            }
            for (int g = 0; g < n; ++g) track[b][g] = {static_cast<int16_t>(start), state[g]};
        }
        for (int b=0; b<bodies; ++b) if (body_count[b]) bounds[1] = std::min(
            bounds[1], (body_root[b]+body_initial[b])/body_count[b]+Roundoff);
        bounds[2] = (rank_root+rank_initial)/std::max(1, scored)+Roundoff;
        last_unknown = depth_limit-1;
        update_last();
    }

    void start() {
        const int b = body_of[schedule[0]];
        double body_min = fixed_body_upper;
        const bool need_floor = !floor_possible && !floor_prune(body_min);
        if (silence_only && !need_floor) return;
        walk(0, start_history[b], rank_root+rank_initial, body_root[b]+body_initial[b],
             body_min, false, !silence_only, need_floor);
    }

    bool bind(int row, const Byte* values) {
        for (int old = 0; old < n; ++old) {
            if (values[old] != 255 && !rows[row].set((old+n-1)%n, values[old])) return false;
        }
        return true;
    }
};
}

extern "C" int rf1706_top(
        int n, int a, int bodies, const int* offsets, const int* order,
        const Byte* reset, const Byte* reader, const Byte* stock, const Byte* pair,
        const Byte* cipher, const Byte* fixed, const Byte* units, const Byte* seeds, int seed_count,
        const Byte* input, int input_count, const double* gram, const double** maxima,
        const Byte* rank_ends, const double* rank_ceiling, const Byte* body_ends,
        const double* body_ceiling, const Byte* possible, Byte* variable, Byte* reference,
        Byte* leaders, Byte* fringe, int fringe_limit, double* scores, double* bounds,
        int has_reference, int initial_floor_possible, int silence_only, double floor,
        double deadline, uint64_t* metrics) {
    if (n < 1 || n > Cards || a > Alphabet || bodies > Bodies || offsets[bodies] > Letters) return -1;
    Search s{};
    s.n = n; s.a = a; s.bodies = bodies; s.size = offsets[bodies];
    s.offsets = offsets; s.reset = reset; s.reader = reader; s.stock = stock; s.pair = pair;
    s.cipher = cipher; s.fixed = fixed; s.gram = gram; s.maxima = maxima;
    s.rank_ends = rank_ends; s.body_ends = body_ends;
    s.rank_ceiling = rank_ceiling; s.body_ceiling = body_ceiling;
    s.variable = variable; s.possible = possible; s.reference = reference;
    s.leaders = leaders; s.fringe = fringe; s.fringe_limit = fringe_limit;
    s.scores = scores; s.bounds = bounds; s.metrics = metrics;
    s.deadline = deadline; s.has_reference = has_reference;
    s.floor = floor; s.floor_possible = initial_floor_possible; s.silence_only = silence_only;
    s.initialize(order);
    metrics[7] = has_reference;
    metrics[11] = initial_floor_possible;
    if (s.impossible || !s.bind(0, units) || !s.bind(1, units+n)) return 0;
    const Row required[2] = {s.rows[0], s.rows[1]};
    if (input_count >= 0) {
        for (int i = 0; i < input_count && !s.timed && !(s.silence_only && s.floor_possible); ++i) {
            s.rows[0] = required[0];
            s.rows[1] = required[1];
            const auto* choices = input+i*2*n;
            if (!s.bind(0, choices) || !s.bind(1, choices+n)) return -2;
            ++metrics[6];
            s.start();
            if (s.timed && i+1 < input_count) bounds[3] = bounds[2];
        }
    } else if (seed_count >= 0) {
        for (int i = 0; i < seed_count && !s.timed && !(s.silence_only && s.floor_possible); ++i) {
            s.rows[0] = required[0];
            s.rows[1] = required[1];
            if (!s.bind(0, seeds+i*n)) continue;
            ++metrics[6];
            s.start();
            if (s.timed && i+1 < seed_count) bounds[3] = bounds[2];
        }
    } else {
        if (s.bind(0, seeds)) s.start();
    }
    metrics[7] = s.has_reference;
    metrics[11] = s.floor_possible;
    if (metrics[8]) return -3;
    return s.timed || now() >= deadline ? 2 : 0;
}
