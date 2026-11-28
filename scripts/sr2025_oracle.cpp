// Exhaust tiny Separator decks, move rows and banks, then read full toy sheets.
// Each legal key supplies the only space completion it can produce for those glyphs.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <pthread/qos.h>
#include <set>
#include <string>
#include <vector>

namespace {
using Row = std::vector<int>;
using Sheet = std::vector<Row>;

void enumerate(int n, int readers, int low, int high, const Sheet& sheet) {
    Row move(n), deck(n);
    std::iota(move.begin(), move.end(), 0);
    std::set<std::string> completions;
    uint64_t keys = 0, matching_keys = 0;
    do {
        int support = 0;
        for (int p = 0; p < n; ++p) support += move[p] != p;
        if (support < low || support > high) continue;
        const int successor = int(std::find(move.begin(), move.end(), n - 1) - move.begin());
        for (unsigned bank = 1; bank < (1U << n); bank += 2) {
            if (__builtin_popcount(bank) != readers || (bank & (1U << successor))) continue;
            bool separated = true;
            for (int p = 0; p < n; ++p)
                if ((bank & (1U << p)) && (bank & (1U << ((p + 1) % n)))) separated = false;
            if (!separated) continue;
            std::iota(deck.begin(), deck.end(), 0);
            do {
                ++keys;
                std::string flags;
                bool legal = true;
                for (const auto& body : sheet) {
                    Row state = deck;
                    int previous = -1;
                    for (int glyph : body) {
                        const int site = int(std::find(state.begin(), state.end(), glyph) - state.begin());
                        if (glyph == previous || !(bank & (1U << site))) {
                            legal = false;
                            break;
                        }
                        previous = glyph;
                        flags += site == 0 ? '1' : '0';
                        std::rotate(state.begin(), state.begin() + 1, state.end());
                        if (site == 0) {
                            const Row advanced = state;
                            for (int p = 0; p < n; ++p) state[p] = advanced[move[p]];
                        }
                    }
                    if (!legal) break;
                }
                if (legal) {
                    ++matching_keys;
                    completions.insert(flags);
                }
            } while (std::next_permutation(deck.begin(), deck.end()));
        }
    } while (std::next_permutation(move.begin(), move.end()));
    std::cout << "oracle " << keys << ' ' << matching_keys << ' ' << completions.size() << '\n';
    for (const auto& flags : completions) std::cout << flags << '\n';
}
}  // namespace

int main() {
    pthread_set_qos_class_self_np(QOS_CLASS_BACKGROUND, 0);
    int n, readers, low, high, bodies;
    while (std::cin >> n >> readers >> low >> high >> bodies) {
        if (n < 4 || n > 6 || readers < 2 || low < 2 || high > n || low > high || bodies < 1)
            return 1;
        Sheet sheet(bodies);
        for (auto& body : sheet) {
            int length;
            if (!(std::cin >> length) || length < 1 || length > 16) return 1;
            body.resize(length);
            for (int& glyph : body)
                if (!(std::cin >> glyph) || glyph < 0 || glyph >= n) return 1;
        }
        enumerate(n, readers, low, high, sheet);
    }
    return std::cin.eof() ? 0 : 1;
}
