// Verify a linear forced equality once for all omitted sets that retain its support.
#define W220_EMBEDDED
#include "full.cpp"

#include <bitset>

using Support = std::bitset<2 * WIDTH>;

struct OriginalArrow {
    int from;
    int to;
    int map;
    int identifier;
};

struct RootStep {
    int index;
    int parent;
    int child;
    bool forward;
};

struct ArrowForest {
    std::vector<OriginalArrow> edges;
    std::vector<int> roots;
    std::vector<int> labels;
    std::vector<int> chords;
    std::vector<RootStep> tree;
    int variables;

    ArrowForest(int p, std::vector<OriginalArrow> rows) : edges(std::move(rows)) {
        std::vector<std::vector<int>> adjacency(p);
        for (size_t j = 0; j < edges.size(); ++j) {
            const auto [x, y, map, identifier] = edges[j];
            adjacency[x].push_back(static_cast<int>(j));
            if (x != y) adjacency[y].push_back(static_cast<int>(j));
        }
        std::vector<bool> visited(p);
        std::vector<bool> used(edges.size());
        for (int root = 0; root < p; ++root) {
            if (adjacency[root].empty()) continue;
            labels.push_back(root);
            if (visited[root]) continue;
            visited[root] = true;
            roots.push_back(root);
            std::vector<int> queue{root};
            for (size_t offset = 0; offset < queue.size(); ++offset) {
                const int parent = queue[offset];
                for (const int index : adjacency[parent]) {
                    const auto [x, y, map, identifier] = edges[index];
                    const int child = parent == x ? y : x;
                    if (visited[child]) continue;
                    visited[child] = true;
                    used[index] = true;
                    queue.push_back(child);
                    tree.push_back({index, parent, child, parent == x});
                }
            }
        }
        for (size_t index = 0; index < edges.size(); ++index) {
            if (!used[index]) chords.push_back(static_cast<int>(index));
        }
        variables = static_cast<int>(roots.size()) + 4;
        require(variables < WIDTH && edges.size() < 2 * WIDTH, "invalid batch matrix size");
    }
};

struct TrackedPivot {
    Row row{};
    int chord = -1;
    int scale = 0;
    std::vector<std::pair<int, int>> previous;
};

struct RowDependency {
    int chord;
    std::vector<std::pair<int, int>> pivots;
};

