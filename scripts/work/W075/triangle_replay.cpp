// Replay the graph obstruction by extending edge sets and pruning monotonically.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>

using Count = std::uint64_t;
struct NewTriangle { int first, second; unsigned both; };

struct Replay {
    int vertices, target_edges, target_triangles;
    std::vector<std::vector<NewTriangle>> affected;
    std::vector<int> incidence;
    std::array<int, 7> capacities{};
    std::array<int, 7> needed{};
    Count choose[29][29]{};
    Count visited = 0, pruned = 0, surviving = 0;
    double seconds;
    std::clock_t start = std::clock();
    bool capped = false;

    Replay(int k, int edges, int triangles, const std::vector<int> &caps, double limit)
        : vertices(k), target_edges(edges), target_triangles(triangles), seconds(limit) {
        int next = 0;
        int slots[8][8]{};
        for (int i = 0; i < vertices; ++i) {
            for (int j = i + 1; j < vertices; ++j) slots[i][j] = slots[j][i] = next++;
        }
        affected.resize(next);
        incidence.resize(next);
        for (int i = 0; i < vertices; ++i) {
            for (int j = i + 1; j < vertices; ++j) {
                for (int k = j + 1; k < vertices; ++k) {
                    int third = slots[j][k], first = slots[i][j], second = slots[i][k];
                    affected[third].push_back({first, second, (1u << first) | (1u << second)});
                }
            }
        }
        for (int cap : caps) {
            for (int t = 1; t <= std::min(vertices - 2, cap); ++t) ++capacities[t];
        }
        for (int n = 0; n <= next; ++n) {
            choose[n][0] = choose[n][n] = 1;
            for (int k = 1; k < n; ++k) choose[n][k] = choose[n - 1][k - 1] + choose[n - 1][k];
        }
    }

    void update(int edge, bool add) {
        if (add) ++needed[++incidence[edge]];
        else --needed[incidence[edge]--];
    }

    bool admissible(int triangles) const {
        if (triangles > target_triangles) return false;
        for (int t = 1; t <= vertices - 2; ++t) {
            if (needed[t] > capacities[t]) return false;
        }
        return true;
    }

    void search(int next, int remaining, unsigned mask, int triangles) {
        if (capped) return;
        if ((++visited & 8191) == 1 && double(std::clock() - start) / CLOCKS_PER_SEC >= seconds) {
            capped = true;
            return;
        }
        int slots = int(affected.size());
        if (!admissible(triangles)) {
            pruned += choose[slots - next][remaining];
            return;
        }
        if (!remaining) {
            ++surviving;
            return;
        }
        for (int edge = next; edge <= slots - remaining; ++edge) {
            int additional = 0;
            for (const auto &triangle : affected[edge]) {
                if ((mask & triangle.both) != triangle.both) continue;
                ++additional;
                update(edge, true);
                update(triangle.first, true);
                update(triangle.second, true);
            }
            search(edge + 1, remaining - 1, mask | (1u << edge), triangles + additional);
            for (const auto &triangle : affected[edge]) {
                if ((mask & triangle.both) != triangle.both) continue;
                update(edge, false);
                update(triangle.first, false);
                update(triangle.second, false);
            }
        }
    }
};

int main() {
    int vertices, edges, max_triangles;
    double cap;
    while (std::cin >> vertices >> edges >> max_triangles >> cap) {
        std::vector<int> capacity(edges);
        for (int &value : capacity) std::cin >> value;
        Replay replay(vertices, edges, max_triangles, capacity, cap);
        replay.search(0, edges, 0, 0);
        std::cout << replay.visited << ' ' << replay.pruned << ' ' << replay.surviving << ' ' << replay.capped
                  << ' ' << double(std::clock() - replay.start) / CLOCKS_PER_SEC << '\n';
    }
}
