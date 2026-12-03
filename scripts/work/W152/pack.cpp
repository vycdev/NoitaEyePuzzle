#include "packing.hpp"

// The first route projects chord and gauge constraints onto the intercepts.
// Only after choosing concrete intercepts are component placements generated.
namespace {

using Linear = std::array<int, 3>;
using Equation = std::array<int, 4>;

struct Component {
    std::vector<int> labels;
    std::vector<Equation> equations;
    bool fixed_root = false;
    Linear root{};
};

void normalize(Equation& row, int pivot, const Packet& packet) {
    const int inverse = packet.inverses[row[pivot]];
    for (int& value : row) value = value * inverse % packet.p;
}

void subtract(Equation& row, const Equation& pivot, int column, int p) {
    const int factor = row[column];
    for (int i = column; i < 4; ++i) row[i] = mod(row[i] - factor * pivot[i], p);
}

class Intercepts {
    const Packet& packet;
    std::array<Equation, 3> pivots{};
    bool consistent = true;

public:
    explicit Intercepts(const Packet& input) : packet(input) {}

    void add(Equation row) {
        for (int col = 1; col <= 2; ++col) {
            if (!row[col]) continue;
            if (pivots[col][col]) {
                subtract(row, pivots[col], col, packet.p);
            } else {
                normalize(row, col, packet);
                pivots[col] = row;
                return;
            }
        }
        if (row[3]) consistent = false;
    }

    std::vector<Pair> choices() const {
        std::vector<Pair> settings;
        if (!consistent) return settings;
        for (int b1 = 0; b1 < packet.p; ++b1) {
            if (pivots[2][2] && b1 != pivots[2][3]) continue;
            if (pivots[1][1]) {
                settings.push_back({mod(pivots[1][3] - pivots[1][2] * b1, packet.p), b1});
            } else {
                for (int b0 = 0; b0 < packet.p; ++b0) settings.push_back({b0, b1});
            }
        }
        return settings;
    }
};

class Projection {
    const Packet& packet;

public:
    std::vector<Component> components;
    std::vector<Linear> form;
    Intercepts intercepts;

    Projection(const Packet& input, Pair slopes, Gauge gauge)
        : packet(input), form(input.labels.size()), intercepts(input) {
        std::vector<int> component_of(form.size(), -1);
        for (int start = 0; start < static_cast<int>(form.size()); ++start) {
            if (component_of[start] >= 0) continue;
            const int index = static_cast<int>(components.size());
            Component component;
            component.labels.push_back(start);
            component_of[start] = index;
            form[start][0] = 1;
            for (size_t i = 0; i < component.labels.size(); ++i) {
                const int parent = component.labels[i];
                for (const auto arc : packet.neighbors[parent]) {
                    if (component_of[arc.label] >= 0) continue;
                    const int map = packet.edges[arc.edge].map;
                    const int factor = arc.forward ? slopes[map] : packet.inverses[slopes[map]];
                    for (int k = 0; k < 3; ++k) {
                        form[arc.label][k] = form[parent][k] * factor % packet.p;
                    }
                    int& intercept_coefficient = form[arc.label][map + 1];
                    intercept_coefficient = mod(intercept_coefficient + (arc.forward ? 1 : -factor),
                                                packet.p);
                    component.labels.push_back(arc.label);
                    component_of[arc.label] = index;
                }
            }
            components.push_back(std::move(component));
        }
        for (const auto [x, y, map] : packet.edges) {
            Equation row{};
            for (int i = 0; i < 3; ++i) row[i] = mod(form[y][i] - slopes[map] * form[x][i], packet.p);
            row[map + 1] = mod(row[map + 1] - 1, packet.p);
            components[component_of[x]].equations.push_back(row);
        }
        for (const auto [label, value] : {Pair{gauge.zero, 0}, Pair{gauge.one, 1}}) {
            if (label < 0) continue;
            const auto coefficients = form[label];
            components[component_of[label]].equations.push_back(
                {coefficients[0], coefficients[1], coefficients[2], value});
        }
        if (gauge.intercept_map >= 0) {
            Equation row{0, 0, 0, gauge.intercept};
            row[gauge.intercept_map + 1] = 1;
            intercepts.add(row);
        }
        for (auto& component : components) {
            const auto pivot = std::find_if(component.equations.begin(), component.equations.end(),
                                            [](Equation row) { return row[0] != 0; });
            if (pivot != component.equations.end()) {
                Equation root = *pivot;
                normalize(root, 0, packet);
                component.fixed_root = true;
                component.root = {root[3], -root[1], -root[2]};
                for (auto& row : component.equations) subtract(row, root, 0, packet.p);
            }
            for (auto row : component.equations) intercepts.add(row);
        }
    }

    int coordinate(int label, int root, Pair b) const {
        const auto [coefficient, b0, b1] = form[label];
        return (coefficient * root + b0 * b[0] + b1 * b[1]) % packet.p;
    }

