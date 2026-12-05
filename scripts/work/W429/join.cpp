#include "../W315/matching.hpp"

#include <algorithm>
#include <array>
#include <cstdio>
#include <ctime>
#include <stdexcept>
#include <unordered_map>
#include <utility>
#include <vector>

namespace {
using namespace w315;
using Word = std::uint64_t;
constexpr int max_origins = 82;
using OriginRows = std::array<Mask, max_origins>;

struct Bank {
    Word support;
    Word low_labels;
    Word high_labels;
    Mask labels() const { return Mask{low_labels} | (Mask{high_labels} << 64); }
};

struct Group {
    Mask labels;
    std::size_t begin;
    std::size_t end;
};

struct Node {
    Mask labels;
    std::size_t begin;
    std::size_t end;
    Word size;
    int first = -1;
    int second = -1;
};

struct Domains {
    int period;
    int labels;
    std::array<Graph, max_period> allowed{};
    std::array<std::array<Word, max_labels>, max_period> required{};

    Domains(int p, int n, const Word* ticks) : period(p), labels(n) {
        for (int origin = 0; origin < p; ++origin) {
            for (int label = 0; label < n; ++label) {
                for (Word sites = ticks[label]; sites; sites &= sites - 1) {
                    const int site = (__builtin_ctzll(sites) + origin) % p;
                    allowed[site][origin] |= bit(label);
                }
                required[origin][label] = shift(ticks[label], origin, p);
            }
        }
    }

    Graph build(Word support, bool audit) const {
        Graph graph{};
        if (audit) {
            for (int i = 0; i < period; ++i) {
                for (int label = labels - 1; label >= 0; --label) {
                    graph[i] = (graph[i] << 1) | ((required[i][label] & ~support) == 0);
                }
            }
        } else {
            std::fill_n(graph.begin(), period, bit(labels) - 1);
            for (Word omitted = (site_bit(period) - 1) ^ support; omitted; omitted &= omitted - 1) {
                const auto& rejected = allowed[__builtin_ctzll(omitted)];
                for (int i = 0; i < period; ++i) {
                    graph[i] &= ~rejected[i];
                }
            }
        }
        return graph;
    }
};

class Index {
public:
    Index(const char* path, int period, int cap, int labels) {
        auto* file = std::fopen(path, "rb");
        if (!file) throw std::runtime_error("Missing bank file");
        Bank bank{};
        std::size_t bytes;
        while ((bytes = std::fread(&bank, 1, sizeof(bank), file)) == sizeof(bank)) {
            if (bank.support >> period || width(bank.support) != cap || bank.labels() >> labels) {
                break;
            }
            banks.push_back(bank);
            for (Mask digits = bank.labels(); digits; digits &= digits - 1) {
                ++present[low(digits)];
            }
        }
        const bool ok = bytes == 0 && std::feof(file);
        std::fclose(file);
        if (!ok) throw std::runtime_error("Invalid bank file");
    }

    void index(const std::vector<int>& order) {
        // Radix keys put the most informative shared absences nearest the root.
        Mask buckets[11][256]{};
        for (int i = 0; i < static_cast<int>(order.size()); ++i) {
            const int label = order[i];
            for (int digits = 0; digits < 256; ++digits) {
                if (digits & (1 << (label % 8))) {
                    buckets[label / 8][digits] |= bit(i);
                }
            }
        }
        struct Ranked { Mask key; Bank bank; };
        std::vector<Ranked> ranked;
        ranked.reserve(banks.size());
        for (const Bank& bank : banks) {
            Mask key = 0;
            Mask labels = bank.labels();
            for (const auto& bucket : buckets) {
                key |= bucket[static_cast<unsigned char>(labels)];
                labels >>= 8;
            }
            ranked.push_back({key, bank});
        }
        std::sort(ranked.begin(), ranked.end(), [](const Ranked& a, const Ranked& b) {
            return a.key != b.key ? a.key < b.key : a.bank.support < b.bank.support;
        });
        std::vector<Mask> keys;
        for (std::size_t i = 0; i < ranked.size(); ++i) {
            const auto& [key, bank] = ranked[i];
            banks[i] = bank;
            if (i == 0 || key != ranked[i - 1].key) {
                if (!groups.empty()) groups.back().end = i;
                groups.push_back({bank.labels(), i, banks.size()});
                keys.push_back(key);
            } else if (bank.support == ranked[i - 1].bank.support) {
                throw std::runtime_error("Duplicate support");
            }
        }
        if (!groups.empty()) {
            nodes.reserve(groups.size() * 2 - 1);
            tree(keys, 0, groups.size());
        }
    }

