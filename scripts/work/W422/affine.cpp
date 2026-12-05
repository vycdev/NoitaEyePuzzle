// Exact branching on differences between observed glyph positions.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

struct PairForm {
    int id, constant;
    std::vector<std::pair<int, int>> terms;
};

struct CoverNode {
    int pair;
    int children;
};

double cpu() { return double(std::clock()) / CLOCKS_PER_SEC; }

struct Search {
    int prime, width;
    double deadline;
    std::vector<int> inverse, sample;
    std::vector<CoverNode> cover;
    std::vector<std::vector<int>> residues;
    uint64_t visits = 0;
    bool capped = false;

    Search(int prime, int width, std::vector<int> sample, double deadline)
        : prime(prime), width(width), deadline(deadline), inverse(prime), sample(std::move(sample)),
          residues(prime, std::vector<int>(prime)) {
        for (int a = 0; a < prime; ++a) {
            for (int b = 0; b < prime; ++b) {
                residues[a][b] = a * b % prime;
                if (a * b % prime == 1) inverse[a] = b;
            }
        }
    }

    int mod(int x) const {
        const int value = x % prime;
        return value < 0 ? value + prime : value;
    }

    int value(const PairForm &row) const {
        int result = row.constant;
        for (auto [variable, slope] : row.terms) result += sample[variable] * slope;
        return result % prime;
    }

    // Express the eliminated parameter as a sparse affine function of the rest.
    std::vector<PairForm> substitute(const std::vector<PairForm> &rows, const PairForm &selected,
                                     int pivot, int root, int inv) const {
        std::vector<PairForm> reduced;
        reduced.reserve(rows.size() - 1);
        for (const PairForm &row : rows) {
            if (row.id == selected.id) continue;
            auto at = std::lower_bound(row.terms.begin(), row.terms.end(), std::make_pair(pivot, 0));
            if (at == row.terms.end() || at->first != pivot) {
                reduced.push_back(row);
                continue;
            }
            int slope = at->second;
            int scale = mod(-slope * inv);
            PairForm next{row.id, (row.constant + residues[slope][root]) % prime, {}};
            next.terms.reserve(row.terms.size() + selected.terms.size());
            auto a = row.terms.begin(), b = selected.terms.begin();
            while (a != row.terms.end() || b != selected.terms.end()) {
                int column = std::min(a == row.terms.end() ? width : a->first,
                                      b == selected.terms.end() ? width : b->first);
                int coefficient = 0;
                if (a != row.terms.end() && a->first == column) coefficient += (a++)->second;
                if (b != selected.terms.end() && b->first == column) {
                    coefficient += residues[scale][(b++)->second];
                }
                if (column != pivot && coefficient % prime) {
                    next.terms.emplace_back(column, coefficient % prime);
                }
            }
            if (next.terms.empty()) {
                if (next.constant) continue;
                return {std::move(next)};
            }
            reduced.push_back(std::move(next));
        }
        return reduced;
    }

    bool visit(const std::vector<PairForm> &rows, bool root) {
        if (++visits > 200000 || cpu() >= deadline) {
            capped = true;
            return false;
        }
        const PairForm *collision = nullptr;
        for (const PairForm &row : rows) {
            if (value(row)) continue;
            if (row.terms.empty()) {
                cover.push_back({row.id, 0});
                return false;
            }
            if (!collision || row.terms.size() < collision->terms.size()) collision = &row;
        }
        if (!collision) return true;

        // Break the single global scaling symmetry at the homogeneous root.
        int children = root ? 1 : prime - 1;
        cover.push_back({collision->id, children});
        std::vector<int> degrees(width);
        for (const PairForm &row : rows) {
            for (auto [v, slope] : row.terms) ++degrees[v];
        }
        auto [pivot, slope] = *std::min_element(
            collision->terms.begin(), collision->terms.end(), [&](auto a, auto b) {
                return degrees[a.first] < degrees[b.first];
            });
        int inv = inverse[slope];
        int previous = sample[pivot];
        auto suffix = *collision;
        suffix.terms.erase(std::find_if(suffix.terms.begin(), suffix.terms.end(),
                                        [&](auto term) { return term.first == pivot; }));

        std::vector<std::pair<int, int>> order;
        int start = value(suffix);
        if (root) {
            order.emplace_back(0, 1);
        } else {
            std::vector<int> costs(prime);
            for (const PairForm &row : rows) {
                auto at = std::lower_bound(row.terms.begin(), row.terms.end(), std::make_pair(pivot, 0));
                if (at == row.terms.end() || at->first != pivot) continue;
                int change = mod(-value(row) * inverse[at->second]);
                int forbidden = mod(previous + change);
                int difference = mod(start + slope * forbidden);
                ++costs[difference];
            }
            for (int d = 1; d < prime; ++d) order.emplace_back(costs[d], d);
            std::sort(order.begin(), order.end());
        }
        for (auto [cost, difference] : order) {
            if (cpu() >= deadline) {
                capped = true;
                return false;
            }
            cover.push_back({difference, -1});
            int intercept = mod((difference - collision->constant) * inv);
            sample[pivot] = mod((difference - start) * inv);
            auto reduced = substitute(rows, *collision, pivot, intercept, inv);
            if (visit(reduced, false)) {
                sample[pivot] = mod((difference - value(suffix)) * inv);
                return true;
            }
            sample[pivot] = previous;
            if (capped) return false;
        }
        return false;
    }
};

int main(int argc, char **argv) {
    assert(argc == 2);
    int prime, width, count;
    std::cin >> prime >> width >> count;
    assert(prime > 1 && width >= 0 && count >= 0);
    std::vector<int> sample(width);
    for (auto &v : sample) std::cin >> v;
    std::vector<PairForm> rows;
    for (int id = 0; id < count; ++id) {
        int length;
        std::cin >> length;
        PairForm row{id, 0, {}};
        for (int i = 0; i < length; ++i) {
            int variable, slope;
            std::cin >> variable >> slope;
            assert(0 <= variable && variable < width && 0 < slope && slope < prime);
            assert(row.terms.empty() || row.terms.back().first < variable);
            row.terms.emplace_back(variable, slope);
        }
        rows.push_back(std::move(row));
    }
    assert(std::cin);
    Search search(prime, width, sample, cpu() + std::stod(argv[1]));
    const bool solved = search.visit(rows, true);
    if (solved) {
        for (const auto &row : rows) assert(search.value(row) != 0);
    }
    std::cout << (solved ? "FEASIBLE" : search.capped ? "UNKNOWN" : "EXHAUSTED")
              << ' ' << search.visits << ' ' << cpu() << '\n';
    if (solved) {
        for (int v : search.sample) std::cout << v << ' ';
        std::cout << '\n';
    } else if (!search.capped) {
        for (auto [pair, children] : search.cover) std::cout << pair << ' ' << children << '\n';
    }
}
