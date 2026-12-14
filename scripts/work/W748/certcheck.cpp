// Independent certificate checker (C++ port of check.py, physical lists, glyph inputs).
// Ranks come from physical forward lists: L = B minus previous glyph, then for each history bit oldest first
// gather new[i]=old[row[i]] or scatter new[row[i]]=old[i] with the RAW rows; rank = position of the glyph.
// stdin: m cap prev0 dir(0 gather,1 scatter) K
//        B (83 ints) ; raw rows 2 x 82 ; npanels ; per panel: len glyphs... ; ncopy ; (pa pb t)...
// argv[1]: certificate. Output: "EMPTY nodes cap_leaves copy_leaves" / "WITNESS ..." or "FAIL reason line".
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <set>
#include <algorithm>
using namespace std;

static int M, CAP, PREV0, DIR, K, NCARD;
static int B[83], RAW[2][82];
static unsigned char rankOf[83][16][83];
static int NP;
static vector<vector<int>> W;
static vector<int> CA, CB, CT;
static vector<vector<int>> copyAt;
static vector<string> lines;
static size_t li = 0;
static long long nodes = 0, capLeaves = 0, copyLeaves = 0;

static int push(int h, int b) { int n = 1 << M; return h < n ? 2 * h + b : n + (2 * h + b) % n; }

static void build() {
  int n = NCARD - 1;
  for (int prev = 0; prev < NCARD; prev++) {
    for (int h = 1; h < (2 << M); h++) {
      vector<int> L;
      for (int i = 0; i < NCARD; i++) if (B[i] != prev) L.push_back(B[i]);
      if ((int)L.size() != n) continue;  // prev not a card (unused)
      // bits of h after the leading 1, oldest first
      int nb = 0; while ((1 << (nb + 1)) <= h) nb++;
      for (int k = nb - 1; k >= 0; k--) {
        int bit = (h >> k) & 1;
        vector<int> nw(n);
        for (int i = 0; i < n; i++) {
          if (DIR == 0) nw[i] = L[RAW[bit][i]];
          else nw[RAW[bit][i]] = L[i];
        }
        L = nw;
      }
      for (int i = 0; i < 83; i++) rankOf[prev][h][i] = 255;
      for (int i = 0; i < n; i++) rankOf[prev][h][L[i]] = (unsigned char)i;
    }
  }
}

struct St { signed char bit[82]; int nused; int t[16], h[16]; int cr[40][2]; };

static inline int prevAt(int p, int t) { return t == 0 ? PREV0 : W[p][t - 1]; }
static inline int rk(int p, int t, int h) { int r = rankOf[prevAt(p, t)][h][W[p][t]]; if (r == 255) { printf("FAIL bad-glyph\n"); exit(1);} return r; }

static bool propagate(St &s) {
  for (int p = 0; p < NP; p++) {
    int t = s.t[p], h = s.h[p], L = (int)W[p].size();
    while (t < L) {
      int r = rk(p, t, h);
      int ci = copyAt[p][t];
      if (ci >= 0) {
        int c = ci >> 1, side = ci & 1;
        s.cr[c][side] = r;
        if (s.cr[c][1 - side] >= 0 && s.cr[c][1 - side] != r) { s.t[p] = t; s.h[p] = h; return false; }
      }
      if (s.bit[r] < 0) break;
      h = push(h, s.bit[r]); t++;
    }
    s.t[p] = t; s.h[p] = h;
  }
  return true;
}

static int matching(vector<pair<int,int>> e) {
  sort(e.begin(), e.end()); e.erase(unique(e.begin(), e.end()), e.end());
  int best = 0; vector<char> used(82, 0);
  struct G { static void go(size_t i, vector<pair<int,int>> &e, vector<char> &u, int cur, int &best) {
    if (cur + (int)(e.size() - i) <= best) return;
    if (i == e.size()) { best = max(best, cur); return; }
    if (!u[e[i].first] && !u[e[i].second]) { u[e[i].first] = u[e[i].second] = 1; go(i + 1, e, u, cur + 1, best); u[e[i].first] = u[e[i].second] = 0; }
    go(i + 1, e, u, cur, best); } };
  G::go(0, e, used, 0, best);
  return best;
}

static set<int> Pset;
static const St *cur;
static int pathMin; static set<int> terr;
static void go(int p, int t, int h, int depth, vector<pair<int,int>> &extra, vector<int> &counted) {
  int L = (int)W[p].size();
  while (t < L) {
    int r = rk(p, t, h);
    int b = cur->bit[r];
    if (b < 0) for (auto &e : extra) if (e.first == r) b = e.second;
    if (b < 0) {
      bool cnt = !Pset.count(r);
      bool dup = find(counted.begin(), counted.end(), r) != counted.end();
      if (depth == K) {
        if (cnt) terr.insert(r);
        pathMin = min(pathMin, (int)counted.size() + ((cnt && !dup) ? 1 : 0));
        return;
      }
      bool add = cnt && !dup;
      if (cnt) terr.insert(r);
      if (add) counted.push_back(r);
      for (int bb = 0; bb < 2; bb++) {
        extra.push_back({r, bb});
        go(p, t + 1, push(h, bb), depth + 1, extra, counted);
        extra.pop_back();
      }
      if (add) counted.pop_back();
      return;
    }
    h = push(h, b); t++;
  }
  pathMin = min(pathMin, (int)counted.size());
}

