/* Count no-double windows for every step trace and for unions of traces. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define WIDTH 83
#define LITERAL 4
#define TRIMS 2

typedef struct {
    uint32_t length;
    unsigned char *ranks;
} Segment;

static void checked_read(void *data, size_t width, size_t count) {
    if (fread(data, width, count, stdin) != count) {
        fputs("Short source packet\n", stderr);
        exit(1);
    }
}

static void checked_write(const uint32_t *data, size_t count) {
    if (fwrite(data, sizeof(*data), count, stdout) != count) {
        fputs("Short source receipt\n", stderr);
        exit(1);
    }
}

static void *zero_memory(size_t count, size_t width) {
    void *result = calloc(count == 0 ? 1 : count, width);
    if (result == NULL) {
        fputs("Source mask allocation failed\n", stderr);
        exit(1);
    }
    return result;
}

static inline void set_bit(uint64_t *bits, size_t i) {
    bits[i / 64] |= UINT64_C(1) << (i % 64);
}

static void add_hits(uint64_t *restrict hits, const uint64_t *restrict positions,
                     size_t words, size_t offset) {
    const uint64_t *base = positions + offset / 64;
    unsigned cut = offset % 64;
    if (cut == 0) {
        for (size_t j = 0; j < words; j++) {
            hits[j] |= base[j];
        }
        return;
    }
    for (size_t j = 0; j < words; j++) {
        hits[j] |= (base[j] >> cut) | (base[j + 1] << (64 - cut));
    }
}

static Segment *read_segments(uint32_t count, size_t *characters) {
    Segment *segments = zero_memory(count, sizeof(*segments));
    *characters = 0;
    for (uint32_t i = 0; i < count; i++) {
        Segment *segment = &segments[i];
        checked_read(&segment->length, sizeof(segment->length), 1);
        segment->ranks = zero_memory(segment->length, sizeof(*segment->ranks));
        checked_read(segment->ranks, sizeof(*segment->ranks), segment->length);
        *characters += segment->length;
    }
    return segments;
}

static void source_masks(const Segment *segments, size_t n, const uint32_t *lengths, size_t length_count,
                         uint64_t *positions, size_t stride, uint64_t *eligible, size_t words,
                         uint32_t *totals) {
    size_t origin = 0;
    for (size_t s = 0; s < n; s++) {
        uint32_t size = segments[s].length;
        const unsigned char *ranks = segments[s].ranks;
        for (size_t i = 0; i + 1 < size; i++) {
            size_t difference = (WIDTH + ranks[i] - ranks[i + 1]) % WIDTH;
            set_bit(positions + difference * stride, origin + i);
        }
        for (size_t j = 0; j < length_count; j++) {
            if (size >= lengths[j]) {
                uint32_t starts = size - lengths[j] + 1;
                totals[j] += starts;
                for (size_t i = 0; i < starts; i++) {
                    set_bit(eligible + j * words, origin + i);
                }
            }
        }
        origin += size;
    }
}

static uint32_t window_counts(const uint64_t *restrict opening, const uint64_t *restrict suffix,
                              const uint64_t *restrict eligible, uint64_t *restrict union_mask,
                              uint64_t *restrict literal_mask, size_t words) {
    uint32_t count = 0;
    if (opening != NULL) {
        for (size_t word = 0; word < words; word++) {
            uint64_t legal = eligible[word] & ~(opening[word] | suffix[word]);
            count += __builtin_popcountll(legal);
            union_mask[word] |= legal;
            if (literal_mask != NULL) {
                literal_mask[word] = legal;
            }
        }
    } else {
        for (size_t word = 0; word < words; word++) {
            uint64_t legal = eligible[word] & ~suffix[word];
            count += __builtin_popcountll(legal);
            union_mask[word] |= legal;
            if (literal_mask != NULL) {
                literal_mask[word] = legal;
            }
        }
    }
    return count;
}

static void count_unions(const uint64_t *any, const uint64_t *literal, size_t buckets, size_t words,
                         uint32_t *independent, uint32_t *intersections) {
    for (size_t bucket = 0; bucket < buckets; bucket++) {
        for (size_t word = 0; word < words; word++) {
            size_t index = bucket * words + word;
            uint64_t plus = any[index];
            uint64_t minus = any[buckets * words + index];
            independent[bucket] += __builtin_popcountll(plus);
            independent[buckets + bucket] += __builtin_popcountll(minus);
            independent[2 * buckets + bucket] += __builtin_popcountll(plus & minus);
            uint64_t masks[LITERAL];
            for (size_t i = 0; i < LITERAL; i++) {
                masks[i] = literal[i * buckets * words + index];
            }
            for (unsigned subset = 1; subset < (1 << LITERAL); subset++) {
                uint64_t overlap = UINT64_MAX;
                for (unsigned i = 0; i < LITERAL; i++) {
                    if (subset & (1U << i)) {
                        overlap &= masks[i];
                    }
                }
                intersections[(subset - 1) * buckets + bucket] += __builtin_popcountll(overlap);
            }
        }
    }
}

int main(void) {
    uint32_t header[4], literal_origins[LITERAL];
    checked_read(header, sizeof(*header), 4);
    size_t segments_count = header[0], origins = header[1], length_count = header[2], probes = header[3];
    assert(segments_count > 0 && origins >= LITERAL && length_count > 0 && length_count <= 9 && probes <= 4);
    uint32_t lengths[9];
    checked_read(lengths, sizeof(*lengths), length_count);
    assert(lengths[0] >= 2);
    for (size_t i = 1; i < length_count; i++) {
        assert(lengths[i - 1] < lengths[i]);
    }
    size_t step_count = lengths[length_count - 1] - 1;
    checked_read(literal_origins, sizeof(*literal_origins), LITERAL);
    unsigned char *signs = zero_memory(origins, sizeof(*signs));
    unsigned char *traces = zero_memory(origins * step_count, sizeof(*traces));
    checked_read(signs, sizeof(*signs), origins);
    checked_read(traces, sizeof(*traces), origins * step_count);
    uint32_t starts[36];
    checked_read(starts, sizeof(*starts), length_count * probes);
    size_t characters;
    Segment *segments = read_segments((uint32_t)segments_count, &characters);
    size_t words = (characters + 63) / 64;
    size_t stride = words + step_count / 64 + 2;
    size_t buckets = TRIMS * length_count;
    uint64_t *positions = zero_memory(WIDTH * stride, sizeof(*positions));
    uint64_t *eligible = zero_memory(length_count * words, sizeof(*eligible));
    uint64_t *any = zero_memory(2 * buckets * words, sizeof(*any));
    uint64_t *literal = zero_memory(LITERAL * buckets * words, sizeof(*literal));
    uint32_t totals[9] = {0};
    uint32_t *menu = zero_memory(origins * buckets, sizeof(*menu));
    uint32_t *independent = zero_memory(3 * buckets, sizeof(*independent));
    uint32_t *intersections = zero_memory(((1 << LITERAL) - 1) * buckets, sizeof(*intersections));
    uint32_t *flags = zero_memory(origins * buckets * probes, sizeof(*flags));
    uint64_t *opening = zero_memory(words, sizeof(*opening));
    uint64_t *suffix = zero_memory(words, sizeof(*suffix));
    for (size_t i = 0; i < length_count * probes; i++) {
        assert(starts[i] < characters);
    }
    source_masks(segments, segments_count, lengths, length_count, positions, stride, eligible, words, totals);
    for (size_t origin = 0; origin < origins; origin++) {
        assert(signs[origin] < 2);
        uint64_t *union_mask = any + signs[origin] * buckets * words;
        const unsigned char *trace = traces + origin * step_count;
        size_t literal_id = LITERAL;
        for (size_t i = 0; i < LITERAL; i++) {
            if (literal_origins[i] == origin) {
                literal_id = i;
                break;
            }
        }
        memset(opening, 0, words * sizeof(*opening));
        memset(suffix, 0, words * sizeof(*suffix));
        size_t length_index = 0;
        for (size_t t = 0; t < step_count; t++) {
            add_hits(t < 24 ? opening : suffix, positions + (size_t)trace[t] * stride, words, t);
            if (t + 2 != lengths[length_index]) {
                continue;
            }
            const uint64_t *starts_ok = eligible + length_index * words;
            for (size_t trim = 0; trim < TRIMS; trim++) {
                size_t bucket = trim * length_count + length_index;
                uint64_t *saved = literal_id < LITERAL ? literal + (literal_id * buckets + bucket) * words : NULL;
                menu[origin * buckets + bucket] = window_counts(trim ? NULL : opening, suffix, starts_ok,
                                                                union_mask + bucket * words, saved, words);
                for (size_t probe = 0; probe < probes; probe++) {
                    size_t start = starts[length_index * probes + probe];
                    size_t j = start / 64;
                    uint64_t hits = trim ? suffix[j] : opening[j] | suffix[j];
                    flags[(origin * buckets + bucket) * probes + probe] = ((starts_ok[j] & ~hits) >> (start % 64)) & 1;
                }
            }
            length_index++;
        }
        assert(length_index == length_count);
    }
    count_unions(any, literal, buckets, words, independent, intersections);
    checked_write(totals, length_count);
    checked_write(menu, origins * buckets);
    checked_write(independent, 3 * buckets);
    checked_write(intersections, ((1 << LITERAL) - 1) * buckets);
    checked_write(flags, origins * buckets * probes);
    for (size_t i = 0; i < segments_count; i++) {
        free(segments[i].ranks);
    }
    free(segments);
    free(signs);
    free(traces);
    free(positions);
    free(eligible);
    free(any);
    free(literal);
    free(menu);
    free(independent);
    free(intersections);
    free(flags);
    free(opening);
    free(suffix);
    return fflush(stdout) == EOF;
}
