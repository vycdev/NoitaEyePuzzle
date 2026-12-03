#include <algorithm>
#include <cstdint>
#include <cstring>
#include <vector>

namespace {

class Random {
public:
    explicit Random(uint64_t seed) : state(seed) {}

    unsigned below(unsigned bound) {
        const uint64_t limit = -uint64_t(bound) % bound;
        uint64_t word;
        do {
            state += UINT64_C(0x9E3779B97F4A7C15);
            word = (state ^ (state >> 30)) * UINT64_C(0xBF58476D1CE4E5B9);
            word = (word ^ (word >> 27)) * UINT64_C(0x94D049BB133111EB);
            word ^= word >> 31;
        } while (word < limit);
        return static_cast<unsigned>(word % bound);
    }

private:
    uint64_t state;
};

struct Cell {
    int index;
    int group;
    int left;
    int right;
    int fixed_neighbors;
};

}  // namespace

extern "C" int reassign(
    const uint8_t* original, const int16_t* body, const int16_t* group_id,
    const int16_t* group_blocks, int size, int groups, int blocks,
    int draws, int limit, uint64_t seed, uint8_t* output, uint64_t* attempts) {
    std::vector<std::vector<uint8_t>> values(groups);
    for (int i = 0; i < size; ++i) {
        if (group_id[i] >= 0) {
            values[group_id[i]].push_back(original[i]);
        }
    }

    std::vector<bool> active(groups, false);
    for (int group = 0; group < groups; ++group) {
        const auto& labels = values[group];
        if (!labels.empty()) {
            active[group] = std::any_of(labels.begin(), labels.end(),
                                        [&](uint8_t glyph) { return glyph != labels.front(); });
        }
    }
    const auto fixed = [&](int coord) {
        return group_id[coord] < 0 || !active[group_id[coord]];
    };

    std::vector<std::vector<Cell>> by_block(blocks);
    std::vector<std::vector<int>> by_group(blocks);
    for (int group = 0; group < groups; ++group) {
        if (active[group]) {
            by_group[group_blocks[group]].push_back(group);
        }
    }
    for (int i = 0; i < size; ++i) {
        if (fixed(i)) {
            continue;
        }
        const int group = group_id[i];
        const int block = group_blocks[group];
        const int left = i > 0 && body[i] == body[i - 1] ? i - 1 : -1;
        const int right = i + 1 < size && body[i] == body[i + 1] ? i + 1 : -1;
        if ((left >= 0 && !fixed(left) && group_blocks[group_id[left]] != block)
            || (right >= 0 && !fixed(right) && group_blocks[group_id[right]] != block)) {
            return -1;
        }
        by_block[block].push_back({i, group, left, right,
                                  int(left >= 0 && fixed(left)) + int(right >= 0 && fixed(right))});
    }
    for (auto& cells : by_block) {
        std::stable_sort(cells.begin(), cells.end(), [](const Cell& a, const Cell& b) {
            return a.fixed_neighbors > b.fixed_neighbors;
        });
    }

    Random random(seed);
    uint64_t epoch = 0;
    std::vector<uint64_t> assigned(size, 0);
    std::vector<int> remaining(groups, 0);
    for (int draw = 0; draw < draws; ++draw) {
        auto* current = output + size * draw;
        std::memcpy(current, original, size);
        for (int block = 0; block < blocks; ++block) {
            if (by_block[block].empty()) {
                continue;
            }
            bool valid = false;
            for (int trial = 0; trial < limit && !valid; ++trial) {
                ++epoch;
                ++*attempts;
                for (int group : by_group[block]) {
                    remaining[group] = values[group].size();
                }
                valid = true;
                for (const Cell& cell : by_block[block]) {
                    auto& labels = values[cell.group];
                    int& end = remaining[cell.group];
                    const int chosen = random.below(end);
                    const uint8_t glyph = labels[chosen];
                    --end;
                    std::swap(labels[chosen], labels[end]);
                    const auto conflict = [&](int neighbor) {
                        return neighbor >= 0 && (fixed(neighbor) || assigned[neighbor] == epoch)
                            && current[neighbor] == glyph;
                    };
                    if (conflict(cell.left) || conflict(cell.right)) {
                        valid = false;
                        break;
                    }
                    current[cell.index] = glyph;
                    assigned[cell.index] = epoch;
                }
            }
            if (!valid) {
                return (draw * blocks + block) + 1;
            }
        }
    }
    return 0;
}
