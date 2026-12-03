/* Compare translated supports and their independently constructed complements.
 * Input records: modulus, target (-1 for exact four-set minimum), width,
 * followed by cardinality and members for each support.
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>

enum { MAX_N = 83, MAX_WIDTH = 6, ATTEMPT_CAP = 20000000 };
enum verdict { REJECTED, COMPATIBLE, CAPPED };
typedef __uint128_t Bits;
typedef Bits Masks[MAX_WIDTH][MAX_N];

static int count_bits(Bits bits) {
    return __builtin_popcountll((uint64_t)bits)
        + __builtin_popcountll((uint64_t)(bits >> 64));
}

static int min_union_four(const Masks masks, int modulus) {
    int smallest = modulus;
    for (int b = 1; b < modulus; ++b) {
        Bits first_pair = masks[0][0] | masks[1][b];
        for (int c = 1; c < modulus; ++c) {
            if (c == b) {
                continue;
            }
            Bits first_three = first_pair | masks[2][c];
            for (int d = 1; d < modulus; ++d) {
                if (d == b || d == c) {
                    continue;
                }
                int size = count_bits(first_three | masks[3][d]);
                if (size < smallest) {
                    smallest = size;
                }
            }
        }
    }
    return smallest;
}

static int min_by_absence_four(const Masks absent, int modulus) {
    int most_absent = 0;
    for (int c = 1; c < modulus; ++c) {
        for (int b = 1; b < modulus; ++b) {
            if (b == c) {
                continue;
            }
            for (int a = 1; a < modulus; ++a) {
                if (a == b || a == c) {
                    continue;
                }
                int common = count_bits(absent[3][0] & absent[2][c]
                                        & absent[1][b] & absent[0][a]);
                if (common > most_absent) {
                    most_absent = common;
                }
            }
        }
    }
    return modulus - most_absent;
}

static enum verdict union_search(const Masks masks, int modulus, int target,
                                 int width, int depth, Bits used, Bits support,
                                 unsigned *attempts) {
    if (depth == width) {
        return COMPATIBLE;
    }
    for (int offset = 1; offset < modulus; ++offset) {
        Bits bit = (Bits)1 << offset;
        if (used & bit) {
            continue;
        }
        if (*attempts == ATTEMPT_CAP) {
            return CAPPED;
        }
        ++*attempts;
        Bits combined = support | masks[depth][offset];
        if (count_bits(combined) <= target) {
            enum verdict found = union_search(masks, modulus, target, width, depth + 1,
                                              used | bit, combined, attempts);
            if (found != REJECTED) {
                return found;
            }
        }
    }
    return REJECTED;
}

static enum verdict absence_search(const Masks absent, int modulus, int need_absent,
                                   int row, Bits used, Bits vacancies, unsigned *attempts) {
    if (row < 0) {
        return COMPATIBLE;
    }
    for (int offset = modulus - 1; offset > 0; --offset) {
        Bits bit = (Bits)1 << offset;
        if (used & bit) {
            continue;
        }
        if (*attempts == ATTEMPT_CAP) {
            return CAPPED;
        }
        ++*attempts;
        Bits remaining = vacancies & absent[row][offset];
        if (count_bits(remaining) >= need_absent) {
            enum verdict found = absence_search(absent, modulus, need_absent, row - 1,
                                                used | bit, remaining, attempts);
            if (found != REJECTED) {
                return found;
            }
        }
    }
    return REJECTED;
}

static void build_masks(Masks masks, int row, int modulus, Bits members, bool absence) {
    Bits full = ((Bits)1 << modulus) - 1;
    for (int shift = 0; shift < modulus; ++shift) {
        if (!absence) {
            masks[row][shift] = ((members << shift) | (members >> (modulus - shift))) & full;
            /* A 128-bit word can hold the shifted bits that stay in range.
             * The wrap term above supplies the high bits that cross modulus.
             */
            continue;
        }
        Bits omitted = 0;
        for (int position = 0; position < modulus; ++position) {
            int original = (position - shift + modulus) % modulus;
            if (!(members & ((Bits)1 << original))) {
                omitted |= (Bits)1 << position;
            }
        }
        masks[row][shift] = omitted;
    }
}

int main(int argc, char **argv) {
    if (argc != 2 || (strcmp(argv[1], "union") != 0 && strcmp(argv[1], "absence") != 0)) {
        return 2;
    }
    bool absence = strcmp(argv[1], "absence") == 0;
    int modulus, target, width, count;
    while ((count = scanf("%d %d %d", &modulus, &target, &width)) != EOF) {
        if (count != 3 || modulus > MAX_N || modulus < width || width < 4
            || width > MAX_WIDTH || target < -1 || target > modulus
            || (target == -1 && width != 4)) {
            return 3;
        }
        Masks masks;
        for (int row = 0; row < width; ++row) {
            int size;
            if (scanf("%d", &size) != 1 || size < 0 || size > modulus) {
                return 4;
            }
            Bits members = 0;
            for (int i = 0; i < size; ++i) {
                int value;
                if (scanf("%d", &value) != 1 || value < 0 || value >= modulus) {
                    return 5;
                }
                members |= (Bits)1 << value;
            }
            if (count_bits(members) != size) {
                return 6;
            }
            build_masks(masks, row, modulus, members, absence);
        }
        if (target == -1) {
            int minimum = absence ? min_by_absence_four(masks, modulus)
                                  : min_union_four(masks, modulus);
            printf("%d %d\n", minimum, (modulus - 1) * (modulus - 2) * (modulus - 3));
        } else {
            unsigned attempts = 0;
            enum verdict result = REJECTED;
            if (absence) {
                Bits start = masks[width - 1][0];
                if (count_bits(start) >= modulus - target) {
                    result = absence_search(masks, modulus, modulus - target, width - 2,
                                            1, start, &attempts);
                }
            } else {
                Bits start = masks[0][0];
                if (count_bits(start) <= target) {
                    result = union_search(masks, modulus, target, width, 1, 1, start, &attempts);
                }
            }
            printf("%d %u\n", result, attempts);
        }
    }
    return 0;
}
