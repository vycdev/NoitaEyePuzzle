#include "../W315/matching.hpp"

#include <algorithm>
#include <cstdio>
#include <ctime>

namespace {
using namespace w315;
using Word = std::uint64_t;
struct Record {
    Word prefix;
    Word hall;
};
struct Counters {
    Word nodes = 0;
    Word records = 0;
    Word rejected = 0;
    Word supports = 0;
    Word canonical_leaves = 0;
};

Mask all_labels(int n) { return bit(n) - 1; }

bool expired(std::clock_t deadline) { return std::clock() >= deadline; }

class Search {
public:
    Search(int period, int n, int omit, const Word* ticks, std::FILE* out, double seconds)
        : p(period), need(omit), all(all_labels(n)), proof(out),
          deadline(std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)) {
        for (int origin = 0; origin < p; ++origin) {
            for (int label = 0; label < n; ++label) {
                for (Word sites = shift(ticks[label], origin, p); sites; sites &= sites - 1) {
                    remove[low(sites)][origin] |= bit(label);
                }
            }
        }
        initial.fill(all);
    }

    int run() { return visit(0, 1, 0, 0, initial, Matching{}); }
    Counters stats;

private:
    int save(int length, Word ones, Mask hall, bool leaf) {
        const Record record{ones | (Word{1} << length), static_cast<Word>(hall)};
        if (std::fwrite(&record, sizeof(record), 1, proof) != 1) {
            return -2;
        }
        ++stats.records;
        stats.rejected += hall != 0;
        stats.supports += hall == 0;
        stats.canonical_leaves += leaf;
        return 0;
    }

    int visit(int length, int repeat, int omitted, Word ones, const Graph& graph,
              const Matching& match) {
        if (omitted > need || omitted + p - length < need) {
            return 0;
        }
        if ((stats.nodes++ & 2047) == 0 && expired(deadline)) {
            return -1;
        }
        if (length == p && p % repeat != 0) {
            return 0;
        }

        // Include all origin rows even on a partial support. Later omissions
        // can only remove edges from them.
        Mask hall = 0;
        Matching known = match;
        if (omitted >= 5 || length == p) {
            hall = capacity_failure(graph, p);
            if (!hall && (need - omitted <= 3 || length == p)) {
                hall = known.repair(graph, p);
            }
        }
        if (hall || length == p) {
            return save(length, ones, hall, length == p);
        }

        const int next = length == 0 ? 0 : (ones >> (length - repeat)) & 1;
        if (next == 0) {
            Graph reduced;
            for (int origin = 0; origin < p; ++origin) {
                reduced[origin] = graph[origin] & ~remove[length][origin];
            }
            const int result = visit(length + 1, repeat, omitted + 1, ones, reduced, known);
            if (result != 0) {
                return result;
            }
        }
        // The root may only start with zero for these nonempty omission menus.
        if (length == 0) {
            return 0;
        }
        const int next_repeat = next == 1 ? repeat : length + 1;
        return visit(length + 1, next_repeat, omitted, ones | site_bit(length), graph, known);
    }

    int p;
    int need;
    Mask all;
    std::FILE* proof;
    std::clock_t deadline;
    Graph initial{};
    std::array<Graph, max_period> remove{};
};

class Replay {
public:
    Replay(int period, int n, int omit, const Word* ticks, std::FILE* in, std::FILE* out,
           double seconds)
        : p(period), need(omit), proof(in), banks(out),
          deadline(std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)) {
        for (int site = 0; site < p; ++site) {
            for (int origin = 0; origin < p; ++origin) {
                Word residue = site_bit((site + p - origin) % p);
                for (int label = n - 1; label >= 0; --label) {
                    allowed[site][origin] = (allowed[site][origin] << 1) | !(ticks[label] & residue);
                }
            }
        }
        initial.fill(all_labels(n));
    }

    int run(bool complete) {
        if (advance() < 0) {
            return -2;
        }
        const int status = visit(0, 0, 0, 0, initial);
        if (status == 1) {
            return complete ? -3 : 1;
        }
        return status != 0 ? status : (pending ? -3 : 0);
    }
    Counters stats;

