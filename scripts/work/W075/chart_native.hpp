#pragma once

#include <algorithm>
#include <bit>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <numeric>
#include <utility>
#include <vector>

using Edge = std::pair<int, int>;
using Maps = std::vector<std::vector<Edge>>;
using Mask = std::uint64_t;
constexpr int max_alphabet = 83;

int take_first(Mask &bits) {
    int index = std::countr_zero(bits);
    bits &= bits - 1;
    return index;
}

struct Capped {};

struct Budget {
    std::clock_t start = std::clock();
    double limit;

    double elapsed() const {
        return double(std::clock() - start) / CLOCKS_PER_SEC;
    }

    void check() const {
        if (elapsed() >= limit) throw Capped{};
    }
};

class Equality {
    struct Change { int child, root, size_before; unsigned charts_before; };
    int alphabet;
    std::vector<int> parent, size;
    std::vector<unsigned> charts;
    std::vector<Change> history;
    std::uint64_t component_pairs = 0;

    bool join(int a, int b) {
        a = root(a);
        b = root(b);
        if (a == b) return true;
        if (charts[a] & charts[b]) return false;
        if (size[a] < size[b]) std::swap(a, b);
        history.push_back({b, a, size[a], charts[a]});
        component_pairs += std::uint64_t(size[a]) * size[b];
        parent[b] = a;
        size[a] += size[b];
        charts[a] |= charts[b];
        return true;
    }

public:
    Equality(int labels, int chart_count)
        : alphabet(labels), parent(labels * chart_count), size(parent.size(), 1), charts(parent.size()) {
        std::iota(parent.begin(), parent.end(), 0);
        for (int vertex : parent) charts[vertex] = 1u << (vertex / alphabet);
        history.reserve(parent.size());
    }

    int root(int vertex) const {
        while (parent[vertex] != vertex) vertex = parent[vertex];
        return vertex;
    }

    std::size_t mark() const { return history.size(); }
    std::uint64_t equal_vertex_pairs() const { return component_pairs; }

    void rewind(std::size_t checkpoint) {
        while (history.size() > checkpoint) {
            auto [child, root, size_before, charts_before] = history.back();
            history.pop_back();
            component_pairs -= std::uint64_t(size_before) * size[child];
            parent[child] = child;
            size[root] = size_before;
            charts[root] = charts_before;
        }
    }

    bool add(int from, int to, const std::vector<Edge> &arrows) {
        for (auto [x, y] : arrows) {
            if (!join(from * alphabet + x, to * alphabet + y)) return false;
        }
        return true;
    }
};

struct Coloring {
    using Colors = std::bitset<max_alphabet>;
    struct Group { std::vector<int> vertices; int color = -1; };

    int alphabet;
    const Budget &budget;
    std::vector<Group> groups;
    std::vector<Colors> used;
    Colors all;
    std::uint64_t nodes = 0;

    Coloring(int labels, int charts, const Equality &equal, const Budget &time)
        : alphabet(labels), budget(time), groups(labels * charts), used(charts) {
        for (int color = 0; color < alphabet; ++color) all.set(color);
        for (int vertex = 0; vertex < int(groups.size()); ++vertex) {
            groups[equal.root(vertex)].vertices.push_back(vertex);
        }
        for (auto &group : groups) {
            if (!group.vertices.empty() && group.vertices.front() < labels) {
                paint(group, group.vertices.front(), true);
            }
        }
    }

    void paint(Group &group, int color, bool add) {
        for (int vertex : group.vertices) used[vertex / alphabet].set(color, add);
        group.color = add ? color : -1;
    }

    Colors available(const Group &group) const {
        Colors result = all;
        for (int vertex : group.vertices) result &= ~used[vertex / alphabet];
        return result;
    }

    bool search() {
        if ((++nodes & 255) == 1) budget.check();
        Group *best = nullptr;
        Colors choices;
        for (auto &group : groups) {
            if (group.color >= 0 || group.vertices.size() < 2) continue;
            Colors allowed = available(group);
            if (allowed.none()) return false;
            if (!best || allowed.count() < choices.count() ||
                (allowed.count() == choices.count() && group.vertices.size() > best->vertices.size())) {
                best = &group;
                choices = allowed;
            }
        }
        if (!best) return true;
        for (int color = 0; color < alphabet; ++color) {
            if (!choices.test(color)) continue;
            paint(*best, color, true);
            if (search()) return true;
            paint(*best, color, false);
        }
        return false;
    }

    std::vector<std::vector<int>> finish() {
        if (!search()) return {};
        std::vector<std::vector<int>> charts(used.size(), std::vector<int>(alphabet, -1));
        for (auto &group : groups) {
            if (group.vertices.empty()) continue;
            if (group.color < 0) {
                Colors allowed = available(group);
                int color = 0;
                while (color < alphabet && !allowed.test(color)) ++color;
                assert(color < alphabet && group.vertices.size() == 1);
                paint(group, color, true);
            }
            for (int vertex : group.vertices) charts[vertex / alphabet][vertex % alphabet] = group.color;
        }
        return charts;
    }
};
