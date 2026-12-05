#include "../W315/matching.hpp"

#include <algorithm>
#include <cstdio>
#include <ctime>
#include <vector>

namespace {
using namespace w315;
using Word = std::uint64_t;
struct Bank {
    Word support;
    Word low_labels;
    Word high_labels;

    Mask labels() const { return (Mask{high_labels} << 64) | low_labels; }
};
struct Group {
    Mask labels;
    std::size_t begin;
    std::size_t end;
};
struct Node {
    Mask labels;
    std::size_t from;
    std::size_t to;
    std::size_t banks;
    int first = -1;
    int second = -1;
};

int index_of(Word word) { return __builtin_ctzll(word); }

class Domains {
public:
    Domains(int period, int n, const Word* ticks, bool audit)
        : p(period), all(bit(n) - 1) {
        for (int origin = 0; origin < p; ++origin) {
            for (int label = 0; label < n; ++label) {
                if (audit) {
                    for (int site = 0; site < p; ++site) {
                        if (ticks[label] & site_bit((site + p - origin) % p)) {
                            removed[site][origin] |= bit(label);
                        }
                    }
                } else {
                    for (Word sites = shift(ticks[label], origin, p); sites; sites &= sites - 1) {
                        removed[index_of(sites)][origin] |= bit(label);
                    }
                }
            }
        }
    }

    Mask build(Word support, Mask* dst) const {
        std::fill_n(dst, p, all);
        for (Word omit = ((Word{1} << p) - 1) ^ support; omit; omit &= omit - 1) {
            const Graph& reduce = removed[index_of(omit)];
            for (int origin = 0; origin < p; ++origin) {
                dst[origin] &= ~reduce[origin];
            }
        }
        Mask pool = 0;
        for (int origin = 0; origin < p; ++origin) {
            pool |= dst[origin];
        }
        return pool;
    }

private:
    int p;
    Mask all;
    std::array<Graph, max_period> removed{};
};

class BankIndex {
public:
    bool load(const char* path, int period, int cap, const Domains& domains, bool audit,
              std::clock_t deadline) {
        auto* file = std::fopen(path, "rb");
        if (!file) {
            return false;
        }
        Bank bank{};
        Graph rows{};
        std::size_t got = 0;
        while ((got = std::fread(&bank, 1, sizeof(bank), file)) == sizeof(bank)) {
            if ((bank.support >> period) || width(bank.support) != cap) {
                break;
            }
            if (audit && domains.build(bank.support, rows.data()) != bank.labels()) {
                break;
            }
            if ((banks.size() & 16383) == 0 && std::clock() >= deadline) {
                timed_out = true;
                break;
            }
            banks.push_back(bank);
        }
        const bool ok = got == 0 && std::feof(file);
        std::fclose(file);
        if (!ok) {
            return false;
        }
        std::sort(banks.begin(), banks.end(), [](const Bank& a, const Bank& b) {
            if (a.high_labels != b.high_labels) {
                return a.high_labels < b.high_labels;
            }
            if (a.low_labels != b.low_labels) {
                return a.low_labels < b.low_labels;
            }
            return a.support < b.support;
        });
        for (std::size_t start = 0; start < banks.size();) {
            const auto pool = banks[start].labels();
            std::size_t end = start + 1;
            while (end < banks.size() && banks[end].labels() == pool) {
                if (banks[end].support == banks[end - 1].support) {
                    return false;
                }
                ++end;
            }
            groups.push_back({pool, start, end});
            start = end;
        }
        if (!groups.empty()) {
            make_tree(0, groups.size());
        }
        timed_out = std::clock() >= deadline;
        return !timed_out;
    }

    std::vector<Bank> banks;
    std::vector<Group> groups;
    std::vector<Node> nodes;
    bool timed_out = false;

private:
    int make_tree(std::size_t from, std::size_t to) {
        const int node = static_cast<int>(nodes.size());
        nodes.push_back({0, from, to, groups[to - 1].end - groups[from].begin});
        if (to == from + 1) {
            nodes[node].labels = groups[from].labels;
            return node;
        }
        // Split on the highest differing label bit in numeric mask order.
        Mask differing = groups[from].labels ^ groups[to - 1].labels;
        const auto high = static_cast<Word>(differing >> 64);
        const int digit = high ? 127 - __builtin_clzll(high)
                               : 63 - __builtin_clzll(static_cast<Word>(differing));
        auto boundary = std::partition_point(groups.begin() + from, groups.begin() + to,
                                             [digit](const Group& group) {
                                                 return (group.labels & bit(digit)) == 0;
                                             });
        const auto middle = static_cast<std::size_t>(boundary - groups.begin());
        const int first = make_tree(from, middle);
        const int second = make_tree(middle, to);
        nodes[node].first = first;
        nodes[node].second = second;
        nodes[node].labels = nodes[first].labels | nodes[second].labels;
        return node;
    }
};

// Independent breadth-first augmenting paths. On failure each visited row
// has neighbors owned entirely by previously matched rows in the same set.
Mask breadth_match(const Graph& graph, int count, int labels, int* result) {
    std::array<int, max_labels> owner;
    std::array<int, max_labels> parent;
    std::array<int, max_rows> queue;
    owner.fill(-1);
    std::fill_n(result, count, -1);
    for (int start = count - 1; start >= 0; --start) {
        int end = 1;
        queue[0] = start;
        Mask rows = bit(start);
        Mask seen = 0;
        int free = -1;
        for (int next = 0; next < end && free < 0; ++next) {
            const int row = queue[next];
            while (const Mask choices = graph[row] & ~seen) {
                const int label = low(choices);
                seen |= bit(label);
                parent[label] = row;
                const int previous = owner[label];
                if (previous < 0) {
                    free = label;
                    break;
                }
                if (!(rows & bit(previous))) {
                    rows |= bit(previous);
                    queue[end++] = previous;
                }
            }
        }
        if (free < 0) {
            return rows;
        }
        while (free >= 0) {
            const int row = parent[free];
            const int displaced = result[row];
            result[row] = free;
            owner[free] = row;
            free = displaced;
        }
    }
    for (int row = 0; row < count; ++row) {
        if (result[row] < 0 || result[row] >= labels) {
            return bit(row);
        }
    }
    return 0;
}

bool hall_proof(const Graph& graph, Mask deficit) {
    Mask pool = 0;
    for (Mask members = deficit; members; members &= members - 1) {
        pool |= graph[low(members)];
    }
    return width(pool) < width(deficit);
}

class Join {
public:
    Join(int p, int q, int labels, const Word* ticks_p, const Word* ticks_q,
         bool audit, double seconds, int* solution)
        : p(p), q(q), labels(labels), audit(audit),
          deadline(std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)),
          left_domains(p, labels, ticks_p, audit), right_domains(q, labels, ticks_q, audit),
          assignment(solution) {}