    std::vector<Bank> banks;
    std::array<Word, max_labels> present{};
    std::vector<Group> groups;
    std::vector<Node> nodes;

private:
    int tree(const std::vector<Mask>& keys, std::size_t begin, std::size_t end) {
        const int node = static_cast<int>(nodes.size());
        nodes.push_back({groups[begin].labels, begin, end, groups[end - 1].end - groups[begin].begin});
        if (begin + 1 == end) return node;
        const Mask delta = keys[begin] ^ keys[end - 1];
        const Word hi = static_cast<Word>(delta >> 64);
        const int digit = hi ? 127 - __builtin_clzll(hi) : 63 - __builtin_clzll(static_cast<Word>(delta));
        const auto boundary = std::partition_point(keys.begin() + begin, keys.begin() + end,
                                                    [digit](Mask mask) { return !(mask & bit(digit)); });
        const auto middle = static_cast<std::size_t>(boundary - keys.begin());
        const int first = tree(keys, begin, middle);
        const int second = tree(keys, middle, end);
        nodes[node].first = first;
        nodes[node].second = second;
        nodes[node].labels = nodes[first].labels | nodes[second].labels;
        if (nodes[node].size != nodes[first].size + nodes[second].size) {
            throw std::runtime_error("Invalid radix partition");
        }
        return node;
    }
};

struct Match {
    std::array<int, max_labels> owners;
    std::array<int, max_origins> slots;
    Mask unused;
    Mask visited;

    bool augment(const OriginRows& graph, int row) {
        if (const Mask free = graph[row] & unused) {
            const int label = low(free);
            visited |= bit(label);
            unused ^= bit(label);
            owners[label] = row;
            slots[row] = label;
            return true;
        }
        while (const Mask options = graph[row] & ~visited) {
            const int label = low(options);
            visited |= bit(label);
            if (augment(graph, owners[label])) {
                owners[label] = row;
                slots[row] = label;
                return true;
            }
        }
        return false;
    }

    Mask match(const OriginRows& graph, int rows, int labels) {
        unused = bit(labels) - 1;
        owners.fill(-1);
        slots.fill(-1);
        // Seed a sparse-first greedy matching. Only the remaining rows need recursion.
        std::array<Mask, max_labels + 1> by_width{};
        for (int i = 0; i < rows; ++i) by_width[width(graph[i])] |= bit(i);
        if (by_width[0]) return bit(low(by_width[0]));
        Mask pending = 0;
        for (const Mask group : by_width) {
            for (Mask members = group; members; members &= members - 1) {
                const int row = low(members);
                if (const Mask free = graph[row] & unused) {
                    const int label = low(free);
                    unused ^= bit(label);
                    owners[label] = row;
                    slots[row] = label;
                } else {
                    pending |= bit(row);
                }
            }
        }
        for (; pending; pending &= pending - 1) {
            const int row = low(pending);
            visited = 0;
            if (!augment(graph, row)) {
                Mask hall = bit(row);
                for (Mask set = visited; set; set &= set - 1) hall |= bit(owners[low(set)]);
                return hall;
            }
        }
        return 0;
    }
};

struct Signature {
    Graph graph;
    Word support;
    Word count;
};

class OriginIndex {
public:
    OriginIndex(const Index& source, const Domains& domains) : source(source), domains(domains) {}

