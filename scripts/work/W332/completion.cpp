#include <algorithm>
#include <array>
#include <bitset>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <iterator>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace {

constexpr int max_field = 83;
using Values = std::array<uint8_t, max_field + 1>;
using Arrow = std::pair<int, int>;

struct Field {
    int p;
    std::array<std::array<uint8_t, max_field>, max_field> products{};
    std::array<uint8_t, max_field> inverses{};

    explicit Field(int prime) : p(prime) {
        for (int a = 0; a < p; ++a) {
            for (int b = 0; b < p; ++b) {
                products[a][b] = (a * b) % p;
                if (products[a][b] == 1) {
                    inverses[a] = b;
                }
            }
        }
    }

    int add(int left, int right) const {
        const int sum = left + right;
        return sum >= p ? sum - p : sum;
    }

    int subtract(int left, int right) const {
        const int difference = left - right;
        return difference < 0 ? difference + p : difference;
    }

    void add_at(Values& row, int column, int value) const {
        row[column] = add(row[column], value);
    }
};

struct TimeLimit {};

class Budget {
public:
    explicit Budget(double seconds)
        : deadline_(std::clock() + seconds * CLOCKS_PER_SEC) {}

    void check() const {
        if (std::clock() >= deadline_) {
            throw TimeLimit{};
        }
    }

private:
    double deadline_;
};

struct LinearSpace {
    const Field& field;
    int width;
    std::array<Values, max_field> rows{};
    std::bitset<max_field> pivots;

    bool insert(Values row) {
        for (int col = 0; col < width; ++col) {
            const int factor = row[col];
            if (factor == 0) {
                continue;
            }
            if (!pivots[col]) {
                const auto& scale = field.products[field.inverses[factor]];
                for (int j = col; j <= width; ++j) {
                    row[j] = scale[row[j]];
                }
                rows[col] = row;
                pivots.set(col);
                return true;
            }
            const auto& scale = field.products[factor];
            for (int j = col + 1; j <= width; ++j) {
                row[j] = field.subtract(row[j], scale[rows[col][j]]);
            }
            row[col] = 0;
        }
        return row[width] == 0;
    }

    std::vector<Values> coordinate_forms(const std::vector<int>& free_labels) const {
        const int dimension = static_cast<int>(free_labels.size());
        std::vector<Values> forms(width);
        for (int i = 0; i < dimension; ++i) {
            forms[free_labels[i]][i] = 1;
        }
        for (int col = width - 1; col >= 0; --col) {
            if (!pivots[col]) {
                continue;
            }
            auto& reduced = forms[col];
            reduced[dimension] = rows[col][width];
            for (int j = col + 1; j < width; ++j) {
                if (rows[col][j] == 0) {
                    continue;
                }
                const auto& scale = field.products[rows[col][j]];
                for (int k = 0; k <= dimension; ++k) {
                    reduced[k] = field.subtract(reduced[k], scale[forms[j][k]]);
                }
            }
        }
        return forms;
    }
};

struct Difference {
    Values form{};
    int first;
    int second;
    int degree = 0;
    int sole_parameter = -1;
};

struct Branch {
    // At a split, omitted values are forbidden by a difference with one free term.
    int parameter = -1;
    std::vector<std::pair<int, Branch>> children;
    int first = -1;
    int second = -1;
};

class DistinctSearch {
public:
    DistinctSearch(const Field& field, const Budget& budget, int dimension)
        : field_(field), budget_(budget), dimension_(dimension), values_(dimension) {}

    bool solve(const std::vector<Values>& forms, Branch& proof) {
        std::vector<Difference> differences;
        for (int second = 1; second < static_cast<int>(forms.size()); ++second) {
            for (int first = 0; first < second; ++first) {
                Difference diff{{}, first, second};
                for (int i = 0; i <= dimension_; ++i) {
                    diff.form[i] = field_.subtract(forms[second][i], forms[first][i]);
                }
                recount(diff);
                differences.push_back(diff);
            }
        }
        return walk(differences, proof);
    }

