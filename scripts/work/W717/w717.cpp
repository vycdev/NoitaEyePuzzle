// W717 independent engine: physical deck arrays, own Park-Miller generator, direct rank comparison.
// Usage: w717 dirs.bin packet.txt out.bin [limit]
// packet.txt: 9 lines of space-separated values (c0 first).
// out: for each cell (16, same order as menu_b.CELLS) and each directory: kind, panel, c, cnt, lead1, eq1, lead2, eq2.
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>
#include <string>
#include <fstream>
#include <sstream>
using namespace std;
typedef unsigned char u8;
static const int64_t PM = 2147483647, MUL = 16807, SEED = 234899046;

struct Mat { u8 base[83]; u8 rows[83][83]; };

static Mat make(int stop) {
    Mat m; int64_t s = SEED; u8 d[83];
    for (int i = 0; i < 83; i++) d[i] = (u8)i;
    for (int i = 82; i > 82 - stop; i--) {
        s = s * MUL % PM; int64_t j = (i * s + PM / 2) / PM; u8 t = d[i]; d[i] = d[j]; d[j] = (u8)t;
    }
    memcpy(m.base, d, 83);
    for (int h = 0; h < 83; h++) {
        u8 a[82]; for (int k = 0; k < 82; k++) a[k] = (u8)(k + 1);
        for (int i = 81; i > 0; i--) {
            s = s * MUL % PM; int64_t j = (i * s + PM / 2) / PM; u8 t = a[i]; a[i] = a[j]; a[j] = t;
        }
        m.rows[h][0] = 0; memcpy(m.rows[h] + 1, a, 82);
    }
    return m;
}

int main(int argc, char** argv) {
    if (argc < 4) return 2;
    FILE* f = fopen(argv[1], "rb"); fseek(f, 0, SEEK_END); long sz = ftell(f); fseek(f, 0, SEEK_SET);
    long N = sz / 83; vector<u8> perms(sz); if (fread(perms.data(), 1, sz, f) != (size_t)sz) return 3; fclose(f);
    if (argc > 4) { long lim = atol(argv[4]); if (lim < N) N = lim; }
    vector<vector<u8>> msgs; { ifstream in(argv[2]); string line;
        while (getline(in, line)) { if (line.empty()) continue; istringstream ss(line); int v; vector<u8> m; while (ss >> v) m.push_back((u8)v); msgs.push_back(m);} }
    if (msgs.size() != 9) return 4;
    Mat mats[2] = { make(9), make(82) };
    const char* assigns[2] = {"label", "deck"};
    vector<u8> out((size_t)16 * N * 8, 0);
    int ci = 0;
    for (int a = 0; a < 2; a++) for (int si = 0; si < 2; si++) for (int o = 0; o < 2; o++) for (int st = 0; st < 2; st++, ci++) {
        const Mat& M = mats[si]; int start = st ? 3 : 1; bool gather = (o == 0);
        u8 init[83]; memcpy(init, M.base, 83);
        if (start == 3) { int r = 0; while (init[r] != 5) r++; u8 t = init[0]; init[0] = init[r]; init[r] = t; }
        for (long n = 0; n < N; n++) {
            const u8* P = &perms[(size_t)n * 83]; u8 cr[83];
            for (int i = 0; i < 83; i++) { int card = a == 0 ? P[i] : M.base[P[i]]; cr[card] = (u8)i; }
            u8* o8 = &out[((size_t)ci * N + n) * 8];
            // width test
            bool seen[83] = {false}; int cnt = 0; int kind = 0, pan = 255, cc = 255;
            u8 deck[83], tmp[83];
            for (int i = 0; i < 9 && kind == 0; i++) {
                memcpy(deck, init, 83); const vector<u8>& m = msgs[i];
                for (size_t t = start; t < m.size(); t++) {
                    u8 g = m[t]; int r = 0; while (deck[r] != g) r++;
                    if (r == 0) { kind = 1; pan = i; cc = (int)t; break; }
                    if (!seen[r]) { if (cnt == 37) { kind = 2; pan = i; cc = (int)t; cnt = 38; break; } seen[r] = true; cnt++; }
                    memmove(deck + 1, deck, r); deck[0] = g;
                    const u8* q = M.rows[cr[g]];
                    if (gather) { for (int k = 0; k < 83; k++) tmp[k] = deck[q[k]]; }
                    else { for (int k = 0; k < 83; k++) tmp[q[k]] = deck[k]; }
                    memcpy(deck, tmp, 83);
                }
            }
            o8[0] = (u8)kind; o8[1] = (u8)pan; o8[2] = (u8)cc; o8[3] = (u8)cnt;
            // rejoin: ranks of E1 and W1 through c49, top reads before c37 -> 255
            int rk[2][50]; bool bad = false;
            for (int w = 0; w < 2; w++) {
                memcpy(deck, init, 83); const vector<u8>& m = msgs[w];
                for (int t = start; t < 50; t++) {
                    u8 g = m[t]; int r = 0; while (deck[r] != g) r++;
                    rk[w][t] = r; if (r == 0 && t < 37) bad = true;
                    memmove(deck + 1, deck, r); deck[0] = g;
                    const u8* q = M.rows[cr[g]];
                    if (gather) { for (int k = 0; k < 83; k++) tmp[k] = deck[q[k]]; }
                    else { for (int k = 0; k < 83; k++) tmp[q[k]] = deck[k]; }
                    memcpy(deck, tmp, 83);
                }
            }
            int wins[2][2] = {{29, 32}, {37, 49}};
            for (int k = 0; k < 2; k++) {
                int lead = 0, eq = 0; bool run = true;
                for (int c = wins[k][0]; c <= wins[k][1]; c++) { bool e = rk[0][c] == rk[1][c]; eq += e; if (run && e) lead++; else run = false; }
                o8[4 + 2 * k] = bad ? 255 : (u8)lead; o8[5 + 2 * k] = bad ? 255 : (u8)eq;
            }
        }
        fprintf(stderr, "cell %d %s stop%d %s c%d done\n", ci, assigns[a], si ? 82 : 9, gather ? "gather" : "scatter", start);
    }
    FILE* g = fopen(argv[3], "wb"); fwrite(out.data(), 1, out.size(), g); fclose(g);
    return 0;
}