    const std::vector<Signature>& get(std::size_t group_id) {
        auto hit = cache.find(group_id);
        if (hit != cache.end()) return hit->second;
        if (cache.size() >= 32768) cache.clear();
        auto& signatures = cache[group_id];
        const auto [labels, begin, end] = source.groups[group_id];
        for (std::size_t i = begin; i < end; ++i) {
            const Word support = source.banks[i].support;
            auto graph = domains.build(support, false);
            const auto independent = domains.build(support, true);
            Mask pool = 0;
            for (int row = 0; row < domains.period; ++row) pool |= independent[row];
            if (graph != independent || pool != labels) {
                throw std::runtime_error("Bank origin domains differ");
            }
            auto duplicate = std::find_if(signatures.begin(), signatures.end(), [&graph](const auto& s) {
                return s.graph == graph;
            });
            if (duplicate == signatures.end()) {
                signatures.push_back({std::move(graph), support, 1});
            } else {
                ++duplicate->count;
            }
        }
        return signatures;
    }

private:
    const Index& source;
    const Domains& domains;
    std::unordered_map<std::size_t, std::vector<Signature>> cache;
};

class Join {
public:
    Join(int p, int q, int labels, int cap_p, int cap_q, const Word* ticks_p, const Word* ticks_q,
         const Word* short_ticks, int singles, const char* left, const char* right, double seconds,
         Word from, Word nodes_limit, Word* stats, int* solution)
        : p(p), q(q), labels(labels), singles(singles), origin_count(p + q + 2 * singles),
          deadline(std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC)),
          left(left, p, cap_p, labels), right(right, q, cap_q, labels),
          left_domains(p, labels, ticks_p), right_domains(q, labels, ticks_q),
          left_signatures(this->left, left_domains), right_signatures(this->right, right_domains),
          from(from), nodes_limit(nodes_limit), stats(stats), assignment(solution) {
        for (int label = 0; label < labels; ++label) {
            if (short_ticks[label] == 1) even |= bit(label);
            if (short_ticks[label] == 2) odd |= bit(label);
        }
    }

    int run() {
        stats[0] = left.banks.size();
        stats[1] = right.banks.size();
        stats[2] = from;
        if (left.banks.empty() || right.banks.empty()) return from == 0 ? 0 : -2;
        if (from > stats[0] * stats[1]) return -2;
        if (from == stats[0] * stats[1]) return 0;
        std::vector<int> order;
        for (int i = 0; i < labels; ++i) order.push_back(i);
        std::sort(order.begin(), order.end(), [&](int a, int b) {
            const auto score = [&](int i) {
                const double x = static_cast<double>(left.present[i]) / left.banks.size();
                const double y = static_cast<double>(right.present[i]) / right.banks.size();
                return (1 - x) * (1 - y) * (x * (1 - x) + y * (1 - y));
            };
            const double x = score(a), y = score(b);
            return x == y ? a < b : x < y;
        });
        left.index(order);
        right.index(order);
        const int status = visit(left.nodes.front(), right.nodes.front(), 0);
        if (stats[2] != from + stats[4] + stats[5] ||
            (status == 0 && stats[2] != stats[0] * stats[1])) return -3;
        return status;
    }

private:
    bool expired() const { return std::clock() >= deadline; }