private:
    int advance() {
        const auto bytes = std::fread(&next, 1, sizeof(next), proof);
        pending = bytes == sizeof(next);
        return (pending || (bytes == 0 && std::feof(proof))) ? 0 : -2;
    }

    bool canonical(Word ones, Word equal) const {
        // After the suffix comparisons, only tied suffixes can beat the
        // original word after wrapping. Compare those rotations in reading order.
        while (equal) {
            const int suffix = low(equal);
            equal &= equal - 1;
            const Word rival = shift(ones, suffix, p);
            const Word diff = ones ^ rival;
            if (diff && (ones & site_bit(low(diff)))) {
                return false;
            }
        }
        return true;
    }

    int visit(int length, int omitted, Word ones, Word equal, const Graph& graph) {
        if (omitted > need || omitted + p - length < need) {
            return 0;
        }
        if ((stats.nodes++ & 2047) == 0 && expired(deadline)) {
            return -1;
        }
        if (length == p && !canonical(ones, equal)) {
            return 0;
        }
        if (pending && next.prefix == (ones | site_bit(length))) {
            const Word hall = next.hall;
            if (hall) {
                if (hall >> p) {
                    return -4;
                }
                Mask union_labels = 0;
                for (Word rows = hall; rows; rows &= rows - 1) {
                    union_labels |= graph[low(rows)];
                }
                if (width(union_labels) >= width(hall)) {
                    return -4;
                }
                ++stats.rejected;
            } else {
                if (length != p) {
                    return -3;
                }
                // A spurious surviving leaf cannot prove a lower bound. Keep
                // its exact domains for the joint test, even if it is deficient.
                Mask union_labels = 0;
                for (int row = 0; row < p; ++row) {
                    union_labels |= graph[row];
                }
                const Word bank[] = {ones, static_cast<Word>(union_labels),
                                     static_cast<Word>(union_labels >> 64)};
                if (std::fwrite(bank, sizeof(bank), 1, banks) != 1) {
                    return -2;
                }
                ++stats.supports;
            }
            ++stats.records;
            stats.canonical_leaves += length == p;
            return advance();
        }

        if (length == p) {
            return pending ? -3 : 1;
        }

        // bit k means that a proper suffix of length k is still tied.
        // Add the new one-character suffix, then filter all ties by the next bit.
        const Word active = length == 0 ? 0 : equal | 1;
        if ((active & ones) == 0) {
            Graph reduced;
            for (int origin = 0; origin < p; ++origin) {
                reduced[origin] = graph[origin] & allowed[length][origin];
            }
            const int status = visit(length + 1, omitted + 1, ones, (active & ~ones) << 1, reduced);
            if (status) {
                return status;
            }
        }
        if (length == 0) {
            return 0;
        }
        return visit(length + 1, omitted, ones | site_bit(length), (active & ones) << 1, graph);
    }

    int p;
    int need;
    std::FILE* proof;
    std::FILE* banks;
    std::clock_t deadline;
    Graph initial{};
    std::array<Graph, max_period> allowed{};
    Record next{};
    bool pending = false;
};

bool valid(int period, int n, int omit, double seconds) {
    return period >= 2 && period <= max_period && n >= period && n <= max_labels
           && omit >= 1 && omit <= period && seconds > 0;
}

void export_stats(Word* out, const Counters& counts) {
    out[0] = counts.nodes;
    out[1] = counts.records;
    out[2] = counts.rejected;
    out[3] = counts.supports;
    out[4] = counts.canonical_leaves;
}
}  // namespace

extern "C" int enumerate_banks(int period, int labels, int omissions, const std::uint64_t* ticks,
                               const char* path, double seconds, std::uint64_t* stats) {
    if (!valid(period, labels, omissions, seconds)) {
        return -2;
    }
    auto* out = std::fopen(path, "wb");
    if (!out) {
        return -2;
    }
    Search search(period, labels, omissions, ticks, out, seconds);
    const int status = search.run();
    export_stats(stats, search.stats);
    return std::fclose(out) ? -2 : status;
}

extern "C" int replay_banks(int period, int labels, int omissions, const std::uint64_t* ticks,
                            const char* path, const char* output, int complete, double seconds,
                            std::uint64_t* stats) {
    if (!valid(period, labels, omissions, seconds)) {
        return -2;
    }
    auto* in = std::fopen(path, "rb");
    if (!in) {
        return -2;
    }
    auto* out = std::fopen(output, "wb");
    if (!out) {
        std::fclose(in);
        return -2;
    }
    Replay replay(period, labels, omissions, ticks, in, out, seconds);
    int status = replay.run(complete != 0);
    if (!complete && status == 1) {
        status = 0;
    }
    export_stats(stats, replay.stats);
    const int closed_in = std::fclose(in);
    const int closed_out = std::fclose(out);
    return closed_in || closed_out ? -2 : status;
}