static int bound(const St &s) {
  Pset.clear();
  for (int p = 0; p < NP; p++) if (s.t[p] < (int)W[p].size()) Pset.insert(rk(p, s.t[p], s.h[p]));
  set<int> forced; vector<pair<int,int>> edges;
  for (int p = 0; p < NP; p++) {
    int t = s.t[p], L = (int)W[p].size();
    if (t >= L) continue;
    int q = rk(p, t, s.h[p]);
    int z[2];
    for (int b = 0; b < 2; b++) {
      int tt = t + 1, h = push(s.h[p], b); z[b] = -1;
      while (tt < L) {
        int r = rk(p, tt, h);
        int bb = (r == q) ? b : s.bit[r];
        if (bb < 0) { z[b] = r; break; }
        h = push(h, bb); tt++;
      }
    }
    if (z[0] < 0 || z[1] < 0 || Pset.count(z[0]) || Pset.count(z[1])) continue;
    if (z[0] == z[1]) forced.insert(z[0]); else edges.push_back({min(z[0], z[1]), max(z[0], z[1])});
  }
  vector<pair<int,int>> e1;
  for (auto &e : edges) if (!forced.count(e.first) && !forced.count(e.second)) e1.push_back(e);
  int best = (int)forced.size() + matching(e1);
  // strong
  struct Fr { int mc; set<int> terr; int p; };
  vector<Fr> fr;
  cur = &s;
  for (int p = 0; p < NP; p++) {
    if (s.t[p] >= (int)W[p].size()) continue;
    pathMin = 1 << 30; terr.clear();
    vector<pair<int,int>> extra; vector<int> counted;
    go(p, s.t[p], s.h[p], 0, extra, counted);
    if (pathMin > 0) fr.push_back({pathMin, terr, p});
  }
  sort(fr.begin(), fr.end(), [](const Fr &a, const Fr &b) {
    if (a.mc != b.mc) return a.mc > b.mc;
    if (a.terr.size() != b.terr.size()) return a.terr.size() < b.terr.size();
    return a.p < b.p; });
  set<int> S; int total = 0;
  for (auto &f : fr) {
    bool clash = false; for (int r : f.terr) if (S.count(r)) { clash = true; break; }
    if (clash) continue;
    for (int r : f.terr) S.insert(r);
    total += f.mc;
  }
  set<int> f2; for (int r : forced) if (!S.count(r)) f2.insert(r);
  vector<pair<int,int>> res;
  for (auto &e : edges) if (!S.count(e.first) && !S.count(e.second) && !f2.count(e.first) && !f2.count(e.second)) res.push_back(e);
  best = max(best, total + (int)f2.size() + matching(res));
  return s.nused + (int)Pset.size() + best;
}

static void fail(const char *why) { printf("FAIL %s at cert line %zu\n", why, li); exit(1); }

static bool node(St s) {
  nodes++;
  if (li >= lines.size()) fail("truncated");
  const string &ln = lines[li++];
  bool ok = propagate(s);
  char ty = ln[0];
  if (ty == 'X') { if (ok) fail("copy conflict not reproduced"); copyLeaves++; return false; }
  if (!ok) fail("unclaimed copy conflict");
  vector<int> pend;
  for (int p = 0; p < NP; p++) if (s.t[p] < (int)W[p].size()) pend.push_back(rk(p, s.t[p], s.h[p]));
  if (ty == 'W') { if (!pend.empty() || s.nused > CAP) fail("bad witness"); return true; }
  if (ty == 'C') { int lb = bound(s); if (lb <= CAP) fail("bound not reproduced"); capLeaves++; return false; }
  if (ty != 'B') fail("bad line");
  int q = atoi(ln.c_str() + 2);
  if (find(pend.begin(), pend.end(), q) == pend.end() || s.bit[q] >= 0) fail("branch rank not pending");
  for (int b = 0; b < 2; b++) {
    St c = s; c.bit[q] = (signed char)b; c.nused++;
    if (node(c)) return true;
  }
  return false;
}

int main(int argc, char **argv) {
  if (scanf("%d %d %d %d %d %d", &M, &CAP, &PREV0, &DIR, &K, &NCARD) != 6) return 2;
  for (int i = 0; i < NCARD; i++) scanf("%d", &B[i]);
  for (int b = 0; b < 2; b++) for (int i = 0; i < NCARD - 1; i++) scanf("%d", &RAW[b][i]);
  scanf("%d", &NP);
  W.resize(NP);
  for (int p = 0; p < NP; p++) { int L; scanf("%d", &L); W[p].resize(L); for (int t = 0; t < L; t++) scanf("%d", &W[p][t]); }
  int nc; scanf("%d", &nc);
  copyAt.assign(NP, vector<int>());
  for (int p = 0; p < NP; p++) copyAt[p].assign(W[p].size() + 1, -1);
  for (int c = 0; c < nc; c++) { int a, b, t; scanf("%d %d %d", &a, &b, &t);
    if (t < (int)W[a].size()) copyAt[a][t] = 2 * c; if (t < (int)W[b].size()) copyAt[b][t] = 2 * c + 1; }
  build();
  FILE *f = fopen(argv[1], "r"); if (!f) return 3;
  char buf[256];
  while (fgets(buf, sizeof buf, f)) { string s(buf); while (!s.empty() && (s.back() == '\n' || s.back() == '\r')) s.pop_back(); lines.push_back(s); }
  fclose(f);
  St s; memset(s.bit, -1, sizeof s.bit); s.nused = 0;
  for (int p = 0; p < NP; p++) { s.t[p] = 0; s.h[p] = 1; }
  for (int c = 0; c < 40; c++) s.cr[c][0] = s.cr[c][1] = -1;
  bool w = node(s);
  if (li != lines.size()) fail("trailing lines");
  printf("%s %lld %lld %lld\n", w ? "WITNESS" : "EMPTY", nodes, capLeaves, copyLeaves);
  return 0;
}
