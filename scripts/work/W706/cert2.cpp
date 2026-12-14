// W706 v2 exact consistency checker: unit propagation + failed-value probing + conflict-directed backjumping,
// with a lemma-sharing proof certificate.
// Machine: deck slot->card; at reader slot r emit deck[r], then gather new[j]=old[q[j]].
// Transport form: pos[label] = current slot of the card that started at slot `label`; action q moves the card
// at slot s to slot inv_q[s]. Question: is there f: reader -> action in dom(r), the same at every visit, that
// reproduces all panels (the last step of a panel needs no action)?
//
// stdin: n nR m nP cap_seconds / R[0..nR-1] / per reader: cnt k1..kcnt / m actions (n ints) / panels: L w...
// argv[1] proof path or "-", argv[2] probe 0/1, argv[3] backjump 0/1
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <vector>
#include <chrono>
#include <string>
using namespace std;

static const int MAXN = 128, MAXR = 32, MAXA = 32, MAXP = 12;
static int n, nR, m, nP;
static double capSec;
static int R[MAXR], ridx[MAXN];
static uint32_t dom0[MAXR];
static uint8_t inv_[MAXA][MAXN];
static uint32_t Mask[MAXN];
static vector<int> W[MAXP];
static int Lp[MAXP];
static bool probeOn = true, bjOn = true, proofOn = true;
static long long steps = 0, nodes = 0, probes = 0, jumps = 0;
static chrono::steady_clock::time_point t0;
struct Cap {};

// ---------------- proof store ----------------
// node codes: >= 0 pool index; leaf code for panel p: -(p+2)
struct PNode { int type; int a; int first; int cnt; }; // type 1 branch (a = reader index), 2 lemma ref (a = lemma id)
static vector<PNode> pool;
static vector<pair<int,int>> kids;
struct Lemma { vector<pair<int,int>> pi; int body; };
static vector<Lemma> lemmas;
static const size_t POOL_LIMIT = 40000000;

static inline void tick() {
    if ((++steps & 4095) == 0) {
        double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
        if (el > capSec) throw Cap();
        if (pool.size() > POOL_LIMIT || kids.size() > POOL_LIMIT) throw Cap();
    }
}
static inline int leafCode(int p) { return -(p + 2); }
static int mkBranch(int ri, const vector<pair<int,int>>& ch) {
    int first = (int)kids.size();
    for (auto& x : ch) kids.push_back(x);
    pool.push_back({1, ri, first, (int)ch.size()});
    return (int)pool.size() - 1;
}
static int mkRef(int lem) { pool.push_back({2, lem, 0, 0}); return (int)pool.size() - 1; }

static inline int pc(uint32_t x) { return __builtin_popcount(x); }
static inline int lowbit(uint32_t x) { return __builtin_ctz(x); }

struct State {
    uint8_t pos[MAXP][MAXN];
    int t[MAXP];
    uint32_t used[MAXP];      // readers whose actions panel p has applied (raw)
    int8_t f[MAXR];
    uint32_t D[MAXR];
    uint32_t rmDec[MAXR][MAXA];  // decision mask of removal reason
    uint32_t dec[MAXR];          // decision mask of a bound reader
    // proof-only
    uint32_t rmRaw[MAXR][MAXA];  // raw (bound-reader) mask of removal reason
    uint32_t fr[MAXR];           // raw reason of a forced binding
    int just[MAXR][MAXA];        // proof code justifying removal
};

static inline uint32_t expand(const State& s, uint32_t raw) {
    uint32_t d = 0;
    for (uint32_t b = raw; b; b &= b - 1) d |= s.dec[lowbit(b)];
    return d;
}

struct Res {            // result of propagation / solve when UNSAT
    bool conflict;
    uint32_t decm;      // decisions the refutation depends on
    uint32_t raw;       // bound readers (at entry of the scope) the proof depends on
    int proof;          // proof code
};

