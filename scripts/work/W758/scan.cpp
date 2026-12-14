// W758 implementation 1: restore-the-pack swap-pop draws, union conflict graph per setting.
// Input on stdin (whitespace separated):
//   N  nw w_1..w_nw  maxbranch
//   npan  then per panel: bar(-1 none) len g_1..g_len
//   nblocks then per block: B_0..B_{N-1} state law(0=R,1=F) d0 d1
// For every delay d in [d0,d1) all panels reset to state advanced d calls.
// Output per setting: blk d clique khi klo r_1..r_nw ov ohi olo gfp ofp branches
//   r: N = clique > w, n = exhaustive search no, Y = coloring found, U = cap.
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <vector>
#include <map>
#include <algorithm>
using namespace std;
typedef unsigned long long u64;
static const u64 P = 2147483647ULL;
struct M128 { u64 lo = 0, hi = 0; };
static inline void setb(M128 &m, int b) { if (b < 64) m.lo |= 1ULL << b; else m.hi |= 1ULL << (b - 64); }
static inline bool getb(const M128 &m, int b) { return b < 64 ? (m.lo >> b) & 1 : (m.hi >> (b - 64)) & 1; }
static inline int pc(const M128 &m) { return __builtin_popcountll(m.lo) + __builtin_popcountll(m.hi); }
static int N, NW, W[8];
static long long MAXB;

struct Node { int g, bar, parent, panel, depth; };
static vector<Node> nodes;

static u64 fnv(const vector<M128> &v) {
    u64 h = 0xcbf29ce484222325ULL;
    for (auto &m : v) for (int part = 0; part < 2; part++) {
        u64 w = part ? m.hi : m.lo;
        for (int k = 0; k < 8; k++) { h ^= (w >> (8 * k)) & 0xff; h *= 0x100000001b3ULL; }
    }
    return h;
}

// ---- greedy clique: delete vertex missing most edges until complete
static M128 greedy(const vector<M128> &adj) {
    M128 R; for (int v = 0; v < N; v++) setb(R, v);
    int left = N;
    while (left > 1) {
        int worst = 0, wv = -1;
        for (int v = 0; v < N; v++) if (getb(R, v)) {
            M128 a; a.lo = adj[v].lo & R.lo; a.hi = adj[v].hi & R.hi;
            int miss = left - 1 - pc(a) + (getb(a, v) ? 1 : 0);
            if (miss > worst) { worst = miss; wv = v; }
        }
        if (worst == 0) break;
        if (wv < 64) R.lo &= ~(1ULL << wv); else R.hi &= ~(1ULL << (wv - 64));
        left--;
    }
    return R;
}

// ---- exact DSATUR k-colouring with branch cap
static const vector<M128> *GA; static int K; static long long br; static bool capped;
static vector<int> col;
static bool dsat(int done) {
    if (done == N) return true;
    if (++br > MAXB) { capped = true; return false; }
    int bv = -1, bs = -1, bd = -1; M128 bused;
    for (int v = 0; v < N; v++) if (col[v] < 0) {
        M128 used; int deg = 0;
        for (int u = 0; u < N; u++) if (getb((*GA)[v], u)) { deg++; if (col[u] >= 0) setb(used, col[u]); }
        int s = pc(used);
        if (s > bs || (s == bs && deg > bd)) { bs = s; bd = deg; bv = v; bused = used; }
    }
    int maxc = -1; for (int v = 0; v < N; v++) maxc = max(maxc, col[v]);
    for (int c = 0; c <= min(maxc + 1, K - 1); c++) if (!getb(bused, c)) {
        col[bv] = c;
        if (dsat(done + 1)) return true;
        col[bv] = -1;
        if (capped) return false;
    }
    return false;
}

