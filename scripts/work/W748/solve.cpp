// W748 exact decision search: permanent-bit letter history (width m), arbitrary injective ranks,
// at most CAP distinct ranks, optional equal-rank (copy) constraints between panels.
// Branches only on the bit of a rank at its first use; every front is a panel walk whose
// history is fully known.  A front is blocked when its next rank has no bit yet ("pending").
// Lower bound: used + distinct pending + forced next ranks + maximum matching of the
// two-way next-rank pairs (one endpoint of every pair must be used; disjoint pairs cost one each).
// stdin: m cap nodelimit cpu_seconds certpath
//        inv rows for ids 1..(2<<m)-1, 82 ints each
//        npanels; per panel: len y_0..y_{len-1}
//        ncopy; per copy: pa pb t   (payload index t in both panels: equal ranks required)
// stdout: one line: status nodes leaves_cap leaves_copy maxdepth cpu  (status 0 empty, 1 witness, -1 capped)
//         if witness: a second line with 82 bits (-1 unused)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <ctime>
#include <vector>
#include <algorithm>
using namespace std;

static int M, CAP, NH;
static long long NODELIMIT;
static double CPULIMIT;
static int inv_[32][82];
static int NP;
static vector<vector<int>> Y;
static int NC;
static vector<int> CPa, CPb, CPt;
static vector<vector<int>> copyAt;  // copyAt[p][t] = copy index*2+side or -1
static FILE *cert = nullptr;
static long long nodes = 0, leafCap = 0, leafCopy = 0;
static int maxDepth = 0;
static bool capped = false, found = false;
static int witness[82];
static clock_t t0;
static unsigned long long rngs = 88172645463325252ULL;
static inline unsigned long long xr(){rngs^=rngs<<13;rngs^=rngs>>7;rngs^=rngs<<17;return rngs;}
static bool PROBE=false; static double probeW=1, probeSum=0; static int probeLeafDepth=0;

struct State {
  int8_t bit[82];
  int nused;
  int t[16], h[16];
  int8_t cr[40][2];
};

static inline int pushh(int h, int b) {
  int n = 1 << M;
  return h < n ? 2 * h + b : n + ((2 * h + b) % n);
}

// advance every front as far as known bits allow; return false on copy conflict
static bool propagate(State &s) {
  for (int p = 0; p < NP; p++) {
    int t = s.t[p], h = s.h[p];
    const vector<int> &y = Y[p];
    int L = (int)y.size();
    while (t < L) {
      int r = inv_[h][y[t]];
      int ci = copyAt[p][t];
      if (ci >= 0) {
        int c = ci >> 1, side = ci & 1;
        s.cr[c][side] = (int8_t)r;
        if (s.cr[c][1 - side] >= 0 && s.cr[c][1 - side] != r) { s.t[p] = t; s.h[p] = h; return false; }
      }
      int b = s.bit[r];
      if (b < 0) break;
      h = pushh(h, b);
      t++;
    }
    s.t[p] = t; s.h[p] = h;
  }
  return true;
}

static int maxMatching(int ne, int ea[], int eb[]) {
  // exact maximum matching by brute-force recursion (ne small)
  int best = 0;
  vector<int> used(82, 0);
  // simple recursion
  struct R {
    static void go(int i, int ne, int *ea, int *eb, vector<int> &used, int cur, int &best) {
      if (cur + (ne - i) <= best) return;
      if (i == ne) { best = max(best, cur); return; }
      if (!used[ea[i]] && !used[eb[i]]) {
        used[ea[i]] = used[eb[i]] = 1;
        go(i + 1, ne, ea, eb, used, cur + 1, best);
        used[ea[i]] = used[eb[i]] = 0;
      }
      go(i + 1, ne, ea, eb, used, cur, best);
    }
  };
  R::go(0, ne, ea, eb, used, 0, best);
  return best;
}

