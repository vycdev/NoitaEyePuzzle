// Literal nine-track equality and lexicographic assignment at fixed width.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <limits>
#include <string>
#include <string_view>
#include <vector>

namespace {
constexpr int tracks = 9;
constexpr int width = 25;
constexpr int opening = 24;
constexpr int fixed_scale = tracks + 1;
constexpr int imperfect_scale = (tracks * width + 1) * fixed_scale;
using Mapping = std::array<int, tracks>;
using Costs = std::array<Mapping, tracks>;
using Bodies = std::array<std::string, tracks>;
using Rows = std::array<std::string_view, tracks>;

struct Block {
    Rows rows;
    Rows sorted;
    int distinct;
};

struct Pair {
    int left;
    int right;
    int left_distinct;
    int right_distinct;
    bool sorted_equal;
    int whole;
    int edits;
    int moved;
    Mapping mapping;

    bool exact() const { return sorted_equal && left_distinct >= 7 && moved >= 3; }
    bool raw_near() const { return whole >= 8 && edits <= 2; }
    bool near() const {
        return raw_near() && left_distinct >= 7 && right_distinct >= 7 && moved >= 3;
    }
};

// Shortest augmenting paths for square minimum-cost bipartite assignment.
Mapping assign(const Costs& costs) {
    std::array<int, tracks + 1> source_price{}, target_price{}, owner{}, previous{};
    for (int source = 1; source <= tracks; ++source) {
        owner[0] = source;
        std::array<int, tracks + 1> slack;
        slack.fill(std::numeric_limits<int>::max());
        std::array<bool, tracks + 1> used{};
        int target = 0;
        do {
            used[target] = true;
            const int current = owner[target];
            int delta = std::numeric_limits<int>::max();
            int next = 0;
            for (int candidate = 1; candidate <= tracks; ++candidate) {
                if (used[candidate]) {
                    continue;
                }
                const int reduced = costs[current - 1][candidate - 1]
                                    - source_price[current] - target_price[candidate];
                if (reduced < slack[candidate]) {
                    slack[candidate] = reduced;
                    previous[candidate] = target;
                }
                if (slack[candidate] < delta) {
                    delta = slack[candidate];
                    next = candidate;
                }
            }
            for (int column = 0; column <= tracks; ++column) {
                if (used[column]) {
                    source_price[owner[column]] += delta;
                    target_price[column] -= delta;
                } else {
                    slack[column] -= delta;
                }
            }
            target = next;
        } while (owner[target] != 0);
        do {
            const int parent = previous[target];
            owner[target] = owner[parent];
            target = parent;
        } while (target != 0);
    }
    Mapping mapping{};
    for (int target = 1; target <= tracks; ++target) {
        mapping[owner[target] - 1] = target - 1;
    }
    return mapping;
}

Block block(const Bodies& bodies, int start) {
    Rows rows;
    for (int track = 0; track < tracks; ++track) {
        rows[track] = std::string_view(bodies[track]).substr(start, width);
    }
    Rows sorted = rows;
    std::sort(sorted.begin(), sorted.end());
    int distinct = 1;
    for (int row = 1; row < tracks; ++row) {
        distinct += sorted[row] != sorted[row - 1];
    }
    return {rows, sorted, distinct};
}

Pair compare(int s, int t, const Block& left, const Block& right) {
    Costs hamming{}, costs{};
    for (int i = 0; i < tracks; ++i) {
        for (int j = 0; j < tracks; ++j) {
            int edits = 0;
            for (int column = 0; column < width; ++column) {
                edits += left.rows[i][column] != right.rows[j][column];
            }
            hamming[i][j] = edits;
            costs[i][j] = imperfect_scale * (edits != 0) + fixed_scale * edits + (i == j);
        }
    }
    const Mapping mapping = assign(costs);
    Pair result{s, t, left.distinct, right.distinct, left.sorted == right.sorted, 0, 0, 0, mapping};
    for (int i = 0; i < tracks; ++i) {
        const int j = mapping[i];
        result.whole += hamming[i][j] == 0;
        result.edits += hamming[i][j];
        result.moved += i != j;
    }
    assert(result.sorted_equal == (result.whole == tracks));
    return result;
}

void emit(const Pair& pair) {
    std::cout << "P " << pair.left << ' ' << pair.right << ' ' << pair.left_distinct << ' '
              << pair.right_distinct << ' ' << pair.sorted_equal << ' ' << pair.whole << ' '
              << pair.edits << ' ' << pair.moved;
    for (const int destination : pair.mapping) {
        std::cout << ' ' << destination;
    }
    std::cout << '\n';
}

void scan(const Bodies& bodies, const std::array<bool, 200>& atlas,
          bool emit_all, int nominated_left, int nominated_right) {
    int end = static_cast<int>(bodies.front().size());
    for (const auto& body : bodies) {
        end = std::min(end, static_cast<int>(body.size()));
    }
    assert(end - width < static_cast<int>(atlas.size()));
    std::vector<Block> blocks;
    for (int start = opening; start <= end - width; ++start) {
        blocks.push_back(block(bodies, start));
    }
    std::array<std::array<int, 6>, 2> totals{};
    for (int s = opening; s <= end - width; ++s) {
        for (int t = s + 1; t <= end - width; ++t) {
            const Pair pair = compare(s, t, blocks[s - opening], blocks[t - opening]);
            auto& counts = totals[atlas[t - s] ? 0 : 1];
            ++counts[0];
            counts[1] += pair.sorted_equal;
            counts[2] += pair.exact();
            counts[3] += pair.raw_near();
            counts[4] += pair.near();
            counts[5] += pair.near() && pair.whole == 8;
            if (emit_all || pair.sorted_equal || pair.raw_near()
                || (s == nominated_left && t == nominated_right)) {
                emit(pair);
            }
        }
    }
    std::cout << "S";
    for (const auto& arm : totals) {
        for (int count : arm) {
            std::cout << ' ' << count;
        }
    }
    std::cout << '\n';
}
}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    std::array<bool, 200> atlas{};
    int lag_count;
    if (!(std::cin >> lag_count)) {
        return 1;
    }
    for (int k = 0; k < lag_count; ++k) {
        int lag;
        std::cin >> lag;
        atlas.at(lag) = true;
    }
    int packet_count;
    std::cin >> packet_count;
    for (int index = 0; index < packet_count; ++index) {
        int emit_all, left, right;
        std::cin >> emit_all >> left >> right;
        Bodies bodies;
        for (auto& body : bodies) {
            int size;
            std::cin >> size;
            assert(size >= opening + width);
            body.resize(size);
            for (char& cell : body) {
                int label;
                std::cin >> label;
                assert(0 <= label && label < 83);
                cell = static_cast<char>(label);
            }
        }
        if (!std::cin || !(emit_all == 0 || emit_all == 1)) {
            return 1;
        }
        scan(bodies, atlas, emit_all, left, right);
    }
}
