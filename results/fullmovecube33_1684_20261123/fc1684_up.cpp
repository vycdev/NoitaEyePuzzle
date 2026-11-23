// Watched-literal unit propagation on many prefixes of identical stock clauses.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <vector>

namespace {
using Clock = std::chrono::steady_clock;
struct Row {
    std::array<uint8_t, 33> move{};
    uint64_t support = 0;
};

int index_of(int literal) {
    return (std::abs(literal) << 1) | int(literal < 0);
}

struct Watch {
    uint32_t offset;
    int blocker;
};

class Propagation {
    std::vector<int8_t> assignment;
    std::vector<std::vector<Watch>> watches;
    std::vector<std::vector<int>> binary;
    std::vector<int> clauses, units, trail;

    int value(int literal) const {
        return literal > 0 ? assignment[literal] : -assignment[-literal];
    }

    bool push(int literal) {
        int val = value(literal);
        if (val)
            return val > 0;
        assignment[std::abs(literal)] = literal > 0 ? 1 : -1;
        trail.push_back(literal);
        return true;
    }

    bool propagate(size_t next) {
        while (next < trail.size()) {
            int dead = -trail[next++];
            int index = index_of(dead);
            for (int other : binary[index])
                if (!push(other))
                    return false;
            auto &list = watches[index];
            size_t written = 0;
            for (size_t read = 0; read < list.size(); ++read) {
                Watch entry = list[read];
                if (value(entry.blocker) > 0) {
                    list[written++] = entry;
                    continue;
                }
                int *clause = clauses.data() + entry.offset;
                if (clause[0] == dead)
                    std::swap(clause[0], clause[1]);
                int other = clause[0];
                if (value(other) > 0) {
                    list[written++] = {entry.offset, other};
                    continue;
                }
                int *replacement = clause + 2;
                while (*replacement && value(*replacement) < 0)
                    ++replacement;
                if (*replacement) {
                    clause[1] = *replacement;
                    *replacement = dead;
                    watches[index_of(clause[1])].push_back({entry.offset, other});
                    continue;
                }
                list[written++] = {entry.offset, other};
                if (!push(other)) {
                    for (++read; read < list.size(); ++read)
                        list[written++] = list[read];
                    list.resize(written);
                    return false;
                }
            }
            list.resize(written);
        }
        return true;
    }

public:
    bool complete = true;
    explicit Propagation(int vars, const char *path)
        : assignment(vars + 1), watches(2 * (vars + 1)), binary(2 * (vars + 1)) {
        std::ifstream stream(path, std::ios::binary | std::ios::ate);
        const auto bytes = stream.tellg();
        if (bytes <= 0 || bytes % 4) {
            complete = false;
            return;
        }
        stream.seekg(0);
        std::vector<int> input(static_cast<size_t>(bytes) / 4);
        stream.read(reinterpret_cast<char *>(input.data()), bytes);
        if (!stream || input.back() != 0) {
            complete = false;
            return;
        }
        clauses.reserve(input.size());
        std::vector<int> buffer;
        for (auto start = input.begin(); start != input.end();) {
            auto end = std::find(start, input.end(), 0);
            buffer.assign(start, end);
            start = end + 1;
            // Stock clauses may repeat literals or contain opposite signs.
            // Remove duplicates without changing first-watcher order.
            bool tautology = false;
            for (size_t i = 0; i < buffer.size(); ++i) {
                for (size_t j = i + 1; j < buffer.size();) {
                    if (buffer[i] == -buffer[j])
                        tautology = true;
                    if (buffer[i] == buffer[j])
                        buffer.erase(buffer.begin() + j);
                    else
                        ++j;
                }
            }
            if (tautology)
                continue;
            if (buffer.empty()) {
                complete = false;
                return;
            }
            if (buffer.size() == 1) {
                units.push_back(buffer[0]);
            } else if (buffer.size() == 2) {
                binary[index_of(buffer[0])].push_back(buffer[1]);
                binary[index_of(buffer[1])].push_back(buffer[0]);
            } else {
                uint32_t offset = static_cast<uint32_t>(clauses.size());
                watches[index_of(buffer[0])].push_back({offset, buffer[1]});
                watches[index_of(buffer[1])].push_back({offset, buffer[0]});
                clauses.insert(clauses.end(), buffer.begin(), buffer.end());
                clauses.push_back(0);
            }
        }
        for (int literal : units)
            if (!push(literal)) {
                complete = false;
                return;
            }
        complete = propagate(0);
    }

    size_t mark() const { return trail.size(); }

    bool assume(int literal) {
        int val = value(literal);
        if (val)
            return val > 0;
        size_t prior = mark();
        return push(literal) && propagate(prior);
    }

