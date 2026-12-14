// W756 Knuth random-probe size estimate of implementation 1's tree (informational only). Based on (depth first, most-constrained variable first).
// Model: y_0 = Q[r0][C(j_0)], y_t = Q[(pi(j_{t-1}) + k[t]) mod A][C(j_t)].
// Input D[r][y] = letter decoded from row r (0..A, A = sentinel) or -1. Unknowns: r0 in 0..A, pi a bijection
// letters -> 0..A-1, digits k[t] (arm S: supplied tape; arm F: free, k[1] = 0 gauge).
// Output per case: tag status(EMPTY/FOUND/CAP) extensions branch_nodes maxdepth_clock [witness].
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <chrono>
#include <functional>
#include <algorithm>
#include <cmath>
using namespace std;

static int A, N, ARM, NP;
static vector<vector<int>> D;     // (A+1) x N
static vector<int> TAPE;
static vector<vector<int>> Y;     // per panel
static int MAXLEN;
static long long CAP = 5000000, ext = 0, nodes = 0;
static double TLIM = 1500.0;
static chrono::steady_clock::time_point T0;
static bool capped = false;
static int bestclock = 0;          // deepest minimum panel position reached

struct St {
    signed char L[40];
    unsigned long long used;
    signed char K[256];
    short pos[16];
    signed char cur[16];
};
static St wit; static int witr0 = -1;
static double W = 1.0, EST = 0.0; static unsigned long long RS = 756;
static inline unsigned rnd() { RS ^= RS << 13; RS ^= RS >> 7; RS ^= RS << 17; return (unsigned)(RS >> 11); }

static inline bool active(const St& s, int p) { return s.pos[p] < (int)Y[p].size(); }

// advance every panel as far as known variables allow; false on illegal symbol
static bool propagate(St& s) {
    for (int p = 0; p < NP; ++p) {
        while (s.pos[p] < (int)Y[p].size()) {
            int t = s.pos[p];
            int l = s.L[s.cur[p]];
            int k = s.K[t];
            if (l < 0 || k < 0) break;
            int nj = D[(l + k) % A][Y[p][t]];
            if (nj < 0) return false;
            s.cur[p] = nj; s.pos[p] = t + 1;
        }
    }
    return true;
}

// simulate one panel tentatively (without modifying s) under an extra assignment; false if illegal
static bool simulate(const St& s, int p, int varLetter, int uval, int varClock, int kval) {
    int pos = s.pos[p], cur = s.cur[p];
    while (pos < (int)Y[p].size()) {
        int l = (cur == varLetter) ? uval : s.L[cur];
        int k = (pos == varClock) ? kval : s.K[pos];
        if (l < 0 || k < 0) break;
        int nj = D[(l + k) % A][Y[p][pos]];
        if (nj < 0) return false;
        cur = nj; ++pos;
        // a letter reached that equals varLetter keeps using uval: handled by the comparison above
    }
    return true;
}

static int minpos(const St& s) {
    int m = 1 << 30;
    for (int p = 0; p < NP; ++p) if (active(s, p)) m = min(m, (int)s.pos[p]);
    return m == (1 << 30) ? MAXLEN : m;
}

static bool matching_ok(const vector<unsigned long long>& doms) {
    // Hall check by augmenting paths: each label var needs a distinct label
    int n = doms.size();
    vector<int> owner(A, -1);
    for (int v = 0; v < n; ++v) {
        vector<char> seen(A, 0);
        // iterative DFS augment
        function<bool(int)> aug = [&](int x) -> bool {
            for (int u = 0; u < A; ++u) if ((doms[x] >> u) & 1ULL) {
                if (seen[u]) continue; seen[u] = 1;
                if (owner[u] < 0 || aug(owner[u])) { owner[u] = x; return true; }
            }
            return false;
        };
        if (!aug(v)) return false;
    }
    return true;
}

static int search(St s, int depth);

static int assign_and_search(const St& s, bool isLetter, int var, int val, int depth) {
    if (++ext > CAP) { capped = true; return 2; }
    if ((ext & 4095) == 0) {
        double el = chrono::duration<double>(chrono::steady_clock::now() - T0).count();
        if (el > TLIM) { capped = true; return 2; }
    }
    St t = s;
    if (isLetter) { t.L[var] = val; t.used |= 1ULL << val; }
    else t.K[var] = val;
    return search(t, depth + 1);
}

