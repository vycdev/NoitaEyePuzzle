#include "packing.hpp"

// The replay route tries concrete shifts directly. It walks the explicit
// forward and inverse affine equations and uses an exact-cover row traversal.
namespace {

struct Expression {
    int multiplier = 0;
    int translation = 0;

    int eval(int root, int p) const {
        return (multiplier * root + translation) % p;
    }
};

class Propagation {
    const Packet& packet;
    const Pair slopes;
    const Gauge gauge;

public:
    std::vector<Expression> expression;

    Propagation(const Packet& input, Pair multipliers, Gauge normalization)
        : packet(input), slopes(multipliers), gauge(normalization) {}

    std::pair<bool, std::vector<Domain>> domains(Pair shifts) {
        const int p = packet.p;
        const int count = static_cast<int>(packet.labels.size());
        expression.assign(count, {});
        std::vector<Domain> domains;
        for (int root_label = count - 1; root_label >= 0; --root_label) {
            if (expression[root_label].multiplier) continue;
            Domain domain{{}, {}};
            domain.labels.push_back(root_label);
            expression[root_label] = {1, 0};
            int fixed = -1;
            const auto fix = [&](int coefficient, int value) {
                coefficient = mod(coefficient, p);
                value = mod(value, p);
                if (!coefficient) return value == 0;
                const int next = value * packet.inverses[coefficient] % p;
                if (fixed >= 0 && fixed != next) return false;
                fixed = next;
                return true;
            };
            for (size_t i = 0; i < domain.labels.size(); ++i) {
                const int label = domain.labels[i];
                const auto here = expression[label];
                if (label == gauge.zero && !fix(here.multiplier, -here.translation)) return {false, {}};
                if (label == gauge.one && !fix(here.multiplier, 1 - here.translation)) return {false, {}};
                for (auto it = packet.neighbors[label].rbegin();
                     it != packet.neighbors[label].rend(); ++it) {
                    const auto [other, edge, forward] = *it;
                    const int map = packet.edges[edge].map;
                    const int a = slopes[map];
                    const int b = shifts[map];
                    const int inverse = packet.inverses[a];
                    const Expression proposed = forward
                        ? Expression{a * here.multiplier % p, (a * here.translation + b) % p}
                        : Expression{inverse * here.multiplier % p, mod(inverse * (here.translation - b), p)};
                    if (!expression[other].multiplier) {
                        expression[other] = proposed;
                        domain.labels.push_back(other);
                        continue;
                    }
                    const auto previous = expression[other];
                    if (!fix(previous.multiplier - proposed.multiplier,
                             proposed.translation - previous.translation)) return {false, {}};
                }
            }
            const int start = fixed >= 0 ? fixed : p - 1;
            const int end = fixed >= 0 ? fixed : 0;
            for (int root = start; root >= end; --root) {
                Mask occupied;
                for (int label : domain.labels) occupied.set(expression[label].eval(root, p));
                if (occupied.size() == static_cast<int>(domain.labels.size())) {
                    // Keeping duplicates is intentional: this route traverses
                    // literal roots, whereas the first route deduplicates masks.
                    domain.placements.push_back({occupied, root});
                }
            }
            domains.push_back(std::move(domain));
        }
        return {true, std::move(domains)};
    }
};

struct Row {
    int component;
    int placement;
};

class ExactCover {
    const std::vector<Domain>& components;
    const int p;
    Budget& budget;
    std::vector<Row> rows;
    std::vector<int> unfilled;

