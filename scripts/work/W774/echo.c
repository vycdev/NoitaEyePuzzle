/* W774 exact echo accounting.
   Input (binary, little endian): int32 nrep, int32 nwin, then nrep*nwin records {int32 e; int32 pad; uint64 U}.
   Cells are bits 1..e (c index). U = observed unequal cells inside the window f..e. Every other cell in 1..e is
   observed equal (shared opening or equal window cell). Cells after e are censored.
   For each replicate and each tap set S of the 820-set menu (|S| = 1: j = 1..40; |S| = 2: a < b in 1..40,
   lexicographic), output the joint minimum number of cancellations, sum over windows, as one uint8.
   Mode "w" outputs per-window values instead (nrep*nwin*820 bytes), for the eyes and cross-checks. */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int best, TA, TB;
static uint64_t EQ, WIN;

static inline uint64_t foot(int p) {
    uint64_t m = 1ULL << p;
    if (p + TA < 64) m |= 1ULL << (p + TA);
    if (TB && p + TB < 64) m |= 1ULL << (p + TB);
    return m & WIN;
}

static void rec(uint64_t U, uint64_t C, int cost) {
    uint64_t rem = U & ~C;
    if (!rem) {
        if (cost < best) best = cost;
        return;
    }
    int u = __builtin_ctzll(rem);
    int cand[3], n = 0;
    cand[n++] = u;
    if (u - TA >= 1) cand[n++] = u - TA;
    if (TB && u - TB >= 1) cand[n++] = u - TB;
    for (int i = 0; i < n; i++) {
        uint64_t C2 = C | foot(cand[i]);
        int c2 = __builtin_popcountll(C2 & EQ);
        if (c2 < best) rec(U, C2, c2);
    }
}

static int cmin(int e, uint64_t U, int a, int b) {
    WIN = (e >= 63) ? ~1ULL : (((1ULL << (e + 1)) - 1) & ~1ULL);
    EQ = WIN & ~U;
    TA = a;
    TB = b;
    /* initial bound: P = U */
    uint64_t C = 0, r = U;
    while (r) {
        int p = __builtin_ctzll(r);
        r &= r - 1;
        C |= foot(p);
    }
    best = __builtin_popcountll(C & EQ) + 1;
    rec(U, 0, 0);
    return best;
}

int main(int argc, char **argv) {
    if (argc < 3) {
        fprintf(stderr, "usage: echo in.bin out.bin [w]\n");
        return 2;
    }
    int perwin = argc > 3 && argv[3][0] == 'w';
    FILE *f = fopen(argv[1], "rb");
    int32_t nrep, nwin;
    if (fread(&nrep, 4, 1, f) != 1 || fread(&nwin, 4, 1, f) != 1) return 3;
    int32_t *E = malloc(sizeof(int32_t) * nrep * nwin);
    uint64_t *Um = malloc(sizeof(uint64_t) * nrep * nwin);
    for (long i = 0; i < (long)nrep * nwin; i++) {
        int32_t rec2[2];
        if (fread(rec2, 4, 2, f) != 2 || fread(&Um[i], 8, 1, f) != 1) return 4;
        E[i] = rec2[0];
    }
    fclose(f);
    int SA[820], SB[820], ns = 0;
    for (int j = 1; j <= 40; j++) SA[ns] = j, SB[ns++] = 0;
    for (int a = 1; a <= 40; a++)
        for (int b = a + 1; b <= 40; b++) SA[ns] = a, SB[ns++] = b;
    FILE *o = fopen(argv[2], "wb");
    uint8_t *row = malloc(820 * (perwin ? nwin : 1));
    for (long r = 0; r < nrep; r++) {
        for (int s = 0; s < ns; s++) {
            int tot = 0;
            for (int w = 0; w < nwin; w++) {
                long i = r * nwin + w;
                int c = Um[i] ? cmin(E[i], Um[i], SA[s], SB[s]) : 0;
                if (perwin) row[w * 820 + s] = (uint8_t)c;
                tot += c;
            }
            if (!perwin) row[s] = (uint8_t)(tot > 255 ? 255 : tot);
        }
        fwrite(row, 1, 820 * (perwin ? nwin : 1), o);
    }
    fclose(o);
    return 0;
}
