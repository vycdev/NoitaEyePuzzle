// Independent census for two missing slopes. Compose forward affine
// positions, eliminate resets by coordinate differences, and use direct
// injective binding to verify every surviving selector assignment.
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <tuple>
#include <vector>

namespace {
constexpr int q = 83;
constexpr int size = 4;
using Vector = std::array<int, size>;
using Index = std::array<int, q>;
using Trace = std::vector<Vector>;

int mod(int x) {
    const int remainder = x % q;
    return remainder < 0 ? remainder + q : remainder;
}

Index inverses() {
    Index values{};
    for (int a = 1; a < q; ++a) {
        for (int b = 1; b < q; ++b) {
            if (a * b % q == 1) {
                values[a] = b;
                break;
            }
        }
    }
    return values;
}
const Index inverse = inverses();

struct Cap {};

class Budget {
    std::clock_t start = std::clock();
    int calls = 0;
public:
    void visit() {
        if ((++calls & 4095) == 0 && std::clock() - start >= 60 * CLOCKS_PER_SEC) {
            throw Cap{};
        }
    }
};

struct Window {
    std::vector<int> sequence;
    std::vector<int> prefix;
    Index first;
    std::vector<std::pair<int, int>> repeats;

    void read() {
        int length, disclosed;
        std::cin >> length >> disclosed;
        if (length != 32 || disclosed != 20) throw std::logic_error("unexpected framing");
        sequence.resize(length);
        prefix.resize(disclosed);
        for (auto& action : sequence) std::cin >> action;
        for (auto& label : prefix) std::cin >> label;
        first.fill(-1);
        for (int t = 0; t < disclosed; ++t) {
            const int label = prefix[t];
            if (first.at(label) == -1) first[label] = t;
            else repeats.emplace_back(t, first[label]);
        }
    }

    Trace compose(const Vector& slopes) const {
        int a_total = 1;
        Vector intercepts{};
        Trace output;
        output.reserve(sequence.size());
        for (const int p : sequence) {
            const int a = slopes.at(p);
            a_total = a_total * a % q;
            for (int j = 0; j < size; ++j) intercepts[j] = mod(a * (intercepts[j] - (j == p)));
            Vector emission{};
            for (int j = 0; j < size; ++j) emission[j] = mod(-intercepts[j] * inverse[a_total]);
            output.push_back(emission);
        }
        return output;
    }
};

int point(const Vector& weights, const Vector& selectors) {
    int value = 0;
    for (int j = 0; j < size; ++j) value += weights[j] * selectors[j];
    return mod(value);
}

struct Chart {
    Index coords, labels;

    Chart() {
        coords.fill(-1);
        labels.fill(-1);
    }

    bool bind(const Window& window, const Trace& trace, const Vector& r, int shift) {
        for (std::size_t t = 0; t < window.prefix.size(); ++t) {
            const int c = point(trace[t], r) + shift;
            const int x = c >= q ? c - q : c;
            const int g = window.prefix[t];
            if (coords[g] == x) continue;
            if (coords[g] >= 0 || labels[x] >= 0) return false;
            coords[g] = x;
            labels[x] = g;
        }
        return true;
    }
};

struct Equations {
    // Columns 0–2 are the selectors left after the gauge, column 3 is the RHS.
    std::array<Vector, 3> pivots{};
    std::array<bool, 3> present{};
    std::array<int, 3> unknowns{};
    int fixed_id, fixed_value;

    Equations(int fixed_id, int fixed_value) : fixed_id(fixed_id), fixed_value(fixed_value) {
        std::size_t k = 0;
        for (int j = 0; j < size; ++j) {
            if (j != fixed_id) unknowns[k++] = j;
        }
    }

    bool impose(const Vector& a, const Vector& b, const Vector& c, const Vector& d) {
        Vector row{};
        const auto coefficient = [&](int j) { return mod(a[j] - b[j] - c[j] + d[j]); };
        for (int j = 0; j < 3; ++j) row[j] = coefficient(unknowns[j]);
        row[3] = mod(-fixed_value * coefficient(fixed_id));
        for (int j = 2; j >= 0; --j) {
            if (!row[j]) continue;
            if (!present[j]) {
                const int scale = inverse[row[j]];
                for (auto& x : row) x = x * scale % q;
                pivots[j] = row;
                present[j] = true;
                return true;
            }
            const int factor = row[j];
            for (int k = 0; k < size; ++k) row[k] = mod(row[k] - factor * pivots[j][k]);
        }
        return row[3] == 0;
    }