template<int P> class TrackedProjection {
    const ArrowForest& graph;
    const std::vector<int>& slopes;
    std::array<Row, P> expression{};
    std::array<Row, P> reduced{};
    std::array<int, WIDTH> column_pivot{};
    std::vector<TrackedPivot> pivots;
    std::vector<RowDependency> dependencies;

    void original(Row& row, int i, int factor) const {
        const auto [x, y, map, identifier] = graph.edges[i];
        row[y] = mod<P>(row[y] + factor);
        row[x] = mod<P>(row[x] - slopes[map] * factor);
        row[P + map] = mod<P>(row[P + map] - factor);
    }

    Row reduce(Row row, int stop, std::vector<std::pair<int, int>>* used = nullptr) const {
        for (int col = 0; col < stop; ++col) {
            const int k = column_pivot[col];
            const int factor = row[col];
            if (factor && k >= 0) {
                if (used != nullptr) used->emplace_back(k, factor);
                for (int j = col + 1; j < graph.variables; ++j) {
                    row[j] = mod<P>(row[j] - factor * pivots[k].row[j]);
                }
                row[col] = 0;
            }
        }
        return row;
    }

    Support expand(Row physical, const std::vector<std::pair<int, int>>& decomposition,
                   int original_chord = -1) const {
        Row pivot_weights{};
        for (const auto [i, weight] : decomposition) pivot_weights[i] = mod<P>(pivot_weights[i] + weight);
        Support support;
        if (original_chord >= 0) support.set(original_chord);
        for (int i = static_cast<int>(pivots.size()); i > 0; --i) {
            const auto& pivot = pivots[i - 1];
            const int factor = pivot_weights[i - 1] * pivot.scale % P;
            if (!factor) continue;
            support.set(pivot.chord);
            original(physical, pivot.chord, -factor);
            for (const auto [other, contribution] : pivot.previous) {
                require(other < i - 1, "pivot dependency is cyclic");
                pivot_weights[other] = mod<P>(pivot_weights[other] - factor * contribution);
            }
        }
        for (auto tip = graph.tree.rbegin(); tip != graph.tree.rend(); ++tip) {
            int factor = physical[tip->child];
            if (!factor) continue;
            const int a = slopes[graph.edges[tip->index].map];
            if (!tip->forward) factor = mod<P>(-factor * INVERSE<P>[a]);
            support.set(tip->index);
            original(physical, tip->index, -factor);
        }
        require(std::none_of(physical.begin(), physical.end(), [](int n) { return n != 0; }),
                "original-equation certificate replay failed");
        require(support.any(), "empty linear proof");
        return support;
    }

public:
    TrackedProjection(const ArrowForest& structure, const std::vector<int>& multipliers)
        : graph(structure), slopes(multipliers) {
        column_pivot.fill(-1);
        for (size_t k = 0; k < graph.roots.size(); ++k) expression[graph.roots[k]][k] = 1;
        const int base = static_cast<int>(graph.roots.size());
        for (const RootStep& step : graph.tree) {
            const auto& edge = graph.edges[step.index];
            const int scale = step.forward ? slopes[edge.map] : INVERSE<P>[slopes[edge.map]];
            auto& target = expression[step.child];
            for (int j = 0; j < graph.variables; ++j) {
                target[j] = mod<P>(scale * expression[step.parent][j]);
            }
            const int column = base + edge.map;
            target[column] = mod<P>(target[column] + (step.forward ? 1 : -scale));
        }
        for (const int edge_index : graph.chords) {
            const auto [x, y, map, identifier] = graph.edges[edge_index];
            Row equation = expression[y];
            add_scaled<P>(equation, expression[x], -slopes[map], graph.variables);
            equation[base + map] = mod<P>(equation[base + map] - 1);
            TrackedPivot inserted;
            inserted.row = reduce(equation, graph.variables, &inserted.previous);
            auto first = std::find_if(inserted.row.begin(), inserted.row.begin() + graph.variables,
                                      [](int value) { return value != 0; });
            if (first == inserted.row.begin() + graph.variables) {
#ifdef W220_DEPENDENCY_REPLAY
                dependencies.push_back({edge_index, std::move(inserted.previous)});
#endif
                continue;
            }
            const auto column = first - inserted.row.begin();
            const int inverse = INVERSE<P>[*first];
            for (int j = static_cast<int>(column); j < graph.variables; ++j) {
                inserted.row[j] = mod<P>(inserted.row[j] * inverse);
            }
            inserted.chord = edge_index;
            inserted.scale = inverse;
            column_pivot[column] = static_cast<int>(pivots.size());
            pivots.push_back(std::move(inserted));
        }
        for (const int x : graph.labels) reduced[x] = reduce(expression[x], graph.variables);
    }

    bool forced_equal(int x, int y) const { return reduced[x] == reduced[y]; }

    bool one_collision() const {
        for (const auto& edge : graph.edges) {
            if (edge.from != edge.to && forced_equal(edge.from, edge.to)) {
                certificate(edge.from, edge.to);
                return true;
            }
        }
        for (size_t i = 0; i < graph.labels.size(); ++i) {
            for (size_t j = i + 1; j < graph.labels.size(); ++j) {
                if (forced_equal(graph.labels[i], graph.labels[j])) {
                    certificate(graph.labels[i], graph.labels[j]);
                    return true;
                }
            }
        }
        return false;
    }

    long long omit_redundant(Support& required) const {
        long long proof_count = 0;
        for (const auto& dependency : dependencies) {
            if (required.none()) break;
            Row physical{};
            original(physical, dependency.chord, 1);
            const Support support = expand(physical, dependency.pivots, dependency.chord);
            required &= ~support;
            ++proof_count;
        }
        return proof_count;
    }

    Support certificate(int x, int y) const {
        Row implied = expression[y];
        add_scaled<P>(implied, expression[x], -1, graph.variables);
        std::vector<std::pair<int, int>> decomposition;
        const Row check = reduce(implied, graph.variables, &decomposition);
        require(std::none_of(check.begin(), check.end(), [](int n) { return n != 0; }),
                "selected pair is not equal on the residual equations");
        Row physical{};
        physical[y] = 1;
        physical[x] = P - 1;
        return expand(physical, decomposition);
    }
};

