// W706 v3 solver: lean exact consistency search with unit propagation and failed-value probing.
// Machine: deck slot->card; at reader slot r emit deck[r], then gather new[j]=old[q[j]].
// Transport form: pos[label] = slot of the card that started at slot `label`; action q moves slot s to inv_q[s].
// Key f: reader -> action in dom(r), the same at every visit; the last step of a panel needs no action.
// Certificate (skeleton, preorder): "B r c" then c x ("K k" child) | "X" (closure conflict at this node).
// The closure = unit propagation + failed-value probing to a fixpoint; it is re-derived by the separate verifier.
//
// stdin: n nR m nP cap_seconds / R / per reader: cnt k.. / m actions / panels: L w..
// argv[1] skeleton path or "-", argv[2] value order: 0 ascending, 1 by probe advance (descending)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <chrono>
#include <string>
#include <algorithm>
using namespace std;

static const int MAXN = 84, MAXR = 32, MAXA = 32, MAXP = 9;
static int n, nR, m, nP;
static double capSec;
static int R[MAXR], ridx[MAXN];
static uint32_t dom0[MAXR];
static uint8_t inv_[MAXA][MAXN];
static uint32_t Mask[MAXN];
static int W[MAXP][256];
static int Lp[MAXP];
static int valueOrder = 1;
static int heur = 0;
static double wdeg[MAXR];
static long long visits[MAXR];
static long long steps = 0, nodes = 0, probes = 0;
static chrono::steady_clock::time_point t0;
struct Cap {};
static vector<int> sk;   // skeleton tokens: -1 = X, -2 = B (followed by r, c), -3 = K (followed by k)

struct State {
    uint8_t pos[MAXP][MAXN];
    int16_t t[MAXP];
    int8_t f[MAXR];
    uint32_t D[MAXR];
};

static inline int pc(uint32_t x) { return __builtin_popcount(x); }
static inline int lowbit(uint32_t x) { return __builtin_ctz(x); }
static inline void tick() {
    if ((++steps & 8191) == 0) {
        if (chrono::duration<double>(chrono::steady_clock::now() - t0).count() > capSec) throw Cap();
    }
}

static bool advance(State& s, int p) {
    const int* w = W[p];
    int L = Lp[p];
    while (s.t[p] < L - 1) {
        int ri = ridx[s.pos[p][w[s.t[p]]]];
        int k = s.f[ri];
        if (k < 0) return true;
        const uint8_t* iv = inv_[k];
        uint8_t* ps = s.pos[p];
        for (int x = 0; x < n; ++x) ps[x] = iv[ps[x]];
        s.t[p]++;
        tick();
        if (ridx[ps[w[s.t[p]]]] < 0) return false;
    }
    return true;
}

// unit propagation; returns true on conflict
static bool propagate(State& s) {
    for (;;) {
        for (int p = 0; p < nP; ++p) if (!advance(s, p)) return true;
        bool changed = false;
        uint32_t blocked = 0;
        for (int p = 0; p < nP; ++p) {
            if (s.t[p] >= Lp[p] - 1) continue;
            int ri = ridx[s.pos[p][W[p][s.t[p]]]];
            blocked |= 1u << ri;
            s.D[ri] &= Mask[s.pos[p][W[p][s.t[p] + 1]]];
        }
        for (uint32_t b = blocked; b; b &= b - 1) if (s.D[lowbit(b)] == 0) { wdeg[lowbit(b)] += 0.25; return true; }
        for (uint32_t b = blocked; b; b &= b - 1) {
            int ri = lowbit(b);
            if (pc(s.D[ri]) == 1) { s.f[ri] = (int8_t)lowbit(s.D[ri]); changed = true; }
        }
        if (!changed) return false;
    }
}

static uint32_t blockedReaders(const State& s, int* cnt) {
    uint32_t b = 0;
    for (int p = 0; p < nP; ++p) {
        if (s.t[p] >= Lp[p] - 1) continue;
        int ri = ridx[s.pos[p][W[p][s.t[p]]]];
        b |= 1u << ri;
        if (cnt) cnt[ri]++;
    }
    return b;
}

static int score[MAXR][MAXA];

// closure: UP + failed-value probing to a fixpoint. returns true on conflict.
static bool closure(State& s) {
    if (propagate(s)) return true;
    for (;;) {
        bool progress = false;
        uint32_t b = blockedReaders(s, nullptr);
        for (; b; b &= b - 1) {
            int ri = lowbit(b);
            for (uint32_t d = s.D[ri]; d; d &= d - 1) {
                int k = lowbit(d);
                State c = s;
                c.f[ri] = (int8_t)k;
                ++probes;
                long long st0 = steps;
                if (propagate(c)) { s.D[ri] &= ~(1u << k); progress = true; }
                else score[ri][k] = (int)(steps - st0);
            }
            if (s.D[ri] == 0) { wdeg[ri] += 1; return true; }
        }
        if (!progress) return false;
        if (propagate(s)) return true;
    }
}

