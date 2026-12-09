// Exhaust the shared-core repertoire in a fixed radius-two parameter ball.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <tuple>
#include <vector>

namespace {
using Mask = __uint128_t;

int popcount(Mask bits) {
    return __builtin_popcountll(static_cast<std::uint64_t>(bits))
        + __builtin_popcountll(static_cast<std::uint64_t>(bits >> 64));
}

struct Problem {
    int prime, variables, form_count;
    std::vector<std::vector<int>> slopes;
    std::vector<int> initial, base;

    void read() {
        std::cin >> prime >> variables >> form_count;
        assert(prime >= 3 && prime <= 83 && variables > 1 && form_count > 0);
        initial.resize(variables);
        slopes.assign(form_count, std::vector<int>(variables));
        base.resize(form_count);
        for (auto& coefficient : initial) std::cin >> coefficient;
        for (int i = 0; i < form_count; ++i) {
            int terms;
            std::cin >> terms;
            for (int t = 0; t < terms; ++t) {
                int variable, coefficient;
                std::cin >> variable >> coefficient;
                slopes[i][variable] = coefficient;
                base[i] = (base[i] + initial[variable] * coefficient) % prime;
            }
        }
        assert(std::cin.good());
    }
};

struct Best {
    int count, i = -1, j = -1, a = 0, b = 0;
    long long assessed = 0, invariant_skips = 0;
    bool complete = true;

    void consider(int size, int first, int second, int da, int db) {
        if (size >= count) return;
        count = size;
        i = first;
        j = second;
        a = da;
        b = db;
    }
};

int slope(const Problem& problem, int action, int variable) {
    return variable < 0 ? 0 : problem.slopes[action][variable];
}

void bit_groups(const Problem& problem, int i, int j, Best& best) {
    std::map<std::pair<int, int>, Mask> grouped;
    for (int k = 0; k < problem.form_count; ++k)
        grouped[{slope(problem, k, i), slope(problem, k, j)}] |= Mask(1) << problem.base[k];
    const Mask invariant = grouped[{0, 0}];
    const int prime = problem.prime, width_a = i < 0 ? 2 : prime, width_b = j < 0 ? 2 : prime;
    if (popcount(invariant) >= best.count) {
        best.invariant_skips += static_cast<long long>(width_a - 1) * (width_b - 1);
        return;
    }
    grouped.erase({0, 0});
    std::vector<std::pair<std::pair<int, int>, Mask>> groups(grouped.begin(), grouped.end());
    std::stable_sort(groups.begin(), groups.end(), [](const auto& a, const auto& b) {
        return popcount(a.second) > popcount(b.second);
    });
    const Mask legal = (Mask(1) << prime) - 1;
    for (int a = 1; a < width_a; ++a) {
        for (int b = 1; b < width_b; ++b) {
            Mask used = invariant;
            for (const auto& [coefficients, points] : groups) {
                const int shift = (coefficients.first * a + coefficients.second * b) % prime;
                used |= ((points << shift) | (points >> (prime - shift))) & legal;
                if (popcount(used) >= best.count) break;
            }
            best.consider(popcount(used), i, j, i < 0 ? 0 : a, j < 0 ? 0 : b);
            ++best.assessed;
        }
    }
}

void histogram(const Problem& problem, int i, int j, Best& best) {
    const int prime = problem.prime, width_a = i < 0 ? 2 : prime, width_b = j < 0 ? 2 : prime;
    std::vector<int> x(problem.form_count), y(problem.form_count);
    for (int k = 0; k < problem.form_count; ++k) {
        x[k] = slope(problem, k, i);
        y[k] = slope(problem, k, j);
    }
    std::vector<int> at_b(problem.form_count), seen(prime);
    int stamp = 0;
    for (int b = width_b - 1; b >= 1; --b) {
        for (int k = 0; k < problem.form_count; ++k)
            at_b[k] = (problem.base[k] + y[k] * b) % prime;
        for (int a = width_a - 1; a >= 1; --a) {
            ++stamp;
            int occupied = 0;
            for (int k = problem.form_count - 1; k >= 0; --k) {
                const int residue = (at_b[k] + x[k] * a) % prime;
                if (seen[residue] == stamp) continue;
                seen[residue] = stamp;
                if (++occupied >= best.count) break;
            }
            best.consider(occupied, i, j, i < 0 ? 0 : a, j < 0 ? 0 : b);
            ++best.assessed;
        }
    }
}
}

int main(int argc, char **argv) {
    assert(argc == 3);
    const bool independent = std::string(argv[1]) == "histogram";
    const double seconds = std::stod(argv[2]);
    const auto began = std::clock();
    auto cpu = [&]() { return double(std::clock() - began) / CLOCKS_PER_SEC; };
    Problem problem;
    problem.read();
    Mask original = 0;
    for (int current : problem.base) original |= Mask(1) << current;
    Best result{popcount(original)};
    std::vector<std::pair<int, int>> supports;
    for (int i = 0; i < problem.variables; ++i) {
        supports.emplace_back(i, -1);
        for (int j = 0; j < i; ++j) supports.emplace_back(i, j);
    }
    if (independent) std::reverse(supports.begin(), supports.end());
    for (auto [i, j] : supports) {
        if (cpu() >= seconds) {
            result.complete = false;
            break;
        }
        if (independent) histogram(problem, i, j, result);
        else bit_groups(problem, i, j, result);
    }
    std::cout << result.complete << " " << result.count << " " << result.i << " " << result.j << " "
              << result.a << " " << result.b << " " << result.assessed << " " << result.invariant_skips
              << " " << cpu() << "\n";
}