struct Choice {
    int edge;
    bool redundant;
    Packet packet;
    ArrowForest forest;
    long long closed = 0;
    long long capped = 0;
    long long certificate = 0;
    long long positive = 0;
    long long own_proof = 0;
    Saved witness;

    Choice(int p, const ArrowForest& base, int omitted, bool inferred)
        : edge(omitted), redundant(inferred), packet(p, maps_for(base, omitted), maps_for(base, omitted)),
          forest(p, rows_for(base, omitted)) {}

    static std::vector<OriginalArrow> rows_for(const ArrowForest& base, int omitted) {
        auto rows = base.edges;
        if (omitted >= 0) rows.erase(rows.begin() + omitted);
        return rows;
    }

    static Maps maps_for(const ArrowForest& base, int omitted) {
        Maps maps(4);
        for (size_t j = 0; j < base.edges.size(); ++j) {
            if (static_cast<int>(j) != omitted) {
                const auto [x, y, map, identifier] = base.edges[j];
                maps[map].push_back({x, y});
            }
        }
        return maps;
    }
};

template<int P> void literal(Choice& option, const std::vector<int>& slopes) {
    const auto left = forest<P>(option.packet, slopes);
    const auto right = differenced<P>(option.packet, slopes);
    require(left.consistent == right.consistent, "batch residual consistency disagreement");
    if (!left.consistent) {
        ++option.closed;
        return;
    }
    const auto [x, y] = coincidence(left);
    const auto [u, v] = coincidence(right);
    require((x < 0) == (u < 0), "batch residual collision disagreement");
    if (x >= 0) {
        require(left.coordinates[u] == left.coordinates[v] && right.coordinates[x] == right.coordinates[y],
                "batch residual forced pair disagreement");
        ++option.closed;
        return;
    }
    SearchResult a = injective_chart<P>(left);
    SearchResult b = injective_chart<P>(right);
    require(!(a.status == 'S' && b.status == 'X') && !(b.status == 'S' && a.status == 'X'),
            "batch injection disagreement");
    if (a.status == 'S' || b.status == 'S') {
        require(a.status != 'S' || replay<P>(option.packet, slopes, a.chart), "batch first replay");
        require(b.status != 'S' || replay<P>(option.packet, slopes, b.chart), "batch second replay");
        option.witness = {slopes, a.status == 'S' ? std::move(a.chart) : std::move(b.chart),
                          a.status == 'S' ? 'F' : 'P'};
        ++option.positive;
    } else if (a.status == 'X' && b.status == 'X') {
        ++option.closed;
    } else {
        ++option.capped;
    }
}

