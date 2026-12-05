// Independent ceiling audit using the images of infinity, zero and one.
#include <array>
#include <iostream>
#include <utility>
#include <vector>

namespace {
constexpr int q = 83;
using Point = std::pair<int, int>;
using Edges = std::vector<std::pair<int, int>>;
using Perm = std::array<int, q + 1>;
using Values = std::array<int, 3>;

Point coord(int x) { return x == q ? Point{1, 0} : Point{x, 1}; }
int mod(int x) { return (x % q + q) % q; }
int det(Point u, Point v) { return u.first * v.second - u.second * v.first; }

struct Best {
    Values value{-2, -2, -2};
    Values ties{};

    void record(const Values& current) {
        for (int i = 0; i < 3; ++i) {
            if (current[i] > value[i]) {
                value[i] = current[i];
                ties[i] = 1;
            } else if (current[i] == value[i]) {
                ++ties[i];
            }
        }
    }

    void print() const {
        for (int i = 0; i < 3; ++i) std::cout << ' ' << value[i] << ' ' << ties[i];
    }
};

void accumulate(const Edges& edges, const Perm& chart, const Perm& inverse,
                std::vector<Best>& any, std::vector<Best>& affine) {
    std::array<bool, q + 1> seen_x{}, seen_y{}, candidate{}, seen_sum{};
    std::array<int, q> buckets{};
    int intersections = chart[q] == q, observed = 0, distinct_sums = 0;
    bool sum_conflict = false;
    seen_x[q] = seen_y[q] = true;
    for (int x = 0; x < q; ++x) {
        if (chart[x] == q) continue;
        candidate[x] = true;
        distinct_sums += !buckets[(x + chart[x]) % q]++;
    }
    auto consume = [&](int x) {
        if (!candidate[x]) return;
        candidate[x] = false;
        int s = (x + chart[x]) % q;
        distinct_sums -= (--buckets[s] == 0 && !seen_sum[s]);
    };
    auto publish = [&](int d) {
        const int free = q - d - (d + 1) + intersections;
        Values values{observed, observed + free, sum_conflict ? -1 : observed + distinct_sums};
        any[d].record(values);
        if (chart[q] == q) affine[d].record(values);
    };
    publish(0);
    int d = 0;
    for (auto [x, y] : edges) {
        observed += chart[x] == y;
        intersections += seen_y[chart[x]];
        seen_x[x] = true;
        intersections += seen_x[inverse[y]];
        seen_y[y] = true;
        consume(x);
        consume(inverse[y]);
        int s = (x + y) % q;
        sum_conflict |= seen_sum[s];
        distinct_sums -= !seen_sum[s] && buckets[s];
        seen_sum[s] = true;
        publish(++d);
    }
}
}  // namespace

int main() {
    int n;
    if (!(std::cin >> n) || n < 0) return 2;
    std::vector<Edges> all(n);
    std::vector<std::vector<Best>> affine(n), projective(n);
    for (int i = 0; i < n; ++i) {
        int d;
        if (!(std::cin >> d) || d < 0 || d > q) return 2;
        all[i].resize(d);
        affine[i].resize(d + 1);
        projective[i].resize(d + 1);
        std::array<bool, q> domains{}, images{};
        for (auto& [x, y] : all[i]) {
            if (!(std::cin >> x >> y) || x < 0 || x >= q || y < 0 || y >= q || domains[x] || images[y]) return 2;
            domains[x] = images[y] = true;
        }
    }
    Perm inv{};
    for (int x = 1; x < q; ++x) {
        for (int y = 1; y < q; ++y) {
            if (x * y % q == 1) inv[x] = y;
        }
    }
    for (int u = 0; u <= q; ++u) {
        Point U = coord(u);
        for (int v = 0; v <= q; ++v) {
            if (v == u) continue;
            Point V = coord(v);
            for (int w = 0; w <= q; ++w) {
                if (w == u || w == v) continue;
                Point W = coord(w);
                int p = det(W, V), s = det(U, W);
                int a = mod(p * U.first), b = mod(s * V.first);
                int c = mod(p * U.second), d = mod(s * V.second);
                Perm chart{}, inverse{};
                chart[q] = u;
                inverse[u] = q;
                for (int x = 0; x < q; ++x) {
                    int denominator = (c * x + d) % q;
                    int y = denominator ? (a * x + b) * inv[denominator] % q : q;
                    chart[x] = y;
                    inverse[y] = x;
                }
                if (chart[0] != v || chart[1] != w) return 1;
                for (int i = 0; i < n; ++i) accumulate(all[i], chart, inverse, projective[i], affine[i]);
            }
        }
    }
    for (int i = 0; i < n; ++i) {
        for (int d = 0; d < static_cast<int>(affine[i].size()); ++d) {
            std::cout << i << ' ' << d;
            affine[i][d].print();
            projective[i][d].print();
            std::cout << '\n';
        }
    }
}
