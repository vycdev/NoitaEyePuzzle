#include <array>
#include <cstdint>

namespace {
constexpr int Cards = 83;
constexpr int Readers = 27;
constexpr int Space = Readers - 1;
constexpr int Cells = 270;

int mod(int value) {
    int residue = value % Cards;
    return residue < 0 ? residue + Cards : residue;
}

class ReaderOffsets {
public:
    ReaderOffsets() {
        for (int reader = 0; reader < Readers; ++reader) {
            parent[reader] = reader;
        }
    }

    int root(int reader) {
        if (parent[reader] != reader) {
            const int previous = parent[reader];
            parent[reader] = root(previous);
            offset[reader] = mod(offset[reader] + offset[previous]);
        }
        return parent[reader];
    }

    bool link(int from, int to, int difference) {
        const int a = root(from);
        const int b = root(to);
        if (a == b) {
            return mod(offset[to] - offset[from]) == mod(difference);
        }
        parent[b] = a;
        offset[b] = mod(difference + offset[from] - offset[to]);
        return true;
    }

    int at(int reader) const { return offset[reader]; }

private:
    std::array<int, Readers> parent;
    std::array<int, Readers> offset{};
};

struct Observation {
    int reader;
    int clock;
    int glyph;
    int next = -1;
};


}

// Implements the size-independent part of trie_crib / crib_geometry /
// crib_sites. A zero result leaves the original archived range solver in charge.
extern "C" int ctr2129_closure(
    const uint8_t* lines, const int16_t* cell_for_position,
    int count, const int16_t* parents, const uint8_t* glyphs
) {
    std::array<int16_t, Cells> reader_at;
    reader_at.fill(-1);
    for (int i = 0; i < Cells; ++i) {
        const int cell = cell_for_position[i];
        int16_t& reader = reader_at[cell];
        if (reader >= 0 && reader != lines[i]) {
            return 1;
        }
        reader = lines[i];
    }

    std::array<Observation, Cells> observations;
    std::array<int16_t, Cells + 1> board_after;
    std::array<int16_t, Cells + 1> clock_after;
    // Construct only the observed boards, in the archived first-use order.
    std::array<int16_t, Cells + 1> board_index;
    board_index.fill(-1);
    std::array<int16_t, Cells + 1> board_first;
    std::array<int16_t, Cells + 1> board_last;
    std::array<std::array<int16_t, Cards>, Cells + 1> glyph_first;
    board_after[0] = 0;
    clock_after[0] = 0;
    int num_boards = 0;
    ReaderOffsets offsets;
    for (int i = 0; i < count; ++i) {
        const int parent = parents[i] + 1;
        const int anchor = board_after[parent];
        const int clock = clock_after[parent];
        const int reader = reader_at[i];
        const int glyph = glyphs[i];
        int board = board_index[anchor];
        Observation& observation = observations[i];
        observation = Observation{reader, clock, glyph};
        if (board == -1) {
            board = num_boards++;
            board_index[anchor] = board;
            board_first[board] = i;
            glyph_first[board].fill(-1);
        } else {
            observations[board_last[board]].next = i;
        }
        board_last[board] = i;
        int16_t& first = glyph_first[board][glyph];
        if (first == -1) {
            first = i;
        } else {
            const Observation& prior = observations[first];
            if (!offsets.link(prior.reader, reader, prior.clock - clock)) {
                return 2;
            }
        }
        board_after[i + 1] = reader == Space ? i + 1 : anchor;
        clock_after[i + 1] = reader == Space ? 0 : clock + 1;
    }

    std::array<int16_t, Readers> sites;
    sites.fill(-1);
    std::array<bool, Cards> occupied{};
    const int anchored = offsets.root(Space);
    for (int reader = 0; reader < Readers; ++reader) {
        if (offsets.root(reader) == anchored) {
            const int slot = mod(offsets.at(reader) - offsets.at(Space));
            if (occupied[slot]) {
                return 3;
            }
            occupied[slot] = true;
            sites[reader] = slot;
        }
    }

    for (int board = 0; board < num_boards; ++board) {
        std::array<int16_t, Cards> slot_glyph;
        std::array<int16_t, Cards> glyph_slot;
        slot_glyph.fill(-1);
        glyph_slot.fill(-1);
        for (int i = board_first[board]; i != -1; i = observations[i].next) {
            const Observation& o = observations[i];
            if (sites[o.reader] < 0) {
                continue;
            }
            const int slot = mod(sites[o.reader] + o.clock);
            const int old_glyph = slot_glyph[slot];
            if (old_glyph != -1 && old_glyph != o.glyph) {
                return 4;
            }
            if (glyph_slot[o.glyph] != -1 && glyph_slot[o.glyph] != slot) {
                return 5;
            }
            slot_glyph[slot] = o.glyph;
            glyph_slot[o.glyph] = slot;
        }
    }
    return 0;
}
