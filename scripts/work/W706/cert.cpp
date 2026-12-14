// W706 exact consistency checker with proofs.
// Machine: deck slot->card; at reader slot r emit deck[r], then gather new[j]=old[q[j]].
// Transport form: pos[label] = current slot of the card that started at slot `label`;
// action q moves the card at slot s to slot inv_q[s].
// Question: is there f: reader -> action in dom(r), used at every visit, that reproduces all panels?
// Output: open (with f), closed (with a proof tree written to a file), or cap.
//
// Input (stdin, whitespace separated):
//   n nR m nP cap_seconds
//   R[0..nR-1]                      reader slots
//   for each reader i: cnt k1..kcnt  dom(R[i]) as action indices
//   m lines of n ints (actions q)
//   nP panels: L w0..w_{L-1}          normalized labels (start deck = identity)
// Args: argv[1] = proof output path ("-" for none), argv[2] = probe flag (1/0)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <chrono>
#include <string>
using namespace std;

static const int MAXN = 128, MAXR = 32, MAXA = 64, MAXP = 12;
static int n, nR, m, nP;
static double capSec;
static int R[MAXR], ridx[MAXN];
static uint64_t dom0[MAXR];
static uint8_t inv_[MAXA][MAXN];
static uint64_t Mask[MAXN];          // Mask[p] = actions k with inv_k[p] a reader slot
static vector<int> W[MAXP];
static int Lp[MAXP];
static bool probeOn = true;

// proof pool
struct PNode { int type; int a; int first; int cnt; }; // type 0 leaf (a=panel), 1 branch (a=reader index)
static vector<PNode> pool;
static vector<pair<int,int>> kids;   // (action, child id)
static long long steps = 0, nodes = 0, probes = 0;
static chrono::steady_clock::time_point t0;
struct Cap {};
static const size_t POOL_LIMIT = 60000000;

static inline void tick() {
    if ((++steps & 4095) == 0) {
        double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
        if (el > capSec) throw Cap();
        if (pool.size() > POOL_LIMIT || kids.size() > POOL_LIMIT) throw Cap();
    }
}
static bool proofOn = true;
static long long depthHist[256];
static int leaf(int panel) { if (!proofOn) return 0; pool.push_back({0, panel, 0, 0}); return (int)pool.size() - 1; }
static int branch(int ri, const vector<pair<int,int>>& ch) {
    if (!proofOn) return 0;
    int first = (int)kids.size();
    for (auto& x : ch) kids.push_back(x);
    pool.push_back({1, ri, first, (int)ch.size()});
    return (int)pool.size() - 1;
}

struct State {
    uint8_t pos[MAXP][MAXN];
    int t[MAXP];
    int8_t f[MAXR];
    uint64_t D[MAXR];
    int just[MAXR][MAXA];
};

static inline int pc(uint64_t x) { return __builtin_popcountll(x); }
static inline int lowbit(uint64_t x) { return __builtin_ctzll(x); }