template<int P> void batch(const std::string& id, const ArrowForest& graph, bool triangle,
                           std::vector<Choice>& options, double deadline,
                           const std::vector<std::vector<int>>& explicit_profiles, long long start) {
    const int base = P - 1;
    const long long eligible = explicit_profiles.empty()
        ? (triangle ? base * base * base : base * base * base * base)
        : static_cast<long long>(explicit_profiles.size());
    long long visited = 0, proofs = 0, dependencies = 0;
    std::vector<int> slopes(4);
    require(start >= 0 && start <= eligible, "invalid profile continuation");
    for (long long profile = start; profile < eligible; ++profile) {
        if (static_cast<double>(std::clock()) / CLOCKS_PER_SEC >= deadline) break;
        if (std::all_of(options.begin(), options.end(),
                        [](const Choice& option) { return option.positive > 0; })) break;
        if (explicit_profiles.empty()) {
            int code = static_cast<int>(profile);
            slopes[3] = 1 + code % base;
            code /= base;
            slopes[2] = 1 + code % base;
            code /= base;
            if (!triangle) {
                slopes[1] = 1 + code % base;
                code /= base;
            }
            slopes[0] = 1 + code;
            if (triangle) slopes[1] = slopes[0] * slopes[2] % P;
        } else {
            slopes = explicit_profiles[profile];
        }
        ++visited;

        TrackedProjection<P> model(graph, slopes);
        Support common;
        common.set();
        Support undecided;
        for (const auto& option : options) {
            if (!option.positive && option.edge >= 0 && !option.redundant) undecided.set(option.edge);
        }
        int cells = 0;
        int attempts = 0;
        auto consume = [&](int x, int y) {
            if (x == y || !model.forced_equal(x, y)) return;
            ++attempts;
            Support proof = model.certificate(x, y);
            const Support next = common & proof;
            if (cells == 0 || next != common) {
                common = next;
                ++cells;
                ++proofs;
            }
        };
        for (const auto& edge : graph.edges) {
            if (attempts == 8 || (cells && (common & undecided).none())) break;
            consume(edge.from, edge.to);
        }
        auto need_proof = [&] { return attempts < 8 && (!cells || (common & undecided).any()); };
        if (need_proof()) {
            for (size_t i = 0; i < graph.labels.size() && need_proof(); ++i) {
                for (size_t j = i + 1; j < graph.labels.size() && need_proof(); ++j) {
                    consume(graph.labels[i], graph.labels[j]);
                }
            }
        }
#ifdef W220_DEPENDENCY_REPLAY
        if (cells) {
            common &= undecided;
            dependencies += model.omit_redundant(common);
        }
#endif
        for (auto& option : options) {
            if (option.positive) continue;
            if (cells && (option.edge < 0 || option.redundant || !common[option.edge])) {
                ++option.certificate;
            }
#ifdef W220_DEPENDENCY_REPLAY
            else if (option.edge >= 0 && TrackedProjection<P>(option.forest, slopes).one_collision()) {
                ++option.own_proof;
            }
#endif
            else {
                literal<P>(option, slopes);
            }
        }
    }
    std::cout << "B " << id << ' ' << visited << ' ' << eligible << ' ' << proofs << ' ' << start << '\n';
    std::cout << "D " << id << ' ' << dependencies << '\n';
    for (const auto& option : options) {
        const long long used = option.certificate + option.closed + option.capped
            + option.positive + option.own_proof;
        require(used <= visited && (option.positive || used == visited), "batch coverage mismatch");
        const int row = option.edge < 0 ? -1 : graph.edges[option.edge].identifier;
        const auto name = id + "_" + std::to_string(row);
        std::cout << "R " << name << ' ' << option.certificate << ' ' << option.closed
                  << ' ' << option.capped << ' ' << option.positive << ' ' << option.own_proof << '\n';
        print_witness(option.witness, option.packet, name, "AGL");
    }
}

int main(int argc, char** argv) {
    try {
        require(argc == 2, "expected one CPU limit");
        const double deadline = std::stod(argv[1]);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::string id;
        int p, n, k, triangle, explicit_count;
        long long start;
        while (std::cin >> id >> p >> n >> k >> triangle >> explicit_count >> start) {
            require((p == 5 || p == 83) && n >= 0 && n < 2 * WIDTH && k > 0, "invalid batch input");
            std::vector<OriginalArrow> edges(n);
            for (auto& row : edges) {
                std::cin >> row.from >> row.to >> row.map >> row.identifier;
                require(row.from >= 0 && row.from < p && row.to >= 0 && row.to < p &&
                        row.map >= 0 && row.map < 4, "bad arrow");
            }
            const ArrowForest graph(p, std::move(edges));
            std::vector<Choice> options;
            for (int j = 0; j < k; ++j) {
                int row, inferred;
                std::cin >> row >> inferred;
                require(!std::cin.fail() && row >= -1 && row < n &&
                        (!inferred || (triangle && row >= 0)), "invalid extra deletion");
                options.emplace_back(p, graph, row, inferred);
            }
            std::vector<std::vector<int>> profiles(explicit_count, std::vector<int>(4));
            for (auto& tuple : profiles) {
                for (int& a : tuple) {
                    std::cin >> a;
                    require(!std::cin.fail() && a > 0 && a < p, "bad explicit multiplier");
                }
                require(!triangle || tuple[1] == tuple[0] * tuple[2] % p, "explicit triangle failed");
            }
            if (p == 5) batch<5>(id, graph, triangle, options, deadline, profiles, start);
            else batch<83>(id, graph, triangle, options, deadline, profiles, start);
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
