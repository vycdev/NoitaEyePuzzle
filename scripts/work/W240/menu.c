/* Exhaustive affine insertion bank census, with two independent tests. */
#include <stdint.h>
#include <string.h>

enum { CAPACITY = 83, UNKNOWN = 255, SHARED = 1, SEPARATE = 2 };

typedef uint8_t byte;

static void reset(byte *tape, int size) {
    for (int i = 0; i < size; i++) {
        tape[i] = (byte)i;
    }
}

static int bind_card(byte *by_slot, byte *by_glyph, byte slot, byte glyph) {
    if (by_slot[slot] == glyph) {
        return 1;
    }
    if (by_slot[slot] != UNKNOWN || by_glyph[glyph] != UNKNOWN) {
        return 0;
    }
    by_slot[slot] = glyph;
    by_glyph[glyph] = slot;
    return 1;
}

static int bijections(const byte *crib, const byte *wire, const byte *reads,
                      int depth, int size, int panels, int width) {
    byte deck[CAPACITY], global_slots[CAPACITY], global_glyphs[CAPACITY];
    byte local_slots[CAPACITY], local_glyphs[CAPACITY];
    int common = 1;
    memset(global_slots, UNKNOWN, size);
    memset(global_glyphs, UNKNOWN, size);
    for (int panel = 0; panel < panels; panel++) {
        reset(deck, size);
        memset(local_slots, UNKNOWN, size);
        memset(local_glyphs, UNKNOWN, size);
        for (int cell = 0; cell < width; cell++, crib++, wire++) {
            int rank = reads[*crib];
            byte slot = deck[rank];
            if (!bind_card(local_slots, local_glyphs, slot, *wire)) {
                return 0;
            }
            if (common && !bind_card(global_slots, global_glyphs, slot, *wire)) {
                common = 0;
            }
            if (rank < depth) {
                memmove(deck + rank, deck + rank + 1, depth - rank);
            } else {
                memmove(deck + depth + 1, deck + depth, rank - depth);
            }
            deck[depth] = slot;
        }
    }
    return SEPARATE | (common ? SHARED : 0);
}

static void pattern(const byte *wire, uint16_t *local, uint16_t *global,
                    int panels, int width) {
    uint16_t global_first[CAPACITY] = {0};
    for (int panel = 0; panel < panels; panel++) {
        uint16_t local_first[CAPACITY] = {0};
        for (int cell = 0; cell < width; cell++, wire++, local++, global++) {
            int position = panel * width + cell + 1;
            if (local_first[*wire] == 0) {
                local_first[*wire] = (uint16_t)position;
            }
            if (global_first[*wire] == 0) {
                global_first[*wire] = (uint16_t)position;
            }
            *local = local_first[*wire];
            *global = global_first[*wire];
        }
    }
}

static int equality(const byte *crib, const uint16_t *local, const uint16_t *global,
                    int a, int b, int depth, int size, int panels, int width) {
    uint16_t global_first[CAPACITY] = {0};
    int common = 1;
    for (int panel = 0; panel < panels; panel++) {
        byte tape[CAPACITY];
        uint16_t local_first[CAPACITY] = {0};
        reset(tape, size);
        for (int cell = 0; cell < width; cell++, crib++, local++, global++) {
            int rank = (a * *crib + b) % size;
            byte card = tape[rank];
            int position = panel * width + cell + 1;
            if (local_first[card] == 0) {
                local_first[card] = (uint16_t)position;
            }
            if (local_first[card] != *local) {
                return 0;
            }
            if (global_first[card] == 0) {
                global_first[card] = (uint16_t)position;
            }
            if (global_first[card] != *global) {
                common = 0;
            }
            /* Literal removal followed by insertion into the shortened tape. */
            for (int i = rank; i + 1 < size; i++) {
                tape[i] = tape[i + 1];
            }
            for (int i = size - 1; i > depth; i--) {
                tape[i] = tape[i - 1];
            }
            tape[depth] = card;
        }
    }
    return SEPARATE | (common ? SHARED : 0);
}

void screen(const byte *wire, const byte *cribs, const byte *menu, byte *out,
            int size, int letters, int panels, int width, int entries,
            int schedules, int audit) {
    int cells = panels * width;
    uint16_t local[cells], global[cells];
    if (audit) {
        pattern(wire, local, global, panels, width);
    }
    for (int index = 0; index < schedules; index++) {
        int a = *menu++, b = *menu++, depth = *menu++;
        byte reads[CAPACITY];
        for (int p = 0; p < letters; p++) {
            reads[p] = (byte)((a * p + b) % size);
        }
        for (int member = 0; member < entries; member++) {
            const byte *crib = cribs + member * cells;
            int status = audit
                ? equality(crib, local, global, a, b, depth, size, panels, width)
                : bijections(crib, wire, reads, depth, size, panels, width);
            out[member * schedules + index] = (byte)status;
        }
    }
}
