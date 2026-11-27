// Opened W4 practice replay for a small neighborhood of menu choices.
#include <array>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <time.h>

namespace {
constexpr int cards = 83;
constexpr int letters = 27;
constexpr int messages = 9;

struct Move {
    int count = 0;
    std::array<int, 4> sources{};
    std::array<int, 4> destinations{};
};

Move sparse_move(const int* row) {
    Move move;
    for (int slot = 0; slot < cards; ++slot) {
        if (row[slot] != slot) {
            assert(move.count < 4);
            move.sources[move.count] = row[slot];
            move.destinations[move.count] = slot;
            ++move.count;
        }
    }
    return move;
}

double awake_seconds() {
    timespec clock{};
    clock_gettime(CLOCK_UPTIME_RAW, &clock);
    return clock.tv_sec + clock.tv_nsec * 1e-9;
}

struct Puzzle {
    const int* reset;
    const int* glyphs;
    const int* crib;
    const int* plant;
    const int* lengths;
    std::array<int, cards> reader{};
    int max_errors;

    int errors(const std::array<Move, letters>& moves) const {
        int errors = 0;
        int offset = 0;
        for (int m = 0; m < messages; ++m) {
            std::array<int, cards> deck;
            std::array<int, cards> position;
            for (int slot = 0; slot < cards; ++slot) {
                deck[slot] = reset[slot];
                position[reset[slot]] = slot;
            }
            int rotation = 0;
            for (int t = 0; t < lengths[m]; ++t, ++offset) {
                int slot = position[glyphs[offset]] - rotation;
                if (slot < 0) {
                    slot += cards;
                }
                int x = reader[slot];
                if (x < 0 || (crib[offset] >= 0 && x != crib[offset])) {
                    return -1;
                }
                if (x != plant[offset] && ++errors > max_errors) {
                    return -1;
                }
                if (++rotation == cards) {
                    rotation = 0;
                }
                const auto& move = moves[x];
                std::array<int, 4> carried;
                for (int i = 0; i < move.count; ++i) {
                    carried[i] = deck[(move.sources[i] + rotation) % cards];
                }
                for (int i = 0; i < move.count; ++i) {
                    int destination = (move.destinations[i] + rotation) % cards;
                    deck[destination] = carried[i];
                    position[carried[i]] = destination;
                }
            }
        }
        return errors;
    }
};

struct Search {
    const Puzzle& puzzle;
    const int* released;
    const int* counts;
    const int* options;
    int depth;
    double deadline;
    int* selected;
    std::uint64_t tried = 0;
    std::array<Move, letters> moves{};

    int scan(int level, int offset) {
        if (level == depth) {
            if ((tried & 4095) == 0 && awake_seconds() >= deadline) {
                return -2;
            }
            ++tried;
            return puzzle.errors(moves);
        }
        int letter = released[level];
        for (int index = 0; index < counts[level]; ++index) {
            moves[letter] = sparse_move(options + cards * (offset + index));
            int result = scan(level + 1, offset + counts[level]);
            if (result != -1) {
                selected[level] = index;
                return result;
            }
        }
        return -1;
    }
};
} // namespace

extern "C" int sj1902_neighborhood(
    const int* sites, const int* reset, const int* glyphs, const int* crib,
    const int* plant, const int* lengths, int max_errors, const int* base,
    const int* released, const int* counts, const int* options, int depth,
    double seconds, int* selected, std::uint64_t* tried
) {
    Puzzle puzzle{reset, glyphs, crib, plant, lengths, {}, max_errors};
    puzzle.reader.fill(-1);
    for (int x = 0; x < letters; ++x) {
        puzzle.reader[sites[x]] = x;
    }
    Search search{puzzle, released, counts, options, depth, awake_seconds() + seconds, selected};
    for (int x = 0; x < letters; ++x) {
        search.moves[x] = sparse_move(base + cards * x);
    }
    int result = search.scan(0, 0);
    *tried = search.tried;
    return result;
}
