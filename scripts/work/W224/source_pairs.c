/* Exact intersections of every unordered pair of source start masks. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    uint32_t header[3];
    if (fread(header, sizeof(*header), 3, stdin) != 3) {
        return 1;
    }
    size_t origins = header[0], lengths = header[1], words = header[2];
    assert(origins > 1 && lengths > 0 && lengths <= 9 && words > 0);
    size_t count = origins * lengths * words;
    uint64_t *masks = malloc(count * sizeof(*masks));
    if (masks == NULL || fread(masks, sizeof(*masks), count, stdin) != count) {
        free(masks);
        return 2;
    }
    for (size_t a = 0; a < origins; a++) {
        for (size_t b = a + 1; b < origins; b++) {
            uint32_t overlap[9] = {0};
            for (size_t i = 0; i < lengths; i++) {
                const uint64_t *left = masks + (a * lengths + i) * words;
                const uint64_t *right = masks + (b * lengths + i) * words;
                uint32_t matches = 0;
                for (size_t j = 0; j < words; j++) {
                    matches += __builtin_popcountll(left[j] & right[j]);
                }
                overlap[i] = matches;
            }
            if (fwrite(overlap, sizeof(*overlap), lengths, stdout) != lengths) {
                free(masks);
                return 3;
            }
        }
    }
    free(masks);
    return fflush(stdout) == EOF;
}
