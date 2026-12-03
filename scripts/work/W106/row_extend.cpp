// Exhaust one-row extensions of fixed two-row slabs, using physical arrow BFS.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <string>
#include <utility>
#include <vector>

using Arrow = std::pair<int, int>;
using Maps = std::vector<std::vector<Arrow>>;

struct Cap {};

struct Replay {
    int labels, width, row, anchor_id = -1;
    const Maps &arrows;
    std::ostream *retained;
    int retain_depth;
    double cap;
    std::clock_t start = std::clock();
    std::vector<std::vector<int>> adjacency;
    std::vector<int> seen, pending, choices;
    int stamp = 0;
    std::array<std::uint64_t, 6> survived{}, rejected{};
    std::array<int, 6> sample_index{};
    std::array<std::vector<int>, 6> sample;
    std::array<int, 6> positive_index{};
    std::array<std::vector<int>, 6> positive;

    Replay(int n, int w, const Maps &maps, double seconds, std::ostream *output, int cutoff)
        : labels(n), width(w), row(2 + w), arrows(maps), retained(output), retain_depth(cutoff),
          cap(seconds),
          adjacency((3 + w) * n), seen(adjacency.size()), choices(w, -1) {
        sample_index.fill(-1);
        positive_index.fill(-1);
        pending.reserve(adjacency.size());
    }

    double elapsed() const { return double(std::clock() - start) / CLOCKS_PER_SEC; }

    void check() const {
        if (elapsed() >= cap) throw Cap{};
    }

    Arrow vertices(int a, int b, int choice, Arrow arrow) const {
        if (choice % 2) std::swap(arrow.first, arrow.second);
        return {a * labels + arrow.first, b * labels + arrow.second};
    }

    void add(int a, int b, int choice) {
        for (auto arrow : arrows[choice / 2]) {
            auto [x, y] = vertices(a, b, choice, arrow);
            adjacency[x].push_back(y);
            adjacency[y].push_back(x);
        }
    }

    void remove(int a, int b, int choice) {
        const auto &map = arrows[choice / 2];
        for (auto it = map.rbegin(); it != map.rend(); ++it) {
            auto [x, y] = vertices(a, b, choice, *it);
            assert(adjacency[x].back() == y && adjacency[y].back() == x);
            adjacency[x].pop_back();
            adjacency[y].pop_back();
        }
    }

    bool visit(int root) {
        if (seen[root] == stamp) return true;
        pending.clear();
        pending.push_back(root);
        seen[root] = stamp;
        unsigned charts = 0;
        for (std::size_t next = 0; next < pending.size(); ++next) {
            int vertex = pending[next];
            unsigned at = 1u << (vertex / labels);
            if (charts & at) return false;
            charts |= at;
            for (int child : adjacency[vertex]) {
                if (seen[child] == stamp) continue;
                seen[child] = stamp;
                pending.push_back(child);
            }
        }
        return true;
    }

    bool attached_consistent(int column, int choice) {
        ++stamp;
        for (auto arrow : arrows[choice / 2]) {
            auto [x, y] = vertices(row, 2 + column, choice, arrow);
            if (!visit(x)) return false;
        }
        return true;
    }

    void extend(int begin, std::uint32_t used, int depth) {
        if ((++survived[depth] & 127) == 1) check();
        if (retained && depth == retain_depth) {
            *retained << anchor_id;
            for (int choice : choices) *retained << ' ' << choice;
            *retained << '\n';
        }
        if (positive_index[depth] < 0) {
            positive_index[depth] = anchor_id;
            positive[depth] = choices;
        }
        for (int col = begin; col < width; ++col) {
            for (int i = 0; i < int(arrows.size()); ++i) {
                std::uint32_t bit = std::uint32_t{1} << i;
                if (used & bit) continue;
                for (int reverse = 0; reverse < 2; ++reverse) {
                    int choice = 2 * i + reverse;
                    choices[col] = choice;
                    add(row, 2 + col, choice);
                    if (attached_consistent(col, choice)) {
                        extend(col + 1, used | bit, depth + 1);
                    } else {
                        ++rejected[depth + 1];
                        if (sample_index[depth + 1] < 0) {
                            sample_index[depth + 1] = anchor_id;
                            sample[depth + 1] = choices;
                        }
                    }
                    remove(row, 2 + col, choice);
                    choices[col] = -1;
                }
            }
        }
    }

    void slab(const std::vector<int> &anchor, int index) {
        check();
        anchor_id = index;
        std::uint32_t used = 0;
        for (int i = 0; i < 2 * width; ++i) {
            int choice = anchor[i];
            assert(!(used & (std::uint32_t{1} << (choice / 2))));
            used |= std::uint32_t{1} << (choice / 2);
            add(i % 2, 2 + i / 2, choice);
        }
        ++stamp;
        for (int root = 0; root < int(adjacency.size()); ++root) {
            if (!adjacency[root].empty() && !visit(root)) std::abort();
        }
        extend(0, used, 0);
        for (int i = 2 * width - 1; i >= 0; --i) remove(i % 2, 2 + i / 2, anchor[i]);
    }

    void emit(bool capped, int completed) const {
        auto print_list = [](const auto &list) {
            std::cout << '[';
            for (std::size_t i = 0; i < list.size(); ++i) std::cout << (i ? "," : "") << list[i];
            std::cout << ']';
        };
        auto print_samples = [&](const auto &indices, const auto &cases) {
            std::cout << '[';
            for (std::size_t i = 0; i < indices.size(); ++i) {
                std::cout << (i ? "," : "") << '[' << indices[i] << ',';
                print_list(cases[i]);
                std::cout << ']';
            }
            std::cout << ']';
        };
        std::cout << "{\"status\":\"" << (capped ? "UNKNOWN" : "EXHAUSTED")
                  << "\",\"completed\":" << completed << ",\"cpu_s\":" << std::setprecision(9) << elapsed()
                  << ",\"survived\":";
        print_list(survived);
        std::cout << ",\"rejected\":";
        print_list(rejected);
        std::cout << ",\"sampled_rejects\":";
        print_samples(sample_index, sample);
        std::cout << ",\"sampled_survivors\":";
        print_samples(positive_index, positive);
        std::cout << "}\n";
    }
};

int main(int argc, char **argv) {
    std::ofstream retained;
    int retain_depth = -1;
    if (argc == 3) {
        retained.open(argv[1]);
        if (!retained) return 2;
        retain_depth = std::stoi(argv[2]);
    } else if (argc != 1) {
        return 2;
    }
    int labels, width, map_count, anchor_count;
    double seconds;
    if (!(std::cin >> labels >> width >> map_count >> anchor_count >> seconds)) return 1;
    assert(width <= 5 && map_count <= 18);
    Maps maps(map_count);
    for (auto &arrows : maps) {
        int length;
        std::cin >> length;
        arrows.resize(length);
        for (auto &[x, y] : arrows) std::cin >> x >> y;
    }
    Replay replay(labels, width, maps, seconds, retained.is_open() ? &retained : nullptr, retain_depth);
    std::vector<int> anchor(2 * width);
    int completed = 0;
    try {
        for (; completed < anchor_count; ++completed) {
            for (int &choice : anchor) std::cin >> choice;
            replay.slab(anchor, completed);
        }
    } catch (const Cap &) {
        replay.emit(true, completed);
        return 0;
    }
    if (retained.is_open()) {
        retained.close();
        if (!retained) return 2;
    }
    replay.emit(false, completed);
}
