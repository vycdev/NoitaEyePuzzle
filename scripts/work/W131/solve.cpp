// Fixed-support affine chart feasibility. Python supplies registered arrows and
// an independently reconstructed list of physical cells for witness replay.
#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

constexpr int WIDTH = 90;
constexpr int BRANCH_CAP = 5000;
using Row = std::array<uint8_t, WIDTH>;
using Arrow = std::pair<int, int>;
using Maps = std::vector<std::vector<Arrow>>;

void require(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}

template<int P> uint8_t mod(int value) {
    const int residue = value % P;
    return static_cast<uint8_t>(residue < 0 ? residue + P : residue);
}

template<int P> std::array<uint8_t, P> inverse_table() {
    std::array<uint8_t, P> table{};
    for (int x = 1; x < P; ++x) {
        for (int y = 1; y < P; ++y) {
            if (x * y % P == 1) {
                table[x] = static_cast<uint8_t>(y);
                break;
            }
        }
    }
    return table;
}

template<int P> const auto INVERSE = inverse_table<P>();

template<int P> void add_scaled(Row& target, const Row& source, int factor, int width) {
    for (int col = 0; col < width; ++col) {
        target[col] = mod<P>(target[col] + factor * source[col]);
    }
}

struct Edge {
    int from;
    int to;
    int map;
};

struct TreeStep {
    int parent;
    int child;
    int map;
    bool forward;
};

struct Packet {
    std::vector<int> labels;
    Maps maps;
    Maps physical;
    std::vector<Edge> chords;
    std::vector<TreeStep> steps;
    std::vector<int> roots;
    std::vector<int> shift_column;
    int forest_variables;

    Packet(int order, const Maps& original, const Maps& replay)
        : maps(original), physical(replay) {
        for (const auto& map : original) {
            for (const auto [from, to] : map) {
                labels.push_back(from);
                labels.push_back(to);
            }
        }
        std::sort(labels.begin(), labels.end());
        labels.erase(std::unique(labels.begin(), labels.end()), labels.end());
        for (int label = 0; labels.size() < 2 && label < order; ++label) {
            if (std::find(labels.begin(), labels.end(), label) == labels.end()) {
                labels.push_back(label);
            }
        }
        std::sort(labels.begin(), labels.end());
        const auto rank = [&](int label) {
            const auto where = std::lower_bound(labels.begin(), labels.end(), label);
            require(where != labels.end() && *where == label, "replay label absent");
            return static_cast<int>(where - labels.begin());
        };
        for (Maps* table : {&maps, &physical}) {
            for (auto& map : *table) {
                for (auto& [from, to] : map) {
                    from = rank(from);
                    to = rank(to);
                }
            }
        }

        std::vector<Edge> edges;
        std::vector<std::vector<int>> adjacency(labels.size());
        for (int i = 0; i < static_cast<int>(maps.size()); ++i) {
            for (const auto [from, to] : maps[i]) {
                adjacency[from].push_back(static_cast<int>(edges.size()));
                if (from != to) adjacency[to].push_back(static_cast<int>(edges.size()));
                edges.push_back({from, to, i});
            }
        }
        std::vector<bool> visited(labels.size()), tree(edges.size());
        for (int root = 0; root < static_cast<int>(labels.size()); ++root) {
            if (visited[root]) continue;
            roots.push_back(root);
            std::vector<int> queue{root};
            visited[root] = true;
            for (size_t position = 0; position < queue.size(); ++position) {
                const int parent = queue[position];
                for (const int index : adjacency[parent]) {
                    const auto [from, to, map] = edges[index];
                    const bool forward = from == parent;
                    const int child = forward ? to : from;
                    if (visited[child]) continue;
                    visited[child] = true;
                    tree[index] = true;
                    queue.push_back(child);
                    steps.push_back({parent, child, map, forward});
                }
            }
        }
        for (size_t i = 0; i < edges.size(); ++i) {
            if (!tree[i]) chords.push_back(edges[i]);
        }
        forest_variables = static_cast<int>(roots.size());
        for (const auto& map : maps) {
            shift_column.push_back(map.empty() ? -1 : forest_variables++);
        }
        require(forest_variables + 1 <= WIDTH, "too many forest variables");
    }
};

struct Projection {
    bool consistent = true;
    int dimension = 0;
    std::vector<Row> coordinates;
};

