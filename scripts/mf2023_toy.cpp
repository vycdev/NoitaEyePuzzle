// Flat toy oracle: build literal coordinate decks for every complete move row.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

namespace {
using Row = std::vector<int>;
using Sheet = std::vector<std::vector<std::pair<int, int>>>;

bool accepts(int n, int readers, const Sheet& sheet, const Row& pull) {
    Row glyph_slots(n, -1), slot_glyphs(n, -1);
    std::vector<std::vector<std::pair<int, Row>>> frames;
    for (const auto& body : sheet) {
        Row slots(n);
        std::iota(slots.begin(), slots.end(), 0);
        auto& traced = frames.emplace_back();
        for (auto [g, space] : body) {
            if (space) {
                if ((glyph_slots[g] >= 0 && glyph_slots[g] != slots[0]) ||
                    (slot_glyphs[slots[0]] >= 0 && slot_glyphs[slots[0]] != g)) return false;
                glyph_slots[g] = slots[0];
                slot_glyphs[slots[0]] = g;
            }
            traced.emplace_back(g, slots);
            std::rotate(slots.begin(), slots.begin() + 1, slots.end());
            if (space) {
                const Row previous = slots;
                for (int p = 0; p < n; ++p) slots[p] = previous[pull[p]];
            }
        }
    }
    uint32_t required = 1;
    const int forbidden = int(std::find(pull.begin(), pull.end(), n - 1) - pull.begin());
    for (size_t b = 0; b < sheet.size(); ++b) {
        for (size_t t = 0; t < sheet[b].size(); ++t) {
            const auto& [g, positions] = frames[b][t];
            if (glyph_slots[g] < 0) continue;
            const int site = int(std::find(positions.begin(), positions.end(), glyph_slots[g]) -
                                 positions.begin());
            if ((site == 0) != sheet[b][t].second) return false;
            required |= uint32_t(1) << site;
        }
    }
    uint32_t mask = (uint32_t(1) << n) - 1;
    auto adjacent = [&](uint32_t bank) { return bank & (((bank << 1) & mask) | (bank >> (n-1))); };
    if ((required & (uint32_t(1) << forbidden)) || adjacent(required) ||
        __builtin_popcount(required) > readers) return false;
    // Deliberately enumerate subsets, independently of the production path-capacity test.
    uint32_t optional = mask & ~required & ~(uint32_t(1) << forbidden);
    for (uint32_t subset = optional;; subset = (subset - 1) & optional) {
        const uint32_t bank = subset | required;
        if (__builtin_popcount(bank) == readers && !adjacent(bank)) return true;
        if (!subset) return false;
    }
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
