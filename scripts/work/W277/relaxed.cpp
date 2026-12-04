// Two independently framed, exact catalogs of size-at-most-five phase-legal bags.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

constexpr int cap = 5, max_labels = 83;
using Matrix = std::array<std::array<int, max_labels>, max_labels>;
using Column = std::array<uint8_t, cap + 1>;

struct Deadline {};

Matrix prefix_matrix(const std::vector<int>& body, int n) {
    Matrix maxima{};
    std::array<int, max_labels> counts{};
    for (int label : body) {
        ++counts[label];
        // Only differences with the incremented label can set a new positive maximum.
        for (int other = 0; other < n; ++other) {
            maxima[label][other] = std::max(maxima[label][other], counts[label] - counts[other]);
        }
    }
    return maxima;
}

Matrix projected_matrix(const std::vector<int>& body, int n) {
    Matrix maxima{};
    for (int a = 0; a < n; ++a) {
        for (int b = 0; b < a; ++b) {
            int value = 0;
            for (int label : body) {
                if (label == a) ++value;
                if (label == b) --value;
                maxima[a][b] = std::max(maxima[a][b], value);
                maxima[b][a] = std::max(maxima[b][a], -value);
            }
        }
    }
    return maxima;
}

bool potential_fits(const Matrix& group, const Column& bag, int count, int lead) {
    std::array<int, cap> bound{};
    for (int pass = 0; pass < count; ++pass) {
        bool change = false;
        for (int i = 0; i < count; ++i) {
            for (int j = 0; j < count; ++j) {
                const int next = bound[j] + lead - group[bag[i + 1]][bag[j + 1]];
                if (next < bound[i]) {
                    bound[i] = next;
                    change = true;
                }
            }
        }
        if (!change) return true;
    }
    return false;
}

bool bounded_fits(const Matrix& group, const Column& bag, int count, int lead,
                  std::array<int, cap>& starts, int placed = 0) {
    if (placed == count) return true;
    const int a = bag[placed + 1];
    int lo = 0, hi = lead;
    for (int i = 0; i < placed; ++i) {
        const int b = bag[i + 1];
        lo = std::max(lo, starts[i] + group[b][a] - lead);
        hi = std::min(hi, starts[i] + lead - group[a][b]);
    }
    for (int value = lo; value <= hi; ++value) {
        starts[placed] = value;
        if (bounded_fits(group, bag, count, lead, starts, placed + 1)) return true;
    }
    return false;
}

struct Catalog {
    int n, lead;
    bool projected;
    std::clock_t deadline;
    std::vector<Matrix> groups;
    std::array<std::array<bool, max_labels>, max_labels> pairs{};
    std::array<uint64_t, cap> counts{};
    uint64_t visits = 0;
    std::ofstream output;
    Column bag{};

    Catalog(int labels, int threshold, bool independent, std::clock_t stop, const char* path)
        : n(labels), lead(threshold), projected(independent), deadline(stop),
          output(path, std::ios::binary) {
        assert(output);
        bag.fill(255);
    }

    bool legal(int size) {
        if (size <= 2) return true;
        for (const Matrix& group : groups) {
            if (projected) {
                std::array<int, cap> starts{};
                if (!bounded_fits(group, bag, size, lead, starts)) return false;
            } else if (!potential_fits(group, bag, size, lead)) {
                return false;
            }
        }
        return true;
    }

    void extend(int size, const std::vector<uint8_t>& choices) {
        for (size_t i = 0; i < choices.size(); ++i) {
            if ((++visits & 8191) == 0 && std::clock() >= deadline) throw Deadline{};
            const int a = choices[i];
            bag[size + 1] = static_cast<uint8_t>(a);
            if (legal(size + 1)) {
                bag[0] = static_cast<uint8_t>(size + 1);
                ++counts[size];
                output.write(reinterpret_cast<const char*>(bag.data()), bag.size());
                if (size + 1 < cap) {
                    std::vector<uint8_t> next;
                    for (size_t j = i + 1; j < choices.size(); ++j) {
                        if (pairs[a][choices[j]]) next.push_back(choices[j]);
                    }
                    if (!next.empty()) extend(size + 1, next);
                }
            }
            bag[size + 1] = 255;
        }
    }

    void run() {
        for (int a = 0; a < n; ++a) {
            for (int b = 0; b < n; ++b) {
                pairs[a][b] = std::all_of(groups.begin(), groups.end(), [&](const Matrix& m) {
                    return m[a][b] + m[b][a] <= 2 * lead;
                });
            }
        }
        std::vector<uint8_t> all;
        for (int a = 0; a < n; ++a) all.push_back(static_cast<uint8_t>(a));
        extend(0, all);
        assert(output);
    }
};

int main(int argc, char** argv) {
    if (argc != 6) {
        std::cerr << "usage: relaxed input output lead prefix|projected cpu_seconds\n";
        return 2;
    }
    const std::clock_t start = std::clock();
    const auto deadline = start + std::stod(argv[5]) * CLOCKS_PER_SEC;
    const std::string method = argv[4];
    assert(method == "prefix" || method == "projected");
    const bool projected = method == "projected";
    std::ifstream input(argv[1]);
    int n, panels, num_groups;
    input >> n >> panels >> num_groups;
    assert(input && n > 0 && n <= max_labels);
    Catalog catalog(n, std::stoi(argv[3]), projected, deadline, argv[2]);
    std::vector<Matrix> maxima;
    for (int i = 0; i < panels; ++i) {
        int length;
        input >> length;
        std::vector<int> body(length);
        for (int& label : body) {
            input >> label;
            assert(label >= 0 && label < n);
        }
        maxima.push_back(projected ? projected_matrix(body, n) : prefix_matrix(body, n));
    }
    for (int g = 0; g < num_groups; ++g) {
        Matrix merged{};
        int count, index;
        input >> count;
        for (int p = 0; p < count; ++p) {
            input >> index;
            assert(input && index >= 0 && index < panels);
            for (int a = 0; a < n; ++a) {
                for (int b = 0; b < n; ++b) {
                    merged[a][b] = std::max(merged[a][b], maxima[index][a][b]);
                }
            }
        }
        catalog.groups.push_back(merged);
    }
    try {
        catalog.run();
    } catch (const Deadline&) {
        std::cerr << "catalog CPU cap, incomplete after " << catalog.visits << " visits\n";
        return 3;
    }
    for (uint64_t count : catalog.counts) std::cout << count << ' ';
    std::cout << catalog.visits << ' ' << double(std::clock() - start) / CLOCKS_PER_SEC << '\n';
}
