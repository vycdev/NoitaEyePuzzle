// W764 stage 1: for every Park-Miller start state sigma = g^k (k in [k0,k1)), count the book entries that the
// quarter test forces to be one-copy letters (both samplers, every pool size m >= 2):
//   entry e is forced if two distinct visits i, j of e have y_i <= y_j, draw u_i > 3/4 and draw u_j < 1/4,
//   where the draw at payload clock t is g^(k+t+1) (state after t+1 steps from sigma).
// Two independent implementations:
//   dir 0 (forward): phases ascending, orbit generated with g, entries scanned by DEScending y with a suffix OR
//                    of low-draw masks, ripple-carry vertical counter;
//   dir 1 (reverse): phases descending, orbit generated with g^-1 from the top, entries scanned by AScending y
//                    with a prefix OR of high-draw masks, per-lane byte counters.
// 64 consecutive phases share one 64-bit word per clock ("packed orbit windows").
// Input (stdin): p g dir k0 k1 thr chunk T n, then for each entry: id c, then c pairs (y t).
// Output (stdout): histogram over Fq = 0..82 of all phases in range, then phases with Fq < thr (cap) as "k sigma Fq".
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <chrono>
using namespace std;
typedef uint64_t U;
// all states < 2^31, so products fit in 64 bits

static U P, G;
static U mulm(U a, U b) { return a * b % P; }
static U powm(U x, U e) { U r = 1; x %= P; while (e) { if (e & 1) r = mulm(r, x); x = mulm(x, x); e >>= 1; } return r; }

struct Visit { int y, t; };
struct Entry { int id; vector<Visit> v; vector<int> gstart; };

static inline U extract(const vector<U> &a, long pos) {
    long j = pos >> 6; int r = pos & 63;
    return r ? (a[j] >> r) | (a[j + 1] << (64 - r)) : a[j];
}

