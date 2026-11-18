// W4 rows for the synthetic Noita card puzzle. The order matches step 1321.
#pragma once

#include <algorithm>
#include <array>
#include <chrono>
#include <numeric>
#include <vector>

template <class Consume>
void for_each_w4_move(int n, Consume consume) {
    std::vector<int> identity(n);
    std::iota(identity.begin(), identity.end(), 0);
    consume(identity, identity);
    for (int u = 0; u < n; ++u) {
        for (int v = u + 1; v < n; ++v) {
            auto swap = identity;
            std::swap(swap[u], swap[v]);
            consume(swap, swap);
        }
    }
    for (int u = 0; u < n; ++u) {
        for (int v = u + 1; v < n; ++v) {
            for (int w = v + 1; w < n; ++w) {
                auto forward = identity, backward = identity;
                forward[u] = v; forward[v] = w; forward[w] = u;
                backward[u] = w; backward[w] = v; backward[v] = u;
                consume(forward, backward);
                consume(backward, forward);
            }
        }
    }
    for (int u = 0; u < n; ++u) {
        for (int v = u + 1; v < n; ++v) {
            for (int w = v + 1; w < n; ++w) {
                for (int z = w + 1; z < n; ++z) {
                    const std::array<int, 4> sites{u, v, w, z};
                    auto targets = sites;
                    do {
                        bool fixed = false;
                        for (size_t i = 0; i < sites.size(); ++i) fixed |= sites[i] == targets[i];
                        if (fixed) continue;
                        auto row = identity, inverse = identity;
                        for (size_t i = 0; i < sites.size(); ++i) {
                            row[sites[i]] = targets[i];
                            inverse[targets[i]] = sites[i];
                        }
                        consume(row, inverse);
                    } while (std::next_permutation(targets.begin(), targets.end()));
                }
            }
        }
    }
}

struct W4Clock {
    using Clock = std::chrono::steady_clock;
    double* seconds;
    Clock::time_point begin;

    explicit W4Clock(double* total) : seconds(total) {
        if (seconds) begin = Clock::now();
    }

    ~W4Clock() {
        if (seconds) *seconds += std::chrono::duration<double>(Clock::now() - begin).count();
    }
};
