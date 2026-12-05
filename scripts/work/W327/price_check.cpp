#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <numeric>

constexpr int N = 83;
using Weight = std::int64_t;

int main() {
    int jobs = 0;
    if (!(std::cin >> jobs) || jobs < 1) {
        return 2;
    }
    for (int j = 0; j < jobs; ++j) {
        std::array<int, N> truth{};
        std::array<Weight, N> price{};
        std::array<std::array<Weight, N>, N> position{};
        std::array<Weight, 2> maximum{
            std::numeric_limits<Weight>::min(), std::numeric_limits<Weight>::min()
        };
        std::array<int, 2> counts{};
        Weight lambda = 0, claimed_three = 0, claimed_four = 0;
        int target = 0;
        std::cin >> lambda >> target >> claimed_three >> claimed_four;
        for (auto& owner : truth) {
            std::cin >> owner;
        }
        for (auto& p : price) {
            std::cin >> p;
        }
        for (int a = 0; a < N; ++a) {
            for (int b = a + 1; b < N; ++b) {
                std::cin >> position[a][b];
                position[a][b] += lambda * int(truth[a] == truth[b]);
            }
        }
        if (!std::cin || lambda < 0 || target < 0) {
            return 2;
        }
        for (int a = 0; a < N; ++a) {
            for (int b = a + 1; b < N; ++b) {
                for (int c = b + 1; c < N; ++c) {
                    const Weight triple = position[a][b] + position[a][c] + position[b][c]
                                          - price[a] - price[b] - price[c];
                    maximum[0] = std::max(maximum[0], triple);
                    ++counts[0];
                    for (int d = c + 1; d < N; ++d) {
                        const Weight quad = triple + position[a][d] + position[b][d]
                                            + position[c][d] - price[d];
                        maximum[1] = std::max(maximum[1], quad);
                        ++counts[1];
                    }
                }
            }
        }
        if (maximum[0] != claimed_three || maximum[1] != claimed_four) {
            return 1;
        }
        const Weight bound = std::accumulate(price.begin(), price.end(), Weight(0))
                             + 25 * maximum[0] + 2 * maximum[1] - lambda * target;
        std::cout << counts[0] << ' ' << counts[1] << ' ' << bound << '\n';
    }
}