    std::vector<Domain> placements(Pair shifts) const {
        std::vector<Domain> domains;
        domains.reserve(components.size());
        for (const auto& component : components) {
            Domain domain{component.labels, {}};
            const auto [constant, b0, b1] = component.root;
            const int first = component.fixed_root
                ? mod(constant + b0 * shifts[0] + b1 * shifts[1], packet.p) : 0;
            const int end = component.fixed_root ? first + 1 : packet.p;
            for (int root = first; root < end; ++root) {
                Mask occupied;
                for (int label : component.labels) occupied.set(coordinate(label, root, shifts));
                if (occupied.size() == static_cast<int>(component.labels.size())) {
                    domain.add(occupied, root);
                }
            }
            if (domain.placements.empty()) return {};
            domains.push_back(std::move(domain));
        }
        return domains;
    }
};

class Packing {
    const std::vector<Domain>& components;
    Budget& budget;
    std::vector<std::array<Mask, MAX_FIELD>> by_coordinate;
    std::unordered_set<std::string> failed;

    static std::string key(const std::vector<Mask>& domains) {
        std::string result;
        result.reserve(domains.size() * 2 * sizeof(uint64_t));
        for (const auto& [lo, hi] : domains) {
            result.append(reinterpret_cast<const char*>(&lo), sizeof(lo));
            result.append(reinterpret_cast<const char*>(&hi), sizeof(hi));
        }
        return result;
    }

    char descend(const std::vector<Mask>& domains) {
        if (!budget.enter()) return 'U';
        int selected = -1;
        int smallest = MAX_FIELD + 1;
        for (int j = 0; j < static_cast<int>(domains.size()); ++j) {
            if (!domains[j].any()) continue;
            const int count = domains[j].size();
            if (count < smallest || (count == smallest &&
                    components[j].labels.size() > components[selected].labels.size())) {
                selected = j;
                smallest = count;
            }
        }
        if (selected < 0) return 'S';
        const std::string state = key(domains);
        if (failed.count(state)) return 'X';
        Mask candidates = domains[selected];
        while (candidates.any()) {
            const int candidate = candidates.pop();
            const auto& placement = components[selected].placements[candidate];
            auto remaining = domains;
            remaining[selected] = {};
            bool supported = true;
            for (size_t j = 0; j < remaining.size() && supported; ++j) {
                if (!remaining[j].any()) continue;
                Mask blocked;
                for (Mask occupied = placement.occupied; occupied.any();) {
                    blocked = blocked | by_coordinate[j][occupied.pop()];
                }
                remaining[j] = remaining[j].without(blocked);
                supported = remaining[j].any();
            }
            if (!supported) continue;
            const char result = descend(remaining);
            if (result == 'S') roots[selected] = placement.root;
            if (result != 'X') return result;
        }
        if (failed.size() < 50000) failed.insert(state);
        return 'X';
    }

public:
    std::vector<int> roots;

    Packing(const std::vector<Domain>& domains, Budget& shared)
        : components(domains), budget(shared), by_coordinate(domains.size()), roots(domains.size()) {}

    char run() {
        std::vector<Mask> active(components.size());
        for (size_t i = 0; i < components.size(); ++i) {
            const auto& placements = components[i].placements;
            for (size_t j = 0; j < placements.size(); ++j) {
                active[i].set(static_cast<int>(j));
                for (Mask seats = placements[j].occupied; seats.any();) {
                    by_coordinate[i][seats.pop()].set(static_cast<int>(j));
                }
            }
        }
        return descend(active);
    }
};

Result pack_placement(const Projection& projected, Pair shifts, Budget& budget) {
    Result result;
    result.intercepts = 1;
    const auto domains = projected.placements(shifts);
    if (domains.empty()) {
        result.status = 'C';
        return result;
    }
    result.packable_intercepts = 1;
    Packing search(domains, budget);
    result.status = search.run();
    if (result.status != 'S') return result;
    result.shifts = shifts;
    result.chart.resize(projected.form.size());
    for (size_t i = 0; i < domains.size(); ++i) {
        for (int label : domains[i].labels) {
            result.chart[label] = projected.coordinate(label, search.roots[i], shifts);
        }
    }
    return result;
}

}  // namespace

Result solve_primary(const Packet& packet, Pair slopes, Budget& budget) {
    const Projection projected(packet, slopes, choose_gauge(packet, slopes, false));
    Result result;
    for (const Pair shifts : projected.intercepts.choices()) {
        if (!budget.time_left()) {
            result.status = 'U';
            return result;
        }
        auto candidate = pack_placement(projected, shifts, budget);
        result.intercepts += candidate.intercepts;
        result.packable_intercepts += candidate.packable_intercepts;
        if (candidate.status == 'C' || candidate.status == 'X') continue;
        candidate.intercepts = result.intercepts;
        candidate.packable_intercepts = result.packable_intercepts;
        return candidate;
    }
    result.status = result.packable_intercepts ? 'X' : result.intercepts ? 'C' : 'I';
    return result;
}

std::vector<CellResult> fixed_primary(const Packet& packet, Pair slopes, Gauge gauge,
                                      const std::vector<Pair>& shifts, double deadline, long long cap) {
    const Projection projected(packet, slopes, gauge);
    std::array<std::array<bool, MAX_FIELD>, MAX_FIELD> legal{};
    for (const auto [b0, b1] : projected.intercepts.choices()) legal[b0][b1] = true;
    std::vector<CellResult> results;
    results.reserve(shifts.size());
    for (const auto [b0, b1] : shifts) {
        Budget budget{deadline, cap};
        CellResult cell;
        if (!budget.time_left()) cell.result.status = 'N';
        else if (legal[b0][b1]) cell.result = pack_placement(projected, {b0, b1}, budget);
        cell.nodes = budget.nodes;
        results.push_back(std::move(cell));
    }
    return results;
}
