#include <array>
#include <cstdint>
#include <ctime>
#include <deque>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using Mask = std::uint8_t;
using Domains = std::vector<Mask>;
using Columns = std::array<int, 5>;
constexpr Mask all_classes = 7;

enum class Shape { distinct, first_second, first_third, second_third, all_equal };
constexpr int shape_count = 5;

Shape shape_of(const Columns& column) {
    if (column[1] == column[2] && column[2] == column[3]) return Shape::all_equal;
    if (column[1] == column[2]) return Shape::first_second;
    if (column[1] == column[3]) return Shape::first_third;
    if (column[2] == column[3]) return Shape::second_third;
    return Shape::distinct;
}

bool equalities_hold(Shape shape, const Columns& value) {
    switch (shape) {
        case Shape::distinct: return true;
        case Shape::first_second: return value[1] == value[2];
        case Shape::first_third: return value[1] == value[3];
        case Shape::second_third: return value[2] == value[3];
        case Shape::all_equal: return value[1] == value[2] && value[2] == value[3];
    }
    return false;
}

int bit(int cls) { return 1 << cls; }

bool singleton(Mask mask) { return (mask & (mask - 1)) == 0; }

int cls_index(Mask mask) {
    for (int cls = 0; cls < 3; ++cls)
        if (mask == bit(cls)) return cls;
    throw std::logic_error("expected a singleton");
}

class Supports {
public:
    Supports() {
        std::vector<Columns> transitions;
        for (int first = 0; first < 3; ++first) {
            for (int second = 0; second < 3; ++second) {
                for (int third = 0; third < 3; ++third) {
                    std::array<int, 3> count{};
                    ++count[first];
                    ++count[second];
                    ++count[third];
                    if (count[0] == 1 && count[1] == 1 && count[2] == 1) {
                        for (int cls = 0; cls < 3; ++cls)
                            transitions.push_back({cls, first, second, third, cls});
                        continue;
                    }
                    for (int doubled = 0; doubled < 3; ++doubled) {
                        if (count[doubled] != 2) continue;
                        for (int missing = 0; missing < 3; ++missing)
                            if (count[missing] == 0)
                                transitions.push_back({doubled, first, second, third, missing});
                    }
                }
            }
        }

        for (int shape = 0; shape < shape_count; ++shape) {
            for (const auto& value : transitions) {
                if (!equalities_hold(static_cast<Shape>(shape), value)) continue;
                int tuple = 0;
                for (int col = 0; col < 5; ++col)
                    tuple |= bit(value[col]) << (3 * col);
                for (int mask = 0; mask < (1 << 15); ++mask)
                    if ((mask & tuple) == tuple)
                        support_[shape][mask] |= tuple;
            }
        }
    }

    int lookup(Shape shape, int packed) const {
        return support_[static_cast<int>(shape)][packed];
    }

private:
    std::array<std::array<std::uint16_t, 1 << 15>, shape_count> support_{};
};

struct Factor {
    Columns columns;
    Shape shape;
};

struct Cap {};

struct Clock {
    std::clock_t start = std::clock();
    double budget;

    double elapsed() const {
        return static_cast<double>(std::clock() - start) / CLOCKS_PER_SEC;
    }

    void check() const {
        if (elapsed() >= budget) throw Cap{};
    }
};

class Search {
public:
    Search(const std::array<int, 3>& sizes, const std::vector<std::vector<int>>& bodies,
           int phase, const Supports& supports, const Clock& clock)
        : sizes_(sizes), labels_(sizes[0] + sizes[1] + sizes[2]), supports_(supports),
          clock_(clock), neighbors_(labels_) {
        for (const auto& body : bodies) {
            if (phase + 2 >= static_cast<int>(body.size())) continue;
            int incoming = new_state();
            for (int cell = phase; cell + 2 < static_cast<int>(body.size()); cell += 3) {
                const int outgoing = new_state();
                const Columns columns{incoming, body[cell], body[cell + 1], body[cell + 2], outgoing};
                const int factor = static_cast<int>(factors_.size());
                factors_.push_back({columns, shape_of(columns)});
                for (int variable : columns)
                    neighbors_[variable].push_back(factor);
                incoming = outgoing;
            }
        }
        for (int subset = 1; subset < 7; ++subset)
            for (int cls = 0; cls < 3; ++cls)
                if (subset & bit(cls)) capacity_[subset] += sizes_[cls];
    }

    bool run() {
        Domains domains(neighbors_.size(), all_classes);
        return descend(domains, -1);
    }

    std::vector<int> chart;
    std::uint64_t nodes = 0;
    std::uint64_t revisions = 0;

private:
    int new_state() {
        const int id = static_cast<int>(neighbors_.size());
        neighbors_.emplace_back();
        return id;
    }

