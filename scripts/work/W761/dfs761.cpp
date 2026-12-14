// W761 implementation 2: independent exact decision by depth-first search on the current column union.
// Input (stdin, text): A cap seconds m / T / T rows of m ints (forward rows P[t]) / T ints k[t] / E / E lines "g t y".
// Masks are built here by FORWARD lookup: column c with (P[t][c] + h + k[t]) mod 82 == y (no inverse table).
// Output: "REJECT nodes", "UNKNOWN nodes" or "FEASIBLE nodes union_size" then one line "g h" per predecessor.
#include <cstdio>
#include <cstdint>
#include <vector>
#include <map>
#include <set>
#include <algorithm>
#include <unordered_set>
#include <ctime>

struct B128 { uint64_t lo, hi; };
static inline B128 OR(B128 a, B128 b) { return {a.lo | b.lo, a.hi | b.hi}; }
static inline bool SUB(B128 a, B128 b) { return ((a.lo & ~b.lo) | (a.hi & ~b.hi)) == 0; }  // a subset of b
static inline int PC(B128 a) { return __builtin_popcountll(a.lo) + __builtin_popcountll(a.hi); }
static inline B128 ANDN(B128 a, B128 b) { return {a.lo & ~b.lo, a.hi & ~b.hi}; }
struct H128 { size_t operator()(const B128& a) const { return a.lo * 0x9E3779B97F4A7C15ULL ^ (a.hi + 0x632BE59BD9B4E019ULL + (a.lo << 6)); } };
struct E128 { bool operator()(const B128& a, const B128& b) const { return a.lo == b.lo && a.hi == b.hi; } };

int M = 82;
int A; long long CAP; const int LOOK = 6; double SECONDS; clock_t T0;
struct Opt { B128 m; int h; };
std::vector<int> fg;                       // family glyph
std::vector<std::vector<Opt>> fam;         // options per family
std::unordered_set<B128, H128, E128> failed;
long long nodes = 0; bool capped = false;
std::vector<int> chosen;                   // chosen shift per family, -1 unset

int dfs(B128 U) {  // 1 success, 0 fail, -1 cap
    nodes++;
    if (nodes > CAP || ((nodes & 1023) == 0 && double(clock() - T0) / CLOCKS_PER_SEC > SECONDS)) { capped = true; return -1; }
    int u = PC(U);
    int best = -1, bestCount = 1 << 30, bestGrow = -1;
    for (size_t f = 0; f < fam.size(); f++) {
        if (chosen[f] >= 0) continue;
        int cnt = 0, mg = 1 << 30; bool sat = false;
        for (auto& o : fam[f]) {
            if (SUB(o.m, U)) { sat = true; break; }
            int g = PC(ANDN(o.m, U));
            if (u + g <= A) { cnt++; mg = std::min(mg, g); }
        }
        if (sat) continue;
        if (cnt == 0) return 0;
        if (cnt < bestCount || (cnt == bestCount && mg > bestGrow)) { best = (int)f; bestCount = cnt; bestGrow = mg; }
    }
    if (best < 0) return 1;
    // Exact pairwise look-ahead (necessary condition): among the LOOK unsatisfied families with the fewest
    // fitting options, every pair must have two fitting options whose joint union stays within A.
    {
        std::vector<std::pair<int, int>> cand;  // (fit count, family)
        for (size_t f = 0; f < fam.size(); f++) {
            if (chosen[f] >= 0) continue;
            int cnt = 0; bool sat = false;
            for (auto& o : fam[f]) { if (SUB(o.m, U)) { sat = true; break; } if (u + PC(ANDN(o.m, U)) <= A) cnt++; }
            if (!sat) cand.push_back({cnt, (int)f});
        }
        std::sort(cand.begin(), cand.end());
        if ((int)cand.size() > LOOK) cand.resize(LOOK);
        std::vector<std::vector<B128>> fl(cand.size());
        for (size_t i = 0; i < cand.size(); i++)
            for (auto& o : fam[cand[i].second]) if (u + PC(ANDN(o.m, U)) <= A) fl[i].push_back(ANDN(o.m, U));
        for (size_t i = 0; i < cand.size(); i++)
            for (size_t j = i + 1; j < cand.size(); j++) {
                bool ok = false;
                for (auto& a : fl[i]) { for (auto& b : fl[j]) if (u + PC(OR(a, b)) <= A) { ok = true; break; } if (ok) break; }
                if (!ok) return 0;
            }
    }
    std::vector<std::pair<int, int>> fit;
    for (size_t i = 0; i < fam[best].size(); i++) {
        int g = PC(ANDN(fam[best][i].m, U));
        if (u + g <= A) fit.push_back({g, (int)i});
    }
    std::sort(fit.begin(), fit.end());
    for (auto& gi : fit) {
        B128 U2 = OR(U, fam[best][gi.second].m);
        if (failed.count(U2)) continue;
        chosen[best] = fam[best][gi.second].h;
        int r = dfs(U2);
        if (r == 1) return 1;
        chosen[best] = -1;
        if (r < 0) return -1;
        failed.insert(U2);
    }
    return 0;
}

