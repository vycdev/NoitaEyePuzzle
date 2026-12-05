// Enumerate complete maps in the short-rank affine residual normal form.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <vector>

namespace {
constexpr int q = 83;
constexpr int max_support = 11;
constexpr std::int64_t cap = 10'000'000;

using Slots = std::array<int, max_support>;
using Equations = std::array<std::array<int, max_support>, max_support>;

int residue(int x) { return (x % q + q) % q; }

struct Question {
    int rank_cap;
    int n;
    std::array<int, 5> x{}, y{};
    int rank = -1;
    int slope = 0, intercept = 0, u = 0, v = 1, t = 0;
    Slots points{}, move{};
};

struct Summary {
    std::int64_t systems = 0, consistent = 0, deficient = 0, distinct = 0;
};

class Census {
  public:
    Census(std::vector<Question>& questions, int maximum_rank, std::int64_t system_cap, bool early)
        : questions_(questions), maximum_rank_(maximum_rank), system_cap_(system_cap), early_(early) {
        for (int x = 1; x < q; ++x) {
            for (int y = 1; y < q; ++y) {
                if (x * y % q == 1) inv_[x] = y;
            }
        }
        for (auto& question : questions_) {
            int a = residue((question.y[1] - question.y[0]) * inv_[residue(question.x[1] - question.x[0])]);
            if (a == 0 || a == q - 1) continue;
            int b = residue(question.y[0] - a * question.x[0]);
            bool matches = true;
            for (int i = 2; i < question.n; ++i) matches &= (a * question.x[i] + b) % q == question.y[i];
            if (matches) {
                question.rank = 0;
                question.slope = a;
                question.intercept = b;
            }
        }
    }

    void go() {
        for (size_ = 2; size_ < maximum_rank_ && running(); ++size_) partitions(size_, 2);
    }

    bool capped() const { return capped_; }
    bool satisfied() const { return satisfied_; }
    std::int64_t free_assignments() const { return free_assignments_; }

  private:
    bool running() const { return !capped_ && !satisfied_; }

    void partitions(int remaining, int minimum) {
        if (remaining == 0) {
            rank_ = size_ + static_cast<int>(parts_.size());
            if (rank_ > maximum_rank_) return;
            int start = 0;
            for (int c : parts_) {
                for (int i = 0; i < c; ++i) move_[start + i] = start + (i + 1) % c;
                start += c;
            }
            summary_ = {};
            sum_permutations(0, 0);
            std::cout << "C " << parts_.size();
            for (int c : parts_) std::cout << ' ' << c;
            std::cout << ' ' << summary_.systems << ' ' << summary_.consistent << ' '
                      << summary_.deficient << ' ' << summary_.distinct << '\n';
            return;
        }
        for (int c = minimum; c <= remaining && running(); ++c) {
            parts_.push_back(c);
            partitions(remaining - c, c);
            parts_.pop_back();
        }
    }

    void sum_permutations(int i, int used) {
        if (i == size_) {
            for (int a = 1; a < q - 1 && running(); ++a) system(a);
            return;
        }
        for (int j = 0; j < size_ && running(); ++j) {
            if (j == i || j == move_[i] || (used & (1 << j))) continue;
            sums_[i] = j;
            sum_permutations(i + 1, used | (1 << j));
        }
    }

    void system(int a) {
        if (systems_ == system_cap_) {
            capped_ = true;
            return;
        }
        ++systems_;
        ++summary_.systems;
        Equations m{};
        int variables = size_ - 2;
        for (int i = 0; i < size_; ++i) {
            auto set = [&](int slot, int value) {
                if (slot == 1) m[i][variables] = residue(-value);
                if (slot >= 2) m[i][slot - 2] = residue(value);
            };
            set(i, 1);
            set(move_[i], a);
            set(sums_[i], -1 - a);
        }
        Slots pivots{}, free{};
        int row = 0, nfree = 0;
        for (int col = 0; col < variables; ++col) {
            int pivot = row;
            while (pivot < size_ && !m[pivot][col]) ++pivot;
            if (pivot == size_) {
                free[nfree++] = col;
                continue;
            }
            std::swap(m[row], m[pivot]);
            int scale = inv_[m[row][col]];
            for (int j = col; j <= variables; ++j) m[row][j] = m[row][j] * scale % q;
            for (int i = row + 1; i < size_; ++i) {
                int multiple = m[i][col];
                if (!multiple) continue;
                for (int j = col; j <= variables; ++j) m[i][j] = residue(m[i][j] - multiple * m[row][j]);
            }
            pivots[row++] = col;
        }
        for (int i = row; i < size_; ++i) {
            if (m[i][variables]) return;
        }
        ++summary_.consistent;
        if (nfree) ++summary_.deficient;
        Slots values{};
        enumerate_free(a, m, row, pivots, free, nfree, 0, values);
    }