int main() {
    int dir, thr, T, n; long long k0, k1, chunk;
    if (scanf("%llu %llu %d %lld %lld %d %lld %d %d", (unsigned long long *)&P, (unsigned long long *)&G, &dir,
              &k0, &k1, &thr, &chunk, &T, &n) != 9) return 2;
    vector<Entry> E(n);
    for (auto &e : E) {
        int c; if (scanf("%d %d", &e.id, &c) != 2) return 3;
        e.v.resize(c);
        for (auto &x : e.v) if (scanf("%d %d", &x.y, &x.t) != 2) return 4;
        for (auto &x : e.v) if (x.t < 0 || x.t >= T) return 5;
        if (dir == 0) sort(e.v.begin(), e.v.end(), [](const Visit &a, const Visit &b) { return a.y > b.y; });
        else sort(e.v.begin(), e.v.end(), [](const Visit &a, const Visit &b) { return a.y < b.y; });
        for (int i = 0; i < c; i++) if (i == 0 || e.v[i].y != e.v[i - 1].y) e.gstart.push_back(i);
        e.gstart.push_back(c);
    }
    if (chunk % 64) return 6;
    const U Q1 = P, Q3 = 3 * P;  // 4s < P  (u < 1/4) ; 4s > 3P (u > 3/4)
    vector<unsigned long long> hist(84, 0);
    vector<long long> keepk; vector<int> keepc;
    const size_t CAP = 2000000;
    long long overflow = 0;
    long nbits = chunk + T + 128;
    long nw = nbits / 64 + 2;
    vector<U> Hb(nw), Lb(nw);
    vector<U> Ht(T), Lt(T);
    auto t0 = chrono::steady_clock::now();
    U ginv = powm(G, P - 2);
    // record one 64-phase block
    auto record = [&](long long base, const int *cnt, U valid) {
        for (int j = 0; j < 64; j++) if (valid >> j & 1) {
            int c = cnt[j];
            hist[c]++;
            if (c < thr) {
                if (keepk.size() < CAP) { keepk.push_back(base + j); keepc.push_back(c); } else overflow++;
            }
        }
    };
    if (dir == 0) {
        U s = powm(G, (U)(k0 + 1));  // orbit index k0+1
        for (long long c0 = k0; c0 < k1; c0 += chunk) {
            long long cl = min<long long>(chunk, k1 - c0);
            fill(Hb.begin(), Hb.end(), 0); fill(Lb.begin(), Lb.end(), 0);
            U snext = 0;
            for (long i = 0; i < nbits; i++) {  // bit i <-> orbit index c0+1+i
                if (i == chunk) snext = s;
                U h = (4 * s > Q3), l = (4 * s < Q1);
                Hb[i >> 6] |= h << (i & 63);
                Lb[i >> 6] |= l << (i & 63);
                s = mulm(s, G);
            }
            s = snext;
            for (long long w = 0; w < cl; w += 64) {
                for (int t = 0; t < T; t++) { Ht[t] = extract(Hb, w + t); Lt[t] = extract(Lb, w + t); }
                U plane[7] = {0, 0, 0, 0, 0, 0, 0};
                for (auto &e : E) {
                    U lsuf = 0, forced = 0;
                    for (size_t gi = 0; gi + 1 < e.gstart.size(); gi++) {
                        int a = e.gstart[gi], b = e.gstart[gi + 1];
                        for (int i = a; i < b; i++) lsuf |= Lt[e.v[i].t];
                        for (int i = a; i < b; i++) forced |= Ht[e.v[i].t] & lsuf;
                    }
                    U carry = forced;
                    for (int k = 0; k < 7 && carry; k++) { U sv = plane[k]; plane[k] ^= carry; carry &= sv; }
                }
                int cnt[64];
                for (int j = 0; j < 64; j++) {
                    int c = 0;
                    for (int k = 0; k < 7; k++) c |= (int)((plane[k] >> j) & 1) << k;
                    cnt[j] = c;
                }
                long long rem = cl - w;
                U valid = rem >= 64 ? ~0ULL : ((1ULL << rem) - 1);
                record(c0 + w, cnt, valid);
            }
        }
    } else {
        // chunks [c1-cl, c1) from the top down; bit i <-> orbit index (c1-cl)+1+i; generate from i = nbits-1 down
        long long c1 = k1;
        long long cl = min<long long>(chunk, k1 - k0);
        U s = powm(G, (U)((c1 - cl) + 1 + nbits - 1));
        while (c1 > k0) {
            cl = min<long long>(chunk, c1 - k0);
            long long lo = c1 - cl;
            fill(Hb.begin(), Hb.end(), 0); fill(Lb.begin(), Lb.end(), 0);
            // next chunk has lo' = lo - cl' ; its top orbit index = lo' + 1 + nbits - 1 = lo - cl' + nbits
            long long cln = min<long long>(chunk, lo - k0);
            long nexti = (long)(nbits - cln - 1);  // position in this chunk's array of next top (if >= 0)
            U snext = 0;
            for (long i = nbits - 1; i >= 0; i--) {
                if (i == nexti) snext = s;
                U h = (4 * s > Q3), l = (4 * s < Q1);
                Hb[i >> 6] |= h << (i & 63);
                Lb[i >> 6] |= l << (i & 63);
                s = mulm(s, ginv);
            }
            if (cln > 0 && nexti < 0) { // only when chunk is tiny relative to nbits; recompute directly
                snext = powm(G, (U)(lo - cln + nbits));
            }
            s = snext;
            long long wlast = ((cl - 1) / 64) * 64;
            for (long long w = wlast; w >= 0; w -= 64) {
                for (int t = 0; t < T; t++) { Ht[t] = extract(Hb, w + t); Lt[t] = extract(Lb, w + t); }
                unsigned char cnt8[64] = {0};
                for (auto &e : E) {
                    U hpre = 0, forced = 0;
                    for (size_t gi = 0; gi + 1 < e.gstart.size(); gi++) {
                        int a = e.gstart[gi], b = e.gstart[gi + 1];
                        for (int i = a; i < b; i++) hpre |= Ht[e.v[i].t];
                        for (int i = a; i < b; i++) forced |= Lt[e.v[i].t] & hpre;
                    }
                    while (forced) { int j = __builtin_ctzll(forced); cnt8[j]++; forced &= forced - 1; }
                }
                int cnt[64];
                for (int j = 0; j < 64; j++) cnt[j] = cnt8[j];
                long long rem = cl - w;
                U valid = rem >= 64 ? ~0ULL : ((1ULL << rem) - 1);
                record(lo + w, cnt, valid);
            }
            c1 = lo;
        }
    }
    double secs = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    printf("HIST");
    for (int c = 0; c <= 82; c++) printf(" %llu", hist[c]);
    printf("\nKEPT %zu OVERFLOW %lld SECS %.3f\n", keepk.size(), overflow, secs);
    // sort kept by k for a direction-independent listing
    vector<size_t> idx(keepk.size());
    for (size_t i = 0; i < idx.size(); i++) idx[i] = i;
    sort(idx.begin(), idx.end(), [&](size_t a, size_t b) { return keepk[a] < keepk[b]; });
    for (size_t i : idx) printf("%lld %llu %d\n", keepk[i], (unsigned long long)powm(G, (U)keepk[i]), keepc[i]);
    return 0;
}
