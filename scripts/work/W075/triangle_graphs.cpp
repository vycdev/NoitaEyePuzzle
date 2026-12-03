// Enumerate fixed-size simple chart graphs and test triangle capacity bounds.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <ranges>
#include <utility>
#include <vector>

int main() {
    int vertices, edge_count, max_triangles;
    double cap;
    while (std::cin >> vertices >> edge_count >> max_triangles >> cap) {
        std::vector<std::pair<int, int>> slots;
        for (int x = 0; x < vertices; ++x) {
            for (int y = x + 1; y < vertices; ++y) slots.emplace_back(x, y);
        }
        std::array<int, 9> available{};
        for (int i = 0, capacity; i < edge_count; ++i) {
            std::cin >> capacity;
            for (int t = 0; t <= std::min(capacity, vertices - 2); ++t) ++available[t];
        }
        const auto start = std::clock();
        std::uint64_t total = 0, triangle_fail = 0, capacity_fail = 0, passed = 0;
        int minimum_triangles = max_triangles + 100;
        const unsigned end = 1u << slots.size();
        bool capped = false;
        for (unsigned graph = (1u << edge_count) - 1; graph < end;) {
            if ((total & 8191) == 0 && double(std::clock() - start) / CLOCKS_PER_SEC >= cap) {
                capped = true;
                break;
            }
            ++total;
            std::array<unsigned, 8> neighbors{};
            for (unsigned bits = graph; bits; bits &= bits - 1) {
                auto [x, y] = slots[std::countr_zero(bits)];
                neighbors[x] |= 1u << y;
                neighbors[y] |= 1u << x;
            }
            std::array<int, 9> needed{};
            int incident = 0;
            for (unsigned bits = graph; bits; bits &= bits - 1) {
                auto [x, y] = slots[std::countr_zero(bits)];
                int triangles = std::popcount(neighbors[x] & neighbors[y]);
                incident += triangles;
                for (int t = 0; t <= triangles; ++t) ++needed[t];
            }
            minimum_triangles = std::min(minimum_triangles, incident / 3);
            if (incident > 3 * max_triangles) {
                ++triangle_fail;
            } else if (std::ranges::any_of(std::views::iota(0, vertices - 1), [&](int t) {
                return needed[t] > available[t];
            })) {
                ++capacity_fail;
            } else {
                ++passed;
                std::cout << "graph " << graph << '\n';
            }
            if (!graph) break;
            // Gosper's update to the next bit mask of the same population.
            unsigned low = graph & (0u - graph);
            unsigned next = graph + low;
            graph = next | (((next ^ graph) >> 2) / low);
        }
        std::cout << "total " << total << ' ' << triangle_fail << ' ' << capacity_fail << ' '
                  << passed << ' ' << minimum_triangles << ' ' << capped << ' '
                  << double(std::clock() - start) / CLOCKS_PER_SEC << '\n';
    }
}