    int run(int cap_p, int cap_q, const char* left, const char* right) {
        if (!a.load(left, p, cap_p, left_domains, audit, deadline)
            || !b.load(right, q, cap_q, right_domains, audit, deadline)) {
            return a.timed_out || b.timed_out ? -1 : -2;
        }
        stats[0] = a.banks.size();
        stats[1] = b.banks.size();
        stats[2] = a.groups.size();
        stats[3] = b.groups.size();
        if (a.groups.empty() || b.groups.empty()) {
            return 0;
        }
        const int result = visit(a.nodes.front(), b.nodes.front());
        if (result == 0 &&
            (stats[5] + stats[7] != stats[0] * stats[1]
             || stats[4] + stats[6] != stats[2] * stats[3])) {
            return -3;
        }
        return result;
    }

    std::array<Word, 11> stats{};

private:
    int visit(const Node& left, const Node& right) {
        if ((stats[8]++ & 2047) == 0 && std::clock() >= deadline) {
            return -1;
        }
        const Mask pool = left.labels | right.labels;
        if (width(pool) < p + q) {
            stats[4] += (left.to - left.from) * (right.to - right.from);
            stats[5] += left.banks * right.banks;
            return 0;
        }
        if (left.first == -1 && right.first == -1) {
            ++stats[6];
            return both(a.groups[left.from], b.groups[right.from]);
        }
        if (right.first == -1 || (left.first != -1 && left.to - left.from >= right.to - right.from)) {
            const int result = visit(a.nodes[left.first], right);
            return result == 0 ? visit(a.nodes[left.second], right) : result;
        }
        const int result = visit(left, b.nodes[right.first]);
        return result == 0 ? visit(left, b.nodes[right.second]) : result;
    }

    int both(const Group& left, const Group& right) {
        Graph graph{};
        for (std::size_t i = left.begin; i < left.end; ++i) {
            if (left_domains.build(a.banks[i].support, graph.data()) != left.labels) {
                return -3;
            }
            for (std::size_t j = right.begin; j < right.end; ++j) {
                if ((stats[7]++ & 2047) == 0 && std::clock() >= deadline) {
                    --stats[7];
                    return -1;
                }
                if (right_domains.build(b.banks[j].support, graph.data() + p) != right.labels) {
                    return -3;
                }
                Mask hall;
                if (audit) {
                    hall = breadth_match(graph, p + q, labels, assignment);
                } else {
                    Matching match;
                    hall = capacity_failure(graph, p + q);
                    if (!hall) {
                        hall = match.repair(graph, p + q);
                    }
                    if (!hall) {
                        std::copy_n(match.slot.begin(), p + q, assignment);
                    }
                }
                if (!hall) {
                    stats[9] = a.banks[i].support;
                    stats[10] = b.banks[j].support;
                    return 1;
                }
                if (!hall_proof(graph, hall)) {
                    return -4;
                }
            }
        }
        return 0;
    }

    int p;
    int q;
    int labels;
    bool audit;
    std::clock_t deadline;
    Domains left_domains;
    Domains right_domains;
    BankIndex a;
    BankIndex b;
    int* assignment;
};
}  // namespace

extern "C" int join_banks(int p, int q, int labels, int cap_p, int cap_q,
                          const std::uint64_t* ticks_p, const std::uint64_t* ticks_q,
                          const char* path_p, const char* path_q, int audit, double seconds,
                          std::uint64_t* stats, int* assignment) {
    if (p < 2 || q < 2 || p > w315::max_period || q > w315::max_period
        || p + q > labels || labels > w315::max_labels || seconds <= 0) {
        return -2;
    }
    Join join(p, q, labels, ticks_p, ticks_q, audit != 0, seconds, assignment);
    const int result = join.run(cap_p, cap_q, path_p, path_q);
    std::copy(join.stats.begin(), join.stats.end(), stats);
    return result;
}