    const std::vector<int>& values() const { return values_; }
    int nodes() const { return nodes_; }

private:
    const Field& field_;
    const Budget& budget_;
    int dimension_;
    std::vector<int> values_;
    int nodes_ = 0;

    void recount(Difference& diff) const {
        diff.degree = 0;
        for (int i = 0; i < dimension_; ++i) {
            if (diff.form[i] != 0) {
                ++diff.degree;
                diff.sole_parameter = i;
            }
        }
    }

    bool walk(const std::vector<Difference>& differences, Branch& proof) {
        if (nodes_++ % 128 == 0) {
            budget_.check();
        }
        std::vector<std::bitset<max_field>> blocked(dimension_);
        std::vector<int> activity(dimension_);
        for (const auto& diff : differences) {
            if (diff.degree == 0 && diff.form[dimension_] == 0) {
                proof.first = diff.first;
                proof.second = diff.second;
                return false;
            }
            if (diff.degree == 1) {
                const int i = diff.sole_parameter;
                const int minus_constant = field_.subtract(0, diff.form[dimension_]);
                blocked[i].set(field_.products[minus_constant][field_.inverses[diff.form[i]]]);
            }
            for (int i = 0; i < dimension_; ++i) {
                if (diff.form[i] != 0) {
                    activity[i] += dimension_ + 1 - diff.degree;
                }
            }
        }
        int chosen = -1;
        for (int i = 0; i < dimension_; ++i) {
            if (activity[i] && (chosen < 0 || blocked[i].count() > blocked[chosen].count()
                             || (blocked[i].count() == blocked[chosen].count()
                                 && activity[i] > activity[chosen]))) {
                chosen = i;
            }
        }
        if (chosen < 0) {
            return true;
        }
        proof.parameter = chosen;
        std::vector<Difference> residuals;
        residuals.reserve(differences.size());
        for (int value = 0; value < field_.p; ++value) {
            if (blocked[chosen][value]) {
                continue;
            }
            values_[chosen] = value;
            residuals.clear();
            for (auto diff : differences) {
                if (diff.form[chosen] != 0) {
                    diff.form[dimension_] = field_.add(
                        diff.form[dimension_], field_.products[value][diff.form[chosen]]);
                    diff.form[chosen] = 0;
                    --diff.degree;
                    if (diff.degree == 1) {
                        recount(diff);
                    }
                }
                if (diff.degree != 0 || diff.form[dimension_] == 0) {
                    residuals.push_back(diff);
                }
            }
            Branch child;
            if (walk(residuals, child)) {
                return true;
            }
            proof.children.emplace_back(value, std::move(child));
        }
        return false;
    }
};

struct Case {
    int prime;
    bool ledger;
    std::vector<std::vector<Arrow>> arrows;
    std::vector<std::vector<int>> slopes;
    std::vector<int> labels;

    void read(std::istream& source) {
        int generators;
        int slope_count;
        source >> prime >> generators >> slope_count >> ledger;
        arrows.resize(generators);
        slopes.assign(slope_count, std::vector<int>(generators));
        std::array<int, max_field> used{};
        for (auto& generator : arrows) {
            int count;
            source >> count;
            generator.resize(count);
            for (auto& [x, y] : generator) {
                source >> x >> y;
                used[x] = used[y] = 1;
            }
        }
        for (auto& tuple : slopes) {
            for (int& slope : tuple) {
                source >> slope;
            }
        }
        for (int i = 0; i < prime; ++i) {
            if (used[i]) {
                used[i] = static_cast<int>(labels.size());
                labels.push_back(i);
            }
        }
        for (auto& generator : arrows) {
            for (auto& [x, y] : generator) {
                x = used[x];
                y = used[y];
            }
        }
    }
};

struct Result {
    char kind = 'I';  // Inconsistent, Collision, Exhausted, or Witness.
    int dimension = 0;
    int nodes = 0;
    std::vector<int> coordinates;
    std::vector<int> intercepts;
    std::vector<int> free_labels;
    Branch proof;
};

