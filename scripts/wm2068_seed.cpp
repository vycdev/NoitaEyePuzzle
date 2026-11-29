// Rank sparse space moves using tied reader sites and one-event transport votes.
#include <algorithm>
#include <array>
#include <cstdint>
#include <numeric>
#include <random>
#include <set>
#include <time.h>
#include <vector>

namespace {
constexpr int Cards = 83, Bodies = 9, Cells = 1027, MaxWidth = 16, MinWidth = 8;
constexpr int Beam = 6, RandomPerWidth = 32;
using Row = std::array<int, Cards>;
using Votes = std::array<std::array<int, Cards>, Cards>;

int mod(int p) { return p < 0 ? p + Cards : p >= Cards ? p - Cards : p; }

double seconds(clockid_t clock) {
    timespec stamp{};
    clock_gettime(clock, &stamp);
    return stamp.tv_sec + 1e-9 * stamp.tv_nsec;
}

Row identity() {
    Row row{};
    std::iota(row.begin(), row.end(), 0);
    return row;
}

struct Tie { int left, right; };

struct Trace {
    std::array<int, Cells> site;
    std::array<int, Cells> prior_space;
};

struct Puzzle {
    Row origin;
    int space;
    const int* bounds;
    const int* glyphs;
    const std::vector<Tie>& ties;
    std::array<int, Cells> phase;

    void trace(const Row& move, Trace& path, bool keep_events) const {
        std::array<int, MaxWidth> changed{};
        int width = 0;
        for (int i = 0; i < Cards; ++i)
            if (move[i] != i) changed[width++] = i;
        for (int b = 0; b < Bodies; ++b) {
            Row position = origin;
            Row deck{};
            for (int g = 0; g < Cards; ++g) deck[position[g]] = g;
            int last_space = -1;
            for (int i = bounds[b]; i < bounds[b + 1]; ++i) {
                int clock = phase[i];
                const int p = mod(position[glyphs[i]] - clock);
                path.site[i] = p;
                if (keep_events) path.prior_space[i] = last_space;
                if (p != space) continue;
                last_space = i;
                clock = mod(clock + 1);
                std::array<int, MaxWidth> saved{};
                for (int j = 0; j < width; ++j)
                    saved[j] = deck[mod(move[changed[j]] + clock)];
                for (int j = 0; j < width; ++j) {
                    const int slot = mod(changed[j] + clock);
                    deck[slot] = saved[j];
                    position[saved[j]] = slot;
                }
            }
        }
    }

    int hits(const Row& move) const {
        Trace path;
        trace(move, path, false);
        int count = 0;
        for (const auto [a, b] : ties) count += path.site[a] == path.site[b];
        return count;
    }

    Votes votes(const Row& move) const {
        Trace path;
        trace(move, path, true);
        Votes counts{}, seen{};
        int tie_id = 0;
        for (const auto [a, b] : ties) {
            ++tie_id;
            if (path.site[a] == path.site[b]) continue;
            for (const auto& [source, target] : {Tie{a, b}, Tie{b, a}}) {
                int current = mod(path.site[source] + phase[source]);
                int wanted = mod(path.site[target] + phase[source]);
                for (int i = path.prior_space[source]; i >= 0; i = path.prior_space[i]) {
                    const int clock = mod(phase[i] + 1);
                    const int x = mod(current - clock), y = mod(wanted - clock);
                    const int low = std::min(x, y), high = std::max(x, y);
                    if (seen[low][high] != tie_id) {
                        seen[low][high] = tie_id;
                        ++counts[low][high];
                    }
                    current = mod(move[x] + clock);
                    wanted = mod(move[y] + clock);
                }
            }
        }
        return counts;
    }
};

struct Candidate {
    int hits, votes;
    Row move;
    bool operator<(const Candidate& other) const {
        if (hits != other.hits) return hits > other.hits;
        if (votes != other.votes) return votes > other.votes;
        return move < other.move;
    }
};

class Bucket {
    std::set<Candidate> ranked;
    std::set<Row> present;

public:
    void insert(int hits, int votes, const Row& row) {
        if (ranked.size() == Beam && hits < ranked.rbegin()->hits) return;
        if (present.contains(row)) return;
        ranked.insert({hits, votes, row});
        present.insert(row);
        if (ranked.size() > Beam) {
            auto last = std::prev(ranked.end());
            present.erase(last->move);
            ranked.erase(last);
        }
    }

