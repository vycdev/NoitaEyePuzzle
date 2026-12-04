/* Full exact equality profiles for the two independent schedule-sweep routes. */
#include <stdint.h>
#include <string.h>

enum { CAPACITY = 83, UNSEEN = 255 };
typedef uint8_t byte;

static void reset(byte *tape, int size) {
    for (int i = 0; i < size; i++) {
        tape[i] = (byte)i;
    }
}

static void record_first(const byte *crib, byte *out, const byte *reads,
                         int depth, int size, int panels, int width) {
    byte seen[CAPACITY], tape[CAPACITY];
    memset(seen, UNSEEN, size);
    for (int panel = 0, index = 0; panel < panels; panel++) {
        reset(tape, size);
        for (int cell = 0; cell < width; cell++, index++) {
            int rank = reads[crib[index]];
            byte card = tape[rank];
            if (seen[card] == UNSEEN) {
                seen[card] = (byte)index;
            }
            out[index] = seen[card];
            if (rank < depth) {
                memmove(tape + rank, tape + rank + 1, depth - rank);
            } else {
                memmove(tape + depth + 1, tape + depth, rank - depth);
            }
            tape[depth] = card;
        }
    }
}

static void record_previous(const byte *crib, byte *out, int mul, int bias,
                            int depth, int size, int panels, int width) {
    byte last[CAPACITY], tape[CAPACITY];
    memset(last, UNSEEN, size);
    for (int panel = 0, index = 0; panel < panels; panel++) {
        reset(tape, size);
        for (int cell = 0; cell < width; cell++, index++) {
            int rank = (mul * crib[index] + bias) % size;
            byte card = tape[rank];
            out[index] = last[card];
            last[card] = (byte)index;
            for (int i = rank; i + 1 < size; i++) {
                tape[i] = tape[i + 1];
            }
            for (int i = size - 1; i > depth; i--) {
                tape[i] = tape[i - 1];
            }
            tape[depth] = card;
        }
    }
}

void profiles(const byte *crib, const byte *settings, byte *out, int size,
              int readers, int panels, int width, int setting_count, int audit) {
    for (int i = 0; i < setting_count; i++, out += panels * width) {
        int mul = *settings++, bias = *settings++, depth = *settings++;
        if (audit) {
            record_previous(crib, out, mul, bias, depth, size, panels, width);
        } else {
            byte reads[CAPACITY];
            for (int p = 0; p < readers; p++) {
                reads[p] = (byte)((mul * p + bias) % size);
            }
            record_first(crib, out, reads, depth, size, panels, width);
        }
    }
}