    void enumerate_free(int a, const Equations& m, int rows, const Slots& pivots, const Slots& free,
                        int nfree, int index, Slots& values) {
        if (index < nfree) {
            for (int v = 0; v < q && running(); ++v) {
                values[free[index]] = v;
                enumerate_free(a, m, rows, pivots, free, nfree, index + 1, values);
            }
            return;
        }
        if (nfree && ++free_assignments_ > cap) {
            capped_ = true;
            return;
        }
        Slots points{};
        points[1] = 1;
        int variables = size_ - 2;
        for (int i = rows - 1; i >= 0; --i) {
            int x = m[i][variables];
            for (int col = pivots[i] + 1; col < variables; ++col) x -= m[i][col] * values[col];
            values[pivots[i]] = residue(x);
        }
        std::array<bool, q> used{};
        used[0] = used[1] = true;
        for (int i = 2; i < size_; ++i) {
            points[i] = values[i - 2];
            if (used[points[i]]) return;
            used[points[i]] = true;
        }
        ++summary_.distinct;
        inspect(a, points);
    }

    void inspect(int a, const Slots& points) {
        bool unresolved = false;
        for (const auto& test : questions_) unresolved |= test.rank < 0 && rank_ <= test.rank_cap;
        if (!unresolved) return;
        std::array<int, q> deflection{};
        for (int i = 0; i < size_; ++i) deflection[points[i]] = residue(a * (points[move_[i]] - points[i]));
        for (int v = 1; v < q; ++v) {
            std::array<int, q> deltas{};
            for (int x = 0; x < q; ++x) deltas[x] = v * deflection[x * inv_[v] % q] % q;
            for (auto& test : questions_) {
                if (test.rank >= 0 || rank_ > test.rank_cap) continue;
                std::array<int, 5> biases{};
                for (int i = 0; i < test.n; ++i) biases[i] = residue(test.y[i] - a * test.x[i]);
                for (int u = 0; u < q; ++u) {
                    int b = residue(biases[0] - deltas[(test.x[0] - u + q) % q]);
                    bool fit = true;
                    for (int i = 1; i < test.n; ++i) {
                        if ((b + deltas[(test.x[i] - u + q) % q]) % q != biases[i]) {
                            fit = false;
                            break;
                        }
                    }
                    if (!fit) continue;
                    test.rank = rank_;
                    test.slope = a;
                    test.intercept = b;
                    test.u = u;
                    test.v = v;
                    test.t = size_;
                    test.points = points;
                    test.move = move_;
                    break;
                }
            }
            if (early_ && std::all_of(questions_.begin(), questions_.end(), [](const Question& test) {
                    return test.rank >= 0;
                })) {
                satisfied_ = true;
                return;
            }
        }
    }

    std::vector<Question>& questions_;
    int maximum_rank_;
    std::int64_t system_cap_;
    bool early_;
    std::array<int, q> inv_{};
    Slots move_{}, sums_{};
    std::vector<int> parts_;
    Summary summary_;
    int size_ = 0, rank_ = 0;
    std::int64_t systems_ = 0, free_assignments_ = 0;
    bool capped_ = false, satisfied_ = false;
};
}  // namespace

int main() {
    int count, maximum_rank;
    std::int64_t system_cap;
    bool early;
    if (!(std::cin >> count >> maximum_rank >> system_cap >> early) || count < 1 ||
        maximum_rank < 2 || maximum_rank > max_support + 1 || system_cap < 1) return 2;
    std::vector<Question> questions(count);
    for (auto& t : questions) {
        if (!(std::cin >> t.rank_cap >> t.n) || t.n < 2 || t.n > 5) return 2;
        for (int i = 0; i < t.n; ++i) {
            if (!(std::cin >> t.x[i] >> t.y[i]) || t.x[i] < 0 || t.x[i] >= q || t.y[i] < 0 || t.y[i] >= q) return 2;
        }
    }
    Census census(questions, maximum_rank, system_cap, early);
    census.go();
    std::cout << "Z " << census.capped() << ' ' << census.satisfied() << ' ' << census.free_assignments() << '\n';
    for (const auto& t : questions) {
        std::cout << "Q " << t.rank << ' ' << t.slope << ' ' << t.intercept << ' ' << t.u << ' ' << t.v << ' ' << t.t;
        for (int i = 0; i < t.t; ++i) std::cout << ' ' << t.points[i] << ' ' << t.move[i];
        std::cout << '\n';
    }
}
