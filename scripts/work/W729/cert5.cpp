// W729 solver cert5: same inference and certificate format as W706 cert3 (unit propagation + failed-value
// probing to a fixpoint on blocked readers; skeleton "B r c" / "K k" / "X" in preorder), faster:
//  - lazy transport: each panel keeps committed positions pos[label] plus a short list of pending actions;
//    the slot of one card = pending actions applied to its committed slot (probes never touch the 83-entry arrays);
//  - probes are reversible: only the small per-panel cursors, the key and the domains are saved and restored;
//  - identical panels (same normalized sequence) are processed once; panels that share a prefix with another
//    are all advanced, but each step costs O(pending) instead of O(83).
// Machine (unchanged): deck slot->card; at reader slot r emit deck[r], then gather new[j]=old[q[j]];
// an action k moves the card at slot s to inv_k[s]. Key f: reader -> action in dom(r), the same at every visit.
// stdin: n nR m nP cap_seconds / R / per reader: cnt k.. / m actions / panels: L w..
// argv[1] skeleton path or "-", argv[2] value order (1 = by probe advance), argv[3] branching heuristic
//   (0 = fewest live actions, ties most blocked panels [cert3]; 2 = live actions / blocked panels)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <chrono>
#include <string>
#include <algorithm>
using namespace std;

static const int MAXN = 84, MAXR = 32, MAXA = 32, MAXP = 9, MAXPEND = 400, FLUSHAT = 48;
static bool inProbe = false;
static int n, nR, m, nP;
static double capSec;
static int R[MAXR], ridx[MAXN];
static uint32_t dom0[MAXR];
static uint8_t inv_[MAXA][MAXN];
static uint32_t Mask[MAXN];
static int W[MAXP][256];
static int Lp[MAXP];
static int valueOrder = 1, heur = 2;
static long long steps = 0, nodes = 0, probes = 0;
static chrono::steady_clock::time_point t0;
struct Cap {};
static vector<int> sk;

// small, restorable part of the state
struct Small {
    int16_t t[MAXP];
    uint8_t cur[MAXP];      // slot of W[p][t[p]] (current card) given committed + pending
    uint16_t np[MAXP];      // number of pending actions
    int8_t f[MAXR];
    uint32_t D[MAXR];
};
struct State {
    Small s;
    uint8_t pos[MAXP][MAXN];     // committed slot of each label
    uint8_t pend[MAXP][MAXPEND]; // pending actions (applied after pos)
};

static inline int pc(uint32_t x) { return __builtin_popcount(x); }
static inline int lowbit(uint32_t x) { return __builtin_ctz(x); }
static inline void tick() {
    if ((++steps & 8191) == 0) {
        if (chrono::duration<double>(chrono::steady_clock::now() - t0).count() > capSec) throw Cap();
    }
}
static inline int slotOf(const State& S, int p, int label) {
    int s = S.pos[p][label];
    const uint8_t* pe = S.pend[p];
    for (int i = 0, e = S.s.np[p]; i < e; ++i) s = inv_[pe[i]][s];
    return s;
}
static void flush(State& S, int p) {
    int e = S.s.np[p];
    if (!e) return;
    uint8_t* ps = S.pos[p];
    for (int i = 0; i < e; ++i) {
        const uint8_t* iv = inv_[S.pend[p][i]];
        for (int x = 0; x < n; ++x) ps[x] = iv[ps[x]];
    }
    S.s.np[p] = 0;
}

static bool advance(State& S, int p) {
    const int* w = W[p];
    int L = Lp[p];
    Small& s = S.s;
    while (s.t[p] < L - 1) {
        int ri = ridx[s.cur[p]];
        int k = s.f[ri];
        if (k < 0) return true;
        if (s.np[p] >= FLUSHAT && !inProbe) flush(S, p);
        if (s.np[p] >= MAXPEND) { fprintf(stderr, "pend overflow\n"); exit(3); }
        S.pend[p][s.np[p]++] = (uint8_t)k;
        s.t[p]++;
        tick();
        int c = slotOf(S, p, w[s.t[p]]);
        s.cur[p] = (uint8_t)c;
        if (ridx[c] < 0) return false;
    }
    return true;
}

static bool propagate(State& S) {
    Small& s = S.s;
    for (;;) {
        for (int p = 0; p < nP; ++p) if (!advance(S, p)) return true;
        bool changed = false;
        uint32_t blocked = 0;
        for (int p = 0; p < nP; ++p) {
            if (s.t[p] >= Lp[p] - 1) continue;
            int ri = ridx[s.cur[p]];
            blocked |= 1u << ri;
            s.D[ri] &= Mask[slotOf(S, p, W[p][s.t[p] + 1])];
        }
        for (uint32_t b = blocked; b; b &= b - 1) if (s.D[lowbit(b)] == 0) return true;
        for (uint32_t b = blocked; b; b &= b - 1) {
            int ri = lowbit(b);
            if (pc(s.D[ri]) == 1) { s.f[ri] = (int8_t)lowbit(s.D[ri]); changed = true; }
        }
        if (!changed) return false;
    }
}


