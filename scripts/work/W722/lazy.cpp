// W722 primary: relaxed lazy search (R-lazy) for "free swap partner at every space".
// Reads input file: line1 = number of panels P; then P lines "n c_0 ... c_{n-1}" (payload cards);
// then line "U0_0 ... U0_82" per cell is NOT read here; cells are given as: deck slot->card (83 ints) on one line,
// followed by queries "d h A mode" where mode 0 = each panel alone, 1 = joint (all panels, given order), 2 = joint subset
// with explicit panel list and per-panel clock limits.
// Output one JSON line per query.
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <fstream>
#include <unordered_set>
#include <algorithm>
using namespace std;
typedef unsigned long long u64;
static const int N = 83; int NN = 83; // runtime modulus (tiny controls use smaller decks)

struct Bank {
    u64 lo = 0, hi = 0;
    bool has(int v) const { return v < 64 ? (lo >> v) & 1 : (hi >> (v - 64)) & 1; }
    void add(int v) { if (v < 64) lo |= 1ULL << v; else hi |= 1ULL << (v - 64); }
    int size() const { return __builtin_popcountll(lo) + __builtin_popcountll(hi); }
};
int A;
// maximum independent set on path 0..82 containing B (B assumed independent)
int maxext(const Bank &B) {
    int total = B.size();
    int run = 0;
    for (int v = 0; v < NN; v++) {
        bool blocked = B.has(v) || (v > 0 && B.has(v - 1)) || (v < NN - 1 && B.has(v + 1));
        if (blocked) { total += (run + 1) / 2; run = 0; }
        else run++;
    }
    total += (run + 1) / 2;
    return total;
}
bool addable(const Bank &B, int v) {
    if (B.has(v)) return true;
#ifdef WIDTH_ONLY
    return B.size() + 1 <= A;   // follow-up: width only, no safety rule, no extension test
#endif
    if (v >= 1 && B.has(v - 1)) return false;
    if (v <= NN - 2 && B.has(v + 1)) return false;
    if (B.size() + 1 > A) return false;
    Bank C = B; C.add(v);
    return maxext(C) >= A;
}

struct Panel { vector<int> c; vector<vector<char>> fut; int n; };
vector<Panel> panels;
vector<vector<int>> hint; // optional true readers per panel (ordering only)
vector<int> order;    // panels to process in order
vector<int> limit;    // clock limit per processed panel (exclusive)
int U0[N];
long long nodes, cap; bool capped; bool lastFail; int deepest_p, deepest_t;

struct St {
    signed char st[N];   // -1 FREE, else U
    short lr[N];         // last read clock, -1 none
    vector<short> tok;   // open token clocks
};
struct H128 { u64 a, b; bool operator==(const H128&o) const { return a == o.a && b == o.b; } };
struct HH { size_t operator()(const H128&h) const { return h.a ^ (h.b * 0x9E3779B97F4A7C15ULL); } };
unordered_set<H128, HH> failed;
static inline u64 mix(u64 x) { x += 0x9E3779B97F4A7C15ULL; x = (x ^ (x >> 30)) * 0xBF58476D1CE4E5B9ULL; x = (x ^ (x >> 27)) * 0x94D049BB133111EBULL; return x ^ (x >> 31); }

H128 key(int pi, int t, const Bank &B, const St &s) {
    u64 a = mix(pi * 1000 + t), b = mix(a ^ 0x1234567ULL);
    a = mix(a ^ B.lo); b = mix(b ^ B.hi ^ 0xabcdefULL);
    const Panel &P = panels[order[pi]];
    for (int c = 0; c < NN; c++) if (P.fut[t][c]) {
        u64 x = (u64)(c + 1) * 1000003ULL + (u64)(s.st[c] + 2) * 131ULL + (u64)(s.lr[c] + 2);
        a = mix(a ^ x); b = mix(b + x * 0x2545F4914F6CDD1DULL);
    }
    for (short k : s.tok) { a = mix(a ^ (0x77ULL + k)); b = mix(b + 0x55ULL * (k + 7)); }
    return {a, b};
}
void normalize(int pi, int t, St &s) {
    // drop tokens no future card can use
    const Panel &P = panels[order[pi]];
    vector<short> keep;
    for (short k : s.tok) {
        bool any = false;
        for (int c = 0; c < NN && !any; c++) if (P.fut[t][c] && s.lr[c] < k) any = true;
        if (any) keep.push_back(k);
    }
    s.tok.swap(keep);
}
void resetPanel(St &s) { for (int c = 0; c < NN; c++) { s.st[c] = U0[c]; s.lr[c] = -1; } s.tok.clear(); }

