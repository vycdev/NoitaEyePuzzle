// Independent ascending-pivot finite-field screen for the fixed mask census.
// Its collision flags are provisional until replayed from original CSV rows.
#include <algorithm>
#include <cassert>
#include <ctime>
#include <iostream>
#include <map>
#include <numeric>
#include <utility>
#include <vector>

constexpr int prime = 83;
using Term = std::pair<int, int>;
using Row = std::vector<Term>;

struct Elimination {
    std::vector<Row> basis;
    std::vector<int> inverse;

    explicit Elimination(int count) : basis(count), inverse(prime) {
        for (int a = 1; a < prime; ++a) {
            for (int b = 1; b < prime; ++b) {
                if ((a * b) % prime == 1) inverse[a] = b;
            }
        }
    }

    static Row add(const Row &left, const Row &right, int scalar) {
        Row sum;
        sum.reserve(left.size() + right.size());
        auto le = left.begin(), ri = right.begin();
        while (le != left.end() && ri != right.end()) {
            if (le->first < ri->first) {
                sum.push_back(*le++);
            } else if (le->first > ri->first) {
                sum.emplace_back(ri->first, (ri->second * scalar) % prime);
                ++ri;
            } else {
                int coefficient = (le->second + ri->second * scalar) % prime;
                if (coefficient) sum.emplace_back(le->first, coefficient);
                ++le;
                ++ri;
            }
        }
        sum.insert(sum.end(), le, left.end());
        for (; ri != right.end(); ++ri) {
            sum.emplace_back(ri->first, (ri->second * scalar) % prime);
        }
        return sum;
    }

    void insert(Row row) {
        while (!row.empty()) {
            auto [col, coefficient] = row.front();
            if (basis[col].empty()) {
                for (auto &term : row) term.second = (term.second * inverse[coefficient]) % prime;
                basis[col] = std::move(row);
                return;
            }
            row = add(row, basis[col], prime - coefficient);
        }
    }

    std::vector<Row> forms() const {
        std::vector<Row> result(basis.size());
        for (int variable = int(basis.size()) - 1; variable >= 0; --variable) {
            const Row &row = basis[variable];
            if (row.empty()) {
                result[variable].emplace_back(variable, 1);
            } else {
                for (auto term = row.begin() + 1; term != row.end(); ++term) {
                    result[variable] = add(result[variable], result[term->first],
                                           prime - term->second);
                }
            }
        }
        return result;
    }
};

struct Partition {
    std::vector<int> parent, size;
    explicit Partition(int count) : parent(count), size(count, 1) {
        std::iota(parent.begin(), parent.end(), 0);
    }
    int root(int node) {
        if (parent[node] != node) parent[node] = root(parent[node]);
        return parent[node];
    }
    void join(int first, int second) {
        first = root(first);
        second = root(second);
        if (first == second) return;
        if (size[first] < size[second]) std::swap(first, second);
        parent[second] = first;
        size[first] += size[second];
    }
};

struct Cell {
    int previous, current;
};

int main(int argc, char **argv) {
    assert(argc == 2);
    double limit = std::stod(argv[1]);
    int card_count, cell_count, column_count, mask_count;
    std::cin >> card_count >> cell_count >> column_count >> mask_count;
    std::vector<int> card_panels(card_count);
    for (auto &panel : card_panels) std::cin >> panel;
    std::vector<Cell> cells(cell_count);
    for (auto &cell : cells) std::cin >> cell.previous >> cell.current;
    std::vector<std::vector<int>> columns(column_count);
    for (auto &column : columns) {
        int count;
        std::cin >> count;
        column.resize(count);
        for (auto &cell : column) std::cin >> cell;
    }

    for (int index = 0; index < mask_count; ++index) {
        if (double(std::clock()) / CLOCKS_PER_SEC >= limit) break;
        int removed;
        std::cin >> removed;
        std::vector<bool> missing(column_count);
        for (int j = 0; j < removed; ++j) {
            int column;
            std::cin >> column;
            missing[column] = true;
        }
        assert(std::cin);

        Partition partition(cell_count);
        for (int column = 0; column < column_count; ++column) {
            if (missing[column]) continue;
            const auto &incidence = columns[column];
            for (int k = 1; k < int(incidence.size()); ++k) {
                partition.join(incidence.front(), incidence[k]);
            }
        }
        Elimination elimination(card_count);
        std::vector<int> representative(cell_count, -1);
        for (int index = 0; index < cell_count; ++index) {
            Cell cell = cells[index];
            if (cell.previous < 0) continue;
            int &choice = representative[partition.root(index)];
            if (choice < 0) {
                choice = index;
                continue;
            }
            Cell other = cells[choice];
            Row terms = {{cell.current, 1}, {other.previous, 1},
                         {cell.previous, prime - 1}, {other.current, prime - 1}};
            std::sort(terms.begin(), terms.end());
            Row row;
            for (int i = 0; i < int(terms.size());) {
                int variable = terms[i].first;
                int coefficient = 0;
                do {
                    coefficient += terms[i++].second;
                } while (i < int(terms.size()) && terms[i].first == variable);
                if (coefficient % prime) row.emplace_back(variable, coefficient % prime);
            }
            elimination.insert(std::move(row));
        }
        auto forms = elimination.forms();
        std::map<std::pair<int, Row>, int> seen;
        int a = -1, b = -1, rank = 0;
        for (int card = 0; card < card_count; ++card) {
            if (!elimination.basis[card].empty()) ++rank;
            if (a >= 0) continue;
            auto [it, added] = seen.emplace(std::make_pair(card_panels[card], std::move(forms[card])), card);
            if (!added) {
                a = it->second;
                b = card;
            }
        }
        std::cout << index << ' ' << rank << ' ' << a << ' ' << b << '\n';
    }
}
