// Exact cover that grows the moved support only when an assigned triple needs it.
#include <algorithm>
#include <array>
#include <iostream>
#include <tuple>
#include <utility>
#include <vector>

namespace {
constexpr int capacity = 83;
constexpr int node_cap = 1'000'000;
using Arrows = std::vector<std::pair<int, int>>;
using Mask = std::array<bool, capacity>;
using Table = std::array<int, capacity>;
using Triple = std::array<int, 3>;

struct State {
    Mask support{}, fixed{};
    std::array<Mask, 3> used{};
    Table h{};
    int moves = 0, edges = 0, cycles = 0;

    State() { h.fill(-1); }

    bool closes(int x, int y) const {
        while (y != x && h[y] >= 0) y = h[y];
        return y == x;
    }

    int footprint() const { return moves + cycles + (moves > edges); }

    int growth(const Triple& row) const {
        return !support[row[0]] + !support[row[1]] + !support[row[2]];
    }

    void assign(const Triple& row) {
        cycles += closes(row[0], row[1]);
        for (int k = 0; k < 3; ++k) {
            int x = row[k];
            moves += !support[x];
            support[x] = true;
            used[k][x] = true;
        }
        h[row[0]] = row[1];
        ++edges;
    }
};

int modulo(int x, int q) { return (x % q + q) % q; }
int inverse(int a, int q) {
    for (int x = 1; x < q; ++x) {
        if (a * x % q == 1) return x;
    }
    return 0;
}

struct Chart {
    int a, b;
    State initial;
};

class Search {
  public:
    Search(int q, int cap, const Arrows& arrows) : q_(q), cap_(cap) {
        Mask sums{};
        for (auto [x, y] : arrows) {
            int s = (x + y) % q;
            if (sums[s]) return;
            sums[s] = true;
        }
        for (int a = 1; a < q - 1; ++a) {
            int ia = inverse(a, q), is = inverse(a + 1, q);
            for (int b = 0; b < q; ++b) {
                State state;
                for (auto [x, y] : arrows) {
                    int z = modulo((y - b) * ia, q);
                    if (x == z) state.fixed[x] = true;
                    else state.assign(Triple{x, z, modulo((x + y - b) * is, q)});
                }
                if (state.footprint() <= cap_) charts_.push_back({a, b, state});
            }
        }
        std::sort(charts_.begin(), charts_.end(), [](const Chart& a, const Chart& b) {
            return std::tuple(a.initial.footprint(), a.a, a.b) < std::tuple(b.initial.footprint(), b.a, b.b);
        });
    }

    void run() {
        for (const auto& chart : charts_) {
            if (capped_) break;
            prepare(chart.a);
            State result;
            if (!visit(chart.initial, result)) continue;
            std::cout << "SAT " << nodes_ << ' ' << charts_.size() << ' ' << chart.a << ' ' << chart.b << ' ' << result.footprint();
            for (int x = 0; x < q_; ++x) {
                int next = result.h[x] >= 0 ? result.h[x] : x;
                std::cout << ' ' << (chart.a * next + chart.b) % q_;
            }
            std::cout << '\n';
            return;
        }
        std::cout << (capped_ ? "UNKNOWN" : "UNSAT") << ' ' << nodes_ << ' ' << charts_.size() << '\n';
    }

  private:
    void prepare(int a) {
        if (a == prepared_) return;
        prepared_ = a;
        for (auto& side : rows_) {
            for (auto& list : side) list.clear();
        }
        int scale = inverse(a + 1, q_);
        for (int x = 0; x < q_; ++x) {
            for (int z = 0; z < q_; ++z) {
                if (x == z) continue;
                int w = (x + a * z) * scale % q_;
                Triple row{x, z, w};
                for (int kind = 0; kind < 3; ++kind) rows_[kind][row[kind]].push_back(row);
            }
        }
    }

    bool allowed(const State& state, const Triple& row) const {
        for (int k = 0; k < 3; ++k) {
            int x = row[k];
            if (state.fixed[x] || state.used[k][x]) return false;
        }
        int total = state.moves + state.growth(row);
        if (total + state.cycles >= cap_ + 1) return false;
        int remaining = total > state.edges + 1;
        return total + state.cycles + state.closes(row[0], row[1]) + remaining <= cap_;
    }

    bool visit(const State& state, State& answer) {
        if (state.edges == state.moves) {
            answer = state;
            return true;
        }
        if (nodes_ == node_cap) {
            capped_ = true;
            return false;
        }
        ++nodes_;
        std::vector<Triple> best;
        int lowest = q_ + 1;
        for (int kind = 0; kind < 3; ++kind) {
            for (int s = 0; s < q_; ++s) {
                if (!state.support[s] || state.used[kind][s]) continue;
                std::vector<Triple> current;
                for (const auto& row : rows_[kind][s]) {
                    if (allowed(state, row)) current.push_back(row);
                    if (static_cast<int>(current.size()) >= lowest) break;
                }
                if (current.empty()) return false;
                if (static_cast<int>(current.size()) < lowest) {
                    lowest = static_cast<int>(current.size());
                    best = std::move(current);
                }
            }
        }
        std::sort(best.begin(), best.end(), [&](const Triple& a, const Triple& b) {
            return std::pair(state.growth(a), a) < std::pair(state.growth(b), b);
        });
        for (const auto& row : best) {
            State next = state;
            next.assign(row);
            if (visit(next, answer)) return true;
            if (capped_) return false;
        }
        return false;
    }

    int q_, cap_;
    int prepared_ = 0, nodes_ = 0;
    bool capped_ = false;
    std::vector<Chart> charts_;
    std::array<std::array<std::vector<Triple>, capacity>, 3> rows_;
};
}  // namespace

int main() {
    int q, n;
    if (!(std::cin >> q >> n) || q < 5 || q > capacity || n < 0) return 2;
    for (int a = 1; a < q; ++a) {
        if (inverse(a, q) == 0) return 2;
    }
    for (int i = 0; i < n; ++i) {
        int cap, d;
        if (!(std::cin >> cap >> d) || cap < 0 || d < 0 || d > q) return 2;
        Arrows pairs(d);
        Mask xs{}, ys{};
        for (auto& [x, y] : pairs) {
            if (!(std::cin >> x >> y) || x < 0 || x >= q || y < 0 || y >= q || xs[x] || ys[y]) return 2;
            xs[x] = ys[y] = true;
        }
        Search(q, cap, pairs).run();
    }
}