// lower bound on final number of used ranks; fills pend list.
// Pairs: for each front and each bit of its pending rank, follow the walk through ranks with known bits
// to the first other rank without a bit; that rank, if not pending, is a needed new rank.
// Strong (K=3): enumerate each front's paths over its first K unassigned ranks (branching on their bits),
// cost = distinct counted ranks (not used, not pending) incl. the rank it is blocked at after K branches;
// pack fronts with pairwise disjoint territories, add a matching of remaining pairs outside the territories.
#ifndef KDEF
#define KDEF 3
#endif
static int STRONGK = KDEF;
struct PathEnum {
  const State *s; const bool *inP; int p; int tf; int hf;
  int minCost; unsigned long long terr[2];
  int extraR[8]; int extraB[8]; int ne;
  int counted[8]; int nc;
  void addTerr(int r){ terr[r>>6] |= 1ULL<<(r&63); }
  bool onPath(int r, int &b){ for(int i=0;i<ne;i++) if(extraR[i]==r){b=extraB[i];return true;} return false; }
  void go(int t, int h, int depth){
    const vector<int> &y = Y[p]; int L=(int)y.size();
    while (t < L) {
      int r = inv_[h][y[t]];
      int b = s->bit[r];
      if (b < 0 && !onPath(r, b)) {
        bool cnt = !inP[r];
        bool dup=false; for(int i=0;i<nc;i++) if(counted[i]==r) dup=true;
        if (depth == STRONGK) {
          int c = nc + ((cnt && !dup) ? 1 : 0);
          if (cnt) addTerr(r);
          if (c < minCost) minCost = c;
          return;
        }
        if (cnt && !dup) { counted[nc++] = r; addTerr(r); }
        for (int bb = 0; bb < 2; bb++) {
          extraR[ne]=r; extraB[ne]=bb; ne++;
          go(t+1, pushh(h,bb), depth+1);
          ne--;
        }
        if (cnt && !dup) nc--;
        return;
      }
      h = pushh(h, b); t++;
    }
    if (nc < minCost) minCost = nc;
  }
};

static bool USESTRONG = true;
#ifndef SBS
#define SBS false
#endif
static bool SBSTRONG = SBS;

