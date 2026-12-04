// Shared fixed-slope elimination with exact single-row deletion tests.
#define W220_EMBEDDED
#include "../W220/full.cpp"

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

struct Choice {
    int edge;
    bool redundant;
    Packet packet;
    long long closed = 0;
    long long capped = 0;
    long long certificate = 0;
    long long positive = 0;
    Saved witness;

    Choice(int p, const ArrowForest& base, int omitted, bool inferred)
        : edge(omitted), redundant(inferred), packet(p, maps_for(base, omitted), maps_for(base, omitted)) {}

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

constexpr int EDGE_CAP = 2 * WIDTH;
using Weights = std::array<uint8_t, EDGE_CAP>;

struct BasisRow {
    Row form{};
    int edge = -1;
    int column = -1;
    int inverse = 0;
    Row subtracted{};
};

struct Selection {
    int east;
    int west;
};

// A forest removes the glyph columns. The basis acts on the remaining roots
// and four intercepts. Store the elimination factors for replay on raw rows.
template<int P> class Shared {
    const ArrowForest& graph;
    const std::vector<int>& slopes;
    std::array<Row, P> expression{};
    std::array<Row, P> normal{};
    std::array<Row, P> subtracted{};
    std::array<BasisRow, WIDTH> pivots{};
    std::array<BasisRow, EDGE_CAP> dependencies{};
    int count = 0;
    int dependent = 0;
    std::array<int, WIDTH> at_column;

    void reduce(Row& row, Row& factors) const {
        for (int col = 0; col < graph.variables; ++col) {
            int k = at_column[col];
            int factor = row[col];
            if (k < 0 || factor == 0) continue;
            factors[k] = factor;
            row[col] = 0;
            for (int j = col + 1; j < graph.variables; ++j) {
                row[j] = mod<P>(row[j] - factor * pivots[k].form[j]);
            }
        }
    }

    Weights lift(Row physical, Row factors, int chord = -1) const {
        Weights coefficients{};
        if (chord >= 0) coefficients[chord] = P - 1;
        // Remove chord contributions from the requested glyph coefficients.
        for (int k = count - 1; k >= 0; --k) {
            const auto& pivot = pivots[k];
            int weight = factors[k] * pivot.inverse % P;
            if (weight == 0) continue;
            if (pivot.edge < 0) {
                coefficients[EDGE_CAP - 1] = weight;
            } else {
                coefficients[pivot.edge] = weight;
                const auto& edge = graph.edges[pivot.edge];
                physical[edge.to] = mod<P>(physical[edge.to] - weight);
                physical[edge.from] = mod<P>(physical[edge.from] + weight * slopes[edge.map]);
            }
            for (int j = 0; j < k; ++j) {
                factors[j] = mod<P>(factors[j] - weight * pivot.subtracted[j]);
            }
        }
        // Back substitute the tree in original glyph space. Only the child
        // and parent columns are needed to determine each tree coefficient.
        for (auto tip = graph.tree.rbegin(); tip != graph.tree.rend(); ++tip) {
            int child = physical[tip->child];
            if (!child) continue;
            const int a = slopes[graph.edges[tip->index].map];
            if (tip->forward) {
                coefficients[tip->index] = child;
                physical[tip->parent] = mod<P>(physical[tip->parent] + child * a);
            } else {
                int folded = child * INVERSE<P>[a] % P;
                coefficients[tip->index] = P - folded;
                physical[tip->parent] = mod<P>(physical[tip->parent] + folded);
            }
        }
        return coefficients;
    }

    // Independent expansion of each certified combination using literal
    // arrow equations, in original glyph and intercept columns.
    Support replay(const Weights& coefficients, int x = -1, int y = -1) const {
        Support used;
        std::array<int, P + 4> literal{};
        for (size_t j = 0; j < graph.edges.size(); ++j) {
            int weight = coefficients[j];
            if (!weight) continue;
            used.set(j);
            const auto& edge = graph.edges[j];
            literal[edge.to] += weight;
            literal[edge.from] -= weight * slopes[edge.map];
            literal[P + edge.map] -= weight;
        }
        const int background = coefficients[EDGE_CAP - 1];
        literal[P + 1] += background;
        literal[P] -= slopes[2] * background;
        literal[P + 2] -= background;
        if (x >= 0) {
            require(x != y, "collision of one glyph with itself");
            ++literal[x];
            --literal[y];
        }
        for (const int residue : literal) {
            require(residue % P == 0, "raw row transform failed");
        }
        require(used.any(), "empty row transform");
        return used;
    }

    Weights collision(Selection pair) const {
        const auto [x, y] = pair;
        require(x != y && normal[x] == normal[y], "bad collision candidate");
        Row physical{}, factors{};
        physical[x] = P - 1;
        physical[y] = 1;
        for (int k = 0; k < count; ++k) {
            factors[k] = mod<P>(subtracted[y][k] - subtracted[x][k]);
        }
        return lift(physical, factors);
    }

    Weights dependency(const BasisRow& row) const {
        const auto& edge = graph.edges[row.edge];
        Row physical{};
        physical[edge.to] = 1;
        physical[edge.from] = mod<P>(physical[edge.from] - slopes[edge.map]);
        return lift(physical, row.subtracted, row.edge);
    }

    // Permit a unit right-hand side on one row. The original kernel is
    // augmented by this direction exactly when the deleted row is a coloop.
    // Any zero dependency missed by the fast pass can only cause a redundant
    // residual solve. The resulting collision still requires literal replay.
    std::array<uint8_t, P> perturb(int cut) const {
        std::array<uint8_t, P> propagated{};
        for (const auto& tip : graph.tree) {
            const int a = slopes[graph.edges[tip.index].map];
            int value = propagated[tip.parent];
            if (tip.forward) value = value * a + (tip.index == cut);
            else value = (value - (tip.index == cut)) * INVERSE<P>[a];
            propagated[tip.child] = mod<P>(value);
        }
        Row rhs{};
        for (int k = 0; k < count; ++k) {
            const auto& pivot = pivots[k];
            if (pivot.edge < 0) continue;
            const auto& edge = graph.edges[pivot.edge];
            int value = (pivot.edge == cut) - propagated[edge.to]
                + slopes[edge.map] * propagated[edge.from];
            for (int j = 0; j < k; ++j) value -= pivot.subtracted[j] * rhs[j];
            rhs[k] = mod<P>(mod<P>(value) * pivot.inverse);
        }
        for (int x : graph.labels) {
            int value = propagated[x];
            for (int k = 0; k < count; ++k) value += subtracted[x][k] * rhs[k];
            propagated[x] = mod<P>(value);
        }
        return propagated;
    }

public:
    long long sums = 0;
    long long zero_rows = 0;
    long long directions = 0;
    Support proof_rows;

    Shared(const ArrowForest& structure, const std::vector<int>& multipliers,
           bool composed_intercepts = false)
        : graph(structure), slopes(multipliers) {
        at_column.fill(-1);
        const int base = static_cast<int>(graph.roots.size());
        if (composed_intercepts) {
            require(slopes[1] == slopes[0] * slopes[2] % P, "bad background slope relation");
            // b10 - a14 b8 - b14 = 0, normalized at the b8 column.
            BasisRow row;
            row.column = base;
            row.inverse = INVERSE<P>[P - slopes[2]];
            row.form[base] = 1;
            row.form[base + 1] = row.inverse;
            row.form[base + 2] = P - row.inverse;
            at_column[base] = count;
            pivots[count++] = row;
        }
        for (int k = 0; k < base; ++k) expression[graph.roots[k]][k] = 1;
        for (const auto& tip : graph.tree) {
            int a = slopes[graph.edges[tip.index].map];
            if (!tip.forward) a = INVERSE<P>[a];
            auto& target = expression[tip.child];
            for (int j = 0; j < graph.variables; ++j) {
                target[j] = mod<P>(a * expression[tip.parent][j]);
            }
            int b = base + graph.edges[tip.index].map;
            target[b] = mod<P>(target[b] + (tip.forward ? 1 : -a));
        }
        for (int index : graph.chords) {
            const auto& edge = graph.edges[index];
            BasisRow row;
            row.edge = index;
            row.form = expression[edge.to];
            add_scaled<P>(row.form, expression[edge.from], -slopes[edge.map], graph.variables);
            row.form[base + edge.map] = mod<P>(row.form[base + edge.map] - 1);
            reduce(row.form, row.subtracted);
            for (int j = 0; j < graph.variables; ++j) {
                if (!row.form[j]) continue;
                row.column = j;
                row.inverse = INVERSE<P>[row.form[j]];
                for (int k = j; k < graph.variables; ++k) {
                    row.form[k] = mod<P>(row.form[k] * row.inverse);
                }
                at_column[j] = count;
                pivots[count++] = row;
                break;
            }
            if (row.column < 0) dependencies[dependent++] = row;
        }
        for (int x : graph.labels) {
            normal[x] = expression[x];
            reduce(normal[x], subtracted[x]);
        }
    }

    bool disprove(Support& pending) {
        Selection first{-1, -1};
        for (const auto& edge : graph.edges) {
            if (edge.from != edge.to && normal[edge.from] == normal[edge.to]) {
                first = {edge.from, edge.to};
                break;
            }
        }
        // Prepare the equal-form groups lazily. Dense equal-form groups are
        // represented by sorted label lists instead of all O(p²) pairs.
        std::array<int, P> order;
        bool sorted = false;
        auto find = [&](const std::array<uint8_t, P>& direction) -> Selection {
            if (!sorted) {
                std::copy(graph.labels.begin(), graph.labels.end(), order.begin());
                std::sort(order.begin(), order.begin() + graph.labels.size(),
                          [&](int x, int y) { return normal[x] < normal[y]; });
                sorted = true;
            }
            std::array<int, P> seen{};
            int start = -1;
            for (int k = 0; k < static_cast<int>(graph.labels.size()); ++k) {
                if (k == 0 || normal[order[k - 1]] != normal[order[k]]) start = k;
                int x = order[k];
                int at = seen[direction[x]] - 1;
                if (at >= start) return {order[at], x};
                seen[direction[x]] = k + 1;
            }
            return {-1, -1};
        };
        if (first.east < 0) first = find({});
        if (first.east < 0) return false;

        auto use = [&](Selection pair, int required = -1) {
            auto coefficients = collision(pair);
            if (required >= 0) require(!coefficients[required], "cut direction disagreed");
            const auto used = replay(coefficients, pair.east, pair.west);
            proof_rows |= used;
            pending &= used;
            ++sums;
        };
        use(first);
        for (int k = 0; k < dependent && pending.any(); ++k) {
            const Weights coefficients = dependency(dependencies[k]);
            bool useful = false;
            for (size_t j = 0; j < graph.edges.size() && !useful; ++j) {
                useful = coefficients[j] && pending[j];
            }
            if (!useful) continue;
            const auto used = replay(coefficients);
            proof_rows |= used;
            pending &= ~used;
            ++zero_rows;
        }
        for (size_t j = 0; j < graph.edges.size() && pending.any(); ++j) {
            if (!pending[j]) continue;
            ++directions;
            const Selection equal = find(perturb(static_cast<int>(j)));
            if (equal.east >= 0) use(equal, static_cast<int>(j));
        }
        return true;
    }
};

struct Trial {
    Choice original;
    int begin;
    int end;
    std::vector<int> caps;
    int first_positive = -1;
    std::vector<char> trace;