// incremental propagation after binding reader r0 (used by probes): only panels blocked at a newly bound reader move.
// Reaches the same fixpoint as propagate() when every other blocked reader's domain is already filtered.
static bool propagateInc(State& S, int r0) {
    Small& s = S.s;
    int queue[MAXR], qh = 0, qt = 0;
    queue[qt++] = r0;
    while (qh < qt) {
        int r = queue[qh++];
        for (int p = 0; p < nP; ++p) {
            if (s.t[p] >= Lp[p] - 1 || ridx[s.cur[p]] != r) continue;
            if (!advance(S, p)) return true;
            if (s.t[p] >= Lp[p] - 1) continue;
            int r2 = ridx[s.cur[p]];
            if (s.f[r2] >= 0) continue;   // cannot happen: advance stops only at unbound readers
            uint32_t d = s.D[r2] & Mask[slotOf(S, p, W[p][s.t[p] + 1])];
            s.D[r2] = d;
            if (d == 0) return true;
            if ((d & (d - 1)) == 0) { s.f[r2] = (int8_t)lowbit(d); queue[qt++] = r2; }
        }
    }
    return false;
}

static uint32_t blockedReaders(const State& S, int* cnt) {
    uint32_t b = 0;
    for (int p = 0; p < nP; ++p) {
        if (S.s.t[p] >= Lp[p] - 1) continue;
        int ri = ridx[S.s.cur[p]];
        b |= 1u << ri;
        if (cnt) cnt[ri]++;
    }
    return b;
}

static int score[MAXR][MAXA];

static bool closure(State& S) {
    if (propagate(S)) return true;
    for (int p = 0; p < nP; ++p) flush(S, p);
    for (;;) {
        bool progress = false;
        uint32_t b = blockedReaders(S, nullptr);
        for (; b; b &= b - 1) {
            int ri = lowbit(b);
            for (uint32_t d = S.s.D[ri]; d; d &= d - 1) {
                int k = lowbit(d);
                Small save = S.s;   // reversible probe: pend[] entries beyond save.np are scratch
                // a flush inside the probe would change pos[]; prevent it by checking headroom
                S.s.f[ri] = (int8_t)k;
                inProbe = true;
                ++probes;
                long long st0 = steps;
                bool conf = propagateInc(S, ri);
                int sc = (int)(steps - st0);
                S.s = save;
                inProbe = false;
                if (conf) { S.s.D[ri] &= ~(1u << k); progress = true; }
                else score[ri][k] = sc;
            }
            if (S.s.D[ri] == 0) return true;
        }
        if (!progress) return false;
        if (propagate(S)) return true;
        for (int p = 0; p < nP; ++p) flush(S, p);
    }
}

static bool satFound = false;
static int8_t solF[MAXR];

static void solve(State& S) {
    ++nodes;
    if (closure(S)) { sk.push_back(-1); return; }
    for (int p = 0; p < nP; ++p) flush(S, p);
    int cnt[MAXR] = {0};
    uint32_t b = blockedReaders(S, cnt);
    if (b == 0) { satFound = true; memcpy(solF, S.s.f, sizeof(solF)); return; }
    int best = -1;
    if (heur == 0) {
        int bd = 1 << 30, bc = -1;
        for (uint32_t bb = b; bb; bb &= bb - 1) {
            int ri = lowbit(bb);
            int d = pc(S.s.D[ri]);
            if (d < bd || (d == bd && cnt[ri] > bc)) { bd = d; bc = cnt[ri]; best = ri; }
        }
    } else {
        double bs = 1e300;
        for (uint32_t bb = b; bb; bb &= bb - 1) {
            int ri = lowbit(bb);
            double sc = (double)pc(S.s.D[ri]) / (double)cnt[ri];
            if (sc < bs) { bs = sc; best = ri; }
        }
    }
    int vals[MAXA], nv = 0;
    for (uint32_t d = S.s.D[best]; d; d &= d - 1) vals[nv++] = lowbit(d);
    if (valueOrder == 1) {
        int sc[MAXA];
        for (int i = 0; i < nv; ++i) sc[i] = score[best][vals[i]];
        for (int i = 1; i < nv; ++i) for (int j = i; j > 0 && sc[j] > sc[j - 1]; --j) { swap(sc[j], sc[j - 1]); swap(vals[j], vals[j - 1]); }
    }
    sk.push_back(-2); sk.push_back(R[best]); sk.push_back(nv);
    for (int i = 0; i < nv; ++i) {
        sk.push_back(-3); sk.push_back(vals[i]);
        State* c = new State(S);
        c->s.f[best] = (int8_t)vals[i];
        solve(*c);
        delete c;
        if (satFound) return;
    }
}