int main() {
    if (scanf("%d %d", &N, &NW) != 2) return 1;
    for (int i = 0; i < NW; i++) scanf("%d", &W[i]);
    scanf("%lld", &MAXB);
    int npan; scanf("%d", &npan);
    map<pair<int, pair<int,int>>, int> key; // (parent or -2-bar, (g)) -> node
    for (int p = 0; p < npan; p++) {
        int bar, len; scanf("%d %d", &bar, &len);
        int parent = -1;
        for (int i = 0; i < len; i++) {
            int g; scanf("%d", &g);
            int b = (i == 0) ? bar : nodes[parent].g;
            if (g == b) { fprintf(stderr, "double\n"); return 2; }
            auto k = make_pair(parent, make_pair(b, g));
            auto it = key.find(k);
            if (it == key.end()) {
                nodes.push_back({g, b, parent, p, i});
                key[k] = (int)nodes.size() - 1;
                parent = (int)nodes.size() - 1;
            } else parent = it->second;
        }
    }
    int nb; scanf("%d", &nb);
    vector<u64> post(nodes.size());
    vector<unsigned char> B(N), cards(N);
    for (int blk = 0; blk < nb; blk++) {
        for (int i = 0; i < N; i++) { int x; scanf("%d", &x); B[i] = (unsigned char)x; }
        u64 st; int law; long long d0, d1; scanf("%llu %d %lld %lld", &st, &law, &d0, &d1);
        for (long long t = 0; t < d0; t++) st = st * 16807ULL % P;
        for (long long d = d0; d < d1; d++, st = st * 16807ULL % P) {
            vector<M128> adj(N), best(N);
            vector<int> bsz(N, -1), bpan(N, 0), bdep(N, 0);
            for (size_t ni = 0; ni < nodes.size(); ni++) {
                const Node &nd = nodes[ni];
                u64 s = nd.parent < 0 ? st : post[nd.parent];
                memcpy(cards.data(), B.data(), N);
                int m = N; M128 sk;
                while (true) {
                    s = s * 16807ULL % P;
                    int j = law == 0 ? (int)(((u64)(m - 1) * s + (P >> 1)) / P) : (int)(((u64)m * s) / P);
                    int c = cards[j];
                    if (c == nd.g) break;
                    if (c != nd.bar) setb(sk, c);
                    cards[j] = cards[m - 1]; m--;
                    if (m == 0) { fprintf(stderr, "exhausted\n"); return 3; }
                }
                post[ni] = s;
                adj[nd.g].lo |= sk.lo; adj[nd.g].hi |= sk.hi;
                int sz = pc(sk);
                if (sz > bsz[nd.g] || (sz == bsz[nd.g] && (nd.panel < bpan[nd.g] || (nd.panel == bpan[nd.g] && nd.depth < bdep[nd.g])))) {
                    bsz[nd.g] = sz; bpan[nd.g] = nd.panel; bdep[nd.g] = nd.depth; best[nd.g] = sk;
                }
            }
            // symmetrize
            vector<M128> sym = adj;
            for (int x = 0; x < N; x++) for (int y = 0; y < N; y++) if (getb(adj[x], y)) setb(sym[y], x);
            M128 kq = greedy(sym);
            int ks = pc(kq);
            char res[8]; long long tot = 0;
            for (int w = 0; w < NW; w++) {
                if (ks > W[w]) { res[w] = 'N'; continue; }
                K = W[w]; br = 0; capped = false; GA = &sym; col.assign(N, -1);
                int c = 0; for (int v = 0; v < N; v++) if (getb(kq, v)) col[v] = c++;
                bool ok = dsat(ks);
                tot += br;
                res[w] = ok ? 'Y' : (capped ? 'U' : 'n');
            }
            // overlap: one event per emitted label, conflict iff y in S_x or x in S_y
            vector<M128> ev(N);
            for (int x = 0; x < N; x++) if (bsz[x] >= 0)
                for (int y = 0; y < N; y++) if (y != x && bsz[y] >= 0 && (getb(best[x], y) || getb(best[y], x))) setb(ev[x], y);
            // restrict to emitted labels: non-emitted vertices are isolated -> greedy deletes them
            M128 oq = greedy(ev);
            int os = pc(oq);
            if (os == 1) { // greedy on isolated vertices could return a non-emitted vertex
                os = 0; oq = M128();
            }
            u64 gf = fnv(sym), of = fnv(best);
            printf("%d %lld %d %llx %llx", blk, d, ks, kq.hi, kq.lo);
            for (int w = 0; w < NW; w++) printf(" %c", res[w]);
            printf(" %d %llx %llx %llx %llx %lld\n", os, oq.hi, oq.lo, gf, of, tot);
        }
    }
    return 0;
}
