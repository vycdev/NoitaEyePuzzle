// W706 independent verifier for cert3 skeleton certificates. Written separately from the solver.
// Physical decks: deck[slot] = card, start = identity (normalized panels); the slot of a card is found by linear
// search; the next deck is the gather new[j] = old[q[j]]. Domains are recomputed here from the menu and the
// safety flag (argv[3]). The domain lines in the input are read and ignored.
// Inference rules (each a physical check): (1) a panel whose next card lands off the reader slots under the bound
// actions is a conflict; (2) at a panel blocked at unbound reader r, an action whose gather puts the next card
// off the reader slots is removed from r; (3) an empty live set is a conflict, a single live action is bound;
// (4) an action whose binding leads by (1)-(3) to a conflict is removed (failed-value probe). Closure = fixpoint.
// Certificate: "X" = closure conflict here; "B r c" + c x ("K k" child) = every live action of r has a child.
// argv[1] input file, argv[2] skeleton file, argv[3] safe flag, argv[4] cap seconds
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <chrono>
#include <string>
using namespace std;

struct Fail { string why; };
struct Timeout {};

static int N, NR, M, NPAN;
static vector<int> readers;
static vector<char> isReader;
static vector<vector<int>> acts;       // acts[k][j]
static vector<vector<int>> panels;
static vector<vector<char>> legal;    // legal[slot][k]
static chrono::steady_clock::time_point T0;
static double CAP;
static long long work = 0;

static const int XN = 84, XP = 9;
struct Ctx {
    unsigned char deck[XP][XN];   // per panel, slot -> card
    int tt[XP];                   // per panel step
    signed char bound[XN];        // per slot: -1 or action
    unsigned int live[XN];        // per slot: live actions (bit k)
};
static unsigned char actB[32][XN];
static unsigned char landTab[32][XN];   // landTab[k][s] = the j with acts[k][j] == s, found by search at startup

static inline int slotOf(const unsigned char* d, int card) {
    const void* p = memchr(d, card, N);
    return p ? (int)((const unsigned char*)p - d) : -1;
}
static inline void gather(unsigned char* d, int k) {
    unsigned char nd[XN];
    for (int j = 0; j < N; ++j) nd[j] = d[actB[k][j]];
    memcpy(d, nd, N);
}
// landing slot of `card` after gathering deck d by action k: the j with acts[k][j] == slot of card
static inline int landing(const unsigned char* d, int k, int card) {
    return landTab[k][slotOf(d, card)];
}
static void chk() {
    if ((++work & 1023) == 0 && chrono::duration<double>(chrono::steady_clock::now() - T0).count() > CAP) throw Timeout();
}

// returns false on conflict
static bool up(Ctx& c) {
    for (;;) {
        for (int p = 0; p < NPAN; ++p) {
            const vector<int>& w = panels[p];
            int L = (int)w.size();
            if (c.tt[p] >= L - 1) continue;
            int s = slotOf(c.deck[p], w[c.tt[p]]);
            if (!isReader[s]) return false;
            while (c.tt[p] < L - 1 && c.bound[s] >= 0) {
                gather(c.deck[p], c.bound[s]);
                c.tt[p]++;
                chk();
                s = slotOf(c.deck[p], w[c.tt[p]]);
                if (!isReader[s]) return false;
            }
        }
        bool changed = false;
        int blockedAt[XP], nb = 0;
        for (int p = 0; p < NPAN; ++p) {
            const vector<int>& w = panels[p];
            if (c.tt[p] >= (int)w.size() - 1) continue;
            int s = slotOf(c.deck[p], w[c.tt[p]]);
            blockedAt[nb++] = s;
            int s1 = slotOf(c.deck[p], w[c.tt[p] + 1]);
            for (unsigned int lv = c.live[s]; lv; lv &= lv - 1) {
                int k = __builtin_ctz(lv);
                if (!isReader[landTab[k][s1]]) c.live[s] &= ~(1u << k);
            }
        }
        for (int i = 0; i < nb; ++i) {
            int s = blockedAt[i];
            unsigned int lv = c.live[s];
            if (lv == 0) return false;
            if ((lv & (lv - 1)) == 0 && c.bound[s] < 0) { c.bound[s] = (signed char)__builtin_ctz(lv); changed = true; }
        }
        if (!changed) return true;
    }
}

