// Rank-four certificates for the complete hidden-slope menu. Each rejected
// tuple has a nonzero determinant of four original homogeneous rows.
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
constexpr int size = 4;
constexpr int max_disclosed = 20;
constexpr int zero_position = 2 * max_disclosed;
using Vector = std::array<int, size>;
using Forms = std::array<Vector, zero_position + 1>;
using Matrix = std::array<Vector, size>;

template <int q>
int mod(std::int64_t x) {
    const int value = static_cast<int>(x % q);
    return value < 0 ? value + q : value;
}

std::int64_t det3(const std::array<std::array<std::int64_t, 3>, 3>& a) {
    return a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1])
         - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
         + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]);
}

std::int64_t determinant(const Matrix& a) {
    std::int64_t value = 0;
    for (int omit = 0; omit < size; ++omit) {
        std::array<std::array<std::int64_t, 3>, 3> minor{};
        for (int i = 1; i < size; ++i) {
            std::size_t next = 0;
            for (int j = 0; j < size; ++j) {
                if (j != omit) minor[i - 1][next++] = a[i][j];
            }
        }
        value += (omit % 2 ? -1 : 1) * a[0][omit] * det3(minor);
    }
    return value;
}

struct Window {
    std::vector<int> actions;
    std::vector<int> names;
    std::array<int, 83> first;

    void read() {
        int length, disclosed;
        std::cin >> length >> disclosed;
        if (disclosed > max_disclosed || disclosed > length || disclosed < 2) throw std::logic_error("length");
        actions.resize(length);
        names.resize(disclosed);
        for (auto& action : actions) std::cin >> action;
        for (auto& name : names) std::cin >> name;
        first.fill(-1);
        for (int t = 0; t < disclosed; ++t) {
            const int name = names[t];
            if (first.at(name) == -1) first[name] = t;
        }
    }
};

struct Row {
    int a, b, c, d;
};

std::vector<Row> equations(const Window& left, const Window& right) {
    std::vector<Row> result;
    for (const int offset : {0, max_disclosed}) {
        const auto& window = offset ? right : left;
        for (std::size_t t = 0; t < window.names.size(); ++t) {
            const int entry = static_cast<int>(t);
            const int other = window.first[window.names[t]];
            if (other != entry) {
                result.push_back({entry + offset, other + offset, zero_position, zero_position});
            }
        }
    }
    int anchor = -1;
    for (int name = 0; name < 83; ++name) {
        if (left.first[name] == -1 || right.first[name] == -1) continue;
        if (anchor == -1) anchor = name;
        else result.push_back({left.first[name], left.first[anchor], right.first[name] + max_disclosed,
                               right.first[anchor] + max_disclosed});
    }
    return result;
}

template <int q>
void write_forms(const Window& window, const Vector& slopes, int offset,
                 const std::array<int, q>& inverse, Forms& forms) {
    int u = 1;
    Vector position{};
    for (std::size_t t = 0; t < window.names.size(); ++t) {
        const int action = window.actions[t];
        position[action] = (position[action] + u) % q;
        forms[t + offset] = position;
        u = u * inverse[slopes[action]] % q;
    }
}

template <int q>
bool full_rank(const Forms& forms, const std::vector<Row>& equations, const std::array<int, q>& inverse) {
    Matrix basis{}, originals{};
    std::array<bool, size> occupied{};
    int rank = 0;
    for (const auto& equation : equations) {
        Vector original{};
        for (int j = 0; j < size; ++j) {
            original[j] = mod<q>(forms[equation.a][j] - forms[equation.b][j]
                                - forms[equation.c][j] + forms[equation.d][j]);
        }
        Vector trial = original;
        for (int j = 0; j < size; ++j) {
            if (!trial[j]) continue;
            if (occupied[j]) {
                const int scale = trial[j];
                for (int k = j; k < size; ++k) trial[k] = mod<q>(trial[k] - scale * basis[j][k]);
                continue;
            }
            const int scale = inverse[trial[j]];
            for (int k = j; k < size; ++k) trial[k] = trial[k] * scale % q;
            basis[j] = trial;
            occupied[j] = true;
            originals[rank++] = original;
            if (rank == size) {
                if (!mod<q>(determinant(originals))) throw std::logic_error("zero prune determinant");
                return true;
            }
            break;
        }
    }
    return false;
}

template <int q>
void scan(const Window& left, const Window& right, int a0, int a1, double budget, int limit) {
    const auto start = std::clock();
    const auto tests = equations(left, right);
    std::array<int, q> inverse{};
    for (int a = 1; a < q; ++a) {
        for (int x = 1; x < q; ++x) if (a * x % q == 1) inverse[a] = x;
    }
    Forms forms{};
    std::uint64_t visited = 0, retained = 0;
    const int lo0 = a0 ? a0 : 1, hi0 = a0 ? a0 : q - 1;
    const int lo1 = a1 ? a1 : 1, hi1 = a1 ? a1 : q - 1;
    for (int a = lo0; a <= hi0; ++a) {
        for (int b = lo1; b <= hi1; ++b) {
            for (int c = 1; c < q; ++c) {
                for (int d = 1; d < q; ++d) {
                    if ((visited & 511) == 0 &&
                        static_cast<double>(std::clock() - start) / CLOCKS_PER_SEC >= budget) {
                        std::cout << "CPU_CAP " << visited << ' ' << retained << '\n';
                        return;
                    }
                    ++visited;
                    const Vector slopes{a, b, c, d};
                    write_forms<q>(left, slopes, 0, inverse, forms);
                    write_forms<q>(right, slopes, max_disclosed, inverse, forms);
                    if (full_rank<q>(forms, tests, inverse)) continue;
                    ++retained;
                    std::cout << a << ' ' << b << ' ' << c << ' ' << d << '\n';
                    if (retained == static_cast<std::uint64_t>(limit)) {
                        std::cout << "MENU_CAP " << visited << ' ' << retained << '\n';
                        return;
                    }
                }
            }
        }
    }
    std::cout << "COMPLETE " << visited << ' ' << retained << '\n';
}
}  // namespace

int main() {
    int field, a0, a1, limit;
    double budget;
    std::cin >> field >> a0 >> a1 >> budget >> limit;
    Window left, right;
    left.read();
    right.read();
    if (field == 83) scan<83>(left, right, a0, a1, budget, limit);
    else if (field == 5) scan<5>(left, right, a0, a1, budget, limit);
    else throw std::logic_error("unsupported field");
}
