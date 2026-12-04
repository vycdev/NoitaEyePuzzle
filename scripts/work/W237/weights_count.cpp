#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

constexpr int kMaxConditions = 64;
using Weights = std::array<std::int64_t, kMaxConditions>;

bool qualifies(const Weights& sums, const Weights& minimum, int conditions) {
    for (int c = 0; c < conditions; ++c) {
        if (sums[c] < minimum[c]) {
            return false;
        }
    }
    return true;
}

std::uint64_t direct(const std::vector<Weights>& rows, const Weights& minimum,
                     int conditions, int index, int need, Weights& sum) {
    if (need == 0) {
        return qualifies(sum, minimum, conditions);
    }
    std::uint64_t count = 0;
    for (int next = index; next + need <= static_cast<int>(rows.size()); ++next) {
        for (int c = 0; c < conditions; ++c) {
            sum[c] += rows[next][c];
        }
        count += direct(rows, minimum, conditions, next + 1, need - 1, sum);
        for (int c = 0; c < conditions; ++c) {
            sum[c] -= rows[next][c];
        }
    }
    return count;
}

std::vector<std::vector<Weights>> half(const std::vector<Weights>& rows, int begin,
                                       int length, int conditions) {
    std::vector<std::vector<Weights>> grouped(length + 1);
    const unsigned limit = 1u << length;
    for (unsigned mask = 0; mask < limit; ++mask) {
        Weights sum{};
        for (unsigned remaining = mask; remaining; remaining &= remaining - 1) {
            const int label = begin + std::countr_zero(remaining);
            for (int c = 0; c < conditions; ++c) {
                sum[c] += rows[label][c];
            }
        }
        grouped[std::popcount(mask)].push_back(sum);
    }
    return grouped;
}

std::uint64_t split(const std::vector<Weights>& rows, const Weights& minimum, int conditions, int need) {
    const int pivot = rows.size() / 2;
    const auto left = half(rows, 0, pivot, conditions);
    const auto right = half(rows, pivot, rows.size() - pivot, conditions);
    std::uint64_t count = 0;
    for (int width = 0; width < static_cast<int>(left.size()); ++width) {
        const int right_width = need - width;
        if (right_width < 0 || right_width >= static_cast<int>(right.size())) {
            continue;
        }
        for (const auto& a : left[width]) {
            Weights required{};
            for (int c = 0; c < conditions; ++c) {
                required[c] = minimum[c] - a[c];
            }
            for (const auto& b : right[right_width]) {
                count += qualifies(b, required, conditions);
            }
        }
    }
    return count;
}

int main() {
    int labels, conditions, need;
    std::cin >> labels >> conditions >> need;
    if (labels < need || labels > 28 || conditions < 1 || conditions > kMaxConditions) {
        throw std::invalid_argument("out-of-range menu size");
    }
    Weights minimum{};
    for (int c = 0; c < conditions; ++c) {
        std::cin >> minimum[c];
    }
    std::vector<Weights> rows(labels);
    for (auto& row : rows) {
        for (int c = 0; c < conditions; ++c) {
            std::cin >> row[c];
        }
    }
    if (!std::cin) {
        throw std::invalid_argument("incomplete menu");
    }
    Weights sum{};
    std::cout << direct(rows, minimum, conditions, 0, need, sum) << ' '
              << split(rows, minimum, conditions, need) << '\n';
}