static int blockedSlots(const Ctx& c, int* out) {
    int n = 0;
    for (int p = 0; p < NPAN; ++p) {
        if (c.tt[p] >= (int)panels[p].size() - 1) continue;
        int s = slotOf(c.deck[p], panels[p][c.tt[p]]);
        bool dup = false;
        for (int i = 0; i < n; ++i) dup |= out[i] == s;
        if (!dup) out[n++] = s;
    }
    return n;
}

// closure; returns false on conflict
static bool closure(Ctx& c) {
    if (!up(c)) return false;
    for (;;) {
        bool progress = false;
        int bs[XP];
        int nb = blockedSlots(c, bs);
        for (int i = 0; i < nb; ++i) {
            int s = bs[i];
            for (int k = 0; k < M; ++k) {
                if (!((c.live[s] >> k) & 1)) continue;
                Ctx d = c;
                d.bound[s] = (signed char)k;
                if (!up(d)) { c.live[s] &= ~(1u << k); progress = true; }
            }
            if (c.live[s] == 0) return false;
        }
        if (!progress) return true;
        if (!up(c)) return false;
    }
}

static FILE* SK;
static long long nodesChecked = 0, conflictsFound = 0;
struct Tok { char kind; int a, b; };
static vector<Tok> toks;
static size_t ti = 0;

static void skipNode() {
    if (ti >= toks.size()) throw Fail{"truncated"};
    Tok t = toks[ti++];
    if (t.kind == 'X') return;
    if (t.kind != 'B') throw Fail{"bad token"};
    for (int i = 0; i < t.b; ++i) {
        if (ti >= toks.size() || toks[ti].kind != 'K') throw Fail{"expected K"};
        ++ti;
        skipNode();
    }
}

static void verifyNode(Ctx& c) {
    ++nodesChecked;
    if (!closure(c)) { ++conflictsFound; skipNode(); return; }
    if (ti >= toks.size()) throw Fail{"truncated"};
    Tok t = toks[ti++];
    if (t.kind == 'X') throw Fail{"certificate claims a conflict that the closure does not derive"};
    if (t.kind != 'B') throw Fail{"bad token"};
    int r = t.a;
    if (r < 0 || r >= N || !isReader[r]) throw Fail{"branch on a non-reader"};
    vector<char> covered(M, 0);
    for (int i = 0; i < t.b; ++i) {
        if (ti >= toks.size() || toks[ti].kind != 'K') throw Fail{"expected K"};
        int k = toks[ti++].a;
        if (k < 0 || k >= M) throw Fail{"bad action"};
        bool use = c.bound[r] >= 0 ? (c.bound[r] == k) : (((c.live[r] >> k) & 1) != 0);
        if (!use) { skipNode(); continue; }
        Ctx* d = new Ctx(c);
        d->bound[r] = (signed char)k;
        try { verifyNode(*d); } catch (...) { delete d; throw; }
        delete d;
        covered[k] = 1;
    }
    if (c.bound[r] >= 0) { if (!covered[c.bound[r]]) throw Fail{"bound action of branch reader not covered"}; }
    else for (int k = 0; k < M; ++k) if (((c.live[r] >> k) & 1) && !covered[k]) throw Fail{"live action not covered"};
}