    char descend(Mask used, int unplaced_size) {
        if (!budget.enter()) return 'U';
        if (!unplaced_size) return 'S';
        std::vector<std::vector<int>> component_column(components.size());
        std::array<std::vector<int>, MAX_FIELD> coordinate_column;
        Mask union_of_placements;
        for (int i = 0; i < static_cast<int>(rows.size()); ++i) {
            const Row row = rows[i];
            if (!unfilled[row.component]) continue;
            const auto mask = components[row.component].placements[row.placement].occupied;
            if ((mask & used).any()) continue;
            component_column[row.component].push_back(i);
            union_of_placements = union_of_placements | mask;
        }
        const int available = union_of_placements.size();
        if (available < unplaced_size) return 'X';
        const std::vector<int>* column = nullptr;
        for (int i = static_cast<int>(components.size()) - 1; i >= 0; --i) {
            if (unfilled[i] && (!column || component_column[i].size() < column->size())) {
                column = &component_column[i];
            }
        }
        if (available == unplaced_size && column->size() > 1) {
            // Every coordinate in the union is now mandatory. Standard exact
            // cover can branch first on a scarce coordinate as well as a component.
            for (const auto& eligible : component_column) {
                for (int i : eligible) {
                    const Row row = rows[i];
                    Mask mask = components[row.component].placements[row.placement].occupied;
                    while (mask.any()) coordinate_column[mask.pop()].push_back(i);
                }
            }
            for (int k = p - 1; k >= 0; --k) {
                if (union_of_placements.has(k) && coordinate_column[k].size() < column->size()) {
                    column = &coordinate_column[k];
                }
            }
        }
        for (const int i : *column) {
            const auto [component, index] = rows[i];
            const auto& placement = components[component].placements[index];
            unfilled[component] = 0;
            const int remaining = unplaced_size - static_cast<int>(components[component].labels.size());
            const char status = descend(used | placement.occupied, remaining);
            if (status == 'S') roots[component] = placement.root;
            if (status != 'X') return status;
            unfilled[component] = 1;
        }
        return 'X';
    }

public:
    std::vector<int> roots;

    ExactCover(const std::vector<Domain>& domains, int order, Budget& shared)
        : components(domains), p(order), budget(shared), unfilled(domains.size(), 1), roots(domains.size()) {}

    char run(size_t size) {
        for (int i = 0; i < static_cast<int>(components.size()); ++i) {
            for (int j = 0; j < static_cast<int>(components[i].placements.size()); ++j) {
                rows.push_back({i, j});
            }
        }
        return descend({}, static_cast<int>(size));
    }
};

Result cover_placement(const Packet& packet, Propagation& propagation, Pair shifts, Budget& budget) {
    const auto [consistent, domains] = propagation.domains(shifts);
    Result result;
    if (!consistent) return result;
    result.intercepts = 1;
    if (std::any_of(domains.begin(), domains.end(),
                    [](const Domain& domain) { return domain.placements.empty(); })) {
        result.status = 'C';
        return result;
    }
    result.packable_intercepts = 1;
    ExactCover search(domains, packet.p, budget);
    result.status = search.run(packet.labels.size());
    if (result.status != 'S') return result;
    result.shifts = shifts;
    result.chart.resize(packet.labels.size());
    for (size_t i = 0; i < domains.size(); ++i) {
        for (int label : domains[i].labels) {
            result.chart[label] = propagation.expression[label].eval(search.roots[i], packet.p);
        }
    }
    return result;
}

}  // namespace

Result solve_cover(const Packet& packet, Pair slopes, Budget& budget) {
    const auto gauge = choose_gauge(packet, slopes, true);
    Propagation propagation(packet, slopes, gauge);
    Result result;
    for (int b0 = packet.p - 1; b0 >= 0; --b0) {
        if (gauge.intercept_map == 0 && b0 != gauge.intercept) continue;
        for (int b1 = packet.p - 1; b1 >= 0; --b1) {
            if (gauge.intercept_map == 1 && b1 != gauge.intercept) continue;
            if (!budget.time_left()) {
                result.status = 'U';
                return result;
            }
            const Pair shifts{b0, b1};
            auto candidate = cover_placement(packet, propagation, shifts, budget);
            result.intercepts += candidate.intercepts;
            result.packable_intercepts += candidate.packable_intercepts;
            if (candidate.status == 'I' || candidate.status == 'C' || candidate.status == 'X') continue;
            candidate.intercepts = result.intercepts;
            candidate.packable_intercepts = result.packable_intercepts;
            return candidate;
        }
    }
    result.status = result.packable_intercepts ? 'X' : result.intercepts ? 'C' : 'I';
    return result;
}

std::vector<CellResult> fixed_cover(const Packet& packet, Pair slopes, Gauge gauge,
                                    const std::vector<Pair>& shifts, double deadline, long long cap) {
    Propagation propagation(packet, slopes, gauge);
    std::vector<CellResult> results;
    results.reserve(shifts.size());
    for (const Pair intercepts : shifts) {
        Budget budget{deadline, cap};
        CellResult cell;
        if (!budget.time_left()) cell.result.status = 'N';
        else cell.result = cover_placement(packet, propagation, intercepts, budget);
        cell.nodes = budget.nodes;
        results.push_back(std::move(cell));
    }
    return results;
}
