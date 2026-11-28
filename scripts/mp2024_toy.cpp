// Exhaustive toy oracle for the whole supplied Separator prefix.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

namespace {
using Row = std::vector<int>;
using Sheet = std::vector<std::vector<std::pair<int, int>>>;

// Independent oracle: enumerate moves, replay literal arrays of reset slots, then
// try injective assignments of observed glyphs and literal separated banks.
bool accepts(int n, int readers, const Sheet& sheet, const Row& pull) {
    const unsigned all = (1u << n) - 1;
    const int forbidden = int(std::find(pull.begin(), pull.end(), n - 1) - pull.begin());
    Row pinned(n, -1), owner(n, -1);
    std::vector<std::vector<std::pair<Row, int>>> seen(n);
    std::vector<int> active;
    for (const auto& body : sheet) {
        Row slots(n);
        std::iota(slots.begin(), slots.end(), 0);
        int previous = -1;
        for (auto [g, space] : body) {
            if (previous == g) return false;
            previous = g;
            if (space) {
                if ((pinned[g] >= 0 && pinned[g] != slots[0]) ||
                    (owner[slots[0]] >= 0 && owner[slots[0]] != g)) return false;
                pinned[g] = slots[0];
                owner[slots[0]] = g;
            }
            if (seen[g].empty()) active.push_back(g);
            seen[g].emplace_back(slots, space);
            std::rotate(slots.begin(), slots.begin() + 1, slots.end());
            if (space) {
                const Row old = slots;
                for (int p = 0; p < n; ++p) slots[p] = old[pull[p]];
            }
        }
    }
    auto impossible = [&](unsigned bank) {
        const unsigned adjacent = ((bank << 1) & all) | (bank >> (n - 1));
        return (bank & adjacent) || (bank & (1u << forbidden)) ||
               __builtin_popcount(bank) > readers;
    };
    std::vector<std::vector<std::pair<int, unsigned>>> options;
    for (int g : active) {
        std::vector<std::pair<int, unsigned>> candidates;
        for (int p = 0; p < n; ++p) {
            if ((pinned[g] >= 0 && pinned[g] != p) || (owner[p] >= 0 && owner[p] != g)) continue;
            unsigned bank = 1;
            for (const auto& [chart, space] : seen[g]) {
                const int site = int(std::find(chart.begin(), chart.end(), p) - chart.begin());
                if (space != (site == 0)) { bank = all; break; }
                bank |= 1u << site;
            }
            if (!impossible(bank)) candidates.emplace_back(p, bank);
        }
        if (candidates.empty()) return false;
        options.push_back(std::move(candidates));
    }
    std::stable_sort(options.begin(), options.end(),
                     [](const auto& a, const auto& b) { return a.size() < b.size(); });
    auto assign = [&](auto&& self, size_t g, unsigned slots, unsigned required) -> bool {
        if (g < options.size()) {
            for (auto [site, reads] : options[g]) {
                const unsigned slot = 1u << site;
                if (!(slots & slot) && !impossible(required | reads) &&
                    self(self, g + 1, slots | slot, required | reads)) return true;
            }
            return false;
        }
        const unsigned optional = all & ~required & ~(1u << forbidden);
        for (unsigned extra = optional;; extra = (extra - 1) & optional) {
            const unsigned bank = required | extra;
            if (__builtin_popcount(bank) == readers && !impossible(bank)) return true;
            if (!extra) return false;
        }
    };
    return assign(assign, 0, 0, 1);
}

struct Oracle {
    int n, readers;
    const Sheet& sheet;
    uint64_t tested = 0;

    void enumerate(Row& support, int remaining, int start) {
        if (remaining) {
            for (int p = start; p <= n - remaining; ++p) {
                support.push_back(p);
                enumerate(support, remaining - 1, p + 1);
                support.pop_back();
            }
            return;
        }
        Row permutation = support;
        Row row(n);
        do {
            bool correct = true;
            for (size_t i = 0; i < support.size(); ++i) {
                if (support[i] == permutation[i]) {
                    correct = false;
                    break;
                }
            }
            if (!correct) continue;
            ++tested;
            std::iota(row.begin(), row.end(), 0);
            for (size_t i = 0; i < support.size(); ++i) row[support[i]] = permutation[i];
            if (accepts(n, readers, sheet, row)) {
                std::cout << "move " << support.size();
                for (int p : row) std::cout << ' ' << p;
                std::cout << '\n';
            }
        } while (std::next_permutation(permutation.begin(), permutation.end()));
    }
};
}  // namespace

int main() {
    int n, readers, low, high, bodies;
    std::cin >> n >> readers >> low >> high >> bodies;
    if (!std::cin || n < 11 || n > 17 || bodies < 1) return 1;
    Sheet sheet(bodies);
    for (auto& body : sheet) {
        int length;
        std::cin >> length;
        if (!std::cin || length < 0) return 1;
        for (int i = 0; i < length; ++i) {
            int g, flag;
            std::cin >> g >> flag;
            if (!std::cin) return 1;
            body.emplace_back(g, flag);
        }
    }
    Oracle oracle{n, readers, sheet};
    Row support;
    for (int w = low; w <= high; ++w) oracle.enumerate(support, w, 0);
    std::cout << "tested " << oracle.tested << '\n';
}