// Incremental forward echelon by leftmost nonzero entry, following the sparse
// insertion in scripts/affine_isomorph_slopes.py with an explicit RHS.
template<int P> Projection differenced(const Packet& packet, const std::vector<int>& slopes) {
    const int n = static_cast<int>(packet.labels.size());
    std::array<Row, WIDTH> pivots;
    std::array<bool, WIDTH> present{};
    const auto insert = [&](Row row) {
        for (int col = 0; col < n; ++col) {
            const int factor = row[col];
            if (!factor) continue;
            if (!present[col]) {
                const int inverse = INVERSE<P>[factor];
                for (int j = col; j <= n; ++j) row[j] = mod<P>(row[j] * inverse);
                pivots[col] = row;
                present[col] = true;
                return true;
            }
            for (int j = col + 1; j <= n; ++j) {
                row[j] = mod<P>(row[j] - factor * pivots[col][j]);
            }
        }
        return row[n] == 0;
    };
    Row gauge{};
    gauge[0] = 1;
    insert(gauge);
    gauge[0] = 0;
    gauge[1] = gauge[n] = 1;
    insert(gauge);

    for (size_t i = 0; i < packet.maps.size(); ++i) {
        const auto& map = packet.maps[i];
        if (map.empty()) continue;
        const auto [base_from, base_to] = map.front();
        Row base{};
        base[base_from] = mod<P>(slopes[i]);
        base[base_to] = mod<P>(base[base_to] - 1);
        for (size_t index = 1; index < map.size(); ++index) {
            const auto [from, to] = map[index];
            Row row = base;
            row[from] = mod<P>(row[from] - slopes[i]);
            row[to] = mod<P>(row[to] + 1);
            if (!insert(row)) return {false, 0, {}};
        }
    }

    Projection out;
    out.coordinates.resize(n);
    for (int col = 0; col < n; ++col) {
        if (!present[col]) out.coordinates[col][++out.dimension] = 1;
    }
    for (int col = n - 1; col >= 0; --col) {
        if (!present[col]) continue;
        Row& coordinate = out.coordinates[col];
        coordinate[0] = pivots[col][n];
        for (int j = col + 1; j < n; ++j) {
            if (pivots[col][j]) {
                add_scaled<P>(coordinate, out.coordinates[j], -pivots[col][j], out.dimension + 1);
            }
        }
    }
    return out;
}

// Independent elimination: retain translations, substitute all tree edges
// explicitly, and reduce the residual equations by rightmost column to RREF.
template<int P> Projection forest(const Packet& packet, const std::vector<int>& slopes) {
    const int n = static_cast<int>(packet.labels.size());
    const int variables = packet.forest_variables;
    std::vector<Row> expressions(n);
    for (size_t i = 0; i < packet.roots.size(); ++i) expressions[packet.roots[i]][i] = 1;
    for (const auto [parent, child, map, forward] : packet.steps) {
        const int scale = forward ? slopes[map] : INVERSE<P>[slopes[map]];
        add_scaled<P>(expressions[child], expressions[parent], scale, variables);
        const int column = packet.shift_column[map];
        expressions[child][column] = mod<P>(
            expressions[child][column] + (forward ? 1 : -scale));
    }
    std::vector<Row> equations;
    equations.reserve(packet.chords.size() + 2);
    for (const auto [from, to, map] : packet.chords) {
        Row row = expressions[to];
        add_scaled<P>(row, expressions[from], -slopes[map], variables);
        const int column = packet.shift_column[map];
        row[column] = mod<P>(row[column] - 1);
        equations.push_back(row);
    }
    equations.push_back(expressions[0]);
    equations.push_back(expressions[1]);
    equations.back()[variables] = 1;

    std::array<int, WIDTH> pivot_row;
    pivot_row.fill(-1);
    int lead = 0;
    const int rows = static_cast<int>(equations.size());
    for (int col = variables - 1; col >= 0; --col) {
        int found = lead;
        while (found < rows && equations[found][col] == 0) ++found;
        if (found == rows) continue;
        std::swap(equations[lead], equations[found]);
        Row& pivot = equations[lead];
        const int scale = INVERSE<P>[pivot[col]];
        for (int j = 0; j <= variables; ++j) pivot[j] = mod<P>(pivot[j] * scale);
        for (int r = 0; r < rows; ++r) {
            if (r != lead && equations[r][col]) {
                add_scaled<P>(equations[r], pivot, -equations[r][col], variables + 1);
            }
        }
        pivot_row[col] = lead++;
    }
    for (int r = lead; r < rows; ++r) {
        if (equations[r][variables]) return {false, 0, {}};
    }

    Projection out;
    out.coordinates.resize(n);
    std::array<Row, WIDTH> values{};
    for (int col = 0; col < variables; ++col) {
        if (pivot_row[col] < 0) values[col][++out.dimension] = 1;
    }
    for (int col = 0; col < variables; ++col) {
        if (pivot_row[col] < 0) continue;
        const Row& equation = equations[pivot_row[col]];
        values[col][0] = equation[variables];
        for (int other = 0; other < variables; ++other) {
            if (pivot_row[other] < 0 && equation[other]) {
                add_scaled<P>(values[col], values[other], -equation[other], out.dimension + 1);
            }
        }
    }
    for (int label = 0; label < n; ++label) {
        for (int col = 0; col < variables; ++col) {
            if (expressions[label][col]) {
                add_scaled<P>(out.coordinates[label], values[col],
                              expressions[label][col], out.dimension + 1);
            }
        }
    }
    return out;
}