int main(int argc, char** argv) {
    if (argc < 5) { printf("usage\n"); return 2; }
    FILE* fi = fopen(argv[1], "r");
    int safe = atoi(argv[3]);
    CAP = atof(argv[4]);
    double capIgnored;
    if (fscanf(fi, "%d %d %d %d %lf", &N, &NR, &M, &NPAN, &capIgnored) != 5) return 2;
    readers.resize(NR);
    isReader.assign(N, 0);
    for (int i = 0; i < NR; ++i) { fscanf(fi, "%d", &readers[i]); isReader[readers[i]] = 1; }
    for (int i = 0; i < NR; ++i) { int c; fscanf(fi, "%d", &c); for (int j = 0; j < c; ++j) { int k; fscanf(fi, "%d", &k); } }
    acts.assign(M, vector<int>(N));
    for (int k = 0; k < M; ++k) for (int j = 0; j < N; ++j) fscanf(fi, "%d", &acts[k][j]);
    panels.resize(NPAN);
    for (int p = 0; p < NPAN; ++p) { int L; fscanf(fi, "%d", &L); panels[p].resize(L); for (int t = 0; t < L; ++t) fscanf(fi, "%d", &panels[p][t]); }
    fclose(fi);
    // legality recomputed: action k is legal at reader slot r iff (not safe) or no reader x has acts[k][x] == r
    legal.assign(N, vector<char>(M, 0));
    for (int r : readers) for (int k = 0; k < M; ++k) {
        bool ok = true;
        if (safe) for (int x : readers) if (acts[k][x] == r) ok = false;
        legal[r][k] = ok;
    }
    FILE* fs = fopen(argv[2], "r");
    char buf[64];
    while (fscanf(fs, "%63s", buf) == 1) {
        Tok t{buf[0], 0, 0};
        if (buf[0] == 'B') fscanf(fs, "%d %d", &t.a, &t.b);
        else if (buf[0] == 'K') fscanf(fs, "%d", &t.a);
        toks.push_back(t);
    }
    fclose(fs);
    T0 = chrono::steady_clock::now();
    if (N > XN || NPAN > XP || M > 32) { printf("ERR size\n"); return 2; }
    for (int k = 0; k < M; ++k) for (int j = 0; j < N; ++j) actB[k][j] = (unsigned char)acts[k][j];
    for (int k = 0; k < M; ++k) for (int s2 = 0; s2 < N; ++s2) {
        int found = -1;
        for (int j = 0; j < N; ++j) if (acts[k][j] == s2) { if (found >= 0) { printf("ERR not a permutation\n"); return 2; } found = j; }
        if (found < 0) { printf("ERR not a permutation\n"); return 2; }
        landTab[k][s2] = (unsigned char)found;
    }
    Ctx* cp = new Ctx();
    Ctx& c = *cp;
    memset(cp, 0, sizeof(Ctx));
    for (int p = 0; p < NPAN; ++p) for (int j = 0; j < N; ++j) c.deck[p][j] = (unsigned char)j;
    for (int j = 0; j < N; ++j) { c.bound[j] = -1; c.live[j] = 0; }
    for (int r : readers) for (int k = 0; k < M; ++k) if (legal[r][k]) c.live[r] |= 1u << k;
    const char* verdict = "verified";
    string why;
    try {
        // first card of every panel must sit at a reader slot of the identity deck
        bool trivial = false;
        for (int p = 0; p < NPAN; ++p) if (!panels[p].empty() && !isReader[panels[p][0]]) trivial = true;
        if (trivial) { skipNode(); }
        else verifyNode(c);
        if (ti != toks.size()) throw Fail{"trailing tokens"};
    } catch (Fail& f) { verdict = "FAILED"; why = f.why; }
    catch (Timeout&) { verdict = "timeout"; }
    double el = chrono::duration<double>(chrono::steady_clock::now() - T0).count();
    printf("%s nodes=%lld conflicts=%lld tokens=%zu sec=%.3f %s\n", verdict, nodesChecked, conflictsFound, toks.size(), el, why.c_str());
    return 0;
}
