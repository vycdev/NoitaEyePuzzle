#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <queue>
#include <vector>

namespace {

constexpr int capacity = 90;
using Form = std::array<int, capacity>;

struct Arrow {
    int from;
    int to;
    int generator;
};

struct Step {
    int source;
    int target;
    int edge;
    bool forward;
};

class Forest {
public:
    Forest(int prime, int generators) : p_(prime), generators_(generators) {
        for (int a = 1; a < p_; ++a) {
            for (int b = 1; b < p_; ++b) {
                if (a * b % p_ == 1) {
                    inverse_[a] = b;
                    break;
                }
            }
        }
    }

    void read() {
        std::array<std::vector<int>, capacity> neighbors;
        std::array<bool, capacity> used{};
        for (int g = 0; g < generators_; ++g) {
            int count;
            std::cin >> count;
            empty_generators_ += count == 0;
            for (int i = 0; i < count; ++i) {
                int x, y;
                std::cin >> x >> y;
                const int index = static_cast<int>(edges_.size());
                edges_.push_back({x, y, g});
                used[x] = used[y] = true;
                neighbors[x].push_back(index);
                neighbors[y].push_back(index);
            }
        }
        std::vector<bool> is_tree(edges_.size());
        std::array<bool, capacity> seen{};
        for (int root = 0; root < p_; ++root) {
            if (!used[root]) {
                continue;
            }
            labels_.push_back(root);
            if (seen[root]) {
                continue;
            }
            roots_.push_back(root);
            std::queue<int> agenda;
            seen[root] = true;
            agenda.push(root);
            while (!agenda.empty()) {
                const int source = agenda.front();
                agenda.pop();
                for (const int index : neighbors[source]) {
                    const auto& arrow = edges_[index];
                    const bool forward = arrow.from == source;
                    const int target = forward ? arrow.to : arrow.from;
                    if (!seen[target]) {
                        seen[target] = true;
                        agenda.push(target);
                        steps_.push_back({source, target, index, forward});
                        is_tree[index] = true;
                    }
                }
            }
        }
        for (std::size_t i = 0; i < edges_.size(); ++i) {
            if (!is_tree[i]) {
                closing_.push_back(edges_[i]);
            }
        }
        width_ = generators_ + static_cast<int>(roots_.size());
    }

    bool verify(const std::vector<int>& slopes, char kind, int left, int right) const {
        std::array<Form, capacity> coordinates{};
        for (std::size_t i = 0; i < roots_.size(); ++i) {
            coordinates[roots_[i]][generators_ + i] = 1;
        }
        for (const auto& step : steps_) {
            const int g = edges_[step.edge].generator;
            const int factor = step.forward ? slopes[g] : inverse_[slopes[g]];
            auto& target = coordinates[step.target];
            for (int i = 0; i < width_; ++i) {
                target[i] = factor * coordinates[step.source][i] % p_;
            }
            target[g] = modulo(target[g] + (step.forward ? 1 : -factor));
        }

        std::array<Form, capacity> basis{};
        for (const auto& arrow : closing_) {
            Form row{};
            for (int i = 0; i < width_; ++i) {
                row[i] = modulo(coordinates[arrow.to][i] - slopes[arrow.generator] * coordinates[arrow.from][i]);
            }
            row[arrow.generator] = modulo(row[arrow.generator] - 1);
            if (!insert(basis, row)) {
                return kind == 'I';
            }
        }
        if (kind == 'R') {
            int rank = 0;
            for (int i = 0; i < width_; ++i) {
                rank += basis[i][i] == 1;
            }
            return width_ - rank - empty_generators_ - !labels_.empty() == left;
        }
        for (std::size_t i = 0; i < labels_.size() && i < 2; ++i) {
            Form row = coordinates[labels_[i]];
            row[width_] = modulo(-static_cast<int>(i));
            if (!insert(basis, row)) {
                return kind == 'I';
            }
        }
        if (kind != 'C' || left == right || !std::binary_search(labels_.begin(), labels_.end(), left)
            || !std::binary_search(labels_.begin(), labels_.end(), right)) {
            return false;
        }
        Form row{};
        for (int i = 0; i < width_; ++i) {
            row[i] = modulo(coordinates[left][i] - coordinates[right][i]);
        }
        reduce(basis, row);
        for (int i = 0; i <= width_; ++i) {
            if (row[i]) {
                return false;
            }
        }
        return true;
    }

private:
    int p_;
    int generators_;
    int width_ = 0;
    int empty_generators_ = 0;
    std::array<int, capacity> inverse_{};
    std::vector<Arrow> edges_;
    std::vector<Arrow> closing_;
    std::vector<Step> steps_;
    std::vector<int> labels_;
    std::vector<int> roots_;

    int modulo(int x) const {
        const int residue = x % p_;
        return residue < 0 ? residue + p_ : residue;
    }

    void reduce(const std::array<Form, capacity>& basis, Form& row) const {
        for (int column = width_ - 1; column >= 0; --column) {
            if (row[column] != 0 && basis[column][column] == 1) {
                const int factor = row[column];
                for (int i = 0; i < column; ++i) {
                    row[i] = modulo(row[i] - factor * basis[column][i]);
                }
                row[column] = 0;
                row[width_] = modulo(row[width_] - factor * basis[column][width_]);
            }
        }
    }

    bool insert(std::array<Form, capacity>& basis, Form row) const {
        reduce(basis, row);
        for (int column = width_ - 1; column >= 0; --column) {
            if (row[column]) {
                const int multiplier = inverse_[row[column]];
                for (int i = 0; i <= column; ++i) {
                    row[i] = row[i] * multiplier % p_;
                }
                row[width_] = row[width_] * multiplier % p_;
                basis[column] = row;
                return true;
            }
        }
        return row[width_] == 0;
    }
};

}  // namespace

int main() {
    std::ios::sync_with_stdio(false);
    double seconds;
    int prime, generators, cases;
    if (!(std::cin >> seconds >> prime >> generators >> cases)) {
        return 2;
    }
    const double deadline = std::clock() + seconds * CLOCKS_PER_SEC;
    Forest forest(prime, generators);
    forest.read();
    int checked = 0;
    std::vector<int> slopes(generators);
    for (int i = 0; i < cases; ++i) {
        if (i % 64 == 0 && std::clock() >= deadline) {
            break;
        }
        for (int& value : slopes) {
            std::cin >> value;
        }
        char kind;
        int left, right;
        std::cin >> kind >> left >> right;
        if (!forest.verify(slopes, kind, left, right)) {
            std::cerr << "invalid linear certificate at input row " << i << '\n';
            return 3;
        }
        ++checked;
    }
    std::cout << checked << '\n';
    return 0;
}