// returns 0 empty, 1 found, 2 capped
static int search(St s, int depth) {
    for (;;) {
        if (!propagate(s)) return 0;
        int mp = minpos(s); if (mp > bestclock) bestclock = mp;
        bool any = false;
        for (int p = 0; p < NP; ++p) if (active(s, p)) any = true;
        if (!any) { wit = s; return 1; }
        // blocking variables
        vector<int> lv, kv;
        bool needL[40] = {0};
        static bool needK[256]; memset(needK, 0, sizeof(needK));
        for (int p = 0; p < NP; ++p) if (active(s, p)) {
            int j = s.cur[p];
            if (s.L[j] < 0) { if (!needL[j]) { needL[j] = 1; lv.push_back(j); } }
            else if (s.K[s.pos[p]] < 0) { int t = s.pos[p]; if (!needK[t]) { needK[t] = 1; kv.push_back(t); } }
        }
        // domains
        int bestSize = 1 << 30, bestVar = -1; bool bestIsL = true; unsigned long long bestDom = 0; int bestBlock = 0;
        vector<unsigned long long> ldoms;
        for (int j : lv) {
            unsigned long long dom = 0; int blk = 0;
            for (int p = 0; p < NP; ++p) if (active(s, p) && s.cur[p] == j) ++blk;
            for (int u = 0; u < A; ++u) {
                if ((s.used >> u) & 1ULL) continue;
                bool ok = true;
                for (int p = 0; p < NP && ok; ++p) if (active(s, p) && s.cur[p] == j) ok = simulate(s, p, j, u, -1, -1);
                if (ok) dom |= 1ULL << u;
            }
            ldoms.push_back(dom);
            int sz = __builtin_popcountll(dom);
            if (sz < bestSize || (sz == bestSize && blk > bestBlock)) { bestSize = sz; bestVar = j; bestIsL = true; bestDom = dom; bestBlock = blk; }
        }
        for (int t : kv) {
            unsigned long long dom = 0; int blk = 0;
            for (int p = 0; p < NP; ++p) if (active(s, p) && s.pos[p] == t && s.L[s.cur[p]] >= 0) ++blk;
            for (int k = 0; k < A; ++k) {
                bool ok = true;
                for (int p = 0; p < NP && ok; ++p)
                    if (active(s, p) && s.pos[p] == t && s.L[s.cur[p]] >= 0) ok = simulate(s, p, -1, -1, t, k);
                if (ok) dom |= 1ULL << k;
            }
            int sz = __builtin_popcountll(dom);
            if (sz < bestSize || (sz == bestSize && blk > bestBlock)) { bestSize = sz; bestVar = t; bestIsL = false; bestDom = dom; bestBlock = blk; }
        }
        if (bestSize == 0) return 0;
        if (!ldoms.empty() && !matching_ok(ldoms)) return 0;
        if (bestSize == 1) {
            EST += W;
            int v = __builtin_ctzll(bestDom);
            if (bestIsL) { s.L[bestVar] = v; s.used |= 1ULL << v; } else s.K[bestVar] = v;
            continue;
        }
        int vals[64], nv = 0;
        for (int v = 0; v < A; ++v) if ((bestDom >> v) & 1ULL) vals[nv++] = v;
        W *= nv; EST += W;
        int v = vals[rnd() % nv];
        St t = s;
        if (bestIsL) { t.L[bestVar] = v; t.used |= 1ULL << v; } else t.K[bestVar] = v;
        return search(t, depth + 1);
    }
}

int main(int argc, char** argv) {
    if (argc > 1) CAP = atoll(argv[1]);
    if (argc > 2) TLIM = atof(argv[2]);
    char tag[256];
    while (scanf("%255s %d %d %d %d", tag, &A, &N, &ARM, &NP) == 5) {
        D.assign(A + 1, vector<int>(N));
        for (int r = 0; r <= A; ++r) for (int y = 0; y < N; ++y) scanf("%d", &D[r][y]);
        int tl; scanf("%d", &tl); TAPE.assign(tl, 0); for (int i = 0; i < tl; ++i) scanf("%d", &TAPE[i]);
        Y.assign(NP, {}); MAXLEN = 0;
        for (int p = 0; p < NP; ++p) { int n; scanf("%d", &n); Y[p].resize(n); for (int i = 0; i < n; ++i) scanf("%d", &Y[p][i]); MAXLEN = max(MAXLEN, n); }
        int npre; scanf("%d", &npre); vector<pair<int,int>> pre(npre);
        for (auto& q : pre) scanf("%d %d", &q.first, &q.second);
        ext = 0; nodes = 0; capped = false; bestclock = 0; witr0 = -1;
        T0 = chrono::steady_clock::now();
        int probes = argc > 3 ? atoi(argv[3]) : 1000;
        vector<St> roots;
        for (int r0 = 0; r0 <= A; ++r0) {
            St s; memset(&s, -1, sizeof(s)); s.used = 0;
            for (int t = 0; t < 256; ++t) s.K[t] = -1;
            if (ARM == 1) { for (int t = 1; t < tl && t < 256; ++t) s.K[t] = TAPE[t]; }
            else if (pre.empty()) s.K[1] = 0;
            for (auto& q : pre) { s.L[q.first] = q.second; s.used |= 1ULL << q.second; }
            bool ok = true;
            for (int p = 0; p < NP; ++p) {
                s.pos[p] = 0; s.cur[p] = 0;
                if (Y[p].empty()) continue;
                int j = D[r0][Y[p][0]];
                if (j < 0) { ok = false; break; }
                s.cur[p] = j; s.pos[p] = 1;
            }
            if (ok) roots.push_back(s);
        }
        double sum = 0, sumsq = 0; int deepest = 0;
        for (int i = 0; i < probes && !roots.empty(); ++i) {
            W = roots.size(); EST = W; bestclock = 0;
            search(roots[rnd() % roots.size()], 0);
            sum += EST; sumsq += EST * EST; deepest = max(deepest, bestclock);
        }
        double mean = probes ? sum / probes : 0, sd = probes ? sqrt(max(0.0, sumsq / probes - mean * mean)) : 0;
        printf("%s roots=%zu probes=%d est_nodes=%.3e sd=%.3e deepest_probe_clock=%d\n", tag, roots.size(), probes, mean, sd, deepest);
        fflush(stdout);
        continue;
    }
    return 0;
}