static bool advance(State& s, int p) {
    const vector<int>& w = W[p];
    int L = Lp[p];
    while (s.t[p] < L - 1) {
        int ri = ridx[s.pos[p][w[s.t[p]]]];
        int k = s.f[ri];
        if (k < 0) return true;
        const uint8_t* iv = inv_[k];
        uint8_t* ps = s.pos[p];
        for (int x = 0; x < n; ++x) ps[x] = iv[ps[x]];
        s.used[p] |= 1u << ri;
        s.t[p]++;
        tick();
        if (ridx[ps[w[s.t[p]]]] < 0) return false;
    }
    return true;
}

// propagate; chain receives readers forced here (in order). On conflict returns Res with raw over all bound
// readers (not yet closed through the chain) and an unwrapped proof.
static Res propagate(State& s, vector<int>& chain) {
    for (;;) {
        for (int p = 0; p < nP; ++p)
            if (!advance(s, p)) return {true, expand(s, s.used[p]), s.used[p], leafCode(p)};
        bool changed = false;
        uint32_t blocked = 0;
        for (int p = 0; p < nP; ++p) {
            if (s.t[p] >= Lp[p] - 1) continue;
            int ri = ridx[s.pos[p][W[p][s.t[p]]]];
            blocked |= 1u << ri;
            uint32_t A = Mask[s.pos[p][W[p][s.t[p] + 1]]];
            uint32_t rem = s.D[ri] & ~A;
            if (rem) {
                uint32_t dm = expand(s, s.used[p]);
                for (; rem; rem &= rem - 1) {
                    int k = lowbit(rem);
                    s.rmDec[ri][k] = dm;
                    if (proofOn) { s.rmRaw[ri][k] = s.used[p]; s.just[ri][k] = leafCode(p); }
                }
                s.D[ri] &= A;
            }
        }
        for (uint32_t b = blocked; b; b &= b - 1) {
            int ri = lowbit(b);
            if (s.D[ri] == 0) {
                uint32_t dm = 0, raw = 0;
                vector<pair<int,int>> ch;
                for (uint32_t d = dom0[ri]; d; d &= d - 1) {
                    int k = lowbit(d);
                    dm |= s.rmDec[ri][k];
                    if (proofOn) { raw |= s.rmRaw[ri][k]; ch.push_back({k, s.just[ri][k]}); }
                }
                int pr = proofOn ? mkBranch(ri, ch) : 0;
                return {true, dm, raw, pr};
            }
        }
        for (uint32_t b = blocked; b; b &= b - 1) {
            int ri = lowbit(b);
            if (pc(s.D[ri]) == 1) {
                int k = lowbit(s.D[ri]);
                uint32_t dm = 0, raw = 0;
                for (uint32_t d = dom0[ri] & ~s.D[ri]; d; d &= d - 1) {
                    int kk = lowbit(d);
                    dm |= s.rmDec[ri][kk];
                    if (proofOn) raw |= s.rmRaw[ri][kk];
                }
                s.f[ri] = (int8_t)k;
                s.dec[ri] = dm;
                if (proofOn) s.fr[ri] = raw;
                chain.push_back(ri);
                changed = true;
            }
        }
        if (!changed) return {false, 0, 0, 0};
    }
}

