/* Uniform Fisher–Yates rejection for one fixed-histogram segment. */
#include <stdint.h>
#include <string.h>

static uint64_t word(uint64_t *state) {
    uint64_t x = (*state += UINT64_C(0x9e3779b97f4a7c15));
    x = (x ^ (x >> 30)) * UINT64_C(0xbf58476d1ce4e5b9);
    x = (x ^ (x >> 27)) * UINT64_C(0x94d049bb133111eb);
    return x ^ (x >> 31);
}

static unsigned below(uint64_t *state, uint64_t bound) {
    uint64_t x, threshold = (0 - bound) % bound;
    do {
        x = word(state);
    } while (x < threshold);
    return (unsigned)(x % bound);
}

unsigned conditional_shuffle(const unsigned char *source, unsigned char *output,
                             unsigned n, int left, int right, uint64_t seed) {
    unsigned char choices[136];
    if (n == 0 || n > sizeof choices)
        return 0;
    for (unsigned attempt = 1; attempt <= (1U << 24); ++attempt) {
        memcpy(choices, source, n);
        int previous = left;
        unsigned remaining = n;
        while (remaining) {
            unsigned i = below(&seed, remaining);
            int current = choices[i];
            if (current == previous || (remaining == 1 && current == right))
                break;
            output[n - remaining] = (unsigned char)current;
            previous = current;
            choices[i] = choices[--remaining];
        }
        if (remaining == 0)
            return attempt;
    }
    return 0;
}