Arrow coincidence(const Projection& projection) {
    std::array<int, WIDTH> order;
    const auto& coordinates = projection.coordinates;
    const auto end = order.begin() + coordinates.size();
    std::iota(order.begin(), end, 0);
    const int width = projection.dimension + 1;
    std::sort(order.begin(), end, [&](int a, int b) {
        return std::lexicographical_compare(coordinates[a].begin(), coordinates[a].begin() + width,
                                            coordinates[b].begin(), coordinates[b].begin() + width);
    });
    for (size_t i = 1; i < coordinates.size(); ++i) {
        if (coordinates[order[i - 1]] == coordinates[order[i]]) {
            return {order[i - 1], order[i]};
        }
    }
    return {-1, -1};
}

struct SearchResult {
    char status = 'N';
    int branches = 0;
    std::vector<int> chart;
};

template<int P> class InjectionSearch {
    const Projection& model;
    std::array<int, WIDTH + 1> starts{};
    std::array<int, WIDTH> labels;
    std::vector<int> chart;
    std::array<bool, P> taken{};
    std::array<int, WIDTH> parameters{};
    const int limit;
    int branches = 0;

    // Evaluate a coordinate when its last parameter is fixed. Keep the
    // all-different check incremental, including the constant forms at depth 0.
    char descend(int depth) {
        if (depth > model.dimension) return 'S';
        const int begin = starts[depth], end = starts[depth + 1];
        Row partial;
        for (int j = begin; j < end; ++j) {
            const Row& row = model.coordinates[labels[j]];
            int value = row[0];
            for (int col = 1; col < depth; ++col) value += row[col] * parameters[col];
            partial[j] = mod<P>(value);
        }
        const int candidates = depth == 0 ? 1 : P;
        for (int value = 0; value < candidates; ++value) {
            if (depth > 0) {
                if (branches == limit) return 'U';
                ++branches;
            }
            parameters[depth] = value;
            int assigned = begin;
            for (; assigned < end; ++assigned) {
                const int label = labels[assigned];
                const int named = mod<P>(partial[assigned] + model.coordinates[label][depth] * value);
                if (taken[named]) break;
                chart[label] = named;
                taken[named] = true;
            }
            if (assigned == end) {
                const char result = descend(depth + 1);
                if (result != 'X') return result;
            }
            for (int j = begin; j < assigned; ++j) taken[chart[labels[j]]] = false;
        }
        return 'X';
    }

public:
    InjectionSearch(const Projection& projection, int cap)
        : model(projection), chart(projection.coordinates.size()), limit(cap) {
        std::array<int, WIDTH> depth_at;
        for (int label = 0; label < static_cast<int>(chart.size()); ++label) {
            int depth = model.dimension;
            while (depth > 0 && model.coordinates[label][depth] == 0) --depth;
            depth_at[label] = depth;
            ++starts[depth + 1];
        }
        std::partial_sum(starts.begin(), starts.begin() + model.dimension + 2, starts.begin());
        auto insertion = starts;
        for (int label = 0; label < static_cast<int>(chart.size()); ++label) {
            labels[insertion[depth_at[label]]++] = label;
        }
    }

    SearchResult run() {
        const char status = descend(0);
        return {status, branches, status == 'S' ? std::move(chart) : std::vector<int>{}};
    }
};