    int visit(const Node& a, const Node& b, Word begin) {
        const Word count = a.size * b.size;
        if (begin + count <= from) return 0;
        if ((stats[3] % 16384 == 0 && expired()) || (nodes_limit && stats[3] >= nodes_limit)) return -1;
        ++stats[3];
        if (begin >= from) {
            if (stats[2] != begin) return -3;
            const Mask pool = a.labels | b.labels;
            if (width(pool) < p + q || width(pool | even) < p + q + singles ||
                width(pool | odd) < p + q + singles || width(pool | even | odd) < origin_count) {
                // The independent replay established each leaf pool. This checks the same
                // subset in complement form before crediting the entire rectangle.
                const Mask universe = bit(labels) - 1;
                const Mask missing = (universe ^ a.labels) & (universe ^ b.labels);
                if (!(width(missing) > labels - p - q ||
                      width(missing & ~even) > labels - p - q - singles ||
                      width(missing & ~odd) > labels - p - q - singles ||
                      width(missing & ~(even | odd)) > labels - origin_count)) return -4;
                stats[4] += count;
                stats[2] += count;
                return 0;
            }
        }
        if (a.first == -1 && b.first == -1) {
            if (begin < from) return -3;
            const int status = exact(a.begin, b.begin);
            if (status == 0) {
                stats[5] += count;
                stats[2] += count;
            }
            return status;
        }
        if (b.first == -1 || (a.first != -1 && a.end - a.begin >= b.end - b.begin)) {
            const auto& first = left.nodes[a.first];
            const int result = visit(first, b, begin);
            return result == 0 ? visit(left.nodes[a.second], b, begin + first.size * b.size) : result;
        }
        const auto& first = right.nodes[b.first];
        const int result = visit(a, first, begin);
        return result == 0 ? visit(a, right.nodes[b.second], begin + a.size * first.size) : result;
    }

    int exact(std::size_t a, std::size_t b) {
        const auto& first = left_signatures.get(a);
        const auto& second = right_signatures.get(b);
        OriginRows graph{};
        for (int i = 0; i < singles; ++i) {
            graph[p + q + 2 * i] = even;
            graph[p + q + 2 * i + 1] = odd;
        }
        for (const auto& x : first) {
            std::copy_n(x.graph.begin(), p, graph.begin());
            for (const auto& y : second) {
                std::copy_n(y.graph.begin(), q, graph.begin() + p);
                ++stats[6];
                Match matching;
                const Mask hall = matching.match(graph, origin_count, labels);
                if (!hall) {
                    Mask used = 0;
                    for (int i = 0; i < origin_count; ++i) {
                        const int label = matching.slots[i];
                        if (label < 0 || !(graph[i] & bit(label)) || (used & bit(label))) return -4;
                        used |= bit(label);
                        assignment[i] = label;
                    }
                    stats[8] = x.support;
                    stats[9] = y.support;
                    return 1;
                }
                Mask neighborhood = 0;
                for (Mask rows = hall; rows; rows &= rows - 1) neighborhood |= graph[low(rows)];
                if (width(neighborhood) >= width(hall)) return -4;
                stats[7] += x.count * y.count - 1;
            }
        }
        return 0;
    }

    int p, q, labels, singles, origin_count;
    std::clock_t deadline;
    Index left, right;
    Domains left_domains, right_domains;
    OriginIndex left_signatures, right_signatures;
    Word from, nodes_limit;
    Word* stats;
    int* assignment;
    Mask even = 0, odd = 0;
};
}  // namespace

extern "C" int join_slice(int p, int q, int labels, int cap_p, int cap_q,
                          const Word* ticks_p, const Word* ticks_q, const Word* short_ticks,
                          int singles, const char* left, const char* right, double seconds,
                          Word from, Word nodes_limit, Word* stats, int* assignment) {
    if (p < 2 || q < 2 || p > max_period || q > max_period || labels > max_labels ||
        singles < 0 || p + q + 2 * singles > labels || seconds <= 0) return -2;
    try {
        return Join(p, q, labels, cap_p, cap_q, ticks_p, ticks_q, short_ticks, singles,
                    left, right, seconds, from, nodes_limit, stats, assignment).run();
    } catch (const std::exception& error) {
        std::fprintf(stderr, "%s\n", error.what());
        return -2;
    }
}
