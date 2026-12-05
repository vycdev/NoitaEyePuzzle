// Find exact rank-collision proofs and cover independent-origin tuples.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <string>
#include <utility>
#include <vector>

namespace {
constexpr int field = 83;
constexpr int columns = 93;
using Row = std::array<int, columns>;
using Term = std::pair<int, int>;
using Terms = std::vector<Term>;
using Clock = std::chrono::steady_clock;

int mod(int value) {
    const int remainder = value % field;
    return remainder < 0 ? remainder + field : remainder;
}

int inverse(int x) {
    // The field is fixed and only nonzero pivots are passed here.
    static const std::array<int, field> table = [] {
        std::array<int, field> values{};
        for (int i = 1; i < field; ++i) {
            for (int j = 1; j < field; ++j) {
                if (i * j % field == 1) {
                    values[i] = j;
                    break;
                }
            }
        }
        return values;
    }();
    return table[x];
}

struct State {
    int current, previous, rail, k;
};

struct Edge {
    std::array<int, 2> body;
    std::array<std::vector<State>, 2> phase;
};

void add_endpoint(Row& row, const State& s, int body, int factor) {
    row[s.current] = mod(row[s.current] + factor);
    row[s.previous] = mod(row[s.previous] - factor);
    row[field + s.rail] = mod(row[field + s.rail] - factor * s.k);
    const int offset = field + 2 + 2 * body + s.rail;
    row[offset] = mod(row[offset] - factor);
}

struct Pivot {
    int source;
    int scale;
    Terms entries;
    Terms parents;
};

struct Proof {
    int a, b;
    Terms terms;
};

class Elimination {
  public:
    Elimination() { at.fill(-1); }

    Terms eliminate(Row& row) const {
        Terms dependencies;
        for (int col = 0; col < columns; ++col) {
            const int pivot = at[col];
            if (pivot == -1 || row[col] == 0) {
                continue;
            }
            const int factor = field - row[col];
            for (const auto& [dest, value] : basis[pivot].entries) {
                row[dest] = (row[dest] + factor * value) % field;
            }
            dependencies.emplace_back(pivot, factor);
        }
        return dependencies;
    }

    Proof insert(Row& row, int source, int edge_count) {
        auto parents = eliminate(row);
        const auto first = std::find_if(row.begin(), row.end(), [](int v) { return v != 0; });
        if (first == row.end()) {
            return {};
        }
        const int col = static_cast<int>(first - row.begin());
        const int scale = inverse(*first);
        Terms sparse;
        for (int i = col; i < columns; ++i) {
            if (row[i]) {
                sparse.emplace_back(i, row[i] * scale % field);
            }
        }
        const int slot = static_cast<int>(basis.size());
        at[col] = slot;
        const bool direct_tie = sparse.size() == 2 && sparse.back().first < field
                                && sparse.back().second == field - 1;
        const int other = sparse.back().first;
        basis.push_back({source, scale, std::move(sparse), std::move(parents)});
        if (direct_tie) {
            return {col, other, expand({{slot, 1}}, {}, edge_count)};
        }
        return {};
    }

    Proof infer_tie(int edge_count) const {
        std::map<Row, std::pair<int, Terms>> seen;
        for (int g = 0; g < field; ++g) {
            Row row{};
            row[g] = 1;
            auto dependencies = eliminate(row);
            auto found = seen.find(row);
            if (found != seen.end()) {
                const auto& [other, old] = found->second;
                return {other, g, expand(dependencies, old, edge_count)};
            }
            seen.emplace(row, std::make_pair(g, std::move(dependencies)));
        }
        return {};
    }

  private:
    Terms expand(const Terms& positive, const Terms& negative, int edge_count) const {
        std::vector<int> weights(basis.size());
        std::vector<int> rows(edge_count);
        for (const auto& [i, v] : positive) {
            weights[i] += v;
        }
        for (const auto& [i, v] : negative) {
            weights[i] = mod(weights[i] - v);
        }
        for (int i = static_cast<int>(basis.size()) - 1; i >= 0; --i) {
            if (weights[i] == 0) {
                continue;
            }
            const Pivot& pivot = basis[i];
            const int scaled = weights[i] * pivot.scale % field;
            rows[pivot.source] = (rows[pivot.source] + scaled) % field;
            for (const auto& [parent, v] : pivot.parents) {
                weights[parent] = (weights[parent] + scaled * v) % field;
            }
        }
        Terms output;
        for (int i = 0; i < edge_count; ++i) {
            if (rows[i]) {
                output.emplace_back(i, rows[i]);
            }
        }
        assert(!output.empty());
        return output;
    }

    std::array<int, columns> at;
    std::vector<Pivot> basis;
};

using Vector = std::vector<int>;

class Search {
  public:
    Search(int body_count, int base, std::vector<Edge> data)
        : size(body_count), radix(base), edges(std::move(data)) {
        int tuples = 1;
        for (int i = 0; i < size; ++i) {
            tuples *= radix;
        }
        coverage.resize(tuples);
    }

