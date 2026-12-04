// Independent small-deck enumeration. Build transitions from actual action rows.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

namespace {

constexpr std::array<int, 3> readers{0, 2, 4};
constexpr int max_sites = 7;
constexpr int max_pairs = 21;
using Action = std::array<int, max_sites>;
using Edges = std::array<int, max_pairs>;
using Histogram = std::array<std::uint64_t, max_pairs + 2>;

struct PairBank {
    std::array<int, 1 << max_sites> index{};
    std::vector<int> masks;

    explicit PairBank(int n) {
        index.fill(-1);
        for (int first = 0; first < n; ++first) {
            for (int second = first + 1; second < n; ++second) {
                const int mask = (1 << first) | (1 << second);
                index[mask] = static_cast<int>(masks.size());
                masks.push_back(mask);
            }
        }
    }
};

bool legal(const Action& action, int letter) {
    return std::all_of(readers.begin(), readers.end(), [&](int site) {
        return action[site] != readers[letter];
    });
}

Edges transitions(const Action& action, int letter, int n, const PairBank& pairs) {
    Edges edges;
    edges.fill(-1);
    for (std::size_t state = 0; state < pairs.masks.size(); ++state) {
        const int before = pairs.masks[state];
        if (!(before & (1 << readers[letter]))) {
            continue;
        }
        int after = 0;
        for (int site = 0; site < n; ++site) {
            if (before & (1 << action[site])) {
                after |= 1 << site;
            }
        }
        edges[state] = pairs.index[after];
        assert(edges[state] >= 0);
    }
    return edges;
}

int last_return(int state, std::uint32_t ancestors, const Edges& a, const Edges& b, const Edges& c) {
    const std::uint32_t bit = 1u << state;
    if (ancestors & bit) {
        return 0;
    }
    ancestors |= bit;
    int horizon = 1;
    for (int next : {a[state], b[state], c[state]}) {
        if (next == -1) {
            continue;
        }
        const int continuation = last_return(next, ancestors, a, b, c);
        if (!continuation) {
            return 0;
        }
        horizon = std::max(horizon, 1 + continuation);
    }
    return horizon;
}

Histogram count_orbit(int n, int first_site, int second_site, const PairBank& pairs,
                      const std::vector<Action>& first_bank, const std::vector<Edges>& third_bank) {
    Histogram counts{};
    const int initial = pairs.index[(1 << first_site) | (1 << second_site)];
    for (const Action& first : first_bank) {
        Action second = first;
        std::swap(second[first_site], second[second_site]);
        if (!legal(second, 1)) {
            continue;
        }
        const Edges a = transitions(first, 0, n, pairs);
        const Edges b = transitions(second, 1, n, pairs);
        for (const Edges& c : third_bank) {
            ++counts[last_return(initial, 0, a, b, c)];
        }
    }
    return counts;
}

void print_histogram(const Histogram& counts) {
    char separator = '{';
    for (std::size_t lag = 0; lag < counts.size(); ++lag) {
        if (counts[lag]) {
            std::cout << separator << '"';
            if (!lag) {
                std::cout << "unbounded";
            } else {
                std::cout << lag;
            }
            std::cout << "\":" << counts[lag];
            separator = ',';
        }
    }
    assert(separator == ',');
    std::cout << '}';
}

void count_size(int n) {
    const PairBank pairs(n);
    Action order{0, 1, 2, 3, 4, 5, 6};
    std::vector<Action> first_bank;
    std::vector<Edges> third_bank;
    do {
        if (legal(order, 0)) {
            first_bank.push_back(order);
        }
        if (legal(order, 2)) {
            third_bank.push_back(transitions(order, 2, n, pairs));
        }
    } while (std::next_permutation(order.begin(), order.begin() + n));

    constexpr std::array<std::array<int, 2>, 7> representatives{{
        {0, 1}, {0, 2}, {0, 4}, {1, 2}, {1, 3}, {1, 4}, {2, 4}
    }};
    std::cout << '"' << n << "\":{";
    const char* comma = "";
    for (const auto& pair : representatives) {
        std::cout << comma << "\"(" << pair[0] << ", " << pair[1] << ")\":";
        print_histogram(count_orbit(n, pair[0], pair[1], pairs, first_bank, third_bank));
        comma = ",";
    }
    std::cout << '}';
}

}  // namespace

int main() {
    std::cout << '{';
    count_size(5);
    std::cout << ',';
    count_size(6);
    std::cout << ',';
    count_size(7);
    std::cout << "}\n";
}
