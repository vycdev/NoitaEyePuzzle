// Compute lower bounds on physical erasures by disjoint phase triples.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <set>
#include <stdexcept>
#include <vector>

constexpr int cycle_size = 83;
constexpr int phase_count = 34;
constexpr int partition_count = 16;
using Bits = unsigned __int128;
using Columns = std::array<Bits, phase_count>;
using Partition = std::array<int, phase_count>;

int popcount(Bits data) {
    return __builtin_popcountll(static_cast<std::uint64_t>(data))
         + __builtin_popcountll(static_cast<std::uint64_t>(data >> 64));
}

std::vector<std::array<int, 3>> shapes() {
    std::set<std::array<int, 3>> found;
    const auto distance = [](int a, int b) {
        const auto d = std::abs(a - b);
        return std::min(d, cycle_size - d);
    };
    for (int a = 0; a < cycle_size; ++a) {
        for (int b = 0; b < cycle_size; ++b) {
            found.insert({distance(0, a), distance(0, b), distance(a, b)});
        }
    }
    return {found.begin(), found.end()};
}

struct Edge {
    int joined;
    int shared;

    int needs(int delta, int width) const {
        const int intersection = std::max(0, width - delta);
        return std::max({0, joined - (2 * width - intersection), shared - intersection});
    }
};

int local_bound(const std::array<int, 3>& phases, const Columns& columns,
                const std::array<int, phase_count>& single, int width,
                const std::vector<std::array<int, 3>>& distances) {
    const auto a = phases[0], b = phases[1], c = phases[2];
    const std::array<Edge, 3> pair{{
        {popcount(columns[a] | columns[b]), popcount(columns[a] & columns[b])},
        {popcount(columns[a] | columns[c]), popcount(columns[a] & columns[c])},
        {popcount(columns[b] | columns[c]), popcount(columns[b] & columns[c])},
    }};
    const int base = single[a] + single[b] + single[c];
    const std::array<int, 3> already{single[a] + single[b], single[a] + single[c], single[b] + single[c]};
    int best = cycle_size * 3;
    for (const auto& shape : distances) {
        const auto ab = std::max(0, pair[0].needs(shape[0], width) - already[0]);
        const auto ac = std::max(0, pair[1].needs(shape[1], width) - already[1]);
        const auto bc = std::max(0, pair[2].needs(shape[2], width) - already[2]);
        const auto required = std::max({ab, ac, bc, (ab + ac + bc + 1) / 2});
        best = std::min(best, base + required);
        if (best == base) {
            break;
        }
    }
    return best;
}

void solve(const Columns& columns, int width, std::array<Partition, partition_count> partitions,
           const std::vector<std::array<int, 3>>& distances) {
    std::array<int, phase_count> single{}, counts{};
    for (int p = 0; p < phase_count; ++p) {
        counts[p] = popcount(columns[p]);
        single[p] = std::max(0, counts[p] - width);
    }
    std::iota(partitions[0].begin(), partitions[0].end(), 0);
    std::sort(partitions[0].begin(), partitions[0].end(), [&](int a, int b) {
        return counts[a] == counts[b] ? a < b : counts[a] > counts[b];
    });
    std::array<std::array<std::array<int, phase_count>, phase_count>, phase_count> cached{};
    for (auto& plane : cached) {
        for (auto& line : plane) {
            line.fill(-1);
        }
    }
    std::array<int, 12> best_bounds{};
    int best = -1, winner = 0;
    for (int partition = 0; partition < partition_count; ++partition) {
        auto groups = partitions[partition];
        std::array<int, 12> bounds{};
        int sum = 0;
        for (int i = 0; i < 11; ++i) {
            std::array<int, 3> phases{groups[3*i], groups[3*i + 1], groups[3*i + 2]};
            std::sort(phases.begin(), phases.end());
            auto& value = cached[phases[0]][phases[1]][phases[2]];
            if (value < 0) {
                value = local_bound(phases, columns, single, width, distances);
            }
            bounds[i] = value;
            sum += value;
        }
        bounds.back() = single[groups.back()];
        sum += bounds.back();
        if (sum > best) {
            best = sum;
            winner = partition;
            best_bounds = bounds;
        }
    }
    std::cout << best << ' ' << winner;
    for (auto value : best_bounds) {
        std::cout << ' ' << value;
    }
    std::cout << '\n';
}

int main(int argc, char** argv) {
    try {
        if (argc != 2) {
            throw std::runtime_error("expected cpu_cap");
        }
        const auto cap = static_cast<std::clock_t>(std::stoi(argv[1])) * CLOCKS_PER_SEC;
        const auto started = std::clock();
        const auto distances = shapes();
        int trials;
        if (!(std::cin >> trials)) {
            throw std::runtime_error("missing query count");
        }
        std::array<Partition, partition_count> partitions{};
        for (int p = 1; p < partition_count; ++p) {
            for (int& phase : partitions[p]) {
                if (!(std::cin >> phase) || phase < 0 || phase >= phase_count) {
                    throw std::runtime_error("invalid partition phase");
                }
            }
        }
        int completed = 0;
        for (int t = 0; t < trials; ++t) {
            if (std::clock() - started >= cap) {
                break;
            }
            int width;
            std::cin >> width;
            Columns columns{};
            for (auto& column : columns) {
                std::uint64_t low, high;
                if (!(std::cin >> low >> high)) {
                    throw std::runtime_error("missing glyph set");
                }
                column = (static_cast<Bits>(high) << 64) | low;
            }
            solve(columns, width, partitions, distances);
            ++completed;
        }
        std::cout << "completed " << completed << " cpu "
                  << static_cast<double>(std::clock() - started) / CLOCKS_PER_SEC << '\n';
        return 0;
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
