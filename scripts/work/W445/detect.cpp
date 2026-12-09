// Exhaustive flat-tape W445 selector and suffix-reversal reference.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>

constexpr int alphabet = 83;
constexpr int opening = 24;
using Counts = std::array<int, alphabet>;
using Matrix = std::array<Counts, alphabet>;
using Triple = std::array<int, 3>;

struct Body {
    std::vector<int> tape;
    Matrix pairs{};
};

struct Choice {
    std::vector<int> rare;
    Triple a{-1, -1, -1};
    Triple b{-1, -1, -1};
    int training = 0;
};

Body read_body() {
    int length;
    std::cin >> length;
    assert(length >= 0);
    Body body;
    for (int i = 0; i < length; ++i) {
        int symbol;
        std::cin >> symbol;
        assert(0 <= symbol && symbol < alphabet);
        if (i >= opening) body.tape.push_back(symbol);
    }
    const int size = static_cast<int>(body.tape.size());
    for (int distance = 2; distance <= 4; ++distance) {
        for (int i = 0; i + distance < size; ++i) {
            ++body.pairs[body.tape[i]][body.tape[i + distance]];
        }
    }
    return body;
}

bool reversed(int mask, int index) {
    return (mask >> index) & 1;
}

std::vector<int> shortlist(const std::vector<Body>& bodies, int train, int mask) {
    Counts counts{};
    Counts first;
    first.fill(-1);
    int position = 0;
    for (int i = 0; i < train; ++i) {
        const auto& tape = bodies[i].tape;
        const int length = static_cast<int>(tape.size());
        for (int j = 0; j < length; ++j) {
            const int label = tape[reversed(mask, i) ? length - 1 - j : j];
            ++counts[label];
            if (first[label] == -1) first[label] = position;
            ++position;
        }
    }
    std::vector<int> labels;
    for (int label = 0; label < alphabet; ++label) {
        if (counts[label]) labels.push_back(label);
    }
    std::sort(labels.begin(), labels.end(), [&](int a, int b) {
        if (counts[a] != counts[b]) return counts[a] < counts[b];
        return first[a] < first[b];
    });
    if (labels.size() > 12) labels.resize(12);
    std::sort(labels.begin(), labels.end(), [&](int a, int b) {
        return first[a] < first[b];
    });
    return labels;
}

std::vector<Triple> all_triples(int size) {
    std::vector<Triple> choices;
    for (int a = 0; a < size; ++a) {
        for (int b = a + 1; b < size; ++b) {
            for (int c = b + 1; c < size; ++c) {
                choices.push_back({a, b, c});
            }
        }
    }
    return choices;
}

int triple_mask(const Triple& triple) {
    return (1 << triple[0]) | (1 << triple[1]) | (1 << triple[2]);
}

Choice fit(const std::vector<Body>& bodies, int train, int mask) {
    Choice choice;
    choice.rare = shortlist(bodies, train, mask);
    const int size = static_cast<int>(choice.rare.size());
    if (size < 6) return choice;
    std::array<std::array<int, 12>, 12> skew{};
    for (int row = 0; row < size; ++row) {
        const int a = choice.rare[row];
        for (int column = 0; column < size; ++column) {
            const int b = choice.rare[column];
            for (int i = 0; i < train; ++i) {
                const auto& counts = bodies[i].pairs;
                const int difference = counts[a][b] - counts[b][a];
                skew[row][column] += reversed(mask, i) ? -difference : difference;
            }
        }
    }

    auto triples = all_triples(size);
    std::vector<int> masks;
    for (const auto& triple : triples) masks.push_back(triple_mask(triple));
    int best = -1000000;
    for (std::size_t x = 0; x < triples.size(); ++x) {
        const auto& a = triples[x];
        std::array<int, 12> row_sum{};
        for (int column = 0; column < size; ++column) {
            row_sum[column] = skew[a[0]][column] + skew[a[1]][column] + skew[a[2]][column];
        }
        for (std::size_t y = 0; y < triples.size(); ++y) {
            if (masks[x] & masks[y]) continue;
            const auto& b = triples[y];
            const int score = row_sum[b[0]] + row_sum[b[1]] + row_sum[b[2]];
            if (score <= best) continue;
            best = score;
            for (int i = 0; i < 3; ++i) {
                choice.a[i] = choice.rare[a[i]];
                choice.b[i] = choice.rare[b[i]];
            }
        }
    }
    choice.training = best;
    return choice;
}

std::array<int, 2> count_pair(const Matrix& pairs, const Choice& choice) {
    if (choice.a[0] < 0) return {0, 0};
    std::array<int, 2> totals{};
    for (const int a : choice.a) {
        for (const int b : choice.b) {
            totals[0] += pairs[a][b];
            totals[1] += pairs[b][a];
        }
    }
    return totals;
}

void emit(const std::vector<Body>& bodies, int train) {
    const int holdout = static_cast<int>(bodies.size()) - train;
    for (int mask = 0; mask < (1 << train); ++mask) {
        const auto choice = fit(bodies, train, mask);
        std::cout << choice.training;
        for (int a : choice.a) std::cout << ' ' << a;
        for (int b : choice.b) std::cout << ' ' << b;
        std::cout << ' ' << choice.rare.size();
        for (int label : choice.rare) std::cout << ' ' << label;
        std::vector<std::array<int, 2>> counts;
        for (int i = 0; i < holdout; ++i) {
            counts.push_back(count_pair(bodies[train + i].pairs, choice));
        }
        for (int orientations = 0; orientations < (1 << holdout); ++orientations) {
            int forward = 0;
            int reverse = 0;
            for (int i = 0; i < holdout; ++i) {
                const int swap = reversed(orientations, i);
                forward += counts[i][swap];
                reverse += counts[i][1 - swap];
            }
            std::cout << ' ' << forward << ' ' << reverse;
        }
        std::cout << '\n';
    }
}

int main() {
    std::ios::sync_with_stdio(false);
    int cases;
    std::cin >> cases;
    for (int index = 0; index < cases; ++index) {
        int size;
        int train;
        std::cin >> size >> train;
        assert(0 < train && train < size && size <= 14);
        std::vector<Body> bodies;
        for (int i = 0; i < size; ++i) bodies.push_back(read_body());
        emit(bodies, train);
    }
}
