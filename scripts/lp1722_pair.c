/* Exact supplied-prefix counts for legal replacement rows in a puzzle deck. */
#include <stdint.h>
#include <string.h>

#define CARDS 57
#define ROWS 27

typedef struct {
    int size;
    int target[4];
    int source[4];
} Move;

static Move move(const int *row, int n) {
    Move result = {0};
    for (int i = 0; i < n; ++i) {
        if (row[i] != i) {
            int j = result.size++;
            result.target[j] = i;
            result.source[j] = (row[i] + 1) % n;
        }
    }
    return result;
}

static int hits(const int *crib, const int *cipher, const int *cuts, int messages,
                const int *names, const int *readers, const Move *moves, int n, int floor) {
    int misses = 0, length = 0, index = 0;
    for (int m = 0; m < messages; ++m) length += cuts[m];
    for (int m = 0; m < messages; ++m) {
        int deck[CARDS], offset = 0;
        memcpy(deck, names, n * sizeof(*names));
        for (int k = 0; k < cuts[m]; ++k, ++index) {
            int x = crib[index], at = (readers[x] + offset) % n;
            if (deck[at] != cipher[index] && ++misses > length - floor) return -1;
            const Move *edit = moves + x;
            int saved[4];
            for (int j = 0; j < edit->size; ++j)
                saved[j] = deck[(edit->source[j] + offset) % n];
            if (++offset == n) offset = 0;
            for (int j = 0; j < edit->size; ++j)
                deck[(edit->target[j] + offset) % n] = saved[j];
        }
    }
    return length - misses;
}

void lp1722_scores(int n, int a, int messages, const int *crib, const int *cipher,
                   const int *cuts, const int *names, const int *readers, const int *rows,
                   int x, int y, const int *left, const int *right, int nl, int nr,
                   int floor, int *out) {
    Move moves[ROWS], right_moves[128];
    for (int i = 0; i < a; ++i) moves[i] = move(rows + n*i, n);
    for (int j = 0; j < nr; ++j) right_moves[j] = move(right + n*j, n);
    for (int i = 0; i < nl; ++i) {
        moves[x] = move(left + n*i, n);
        for (int j = 0; j < nr; ++j) {
            moves[y] = right_moves[j];
            out[i*nr+j] = hits(crib, cipher, cuts, messages, names, readers, moves, n, floor);
        }
    }
}