static bool satFound = false;
static int8_t solF[MAXR];

static void solve(State& s) {
    ++nodes;
    if (closure(s)) { sk.push_back(-1); return; }
    int cnt[MAXR] = {0};
    uint32_t b = blockedReaders(s, cnt);
    if (b == 0) { satFound = true; memcpy(solF, s.f, sizeof(solF)); return; }
    int best = -1, bd = 1 << 30, bc = -1;
    if (heur == 0) {
    for (uint32_t bb = b; bb; bb &= bb - 1) {
        int ri = lowbit(bb);
        int d = pc(s.D[ri]);
        if (d < bd || (d == bd && cnt[ri] > bc)) { bd = d; bc = cnt[ri]; best = ri; }
    }
    } else {
        double bs = 1e300;
        for (uint32_t bb = b; bb; bb &= bb - 1) {
            int ri = lowbit(bb);
            int d = pc(s.D[ri]);
            double sc;
            if (heur == 1) sc = (double)d / (1.0 + wdeg[ri]);
            else if (heur == 2) sc = (double)d / (double)cnt[ri];
            else if (heur == 3) sc = (double)d / (1.0 + wdeg[ri] * cnt[ri]);
            else sc = -(double)cnt[ri] * 100 + d;
            if (sc < bs) { bs = sc; best = ri; }
        }
    }
    int vals[MAXA], nv = 0;
    for (uint32_t d = s.D[best]; d; d &= d - 1) vals[nv++] = lowbit(d);
    if (valueOrder == 1) {
        int sc[MAXA];
        for (int i = 0; i < nv; ++i) sc[i] = score[best][vals[i]];
        // stable sort by descending score
        for (int i = 1; i < nv; ++i) for (int j = i; j > 0 && sc[j] > sc[j - 1]; --j) { swap(sc[j], sc[j - 1]); swap(vals[j], vals[j - 1]); }
    }
    sk.push_back(-2); sk.push_back(R[best]); sk.push_back(nv);
    for (int i = 0; i < nv; ++i) {
        sk.push_back(-3); sk.push_back(vals[i]);
        State* c = new State(s);
        c->f[best] = (int8_t)vals[i];
        solve(*c);
        delete c;
        if (satFound) return;
    }
}

int main(int argc, char** argv) {
    const char* skPath = argc > 1 ? argv[1] : "-";
    valueOrder = argc > 2 ? atoi(argv[2]) : 1;
    heur = argc > 3 ? atoi(argv[3]) : 0;
    if (scanf("%d %d %d %d %lf", &n, &nR, &m, &nP, &capSec) != 5) return 2;
    if (n > MAXN || nR > MAXR || m > MAXA || nP > MAXP) { printf("ERR size\n"); return 2; }
    for (int i = 0; i < MAXN; ++i) ridx[i] = -1;
    for (int i = 0; i < nR; ++i) { scanf("%d", &R[i]); ridx[R[i]] = i; }
    for (int i = 0; i < nR; ++i) {
        int c; scanf("%d", &c); dom0[i] = 0;
        for (int j = 0; j < c; ++j) { int k; scanf("%d", &k); dom0[i] |= 1u << k; }
    }
    for (int k = 0; k < m; ++k) {
        int q[MAXN];
        for (int j = 0; j < n; ++j) scanf("%d", &q[j]);
        for (int j = 0; j < n; ++j) inv_[k][q[j]] = (uint8_t)j;
    }
    for (int p = 0; p < n; ++p) {
        Mask[p] = 0;
        for (int k = 0; k < m; ++k) if (ridx[inv_[k][p]] >= 0) Mask[p] |= 1u << k;
    }
    for (int p = 0; p < nP; ++p) {
        scanf("%d", &Lp[p]);
        if (Lp[p] > 256) { printf("ERR len\n"); return 2; }
        for (int t = 0; t < Lp[p]; ++t) scanf("%d", &W[p][t]);
    }
    t0 = chrono::steady_clock::now();
    State* s = new State();
    memset(s, 0, sizeof(State));
    for (int p = 0; p < nP; ++p) for (int x = 0; x < n; ++x) s->pos[p][x] = (uint8_t)x;
    for (int i = 0; i < nR; ++i) { s->f[i] = -1; s->D[i] = dom0[i]; }
    const char* status = "closed";
    bool trivial = false;
    for (int p = 0; p < nP; ++p) if (Lp[p] > 0 && ridx[W[p][0]] < 0) trivial = true;
    try {
        if (trivial) sk.push_back(-1);
        else { solve(*s); if (satFound) status = "open"; }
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