// advance panel p through bound readers. return false on conflict (lands on non-reader).
static bool advance(State& s, int p) {
    const vector<int>& w = W[p];
    int L = Lp[p];
    while (s.t[p] < L - 1) {
        int r = s.pos[p][w[s.t[p]]];
        int ri = ridx[r];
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

static int conflictBranch(const State& s, int ri) {
    if (!proofOn) return 0;
    vector<pair<int,int>> ch;
    for (uint64_t d = dom0[ri]; d; d &= d - 1) { int k = lowbit(d); ch.push_back({k, s.just[ri][k]}); }
    return branch(ri, ch);
}

// wrap forced chain (in order) around inner proof id, using justifications stored in s
static int wrapChain(const State& s, const vector<pair<int,int>>& chain, int inner) {
    if (!proofOn) return 0;
    int cur = inner;
    for (int i = (int)chain.size() - 1; i >= 0; --i) {
        int ri = chain[i].first, kk = chain[i].second;
        vector<pair<int,int>> ch;
        for (uint64_t d = dom0[ri]; d; d &= d - 1) {
            int k = lowbit(d);
            ch.push_back({k, k == kk ? cur : s.just[ri][k]});
        }
        cur = branch(ri, ch);
    }
    return cur;
}

// unit propagation. returns proof id of conflict (valid under current bindings) or -1.
static int propagate(State& s, vector<pair<int,int>>& chain) {
    for (;;) {
        for (int p = 0; p < nP; ++p)
            if (!advance(s, p)) return leaf(p);
        bool changed = false;
        uint64_t blockedMask = 0;
        for (int p = 0; p < nP; ++p) {
            int L = Lp[p];
            if (s.t[p] >= L - 1) continue;
            int ri = ridx[s.pos[p][W[p][s.t[p]]]];
            blockedMask |= 1ull << ri;
            uint64_t A = Mask[s.pos[p][W[p][s.t[p] + 1]]];
            uint64_t rem = s.D[ri] & ~A;
            for (; rem; rem &= rem - 1) s.just[ri][lowbit(rem)] = leaf(p);
            s.D[ri] &= A;
        }
        for (uint64_t b = blockedMask; b; b &= b - 1) {
            int ri = lowbit(b);
            if (s.D[ri] == 0) return conflictBranch(s, ri);
        }
        for (uint64_t b = blockedMask; b; b &= b - 1) {
            int ri = lowbit(b);
            if (pc(s.D[ri]) == 1) {
                int k = lowbit(s.D[ri]);
                s.f[ri] = (int8_t)k;
                chain.push_back({ri, k});
                changed = true;
            }
        }
        if (!changed) return -1;
    }
}

static uint64_t blockedReaders(const State& s, int* cntBlocked) {
    uint64_t b = 0;
    for (int p = 0; p < nP; ++p) {
        if (s.t[p] >= Lp[p] - 1) continue;
        int ri = ridx[s.pos[p][W[p][s.t[p]]]];
        b |= 1ull << ri;
        if (cntBlocked) cntBlocked[ri]++;
    }
    return b;
}

// failed-value probing to a fixpoint. returns conflict proof or -1.
static int probe(State& s, vector<pair<int,int>>& chain) {
    for (;;) {
        bool progress = false;
        uint64_t b = blockedReaders(s, nullptr);
        for (; b; b &= b - 1) {
            int ri = lowbit(b);
            if (s.f[ri] >= 0) continue;
            for (uint64_t d = s.D[ri]; d; d &= d - 1) {
                int k = lowbit(d);
                State c = s;
                c.f[ri] = (int8_t)k;
                vector<pair<int,int>> ch2;
                ++probes;
                int x = propagate(c, ch2);
                if (x >= 0) {
                    s.just[ri][k] = wrapChain(c, ch2, x);
                    s.D[ri] &= ~(1ull << k);
                    progress = true;
                }
            }
        }
        if (!progress) return -1;
        int x = propagate(s, chain);
        if (x >= 0) return x;
    }
}

static bool satFound = false;
static int8_t solF[MAXR];

// returns proof id if closed; sets satFound if a solution is found (returns -1)
static int solve(State& s, int depth) {
    ++nodes; depthHist[depth < 255 ? depth : 255]++;
    vector<pair<int,int>> chain;
    int x = propagate(s, chain);
    if (x >= 0) return wrapChain(s, chain, x);
    if (probeOn) {
        x = probe(s, chain);
        if (x >= 0) return wrapChain(s, chain, x);
    }
    int cntB[MAXR] = {0};
    uint64_t b = blockedReaders(s, cntB);
    if (b == 0) {
        satFound = true;
        memcpy(solF, s.f, sizeof(solF));
        return -1;
    }
    int best = -1, bd = 1 << 30, bc = -1;
    for (uint64_t bb = b; bb; bb &= bb - 1) {
        int ri = lowbit(bb);
        int d = pc(s.D[ri]);
        if (d < bd || (d == bd && cntB[ri] > bc)) { bd = d; bc = cntB[ri]; best = ri; }
    }
    vector<pair<int,int>> ch;
    for (uint64_t d = s.D[best]; d; d &= d - 1) {
        int k = lowbit(d);
        State* c = new State(s);
        c->f[best] = (int8_t)k;
        int y = solve(*c, depth + 1);
        delete c;
        if (satFound) return -1;
        ch.push_back({k, y});
    }
    for (uint64_t d = dom0[best] & ~s.D[best]; d; d &= d - 1) {
        int k = lowbit(d);
        ch.push_back({k, s.just[best][k]});
    }
    return wrapChain(s, chain, branch(best, ch));
}

// proper preorder writer handling markers
static void writeProof2(const char* path, int root, long long& lines) {
    FILE* fo = fopen(path, "w");
    vector<long long> st;  // encoded: >=0 node id; <0 value marker -(k+1)
    st.push_back(root);
    lines = 0;
    while (!st.empty()) {
        long long id = st.back(); st.pop_back();
        if (id < 0) { fprintf(fo, "K %lld\n", -1 - id); ++lines; continue; }
        const PNode& nd = pool[id];
        if (nd.type == 0) { fprintf(fo, "L %d\n", nd.a); ++lines; continue; }
        fprintf(fo, "B %d %d\n", R[nd.a], nd.cnt); ++lines;
        for (int i = nd.cnt - 1; i >= 0; --i) {
            st.push_back(kids[nd.first + i].second);
            st.push_back(-1 - (long long)kids[nd.first + i].first);
        }
    }
    fclose(fo);
}

int main(int argc, char** argv) {
    const char* proofPath = argc > 1 ? argv[1] : "-";
    probeOn = argc > 2 ? atoi(argv[2]) != 0 : true;
    proofOn = string(proofPath) != "-";
    if (scanf("%d %d %d %d %lf", &n, &nR, &m, &nP, &capSec) != 5) return 2;
    if (n > MAXN || nR > MAXR || m > MAXA || nP > MAXP) { printf("ERR size\n"); return 2; }
    for (int i = 0; i < MAXN; ++i) ridx[i] = -1;
    for (int i = 0; i < nR; ++i) { scanf("%d", &R[i]); ridx[R[i]] = i; }
    for (int i = 0; i < nR; ++i) {
        int c; scanf("%d", &c); dom0[i] = 0;
        for (int j = 0; j < c; ++j) { int k; scanf("%d", &k); dom0[i] |= 1ull << k; }
    }
    for (int k = 0; k < m; ++k) {
        int q[MAXN];
        for (int j = 0; j < n; ++j) scanf("%d", &q[j]);
        for (int j = 0; j < n; ++j) inv_[k][q[j]] = (uint8_t)j;
    }
    for (int p = 0; p < n; ++p) {
        Mask[p] = 0;
        for (int k = 0; k < m; ++k) if (ridx[inv_[k][p]] >= 0) Mask[p] |= 1ull << k;
    }
    for (int p = 0; p < nP; ++p) {
        scanf("%d", &Lp[p]); W[p].resize(Lp[p]);
        for (int t = 0; t < Lp[p]; ++t) scanf("%d", &W[p][t]);
    }
    t0 = chrono::steady_clock::now();
    State* s = new State();
    memset(s, 0, sizeof(State));
    for (int p = 0; p < nP; ++p) { for (int x = 0; x < n; ++x) s->pos[p][x] = (uint8_t)x; s->t[p] = 0; }
    for (int i = 0; i < nR; ++i) { s->f[i] = -1; s->D[i] = dom0[i]; for (int k = 0; k < MAXA; ++k) s->just[i][k] = -1; }
    const char* status = "closed";
    int root = -1;
    // initial check: first card of each panel must sit at a reader (identity start)
    for (int p = 0; p < nP && root < 0; ++p)
        if (Lp[p] > 0 && ridx[W[p][0]] < 0) root = leaf(p);
    try {
        if (root < 0) {
            root = solve(*s, 0);
            if (satFound) status = "open";
        }
    } catch (Cap&) { status = "cap"; }
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    long long lines = 0;
    if (string(status) == "closed" && string(proofPath) != "-") writeProof2(proofPath, root, lines);
    printf("%s nodes=%lld probes=%lld steps=%lld sec=%.3f proof_lines=%lld pool=%zu\n", status, nodes, probes, steps, el, lines, pool.size());
    if (argc > 3) { printf("H"); for (int d = 0; d < 64; ++d) printf(" %lld", depthHist[d]); printf("\n"); }
    if (satFound) {
        printf("F");
        for (int i = 0; i < nR; ++i) printf(" %d:%d", R[i], (int)solF[i]);
        printf("\n");
    }
    return 0;
}
