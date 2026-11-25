// Rank L1249 practice rows under explicit forbidden landing sites.
// Keep the v4w score and tie order.
#include <algorithm>
#include <array>
#include <cmath>
#include <numeric>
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

extern "C" int sd1786_rank(int n, int letter, int f, const int* banned, int banned_count,
                           const double* probs, int limit, int* output, int* count,
                           const int* reference, int* rank) {
    std::vector<bool> is_reader(n, false);
    for (int j = 0; j < banned_count; ++j) is_reader[banned[j]] = true;

    std::vector<double> logs(n * n);
    for (int i = 0; i < n * n; ++i) logs[i] = std::log(std::max(probs[i], 1e-250));
    double base = 0;
    for (int i = 0; i < n; ++i) base += logs[i * n + i];
    std::vector<double> deltas(n * n);
    for (int r = 0; r < n; ++r)
        for (int c = 0; c < n; ++c)
            deltas[r * n + c] = logs[r * n + c] - logs[r * n + r];
    auto delta = [&](int site, int image) { return deltas[site * n + image]; };

    const bool auditing = *rank != 0;
    std::vector<int> support;
    double reference_score = base;
    if (auditing) {
        for (int site = 0; site < n; ++site) {
            if (reference[site] != site) {
                support.push_back(site);
                reference_score += delta(site, reference[site]);
            }
        }
    }
    bool found = false;
    int ahead = 0;
    int order = 0;
    std::vector<Choice> best;
    best.reserve(limit);
    auto enter = [&](double score, int size, int x, int y, int z, int t,
                     int px, int py, int pz, int pt) {
        const int index = order++;
        if (auditing) {
            const std::array<int, 4> sites{x, y, z, t};
            const std::array<int, 4> images{px, py, pz, pt};
            const bool same = size == int(support.size()) &&
                std::equal(support.begin(), support.end(), sites.begin()) &&
                [&] {
                    for (int i = 0; i < size; ++i)
                        if (reference[sites[i]] != images[i]) return false;
                    return true;
                }();
            if (same) found = true;
            if (score > reference_score || (!found && score == reference_score)) ++ahead;
        }

        const bool full = int(best.size()) == limit;
        // Equal scores arrive in increasing enumeration order.
        if (full && score <= best.front().score) return;
        Choice row{score, index, size, {x, y, z, t}, {px, py, pz, pt}};
        if (full) {
            std::pop_heap(best.begin(), best.end(), better);
            best.back() = row;
        } else {
            best.push_back(row);
        }
        std::push_heap(best.begin(), best.end(), better);
    };
    if (!is_reader[f]) enter(base, 0, 0, 0, 0, 0, 0, 0, 0, 0);
    if (letter != 0) {
        const bool default_legal = !is_reader[f];
        for (int x = 0; x < n; ++x) {
            for (int y = x + 1; y < n; ++y) {
                const double xy = base + delta(x, y);
                const double xy_yx = xy + delta(y, x);
                for (int z = y + 1; z < n; ++z) {
                    const int which = f == x ? 0 : f == y ? 1 : f == z ? 2 : 3;
                    const double xz = base + delta(x, z);
                    if (which == 0 ? !is_reader[z] : which == 1 ? !is_reader[x] :
                        which == 2 ? !is_reader[y] : default_legal)
                        enter((xy + delta(y, z)) + delta(z, x), 3, x, y, z, 0, y, z, x, 0);
                    if (which == 0 ? !is_reader[y] : which == 1 ? !is_reader[z] :
                        which == 2 ? !is_reader[x] : default_legal)
                        enter((xz + delta(y, x)) + delta(z, y), 3, x, y, z, 0, z, x, y, 0);

                    const double zx = delta(z, x);
                    const double zy = delta(z, y);
                    const double yz = delta(y, z);
                    for (int t = z + 1; t < n; ++t) {
                        const bool no_site = f != t && default_legal;
                        if (which == 0 ? !is_reader[y] : which == 1 ? !is_reader[x] :
                            which == 2 ? !is_reader[t] : f == t ? !is_reader[z] : no_site)
                            enter((xy_yx + delta(z, t)) + delta(t, z), 4,
                                  x, y, z, t, y, x, t, z);
                        if (which == 0 ? !is_reader[z] : which == 1 ? !is_reader[t] :
                            which == 2 ? !is_reader[x] : f == t ? !is_reader[y] : no_site)
                            enter(((xz + delta(y, t)) + zx) + delta(t, y), 4,
                                  x, y, z, t, z, t, x, y);
                        if (which == 0 ? !is_reader[t] : which == 1 ? !is_reader[z] :
                            which == 2 ? !is_reader[y] : f == t ? !is_reader[x] : no_site)
                            enter((((base + delta(x, t)) + yz) + zy) + delta(t, x), 4,
                                  x, y, z, t, t, z, y, x);
                    }
                }
            }
        }
    }
    std::sort_heap(best.begin(), best.end(), better);
    for (const auto& row : best) {
        std::iota(output, output + n, 0);
        for (int i = 0; i < row.size; ++i) output[row.sites[i]] = row.images[i];
        output += n;
    }
    *count = order;
    *rank = found ? ahead + 1 : 0;
    return static_cast<int>(best.size());
}