static int lowerBound(const State &s, int *pend, int &np, bool strong) {
  bool inP[82]; memset(inP, 0, sizeof inP);
  np = 0;
  for (int p = 0; p < NP; p++) {
    if (s.t[p] >= (int)Y[p].size()) continue;
    int r = inv_[s.h[p]][Y[p][s.t[p]]];
    if (!inP[r]) { inP[r] = true; pend[np++] = r; }
  }
  bool F[82]; memset(F, 0, sizeof F);
  int nf = 0;
  int ea[16], eb[16], ne = 0; int eFront[16];
  int pairA[16], pairB[16]; // per front: -1 none
  for (int p = 0; p < NP; p++) {
    pairA[p] = pairB[p] = -2;
    int t = s.t[p];
    if (t >= (int)Y[p].size()) continue;
    int q = inv_[s.h[p]][Y[p][t]];
    int z[2];
    for (int b = 0; b < 2; b++) {
      int tt = t + 1, h = pushh(s.h[p], b); z[b] = -1;
      const vector<int> &y = Y[p];
      while (tt < (int)y.size()) {
        int r = inv_[h][y[tt]];
        int bb = s.bit[r];
        if (r == q) bb = b;
        if (bb < 0) { z[b] = r; break; }
        h = pushh(h, bb); tt++;
      }
    }
    // z[b] = -1: panel ends; needed only if not pending
    bool n0 = z[0] >= 0 && !inP[z[0]], n1 = z[1] >= 0 && !inP[z[1]];
    if (!(n0 && n1)) continue;
    if (z[0] == z[1]) { if (!F[z[0]]) { F[z[0]] = true; nf++; } continue; }
    ea[ne] = z[0]; eb[ne] = z[1]; eFront[ne] = p; ne++;
  }
  int fa[16], fb[16], nfe = 0;
  for (int i = 0; i < ne; i++) {
    if (F[ea[i]] || F[eb[i]]) continue;
    int a = min(ea[i], eb[i]), b = max(ea[i], eb[i]);
    bool dup = false;
    for (int j = 0; j < nfe; j++) if (fa[j] == a && fb[j] == b) dup = true;
    if (!dup) { fa[nfe] = a; fb[nfe] = b; nfe++; }
  }
  int best = nf + maxMatching(nfe, fa, fb);
  if (strong) {
    // per-front path enumeration
    int mc[16]; unsigned long long T0[16], T1[16]; int key[16];
    int nfr = 0;
    for (int p = 0; p < NP; p++) {
      if (s.t[p] >= (int)Y[p].size()) continue;
      // skip duplicate fronts (same panel position and history and same y-suffix handled as separate; dedupe by territory equality below)
      PathEnum E; E.s=&s; E.inP=inP; E.p=p; E.minCost=1<<30; E.terr[0]=E.terr[1]=0; E.ne=0; E.nc=0;
      E.go(s.t[p], s.h[p], 0);
      if (E.minCost <= 0) continue;
      mc[nfr] = E.minCost; T0[nfr] = E.terr[0]; T1[nfr] = E.terr[1]; key[nfr] = p; nfr++;
    }
    // greedy packing: highest cost, then smallest territory
    int idx[16]; for (int i=0;i<nfr;i++) idx[i]=i;
    sort(idx, idx+nfr, [&](int a, int b){
      if (mc[a]!=mc[b]) return mc[a]>mc[b];
      int pa=__builtin_popcountll(T0[a])+__builtin_popcountll(T1[a]);
      int pb=__builtin_popcountll(T0[b])+__builtin_popcountll(T1[b]);
      if (pa!=pb) return pa<pb; return a<b; });
    unsigned long long S0=0, S1=0; int sum=0;
    for (int k=0;k<nfr;k++){ int i=idx[k];
      if ((T0[i]&S0)||(T1[i]&S1)) continue;
      S0|=T0[i]; S1|=T1[i]; sum+=mc[i]; }
    // residual matching of pair edges (and forced singletons) outside packed territories
    auto inS=[&](int r){ return (r<64)? ((S0>>r)&1ULL) : ((S1>>(r-64))&1ULL); };
    int ga[16], gb[16], ng=0, nf2=0; bool F2[82]; memset(F2,0,sizeof F2);
    for (int r=0;r<82;r++) if (F[r] && !inS(r)) { F2[r]=true; nf2++; }
    for (int i=0;i<ne;i++){
      if (inS(ea[i])||inS(eb[i])) continue;
      if (F2[ea[i]]||F2[eb[i]]) continue;
      int a=min(ea[i],eb[i]), b=max(ea[i],eb[i]); bool dup=false;
      for (int j=0;j<ng;j++) if (ga[j]==a&&gb[j]==b) dup=true;
      if(!dup){ga[ng]=a;gb[ng]=b;ng++;}
    }
    int alt = sum + nf2 + maxMatching(ng, ga, gb);
    if (alt > best) best = alt;
  }
  return s.nused + np + best;
}

static void certWrite(const char *fmt, int a) {
  if (cert) fprintf(cert, fmt, a);
}

