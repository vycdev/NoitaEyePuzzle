/* Exact multiplicities of all distinct-label histories under common shifts. */

#include <inttypes.h>
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

enum { RADIX = 82, LABELS = 83, SLOTS = LABELS * LABELS, STAGES = 128 };
static const int taps[] = {1, -1, 2};
static const int measurements[] = {1, 4, 8, 16, 24, 32, 64, 96, 128};
static uint16_t maps[3][RADIX][SLOTS];

static int residue(int value) {
    return (value % RADIX + RADIX) % RADIX;
}

static void initialize_maps(void) {
    for (int tap = 0; tap < 3; ++tap) {
        for (int shift = 0; shift < RADIX; ++shift) {
            for (int u = 0; u < LABELS; ++u) {
                for (int v = 0; v < LABELS; ++v) {
                    int r = residue(shift + taps[tap] * u + v * v);
                    int w = r + (r >= v);
                    maps[tap][shift][u * LABELS + v] = v * LABELS + w;
                }
            }
        }
    }
}

static void trace(int id, int tap, const int *shifts) {
    uint16_t counts[2][SLOTS] = {{0}};
    uint16_t active[2][SLOTS];
    int bank = 0;
    int total = 0;
    for (int u = 0; u < LABELS; ++u) {
        for (int v = 0; v < LABELS; ++v) {
            if (u != v) {
                int index = u * LABELS + v;
                counts[bank][index] = 1;
                active[bank][total++] = index;
            }
        }
    }
    int measure = 0;
    printf("%d", id);
    for (int j = 0; j < STAGES; ++j) {
        int next = 1 - bank;
        int next_total = 0;
        memset(counts[next], 0, sizeof counts[next]);
        const uint16_t *map = maps[tap][shifts[j]];
        for (int i = 0; i < total; ++i) {
            int from = active[bank][i];
            int to = map[from];
            if (counts[next][to] == 0) {
                active[next][next_total++] = to;
            }
            counts[next][to] += counts[bank][from];
        }
        total = next_total;
        bank = next;
        if (j + 1 == measurements[measure]) {
            int initial_states = 0;
            uint32_t equal_pairs = 0;
            for (int i = 0; i < total; ++i) {
                uint32_t n = counts[bank][active[bank][i]];
                initial_states += n;
                equal_pairs += n * (n - 1) / 2;
            }
            if (initial_states != LABELS * RADIX) {
                exit(EXIT_FAILURE);
            }
            printf(" %d %" PRIu32, total, equal_pairs);
            ++measure;
        }
    }
    putchar('\n');
}

int main(void) {
    initialize_maps();
    int id, tap;
    while (scanf("%d %d", &id, &tap) == 2) {
        int shifts[STAGES];
        if (tap < 0 || tap >= 3) {
            return EXIT_FAILURE;
        }
        for (int i = 0; i < STAGES; ++i) {
            if (scanf("%d", &shifts[i]) != 1 || shifts[i] < 0 || shifts[i] >= RADIX) {
                return EXIT_FAILURE;
            }
        }
        trace(id, tap, shifts);
    }
    return ferror(stdin) || ferror(stdout) ? EXIT_FAILURE : EXIT_SUCCESS;
}
