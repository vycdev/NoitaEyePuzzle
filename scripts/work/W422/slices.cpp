// Exhaust small coordinate-change supports around a projected chart.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <string>
#include <vector>

struct Equation {
    int constant;
    std::vector<int> coefficients;
};

struct Option {
    std::vector<int> selected;
    int hit, incidence;
};

double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }

struct Forbidden {
    int origin;
    std::array<int, 3> slope;
};

struct Slices {
    int prime, width;
    double deadline;
    uint64_t visits = 0;
    int supports = 0;
    bool cap = false;
    std::vector<int> inverse, center, answer;
    std::vector<Equation> rows;

    int mod(int x) const {
        const int r = x % prime;
        return r < 0 ? r + prime : r;
    }

    bool visit(int depth, int size, const std::array<std::vector<Forbidden>, 3> &rules,
               std::array<int, 3> &changes) {
        if (++visits % 128 == 1 && cpu() >= deadline) {
            cap = true;
            return false;
        }
        std::array<bool, 128> banned{};
        banned[0] = true;
        int remaining = prime - 1;
        for (const auto &rule : rules[depth]) {
            int target = rule.origin;
            for (int i = 0; i < depth; ++i) target += rule.slope[i] * changes[i];
            target %= prime;
            if (!banned[target]) {
                banned[target] = true;
                if (--remaining == 0) return false;
            }
        }
        for (int change = 1; change < prime; ++change) {
            if (banned[change]) continue;
            changes[depth] = change;
            if (depth + 1 == size || visit(depth + 1, size, rules, changes)) return true;
            if (cap) return false;
        }
        return false;
    }

    bool try_support(const std::vector<int> &selected) {
        if (cpu() >= deadline) {
            cap = true;
            return false;
        }
        ++supports;
        std::array<std::vector<Forbidden>, 3> rules;
        for (const Equation &row : rows) {
            int last = -1;
            for (int i = int(selected.size()) - 1; i >= 0; --i) {
                if (row.coefficients[selected[i]]) {
                    last = i;
                    break;
                }
            }
            if (last == -1) {
                if (row.constant == 0) return false;
                continue;
            }
            int scale = -inverse[row.coefficients[selected[last]]];
            Forbidden rule{mod(scale * row.constant), {}};
            for (int i = 0; i < last; ++i) rule.slope[i] = mod(scale * row.coefficients[selected[i]]);
            rules[last].push_back(rule);
        }
        std::array<int, 3> changes{};
        if (!visit(0, int(selected.size()), rules, changes)) return false;
        answer = center;
        for (int i = 0; i < int(selected.size()); ++i) {
            answer[selected[i]] = mod(center[selected[i]] + changes[i]);
        }
        return true;
    }

    bool run() {
        const Equation *smallest = nullptr;
        int degree = width + 1;
        std::vector<int> incidence(width);
        std::vector<const Equation *> failed;
        for (const Equation &row : rows) {
            int terms = 0;
            for (int v = 0; v < width; ++v) {
                if (row.coefficients[v]) {
                    ++terms;
                    ++incidence[v];
                }
            }
            if (row.constant != 0) continue;
            failed.push_back(&row);
            if (terms < degree) {
                smallest = &row;
                degree = terms;
            }
        }
        if (!smallest) {
            answer = center;
            return true;
        }
        auto possible = [&](const std::vector<int> &selected) {
            return std::any_of(selected.begin(), selected.end(),
                               [&](int v) { return smallest->coefficients[v]; });
        };
        for (int i = 0; i < width; ++i) {
            if (possible({i}) && try_support({i})) return true;
            if (cap) return false;
        }
        for (int i = 0; i < width; ++i) {
            for (int j = i + 1; j < width; ++j) {
                if (possible({i, j}) && try_support({i, j})) return true;
                if (cap) return false;
            }
        }
        std::vector<Option> triples;
        for (int i = 0; i < width; ++i) {
            for (int j = i + 1; j < width; ++j) {
                for (int k = j + 1; k < width; ++k) {
                    if (!possible({i, j, k})) continue;
                    int hit = 0;
                    for (const auto *row : failed) {
                        if (row->coefficients[i] || row->coefficients[j] || row->coefficients[k]) ++hit;
                    }
                    triples.push_back({{i, j, k}, hit, incidence[i] + incidence[j] + incidence[k]});
                }
            }
        }
        std::sort(triples.begin(), triples.end(), [](const auto &a, const auto &b) {
            if (a.hit != b.hit) return a.hit > b.hit;
            if (a.incidence != b.incidence) return a.incidence < b.incidence;
            return a.selected < b.selected;
        });
        for (int i = 0; i < std::min(int(triples.size()), 192); ++i) {
            if (try_support(triples[i].selected)) return true;
            if (cap) return false;
        }
        return false;
    }
};

int main(int argc, char **argv) {
    assert(argc == 2);
    Slices search;
    int count;
    std::cin >> search.prime >> search.width >> count;
    assert(search.prime > 1 && search.prime < 128);
    search.center.resize(search.width);
    for (int &value : search.center) std::cin >> value;
    search.inverse.resize(search.prime);
    for (int a = 1; a < search.prime; ++a) {
        for (int b = 1; b < search.prime; ++b) {
            if (a * b % search.prime == 1) search.inverse[a] = b;
        }
        assert(search.inverse[a]);
    }
    for (int i = 0; i < count; ++i) {
        int length;
        std::cin >> length;
        Equation row{0, std::vector<int>(search.width)};
        for (int j = 0; j < length; ++j) {
            int variable, slope;
            std::cin >> variable >> slope;
            assert(0 <= variable && variable < search.width && 0 < slope && slope < search.prime);
            row.coefficients[variable] = slope;
            row.constant = search.mod(row.constant + slope * search.center[variable]);
        }
        search.rows.push_back(std::move(row));
    }
    assert(std::cin);
    search.deadline = cpu() + std::stod(argv[1]);
    bool solved = search.run();
    if (solved) {
        for (const auto &row : search.rows) {
            int sum = 0;
            for (int v = 0; v < search.width; ++v) sum += row.coefficients[v] * search.answer[v];
            assert(search.mod(sum) != 0);
        }
    }
    std::cout << (solved ? "FEASIBLE" : search.cap ? "CAPPED" : "SLICE_MENU_MISS") << ' '
              << search.supports << ' ' << search.visits << ' ' << cpu() << '\n';
    if (solved) {
        for (int v : search.answer) std::cout << v << ' ';
        std::cout << '\n';
    }
}
