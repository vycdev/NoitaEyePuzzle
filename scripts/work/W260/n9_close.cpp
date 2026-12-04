// N9 finite bands 42–44, checked by forward reachability and a topological rank.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>

namespace {
constexpr int sites = 9;
constexpr int masks = 1 << sites;
constexpr int reader_mask = (1 << 0) | (1 << 2) | (1 << 4);
constexpr int exit_mask = (1 << 1) | (1 << 3) | (1 << 5);
constexpr std::array<int, 3> readers{0, 2, 4};
constexpr int exceptional = 46;
constexpr int threshold = 42;
using Mask = std::uint16_t;
using Row = std::array<int, sites>;
using Cycle = std::array<int, 3>;
using Sources = std::array<Mask, exceptional + 1>;
using Indices = std::array<unsigned char, masks>;

struct Action {
    Row row;
    int forced;
    std::uint64_t incoming = 0;
    Indices next{};
};

int terminal_singletons(const Row &row) {
    int blocked = 0, unanchored = 0;
    for (int site = 0; site < sites; ++site) {
        if ((reader_mask & (1 << site)) || (reader_mask & (1 << row[site]))) continue;
        ++blocked;
        if (!(exit_mask & (1 << site))) ++unanchored;
    }
    return (blocked * (blocked - 1) - unanchored * (unanchored - 1)) / 2;
}

Action action_graph(const Row &row, int reader, const Indices &core) {
    Action action{row, terminal_singletons(row)};
    if (action.forced > 6) return action;
    for (int a = 0; a < sites; ++a) {
        for (int b = a + 1; b < sites; ++b) {
            if (a == reader || b == reader) continue;
            Mask source = (1 << reader) | (1 << a) | (1 << b);
            Mask image = (1 << row[reader]) | (1 << row[a]) | (1 << row[b]);
            unsigned char target = core[image];
            assert(target || !(image & reader_mask));
            action.next[source] = target;
            if (core[source] && target) action.incoming |= std::uint64_t{1} << target;
        }
    }
    return action;
}

std::vector<Row> fill_rows(int reader, int target, int other_reader = -1, int other_target = -1) {
    if (target == other_target) return {};
    std::vector<int> slots;
    std::vector<int> values;
    Row row{};
    row[reader] = target;
    if (other_reader >= 0) row[other_reader] = other_target;
    for (int site = 0; site < sites; ++site) {
        if (site != reader && site != other_reader) slots.push_back(site);
        if (site != target && site != other_target) values.push_back(site);
    }
    std::vector<Row> rows;
    do {
        for (std::size_t k = 0; k < slots.size(); ++k) row[slots[k]] = values[k];
        rows.push_back(row);
    } while (std::next_permutation(values.begin(), values.end()));
    return rows;
}

std::vector<Cycle> canonical_images(const Cycle &cycle) {
    std::vector<Cycle> images;
    std::array<int, 3> tail{6, 7, 8};
    do {
        Cycle image = cycle;
        for (int &site : image) {
            if (site >= 6) site = tail[site - 6];
        }
        std::rotate(image.begin(), std::min_element(image.begin(), image.end()), image.end());
        images.push_back(image);
    } while (std::next_permutation(tail.begin(), tail.end()));
    std::sort(images.begin(), images.end());
    images.erase(std::unique(images.begin(), images.end()), images.end());
    return images;
}

class ForwardRank {
public:
    int check(int initial, const Sources &sources, const std::array<const Action *, 3> &actions) {
        const auto initial_bit = std::uint64_t{1} << initial;
        auto possible = initial_bit;
        for (const Action *action : actions) {
            possible |= action->incoming;
            auto next = action->next[sources[initial]];
            if (next) possible |= std::uint64_t{1} << next;
        }
        if (__builtin_popcountll(possible) < threshold - 1) return 0;

        std::array<unsigned char, exceptional + 1> incoming{};
        std::array<std::array<unsigned char, 3>, exceptional + 1> edges;
        std::array<unsigned char, exceptional + 1> queue;
        queue[0] = initial;
        int size = 1;
        auto reached = initial_bit;
        for (int step = 0; step < size; ++step) {
            int state = queue[step];
            for (int c = 0; c < 3; ++c) {
                auto next = actions[c]->next[sources[state]];
                edges[state][c] = next;
                if (!next) continue;
                ++incoming[next];
                auto bit = std::uint64_t{1} << next;
                if (!(reached & bit)) {
                    reached |= bit;
                    queue[size++] = next;
                }
            }
        }
        if (size < threshold - 1 || incoming[initial]) return 0;
        int ready = 1;
        std::array<int, exceptional + 1> depth{};
        depth[initial] = 1;
        int deepest = 1;
        for (int step = 0; step < ready; ++step) {
            int state = queue[step];
            for (auto next : edges[state]) {
                if (!next) continue;
                depth[next] = std::max(depth[next], depth[state] + 1);
                deepest = std::max(deepest, depth[next]);
                if (--incoming[next] == 0) queue[ready++] = next;
            }
        }
        return ready == size && deepest + 1 >= threshold ? deepest + 1 : 0;
    }
};

void screen(const Cycle &cycle, std::size_t weight, const Indices &core, Sources sources,
            const std::vector<Action> &thirds) {
    Row tau{}, undo{};
    for (int site = 0; site < sites; ++site) tau[site] = undo[site] = site;
    for (int i = 0; i < 3; ++i) {
        tau[cycle[i]] = cycle[(i + 1) % 3];
        undo[cycle[(i + 1) % 3]] = cycle[i];
    }
    Mask initial_sites = (1 << cycle[0]) | (1 << cycle[1]) | (1 << cycle[2]);
    int initial = core[initial_sites];
    if (!initial) initial = exceptional;
    sources[initial] = initial_sites;
    std::uint64_t scanned = 0;
    std::array<std::uint64_t, 3> hits{};
    std::array<Row, 3> first_h{}, third_h{};
    for (const Row &p0 : fill_rows(readers[0], 1, readers[1], tau[3])) {
        Row p1 = p0;
        for (int &site : p1) site = undo[site];
        auto first = action_graph(p0, readers[0], core);
        auto second = action_graph(p1, readers[1], core);
        int sum = first.forced + second.forced;
        if (sum > 6) continue;
        for (const auto &third : thirds) {
            if (sum + third.forced == 0 || sum + third.forced > 6) continue;
            ++scanned;
            ForwardRank forward;
            int lag = forward.check(initial, sources, {&first, &second, &third});
            if (!lag) continue;
            assert(lag >= threshold && lag <= 44);
            int bucket = lag - threshold;
            if (++hits[bucket] == 1) {
                first_h[bucket] = p0;
                third_h[bucket] = third.row;
            }
        }
    }
    std::cout << "root ";
    for (int site : cycle) std::cout << site;
    std::cout << ' ' << weight << ' ' << scanned << '\n';
    for (int i = 0; i < 3; ++i) {
        if (!hits[i]) continue;
        std::cout << "hit " << i + threshold << ' ' << hits[i] << ' ';
        for (int site : first_h[i]) std::cout << site;
        std::cout << ' ';
        for (int site : third_h[i]) std::cout << site;
        std::cout << '\n';
    }
}
}  // namespace

int main() {
    Sources sources{};
    Indices core{};
    int index = 0;
    for (int a = 0; a < sites; ++a) {
        for (int b = a + 1; b < sites; ++b) {
            for (int c = b + 1; c < sites; ++c) {
                Mask state = (1 << a) | (1 << b) | (1 << c);
                if ((state & reader_mask) && (state & exit_mask)) {
                    sources[++index] = state;
                    core[state] = index;
                }
            }
        }
    }
    assert(index == exceptional - 1);
    std::vector<Action> thirds;
    for (const Row &row : fill_rows(readers[2], 5)) {
        auto action = action_graph(row, readers[2], core);
        if (action.forced <= 6) thirds.push_back(action);
    }
    for (int a = 0; a < sites; ++a) {
        for (int b = a + 1; b < sites; ++b) {
            for (int c = b + 1; c < sites; ++c) {
                if (!(((1 << a) | (1 << b) | (1 << c)) & reader_mask)) continue;
                for (Cycle cycle : {Cycle{a, b, c}, Cycle{a, c, b}}) {
                    auto images = canonical_images(cycle);
                    if (cycle == images.front()) screen(cycle, images.size(), core, sources, thirds);
                }
            }
        }
    }
}
