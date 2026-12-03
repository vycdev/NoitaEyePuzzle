#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <utility>
#include <vector>

namespace {
constexpr int max_labels = 83;
constexpr int max_roles = 2 * max_labels;
constexpr int max_directed_links = 2048;
using Edge = std::pair<int, int>;
using Clock = std::chrono::steady_clock;
using Count = std::uint64_t;

void require(bool condition) {
    if (!condition) {
        throw std::runtime_error("phase search invariant failed");
    }
}

std::vector<std::pair<int, int>> quarter_pairs() {
    std::vector<std::pair<int, int>> pairs;
    for (int first = 0; first < 4; ++first) {
        for (int second = first; second < 4; ++second) {
            pairs.emplace_back(first, second);
        }
    }
    return pairs;
}

std::vector<int> positions(int length, int menu, int code) {
    const int phase = code % 2;
    std::vector<int> result;
    if (menu == 3 || menu == 8) {
        const int divisions = menu == 3 ? 3 : 2;
        const int part = (code / 2) % divisions;
        for (int t = part * length / divisions; t < (part + 1) * length / divisions; ++t) {
            if ((t + phase) % 2 != 0) {
                result.push_back(t);
            }
        }
        return result;
    }
    const auto [first, second] = quarter_pairs()[code / 2];
    for (int part = 0; part < 4; ++part) {
        if (part == first || part == second) {
            continue;
        }
        for (int t = part * length / 4; t < (part + 1) * length / 4; ++t) {
            if ((t + phase + (part > first) + (part > second)) % 2 != 0) {
                result.push_back(t);
            }
        }
    }
    return result;
}

int representative(int menu, int code) {
    if (menu != 4) {
        return code;
    }
    const auto pairs = quarter_pairs();
    const auto [first, second] = pairs[code / 2];
    if (first != second) {
        return code;
    }
    const auto pair = first == 3 ? std::make_pair(2, 3) : std::make_pair(first, first + 1);
    return 2 * static_cast<int>(std::find(pairs.begin(), pairs.end(), pair) - pairs.begin()) + code % 2;
}

struct Option {
    std::vector<Edge> numeric;
    std::vector<Edge> physical;
    int multiplicity = 0;
};

struct Body {
    int length;
    std::vector<Option> options;
};

Body read_body(int labels, int menu, int arity) {
    int length;
    std::cin >> length;
    std::vector<int> body(length);
    for (auto& value : body) {
        std::cin >> value;
        require(value >= 0 && value < labels);
    }
    std::vector<Option> options(arity);
    std::vector<std::vector<int>> sites;
    for (int code = 0; code < arity; ++code) {
        sites.push_back(positions(length - 1, menu, code));
        for (const int t : sites.back()) {
            if (menu == 8 && code >= 4) {
                options[code].numeric.emplace_back(labels + body[length - 1 - t], body[length - 2 - t]);
            } else {
                options[code].numeric.emplace_back(labels + body[t], body[t + 1]);
            }
        }
        int count;
        std::cin >> count;
        for (int i = 0; i < count; ++i) {
            int tail, head;
            std::cin >> tail >> head;
            options[code].physical.emplace_back(tail, head);
        }
        require(options[code].numeric == options[code].physical);
    }
    for (int code = 0; code < arity; ++code) {
        const int weak = representative(menu, code);
        require(std::includes(sites[code].begin(), sites[code].end(), sites[weak].begin(), sites[weak].end()));
        ++options[weak].multiplicity;
    }
    std::vector<Option> reduced;
    for (auto& option : options) {
        if (option.multiplicity > 0) {
            reduced.push_back(std::move(option));
        }
    }
    return {length, std::move(reduced)};
}

class RollbackGraph {
  public:
    explicit RollbackGraph(int labels) : labels_(labels) {
        for (int i = 0; i < 2 * labels_; ++i) {
            parent_[i] = i;
            size_[i] = 1;
        }
    }

    void connect(int left, int right) {
        left = root(left);
        right = root(right);
        if (left == right) {
            return;
        }
        if (size_[left] < size_[right]) {
            std::swap(left, right);
        }
        history_.emplace_back(left, right);
        parent_[right] = left;
        size_[left] += size_[right];
    }

    std::size_t mark() const { return history_.size(); }

    void reset(std::size_t mark) {
        while (history_.size() > mark) {
            const auto [left, right] = history_.back();
            history_.pop_back();
            parent_[right] = right;
            size_[left] -= size_[right];
        }
    }

    int largest() {
        int best = 0;
        std::array<int, max_labels> keys{};
        for (int label = 0; label < labels_; ++label) {
            const int key = max_roles * root(label) + root(labels_ + label);
            keys[label] = key;
            best = std::max(best, ++count_[key]);
        }
        for (int label = 0; label < labels_; ++label) {
            count_[keys[label]] = 0;
        }
        return best;
    }

  private:
    int root(int node) const {
        while (parent_[node] != node) {
            node = parent_[node];
        }
        return node;
    }