    Trial(int field, const ArrowForest& graph, int cut, bool inferred, int left, int right)
        : original(field, graph, cut, inferred), begin(left), end(right) {}
};

struct Metrics {
    long long sums = 0;
    long long zero_rows = 0;
    long long directions = 0;
    long long profiles = 0;
};

template<int P> void scan(const std::string& id, const ArrowForest& graph, bool triangle,
                          std::vector<Trial>& trials, double deadline,
                          std::vector<int> points, bool trace, bool literal_only) {
    const int width = P - 1;
    const int menu = width * width * width * (triangle ? 1 : width);
    Metrics metrics;
    std::vector<int> slopes(4);
    std::vector<int> order(trials.size());
    std::iota(order.begin(), order.end(), 0);
    std::stable_sort(order.begin(), order.end(), [&](int x, int y) {
        return trials[x].begin < trials[y].begin;
    });
    int position = 0;
    for (int profile : points) {
        if (static_cast<double>(std::clock()) / CLOCKS_PER_SEC >= deadline) break;
        ++position;
        require(0 <= profile && profile < menu, "ordinal outside slope menu");
        int code = profile;
        slopes[3] = 1 + code % width;
        code /= width;
        slopes[2] = 1 + code % width;
        code /= width;
        if (!triangle) {
            slopes[1] = 1 + code % width;
            code /= width;
        }
        slopes[0] = 1 + code;
        if (triangle) slopes[1] = slopes[0] * slopes[2] % P;
        Support pending;
        bool active = false;
        auto needed = [&](const Trial& trial) {
            return (trace || !trial.original.positive) && trial.begin <= profile && profile < trial.end;
        };
        for (const int index : order) {
            const auto& trial = trials[index];
            if (trial.begin > profile) break;
            if (!needed(trial)) continue;
            active = true;
            const auto& choice = trial.original;
            if (choice.edge >= 0 && !choice.redundant) pending.set(choice.edge);
        }
        if (!active) continue;
        ++metrics.profiles;
        bool collision = false;
        if (!literal_only) {
            Shared<P> model(graph, slopes);
            collision = model.disprove(pending);
            metrics.sums += model.sums;
            metrics.zero_rows += model.zero_rows;
            metrics.directions += model.directions;
        }
        for (const int index : order) {
            auto& trial = trials[index];
            if (trial.begin > profile) break;
            if (!needed(trial)) continue;
            auto& choice = trial.original;
            char state = 'X';
            if (collision && (choice.edge < 0 || choice.redundant || !pending[choice.edge])) {
                ++choice.certificate;
            } else {
                const long long sat = choice.positive;
                const long long unknown = choice.capped;
                literal<P>(choice, slopes);
                if (choice.positive > sat) {
                    if (trial.first_positive < 0) trial.first_positive = profile;
                    state = 'S';
                } else if (choice.capped > unknown) {
                    trial.caps.push_back(profile);
                    state = 'U';
                }
            }
            if (trace) trial.trace.push_back(state);
        }
    }
    const int next = position < static_cast<int>(points.size()) ? points[position]
        : (points.empty() ? 0 : points.back() + 1);
    std::cout << "B " << id << ' ' << position << ' ' << next << ' ' << metrics.profiles
              << ' ' << metrics.sums << ' ' << metrics.zero_rows << ' ' << metrics.directions << '\n';
    for (const auto& trial : trials) {
        const auto& choice = trial.original;
        const int row = choice.edge < 0 ? -1 : graph.edges[choice.edge].identifier;
        const auto name = id + "_" + std::to_string(row);
        std::cout << "R " << name << ' ' << choice.certificate << ' ' << choice.closed
                  << ' ' << choice.capped << ' ' << choice.positive << ' ' << trial.first_positive;
        for (int profile : trial.caps) std::cout << ' ' << profile;
        std::cout << '\n';
        if (trace) {
            std::cout << "T " << name << ' ';
            for (char state : trial.trace) std::cout << state;
            std::cout << '\n';
        }
        print_witness(choice.witness, choice.packet, name, "AGL");
    }
}

#ifndef W233_SHARED_LIBRARY
int main(int argc, char** argv) {
    try {
        require(argc == 2, "expected one CPU limit");
        const double deadline = std::stod(argv[1]);
        std::ios::sync_with_stdio(false);
        std::cin.tie(nullptr);
        std::string id;
        int p, n, k, triangle, trace, direct, range_start, range_end, sample_count, reverse;
        while (std::cin >> id >> p >> n >> k >> triangle >> trace >> direct
                        >> range_start >> range_end >> sample_count >> reverse) {
            require((p == 5 || p == 83) && n >= 0 && n < EDGE_CAP && k > 0,
                    "invalid packet dimensions");
            std::vector<OriginalArrow> edges(n);
            for (auto& row : edges) {
                std::cin >> row.from >> row.to >> row.map >> row.identifier;
                require(row.from >= 0 && row.from < p && row.to >= 0 && row.to < p &&
                        row.map >= 0 && row.map < 4, "bad arrow");
            }
            if (reverse) std::reverse(edges.begin(), edges.end());
            const ArrowForest graph(p, std::move(edges));
            std::vector<Trial> choices;
            for (int j = 0; j < k; ++j) {
                int identifier, inferred, begin, end;
                std::cin >> identifier >> inferred >> begin >> end;
                auto cut = std::find_if(graph.edges.begin(), graph.edges.end(), [&](const auto& arrow) {
                    return arrow.identifier == identifier;
                });
                require(!std::cin.fail() && (identifier == -1 || cut != graph.edges.end()) &&
                        (!inferred || (triangle && identifier >= 0)), "bad deletion choice");
                int local = identifier < 0 ? -1 : static_cast<int>(cut - graph.edges.begin());
                choices.emplace_back(p, graph, local, inferred, begin, end);
            }
            std::vector<int> points(sample_count ? sample_count : range_end - range_start);
            if (sample_count) {
                for (int& point : points) std::cin >> point;
            } else {
                std::iota(points.begin(), points.end(), range_start);
            }
            require(!std::cin.fail() && std::is_sorted(points.begin(), points.end()), "bad ordinal list");
            if (p == 5) scan<5>(id, graph, triangle, choices, deadline, points, trace, direct);
            else scan<83>(id, graph, triangle, choices, deadline, points, trace, direct);
            std::cout.flush();
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
#endif