// For each inequality find the highest parameter with different coefficients.
// Once all the earlier parameters are set, that inequality forbids exactly
// one value of the highest parameter, even if neither coordinate is final.
template<int P> class CollisionSearch {
    const Projection& model;
    std::vector<std::vector<Row>> forbidden;
    std::array<int, WIDTH> parameters{};
    const int limit;
    int branches = 0;

    char descend(int depth) {
        if (depth > model.dimension) return 'S';
        std::array<bool, P> blocked{};
        for (const Row& formula : forbidden[depth]) {
            int value = formula[0];
            for (int col = 1; col < depth; ++col) value += formula[col] * parameters[col];
            blocked[mod<P>(value)] = true;
        }
        for (int value = 0; value < P; ++value) {
            if (blocked[value]) continue;
            if (branches == limit) return 'U';
            ++branches;
            parameters[depth] = value;
            const char result = descend(depth + 1);
            if (result != 'X') return result;
        }
        return 'X';
    }

public:
    CollisionSearch(const Projection& projection, int cap)
        : model(projection), forbidden(projection.dimension + 1), limit(cap) {
        for (size_t i = 0; i < model.coordinates.size(); ++i) {
            for (size_t j = i + 1; j < model.coordinates.size(); ++j) {
                const Row& first = model.coordinates[i];
                const Row& second = model.coordinates[j];
                int depth = model.dimension;
                while (depth > 0 && first[depth] == second[depth]) --depth;
                if (depth == 0) {
                    require(first[0] != second[0], "undetected forced coincidence");
                    continue;
                }
                const int scale = INVERSE<P>[mod<P>(first[depth] - second[depth])];
                Row formula{};
                for (int col = 0; col < depth; ++col) {
                    formula[col] = mod<P>(scale * (second[col] - first[col]));
                }
                forbidden[depth].push_back(formula);
            }
        }
    }

    SearchResult run() {
        const char status = descend(1);
        std::vector<int> chart;
        if (status == 'S') {
            for (const Row& row : model.coordinates) {
                int value = row[0];
                for (int col = 1; col <= model.dimension; ++col) value += row[col] * parameters[col];
                chart.push_back(mod<P>(value));
            }
        }
        return {status, branches, std::move(chart)};
    }
};

template<int P> SearchResult injective_chart(const Projection& projection) {
    auto first = InjectionSearch<P>(projection, 100).run();
    if (first.status != 'U') return first;
    auto second = CollisionSearch<P>(projection, BRANCH_CAP - first.branches).run();
    second.branches += first.branches;
    return second;
}

template<int P> bool replay(const Packet& packet, const std::vector<int>& slopes,
                            const std::vector<int>& chart) {
    if (chart.size() != packet.labels.size() || chart[0] != 0 || chart[1] != 1) return false;
    std::array<bool, P> seen{};
    for (const int value : chart) {
        if (value < 0 || value >= P || seen[value]) return false;
        seen[value] = true;
    }
    for (size_t i = 0; i < packet.maps.size(); ++i) {
        if (packet.maps[i].empty()) {
            if (!packet.physical[i].empty()) return false;
            continue;
        }
        const auto [x, y] = packet.maps[i].front();
        const int intercept = mod<P>(chart[y] - slopes[i] * chart[x]);
        for (const Maps* table : {&packet.maps, &packet.physical}) {
            for (const auto [from, to] : (*table)[i]) {
                if (chart[to] != mod<P>(slopes[i] * chart[from] + intercept)) return false;
            }
        }
    }
    return true;
}

template<int P> bool is_square(int value) {
    static const auto squares = [] {
        std::array<bool, P> out{};
        for (int x = 1; x < P; ++x) out[x * x % P] = true;
        return out;
    }();
    return squares[value];
}

char disposition(char a, char b) {
    if (a == 'S' || b == 'S') return 'S';
    if (a == b) return a;
    return 'U';
}

struct Saved {
    std::vector<int> slopes;
    std::vector<int> chart;
    char route;
};

void print_witness(const Saved& saved, const Packet& packet,
                   const std::string& id, const char* family) {
    if (saved.chart.empty()) return;
    std::cout << "W " << id << ' ' << family << ' ' << saved.route;
    for (const int a : saved.slopes) std::cout << ' ' << a;
    std::cout << ' ' << saved.chart.size();
    for (size_t i = 0; i < saved.chart.size(); ++i) {
        std::cout << ' ' << packet.labels[i] << ' ' << saved.chart[i];
    }
    std::cout << '\n';
}