int main() {
    int T;
    if (scanf("%d %lld %lf %d", &A, &CAP, &SECONDS, &M) != 4) return 2;
    if (scanf("%d", &T) != 1) return 2;
    std::vector<std::vector<int>> P(T, std::vector<int>(M));
    for (int t = 0; t < T; t++) for (int c = 0; c < M; c++) if (scanf("%d", &P[t][c]) != 1) return 2;
    std::vector<int> k(T);
    for (int t = 0; t < T; t++) if (scanf("%d", &k[t]) != 1) return 2;
    int E; if (scanf("%d", &E) != 1) return 2;
    std::map<int, std::set<std::pair<int, int>>> ev;
    for (int e = 0; e < E; e++) { int g, t, y; if (scanf("%d %d %d", &g, &t, &y) != 3) return 2; ev[g].insert({t, y}); }
    T0 = clock();
    for (auto& kv : ev) {
        std::vector<Opt> opts;
        for (int h = 0; h < M; h++) {
            B128 m = {0, 0};
            for (auto& ty : kv.second) {
                int t = ty.first, y = ty.second, hit = -1, nh = 0;
                for (int c = 0; c < M; c++) if ((P[t][c] + h + k[t]) % M == y) { hit = c; nh++; }
                if (nh != 1) { fprintf(stderr, "not a permutation\n"); return 3; }
                if (hit < 64) m.lo |= 1ULL << hit; else m.hi |= 1ULL << (hit - 64);
            }
            if (PC(m) <= A) opts.push_back({m, h});
        }
        // dedupe and drop supersets
        std::sort(opts.begin(), opts.end(), [](const Opt& a, const Opt& b) {
            int pa = PC(a.m), pb = PC(b.m); if (pa != pb) return pa < pb;
            if (a.m.hi != b.m.hi) return a.m.hi < b.m.hi; if (a.m.lo != b.m.lo) return a.m.lo < b.m.lo; return a.h < b.h; });
        std::vector<Opt> kept;
        for (auto& o : opts) {
            bool dom = false;
            for (auto& q : kept) if (SUB(q.m, o.m)) { dom = true; break; }
            if (!dom) kept.push_back(o);
        }
        if (kept.empty()) { printf("REJECT 0\n"); return 0; }
        fg.push_back(kv.first);
        fam.push_back(kept);
    }
    chosen.assign(fam.size(), -1);
    int r = dfs({0, 0});
    if (r < 0) { printf("UNKNOWN %lld\n", nodes); return 0; }
    if (r == 0) { printf("REJECT %lld\n", nodes); return 0; }
    B128 Uf = {0, 0};
    for (size_t f = 0; f < fam.size(); f++) if (chosen[f] >= 0) for (auto& o : fam[f]) if (o.h == chosen[f]) { Uf = OR(Uf, o.m); break; }
    for (size_t f = 0; f < fam.size(); f++) if (chosen[f] < 0) for (auto& o : fam[f]) if (SUB(o.m, Uf)) { chosen[f] = o.h; break; }
    printf("FEASIBLE %lld %d\n", nodes, PC(Uf));
    for (size_t f = 0; f < fam.size(); f++) printf("%d %d\n", fg[f], chosen[f]);
    return 0;
}