// returns true if witness found (stop)
static bool solve(State &s, int depth) {
  nodes++;
  if (depth > maxDepth) maxDepth = depth;
  if ((nodes & 1023) == 0) {
    double cpu = double(clock() - t0) / CLOCKS_PER_SEC;
    if (cpu > CPULIMIT || nodes > NODELIMIT) capped = true;
  }
  if (capped) return false;
  if (!propagate(s)) { leafCopy++; certWrite("X\n", 0); return false; }
  int pend[16], np;
  int lb = lowerBound(s, pend, np, USESTRONG);
  if (np == 0) {
    found = true;
    for (int r = 0; r < 82; r++) witness[r] = s.bit[r];
    certWrite("W\n", 0);
    return true;
  }
  if (lb > CAP) { leafCap++; certWrite("C %d\n", lb); return false; }
  // strong branching: pick pending rank whose children close most / have highest bounds
  int bestq = pend[0]; long long bestScore = -1;
  if (np > 1) {
    for (int i = 0; i < np; i++) {
      int q = pend[i];
      long long score = 0; int mn = 1 << 30;
      for (int b = 0; b < 2; b++) {
        State c = s; c.bit[q] = (int8_t)b; c.nused++;
        int v;
        if (!propagate(c)) v = 1000;
        else { int pp[16], n2; v = lowerBound(c, pp, n2, SBSTRONG); if (n2 == 0) v = -1000; if (v > CAP) v = 1000; }
        mn = min(mn, v); score += v;
      }
      long long sc = (long long)mn * 4096 + score;
      if (sc > bestScore) { bestScore = sc; bestq = q; }
    }
  }
  if (PROBE) {
    int b = (int)(xr() & 1);
    State c = s; c.bit[bestq] = (int8_t)b; c.nused++;
    probeW *= 2; probeSum += probeW;
    return solve(c, depth + 1);
  }
  if (cert) fprintf(cert, "B %d\n", bestq);
  for (int b = 0; b < 2; b++) {
    State c = s; c.bit[bestq] = (int8_t)b; c.nused++;
    if (solve(c, depth + 1)) return true;
    if (capped) return false;
  }
  return false;
}

int main() {
  char certpath[1024];
  if (scanf("%d %d %lld %lf %1023s", &M, &CAP, &NODELIMIT, &CPULIMIT, certpath) != 5) return 2;
  NH = 2 << M;
  for (int h = 1; h < NH; h++) for (int i = 0; i < 82; i++) if (scanf("%d", &inv_[h][i]) != 1) return 3;
  if (scanf("%d", &NP) != 1 || NP > 16) return 4;
  Y.resize(NP);
  for (int p = 0; p < NP; p++) {
    int L; if (scanf("%d", &L) != 1) return 5;
    Y[p].resize(L);
    for (int t = 0; t < L; t++) if (scanf("%d", &Y[p][t]) != 1) return 6;
  }
  if (scanf("%d", &NC) != 1 || NC > 40) return 7;
  copyAt.assign(NP, vector<int>());
  for (int p = 0; p < NP; p++) copyAt[p].assign(Y[p].size() + 1, -1);
  for (int c = 0; c < NC; c++) {
    int a, b, t; if (scanf("%d %d %d", &a, &b, &t) != 3) return 8;
    CPa.push_back(a); CPb.push_back(b); CPt.push_back(t);
    if (t < (int)Y[a].size()) copyAt[a][t] = 2 * c;
    if (t < (int)Y[b].size()) copyAt[b][t] = 2 * c + 1;
  }
  if (strcmp(certpath, "-") != 0) {
    cert = fopen(certpath, "w");
    if (!cert) return 9;
    static char buf[1 << 20];
    setvbuf(cert, buf, _IOFBF, sizeof buf);
  }
  State s;
  memset(s.bit, -1, sizeof s.bit);
  s.nused = 0;
  for (int p = 0; p < NP; p++) { s.t[p] = 0; s.h[p] = 1; }
  memset(s.cr, -1, sizeof s.cr);
  t0 = clock();
  if (NODELIMIT < 0) {
    PROBE = true; long long np = -NODELIMIT; double tot = 0, mx = 0; long long wit = 0;
    for (long long i = 0; i < np; i++) { probeW = 1; probeSum = 1; found = false; State c = s; if (solve(c, 0)) wit++; tot += probeSum; mx = max(mx, probeSum); }
    printf("PROBE %lld mean_nodes %.4g max %.4g witnesses %lld cpu %.2f\n", np, tot / np, mx, wit, double(clock() - t0) / CLOCKS_PER_SEC);
    return 0;
  }
  bool w = solve(s, 0);
  double cpu = double(clock() - t0) / CLOCKS_PER_SEC;
  if (cert) fclose(cert);
  int status = w ? 1 : (capped ? -1 : 0);
  printf("%d %lld %lld %lld %d %.3f\n", status, nodes, leafCap, leafCopy, maxDepth, cpu);
  if (w) { for (int r = 0; r < 82; r++) printf("%d ", witness[r]); printf("\n"); }
  return 0;
}
