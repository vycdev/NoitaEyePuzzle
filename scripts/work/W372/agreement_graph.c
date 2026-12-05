/* Finite agreement-run bounds for different first feedback taps. */

#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>

enum { RADIX = 82, LABELS = 83, SOURCE = 29, STATES = LABELS * LABELS };
static const int a_values[] = {1, -1, 3};
static const int b_values[] = {1, -1, 2};
static const int lengths[] = {98, 102, 117, 101, 136, 123, 118, 119, 113};

static int mod(int value) {
    int answer = value % RADIX;
    return answer < 0 ? answer + RADIX : answer;
}

static int fill_domain(int *f, int dk, int da, int db) {
    int count = 0;
    for (int u = 0; u < LABELS; ++u) {
        f[u] = -1;
        for (int p = 0; p < SOURCE; ++p) {
            if (mod(dk + da * p + db * u) == 0) {
                f[u] = p;
                ++count;
                break;
            }
        }
    }
    return count;
}

/* Return the number of edges in a longest path, or -1 for a cyclic graph. */
static int classify(const int *f, int k, int a, int b) {
    int16_t next[STATES];
    int16_t height[STATES] = {0};
    int16_t path[STATES];
    for (int u = 0; u < LABELS; ++u) {
        for (int v = 0; v < LABELS; ++v) {
            int state = u * LABELS + v;
            next[state] = -1;
            if (u == v || f[u] < 0 || f[v] < 0) {
                height[state] = 1;
                continue;
            }
            int r = mod(f[v] + k + a * f[u] + b * u + v * v);
            int w = r + (r >= v);
            if (f[w] >= 0) {
                next[state] = v * LABELS + w;
            }
        }
    }
    int longest = 0;
    for (int state = 0; state < STATES; ++state) {
        if (height[state] != 0) {
            continue;
        }
        int size = 0;
        int terminal = state;
        while (terminal >= 0 && height[terminal] == 0) {
            path[size++] = terminal;
            height[terminal] = -1;
            terminal = next[terminal];
        }
        if (terminal >= 0 && height[terminal] < 0) {
            return -1;
        }
        int tail_height = terminal < 0 ? 0 : height[terminal];
        while (size > 0) {
            height[path[--size]] = ++tail_height;
        }
        if (tail_height - 1 > longest) {
            longest = tail_height - 1;
        }
    }
    return longest;
}

int main(void) {
    puts("k,a,b,k2,a2,b2,support,longest,inventory_bound,run_bound");
    for (int left = 0; left < 3; ++left) {
        int a = a_values[left];
        for (int right = left + 1; right < 3; ++right) {
            int a2 = a_values[right];
            for (int bi = 0; bi < 3; ++bi) {
                int b = b_values[bi];
                for (int bj = 0; bj < 3; ++bj) {
                    int b2 = b_values[bj];
                    for (int dk = 0; dk < RADIX; ++dk) {
                        int f[LABELS];
                        int support = fill_domain(f, dk, a - a2, b - b2);
                        int inventory = LABELS - support - 18;
                        int inventory_bound = inventory > 0 ? (inventory + 1) / 2 : 0;
                        for (int k = 0; k < RADIX; ++k) {
                            int longest = support < 2 ? 0 : classify(f, k, a, b);
                            int run_bound = 0;
                            if (longest >= 0) {
                                for (int i = 0; i < 9; ++i) {
                                    run_bound += lengths[i] / (longest + 4);
                                }
                            }
                            printf("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",
                                   k, a, b, mod(k - dk), a2, b2,
                                   support, longest, inventory_bound, run_bound);
                        }
                    }
                }
            }
        }
    }
    return ferror(stdout) ? EXIT_FAILURE : EXIT_SUCCESS;
}
