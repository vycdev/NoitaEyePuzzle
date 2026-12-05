#include <algorithm>
#include <bit>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <numeric>
#include <random>
#include <string>
#include <vector>

using Weight = std::int64_t;
using Pool = std::vector<int>;
using Partition = std::vector<Pool>;

struct Search {
    std::vector<std::vector<Weight>> weights;
    Partition best;
    Weight best_value = std::numeric_limits<Weight>::min();
    std::uint64_t alternatives = 0;
    std::clock_t start = std::clock();
    double budget = 0;
    bool capped = false;

    bool expired() {
        capped = (std::clock() - start) / double(CLOCKS_PER_SEC) >= budget;
        return capped;
    }

    Weight score(const Pool& pool) const {
        Weight value = 0;
        for (auto a = pool.begin(); a != pool.end(); ++a) {
            for (auto b = a + 1; b != pool.end(); ++b) {
                value += weights[*a][*b];
            }
        }
        return value;
    }

    void consider(Partition candidate) {
        Weight value = 0;
        for (auto& pool : candidate) {
            std::sort(pool.begin(), pool.end());
            value += score(pool);
        }
        std::sort(candidate.begin(), candidate.end());
        if (value > best_value || (value == best_value && candidate < best)) {
            best_value = value;
            best = std::move(candidate);
        }
    }

    bool reassign(Pool& left, Pool& right) {
        Pool labels = left;
        labels.insert(labels.end(), right.begin(), right.end());
        std::sort(labels.begin(), labels.end());
        Weight best_local = score(left) + score(right);
        const auto size = unsigned(labels.size());
        const auto width = int(left.size());
        unsigned winner = 0;
        // For each mask, use only edges whose endpoints are on the same side.
        for (unsigned mask = 1; mask < (1u << size); ++mask) {
            if (std::popcount(mask) != width) {
                continue;
            }
            if (left.size() == right.size() && !(mask & 1u)) {
                continue;
            }
            ++alternatives;
            Weight value = 0;
            for (unsigned a = 0; a < size; ++a) {
                for (unsigned b = a + 1; b < size; ++b) {
                    if (((mask >> a) & 1u) == ((mask >> b) & 1u)) {
                        value += weights[labels[a]][labels[b]];
                    }
                }
            }
            if (value > best_local) {
                best_local = value;
                winner = mask;
            }
        }
        if (!winner) {
            return false;
        }
        left.clear();
        right.clear();
        for (unsigned i = 0; i < size; ++i) {
            ((winner >> i) & 1u ? left : right).push_back(labels[i]);
        }
        return true;
    }

    void local(const std::vector<int>& widths, int n, std::uint64_t seed) {
        std::mt19937_64 rng(seed);
        Pool labels(n);
        std::iota(labels.begin(), labels.end(), 0);
        for (int restart = 0; restart < 32; ++restart) {
            // Fixed Fisher–Yates mapping avoids a standard-library shuffle dependency.
            std::iota(labels.begin(), labels.end(), 0);
            for (int i = n - 1; i > 0; --i) {
                auto bounds = std::uint64_t(i + 1);
                const auto threshold = (0 - bounds) % bounds;
                auto draw = rng();
                while (draw < threshold) {
                    draw = rng();
                }
                std::swap(labels[i], labels[draw % bounds]);
            }
            Partition groups;
            auto at = labels.begin();
            for (int width : widths) {
                groups.emplace_back(at, at + width);
                at += width;
            }
            for (int sweep = 0; sweep < 12; ++sweep) {
                bool changed = false;
                for (std::size_t i = 0; i < groups.size(); ++i) {
                    for (std::size_t j = i + 1; j < groups.size(); ++j) {
                        changed |= reassign(groups[i], groups[j]);
                    }
                    if (expired()) {
                        consider(groups);
                        return;
                    }
                }
                if (!changed) {
                    break;
                }
            }
            consider(groups);
        }
    }

    void exact(Pool labels, const std::vector<int>& widths, Partition& groups) {
        if (expired()) {
            return;
        }
        if (labels.empty()) {
            ++alternatives;
            consider(groups);
            return;
        }
        for (unsigned mask = 1; mask < (1u << labels.size()); mask += 2) {
            int width = std::popcount(mask);
            auto it = std::find(widths.begin(), widths.end(), width);
            if (it == widths.end()) {
                continue;
            }
            Pool used, remaining;
            for (unsigned i = 0; i < labels.size(); ++i) {
                ((mask >> i) & 1u ? used : remaining).push_back(labels[i]);
            }
            auto remaining_widths = widths;
            remaining_widths.erase(remaining_widths.begin() + (it - widths.begin()));
            groups.push_back(std::move(used));
            exact(std::move(remaining), remaining_widths, groups);
            groups.pop_back();
            if (capped) {
                return;
            }
        }
    }
};

int main(int argc, char** argv) {
    if (argc != 4) {
        return 2;
    }
    const std::string mode(argv[1]);
    Search search;
    search.budget = std::stod(argv[2]);
    int n = 0, k = 0;
    if (!(std::cin >> n >> k) || n < 2 || n > 83 || k < 1 || k > n) {
        return 2;
    }
    std::vector<int> widths(k);
    for (int& width : widths) {
        if (!(std::cin >> width) || width < 1 || width > 4) {
            return 2;
        }
    }
    if (std::accumulate(widths.begin(), widths.end(), 0) != n) {
        return 2;
    }
    search.weights.resize(n, std::vector<Weight>(n));
    for (int a = 0; a < n; ++a) {
        for (int b = a + 1; b < n; ++b) {
            if (!(std::cin >> search.weights[a][b])) {
                return 2;
            }
            search.weights[b][a] = search.weights[a][b];
        }
    }
    if (mode == "exact" && n <= 12) {
        Partition groups;
        Pool labels(n);
        std::iota(labels.begin(), labels.end(), 0);
        search.exact(std::move(labels), widths, groups);
    } else if (mode == "local") {
        search.local(widths, n, std::stoull(argv[3]));
    } else {
        return 2;
    }
    std::cout << search.capped << ' ' << search.best_value << ' ' << search.alternatives << ' '
              << (std::clock() - search.start) / double(CLOCKS_PER_SEC) << '\n';
    for (const auto& group : search.best) {
        for (int label : group) {
            std::cout << label << ' ';
        }
        std::cout << '\n';
    }
}
