// Exact-zero replay score for full schedules in the Separator card puzzle.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <memory>
#include <stdexcept>
#include <time.h>
#include <utility>
#include <vector>

namespace {
constexpr int MaxCards = 83;
using Chart = std::array<uint8_t, MaxCards>;
using Mask = __uint128_t;

Mask bit(int p) { return Mask{1} << p; }
int count(Mask mask) {
    return __builtin_popcountll(uint64_t(mask)) + __builtin_popcountll(uint64_t(mask >> 64));
}
int first(Mask mask) {
    const auto low = uint64_t(mask);
    return low ? __builtin_ctzll(low) : 64 + __builtin_ctzll(uint64_t(mask >> 64));
}
double awake() {
    timespec ts{};
    clock_gettime(CLOCK_UPTIME_RAW, &ts);
    return ts.tv_sec + 1e-9 * ts.tv_nsec;
}

struct Option {
    int origin;
    Mask reads;
};

class Score {
    const int cards, readers, groups;
    const double deadline;
    const Mask all;
    const std::vector<int> offsets;
    const std::vector<int> glyphs;
    std::vector<std::vector<int>> members;
    std::vector<std::vector<int>> occurrences;
    std::vector<uint8_t> flags;
    std::vector<Chart> paths;
    Chart identity{}, pull{};
    std::array<int, MaxCards> forbidden{};
    std::array<int, MaxCards> assignment{};
    std::array<std::vector<Option>, MaxCards> domains;
    std::vector<int> spaces, letters;
    std::vector<int> dirty;
    int separator = -1;
    Mask bank = 0;
    uint64_t exact_probes = 0, nodes = 0;

    Mask ring_left(Mask mask) const {
        return ((mask << 1) & all) | (mask >> (cards - 1));
    }
    Mask ring_right(Mask mask) const {
        return (mask >> 1) | ((mask & 1) << (cards - 1));
    }

    bool extend_bank(Mask need, int blocked, Mask* witness = nullptr) const {
        int size = count(need);
        if (size > readers || (need & bit(blocked)) || (need & ring_left(need))) return false;
        Mask occupied = need;
        Mask free = all & ~(need | bit(blocked) | ring_left(need) | ring_right(need));
        // The forbidden site opens the cycle. Greedy from the start of that path
        // gives the maximum number of fills, and each prefix is also independent.
        const Mask above = free & ~((bit(blocked + 1)) - 1);
        Mask run = above;
        for (int part = 0; part < 2 && size < readers; ++part) {
            while (run && size < readers) {
                int p = first(run);
                occupied |= bit(p);
                ++size;
                run &= ~(bit(p) | bit(p + 1));
            }
            run = free ^ above;
            if (occupied & bit(cards - 1)) run &= ~Mask{1};
        }
        if (size < readers) return false;
        if (witness) *witness = occupied;
        return true;
    }

    void advance(const Chart& current, Chart& next, int space) const {
        if (space) {
            for (int p = 0; p < cards; ++p) next[p] = current[pull[p]];
        } else {
            std::memcpy(next.data(), current.data() + 1, cards - 1);
            next[cards - 1] = current[0];
        }
    }