bool build_equations(const Case& packet, const std::vector<int>& slopes, LinearSpace& system,
                     int anchors) {
    const auto& field = system.field;
    const int width = system.width;
    for (int i = 0; i < std::min(width, anchors); ++i) {
        Values row{};
        row[i] = 1;
        row[width] = i;
        if (!system.insert(row)) {
            throw std::logic_error("inconsistent anchors");
        }
    }
    for (std::size_t g = 0; g < packet.arrows.size(); ++g) {
        const auto& arrows = packet.arrows[g];
        if (arrows.empty()) {
            continue;
        }
        const auto [anchor_x, anchor_y] = arrows.front();
        const int slope = slopes[g];
        for (std::size_t i = 1; i < arrows.size(); ++i) {
            const auto [x, y] = arrows[i];
            Values row{};
            field.add_at(row, y, 1);
            field.add_at(row, x, field.p - slope);
            field.add_at(row, anchor_y, field.p - 1);
            field.add_at(row, anchor_x, slope);
            if (!system.insert(row)) {
                return false;
            }
        }
    }
    return true;
}

Result fixed_slopes(const Case& packet, const std::vector<int>& slopes, const Field& field,
                    const Budget& budget) {
    budget.check();
    const int width = static_cast<int>(packet.labels.size());
    LinearSpace system{field, width, {}, {}};
    Result result;
    if (!build_equations(packet, slopes, system, 2)) {
        return result;
    }
    std::vector<int> free_columns;
    for (int i = 0; i < width; ++i) {
        if (!system.pivots[i]) {
            free_columns.push_back(i);
            result.free_labels.push_back(packet.labels[i]);
        }
    }
    result.dimension = static_cast<int>(free_columns.size());
    const auto forms = system.coordinate_forms(free_columns);
    for (int second = 1; second < width; ++second) {
        for (int first = 0; first < second; ++first) {
            if (forms[first] == forms[second]) {
                result.kind = 'C';
                result.proof.first = first;
                result.proof.second = second;
                return result;
            }
        }
    }
    DistinctSearch search(field, budget, result.dimension);
    const bool solved = search.solve(forms, result.proof);
    result.nodes = search.nodes();
    if (!solved) {
        result.kind = 'E';
        return result;
    }
    result.kind = 'W';
    result.coordinates.assign(field.p, -1);
    std::bitset<max_field> occupied;
    for (int i = 0; i < width; ++i) {
        int value = forms[i][result.dimension];
        for (int j = 0; j < result.dimension; ++j) {
            value = field.add(value, field.products[forms[i][j]][search.values()[j]]);
        }
        if (occupied[value]) {
            throw std::logic_error("non-injective result");
        }
        occupied.set(value);
        result.coordinates[packet.labels[i]] = value;
    }
    int next = 0;
    for (int& value : result.coordinates) {
        if (value == -1) {
            while (occupied[next]) {
                ++next;
            }
            value = next++;
        }
    }
    for (std::size_t g = 0; g < packet.arrows.size(); ++g) {
        int intercept = 0;
        if (!packet.arrows[g].empty()) {
            const auto [x, y] = packet.arrows[g].front();
            intercept = field.subtract(result.coordinates[packet.labels[y]],
                                       field.products[slopes[g]][result.coordinates[packet.labels[x]]]);
        }
        result.intercepts.push_back(intercept);
    }
    return result;
}

void print_vector(const std::vector<int>& values) {
    std::cout << '[';
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i) {
            std::cout << ',';
        }
        std::cout << values[i];
    }
    std::cout << ']';
}

void print_proof(const Case& packet, const Result& result, const Branch& branch) {
    if (branch.parameter < 0) {
        print_vector({packet.labels[branch.first], packet.labels[branch.second]});
        return;
    }
    std::cout << '[' << result.free_labels[branch.parameter] << ",[";
    bool comma = false;
    for (const auto& [value, child] : branch.children) {
        if (comma) {
            std::cout << ',';
        }
        std::cout << '[' << value << ',';
        print_proof(packet, result, child);
        std::cout << ']';
        comma = true;
    }
    std::cout << "]]";
}

