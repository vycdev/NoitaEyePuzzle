// Minimum and maximum total source lengths in a relaxed injective chart.
#include <algorithm>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int forbidden = 100000;

int assignment_cost(const std::vector<std::vector<int>>& costs) {
    const int size = static_cast<int>(costs.size());
    std::vector<int> row_dual(size + 1), col_dual(size + 1), owner(size + 1), prior(size + 1);
    for (int row = 1; row <= size; ++row) {
        owner[0] = row;
        std::vector<int> distance(size + 1, 2 * forbidden);
        std::vector<bool> visited(size + 1);
        int column = 0;
        do {
            visited[column] = true;
            const int active_row = owner[column];
            int next_column = 0;
            int step = 2 * forbidden;
            for (int candidate = 1; candidate <= size; ++candidate) {
                if (visited[candidate]) continue;
                const int slack = costs[active_row - 1][candidate - 1] -
                    row_dual[active_row] - col_dual[candidate];
                if (slack < distance[candidate]) {
                    distance[candidate] = slack;
                    prior[candidate] = column;
                }
                if (distance[candidate] < step) {
                    step = distance[candidate];
                    next_column = candidate;
                }
            }
            if (!next_column) throw std::logic_error("Assignment dual step has no column");
            for (int candidate = 0; candidate <= size; ++candidate) {
                if (visited[candidate]) {
                    row_dual[owner[candidate]] += step;
                    col_dual[candidate] -= step;
                } else {
                    distance[candidate] -= step;
                }
            }
            column = next_column;
        } while (owner[column]);
        do {
            const int next_column = prior[column];
            owner[column] = owner[next_column];
            column = next_column;
        } while (column);
    }

    int total = 0;
    for (int column = 1; column <= size; ++column) {
        const int edge = costs[owner[column] - 1][column - 1];
        if (edge == forbidden) return forbidden;
        total += edge;
    }
    return total;
}

int main() {
    std::ios::sync_with_stdio(false);
    int size, jobs;
    std::cin >> size >> jobs;
    std::vector<int> widths(size);
    for (int& width : widths) std::cin >> width;
    for (int job = 0; job < jobs; ++job) {
        std::vector<std::vector<int>> cost(size, std::vector<int>(size));
        for (auto& row : cost) {
            int weight;
            std::string allowed;
            std::cin >> weight >> allowed;
            if (static_cast<int>(allowed.size()) != size) throw std::runtime_error("Bad assignment row");
            for (int value = 0; value < size; ++value) {
                row[value] = allowed[value] == '1' ? weight * widths[value] : forbidden;
            }
        }
        const int lower = assignment_cost(cost);
        for (auto& row : cost) {
            for (int& edge : row) {
                if (edge != forbidden) edge = -edge;
            }
        }
        const int upper = assignment_cost(cost);
        if ((lower == forbidden) != (upper == forbidden)) throw std::logic_error("Inconsistent supports");
        if (lower == forbidden) std::cout << "none\n";
        else std::cout << lower << ' ' << -upper << '\n';
    }
}
