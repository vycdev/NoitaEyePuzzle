// Fast constructive covers over the entire verified lead-two menu.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <limits>
#include <random>
#include <vector>

using Mask = __uint128_t;
using Row = std::array<uint8_t, 6>;

struct Class {
    Mask labels;
    Row row;
};

int main(int argc, char** argv) {
    if (argc != 5 && argc != 6) {
        std::cerr << "usage: greedy catalog result seed cpu_seconds [target]\n";
        return 2;
    }
    const int target = argc == 6 ? std::stoi(argv[5]) : 27;
    const auto start = std::clock();
    const auto deadline = start + std::stod(argv[4]) * CLOCKS_PER_SEC;
    std::ifstream input(argv[1], std::ios::binary);
    assert(input);
    std::vector<Class> catalog;
    std::array<std::vector<size_t>, 83> incidence;
    for (Row row; input.read(reinterpret_cast<char*>(row.data()), row.size());) {
        Mask mask = 0;
        int n = row[0];
        assert(1 <= n && n <= 5);
        for (int i = 1; i <= n; ++i) {
            assert(row[i] < 83 && !(mask & (Mask{1} << row[i])));
            mask |= Mask{1} << row[i];
            incidence[row[i]].push_back(catalog.size());
        }
        catalog.push_back({mask, row});
    }
    assert(input.eof() && input.gcount() == 0);
    std::mt19937 rng(std::stoul(argv[3]));
    std::array<int, 83> order{};
    for (int i = 0; i < 83; ++i) order[i] = i;
    const Mask full = (Mask{1} << 83) - 1;
    std::vector<size_t> best;
    int attempts = 0;
    for (; attempts < 8 && std::clock() < deadline; ++attempts) {
        std::shuffle(order.begin(), order.end(), rng);
        Mask remaining = full;
        std::vector<size_t> used;
        while (remaining && std::clock() < deadline) {
            std::array<int, 83> support{};
            for (const auto& entry : catalog) {
                if (entry.row[0] > 1 && (entry.labels & remaining) == entry.labels) {
                    for (int i = 1; i <= entry.row[0]; ++i) ++support[entry.row[i]];
                }
            }
            int pivot = -1;
            for (int a : order) {
                if ((remaining & (Mask{1} << a)) && (pivot < 0 || support[a] < support[pivot])) {
                    pivot = a;
                }
            }
            assert(pivot >= 0);
            size_t choice = catalog.size();
            int capacity = 0;
            double top = -1;
            for (size_t j : incidence[pivot]) {
                const auto& c = catalog[j];
                if ((c.labels & remaining) != c.labels || c.row[0] < capacity) continue;
                double rare = 0;
                for (int i = 1; i <= c.row[0]; ++i) rare += 1.0 / (1.0 + support[c.row[i]]);
                if (attempts > 0) rare *= (1.0 + (rng() % 1000) * 0.0002);
                if (c.row[0] > capacity || rare > top) {
                    choice = j;
                    capacity = c.row[0];
                    top = rare;
                }
            }
            assert(choice < catalog.size());
            used.push_back(choice);
            remaining ^= catalog[choice].labels;
        }
        if (!remaining && (best.empty() || used.size() < best.size())) best = used;
        if (!best.empty() && best.size() <= static_cast<size_t>(target)) {
            ++attempts;
            break;
        }
    }
    std::ofstream out(argv[2]);
    assert(out);
    out << best.size() << '\n';
    for (size_t item : best) {
        const auto& bag = catalog[item].row;
        out << int(bag[0]);
        for (int i = 1; i <= bag[0]; ++i) out << ' ' << int(bag[i]);
        out << '\n';
    }
    std::cout << "attempts=" << attempts << " best_bags=" << best.size()
              << " cpu=" << double(std::clock() - start) / CLOCKS_PER_SEC << '\n';
}
