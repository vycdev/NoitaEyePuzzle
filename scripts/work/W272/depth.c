/* Test same-schedule aliases of single-letter edits near the disclosure. */
#include <stdint.h>
#include <string.h>

enum { CARDS = 83, PANELS = 9, WIDTH = 24, READERS = 30 };
typedef uint8_t byte;
typedef __uint128_t bitset;

static bitset bit(int slot) {
    return (bitset)1 << slot;
}

static void reset(byte *deck, int size) {
    for (int i = 0; i < size; i++) {
        deck[i] = (byte)i;
    }
}

static void move(byte *deck, int rank, int depth) {
    byte glyph = deck[rank];
    if (rank < depth) {
        memmove(deck + rank, deck + rank + 1, depth - rank);
    } else {
        memmove(deck + depth + 1, deck + depth, rank - depth);
    }
    deck[depth] = glyph;
}

static uint32_t shift_test(const byte *deck, int size, int rank, const int *reads, int readers,
                           bitset unchanged, bitset affected, uint32_t allowed) {
    bitset protected_ranks = 0, affected_ranks = 0;
    for (int i = 0; i < size; i++) {
        bitset card = bit(deck[i]);
        if (unchanged & card) {
            protected_ranks |= bit(i);
        }
        if (affected & card) {
            affected_ranks |= bit(i);
        }
    }
    uint32_t legal = 0;
    for (int p = 0; p < readers; p++) {
        uint32_t letter = (uint32_t)1 << p;
        if (!(allowed & letter)) {
            continue;
        }
        int next = reads[p];
        int low = rank < next ? rank : next;
        int high = rank < next ? next : rank;
        bitset interval = (bit(high + 1) - 1) ^ (bit(low) - 1);
        bitset moved = affected_ranks & interval;
        bitset other_moved = moved & ~bit(rank);
        bitset targets = rank < next ? other_moved >> 1 : other_moved << 1;
        if (moved & bit(rank)) {
            targets |= bit(next);
        }
        if (!((moved | targets) & protected_ranks)) {
            legal |= letter;
        }
    }
    return legal;
}

static void shift_route(const byte *rows, const int *reads, int size, int readers,
                        int panels, int width, int begin, int depth, const uint32_t *allowed, uint32_t *result) {
    byte trace[PANELS][WIDTH];
    bitset seen[PANELS] = {0};
    for (int panel = 0; panel < panels; panel++) {
        byte deck[CARDS];
        reset(deck, size);
        for (int cell = 0; cell < width; cell++) {
            int rank = reads[rows[panel * width + cell]];
            trace[panel][cell] = deck[rank];
            seen[panel] |= bit(deck[rank]);
            move(deck, rank, depth);
        }
    }
    for (int panel = 0; panel < panels; panel++) {
        byte deck[CARDS];
        bitset changed[WIDTH], tail = 0, unchanged = 0;
        for (int other = 0; other < panels; other++) {
            if (other != panel) {
                unchanged |= seen[other];
            }
        }
        for (int cell = width - 1; cell >= begin; cell--) {
            tail |= bit(trace[panel][cell]);
            changed[cell] = tail;
        }
        reset(deck, size);
        for (int cell = 0; cell < width; cell++) {
            int rank = reads[rows[panel * width + cell]];
            if (cell >= begin) {
                uint32_t mask = *allowed++;
                *result++ = mask ? shift_test(deck, size, rank, reads, readers, unchanged, changed[cell], mask) : 0;
            }
            unchanged |= bit(trace[panel][cell]);
            move(deck, rank, depth);
        }
    }
}

static void literal_row(const byte *plaintext, byte *trace, int size, int width, int depth,
                        const int *reads, int edited, int replacement) {
    byte deck[CARDS];
    reset(deck, size);
    for (int cell = 0; cell < width; cell++) {
        int rank = reads[cell == edited ? replacement : plaintext[cell]];
        byte card = deck[rank];
        trace[cell] = card;
        for (int i = rank; i + 1 < size; i++) {
            deck[i] = deck[i + 1];
        }
        for (int i = size - 1; i > depth; i--) {
            deck[i] = deck[i - 1];
        }
        deck[depth] = card;
    }
}

static int equal_partition(const byte *first, const byte *second, int length) {
    byte forward[CARDS], reverse[CARDS];
    memset(forward, 255, sizeof(forward));
    memset(reverse, 255, sizeof(reverse));
    for (int i = 0; i < length; i++) {
        int a = first[i], b = second[i];
        if ((forward[a] != 255 && forward[a] != b) || (reverse[b] != 255 && reverse[b] != a)) {
            return 0;
        }
        forward[a] = (byte)b;
        reverse[b] = (byte)a;
    }
    return 1;
}

static void literal_route(const byte *rows, const int *reads, int size, int readers,
                          int panels, int width, int begin, int depth, const uint32_t *allowed, uint32_t *result) {
    byte expected[PANELS * WIDTH], alternative[PANELS * WIDTH];
    for (int panel = 0; panel < panels; panel++) {
        int offset = panel * width;
        literal_row(rows + offset, expected + offset, size, width, depth, reads, -1, 0);
    }
    memcpy(alternative, expected, panels * width);
    for (int panel = 0; panel < panels; panel++) {
        int offset = panel * width;
        for (int cell = begin; cell < width; cell++) {
            uint32_t choices = *allowed++;
            uint32_t legal = 0;
            for (int p = 0; p < readers; p++) {
                uint32_t letter = (uint32_t)1 << p;
                if (choices & letter) {
                    literal_row(rows + offset, alternative + offset, size, width, depth, reads, cell, p);
                    if (equal_partition(expected, alternative, panels * width)) {
                        legal |= letter;
                    }
                }
            }
            *result++ = legal;
        }
        memcpy(alternative + offset, expected + offset, width);
    }
}

void alias_depth(const byte *rows, const byte *settings, const uint32_t *allowed, uint32_t *out,
                 int size, int readers, int panels, int width, int begin, int count, int literal) {
    for (int i = 0; i < count; i++) {
        int a = *settings++, b = *settings++, depth = *settings++;
        int reads[READERS];
        for (int p = 0; p < readers; p++) {
            reads[p] = (a * p + b) % size;
        }
        if (literal) {
            literal_route(rows, reads, size, readers, panels, width, begin, depth, allowed, out);
        } else {
            shift_route(rows, reads, size, readers, panels, width, begin, depth, allowed, out);
        }
        out += panels * (width - begin);
    }
}