    bool complete(Mask todo, Mask used, Mask occupied, int blocked) {
        if ((++nodes & 1023) == 1 && awake() >= deadline)
            throw std::runtime_error("exact-fit deadline");
        if (!todo) {
            if (!extend_bank(occupied, blocked, &bank)) return false;
            Mask free = all & ~used;
            for (int g = 0; g < cards; ++g) {
                if (assignment[g] >= 0) continue;
                const int o = first(free);
                assignment[g] = o;
                free ^= bit(o);
            }
            return true;
        }

        int chosen = -1, best_size = cards + 1;
        std::array<Option, MaxCards> best{};
        const Mask excluded = (ring_left(occupied) | ring_right(occupied)) & ~occupied;
        for (Mask scan = todo; scan; scan &= scan - 1) {
            const int g = first(scan);
            std::array<Option, MaxCards> live{};
            int size = 0;
            for (const auto& opt : domains[g]) {
                if ((used & bit(opt.origin)) || (excluded & opt.reads)) continue;
                const Mask combined = occupied | opt.reads;
                if (combined != occupied && !extend_bank(combined, blocked)) continue;
                live[size++] = {opt.origin, combined};
                if (size >= best_size) break;
            }
            if (!size) return false;
            if (size >= best_size) continue;
            chosen = g;
            best_size = size;
            std::copy_n(live.begin(), size, best.begin());
        }
        for (int j = 0; j < best_size; ++j) {
            const auto& opt = best[j];
            assignment[chosen] = opt.origin;
            if (complete(todo ^ bit(chosen), used | bit(opt.origin), opt.reads, blocked)) return true;
        }
        assignment[chosen] = -1;
        return false;
    }

    bool exact(int sep) {
        ++exact_probes;
        const int blocked = forbidden[sep];
        assignment.fill(-1);
        Mask used = 0, occupied = bit(sep), todo = 0;
        if (!extend_bank(occupied, blocked)) return false;
        for (int cell : spaces) {
            int g = glyphs[cell], o = paths[cell][sep];
            assignment[g] = o;
            used |= bit(o);
        }

        std::vector<Chart> inverse(paths.size());
        for (size_t c = 0; c < paths.size(); ++c)
            for (int p = 0; p < cards; ++p) inverse[c][paths[c][p]] = p;

        auto sites = [&](int g, int origin) {
            Mask required = 0;
            for (int c : occurrences[g]) {
                const int p = inverse[c][origin];
                if ((p == sep) != bool(flags[c]) || p == blocked) return Mask{0};
                required |= bit(p);
            }
            return required;
        };
        for (int g = 0; g < cards; ++g) {
            if (assignment[g] >= 0) {
                const Mask required = sites(g, assignment[g]);
                if (!required) return false;
                occupied |= required;
            }
        }
        if (!extend_bank(occupied, blocked)) return false;
        for (int g = 0; g < cards; ++g) {
            if (assignment[g] >= 0 || occurrences[g].empty()) continue;
            domains[g].clear();
            todo |= bit(g);
            for (Mask free = all & ~used; free; free &= free - 1) {
                int o = first(free);
                const Mask required = sites(g, o);
                if (required && extend_bank(occupied | required, blocked))
                    domains[g].push_back({o, required});
            }
            if (domains[g].empty()) return false;
        }
        return complete(todo, used, occupied, blocked);
    }

public:
    Score(int n, int k, int bodies, int group_count, const int* ends, const int* text,
          const int* ids, const int* move, double limit)
        : cards(n), readers(k), groups(group_count), deadline(limit), all(bit(n) - 1),
          offsets(ends, ends + bodies + 1), glyphs(text, text + ends[bodies]),
          members(groups), occurrences(n), flags(glyphs.size()), paths(glyphs.size()), dirty(bodies) {
        for (int p = 0; p < cards; ++p) {
            identity[p] = p;
            pull[p] = (move[p] + 1) % cards;
            forbidden[pull[p]] = p;
        }
        for (int c = 0; c < int(glyphs.size()); ++c) {
            members[ids[c]].push_back(c);
            occurrences[glyphs[c]].push_back(c);
        }
        spaces.reserve(glyphs.size());
        letters.reserve(glyphs.size());
    }

    void initialize(const uint8_t* bits) {
        for (int i = 0; i < groups; ++i)
            for (int c : members[i]) flags[c] = bits[i];
        for (size_t b = 0; b < dirty.size(); ++b) {
            paths[offsets[b]] = identity;
            dirty[b] = offsets[b];
        }
    }

