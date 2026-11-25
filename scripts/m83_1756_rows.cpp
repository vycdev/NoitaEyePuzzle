// Enumerate legal move rows against the exported supplied-letter root masks.
#include <algorithm>
#include <array>
#include <cmath>
#include <numeric>
#include <vector>

namespace {
struct Row {
    double score;
    std::array<int, 4> sites, images;
};

bool better(const Row& left, const Row& right) {
    if (left.score != right.score) return left.score > right.score;
    if (left.sites != right.sites) return left.sites < right.sites;
    return left.images < right.images;
}

struct Scores {
    int n;
    double base = 0;
    std::vector<double> delta;

    Scores(int n, const double* probs) : n(n), delta(n * n) {
        std::vector<double> logs(n * n);
        for (int i = 0; i < n * n; ++i) logs[i] = std::log(std::max(probs[i], 1e-250));
        for (int i = 0; i < n; ++i) base += logs[i * n + i];
        for (int r = 0; r < n; ++r)
            for (int c = 0; c < n; ++c)
                delta[r * n + c] = logs[r * n + c] - logs[r * n + r];
    }

    Row score(Row row) const {
        row.score = base;
        for (int i = 0; i < 4 && row.sites[i] >= 0; ++i)
            row.score += delta[row.sites[i] * n + row.images[i]];
        return row;
    }

    Row dense(const int* values) const {
        Row row{0, {-1, -1, -1, -1}, {-1, -1, -1, -1}};
        int k = 0;
        for (int i = 0; i < n; ++i) {
            if (values[i] == i) continue;
            if (k == 4) return row;
            row.sites[k] = i;
            row.images[k++] = values[i];
        }
        return score(row);
    }
};
}

extern "C" void m83_1756_sort(int n, const double* probs, int count,
                              const int* rows, int* ordering) {
    const Scores scores(n, probs);
    std::vector<Row> rated;
    rated.reserve(count);
    for (int i = 0; i < count; ++i) rated.push_back(scores.dense(rows + i * n));
    std::iota(ordering, ordering + count, 0);
    std::sort(ordering, ordering + count, [&](int i, int j) { return better(rated[i], rated[j]); });
}

extern "C" int m83_1756_rows(int n, int letter, const int* readers, int a,
                             const unsigned char* allows, const double* probs, const int* target,
                             int capacity, int* output, int* counts) {
    std::vector<bool> is_reader(n, false);
    for (int j = 0; j < a; ++j) is_reader[readers[j]] = true;
    const int forbidden = (readers[letter] + n - 1) % n;
    const Scores scores(n, probs);
    const Row wanted = target ? scores.dense(target) : Row{};
    int forced = 0;
    for (int i = 0; i < n; ++i) forced += !allows[i * n + i];

    std::vector<Row> prefix;
    prefix.reserve(capacity);
    int legal = 0, compatible = 0, before = 0, compatible_before = 0;
    const auto visit = [&](std::array<int, 4> sites, std::array<int, 4> images) {
        int preimage = forbidden, covered = 0;
        bool allowed = true;
        for (int i = 0; i < 4 && sites[i] >= 0; ++i) {
            if (images[i] == forbidden) preimage = sites[i];
            allowed &= allows[sites[i] * n + images[i]] != 0;
            covered += !allows[sites[i] * n + sites[i]];
        }
        if (is_reader[preimage]) return;
        ++legal;
        const Row row = scores.score(Row{0, sites, images});
        const bool precedes = target && better(row, wanted);
        before += precedes;
        if (!allowed || covered != forced) return;
        ++compatible;
        compatible_before += precedes;
        if (static_cast<int>(prefix.size()) < capacity) {
            prefix.push_back(row);
            std::push_heap(prefix.begin(), prefix.end(), better);
        } else if (capacity && better(row, prefix.front())) {
            std::pop_heap(prefix.begin(), prefix.end(), better);
            prefix.back() = row;
            std::push_heap(prefix.begin(), prefix.end(), better);
        }
    };

    visit({-1, -1, -1, -1}, {-1, -1, -1, -1});
    if (letter != 0) {
        for (int x = 0; x < n; ++x)
            for (int y = x + 1; y < n; ++y)
                for (int z = y + 1; z < n; ++z) {
                    visit({x, y, z, -1}, {y, z, x, -1});
                    visit({x, y, z, -1}, {z, x, y, -1});
                    for (int t = z + 1; t < n; ++t) {
                        visit({x, y, z, t}, {y, x, t, z});
                        visit({x, y, z, t}, {z, t, x, y});
                        visit({x, y, z, t}, {t, z, y, x});
                    }
                }
    }
    std::sort_heap(prefix.begin(), prefix.end(), better);
    for (const Row& row : prefix) {
        std::iota(output, output + n, 0);
        for (int i = 0; i < 4 && row.sites[i] >= 0; ++i) output[row.sites[i]] = row.images[i];
        output += n;
    }
    counts[0] = legal;
    counts[1] = compatible;
    counts[2] = before + 1;
    counts[3] = compatible_before + 1;
    return static_cast<int>(prefix.size());
}