    template <class Accept>
    void visit(Vector& r, int j, Accept& accept, Budget& budget) const {
        budget.visit();
        if (j == 3) {
            accept(r);
            return;
        }
        int first = 1, last = q - 1;
        if (present[j]) {
            int rhs = pivots[j][3];
            for (int k = 0; k < j; ++k) rhs -= pivots[j][k] * r[unknowns[k]];
            first = last = mod(rhs);
        }
        for (int x = first; x <= last; ++x) {
            if (x == 0 || x == fixed_value) continue;
            bool duplicate = false;
            for (int k = 0; k < j; ++k) duplicate |= r[unknowns[k]] == x;
            if (duplicate) continue;
            r[unknowns[j]] = x;
            visit(r, j + 1, accept, budget);
        }
    }
};

struct Summary {
    std::uint64_t total = 0;
    std::vector<std::tuple<int, int, std::uint64_t>> branches;
    std::vector<int> forecasts;

    void include(const Window& left, const Window& right, const Trace& ltrace, const Trace& rtrace,
                 const Vector& r, int lo, int ro, const Chart& chart) {
        std::vector<int> emitted;
        for (std::size_t i = left.prefix.size(); i < ltrace.size(); ++i) {
            emitted.push_back(chart.labels[(point(ltrace[i], r) + lo) % q]);
        }
        for (std::size_t i = right.prefix.size(); i < rtrace.size(); ++i) {
            emitted.push_back(chart.labels[(point(rtrace[i], r) + ro) % q]);
        }
        if (total++ == 0) {
            forecasts = std::move(emitted);
        } else {
            for (std::size_t i = 0; i < forecasts.size(); ++i) {
                if (forecasts[i] != emitted[i]) forecasts[i] = -1;
            }
        }
    }

    void write() const {
        std::cout << total << ' ' << branches.size();
        for (const auto& [first, second, n] : branches) std::cout << ' ' << first << ' ' << second << ' ' << n;
        for (const int name : forecasts) std::cout << ' ' << name;
        std::cout << '\n';
    }
};

Summary solve(const Window& left, const Window& right, Vector slopes) {
    Budget budget;
    std::vector<int> shared;
    for (int name = 0; name < q; ++name) {
        if (left.first[name] >= 0 && right.first[name] >= 0) shared.push_back(name);
    }
    const int anchored = left.sequence[1];
    const Vector zero{};
    Summary summary;
    for (int a = 1; a < q; ++a) {
        slopes[2] = a;
        for (int b = 1; b < q; ++b) {
            budget.visit();
            slopes[3] = b;
            const Trace ltrace = left.compose(slopes);
            const Trace rtrace = right.compose(slopes);
            Equations equations(anchored, slopes[left.sequence[0]]);
            bool viable = true;
            for (const auto& [i, j] : left.repeats) {
                if (!equations.impose(ltrace[i], ltrace[j], zero, zero)) {
                    viable = false;
                    break;
                }
            }
            if (!viable) continue;
            for (const auto& [i, j] : right.repeats) {
                if (!equations.impose(rtrace[i], rtrace[j], zero, zero)) {
                    viable = false;
                    break;
                }
            }
            if (!viable) continue;
            for (std::size_t k = 1; k < shared.size(); ++k) {
                const int ref = shared.front(), name = shared[k];
                if (!equations.impose(ltrace[left.first[name]], ltrace[left.first[ref]],
                                      rtrace[right.first[name]], rtrace[right.first[ref]])) {
                    viable = false;
                    break;
                }
            }
            if (!viable) continue;

            const auto prior = summary.total;
            auto accept = [&](const Vector& r) {
                const int lo = mod(-point(ltrace[0], r));
                Chart left_chart;
                if (!left_chart.bind(left, ltrace, r, lo)) return;
                int begin = 0, end = q;
                if (!shared.empty()) {
                    const int g = shared.front();
                    begin = mod(left_chart.coords[g] - point(rtrace[right.first[g]], r));
                    end = begin + 1;
                }
                for (int ro = begin; ro < end; ++ro) {
                    budget.visit();
                    Chart joined = left_chart;
                    if (joined.bind(right, rtrace, r, ro)) {
                        summary.include(left, right, ltrace, rtrace, r, lo, ro, joined);
                    }
                }
            };
            Vector r{};
            r[anchored] = equations.fixed_value;
            equations.visit(r, 0, accept, budget);
            if (summary.total > prior) summary.branches.emplace_back(a, b, summary.total - prior);
        }
    }
    return summary;
}
}  // namespace

int main() {
    int q_input;
    while (std::cin >> q_input) {
        if (q_input != q) throw std::logic_error("unexpected field");
        Vector slopes{};
        for (auto& value : slopes) std::cin >> value;
        if (slopes[2] || slopes[3]) throw std::logic_error("unexpected supplied slope");
        Window left, right;
        left.read();
        right.read();
        try {
            solve(left, right, slopes).write();
        } catch (const Cap&) {
            std::cout << "CAP\n";
        }
    }
}
