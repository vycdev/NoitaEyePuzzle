// Count distinct cyclic shapes independently with gap and anchored-distance keys.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <iterator>
#include <string>
#include <vector>

namespace {

using Key = std::uint64_t;
using Tuple = std::array<int, 7>;
using Rows = std::vector<std::vector<int>>;

Key from_gaps(const Tuple& positions, int width, int modulus) {
    std::array<int, 7> gaps;
    for (int i = 0; i + 1 < width; ++i) {
        gaps[i] = positions[i + 1] - positions[i];
    }
    gaps[width - 1] = positions[0] + modulus - positions[width - 1];
    const int first = *std::min_element(gaps.begin(), gaps.begin() + width);
    Key best = UINT64_MAX;
    for (int i = 0; i < width; ++i) {
        if (gaps[i] != first) {
            continue;
        }
        Key value = 0;
        for (int j = 0; j < width; ++j) {
            value = (value << 7) + gaps[(i + j) % width];
        }
        best = std::min(best, value);
    }
    return best;
}

Key from_distances(const Tuple& positions, int width, int modulus) {
    Key best = UINT64_MAX;
    for (int anchor = 0; anchor < width; ++anchor) {
        Key value = 0;
        // Walk members in their order of increasing positive distance from the anchor.
        for (int i = anchor + 1; i < width; ++i) {
            value = (value << 7) + (positions[i] - positions[anchor]);
        }
        for (int i = 0; i < anchor; ++i) {
            value = (value << 7) + (positions[i] + modulus - positions[anchor]);
        }
        best = std::min(best, value);
    }
    return best;
}

using Encode = Key (*)(const Tuple&, int, int);

void enumerate(const std::vector<int>& row, int width, int modulus, Encode encode,
               int next, int filled, Tuple& positions, std::vector<Key>& keys) {
    if (filled == width) {
        keys.push_back(encode(positions, width, modulus));
        return;
    }
    const int last = static_cast<int>(row.size()) - width + filled;
    for (int i = next; i <= last; ++i) {
        positions[filled] = row[i];
        enumerate(row, width, modulus, encode, i + 1, filled + 1, positions, keys);
    }
}

std::vector<Key> shapes(const Rows& panel, int k, int modulus, Encode encode) {
    std::vector<Key> codes;
    Tuple positions;
    for (const auto& row : panel) {
        enumerate(row, k, modulus, encode, 0, 0, positions, codes);
    }
    std::sort(codes.begin(), codes.end());
    codes.erase(std::unique(codes.begin(), codes.end()), codes.end());
    return codes;
}

std::size_t pair_count(const std::vector<Key>& left, const std::vector<Key>& right) {
    std::size_t matches = 0;
    auto a = left.begin();
    auto b = right.begin();
    while (a != left.end() && b != right.end()) {
        if (*a < *b) {
            ++a;
        } else if (*b < *a) {
            ++b;
        } else {
            ++a;
            ++b;
            ++matches;
        }
    }
    return left.size() + right.size() - matches;
}

void report(const std::vector<Rows>& packets, int modulus, Encode encode) {
    for (int width = 3; width <= 7; ++width) {
        std::vector<std::vector<Key>> banks;
        std::vector<Key> joint;
        for (const auto& panel : packets) {
            banks.push_back(shapes(panel, width, modulus, encode));
            std::cout << banks.back().size() << ' ';
            std::vector<Key> merged;
            merged.reserve(joint.size() + banks.back().size());
            std::set_union(joint.begin(), joint.end(), banks.back().begin(), banks.back().end(), std::back_inserter(merged));
            joint.swap(merged);
        }
        for (std::size_t i = 0; i < banks.size(); ++i) {
            for (std::size_t j = i + 1; j < banks.size(); ++j) {
                std::cout << pair_count(banks[i], banks[j]) << ' ';
            }
        }
        std::cout << joint.size() << '\n';
    }
}

}  // namespace

int main(int argc, char** argv) {
    if (argc != 2) {
        return 2;
    }
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    const auto encode = std::string(argv[1]) == "gap" ? from_gaps : from_distances;
    int total;
    if (!(std::cin >> total) || total < 1) {
        return 3;
    }
    for (int packet = 0; packet < total; ++packet) {
        int modulus, panels;
        std::cin >> modulus >> panels;
        std::vector<Rows> group(panels);
        for (auto& panel : group) {
            int rows;
            std::cin >> rows;
            panel.resize(rows);
            for (auto& row : panel) {
                int size;
                std::cin >> size;
                row.resize(size);
                for (auto& value : row) {
                    std::cin >> value;
                }
            }
        }
        report(group, modulus, encode);
    }
}