// close a raw conflict mask through the forced chain (latest first) and wrap the needed forced nodes.
static Res closeChain(const State& s, const vector<int>& chain, Res c) {
    if (!proofOn) return c;
    uint32_t raw = c.raw;
    vector<char> need(chain.size(), 0);
    for (int i = (int)chain.size() - 1; i >= 0; --i) {
        int ri = chain[i];
        if (raw & (1u << ri)) { need[i] = 1; raw = (raw & ~(1u << ri)) | s.fr[ri]; }
    }
    int cur = c.proof;
    for (int i = (int)chain.size() - 1; i >= 0; --i) {
        if (!need[i]) continue;
        int ri = chain[i], kk = s.f[ri];
        vector<pair<int,int>> ch;
        for (uint32_t d = dom0[ri]; d; d &= d - 1) {
            int k = lowbit(d);
            ch.push_back({k, k == kk ? cur : s.just[ri][k]});
        }
        cur = mkBranch(ri, ch);
    }
    c.raw = raw;
    c.proof = cur;
    return c;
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

// probing to a fixpoint; returns conflict (raw over bound readers, before closing this node's chain)
static Res probe(State& s, vector<int>& chain) {
    for (;;) {
        bool progress = false;
        uint32_t b = blockedReaders(s, nullptr);
        for (; b; b &= b - 1) {
            int ri = lowbit(b);
            for (uint32_t d = s.D[ri]; d; d &= d - 1) {
                int k = lowbit(d);
                State* c = new State(s);
                c->f[ri] = (int8_t)k;
                c->dec[ri] = 1u << ri;    // pseudo-decision inside the probe
                if (proofOn) c->fr[ri] = 0;
                vector<int> ch2;
                ++probes;
                Res x = propagate(*c, ch2);
                if (x.conflict) {
                    x = closeChain(*c, ch2, x);
                    s.rmDec[ri][k] = x.decm & ~(1u << ri);
                    if (proofOn) {
                        uint32_t raw = x.raw & ~(1u << ri);
                        Lemma L;
                        for (uint32_t bb = raw; bb; bb &= bb - 1) { int r2 = lowbit(bb); L.pi.push_back({r2, s.f[r2]}); }
                        L.pi.push_back({ri, k});
                        L.body = x.proof;
                        lemmas.push_back(L);
                        s.rmRaw[ri][k] = raw;
                        s.just[ri][k] = mkRef((int)lemmas.size() - 1);
                    }
                    s.D[ri] &= ~(1u << k);
                    progress = true;
                }
                delete c;
            }
        }
        if (!progress) return {false, 0, 0, 0};
        Res x = propagate(s, chain);
        if (x.conflict) return x;
    }
}

static bool satFound = false;
static int8_t solF[MAXR];

// s has the parent's bindings plus (optionally) a new decision already set. Returns UNSAT Res or sets satFound.
static Res solve(State& s) {
    ++nodes;
    vector<int> chain;
    Res x = propagate(s, chain);
    if (x.conflict) return closeChain(s, chain, x);
    if (probeOn) {
        x = probe(s, chain);
        if (x.conflict) return closeChain(s, chain, x);
    }
    int cnt[MAXR] = {0};
    uint32_t b = blockedReaders(s, cnt);
    if (b == 0) { satFound = true; memcpy(solF, s.f, sizeof(solF)); return {false, 0, 0, 0}; }
    int best = -1, bd = 1 << 30, bc = -1;
    for (uint32_t bb = b; bb; bb &= bb - 1) {
        int ri = lowbit(bb);
        int d = pc(s.D[ri]);
        if (d < bd || (d == bd && cnt[ri] > bc)) { bd = d; bc = cnt[ri]; best = ri; }
    }
    uint32_t dm = 0, raw = 0;
    vector<pair<int,int>> ch;
    for (uint32_t d = s.D[best]; d; d &= d - 1) {
        int k = lowbit(d);
        State* c = new State(s);
        c->f[best] = (int8_t)k;
        c->dec[best] = 1u << best;
        if (proofOn) c->fr[best] = 0;
        Res y = solve(*c);
        delete c;
        if (satFound) return {false, 0, 0, 0};
        if (bjOn && !(y.decm & (1u << best))) {
            ++jumps;
            // refutation independent of this decision: it refutes the node itself
            return closeChain(s, chain, y);
        }
        dm |= y.decm & ~(1u << best);
        if (proofOn) { raw |= y.raw & ~(1u << best); ch.push_back({k, y.proof}); }
    }
    for (uint32_t d = dom0[best] & ~s.D[best]; d; d &= d - 1) {
        int k = lowbit(d);
        dm |= s.rmDec[best][k];
        if (proofOn) { raw |= s.rmRaw[best][k]; ch.push_back({k, s.just[best][k]}); }
    }
    Res out{true, dm, raw, proofOn ? mkBranch(best, ch) : 0};
    return closeChain(s, chain, out);
}

// ---------------- proof output ----------------
static vector<char> lemUsed;
static void markUsed(int code) {
    vector<int> st{code};
    while (!st.empty()) {
        int c = st.back(); st.pop_back();
        if (c < 0) continue;
        const PNode& nd = pool[c];
        if (nd.type == 2) {
            if (!lemUsed[nd.a]) { lemUsed[nd.a] = 1; st.push_back(lemmas[nd.a].body); }
            continue;
        }
        for (int i = 0; i < nd.cnt; ++i) st.push_back(kids[nd.first + i].second);
    }
}
static long long writeNode(FILE* fo, int root) {
    long long lines = 0;
    vector<long long> st{root};
    while (!st.empty()) {
        long long c = st.back(); st.pop_back();
        if (c <= -1000000000LL) { fprintf(fo, "K %lld\n", -(c + 1000000000LL)); ++lines; continue; }
        if (c < 0) { fprintf(fo, "L %lld\n", -c - 2); ++lines; continue; }
        const PNode& nd = pool[c];
        if (nd.type == 2) { fprintf(fo, "J %d\n", nd.a); ++lines; continue; }
        fprintf(fo, "B %d %d\n", R[nd.a], nd.cnt); ++lines;
        for (int i = nd.cnt - 1; i >= 0; --i) {
            st.push_back(kids[nd.first + i].second);
            st.push_back(-1000000000LL - kids[nd.first + i].first);
        }
    }
    return lines;
}

int main(int argc, char** argv) {
    const char* proofPath = argc > 1 ? argv[1] : "-";
    probeOn = argc > 2 ? atoi(argv[2]) != 0 : true;
    bjOn = argc > 3 ? atoi(argv[3]) != 0 : true;
    proofOn = string(proofPath) != "-";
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
        scanf("%d", &Lp[p]); W[p].resize(Lp[p]);
        for (int t = 0; t < Lp[p]; ++t) scanf("%d", &W[p][t]);
    }
    t0 = chrono::steady_clock::now();
    State* s = new State();
    memset(s, 0, sizeof(State));
    for (int p = 0; p < nP; ++p) { for (int x = 0; x < n; ++x) s->pos[p][x] = (uint8_t)x; }
    for (int i = 0; i < nR; ++i) { s->f[i] = -1; s->D[i] = dom0[i]; }
    const char* status = "closed";
    Res root{false, 0, 0, 0};
    bool trivial = false;
    for (int p = 0; p < nP; ++p)
        if (Lp[p] > 0 && ridx[W[p][0]] < 0) { root = {true, 0, 0, leafCode(p)}; trivial = true; break; }
    try {
        if (!trivial) {
            root = solve(*s);
            if (satFound) status = "open";
        }
    } catch (Cap&) { status = "cap"; }
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    long long lines = 0; int nl = 0;
    if (string(status) == "closed" && proofOn) {
        FILE* fo = fopen(proofPath, "w");
        lemUsed.assign(lemmas.size(), 0);
        markUsed(root.proof);
        for (size_t i = 0; i < lemmas.size(); ++i) {
            if (!lemUsed[i]) continue;
            ++nl;
            fprintf(fo, "LEMMA %zu %zu", i, lemmas[i].pi.size());
            for (auto& pr : lemmas[i].pi) fprintf(fo, " %d %d", R[pr.first], pr.second);
            fprintf(fo, "\n");
            lines += 1 + writeNode(fo, lemmas[i].body);
        }
        fprintf(fo, "MAIN\n");
        lines += 1 + writeNode(fo, root.proof);
        fclose(fo);
    }
    printf("%s nodes=%lld probes=%lld jumps=%lld steps=%lld sec=%.3f proof_lines=%lld lemmas=%d pool=%zu\n",
           status, nodes, probes, jumps, steps, el, lines, nl, pool.size());
    if (satFound) {
        printf("F");
        for (int i = 0; i < nR; ++i) printf(" %d:%d", R[i], (int)solF[i]);
        printf("\n");
    }
    return 0;
}