bool dfs(int pi, int t, Bank B, St s);
bool step(int pi, int t, const Bank &B, St &s) { return dfs(pi, t + 1, B, s); }

bool dfs(int pi, int t, Bank B, St s) {
    if (capped) return true; // treat as unknown -> stop
    const Panel &P = panels[order[pi]];
    if (pi > deepest_p || (pi == deepest_p && t > deepest_t)) { deepest_p = pi; deepest_t = t; }
    if (t >= limit[pi]) {
#ifdef WIDTH_ONLY
        if (pi + 1 == (int)order.size()) return B.size() <= A;
#else
        if (pi + 1 == (int)order.size()) return maxext(B) >= A && B.size() <= A;
#endif
        St r; resetPanel(r);
        return dfs(pi + 1, 0, B, r);
    }
    normalize(pi, t, s);
    H128 k = key(pi, t, B, s);
    if (failed.count(k)) return false;
    if (++nodes > cap) { capped = true; return true; }
    int Y = P.c[t];
    bool again = false; // Y read later in this panel (within limit)
    for (int u = t + 1; u < limit[pi]; u++) if (P.c[u] == Y) { again = true; break; }
    bool ok = false;
    if (s.st[Y] < 0) {
        // FREE read
        { St z = s; z.lr[Y] = t; z.tok.push_back(t); if (step(pi, t, B, z)) ok = true; }
        if (!ok) {
            if (!again) {
                bool hasNZ = (B.lo & ~1ULL) || B.hi;
                if (hasNZ) { St z = s; z.lr[Y] = t; z.st[Y] = 0; if (step(pi, t, B, z)) ok = true; }
                else {
                    for (int v = 2; v < NN && !ok; v++) if (addable(B, v)) {
                        Bank C = B; C.add(v); St z = s; z.lr[Y] = t; z.st[Y] = 0;
                        if (step(pi, t, C, z)) ok = true;
                    }
                }
            } else {
                // hinted reader first (ordering only), then existing members, then new ones
                int hv = (!hint.empty() && !hint[order[pi]].empty()) ? hint[order[pi]][t] : -1;
                if (hv > 0 && addable(B, hv)) {
                    Bank C = B; C.add(hv); St z = s; z.lr[Y] = t; z.st[Y] = (hv + t) % NN;
                    if (step(pi, t, C, z)) ok = true;
                }
                for (int pass = 0; pass < 2 && !ok; pass++)
                    for (int v = 1; v < NN && !ok; v++) {
                        if ((pass == 0) != B.has(v)) continue;
                        if (!addable(B, v)) continue;
                        Bank C = B; C.add(v); St z = s; z.lr[Y] = t; z.st[Y] = (v + t) % NN;
                        if (step(pi, t, C, z)) ok = true;
                    }
            }
        }
    } else {
        int U = s.st[Y];
        int v = ((U - t) % NN + NN) % NN;
        int hv = (!hint.empty() && !hint[order[pi]].empty()) ? hint[order[pi]][t] : -1;
        if (hv >= 0 && hv != v) {
            for (size_t i = 0; i < s.tok.size() && !ok; i++) {
                int sk = s.tok[i];
                if (s.lr[Y] >= sk) continue;
                int w = ((sk - t) % NN + NN) % NN;
                if (w != hv) continue;
                St z = s; z.tok.erase(z.tok.begin() + i); z.lr[Y] = t;
                if (w == 0) { z.st[Y] = -1; z.tok.push_back(t); if (step(pi, t, B, z)) ok = true; }
                else if (addable(B, w)) { Bank C = B; C.add(w); z.st[Y] = sk % NN; if (step(pi, t, C, z)) ok = true; }
            }
        }
        if (ok) {}
        else if (v == 0) { St z = s; z.st[Y] = -1; z.lr[Y] = t; z.tok.push_back(t); if (step(pi, t, B, z)) ok = true; }
        else if (addable(B, v)) { Bank C = B; C.add(v); St z = s; z.lr[Y] = t; if (step(pi, t, C, z)) ok = true; }
        // token claims
        for (size_t i = 0; i < s.tok.size() && !ok; i++) {
            int sk = s.tok[i];
            if (s.lr[Y] >= sk) continue;
            int w = ((sk - t) % NN + NN) % NN;
            St z = s; z.tok.erase(z.tok.begin() + i); z.lr[Y] = t;
            if (w == 0) { z.st[Y] = -1; z.tok.push_back(t); if (step(pi, t, B, z)) ok = true; }
            else if (addable(B, w)) { Bank C = B; C.add(w); z.st[Y] = sk % NN; if (step(pi, t, C, z)) ok = true; }
        }
    }
    if (!ok && !capped) failed.insert(k);
    return ok;
}

