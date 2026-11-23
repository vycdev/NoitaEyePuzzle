// Rank the native L1249 rows with the archived smoother's log score.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <numeric>
#include <random>
#include <vector>

namespace {
struct Choice {
    double score;
    int order;
    int size;
    std::array<int, 4> sites, images;
};

bool better(const Choice& left, const Choice& right) {
    if (left.score != right.score) return left.score > right.score;
    return left.order < right.order;
}
}

// mode 0: ranked prefix, mode 1: uniform shuffled prefix, mode 2: truth rank.
// The random reservoir followed by a shuffle has the law of the prefix of a
// uniform shuffle of the full ranked menu, including options beyond the cuts.
extern "C" int wt1694_rank(int n, int letter, const int* readers, int reader_count,
                          const double* probs, int limit, int mode, uint64_t seed,
                          const int* truth, int* output, int* count) {
    std::vector<bool> is_reader(n, false);
    for (int j = 0; j < reader_count; ++j) is_reader[readers[j]] = true;
    const int forbidden = (readers[letter] - 1 + n) % n;

    std::vector<double> logs(n * n);
    for (int i = 0; i < n * n; ++i) logs[i] = std::log(std::max(probs[i], 1e-250));
    double base = 0;
    for (int i = 0; i < n; ++i) base += logs[i * n + i];
    std::vector<double> deltas(n * n);
    for (int r = 0; r < n; ++r)
        for (int g = 0; g < n; ++g) deltas[r * n + g] = logs[r * n + g] - logs[r * n + r];

    auto each = [&](auto visit) {
        int order = 0;
        auto consider = [&](int size, std::array<int, 4> sites, std::array<int, 4> images) {
            int preimage = forbidden;
            for (int i = 0; i < size; ++i) {
                if (images[i] == forbidden) preimage = sites[i];
            }
            if (is_reader[preimage]) return;
            double score = base;
            for (int i = 0; i < size; ++i) score += deltas[sites[i] * n + images[i]];
            visit(Choice{score, order++, size, sites, images});
        };
        consider(0, {}, {});
        if (letter != 0) {
            for (int x = 0; x < n; ++x)
                for (int y = x + 1; y < n; ++y)
                    for (int z = y + 1; z < n; ++z) {
                        consider(3, {x,y,z}, {y,z,x});
                        consider(3, {x,y,z}, {z,x,y});
                        for (int t = z + 1; t < n; ++t) {
                            consider(4, {x,y,z,t}, {y,x,t,z});
                            consider(4, {x,y,z,t}, {z,t,x,y});
                            consider(4, {x,y,z,t}, {t,z,y,x});
                        }
                    }
        }
        return order;
    };

    if (mode == 2) {
        Choice target{0, -1, 0, {}, {}};
        int moved = 0;
        for (int i = 0; i < n; ++i) moved += truth[i] != i;
        *count = each([&](Choice candidate) {
            if (candidate.size == moved &&
                std::equal(candidate.sites.begin(), candidate.sites.begin() + moved,
                           candidate.images.begin(), [&](int site, int image) {
                               return truth[site] == image;
                           })) target = candidate;
        });
        if (target.order < 0) return -1;
        int rank = 1;
        each([&](Choice candidate) { rank += better(candidate, target); });
        return rank;
    }

    std::vector<Choice> choices;
    choices.reserve(limit);
    std::mt19937_64 rng(seed);
    *count = each([&](Choice candidate) {
        if (mode == 1) {
            if (static_cast<int>(choices.size()) < limit) choices.push_back(candidate);
            else {
                int offset = std::uniform_int_distribution<int>(0, candidate.order)(rng);
                if (offset < limit) choices[offset] = candidate;
            }
        } else if (static_cast<int>(choices.size()) < limit) {
            choices.push_back(candidate);
            std::push_heap(choices.begin(), choices.end(), better);
        } else if (better(candidate, choices.front())) {
            std::pop_heap(choices.begin(), choices.end(), better);
            choices.back() = candidate;
            std::push_heap(choices.begin(), choices.end(), better);
        }
    });
    if (mode == 1) std::shuffle(choices.begin(), choices.end(), rng);
    else std::sort_heap(choices.begin(), choices.end(), better);
    for (const auto& choice : choices) {
        std::iota(output, output + n, 0);
        for (int i = 0; i < choice.size; ++i) output[choice.sites[i]] = choice.images[i];
        output += n;
    }
    return static_cast<int>(choices.size());
}
