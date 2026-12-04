/* Exact same-schedule aliases when only one panel's final event changes. */
#include <stdint.h>
#include <string.h>

enum { CARDS = 83, PANELS = 9, READERS = 30 };
typedef uint8_t byte;

static void original_positions(byte *deck, int size) {
    for (int i = 0; i < size; i++) {
        deck[i] = (byte)i;
    }
}

static void frequencies(const byte *rows, int size, int readers, int panels, int width,
                        int a, int b, int depth, byte alternatives[PANELS][READERS], byte *counts) {
    int read[READERS];
    for (int p = 0; p < readers; p++) {
        read[p] = (a * p + b) % size;
    }
    for (int panel = 0; panel < panels; panel++) {
        byte deck[CARDS];
        original_positions(deck, size);
        for (int cell = 0; cell < width; cell++) {
            int rank = read[*rows++];
            byte slot = deck[rank];
            counts[slot]++;
            if (cell + 1 == width) {
                for (int p = 0; p < readers; p++) {
                    alternatives[panel][p] = deck[read[p]];
                }
                continue;
            }
            if (rank < depth) {
                memmove(deck + rank, deck + rank + 1, depth - rank);
            } else {
                memmove(deck + depth + 1, deck + depth, rank - depth);
            }
            deck[depth] = slot;
        }
    }
}

static void ties(const byte *rows, int size, int readers, int panels, int width,
                 int a, int b, int depth, byte alternatives[PANELS][READERS], int *first, byte *repeat) {
    for (int panel = 0; panel < panels; panel++) {
        byte deck[CARDS];
        original_positions(deck, size);
        for (int cell = 0; cell < width; cell++) {
            int index = panel * width + cell;
            int rank = (a * rows[index] + b) % size;
            byte slot = deck[rank];
            if (first[slot] < 0) {
                first[slot] = index;
            } else {
                repeat[slot] = 1;
            }
            if (cell + 1 == width) {
                for (int p = 0; p < readers; p++) {
                    alternatives[panel][p] = deck[(a * p + b) % size];
                }
                continue;
            }
            for (int i = rank; i + 1 < size; i++) {
                deck[i] = deck[i + 1];
            }
            for (int i = size - 1; i > depth; i--) {
                deck[i] = deck[i - 1];
            }
            deck[depth] = slot;
        }
    }
}

void terminal_aliases(const byte *rows, const byte *menu, const uint32_t *allowed, uint32_t *masks,
                      int size, int readers, int panels, int width, int settings, int route) {
    for (int i = 0; i < settings; i++) {
        int a = *menu++, b = *menu++, depth = *menu++;
        byte alternatives[PANELS][READERS];
        byte counts[CARDS] = {0}, repeat[CARDS] = {0};
        int first[CARDS];
        if (route == 0) {
            frequencies(rows, size, readers, panels, width, a, b, depth, alternatives, counts);
        } else {
            for (int slot = 0; slot < size; slot++) {
                first[slot] = -1;
            }
            ties(rows, size, readers, panels, width, a, b, depth, alternatives, first, repeat);
        }
        for (int panel = 0; panel < panels; panel++) {
            int cell = (panel + 1) * width - 1;
            int original = alternatives[panel][rows[cell]];
            int untied = route == 0 ? counts[original] == 1 : first[original] == cell && !repeat[original];
            uint32_t mask = 0;
            for (int p = 0; untied && p < readers; p++) {
                int next = alternatives[panel][p];
                int unused = route == 0 ? counts[next] == 0 : first[next] < 0;
                if (unused && (allowed[panel] & ((uint32_t)1 << p))) {
                    mask |= (uint32_t)1 << p;
                }
            }
            *masks++ = mask;
        }
    }
}
