// Exact top scoring legal rows, using a bounded support search over card sites.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <limits>
#include <numeric>
#include <vector>

namespace {
constexpr int MaxWidth = 8;
constexpr double Impossible = -std::numeric_limits<double>::infinity();
// Conservative slack for the different summation order of the envelope.
constexpr double Roundoff = 1e-10;

struct Choice {
    double score;
    uint64_t visit;
    int size;
    std::array<int, MaxWidth> sites;
    std::array<int, MaxWidth> sources;
};

bool better(const Choice& left, const Choice& right) {
    if (left.score != right.score) return left.score > right.score;
    return left.visit < right.visit;
}

struct Ranking {
    int n, width, limit;
    std::vector<double> gain, envelopes;
    std::vector<int> order;
    std::vector<Choice> heap;
    std::array<int, MaxWidth> support{}, perm{}, images{};
    uint64_t visits = 0;

    double edge(int row, int source) const { return gain[row*n + source]; }

    bool competitive(double upper) const {
        return heap.size() < static_cast<size_t>(limit) ||
               upper + Roundoff >= heap.front().score;
    }

    void offer(double score, int size) {
        Choice choice{score, visits++, size, perm, images};
        if (heap.size() < static_cast<size_t>(limit)) {
            heap.push_back(choice);
            std::push_heap(heap.begin(), heap.end(), better);
        } else if (better(choice, heap.front())) {
            std::pop_heap(heap.begin(), heap.end(), better);
            heap.back() = choice;
            std::push_heap(heap.begin(), heap.end(), better);
        }
    }

    void assign(int size, int row, unsigned used, double score) {
        if (row == size) {
            offer(score, size);
            return;
        }
        double upper = score;
        for (int i = row; i < size; ++i) {
            double best = Impossible;
            for (int j = 0; j < size; ++j)
                if (!(used & (1u << j))) best = std::max(best, edge(perm[i], perm[j]));
            upper += best;
        }
        if (!competitive(upper)) return;
        for (int j = 0; j < size; ++j) {
            if (used & (1u << j)) continue;
            const double weight = edge(perm[row], perm[j]);
            if (!std::isfinite(weight)) continue;
            images[row] = perm[j];
            assign(size, row + 1, used | (1u << j), score + weight);
        }
    }

    void choose(int first, int size, double score_bound) {
        if (size >= 2 && competitive(score_bound)) {
            std::copy_n(support.begin(), size, perm.begin());
            std::sort(perm.begin(), perm.begin() + size);
            assign(size, 0, 0, 0);
        }
        for (int i = first; i < n && size < width; ++i) {
            double sum = score_bound, best = Impossible;
            const int count = std::min(width - size, n - i);
            for (int k = 0; k < count; ++k) {
                sum += envelopes[order[i+k]];
                if (size+k+1 >= 2) best = std::max(best, sum);
            }
            if (!competitive(best)) break;
            support[size] = order[i];
            choose(i + 1, size + 1, score_bound + envelopes[order[i]]);
        }
    }
};
}

extern "C" int w83_rank(int n, int width, int letter, const int* readers, int reader_count,
                        const double* probs, int limit, int* output) {
    if (width > MaxWidth || width < 2 || limit < 1) return -1;
    Ranking search{n, width, limit, std::vector<double>(n*n, Impossible),
                   std::vector<double>(n), std::vector<int>(n)};
    std::iota(search.order.begin(), search.order.end(), 0);
    std::vector<bool> is_reader(n, false);
    for (int i = 0; i < reader_count; ++i) is_reader[readers[i]] = true;
    const int forbidden = (readers[letter] + n - 1) % n;
    std::vector<double> outgoing(n, Impossible), incoming(n, Impossible);
    bool flat = true;
    double common = Impossible;
    for (int i = 0; i < n; ++i) {
        const double base = std::log(std::max(probs[i*n+i], 1e-250));
        for (int j = 0; j < n; ++j) {
            if (j == i || (j == forbidden && is_reader[i])) continue;
            const double delta = std::log(std::max(probs[i*n+j], 1e-250)) - base;
            search.gain[i*n+j] = delta;
            if (common == Impossible) common = delta;
            flat &= delta == common;
            outgoing[i] = std::max(outgoing[i], delta);
            incoming[j] = std::max(incoming[j], delta);
        }
    }
    search.offer(0, 0);
    if (letter != 0) {
        for (int i = 0; i < n; ++i)
            search.envelopes[i] = (outgoing[i] + incoming[i])/2;
        std::stable_sort(search.order.begin(), search.order.end(), [&](int i, int j) {
            return search.envelopes[i] > search.envelopes[j];
        });
        // In a completely flat matrix all rows of a given support size tie.
        // Once the heap fills at the best size, later sizes cannot replace it.
        if (flat) {
            const int upto = std::min(n, width);
            for (int size = common > 0 ? upto : 2; size >= 2 && size <= upto;
                 size += common > 0 ? -1 : 1) {
                std::iota(search.perm.begin(), search.perm.begin() + size, 0);
                while (search.heap.size() < static_cast<size_t>(limit)) {
                    search.assign(size, 0, 0, 0);
                    int k = size - 1;
                    while (k >= 0 && search.perm[k] == n-size+k) --k;
                    if (k < 0) break;
                    ++search.perm[k];
                    for (int j = k+1; j < size; ++j) search.perm[j] = search.perm[j-1]+1;
                }
                // The initial identity counts only if it ties or outranks the
                // best nonempty support. Pull in one more candidate otherwise.
                if (search.heap.size() >= static_cast<size_t>(limit)) {
                    if (common > 0) search.assign(size, 0, 0, 0);
                    break;
                }
            }
        } else {
            search.choose(0, 0, 0);
        }
    }
    std::sort_heap(search.heap.begin(), search.heap.end(), better);
    for (const Choice& choice : search.heap) {
        std::iota(output, output+n, 0);
        for (int i = 0; i < choice.size; ++i) output[choice.sites[i]] = choice.sources[i];
        output += n;
    }
    return static_cast<int>(search.heap.size());
}