int main(int argc, char **argv) {
    // usage: lazy panels.txt queries.txt cap
    ifstream pf(argv[1]);
    int P; pf >> NN >> P; panels.resize(P);
    for (auto &p : panels) {
        pf >> p.n; p.c.resize(p.n); for (auto &x : p.c) pf >> x;
        p.fut.assign(p.n + 1, vector<char>(N, 0));
        for (int t = p.n - 1; t >= 0; t--) { p.fut[t] = p.fut[t + 1]; p.fut[t][p.c[t]] = 1; }
    }
    long long CAP = atoll(argv[3]);
    ifstream qf(argv[2]);
    string tag; int slot2card[N];
    while (qf >> tag) {
        if (tag == "deck") { for (int i = 0; i < NN; i++) qf >> slot2card[i]; continue; }
        if (tag == "hint") {
            hint.assign(panels.size(), vector<int>());
            for (auto &p : panels) { int L; qf >> L; vector<int> hv(L); for (auto &x : hv) qf >> x; hint[&p - &panels[0]] = hv; }
            continue;
        }
        if (tag == "nohint") { hint.clear(); continue; }
        if (tag == "panels") {
            hint.clear();
            int P2; qf >> NN >> P2; panels.assign(P2, Panel());
            for (auto &p : panels) {
                qf >> p.n; p.c.resize(p.n); for (auto &x : p.c) qf >> x;
                p.fut.assign(p.n + 1, vector<char>(N, 0));
                for (int t = p.n - 1; t >= 0; t--) { p.fut[t] = p.fut[t + 1]; p.fut[t][p.c[t]] = 1; }
            }
            continue;
        }
        // query: d h A mode k [panel limit]*k
        int d, h, mode, kk; qf >> d >> h >> A >> mode >> kk;
        vector<int> ps(kk), ls(kk);
        for (int i = 0; i < kk; i++) qf >> ps[i] >> ls[i];
        int invd = 1; while ((invd * d) % NN != 1) invd++;
        for (int sl = 0; sl < NN; sl++) U0[slot2card[sl]] = (((sl - h) % NN + NN) % NN) * invd % NN;
        printf("{\"d\":%d,\"h\":%d,\"A\":%d,\"mode\":%d,\"res\":[", d, h, A, mode);
        auto run = [&](vector<int> o, vector<int> l) {
            order = o; limit = l; failed.clear(); nodes = 0; cap = CAP; capped = false; deepest_p = 0; deepest_t = -1;
            for (size_t i = 0; i < l.size(); i++) limit[i] = min(l[i], panels[o[i]].n);
            Bank B; B.add(0); St s; resetPanel(s);
            bool ok = dfs(0, 0, B, s);
            lastFail = !capped && !ok;
            printf("{\"v\":\"%s\",\"nodes\":%lld,\"dp\":%d,\"dt\":%d}", capped ? "CAP" : (ok ? "PASS" : "FAIL"), nodes, o[deepest_p], deepest_t);
        };
        if (mode == 0) {
            for (int i = 0; i < kk; i++) { if (i) printf(","); run({ps[i]}, {ls[i]}); }
        } else if (mode == 3) {
            // first-fail: panels alone in the given order, stop at the first FAIL; if none fails, joint search
            bool anyfail = false;
            for (int i = 0; i < kk && !anyfail; i++) {
                if (i) printf(",");
                run({ps[i]}, {ls[i]});
                anyfail = lastFail;
            }
            if (!anyfail) { printf(","); run(ps, ls); }
        } else run(ps, ls);
        printf("]}\n");
        fflush(stdout);
    }
}
