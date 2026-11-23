// Track the exact free-row arcs that determine a practice-puzzle reading.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#if defined(__aarch64__)
#include <arm_neon.h>
#endif

namespace {
using Card = std::uint8_t;
using Deck = std::array<Card, 32>;
constexpr int max_letters = 1027;

Deck translate(const Deck& table, const Deck& entries) {
    Deck next{};
#if defined(__aarch64__)
    const uint8x16x2_t bank{{vld1q_u8(table.data()), vld1q_u8(table.data() + 16)}};
    vst1q_u8(next.data(), vqtbl2q_u8(bank, vld1q_u8(entries.data())));
    vst1q_u8(next.data() + 16, vqtbl2q_u8(bank, vld1q_u8(entries.data() + 16)));
#else
    for (int i = 0; i < 32; ++i) next[i] = table[entries[i]];
#endif
    return next;
}

struct Event {
    Deck positions;
    int bit_offset;
};
}

extern "C" int pr1688_trace(
        int n, int a, int bodies, const int* offsets, const int* order,
        const Card* reset, const Card* readers, const Card* stock,
        const Card* free_rows, const Card* choices, const Card* cipher,
        const Card* fixed, Card* text, std::uint64_t* evidence) {
    if (n < 1 || n > 29 || a > 29 || offsets[bodies] > max_letters) return -1;
    std::array<Deck, 29> moves{};
    for (int letter = 0; letter < a; ++letter)
        std::copy_n(stock + letter*n, n, moves[letter].begin());
    std::array<int, 29> free{};
    free.fill(-1);
    for (int i = 0; i < 2; ++i) {
        std::copy_n(choices + i*n, n, moves[free_rows[i]].begin());
        free[free_rows[i]] = i;
    }
    std::array<Event, max_letters> events;
    std::uint64_t all = 0;
    for (int j = 0; j < bodies; ++j) {
        const int body = order[j];
        Deck state{};
        std::copy_n(reset, n, state.begin());
        int used = 0;
        std::uint64_t observed = 0;
        for (int i = offsets[body]; i < offsets[body + 1]; ++i) {
            const auto glyph = cipher[i], letter = readers[state[glyph]], goal = fixed[i];
            const bool fail = letter == 255 || (goal != 255 && goal != letter);
            if (goal == 255 || fail)
                for (int e = 0; e < used; ++e)
                    observed |= std::uint64_t{1} << (events[e].bit_offset + events[e].positions[glyph]);
            if (fail) {
                *evidence = observed;
                return 0;
            }
            text[i] = letter;
            if (free[letter] >= 0) events[used++] = Event{state, free[letter] * n};
            state = translate(moves[letter], state);
        }
        all |= observed;
    }
    *evidence = all;
    return 1;
}

extern "C" int pr1688_replay(
        int n, int a, int bodies, const int* offsets, const Card* deck_reset,
        const Card* sites, const Card* stock, const Card* free_rows, const Card* choices,
        const Card* cipher, const Card* supplied, const Card* text) {
    std::array<Deck, 29> pulls{};
    for (int row = 0; row < a; ++row) {
        const auto* move = stock + row*n;
        if (row == free_rows[0]) move = choices;
        if (row == free_rows[1]) move = choices + n;
        std::uint32_t unique = 0;
        int width = 0;
        for (int old = 0; old < n; ++old) {
            if (move[old] >= n) return 0;
            unique |= std::uint32_t{1} << move[old];
            pulls[row][move[old]] = old;
            width += move[old] != (old + n - 1) % n;
        }
        if (width > 4 || unique != (std::uint32_t{1} << n) - 1) return 0;
    }
    for (int body = 0; body < bodies; ++body) {
        Deck deck{};
        std::copy_n(deck_reset, n, deck.begin());
        for (int i = offsets[body]; i < offsets[body + 1]; ++i) {
            const auto letter = text[i];
            if (letter >= a || (supplied[i] != 255 && supplied[i] != letter)
                    || deck[sites[letter]] != cipher[i]) return 0;
            deck = translate(deck, pulls[letter]);
        }
    }
    return 1;
}

#include <ctime>
#include <fstream>
#include <numeric>
#include <string>
#include <unordered_set>
#include <vector>