    void run(double limit) {
        const auto start = Clock::now();
        const auto available = [&] {
            return std::chrono::duration<double>(Clock::now() - start).count() < limit;
        };
        std::vector<std::pair<std::pair<int, int>, Vector>> pairs;
        Vector all;
        for (int i = 0; i < static_cast<int>(edges.size()); ++i) {
            auto key = std::minmax(edges[i].body[0], edges[i].body[1]);
            const auto code = std::make_pair(key.first, key.second);
            auto found = std::find_if(pairs.begin(), pairs.end(),
                                      [&](const auto& pair) { return pair.first == code; });
            if (found == pairs.end()) {
                pairs.push_back({code, {i}});
            } else {
                found->second.push_back(i);
            }
            all.push_back(i);
        }
        for (const auto& [pair, subset] : pairs) {
            if (!available()) {
                break;
            }
            for (int a = 0; a < radix && available(); ++a) {
                for (int b = 0; b < radix && available(); ++b) {
                    Vector phases(size);
                    phases[pair.first] = a;
                    phases[pair.second] = b;
                    ++pair_attempts;
                    const auto proof = certify(subset, phases);
                    if (!proof.terms.empty()) {
                        block(phases, proof);
                    }
                }
            }
        }
        for (int i = 0; i < static_cast<int>(coverage.size()) && available(); ++i) {
            if (coverage[i]) {
                continue;
            }
            Vector phases(size);
            int code = i;
            for (int k = size - 1; k >= 0; --k) {
                phases[k] = code % radix;
                code /= radix;
            }
            ++full_attempts;
            const auto proof = certify(all, phases);
            if (proof.terms.empty()) {
                coverage[i] = 2;
                ++open;
            } else {
                block(phases, proof);
                assert(coverage[i] == 1);
            }
        }
        std::cout << "D " << pair_attempts << ' ' << full_attempts << ' ' << covered << ' ' << open
                  << ' ' << coverage.size() - covered - open << '\n';
    }

  private:
    Proof certify(const Vector& active, const Vector& phases) const {
        Elimination elimination;
        const int edge_count = static_cast<int>(edges.size());
        for (const int index : active) {
            const auto& edge = edges[index];
            Row equation{};
            for (int leg = 0; leg < 2; ++leg) {
                const int body = edge.body[leg];
                add_endpoint(equation, edge.phase[leg][phases[body]], body, leg == 0 ? 1 : -1);
            }
            auto proof = elimination.insert(equation, index, edge_count);
            if (!proof.terms.empty()) {
                return proof;
            }
        }
        return elimination.infer_tie(edge_count);
    }

    void block(const Vector& phases, const Proof& proof) {
        std::vector<std::vector<Row>> sums(size, std::vector<Row>(radix));
        for (const auto& [index, coefficient] : proof.terms) {
            const auto& edge = edges[index];
            for (int leg = 0; leg < 2; ++leg) {
                const int body = edge.body[leg];
                for (int p = 0; p < radix; ++p) {
                    add_endpoint(sums[body][p], edge.phase[leg][p], body,
                                 leg == 0 ? coefficient : -coefficient);
                }
            }
        }
        std::vector<Vector> allowed(size);
        int phase_id = 0;
        for (int b = 0; b < size; ++b) {
            phase_id = phase_id * radix + phases[b];
            for (int p = 0; p < radix; ++p) {
                if (sums[b][p] == sums[b][phases[b]]) {
                    allowed[b].push_back(p);
                }
            }
        }
        const int added = cover(allowed, 0, 0);
        if (!added) {
            return;
        }
        covered += added;
        std::cout << "C " << phase_id << ' ' << proof.a << ' ' << proof.b << ' ' << added << ' '
                  << proof.terms.size();
        for (const auto& [edge, coefficient] : proof.terms) {
            std::cout << ' ' << edge << ' ' << coefficient;
        }
        std::cout << '\n';
    }

    int cover(const std::vector<Vector>& domains, int depth, int prefix) {
        if (depth == size) {
            assert(coverage[prefix] != 2);
            if (!coverage[prefix]) {
                coverage[prefix] = 1;
                return 1;
            }
            return 0;
        }
        int count = 0;
        for (int p : domains[depth]) {
            count += cover(domains, depth + 1, prefix * radix + p);
        }
        return count;
    }

    int size, radix;
    std::vector<Edge> edges;
    std::vector<unsigned char> coverage;
    int pair_attempts = 0, full_attempts = 0, covered = 0, open = 0;
};
}  // namespace

int main(int argc, char** argv) {
    assert(argc == 2);
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int radix, bodies, count;
    std::cin >> radix >> bodies >> count;
    assert(radix >= 1 && radix <= 30 && bodies >= 2 && bodies <= 4 && count > 0);
    std::vector<Edge> edges(count);
    for (auto& edge : edges) {
        std::cin >> edge.body[0] >> edge.body[1];
        for (auto& leg : edge.phase) {
            for (int p = 0; p < radix; ++p) {
                State state{};
                std::cin >> state.current >> state.previous >> state.rail >> state.k;
                assert(state.current >= 0 && state.current < field && state.previous >= 0
                       && state.previous < field && state.rail >= 0 && state.rail < 2 && state.k >= 0);
                leg.push_back(state);
            }
        }
    }
    assert(std::cin.good());
    Search(bodies, radix, std::move(edges)).run(std::stod(argv[1]));
}
