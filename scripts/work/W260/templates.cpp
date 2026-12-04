// Exhaust a supplied partial-row template on a labelled 3-cycle.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

namespace {
constexpr int max_sites = 13;
constexpr int max_states = 287;  // 1 + C(13,3), with index 0 reserved.
constexpr std::array<int, 3> readers{0, 2, 4};
using Row = std::array<int, max_sites>;
using Cycle = std::array<int, 3>;
using State = std::uint16_t;
using Routes = std::array<State, max_states>;

struct Menu {
    explicit Menu(int n) : n(n) {
        subsets.push_back({});
        masks.push_back(0);
        for (int a = 0; a < n; ++a) {
            for (int b = a + 1; b < n; ++b) {
                for (int c = b + 1; c < n; ++c) {
                    int mask = (1 << a) | (1 << b) | (1 << c);
                    ids[mask] = subsets.size();
                    subsets.push_back({a, b, c});
                    masks.push_back(mask);
                }
            }
        }
        assert(subsets.size() <= max_states);
    }

    Routes routes(const Row &move, int reader) const {
        Routes result{};
        for (std::size_t id = 1; id < subsets.size(); ++id) {
            if (!(masks[id] & (1 << reader))) continue;
            const auto &sites = subsets[id];
            int output = (1 << move[sites[0]]) | (1 << move[sites[1]]) | (1 << move[sites[2]]);
            result[id] = ids[output];
        }
        return result;
    }

    int n;
    std::vector<Cycle> subsets;
    std::vector<int> masks;
    std::array<State, 1 << max_sites> ids{};
};

class Horizon {
public:
    int solve(State root, const Routes &first, const Routes &second, const Routes &third) {
        routes_ = {&first, &second, &third};
        ++epoch_;
        assert(epoch_ != 0);
        return rank(root);
    }

    void print_edges(State root, const Menu &menu) const {
        std::array<bool, max_states> reached{};
        std::vector<State> queue{root};
        reached[root] = true;
        for (std::size_t j = 0; j < queue.size(); ++j) {
            State source = queue[j];
            std::cout << ' ' << menu.masks[source];
            for (const auto *row : routes_) {
                State next = (*row)[source];
                std::cout << ',' << menu.masks[next];
                if (next && !reached[next]) {
                    reached[next] = true;
                    queue.push_back(next);
                }
            }
        }
    }

private:
    int rank(State state) {
        if (epochs_[state] == epoch_) return ranks_[state];
        epochs_[state] = epoch_;
        ranks_[state] = 0;
        int result = 1;
        for (const Routes *row : routes_) {
            State next = (*row)[state];
            if (!next) continue;
            int next_rank = rank(next);
            if (!next_rank) return 0;
            result = std::max(result, next_rank + 1);
        }
        ranks_[state] = result;
        return result;
    }

    std::array<const Routes *, 3> routes_{};
    std::array<std::uint32_t, max_states> epochs_{};
    std::array<int, max_states> ranks_{};
    std::uint32_t epoch_ = 0;
};

struct Thirds {
    std::vector<Row> rows;
    std::vector<Routes> routes;
};

Thirds thirds(const Menu &menu, Row partial) {
    std::vector<int> unassigned_sites;
    std::vector<int> unassigned_outputs;
    for (int site = 0; site < menu.n; ++site) {
        if (partial[site] < 0) unassigned_sites.push_back(site);
        if (std::find(partial.begin(), partial.begin() + menu.n, site) == partial.begin() + menu.n) {
            unassigned_outputs.push_back(site);
        }
    }
    assert(unassigned_sites.size() == unassigned_outputs.size());
    Thirds result;
    do {
        for (std::size_t i = 0; i < unassigned_sites.size(); ++i) partial[unassigned_sites[i]] = unassigned_outputs[i];
        result.rows.push_back(partial);
        result.routes.push_back(menu.routes(partial, readers[2]));
    } while (std::next_permutation(unassigned_outputs.begin(), unassigned_outputs.end()));
    return result;
}

void print_row(const Row &row, int n) {
    for (int site = 0; site < n; ++site) std::cout << ' ' << row[site];
}
}  // namespace

int main() {
    int n;
    Cycle cycle{};
    std::cin >> n >> cycle[0] >> cycle[1] >> cycle[2];
    assert(n == 12 || n == 13);
    Menu menu(n);
    Row undo{}, third_partial{};
    for (int site = 0; site < n; ++site) undo[site] = site;
    for (int i = 0; i < 3; ++i) undo[cycle[(i + 1) % 3]] = cycle[i];
    for (int site = 0; site < n; ++site) std::cin >> third_partial[site];
    const auto third = thirds(menu, third_partial);
    State root = menu.ids[(1 << cycle[0]) | (1 << cycle[1]) | (1 << cycle[2])];
    Horizon counter;
    std::uint64_t scanned = 0, labelled = 0;
    std::array<std::uint64_t, 81> counts{}, conditional{};
    int maximum = 0;
    int weight;
    while (std::cin >> weight) {
        Row first{};
        for (int site = 0; site < n; ++site) std::cin >> first[site];
        Row second = first;
        for (int site = 0; site < n; ++site) second[site] = undo[second[site]];
        const auto first_route = menu.routes(first, readers[0]);
        const auto second_route = menu.routes(second, readers[1]);
        conditional.fill(0);
        for (std::size_t j = 0; j < third.rows.size(); ++j) {
            int lag = counter.solve(root, first_route, second_route, third.routes[j]);
            assert(lag >= 0 && lag <= 80);
            bool first_cycle = !lag && !counts[0] && !conditional[0];
            ++conditional[lag];
            ++scanned;
            if (scanned <= 128 || lag > maximum || first_cycle) {
                std::cout << "key " << scanned << ' ' << lag;
                print_row(first, n);
                print_row(third.rows[j], n);
                counter.print_edges(root, menu);
                std::cout << '\n';
            }
            maximum = std::max(maximum, lag);
        }
        labelled += weight * third.rows.size();
        for (std::size_t k = 0; k < counts.size(); ++k) counts[k] += weight * conditional[k];
    }
    std::cout << "hist " << scanned << ' ' << labelled;
    for (std::size_t lag = 0; lag < counts.size(); ++lag) {
        if (counts[lag]) std::cout << ' ' << lag << ',' << counts[lag];
    }
    std::cout << '\n';
}
