// Count weaker origin tests on the same fixed-size support menu.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <vector>

namespace {
using Mask = std::uint64_t;
constexpr int longest = 37;
using Graph = std::array<Mask, longest - 1>;

Mask bit(int n) { return Mask{1} << n; }
int low(Mask n) { return __builtin_ctzll(n); }
int width(Mask n) { return __builtin_popcountll(n); }

int count_pairs(int rows, const Graph& graph) {
    Mask united = 0;
    for (int row = 0; row < rows; ++row) {
        if (!graph[row]) {
            return 0;
        }
        united |= graph[row];
    }
    if (width(united) < rows) {
        return 1;
    }
    Mask singletons = 0;
    std::array<Mask, longest - 1> doubles{};
    int n = 0;
    for (int row = 0; row < rows; ++row) {
        if (width(graph[row]) == 1) {
            if (singletons & graph[row]) {
                return 2;
            }
            singletons |= graph[row];
        } else if (width(graph[row]) == 2) {
            doubles[n++] = graph[row];
        }
    }
    std::sort(doubles.begin(), doubles.begin() + n);
    for (int i = 0; i < n;) {
        int end = i + 1;
        while (end < n && doubles[end] == doubles[i]) {
            ++end;
        }
        if (end - i + width(singletons & doubles[i]) >= 3) {
            return 2;
        }
        i = end;
    }
    return 3;
}

int test_small_subsets(int rows, const Graph& graph) {
    Mask combined = 0;
    std::array<Mask, longest - 1> low_domains{};
    int n = 0;
    for (int row = 0; row < rows; ++row) {
        const Mask domain = graph[row];
        if (!domain) {
            return 0;
        }
        combined |= domain;
        if (width(domain) <= 2) {
            low_domains[n++] = domain;
        }
    }
    if (width(combined) < rows) {
        return 1;
    }
    for (int i = 0; i < n; ++i) {
        for (int j = i + 1; j < n; ++j) {
            const Mask neighbors = low_domains[i] | low_domains[j];
            if (width(neighbors) < 2) {
                return 2;
            }
            if (width(neighbors) == 2) {
                for (int k = j + 1; k < n; ++k) {
                    if ((neighbors | low_domains[k]) == neighbors) {
                        return 2;
                    }
                }
            }
        }
    }
    return 3;
}

struct Census {
    std::array<std::uint64_t, 4> count{};
    std::array<Mask, 3> example{~Mask{0}, ~Mask{0}, ~Mask{0}};
    std::vector<int> sites;

    void accept(int level, Mask omitted) {
        ++count[0];
        for (int stage = 0; stage < level; ++stage) {
            ++count[stage + 1];
            example[stage] = std::min(example[stage], omitted);
        }
    }

