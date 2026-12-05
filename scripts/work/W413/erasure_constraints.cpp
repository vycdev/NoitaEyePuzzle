// Emit the lower bounds for every phase triple, reusing the checked local bound.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <vector>

constexpr int phase_count = 34;
using Bits = unsigned __int128;
using Columns = std::array<Bits, phase_count>;
using Shapes = std::vector<std::array<int, 3>>;

Shapes shapes();
int local_bound(const std::array<int, 3>& phases, const Columns& columns,
                const std::array<int, phase_count>& unary, int width, const Shapes& distances);

int cardinality(Bits observed) {
    return __builtin_popcountll(static_cast<std::uint64_t>(observed))
         + __builtin_popcountll(static_cast<std::uint64_t>(observed >> 64));
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) {
            throw std::runtime_error("expected cpu_cap");
        }
        const auto started = std::clock();
        const auto stop = started + static_cast<std::clock_t>(std::stoi(argv[1])) * CLOCKS_PER_SEC;
        const auto distances = shapes();
        int tickets;
        if (!(std::cin >> tickets)) {
            throw std::runtime_error("missing ticket count");
        }
        int completed = 0;
        for (int ticket = 0; ticket < tickets; ++ticket) {
            if (std::clock() >= stop) {
                break;
            }
            int width;
            std::cin >> width;
            Columns columns{};
            std::array<int, phase_count> unary{};
            for (int p = 0; p < phase_count; ++p) {
                std::uint64_t low, high;
                if (!(std::cin >> low >> high)) {
                    throw std::runtime_error("missing phase support");
                }
                columns[p] = (static_cast<Bits>(high) << 64) | low;
                unary[p] = std::max(0, cardinality(columns[p]) - width);
            }
            std::cout << "case " << ticket << '\n';
            for (auto bound : unary) {
                std::cout << bound << ' ';
            }
            std::cout << '\n';
            for (int i = 0; i < phase_count; ++i) {
                for (int j = i + 1; j < phase_count; ++j) {
                    for (int k = j + 1; k < phase_count; ++k) {
                        auto bound = local_bound({i, j, k}, columns, unary, width, distances);
                        if (bound > unary[i] + unary[j] + unary[k]) {
                            std::cout << i << ' ' << j << ' ' << k << ' ' << bound << '\n';
                        }
                    }
                }
            }
            ++completed;
        }
        std::cout << "done " << completed << " cpu "
                  << static_cast<double>(std::clock() - started) / CLOCKS_PER_SEC << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
