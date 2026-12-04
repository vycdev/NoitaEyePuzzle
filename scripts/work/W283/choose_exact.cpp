#include <algorithm>
#include <array>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <utility>
#include <vector>

namespace {
constexpr int kMaxChoices = 6;

struct Column {
    int coordinate;
    std::uint64_t cases;
};

struct Best {
    int count = 0;
    std::vector<int> coordinates;
};

class Exhaustive {
public:
    explicit Exhaustive(std::vector<Column> columns) : columns_(std::move(columns)) {}

    void run() {
        std::vector<int> selected;
        visit(0, 0, selected);
    }

    void report() const {
        Best incumbent;
        for (std::size_t n = 0; n < best_.size(); ++n) {
            improve(incumbent, best_[n].count, best_[n].coordinates);
            std::cout << n << ' ' << visited_[n] << ' ' << incumbent.count;
            for (int bit : incumbent.coordinates) {
                std::cout << ' ' << bit;
            }
            std::cout << '\n';
        }
    }

private:
    static void improve(Best& current, int count, const std::vector<int>& selected) {
        if (count > current.count ||
            (count == current.count &&
             (selected.size() < current.coordinates.size() ||
              (selected.size() == current.coordinates.size() && selected < current.coordinates)))) {
            current = Best{count, selected};
        }
    }

    void visit(std::size_t start, std::uint64_t covered, std::vector<int>& selected) {
        const auto count = static_cast<std::size_t>(selected.size());
        ++visited_[count];
        improve(best_[count], __builtin_popcountll(covered), selected);
        if (count == kMaxChoices) {
            return;
        }
        for (std::size_t i = start; i < columns_.size(); ++i) {
            selected.push_back(columns_[i].coordinate);
            visit(i + 1, covered | columns_[i].cases, selected);
            selected.pop_back();
        }
    }

    std::vector<Column> columns_;
    std::array<Best, kMaxChoices + 1> best_{};
    std::array<std::uint64_t, kMaxChoices + 1> visited_{};
};
}

int main() {
    int count;
    if (!(std::cin >> count) || count < 0 || count > 80) {
        return 2;
    }
    std::vector<Column> columns;
    for (int i = 0; i < count; ++i) {
        Column next;
        if (!(std::cin >> next.coordinate >> next.cases) || next.cases == 0 ||
            (!columns.empty() && next.coordinate <= columns.back().coordinate)) {
            return 2;
        }
        columns.push_back(next);
    }
    Exhaustive search(std::move(columns));
    search.run();
    search.report();
    std::cout << static_cast<double>(std::clock()) / CLOCKS_PER_SEC << '\n';
}