    void save(int period, std::uint64_t* output) const {
        std::copy(count.begin(), count.end(), output);
        for (int stage = 0; stage < 3; ++stage) {
            Mask support = bit(period) - 1;
            if (count[stage + 1]) {
                for (Mask choice = example[stage]; choice; choice &= choice - 1) {
                    support &= ~bit(sites[low(choice)]);
                }
            }
            output[4 + stage] = count[stage + 1] ? support : 0;
        }
    }
};

std::vector<Graph> halve(const std::vector<Graph>& allowed, int first, int size,
                         int rows, Mask all_labels) {
    std::vector<Graph> table(bit(size));
    table[0].fill(all_labels);
    for (Mask mask = 1; mask < table.size(); ++mask) {
        const auto& parent = table[mask & (mask - 1)];
        const auto& site = allowed[first + low(mask)];
        for (int row = 0; row < rows; ++row) {
            table[mask][row] = parent[row] & site[row];
        }
    }
    return table;
}

bool count_masks(int p, int later, const Mask* demand, int omit, std::clock_t cutoff,
                 Census& census) {
    const int n = static_cast<int>(census.sites.size());
    const Mask all_labels = later == 64 ? ~Mask{0} : bit(later) - 1;
    const Mask all_sites = bit(p) - 1;
    std::vector<Graph> allowed(n);
    for (auto& site : allowed) {
        site.fill(all_labels);
    }
    for (int row = 0; row < p - 1; ++row) {
        const int offset = row + 1;
        for (int label = 0; label < later; ++label) {
            const Mask required = ((demand[label] << offset) | (demand[label] >> (p - offset)))
                                  & all_sites;
            for (int i = 0; i < n; ++i) {
                if (required & bit(census.sites[i])) {
                    allowed[i][row] &= ~bit(label);
                }
            }
        }
    }

    const int half = n / 2;
    const auto left = halve(allowed, 0, half, p - 1, all_labels);
    const auto right = halve(allowed, half, n - half, p - 1, all_labels);
    const Mask lower_half = bit(half) - 1;
    Mask selected = bit(omit) - 1;
    for (;;) {
        if ((census.count[0] & 4095) == 0 && std::clock() >= cutoff) {
            return false;
        }
        Graph graph;
        const auto& prefix = left[selected & lower_half];
        const auto& suffix = right[selected >> half];
        for (int row = 0; row < p - 1; ++row) {
            graph[row] = prefix[row] & suffix[row];
        }
        census.accept(count_pairs(p - 1, graph), selected);
        if (!selected) {
            return true;
        }
        // Successor among integers with the same population count.
        const Mask swap = selected + (selected & -selected);
        if (swap >= bit(n)) {
            return true;
        }
        selected = swap | (((swap ^ selected) >> 2) >> low(selected));
    }
}

class CountTree {
public:
    CountTree(int p, int later, const Mask* demand, std::clock_t cutoff, Census& census)
        : rows(p - 1), cutoff(cutoff), census(census), drops(census.sites.size()) {
        start.fill(later == 64 ? ~Mask{0} : bit(later) - 1);
        for (int label = 0; label < later; ++label) {
            for (Mask raw = demand[label]; raw; raw &= raw - 1) {
                const int tick = low(raw);
                for (int i = 0; i < static_cast<int>(census.sites.size()); ++i) {
                    const int origin = (p + census.sites[i] - tick) % p;
                    if (origin > 0) {
                        drops[i][origin - 1] |= bit(label);
                    }
                }
            }
        }
        for (int n = 0; n <= p; ++n) {
            combinations[n][0] = combinations[n][n] = 1;
            for (int k = 1; k < n; ++k) {
                combinations[n][k] = combinations[n - 1][k - 1] + combinations[n - 1][k];
            }
        }
    }

    bool run(int omit) {
        return visit(static_cast<int>(census.sites.size()), omit, 0, start);
    }

private:
    bool visit(int available, int omit, Mask prefix, const Graph& graph) {
        if (omit == 0) {
            census.accept(test_small_subsets(rows, graph), prefix);
            return true;
        }
        for (int i = available - 1; i >= omit - 1; --i) {
            if ((nodes++ & 4095) == 0 && std::clock() >= cutoff) {
                return false;
            }
            Graph next;
            bool empty = false;
            for (int row = 0; row < rows; ++row) {
                next[row] = graph[row] & ~drops[i][row];
                if (!next[row]) {
                    empty = true;
                    break;
                }
            }
            if (empty) {
                census.count[0] += combinations[i][omit - 1];
            } else if (!visit(i, omit - 1, prefix | bit(i), next)) {
                return false;
            }
        }
        return true;
    }

    int rows;
    std::clock_t cutoff;
    Census& census;
    std::vector<Graph> drops;
    Graph start;
    std::uint64_t nodes = 0;
    std::uint64_t combinations[longest + 1][longest + 1]{};
};
}  // namespace

extern "C" int relaxed_counts(int p, int later, int cap, const Mask* demand, Mask anchor,
                              int route, double seconds, std::uint64_t* output) {
    if (p < 2 || p > longest || later < p - 1 || later > 64 || cap < 0 || cap > p ||
        p - width(anchor) > 30) {
        return -2;
    }
    const auto cutoff = std::clock() + static_cast<std::clock_t>(seconds * CLOCKS_PER_SEC);
    Census census;
    bool complete = true;
    if (width(anchor) <= cap) {
        for (int address = 0; address < p; ++address) {
            if (!(anchor & bit(address))) {
                census.sites.push_back(address);
            }
        }
        if (route == 0) {
            complete = count_masks(p, later, demand, p - cap, cutoff, census);
        } else {
            CountTree tree(p, later, demand, cutoff, census);
            complete = tree.run(p - cap);
        }
    }
    census.save(p, output);
    return complete ? 0 : -1;
}

extern "C" void relaxed_levels(int rows, const Mask* input, int* output) {
    Graph graph{};
    std::copy(input, input + rows, graph.begin());
    output[0] = count_pairs(rows, graph);
    output[1] = test_small_subsets(rows, graph);
}