    std::vector<Candidate> snapshot() const { return {ranked.begin(), ranked.end()}; }
};

int width_after(const Row& row, int width, int a, int b) {
    return width - (row[a] != a) - (row[b] != b) + (row[b] != a) + (row[a] != b);
}
}  // namespace

extern "C" int wm_seed(const int* bounds, const int* glyphs, const int* deck, int space,
                       const int* pairs, int ties, uint64_t seed, double cpu_end,
                       double awake_end, int* result, int64_t* trials) {
    std::vector<Tie> edges;
    for (int i = 0; i < ties; ++i) edges.push_back({pairs[2 * i], pairs[2 * i + 1]});
    Puzzle puzzle{{}, space, bounds, glyphs, edges, {}};
    for (int i = 0; i < Cards; ++i) puzzle.origin[deck[i]] = i;
    for (int b = 0; b < Bodies; ++b)
        for (int i = bounds[b]; i < bounds[b + 1]; ++i)
            puzzle.phase[i] = (i - bounds[b]) % Cards;
    const auto expired = [&] {
        return seconds(CLOCK_PROCESS_CPUTIME_ID) >= cpu_end || seconds(CLOCK_UPTIME_RAW) >= awake_end;
    };
    const int forbidden = mod(space - 1);
    std::array<Bucket, MaxWidth + 1> beams;
    std::mt19937_64 rng(seed);
    int64_t scored = 0;
    const auto test = [&](const Row& move, int width, int votes) {
        if (move[space] != forbidden) {
            beams[width].insert(puzzle.hits(move), votes, move);
            ++scored;
        }
    };
    test(identity(), 0, 0);
    // Random backgrounds keep a good width reachable even if lower widths
    // lose the partial route. These get the same tie ranking as other seeds.
    for (int width = MinWidth; width <= MaxWidth; ++width) {
        for (int j = 0; j < RandomPerWidth; ++j) {
            auto slots = identity();
            std::shuffle(slots.begin(), slots.end(), rng);
            auto sources = slots;
            bool fixed;
            do {
                std::shuffle(sources.begin(), sources.begin() + width, rng);
                fixed = false;
                for (int k = 0; k < width; ++k) fixed |= sources[k] == slots[k];
            } while (fixed);
            auto move = identity();
            for (int k = 0; k < width; ++k) move[slots[k]] = sources[k];
            test(move, width, 0);
        }
    }
    // For a held space schedule a single swap can exchange two paths at a
    // past move event. Count one vote per tie and use it to order equal hits.
    for (int width = 0; width <= MaxWidth && !expired(); ++width) {
        for (bool rewire : {true, false}) {
            for (const auto& parent : beams[width].snapshot()) {
                if (expired()) break;
                const auto votes = puzzle.votes(parent.move);
                auto move = parent.move;
                for (int a = 0; a < Cards - 1; ++a) {
                    for (int b = a + 1; b < Cards; ++b) {
                        int next = width_after(move, width, a, b);
                        if (rewire ? next != width : next <= width || next > MaxWidth) continue;
                        std::swap(move[a], move[b]);
                        test(move, next, votes[a][b]);
                        std::swap(move[a], move[b]);
                    }
                }
            }
        }
    }
    int count = 0;
    for (int width = MinWidth; width <= MaxWidth; ++width)
        for (const auto& candidate : beams[width].snapshot()) {
            *result++ = candidate.hits;
            *result++ = candidate.votes;
            *result++ = width;
            result = std::copy(candidate.move.begin(), candidate.move.end(), result);
            ++count;
        }
    *trials = scored;
    return count;
}