void run(const Case& packet, const Field& field, const Budget& budget) {
    std::array<int, 256> counts{};
    int visited = 0;
    bool complete = true;
    std::cout << "{\"ledger\":[";
    try {
        for (const auto& slopes : packet.slopes) {
            const auto result = fixed_slopes(packet, slopes, field, budget);
            if (result.kind == 'W') {
                ++counts['W'];
                std::cout << "],\"witness\":{\"slopes\":";
                print_vector(slopes);
                std::cout << ",\"coordinates\":";
                print_vector(result.coordinates);
                std::cout << ",\"intercepts\":";
                print_vector(result.intercepts);
                std::cout << ",\"dimension\":" << result.dimension
                          << ",\"nodes\":" << result.nodes << '}';
                break;
            }
            if (packet.ledger) {
                if (visited) {
                    std::cout << ',';
                }
                std::cout << "[\"" << result.kind << "\"," << result.dimension;
                if (result.kind != 'I') {
                    std::cout << ',';
                    print_proof(packet, result, result.proof);
                }
                std::cout << ']';
            }
            ++counts[result.kind];
            ++visited;
        }
    } catch (const TimeLimit&) {
        complete = false;
    }
    if (!counts['W']) {
        std::cout << "],\"witness\":null";
    }
    std::cout << ",\"counts\":{\"I\":" << counts['I'] << ",\"C\":" << counts['C']
              << ",\"E\":" << counts['E'] << ",\"W\":" << counts['W'] << '}'
              << ",\"complete\":" << (complete ? "true" : "false") << "}\n";
}

void run_ranks(const Case& packet, const Field& field, const Budget& budget, bool count_distinct) {
    bool complete = true;
    bool comma = false;
    std::cout << (count_distinct ? "{\"distinct_coordinates\":[" : "{\"dimensions\":[");
    try {
        for (const auto& slopes : packet.slopes) {
            budget.check();
            const int width = static_cast<int>(packet.labels.size());
            LinearSpace system{field, width, {}, {}};
            if (!build_equations(packet, slopes, system, 1)) {
                throw std::logic_error("homogeneous equations are inconsistent");
            }
            if (comma) {
                std::cout << ',';
            }
            const int dimension = width - static_cast<int>(system.pivots.count());
            if (count_distinct) {
                if (dimension > 1) {
                    throw std::logic_error("distinct count requires at most one free coordinate");
                }
                std::vector<int> free_columns;
                for (int i = 0; i < width; ++i) {
                    if (!system.pivots[i]) {
                        free_columns.push_back(i);
                    }
                }
                auto forms = system.coordinate_forms(free_columns);
                std::sort(forms.begin(), forms.end());
                std::cout << std::distance(forms.begin(), std::unique(forms.begin(), forms.end()));
            } else {
                std::cout << dimension;
            }
            comma = true;
        }
    } catch (const TimeLimit&) {
        complete = false;
    }
    std::cout << "],\"complete\":" << (complete ? "true" : "false") << "}\n";
}

}  // namespace

int main(int argc, char** argv) {
    std::ios::sync_with_stdio(false);
    const std::string mode = argc == 2 ? argv[1] : "";
    if (argc != 1 && mode != "--rank" && mode != "--distinct") {
        return 2;
    }
    double seconds;
    int cases;
    if (!(std::cin >> seconds >> cases)) {
        return 2;
    }
    Budget budget(seconds);
    Field field(5);
    for (int i = 0; i < cases; ++i) {
        Case packet;
        packet.read(std::cin);
        if (field.p != packet.prime) {
            field = Field(packet.prime);
        }
        if (!mode.empty()) {
            run_ranks(packet, field, budget, mode == "--distinct");
        } else {
            run(packet, field, budget);
        }
    }
    return 0;
}