    void flip(const int* decisions, int edits) {
        for (size_t b = 0; b < dirty.size(); ++b) dirty[b] = offsets[b + 1];
        for (int j = 0; j < edits; ++j) {
            for (int c : members[decisions[j]]) {
                flags[c] ^= 1;
                const auto b = std::upper_bound(offsets.begin(), offsets.end(), c) - offsets.begin() - 1;
                dirty[b] = std::min(dirty[b], c);
            }
        }
    }

    int evaluate() {
        if (awake() >= deadline) throw std::runtime_error("score deadline");
        for (size_t b = 0; b < dirty.size(); ++b)
            for (int c = dirty[b]; c + 1 < offsets[b + 1]; ++c)
                advance(paths[c], paths[c + 1], flags[c]);

        spaces.clear();
        letters.clear();
        for (int c = 0; c < int(flags.size()); ++c)
            (flags[c] ? spaces : letters).push_back(c);
        const int k = int(spaces.size());
        int best = 4 * k + 2;
        separator = -1;
        for (int sep = 0; sep < cards; ++sep) {
            std::array<uint16_t, MaxCards * MaxCards> votes{};
            std::array<uint16_t, MaxCards> column{}, row{};
            std::array<uint16_t, MaxCards * MaxCards> touched;
            int pairs = 0, slot_loss = k;
            for (int c : spaces) {
                const int o = paths[c][sep], ix = glyphs[c] * MaxCards + o;
                if (votes[ix]++ == 0) touched[pairs++] = ix;
                if (votes[ix] > column[o]) {
                    ++column[o];
                    --slot_loss;
                }
            }
            if (2 * slot_loss >= best) continue;
            const int blocked = forbidden[sep];
            for (int c : letters) {
                const int base = glyphs[c] * MaxCards;
                auto& at_space = votes[base + paths[c][sep]];
                if (at_space) --at_space;
                if (blocked != sep) {
                    auto& at_blocked = votes[base + paths[c][blocked]];
                    if (at_blocked) --at_blocked;
                }
            }
            int glyph_loss = k;
            for (int j = 0; j < pairs; ++j) {
                const int ix = touched[j], g = ix / MaxCards;
                if (votes[ix] > row[g]) {
                    glyph_loss -= votes[ix] - row[g];
                    row[g] = votes[ix];
                }
            }
            const int candidate = 2 * (slot_loss + glyph_loss);
            if (candidate > 0) {
                best = std::min(best, candidate);
            } else if (exact(sep)) {
                separator = sep;
                return 0;
            } else {
                best = 1;
            }
        }
        return best;
    }

    bool witness(int* deck, int* sites, int* sep) const {
        if (separator < 0) return false;
        *sep = separator;
        for (int g = 0; g < cards; ++g) deck[assignment[g]] = g;
        int j = 0;
        for (Mask active = bank; active; active &= active - 1) sites[j++] = first(active);
        return true;
    }

    void stats(uint64_t* out) const {
        out[0] = exact_probes;
        out[1] = nodes;
    }
};
}  // namespace

extern "C" {
void* sl_create(int n, int k, int bodies, int groups, const int* offsets, const int* text,
                const int* ids, const int* move, double deadline) {
    try {
        return new Score(n, k, bodies, groups, offsets, text, ids, move, deadline);
    } catch (...) {
        return nullptr;
    }
}

void sl_destroy(void* handle) { delete static_cast<Score*>(handle); }

int sl_score(void* handle, const uint8_t* bits, const int* edits, int n) {
    auto& score = *static_cast<Score*>(handle);
    try {
        if (bits) score.initialize(bits);
        else score.flip(edits, n);
        return score.evaluate();
    } catch (const std::exception&) {
        return -1;
    }
}

int sl_witness(void* handle, int* deck, int* sites, int* sep) {
    return static_cast<Score*>(handle)->witness(deck, sites, sep);
}

void sl_stats(void* handle, uint64_t* stats) { static_cast<Score*>(handle)->stats(stats); }
}
