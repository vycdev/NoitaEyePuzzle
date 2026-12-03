#include <algorithm>
#include <array>
#include <bitset>
#include <chrono>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <utility>
#include <vector>

constexpr int prime = 101;
constexpr int vertices = prime - 2;
constexpr int budget_seconds = 120;

using Quad = std::array<int, 4>;
using Residues = std::bitset<prime>;
using Edge = std::pair<int, int>;
using Clock = std::chrono::steady_clock;

struct Groups {
    std::array<std::vector<Quad>, 2> signs;
};

void require(bool condition, const char* message) {
    if (!condition) {
        throw std::runtime_error(message);
    }
}

Groups permutation_groups() {
    Groups result;
    Quad order{0, 1, 2, 3};
    do {
        int inversions = 0;
        for (int i = 0; i < 4; ++i) {
            for (int j = i + 1; j < 4; ++j) {
                inversions += order[i] > order[j];
            }
        }
        result.signs[inversions % 2].push_back(order);
    } while (std::next_permutation(order.begin(), order.end()));
    require(result.signs[0].size() == 12 && result.signs[1].size() == 12,
            "wrong sign group size");
    return result;
}

std::array<int, prime> invert_field() {
    std::array<int, prime> inverse{};
    for (int x = 1; x < prime; ++x) {
        for (int y = 1; y < prime; ++y) {
            if ((x * y) % prime == 1) {
                inverse[x] = y;
                break;
            }
        }
        require(inverse[x] != 0, "missing inverse");
    }
    return inverse;
}

Quad normalize(const Quad& tuple, const std::array<int, prime>& inverse) {
    Quad representative{prime, prime, prime, prime};
    for (int first : tuple) {
        for (int second : tuple) {
            if (first == second) {
                continue;
            }
            int factor = inverse[(second - first + prime) % prime];
            Quad view{};
            for (std::size_t i = 0; i < tuple.size(); ++i) {
                view[i] = ((tuple[i] - first + prime) * factor) % prime;
            }
            std::sort(view.begin(), view.end());
            representative = std::min(representative, view);
        }
    }
    return representative;
}

Residues image(const Quad& a, const Quad& b, const std::vector<Quad>& permutations) {
    Residues bits;
    for (const Quad& q : permutations) {
        int value = a[0] * b[q[0]] + a[1] * b[q[1]]
                  + a[2] * b[q[2]] + a[3] * b[q[3]];
        bits.set(value % prime);
    }
    return bits;
}

unsigned energy(const Residues& image) {
    unsigned sum_squares = 0;
    for (int shift = 0; shift < prime; ++shift) {
        Residues rotated = (image << shift) | (image >> (prime - shift));
        unsigned intersection = (rotated & image).count();
        sum_squares += intersection * intersection;
    }
    return sum_squares;
}

int colors_used(const std::vector<Edge>& edges) {
    std::array<std::bitset<vertices>, vertices> adjacent{};
    std::array<int, vertices> order{};
    std::iota(order.begin(), order.end(), 0);
    for (auto [x, y] : edges) {
        adjacent[x].set(y);
        adjacent[y].set(x);
    }
    std::stable_sort(order.begin(), order.end(), [&adjacent](int x, int y) {
        return adjacent[x].count() > adjacent[y].count();
    });

    std::array<int, vertices> colors{};
    int max_color = 0;
    for (int next : order) {
        std::bitset<vertices + 1> used;
        for (int neighbor = 0; neighbor < vertices; ++neighbor) {
            if (adjacent[next].test(neighbor)) {
                used.set(colors[neighbor]);
            }
        }
        int color = 1;
        while (used.test(color)) {
            ++color;
        }
        colors[next] = color;
        max_color = std::max(max_color, color);
    }
    for (auto [x, y] : edges) {
        require(colors[x] != colors[y], "improper graph coloring");
    }
    return max_color;
}

int main() {
    const auto start = Clock::now();
    const auto groups = permutation_groups();
    const auto inverse = invert_field();
    std::map<Quad, std::vector<Edge>> classes;
    std::array<int, 13> histogram{};
    int normalized_cases = 0;
    int minimum_best_sign = prime;
    for (int x = 2; x < prime; ++x) {
        for (int y = 2; y < prime; ++y) {
            if (x == y) {
                continue;
            }
            const Quad a{0, 1, x, y};
            const Quad cards{0, 1, 2, 3};
            auto even = image(a, cards, groups.signs[0]).count();
            auto odd = image(a, cards, groups.signs[1]).count();
            ++histogram[even];
            ++normalized_cases;
            minimum_best_sign = std::min(minimum_best_sign, static_cast<int>(std::max(even, odd)));
            if (x < y) {
                classes[normalize(a, inverse)].emplace_back(x - 2, y - 2);
            }
        }
    }
    require(normalized_cases == 9702 && minimum_best_sign == 6, "primary replay mismatch");
    require(histogram == std::array<int, 13>{0, 0, 0, 0, 0, 6, 18, 0, 354, 84, 2004, 480, 6756},
            "primary histogram mismatch");
    require(classes.size() == 417, "affine class count mismatch");

    int pairs = 0;
    int both_full = 0;
    int max_colors = 0;
    for (auto card = classes.begin(); card != classes.end(); ++card) {
        require(Clock::now() - start < std::chrono::seconds(budget_seconds),
                "UNKNOWN: independent audit exceeded budget");
        std::vector<Edge> forbidden;
        for (auto coef = classes.begin(); coef != classes.end(); ++coef) {
            bool acceptable = true;
            bool full = true;
            for (const auto& group : groups.signs) {
                Residues values = image(coef->first, card->first, group);
                if (values.count() != 12) {
                    full = false;
                    acceptable = false;
                    break;
                }
                if (energy(values) > 609) {
                    acceptable = false;
                }
            }
            if (coef->first <= card->first) {
                ++pairs;
                both_full += full;
            }
            if (!acceptable) {
                forbidden.insert(forbidden.end(), coef->second.begin(), coef->second.end());
            }
        }
        max_colors = std::max(max_colors, colors_used(forbidden));
    }
    require(pairs == 87153 && both_full == 21606, "arbitrary image count mismatch");
    require(max_colors <= 60, "six-block certificate failed the independent coloring bound");

    double elapsed = std::chrono::duration<double>(Clock::now() - start).count();
    std::cout << "{\"normalized_cases\":" << normalized_cases
              << ",\"even_histogram\":{\"5\":6,\"6\":18,\"8\":354,\"9\":84,\"10\":2004,\"11\":480,\"12\":6756}"
              << ",\"minimum_best_sign\":" << minimum_best_sign
              << ",\"affine_classes\":" << classes.size()
              << ",\"representative_pairs\":" << pairs
              << ",\"both_images_full\":" << both_full
              << ",\"largest_verified_coloring\":" << max_colors
              << ",\"eye_corpus_accessed\":false"
              << ",\"runtime_seconds\":" << elapsed << "}\n";
}