    void restore(size_t old) {
        while (trail.size() > old) {
            assignment[std::abs(trail.back())] = 0;
            trail.pop_back();
        }
    }
};

// Build the static row universe once for each letter. The dynamic scan
// traverses common row prefixes only once per parent assignment.
std::vector<Row> rows(const int *arcs, int n, bool support_order) {
    std::vector<Row> out;
    Row identity{};
    for (int i = 0; i < n; ++i)
        identity.move[i] = static_cast<uint8_t>(i);
    for (int count : {0, 2, 3, 4}) {
        std::vector<int> sites(count);
        auto supports = [&](auto &&recurse, int depth, int start) -> void {
            if (depth < count) {
                for (int i = start; i <= n - count + depth; ++i) {
                    sites[depth] = i;
                    recurse(recurse, depth + 1, i + 1);
                }
                return;
            }
            for (int i = 0; i < n; ++i)
                if (arcs[i * n + i] == -1 &&
                    std::find(sites.begin(), sites.end(), i) == sites.end())
                    return;
            auto others = sites;
            do {
                Row row = identity;
                bool valid = true;
                for (int j = 0; j < count; ++j) {
                    if (sites[j] == others[j] || arcs[sites[j] * n + others[j]] == -1) {
                        valid = false;
                        break;
                    }
                    row.move[sites[j]] = static_cast<uint8_t>(others[j]);
                    row.support |= uint64_t(1) << (n - 1 - sites[j]);
                }
                if (valid)
                    out.push_back(row);
            } while (std::next_permutation(others.begin(), others.end()));
        };
        supports(supports, 0, 0);
    }
    std::sort(out.begin(), out.end(), [support_order](const Row &a, const Row &b) {
        return !support_order || a.support == b.support ? a.move < b.move : a.support < b.support;
    });
    return out;
}

using Callback = void (*)(const uint8_t *, int);
using Progress = void (*)(uint64_t, uint64_t, uint64_t);
using Pair = bool (*)(const uint8_t *, const uint8_t *, int, uint64_t);

class Scan {
    const int n;
    const bool support_order;
    const int *arcs;
    const uint64_t two_limit;
    const uint64_t two_skip;
    const Clock::time_point stop_two;
    const Clock::time_point stop;
    Callback one;
    Progress progress;
    Pair pair;
    const uint8_t *parent = nullptr;
    bool callback_stop = false;
    Propagation sat;
    std::vector<Row> first, second;
    size_t root = 0;
    uint64_t one_count = 0, two_count = 0, branches = 0;
    bool timed_out = false, all_two = true;

    void visit(bool outer, size_t begin, size_t end, int site) {
        if (callback_stop || timed_out || (!outer && !all_two))
            return;
        if ((++branches & 4095) == 0) {
            timed_out = Clock::now() >= stop;
            if (!outer && Clock::now() >= stop_two)
                all_two = false;
            progress(one_count, two_count, branches);
            if (timed_out)
                return;
        }
        const auto &universe = outer ? first : second;
        if (support_order && site >= n) {
            while (site < 2 * n && universe[begin].move[site - n] == site - n)
                ++site;
        }
        if (site == (support_order ? 2 * n : n)) {
            if (outer) {
                ++one_count;
                one(universe[begin].move.data(), static_cast<int>(sat.mark() - root));
                if (all_two && one_count > two_skip && !second.empty()) {
                    parent = universe[begin].move.data();
                    visit(false, 0, second.size(), 0);
                }
            } else {
                ++two_count;
                if (pair)
                    callback_stop = pair(parent, universe[begin].move.data(),
                                         static_cast<int>(sat.mark() - root), two_count);
                if (two_count >= two_limit)
                    all_two = false;
            }
            return;
        }
        const bool is_support = support_order && site < n;
        const int dest = site % n;
        auto decision = [&](size_t index) {
            return is_support ? int((universe[index].support >> (n-1-dest)) & 1)
                              : int(universe[index].move[dest]);
        };
        for (size_t cursor = begin; cursor < end;) {
            int choice = decision(cursor);
            size_t next = cursor + 1;
            while (next < end && decision(next) == choice)
                ++next;
            const int *slot = arcs + (outer ? 0 : n * n) + dest * n;
            const int literal = is_support ? (choice ? -slot[dest] : slot[dest]) : slot[choice];
            const size_t prior = sat.mark();
            if (sat.assume(literal))
                visit(outer, cursor, next, site + 1);
            sat.restore(prior);
            if (callback_stop || timed_out || (!outer && !all_two))
                return;
            cursor = next;
        }
    }

public:
    Scan(int cards, bool by_support, const int *moves, uint64_t limit, uint64_t skip, double seconds, double reserve,
         Callback witness, Progress heartbeat, int vars, const char *cnf, Pair report = nullptr)
        : n(cards), support_order(by_support), arcs(moves), two_limit(limit), two_skip(skip),
          stop_two(Clock::now() + std::chrono::duration_cast<Clock::duration>(
              std::chrono::duration<double>(seconds - reserve))),
          stop(Clock::now() + std::chrono::duration_cast<Clock::duration>(
              std::chrono::duration<double>(seconds))),
          one(witness), progress(heartbeat), pair(report), sat(vars, cnf) {}

    void run(uint64_t *out) {
        if (sat.complete) {
            root = sat.mark();
            first = rows(arcs, n, support_order);
            if (two_limit)
                second = rows(arcs + n * n, n, support_order);
            if (!first.empty())
                visit(true, 0, first.size(), 0);
        }
        out[0] = one_count;
        out[1] = two_count;
        out[2] = timed_out;
        out[3] = all_two && !timed_out && !callback_stop;
        out[4] = branches;
        out[5] = first.size();
        out[6] = second.size();
        out[7] = root;
    }
};
} // namespace

extern "C" void fc1684_count(int cards, bool by_support, const int *arcs, uint64_t limit,
                            uint64_t skip, double seconds, double reserve,
                            Callback one, Progress progress,
                            int vars, const char *cnf, uint64_t *output) {
    Scan(cards, by_support, arcs, limit, skip, seconds, reserve, one, progress, vars, cnf).run(output);
}

extern "C" void fc1684_stream(int cards, const int *arcs, double seconds,
                             Callback one, Progress progress, Pair pair,
                             int vars, const char *cnf, uint64_t *output) {
    Scan(cards, true, arcs, UINT64_MAX, 0, seconds, 0, one, progress, vars, cnf, pair).run(output);
}
