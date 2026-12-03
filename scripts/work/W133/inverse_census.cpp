// Independently enumerate each tail by physically moving cards. Join the path
// lists by a shared injective extension of the chart learned on the prefixes.
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <vector>

namespace {
constexpr int q = 83;
constexpr int prefix = 20;
constexpr int tail = 12;
constexpr int action_count = 4;
using Deck = std::array<std::uint8_t, q>;
using Index = std::array<int, q>;
using Permutations = std::array<Deck, action_count>;

struct Cap {};

class Budget {
    std::clock_t start = std::clock();
    std::uint64_t nodes = 0;
public:
    void visit() {
        if ((++nodes & 4095) == 0 && std::clock() - start >= 60 * CLOCKS_PER_SEC) {
            throw Cap{};
        }
    }
};

struct Path {
    std::array<std::uint8_t, tail> actions{};
    std::array<std::uint8_t, tail> coordinates{};
};

struct Window {
    int reset;
    std::array<int, prefix> prefix_actions;
    std::array<int, prefix + tail> emissions;
    Index new_name_positions;

    void read(const Index& names) {
        std::cin >> reset;
        for (auto& action : prefix_actions) std::cin >> action;
        for (auto& name : emissions) std::cin >> name;
        new_name_positions.fill(-1);
        for (int t = 0; t < tail; ++t) {
            const int name = emissions[prefix + t];
            if (names.at(name) == -1 && new_name_positions[name] == -1) new_name_positions[name] = t;
        }
    }
};

Deck moved(const Deck& old, const Deck& permutation) {
    Deck result{};
    for (int position = 0; position < q; ++position) result[permutation[position]] = old[position];
    return result;
}

void enumerate(const Deck& deck, const Window& window, const Permutations& moves,
               Index& coords, Index& names, int t, Path& path,
               std::vector<Path>& paths, Budget& budget) {
    budget.visit();
    if (t == tail) {
        paths.push_back(path);
        return;
    }
    const int name = window.emissions[prefix + t];
    for (int action = 0; action < action_count; ++action) {
        const auto next = moved(deck, moves[action]);
        const int coordinate = next[0];
        const bool new_name = coords[name] == -1;
        if (new_name ? names[coordinate] != -1 : coords[name] != coordinate) continue;
        if (new_name) {
            coords[name] = coordinate;
            names[coordinate] = name;
        }
        path.actions[t] = action;
        path.coordinates[t] = coordinate;
        enumerate(next, window, moves, coords, names, t + 1, path, paths, budget);
        if (new_name) {
            coords[name] = -1;
            names[coordinate] = -1;
        }
    }
}

std::vector<Path> paths_for(const Window& window, const Permutations& moves, Index coords, Index names,
                            Budget& budget) {
    Deck deck{};
    for (int position = 0; position < q; ++position) deck[position] = (position + window.reset) % q;
    for (int t = 0; t < prefix; ++t) {
        deck = moved(deck, moves[window.prefix_actions[t]]);
        if (coords[window.emissions[t]] != deck[0]) throw std::logic_error("prefix replay");
    }
    Path path;
    std::vector<Path> paths;
    enumerate(deck, window, moves, coords, names, 0, path, paths, budget);
    return paths;
}

struct Summary {
    std::uint64_t count = 0;
    std::array<unsigned, tail> left{};
    std::array<unsigned, tail> right{};

    void include(const Path& a, const Path* b) {
        ++count;
        for (int t = 0; t < tail; ++t) {
            left[t] |= 1U << a.actions[t];
            if (b) right[t] |= 1U << b->actions[t];
        }
    }

    void write(bool both) const {
        std::cout << count;
        for (const auto mask : left) std::cout << ' ' << mask;
        if (both) for (const auto mask : right) std::cout << ' ' << mask;
        std::cout << '\n';
    }
};

std::string alignment_key(const Window& window, const Path& path, const std::vector<int>& shared) {
    std::string key;
    for (const int name : shared) key.push_back(static_cast<char>(path.coordinates[window.new_name_positions[name]]));
    return key;
}

Summary join(const Window& left, const Window& right, const std::vector<Path>& left_paths,
             const std::vector<Path>& right_paths, Budget& budget) {
    std::vector<int> shared;
    for (int name = 0; name < q; ++name) {
        if (left.new_name_positions[name] >= 0 && right.new_name_positions[name] >= 0) shared.push_back(name);
    }
    std::unordered_map<std::string, std::vector<std::size_t>> right_index;
    for (std::size_t i = 0; i < right_paths.size(); ++i) {
        budget.visit();
        right_index[alignment_key(right, right_paths[i], shared)].push_back(i);
    }
    Summary summary;
    for (const auto& a : left_paths) {
        budget.visit();
        const auto match = right_index.find(alignment_key(left, a, shared));
        if (match == right_index.end()) continue;
        Index occupied;
        occupied.fill(-1);
        for (int name = 0; name < q; ++name) {
            const int t = left.new_name_positions[name];
            if (t >= 0) occupied[a.coordinates[t]] = name;
        }
        for (const std::size_t i : match->second) {
            budget.visit();
            const auto& b = right_paths[i];
            bool valid = true;
            for (int name = 0; name < q; ++name) {
                const int t = right.new_name_positions[name];
                if (t < 0) continue;
                const int other = occupied[b.coordinates[t]];
                if (other != -1 && other != name) {
                    valid = false;
                    break;
                }
            }
            if (valid) summary.include(a, &b);
        }
    }
    return summary;
}
}  // namespace

int main() {
    int field;
    while (std::cin >> field) {
        if (field != q) throw std::logic_error("field");
        Budget budget;
        std::array<int, action_count> slopes, selectors;
        for (auto& value : slopes) std::cin >> value;
        for (auto& value : selectors) std::cin >> value;
        Permutations moves;
        for (int j = 0; j < action_count; ++j) {
            for (int x = 0; x < q; ++x) moves[j][x] = (slopes[j] * (x - selectors[j] + q)) % q;
        }
        Index coords, names;
        coords.fill(-1);
        names.fill(-1);
        int known;
        std::cin >> known;
        for (int i = 0; i < known; ++i) {
            int name, coordinate;
            std::cin >> name >> coordinate;
            if (names.at(coordinate) >= 0 || coords.at(name) >= 0) throw std::logic_error("chart");
            coords[name] = coordinate;
            names[coordinate] = name;
        }
        Window left, right;
        left.read(coords);
        right.read(coords);
        try {
            const auto a = paths_for(left, moves, coords, names, budget);
            const auto b = paths_for(right, moves, coords, names, budget);
            Summary local_left, local_right;
            for (const auto& path : a) local_left.include(path, nullptr);
            for (const auto& path : b) local_right.include(path, nullptr);
            const auto both = join(left, right, a, b, budget);
            local_left.write(false);
            local_right.write(false);
            both.write(true);
        } catch (const Cap&) {
            std::cout << "CAP\nCAP\nCAP\n";
        }
    }
}
