// Grade an anchor-consistent schedule after sl2033-v1 rejects the reader bank.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <numeric>
#include <vector>

namespace {
constexpr int MaxCards = 83;
using Chart = std::array<uint8_t, MaxCards>;
using Weights = std::array<int, MaxCards>;

class BankGrade {
    const int cards, readers, cells;
    const int* text;
    const uint8_t* flags;
    Chart pull{}, forbidden{};
    std::vector<Chart> paths;

    bool anchors(int sep, Weights& slot, Weights& glyph) const {
        slot.fill(-1);
        glyph.fill(-1);
        for (int c = 0; c < cells; ++c) {
            if (!flags[c]) continue;
            const int g = text[c], o = paths[c][sep];
            if ((slot[g] != -1 && slot[g] != o) || (glyph[o] != -1 && glyph[o] != g))
                return false;
            slot[g] = o;
            glyph[o] = g;
        }
        const int blocked = forbidden[sep];
        for (int c = 0; c < cells; ++c) {
            if (flags[c] || slot[text[c]] == -1) continue;
            const int o = slot[text[c]];
            if (paths[c][sep] == o || paths[c][blocked] == o) return false;
        }
        return true;
    }

    // Maximum weight on the path left after removing the separator, its two
    // neighbours and the blocked site. Zero-weight slots need not be selected.
    int independent(const Weights& weight, int sep, int blocked) const {
        int prev = 0, prev2 = 0;
        for (int d = 2; d <= cards - 2; ++d) {
            const int s = (sep + d) % cards;
            const int next = s == blocked ? prev : std::max(prev, prev2 + weight[s]);
            prev2 = prev;
            prev = next;
        }
        return prev;
    }

    // Keep one bank for all pinned glyphs. Unpinned glyphs may each choose a
    // separate bank and reuse other unpinned origins. Dropping these coupling
    // constraints and the cardinality cap can only increase matched reads.
    int relaxed_matches(int sep, const Weights& slot, const Weights& glyph) const {
        const int blocked = forbidden[sep];
        Weights pinned{};
        std::array<std::vector<int>, MaxCards> occurrences;
        for (int c = 0; c < cells; ++c)
            if (!flags[c]) occurrences[text[c]].push_back(c);
        std::vector<Chart> inverse(paths.size());
        for (int c = 0; c < cells; ++c)
            for (int s = 0; s < cards; ++s)
                inverse[c][paths[c][s]] = s;
        int matched = 0;
        for (int g = 0; g < cards; ++g) {
            if (occurrences[g].empty()) continue;
            if (slot[g] >= 0) {
                for (int c : occurrences[g]) ++pinned[inverse[c][slot[g]]];
                continue;
            }
            int best = 0;
            for (int o = 0; o < cards; ++o) {
                if (glyph[o] >= 0) continue;
                Weights counts{};
                for (int c : occurrences[g]) ++counts[inverse[c][o]];
                best = std::max(best, independent(counts, sep, blocked));
                if (best == int(occurrences[g].size())) break;
            }
            matched += best;
        }
        return matched + independent(pinned, sep, blocked);
    }

    // For tiny decks, compute the actual read-edit distance. For each legal
    // bank, maximize matching reads with a subset DP over bijective origins.
    int exact_matches(int sep, const Weights& slot) const {
        const int blocked = forbidden[sep];
        const int all = (1 << cards) - 1;
        int best = -1;
        for (unsigned bank = 0; bank <= unsigned(all); ++bank) {
            if (!(bank & (1u << sep)) || (bank & (1u << blocked)) ||
                std::popcount(bank) != readers ||
                (bank & ((bank << 1) | (bank >> (cards - 1))))) continue;
            const unsigned letters = bank ^ (1u << sep);
            std::array<Weights, 7> votes{};
            for (int c = 0; c < cells; ++c) {
                if (flags[c]) continue;
                for (unsigned live = letters; live; live &= live - 1)
                    ++votes[text[c]][paths[c][std::countr_zero(live)]];
            }
            std::array<int, 1 << 7> dp;
            dp.fill(-1);
            dp[0] = 0;
            for (int used = 0; used < all; ++used) {
                if (dp[used] < 0) continue;
                const int g = std::popcount(unsigned(used));
                for (int o = 0; o < cards; ++o) {
                    const int bit = 1 << o;
                    if ((used & bit) || (slot[g] >= 0 && slot[g] != o)) continue;
                    dp[used | bit] = std::max(dp[used | bit], dp[used] + votes[g][o]);
                }
            }
            best = std::max(best, dp[all]);
        }
        return best;
    }

public:
    BankGrade(int n, int k, int bodies, const int* ends, const int* glyphs,
              const int* move, const uint8_t* space)
        : cards(n), readers(k), cells(ends[bodies]), text(glyphs), flags(space), paths(cells) {
        for (int p = 0; p < cards; ++p) {
            pull[p] = (move[p] + 1) % cards;
            forbidden[pull[p]] = p;
        }
        for (int b = 0; b < bodies; ++b) {
            std::iota(paths[ends[b]].begin(), paths[ends[b]].begin() + cards, 0);
            for (int c = ends[b]; c + 1 < ends[b + 1]; ++c)
                for (int p = 0; p < cards; ++p)
                    paths[c + 1][p] = paths[c][flags[c] ? pull[p] : (p + 1) % cards];
        }
    }

    int grade(bool exact_tiny) const {
        const int ordinary = cells - std::accumulate(flags, flags + cells, 0);
        int best = ordinary + 1;  // Cap for a structurally impossible bank.
        bool anchor_consistent = false;
        Weights slots, glyphs, ones;
        ones.fill(1);
        for (int sep = 0; sep < cards; ++sep) {
            if (!anchors(sep, slots, glyphs)) continue;
            anchor_consistent = true;
            const int blocked = forbidden[sep];
            if (sep == blocked || 1 + independent(ones, sep, blocked) < readers) continue;
            const int matched = exact_tiny && cards <= 7 ? exact_matches(sep, slots)
                                                        : relaxed_matches(sep, slots, glyphs);
            best = std::min(best, ordinary - matched);
        }
        return anchor_consistent ? best : -1;
    }
};
}  // namespace

extern "C" int db_bank_grade(int cards, int readers, int bodies, const int* ends,
                             const int* text, const int* move, const uint8_t* flags,
                             int exact_tiny) {
    try {
        return BankGrade(cards, readers, bodies, ends, text, move, flags).grade(exact_tiny);
    } catch (...) {
        return -1;
    }
}