template<int P> void solve(const Packet& packet, const std::string& id,
                           const std::vector<std::vector<int>>& explicit_slopes,
                           long long oracle, double deadline, bool stop_at_witness) {
    const int groups = static_cast<int>(packet.maps.size());
    const size_t count = explicit_slopes.empty() ? (P - 1) * (P - 1) : explicit_slopes.size();
    require(!explicit_slopes.empty() || groups == 2, "implicit menu needs two maps");
    std::string left, right;
    left.reserve(count);
    right.reserve(count);
    Saved unrestricted, squares;
    long long branches[2]{};
    for (size_t index = 0; index < count; ++index) {
        if (static_cast<double>(std::clock()) / CLOCKS_PER_SEC >= deadline) {
            left.append(count - index, 'N');
            right.append(count - index, 'N');
            break;
        }
        const std::vector<int> slopes = explicit_slopes.empty()
            ? std::vector<int>{1 + static_cast<int>(index / (P - 1)),
                               1 + static_cast<int>(index % (P - 1))}
            : explicit_slopes[index];
        const auto primary = differenced<P>(packet, slopes);
        const auto independent = forest<P>(packet, slopes);
        require(primary.consistent == independent.consistent, "consistency disagreement");
        SearchResult a{'I', 0, {}}, b{'I', 0, {}};
        if (primary.consistent) {
            require(primary.dimension == independent.dimension, "dimension disagreement");
            const Arrow merge = coincidence(primary);
            const Arrow other_merge = coincidence(independent);
            require((merge.first < 0) == (other_merge.first < 0), "coincidence disagreement");
            if (merge.first >= 0) {
                require(independent.coordinates[merge.first] == independent.coordinates[merge.second],
                        "primary collision fails independent projection");
                require(primary.coordinates[other_merge.first] == primary.coordinates[other_merge.second],
                        "independent collision fails primary projection");
                a.status = b.status = 'C';
            } else {
                a = injective_chart<P>(primary);
                b = injective_chart<P>(independent);
                require(!(a.status == 'S' && b.status == 'X') &&
                        !(b.status == 'S' && a.status == 'X'), "injection/exhaustion disagreement");
                require(a.status != 'S' || replay<P>(packet, slopes, a.chart), "primary replay failed");
                require(b.status != 'S' || replay<P>(packet, slopes, b.chart), "independent replay failed");
            }
        }
        if (oracle >= 0) {
            const bool planted = (static_cast<unsigned long long>(oracle) >> index) & 1;
            const char result = disposition(a.status, b.status);
            require(result != 'U' && result != 'N' && (result == 'S') == planted,
                    "exhaustive F5 oracle disagreement");
        }
        left.push_back(a.status);
        right.push_back(b.status);
        branches[0] += a.branches;
        branches[1] += b.branches;
        const auto& witness = a.status == 'S' ? a : b;
        if (witness.status == 'S') {
            const char route = a.status == 'S' ? 'P' : 'F';
            if (unrestricted.chart.empty()) unrestricted = {slopes, witness.chart, route};
            if (squares.chart.empty() && std::all_of(slopes.begin(), slopes.end(), is_square<P>)) {
                squares = {slopes, witness.chart, route};
                if (stop_at_witness) {
                    left.append(count - index - 1, 'K');
                    right.append(count - index - 1, 'K');
                    break;
                }
            }
        }
    }
    std::cout << "C " << id << ' ' << branches[0] << ' ' << branches[1]
              << ' ' << left << ' ' << right << '\n';
    print_witness(unrestricted, packet, id, "AGL");
    print_witness(squares, packet, id, "QR");
}

int main(int argc, char** argv) {
    try {
        require(argc == 2 || argc == 3, "expected CPU limit and optional witness stop");
        const double deadline = std::stod(argv[1]);
        const bool stop_at_witness = argc == 3 && std::string(argv[2]) == "witness-stop";
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::string id;
        int order, groups, tuples;
        long long oracle;
        while (std::cin >> id >> order >> groups >> tuples >> oracle) {
            require((order == 5 || order == 83) && groups > 0 && groups <= 4, "bad problem size");
            Maps maps(groups), physical(groups);
            for (Maps* table : {&maps, &physical}) {
                for (auto& map : *table) {
                    int count;
                    std::cin >> count;
                    require(!std::cin.fail() && count >= 0 && count <= order * 2, "bad arrow count");
                    for (int i = 0; i < count; ++i) {
                        int from, to;
                        std::cin >> from >> to;
                        require(!std::cin.fail(), "incomplete arrow");
                        map.emplace_back(from, to);
                    }
                }
            }
            std::vector<std::vector<int>> slopes(tuples, std::vector<int>(groups));
            for (auto& tuple : slopes) {
                for (int& a : tuple) {
                    std::cin >> a;
                    require(a > 0 && a < order, "bad multiplier");
                }
            }
            const Packet packet(order, maps, physical);
            if (order == 5) solve<5>(packet, id, slopes, oracle, deadline, stop_at_witness);
            else solve<83>(packet, id, slopes, oracle, deadline, stop_at_witness);
        }
    } catch (const std::exception& error) {
        std::cerr << "affine replay failed: " << error.what() << '\n';
        return 2;
    }
}
