// Independent exact check of each native square decision by four-step composition.
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

using Image = std::array<int, 83>;

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    std::ifstream catalog(argv[1], std::ios::binary);
    if (!catalog) return 2;
    std::clock_t start = std::clock();
    int labels, left, right, count, forced;
    double seconds;
    if (!(std::cin >> labels >> left >> right >> count >> seconds >> forced)) return 2;
    assert(labels >= 1 && labels <= 83 && count <= 18);
    for (int i = 0, x, y; i < count; ++i) std::cin >> x >> y;
    const int choices = 2 * count;
    std::vector<Image> arrow(choices);
    for (auto &row : arrow) row.fill(-1);
    for (int i = 0; i < count; ++i) {
        int length;
        std::cin >> length;
        for (int j = 0, x, y; j < length; ++j) {
            std::cin >> x >> y;
            arrow[2 * i][x] = y;
            arrow[2 * i + 1][y] = x;
        }
    }
    std::vector<Image> two(choices * choices);
    for (int a = 0; a < choices; ++a) {
        for (int b = 0; b < choices; ++b) {
            auto &compose = two[a * choices + b];
            for (int x = 0; x < labels; ++x) {
                int y = arrow[a][x];
                compose[x] = y < 0 ? -1 : arrow[b][y];
            }
        }
    }
    auto closes = [&](int a, int b, int c, int d) {
        const auto &first = two[a * choices + b];
        const auto &second = two[c * choices + d];
        for (int x = 0; x < labels; ++x) {
            if (first[x] < 0) continue;
            int y = second[first[x]];
            if (y >= 0 && y != x) return false;
        }
        return true;
    };
    std::uint64_t cases = 0, viable = 0;
    for (int a = 0; a < choices; ++a) {
        for (int b = 0; b < choices; ++b) {
            if (a / 2 == b / 2) continue;
            for (int c = a; c < choices; ++c) {
                if (c / 2 == a / 2 || c / 2 == b / 2) continue;
                for (int d = 0; d < choices; ++d) {
                    if (d / 2 == a / 2 || d / 2 == b / 2 || d / 2 == c / 2) continue;
                    bool allowed = closes(a, b ^ 1, d, c ^ 1) && closes(b ^ 1, d, c ^ 1, a) &&
                                   closes(d, c ^ 1, a, b ^ 1) && closes(c ^ 1, a, b ^ 1, d);
                    int recorded = catalog.get();
                    if (recorded != int(allowed)) {
                        std::cerr << "catalog mismatch at " << cases << ": "
                                  << a << ',' << b << ',' << c << ',' << d << '\n';
                        return 1;
                    }
                    ++cases;
                    viable += allowed;
                }
            }
        }
    }
    if (catalog.get() != std::char_traits<char>::eof()) return 1;
    std::cout << "{\"cases\":" << cases << ",\"viable\":" << viable << ",\"cpu_s\":"
              << double(std::clock() - start) / CLOCKS_PER_SEC << "}\n";
}