namespace {
double awake() {
    timespec now{};
    clock_gettime(CLOCK_UPTIME_RAW, &now);
    return now.tv_sec + now.tv_nsec * 1e-9;
}

std::vector<Deck> menu(int n) {
    Deck neutral{};
    for (int i = 0; i < n; ++i) neutral[(i+1) % n] = i;
    std::vector<Deck> rows{neutral};
    for (int width = 2; width <= std::min(n, 4); ++width) {
        const std::uint32_t end = std::uint32_t{1} << n;
        for (std::uint32_t mask = (std::uint32_t{1} << width) - 1; mask < end;) {
            std::array<int, 4> sites{};
            auto left = mask;
            for (int j = 0; j < width; ++j) {
                sites[j] = __builtin_ctz(left);
                left &= left - 1;
            }
            auto sources = sites;
            while (std::next_permutation(sources.begin(), sources.begin()+width)) {
                bool allowed = true;
                for (int j = 0; j < width; ++j) allowed &= sources[j] != sites[j];
                if (!allowed) continue;
                Deck row = neutral;
                for (int j = 0; j < width; ++j) row[(sources[j]+1) % n] = sites[j];
                rows.push_back(row);
            }
            const auto lowest = mask & -mask;
            const auto raised = mask + lowest;
            mask = raised | (((raised ^ mask) >> 2) / lowest);
        }
    }
    return rows;
}
struct Checkpoint {
    Deck positions;
    int body, after;
};
}

extern "C" int pr1688_unseen_sweep(
        int n, int a, int bodies, const int* offsets, const int* order,
        const Card* reset, const Card* deck_reset, const Card* readers, const Card* sites,
        const Card* stock, const Card* pair, const Card* candidates, int active_count,
        const Card* cipher, const Card* supplied, const Card* fixed, const char* filename,
        int cap, double deadline, std::uint64_t* metrics) {
    try {
        if (n < 1 || n > 29 || a > 29 || offsets[bodies] > max_letters) return -1;
        const int size = offsets[bodies];
        const auto rows = menu(n);
        std::array<Deck, 29> moves{};
        for (int row = 0; row < a; ++row) std::copy_n(stock + row*n, n, moves[row].begin());
        Deck initial{};
        std::copy_n(reset, n, initial.begin());
        std::ofstream output(filename, std::ios::binary);
        if (!output) return -1;
        std::string text(size, '\0');
        std::unordered_set<std::string> seen;
        std::vector<Checkpoint> open;
        std::array<Card, 58> chosen{};
        std::uint64_t tested = 0, active_used = 0;
        auto conclude = [&](int status) {
            metrics[0] = rows.size();
            metrics[1] = active_used;
            metrics[2] = tested;
            metrics[3] = seen.size();
            return status;
        };
        auto candidate = [&](const Deck& unseen) {
            std::copy_n(unseen.begin(), n, chosen.begin()+n);
            for (const auto& point : open) {
                auto state = translate(unseen, point.positions);
                for (int i = point.after; i < offsets[point.body+1]; ++i) {
                    const auto x = readers[state[cipher[i]]];
                    if (x == 255 || (fixed[i] != 255 && fixed[i] != x)) return 0;
                    text[i] = x;
                    state = translate(x == pair[1] ? unseen : moves[x], state);
                }
            }
            if (!seen.insert(text).second) return 0;
            if (seen.size() > static_cast<std::size_t>(cap)) return 1;
            if (!pr1688_replay(n, a, bodies, offsets, deck_reset, sites, stock, pair, chosen.data(),
                               cipher, supplied, reinterpret_cast<const Card*>(text.data())))
                return -1;
            output.write(reinterpret_cast<const char*>(chosen.data()), 2*n);
            output.write(text.data(), size);
            return output ? 0 : -1;
        };
        const bool factored = active_count < 0;
        const int active_limit = factored ? static_cast<int>(rows.size()) : active_count;
        for (int k = 0; k < active_limit; ++k) {
            if ((k & 255) == 0 && awake() >= deadline) return conclude(2);
            const Card* active = factored ? rows[k].data() : candidates+k*n;
            if (factored) {
                bool fits = true;
                for (int old = 0; old < n; ++old)
                    if (candidates[old] != 255 && candidates[old] != active[old]) { fits = false; break; }
                if (!fits) continue;
            }
            ++active_used;
            std::copy_n(active, n, chosen.begin());
            std::copy_n(chosen.begin(), n, moves[pair[0]].begin());
            open.clear();
            bool possible = true;
            for (int j = 0; j < bodies && possible; ++j) {
                const int body = order[j];
                auto state = initial;
                for (int i = offsets[body]; i < offsets[body+1]; ++i) {
                    const auto x = readers[state[cipher[i]]];
                    if (x == 255 || (fixed[i] != 255 && fixed[i] != x)) {
                        possible = false;
                        break;
                    }
                    text[i] = x;
                    if (x == pair[1]) {
                        open.push_back({state, body, i+1});
                        break;
                    }
                    state = translate(moves[x], state);
                }
            }
            if (!possible) continue;
            if (open.empty()) {
                const int result = candidate(moves[pair[1]]);
                if (result) return conclude(result);
                continue;
            }
            for (const auto& row : rows) {
                if ((++tested & 2047) == 0 && awake() >= deadline) return conclude(2);
                const int result = candidate(row);
                if (result) return conclude(result);
            }
        }
        return conclude(awake() < deadline ? 0 : 2);
    } catch (...) {
        return -1;
    }
}