int main(int argc, char** argv) {
    const char* skPath = argc > 1 ? argv[1] : "-";
    valueOrder = argc > 2 ? atoi(argv[2]) : 1;
    heur = argc > 3 ? atoi(argv[3]) : 2;
    if (scanf("%d %d %d %d %lf", &n, &nR, &m, &nP, &capSec) != 5) return 2;
    if (n > MAXN || nR > MAXR || m > MAXA || nP > MAXP) { printf("ERR size\n"); return 2; }
    for (int i = 0; i < MAXN; ++i) ridx[i] = -1;
    for (int i = 0; i < nR; ++i) { if (scanf("%d", &R[i]) != 1) return 2; ridx[R[i]] = i; }
    for (int i = 0; i < nR; ++i) {
        int c; if (scanf("%d", &c) != 1) return 2; dom0[i] = 0;
        for (int j = 0; j < c; ++j) { int k; if (scanf("%d", &k) != 1) return 2; dom0[i] |= 1u << k; }
    }
    for (int k = 0; k < m; ++k) {
        int q[MAXN];
        for (int j = 0; j < n; ++j) if (scanf("%d", &q[j]) != 1) return 2;
        for (int j = 0; j < n; ++j) inv_[k][q[j]] = (uint8_t)j;
    }
    for (int p = 0; p < n; ++p) {
        Mask[p] = 0;
        for (int k = 0; k < m; ++k) if (ridx[inv_[k][p]] >= 0) Mask[p] |= 1u << k;
    }
    for (int p = 0; p < nP; ++p) {
        if (scanf("%d", &Lp[p]) != 1) return 2;
        if (Lp[p] > 256) { printf("ERR len\n"); return 2; }
        for (int t = 0; t < Lp[p]; ++t) if (scanf("%d", &W[p][t]) != 1) return 2;
    }
    // identical panels add nothing: drop exact duplicates (same normalized sequence)
    {
        int keep = 0;
        for (int p = 0; p < nP; ++p) {
            bool dup = false;
            for (int q = 0; q < keep; ++q)
                if (Lp[q] == Lp[p] && memcmp(W[q], W[p], sizeof(int) * Lp[p]) == 0) dup = true;
            if (!dup) { if (keep != p) { Lp[keep] = Lp[p]; memcpy(W[keep], W[p], sizeof(int) * Lp[p]); } ++keep; }
        }
        nP = keep;
    }
    t0 = chrono::steady_clock::now();
    State* S = new State();
    memset(S, 0, sizeof(State));
    for (int p = 0; p < nP; ++p) {
        for (int x = 0; x < n; ++x) S->pos[p][x] = (uint8_t)x;
        S->s.cur[p] = (uint8_t)(Lp[p] > 0 ? W[p][0] : 0);
    }
    for (int i = 0; i < nR; ++i) { S->s.f[i] = -1; S->s.D[i] = dom0[i]; }
    const char* status = "closed";
    bool trivial = false;
    for (int p = 0; p < nP; ++p) if (Lp[p] > 0 && ridx[W[p][0]] < 0) trivial = true;
    try {
        if (trivial) sk.push_back(-1);
        else { solve(*S); if (satFound) status = "open"; }
    } catch (Cap&) { status = "cap"; }
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    long long lines = 0;
    if (string(status) == "closed" && string(skPath) != "-") {
        FILE* fo = fopen(skPath, "w");
        for (size_t i = 0; i < sk.size(); ++i) {
            int x = sk[i];
            if (x == -1) { fputs("X\n", fo); ++lines; }
            else if (x == -2) { fprintf(fo, "B %d %d\n", sk[i + 1], sk[i + 2]); i += 2; ++lines; }
            else if (x == -3) { fprintf(fo, "K %d\n", sk[i + 1]); i += 1; ++lines; }
        }
        fclose(fo);
    }
    printf("%s nodes=%lld probes=%lld steps=%lld sec=%.3f proof_lines=%lld\n", status, nodes, probes, steps, el, lines);
    if (satFound) {
        printf("F");
        for (int i = 0; i < nR; ++i) printf(" %d:%d", R[i], (int)solF[i]);
        printf("\n");
    }
    return 0;
}
