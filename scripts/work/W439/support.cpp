// Maximum retained arrows under the compulsory-site limit and its replay.
#include <bitset>
#include <cstdint>
#include <iostream>
#include <set>
#include <string>
#include <utility>
#include <vector>

namespace {
using Sites = std::bitset<83>;
using Selection = std::uint32_t;
using Receipt = std::uint64_t;
using Arrows = std::vector<std::pair<int, int>>;

Receipt token(Selection mask, int chart, bool show_charts) {
    return show_charts ? (Receipt{mask} << 13) | static_cast<Receipt>(chart) : mask;
}

struct Row {
    Sites moved, fixed;
    Selection bit;
};

int inverse(int a, int q) {
    for (int i = 1; i < q; ++i) {
        if (a * i % q == 1) return i;
    }
    return 0;
}

int mod(int x, int q) { return (x % q + q) % q; }

class Primary {
  public:
    Primary(int q, int cap, const Arrows& arrows, int requested, bool show_charts)
        : q_(q), cap_(cap), requested_(requested), show_charts_(show_charts), arrows_(arrows) {}

    void run() {
        for (int a = 1; a < q_ - 1; ++a) {
            int ia = inverse(a, q_), ij = inverse(a + 1, q_);
            for (int b = 0; b < q_; ++b) {
                chart_ = (a - 1) * q_ + b;
                fixed_.clear();
                moved_.clear();
                unsigned i = 0;
                for (auto [x, y] : arrows_) {
                    auto bit = Selection{1} << i++;
                    int z = mod((y - b) * ia, q_);
                    if (z == x) {
                        fixed_.emplace_back(x, bit);
                    } else {
                        Sites s;
                        s.set(x).set(z).set((x + a * z) * ij % q_);
                        moved_.emplace_back(s, bit);
                    }
                }
                visit(0, {}, 0, 0);
            }
        }
    }

    int best() const { return best_; }
    const std::set<Receipt>& masks() const { return masks_; }

  private:
    void visit(int first, const Sites& sites, Selection chosen, int count) {
        int kept = count;
        auto selection = chosen;
        for (auto [x, bit] : fixed_) {
            if (!sites[x]) {
                ++kept;
                selection |= bit;
            }
        }
        int goal = requested_ < 0 ? best_ : requested_;
        if (kept + static_cast<int>(moved_.size()) - first < goal) return;
        if (requested_ < 0) {
            if (kept > best_) {
                best_ = kept;
                masks_.clear();
            }
            if (kept == best_) masks_.insert(token(selection, chart_, show_charts_));
        } else {
            if (kept >= requested_) {
                Selection available = selection ^ chosen;
                for (auto part = available;; part = (part - 1) & available) {
                    if (count + static_cast<int>(std::bitset<32>(part).count()) == requested_) {
                        masks_.insert(token(chosen | part, chart_, show_charts_));
                    }
                    if (part == 0) break;
                }
            }
            if (count == requested_) return;
        }
        for (int j = first; j < static_cast<int>(moved_.size()); ++j) {
            const auto& [extra, bit] = moved_[j];
            auto next = sites | extra;
            if (static_cast<int>(next.count()) <= cap_) visit(j + 1, next, chosen | bit, count + 1);
        }
    }

    int q_, cap_, requested_, best_ = -1, chart_ = 0;
    bool show_charts_;
    const Arrows& arrows_;
    std::vector<std::pair<int, Selection>> fixed_;
    std::vector<std::pair<Sites, Selection>> moved_;
    std::set<Receipt> masks_;
};

struct Half {
    Sites moving, fixed;
    Selection chosen = 0;
};

using Buckets = std::vector<std::vector<Half>>;

void enumerate(const std::vector<Row>& rows, int pos, int end, int used, int cap,
               const Half& state, Buckets& by_count) {
    if (pos == end) {
        by_count[used].push_back(state);
        return;
    }
    enumerate(rows, pos + 1, end, used, cap, state, by_count);
    auto active = state.moving | rows[pos].moved;
    auto fixed = state.fixed | rows[pos].fixed;
    if (static_cast<int>(active.count()) <= cap && (active & fixed).none()) {
        enumerate(rows, pos + 1, end, used + 1, cap,
                  {active, fixed, state.chosen | rows[pos].bit}, by_count);
    }
}

std::set<Receipt> replay(int q, int cap, const Arrows& arrows, const std::vector<int>& sizes, bool show_charts) {
    std::set<Receipt> retained;
    int d = static_cast<int>(arrows.size()), mid = d / 2;
    for (int a = 1; a < q - 1; ++a) {
        int ij = inverse(a + 1, q);
        for (int b = 0; b < q; ++b) {
            std::vector<Row> rows;
            for (int i = 0; i < d; ++i) {
                auto [x, y] = arrows[i];
                int u = (a * x + b) % q;
                Row entry{{}, {}, Selection{1} << i};
                if (y == u) entry.fixed.set(u);
                else entry.moved.set(u).set(y).set((u + a * y) * ij % q);
                rows.push_back(entry);
            }
            Buckets left(mid + 1), right(d - mid + 1);
            enumerate(rows, 0, mid, 0, cap, {}, left);
            enumerate(rows, mid, d, 0, cap, {}, right);
            for (int size : sizes) {
                for (int c = 0; c <= mid; ++c) {
                    if (size - c < 0 || size - c > d - mid) continue;
                    for (const auto& one : left[c]) {
                        for (const auto& two : right[size - c]) {
                            if ((one.fixed & two.moving).any() || (two.fixed & one.moving).any()) continue;
                            if (static_cast<int>((one.moving | two.moving).count()) > cap) continue;
                            retained.insert(token(one.chosen | two.chosen, (a - 1) * q + b, show_charts));
                        }
                    }
                }
            }
        }
    }
    return retained;
}
}  // namespace

int main(int argc, char** argv) {
    if (argc > 2) return 2;
    bool show_charts = argc == 2 && std::string(argv[1]) == "charts";
    int q, n;
    if (!(std::cin >> q >> n) || q < 5 || q > 83 || n < 0) return 2;
    for (int j = 0; j < n; ++j) {
        int cap, d;
        if (!(std::cin >> cap >> d) || cap < 0 || cap >= q || d < 0 || d > 20) return 2;
        Arrows arrows(d);
        for (auto& [x, y] : arrows) {
            if (!(std::cin >> x >> y) || x < 0 || x >= q || y < 0 || y >= q) return 2;
        }
        int requested = -1;
        if (argc == 2 && (!(std::cin >> requested) || requested < 0 || requested > d)) return 2;
        Primary test(q, cap, arrows, requested, show_charts);
        test.run();
        auto sizes = requested < 0 ? std::vector<int>{test.best(), test.best() + 1}
                                   : std::vector<int>{requested};
        if (replay(q, cap, arrows, sizes, show_charts) != test.masks()) return 3;
        std::cout << (requested < 0 ? test.best() : requested);
        for (auto mask : test.masks()) std::cout << ' ' << mask;
        std::cout << '\n';
    }
}