    bool propagate(Domains& domains, int seed) {
        std::vector<bool> queued(factors_.size(), false);
        std::deque<int> work;
        const auto enqueue = [&](int factor) {
            if (!queued[factor]) {
                queued[factor] = true;
                work.push_back(factor);
            }
        };
        const auto wake = [&](int variable) {
            for (int factor : neighbors_[variable]) enqueue(factor);
        };
        if (seed < 0) {
            for (int i = 0; i < static_cast<int>(factors_.size()); ++i) enqueue(i);
        } else {
            wake(seed);
        }

        while (true) {
            while (!work.empty()) {
                if ((++revisions & 255) == 0) clock_.check();
                const int index = work.front();
                work.pop_front();
                queued[index] = false;
                const auto& factor = factors_[index];
                int packed = 0;
                for (int col = 0; col < 5; ++col)
                    packed |= domains[factor.columns[col]] << (3 * col);
                const int supported = supports_.lookup(factor.shape, packed);
                if (supported == 0) return false;
                if (supported == packed) continue;
                for (int col = 0; col < 5; ++col) {
                    const int variable = factor.columns[col];
                    const Mask reduced = (supported >> (3 * col)) & all_classes;
                    if (reduced == domains[variable]) continue;
                    domains[variable] = reduced;
                    for (int neighbor : neighbors_[variable])
                        if (neighbor != index) enqueue(neighbor);
                }
            }

            bool changed = false;
            if (sizes_[0] == sizes_[1]) {
                // All earlier labels are forced to class 2. At this position only
                // class 0 can introduce the equal-size pair.
                for (int label = 0; label < labels_; ++label) {
                    if (domains[label] == bit(2)) continue;
                    if (domains[label] & bit(1)) {
                        domains[label] &= ~bit(1);
                        if (!domains[label]) return false;
                        changed = true;
                        wake(label);
                    }
                    break;
                }
            }

            std::array<int, 8> domain_count{};
            for (int label = 0; label < labels_; ++label) ++domain_count[domains[label]];
            std::array<Mask, 8> banned{};
            for (int subset = 1; subset < 7; ++subset) {
                int forced = 0;
                for (int mask = subset; mask; mask = (mask - 1) & subset)
                    forced += domain_count[mask];
                if (forced > capacity_[subset]) return false;
                if (forced == capacity_[subset])
                    for (int mask = 1; mask <= all_classes; ++mask)
                        if (mask & ~subset) banned[mask] |= subset;
            }
            for (int label = 0; label < labels_; ++label) {
                const Mask reduced = domains[label] & ~banned[domains[label]];
                if (reduced == domains[label]) continue;
                if (!reduced) return false;
                domains[label] = reduced;
                changed = true;
                wake(label);
            }
            if (!changed) return true;
        }
    }

    bool descend(Domains& domains, int seed) {
        clock_.check();
        ++nodes;
        if (!propagate(domains, seed)) return false;
        int label = 0;
        while (label < labels_ && singleton(domains[label])) ++label;
        if (label == labels_) {
            for (int idx = 0; idx < labels_; ++idx)
                chart.push_back(cls_index(domains[idx]));
            return true;
        }
        for (int cls = 0; cls < 3; ++cls) {
            if (!(domains[label] & bit(cls))) continue;
            Domains child = domains;
            child[label] = bit(cls);
            if (descend(child, label)) return true;
        }
        return false;
    }

    std::array<int, 3> sizes_;
    int labels_;
    const Supports& supports_;
    const Clock& clock_;
    std::array<int, 8> capacity_{};
    std::vector<std::vector<int>> neighbors_;
    std::vector<Factor> factors_;
};

void print_chart(const std::vector<int>& chart) {
    std::cout << '[';
    for (std::size_t idx = 0; idx < chart.size(); ++idx) {
        if (idx) std::cout << ',';
        std::cout << chart[idx];
    }
    std::cout << ']';
}
}  // namespace

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    const Clock clock{std::clock(), std::stod(argv[1])};
    std::array<int, 3> sizes;
    int body_count;
    if (!(std::cin >> sizes[0] >> sizes[1] >> sizes[2] >> body_count)) return 2;
    const int labels = sizes[0] + sizes[1] + sizes[2];
    if (sizes[0] <= 0 || sizes[1] <= 0 || sizes[2] <= 0 || body_count < 1) return 2;
    std::vector<std::vector<int>> bodies(body_count);
    for (auto& body : bodies) {
        int length;
        if (!(std::cin >> length) || length < 0) return 2;
        body.resize(length);
        for (int& label : body)
            if (!(std::cin >> label) || label < 0 || label >= labels) return 2;
    }
    const Supports supports;
    std::cout << "{\"attempts\":[";
    for (int phase = 0; phase < 3; ++phase) {
        Search search(sizes, bodies, phase, supports, clock);
        const double start = clock.elapsed();
        const char* status = "unsat";
        bool stop = false;
        try {
            if (search.run()) {
                stop = true;
                status = "sat";
            }
            clock.check();
        } catch (const Cap&) {
            stop = true;
            status = "unknown";
            search.chart.clear();
        }
        if (phase) std::cout << ',';
        std::cout << "{\"phase\":" << phase << ",\"status\":\"" << status
                  << "\",\"nodes\":" << search.nodes << ",\"factor_revisions\":" << search.revisions
                  << ",\"cpu_seconds\":" << clock.elapsed() - start;
        if (!search.chart.empty()) {
            std::cout << ",\"chart\":";
            print_chart(search.chart);
        }
        std::cout << '}';
        if (stop) break;
    }
    std::cout << "],\"cpu_seconds\":" << clock.elapsed() << "}\n";
}
