// W758 implementation 2 (independent): Schrage generator, double-precision rounding draw,
// physical slot tracking, each panel replayed from its reset with no shared-prefix trie,
// boolean adjacency matrix. Reads the same packet on stdin and impl-1 output file (argv[1]).
// Verifies per setting: graph fingerprint, overlap-selection fingerprint, every edge of the
// impl-1 clique certificate, pairwise conflicts of the impl-1 overlap certificate (own events).
#include <cstdio>
#include <cstdint>
#include <cmath>
#include <vector>
#include <string>
using namespace std;
typedef long long ll; typedef unsigned long long u64;
static const ll PM = 2147483647LL, AM = 16807, QM = 127773, RM = 2836;
static inline ll nxt(ll s) { ll h = s / QM, l = s % QM; ll t = AM * l - RM * h; return t > 0 ? t : t + PM; }
static inline int drawj(int m, ll s, int law) {
    double x = (double)s / (double)PM;
    if (law == 0) return (int)floor((m - 1) * x + 0.5);
    return (int)floor(m * x);
}
int main(int argc, char **argv) {
    int N, NW; scanf("%d %d", &N, &NW);
    for (int i = 0; i < NW; i++) { int w; scanf("%d", &w); }
    ll maxb; scanf("%lld", &maxb);
    int np; scanf("%d", &np);
    vector<int> bar0(np); vector<vector<int>> gl(np);
    for (int p = 0; p < np; p++) { int len; scanf("%d %d", &bar0[p], &len); gl[p].resize(len); for (auto &g : gl[p]) scanf("%d", &g); }
    int nb; scanf("%d", &nb);
    FILE *in = fopen(argv[1], "r");
    ll nset = 0, gfp_ok = 0, ofp_ok = 0, cl_ok = 0, ov_ok = 0, ov_claim = 0;
    ll hist38 = 0, ovhist38 = 0;
    vector<int> B(N);
    for (int blk = 0; blk < nb; blk++) {
        for (int i = 0; i < N; i++) scanf("%d", &B[i]);
        ll st; int law; ll d0, d1; scanf("%lld %d %lld %lld", &st, &law, &d0, &d1);
        ll s0 = st; for (ll t = 0; t < d0; t++) s0 = nxt(s0);
        for (ll d = d0; d < d1; d++, s0 = nxt(s0)) {
            vector<vector<char>> A(N, vector<char>(N, 0));
            vector<vector<char>> best(N, vector<char>(N, 0)); vector<int> bsz(N, -1);
            for (int p = 0; p < np; p++) {
                ll s = s0; int bar = bar0[p];
                for (size_t i = 0; i < gl[p].size(); i++) {
                    int x = gl[p][i];
                    vector<int> slots(N); for (int k = 0; k < N; k++) slots[k] = k; // slot -> B index
                    vector<char> sk(N, 0); int cnt = 0;
                    for (int m = N; m >= 1; m--) {
                        s = nxt(s);
                        int j = drawj(m, s, law);
                        int c = B[slots[j]];
                        if (c == x) break;
                        if (c != bar && !sk[c]) { sk[c] = 1; cnt++; }
                        slots[j] = slots[m - 1];
                        if (m == 1) { fprintf(stderr, "exhausted\n"); return 3; }
                    }
                    for (int y = 0; y < N; y++) if (sk[y]) { A[x][y] = 1; A[y][x] = 1; }
                    if (cnt > bsz[x]) { bsz[x] = cnt; best[x] = sk; }
                    bar = x;
                }
            }
            // fingerprints as in impl 1 (rows as two 64-bit words)
            auto fnvrows = [&](const vector<vector<char>> &M) {
                u64 h = 0xcbf29ce484222325ULL;
                for (int v = 0; v < N; v++) for (int part = 0; part < 2; part++) {
                    u64 w = 0; for (int b = 0; b < 64; b++) { int u = part * 64 + b; if (u < N && M[v][u]) w |= 1ULL << b; }
                    for (int k = 0; k < 8; k++) { h ^= (w >> (8 * k)) & 0xff; h *= 0x100000001b3ULL; }
                }
                return h;
            };
            u64 gf = fnvrows(A), of = fnvrows(best);
            char line[4096];
            if (!fgets(line, sizeof line, in)) { fprintf(stderr, "short\n"); return 4; }
            // parse impl-1 line
            int b1; ll dd; int ks; u64 khi, klo; char r[8][4]; int os; u64 ohi, olo, g1, o1; ll br;
            int off = 0, used;
            sscanf(line, "%d %lld %d %llx %llx%n", &b1, &dd, &ks, &khi, &klo, &used); off = used;
            for (int w = 0; w < NW; w++) { sscanf(line + off, "%3s%n", r[w], &used); off += used; }
            sscanf(line + off, "%d %llx %llx %llx %llx %lld", &os, &ohi, &olo, &g1, &o1, &br);
            if (b1 != blk || dd != d) { fprintf(stderr, "misaligned\n"); return 5; }
            nset++;
            gfp_ok += (g1 == gf); ofp_ok += (o1 == of);
            vector<int> K; for (int v = 0; v < N; v++) if (v < 64 ? (klo >> v) & 1 : (khi >> (v - 64)) & 1) K.push_back(v);
            bool ok = (int)K.size() == ks;
            for (size_t a = 0; a < K.size() && ok; a++) for (size_t c = a + 1; c < K.size(); c++) if (!A[K[a]][K[c]]) { ok = false; break; }
            cl_ok += ok; hist38 += ok && ks >= 38;
            vector<int> O; for (int v = 0; v < N; v++) if (v < 64 ? (olo >> v) & 1 : (ohi >> (v - 64)) & 1) O.push_back(v);
            bool ook = (int)O.size() == os;
            for (int v : O) if (bsz[v] < 0) ook = false;
            for (size_t a = 0; a < O.size() && ook; a++) for (size_t c = a + 1; c < O.size(); c++) {
                int x = O[a], y = O[c];
                if (!(best[x][y] || best[y][x])) { ook = false; break; }
            }
            ov_ok += ook; ovhist38 += ook && os >= 38; ov_claim += os >= 38;
        }
    }
    printf("settings %lld gfp_ok %lld ofp_ok %lld clique_ok %lld clique38_ok %lld ov_ok %lld ov38_ok %lld ov38_claimed %lld\n",
           nset, gfp_ok, ofp_ok, cl_ok, hist38, ov_ok, ovhist38, ov_claim);
    return 0;
}