    int labels_;
    std::array<int, max_roles> parent_{};
    std::array<int, max_roles> size_{};
    std::array<int, max_roles * max_roles> count_{};
    std::vector<Edge> history_;
};

int replay(const std::vector<const Option*>& selected, int labels) {
    std::array<int, max_roles> adjacent;
    adjacent.fill(-1);
    std::array<int, max_directed_links> next;
    std::array<int, max_directed_links> vertex;
    int size = 0;
    auto connect = [&](int a, int b) {
        require(size < max_directed_links);
        next[size] = adjacent[a];
        vertex[size] = b;
        adjacent[a] = size++;
    };
    for (const auto* option : selected) {
        for (const auto [left, right] : option->physical) {
            connect(left, right);
            connect(right, left);
        }
    }
    std::array<int, max_roles> membership;
    membership.fill(-1);
    std::array<int, max_roles> stack;
    for (int vertex_rank = 0; vertex_rank < 2 * labels; ++vertex_rank) {
        if (membership[vertex_rank] != -1) {
            continue;
        }
        int pending = 0;
        stack[pending++] = vertex_rank;
        membership[vertex_rank] = vertex_rank;
        while (pending != 0) {
            const int source = stack[--pending];
            for (int edge = adjacent[source]; edge != -1; edge = next[edge]) {
                const int target = vertex[edge];
                if (membership[target] == -1) {
                    membership[target] = vertex_rank;
                    stack[pending++] = target;
                }
            }
        }
    }
    std::array<int, max_labels> signatures;
    for (int label = 0; label < labels; ++label) {
        signatures[label] = membership[label] * max_roles + membership[labels + label];
    }
    std::sort(signatures.begin(), signatures.begin() + labels);
    int best = 1;
    int streak = 1;
    for (int i = 1; i < labels; ++i) {
        streak = signatures[i] == signatures[i - 1] ? streak + 1 : 1;
        best = std::max(best, streak);
    }
    return best;
}

class Search {
  public:
    Search(std::vector<Body> bodies, int labels, int arity, int threshold, int seconds)
        : bodies_(std::move(bodies)), labels_(labels), threshold_(threshold), graph_(labels),
          deadline_(Clock::now() + std::chrono::seconds(seconds)), factors_(bodies_.size() + 1, 1) {
        std::stable_sort(bodies_.begin(), bodies_.end(), [](const Body& a, const Body& b) {
            return a.length > b.length;
        });
        for (std::size_t i = 1; i < factors_.size(); ++i) {
            factors_[i] = arity * factors_[i - 1];
        }
    }

    void run() {
        visit(0, 0, 1);
        Count weak = 0;
        for (int cohort = 1; cohort < threshold_; ++cohort) {
            weak += histogram_[cohort];
            std::cout << "unresolved " << cohort << ' ' << histogram_[cohort] << '\n';
        }
        require(known_ + cap_ + weak == factors_.back());
        std::cout << "visited " << visited_ << "\nterms " << terminals_ << "\nplan " << factors_.back()
                  << "\nwidth5 " << known_ << "\nwidth34 " << small_ << "\ncap " << cap_ << '\n';
    }

  private:
    void visit(std::size_t depth, int edges, Count weight) {
        ++visited_;
        if (expired_ || (visited_ % 1024 == 1 && Clock::now() >= deadline_)) {
            expired_ = true;
            cap_ += weight * factors_[bodies_.size() - depth];
            return;
        }
        const bool at_end = depth == bodies_.size();
        if (at_end || edges >= 2 * threshold_ - 1) {
            const int largest = graph_.largest();
            if (at_end || largest >= threshold_) {
                require(replay(selected_, labels_) == largest);
                ++terminals_;
                const Count span = weight * factors_[bodies_.size() - depth];
                if (largest >= threshold_) {
                    known_ += span;
                } else {
                    histogram_[largest] += span;
                }
                if (largest >= 2) {
                    small_ += span;
                }
                return;
            }
        }
        const auto mark = graph_.mark();
        for (const auto& option : bodies_[depth].options) {
            for (const auto [left, right] : option.numeric) {
                graph_.connect(left, right);
            }
            selected_.push_back(&option);
            visit(depth + 1, edges + static_cast<int>(option.numeric.size()), weight * option.multiplicity);
            selected_.pop_back();
            graph_.reset(mark);
        }
    }

    std::vector<Body> bodies_;
    int labels_;
    int threshold_;
    RollbackGraph graph_;
    Clock::time_point deadline_;
    std::vector<Count> factors_;
    std::vector<const Option*> selected_;
    std::array<Count, max_labels + 1> histogram_{};
    Count visited_ = 0;
    Count terminals_ = 0;
    Count known_ = 0;
    Count small_ = 0;
    Count cap_ = 0;
    bool expired_ = false;
};
}  // namespace

int main() {
    int body_count, labels, menu, threshold, seconds;
    std::cin >> body_count >> labels >> menu >> threshold >> seconds;
    const int arity = menu == 8 ? 8 : (menu == 3 ? 6 : 20);
    std::vector<Body> bodies;
    for (int index = 0; index < body_count; ++index) {
        bodies.push_back(read_body(labels, menu, arity));
    }
    Search search(std::move(bodies), labels, arity, threshold, seconds);
    search.run();
}
