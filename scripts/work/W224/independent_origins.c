/* Exact per-window lower bounds from differences within repeated ordered pairs. */
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define MAX_STARTS 391
#define MAX_CELLS 64
#define MAX_WIDTH 83

typedef struct {
    int count;
    int positions[MAX_CELLS];
} Group;

static int read_int(void) {
    int value;
    if (scanf("%d", &value) != 1) {
        fputs("Missing integer in phase packet\n", stderr);
        exit(1);
    }
    return value;
}

static int by_equal_comparisons(const int *left, const int *right, const Group *group, int width) {
    int residues[MAX_CELLS];
    int best = 1;
    for (int i = 0; i < group->count; i++) {
        int cell = group->positions[i];
        int diff = right[cell] - left[cell];
        residues[i] = diff < 0 ? diff + width : diff;
    }
    for (int i = 0; i < group->count; i++) {
        int same = 1;
        for (int j = i + 1; j < group->count; j++) {
            same += residues[i] == residues[j];
        }
        if (same > best) {
            best = same;
        }
    }
    return group->count - best;
}

static int by_frequency(const int *left, const int *right, const Group *group, int width) {
    uint8_t hist[MAX_WIDTH] = {0};
    int peak = 0;
    for (int i = 0; i < group->count; i++) {
        int cell = group->positions[i];
        int residue = (width + right[cell] - left[cell]) % width;
        int count = ++hist[residue];
        if (count > peak) {
            peak = count;
        }
    }
    return group->count - peak;
}

static void run_window(void) {
    int width = read_int();
    int starts = read_int();
    int cells = read_int();
    assert(width >= 2 && width <= MAX_WIDTH);
    assert(starts >= 1 && starts <= MAX_STARTS);
    assert(cells >= 1 && cells <= MAX_CELLS);
    Group groups[MAX_CELLS] = {0};
    for (int i = 0; i < cells; i++) {
        int id = read_int();
        assert(id >= 0 && id < cells);
        groups[id].positions[groups[id].count++] = i;
    }
    int repeat_count = 0;
    for (int i = 0; i < cells; i++) {
        if (groups[i].count > 1) {
            groups[repeat_count++] = groups[i];
        }
    }
    int left[MAX_STARTS][MAX_CELLS];
    int right[MAX_STARTS][MAX_CELLS];
    for (int a = 0; a < starts; a++) {
        for (int i = 0; i < cells; i++) {
            left[a][i] = read_int();
            assert(left[a][i] >= 0 && left[a][i] < width);
        }
    }
    for (int b = 0; b < starts; b++) {
        for (int i = 0; i < cells; i++) {
            right[b][i] = read_int();
            assert(right[b][i] >= 0 && right[b][i] < width);
        }
    }
    for (int a = 0; a < starts; a++) {
        uint8_t row[MAX_STARTS];
        for (int b = 0; b < starts; b++) {
            int loss = 0;
            for (int g = 0; g < repeat_count; g++) {
                int p = by_equal_comparisons(left[a], right[b], &groups[g], width);
                assert(p == by_frequency(left[a], right[b], &groups[g], width));
                loss += p;
            }
            row[b] = (uint8_t)loss;
        }
        if (fwrite(row, 1, (size_t)starts, stdout) != (size_t)starts) {
            fputs("Failed to emit loss table\n", stderr);
            exit(1);
        }
    }
}

int main(void) {
    int windows = read_int();
    assert(windows > 0);
    for (int i = 0; i < windows; i++) {
        run_window();
    }
    return fflush(stdout) == EOF;
}
