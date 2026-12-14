// Forward DRUP checker (independent of the SAT solver). Usage: rupcheck formula.cnf proof.drup
// Every added proof clause must be RUP w.r.t. the original formula plus earlier accepted lemmas
// (unit propagation of its negation reaches a conflict). Deletions are honoured for non-unit clauses
// only; top-level facts are never retracted (they stay consequences of the original formula, so
// this is sound). Accepts iff the empty clause (or a top-level conflict) is derived.
// Output: "VERIFIED lemmas=<n> deletions=<n>" or "FAILED <reason> at line <n>".
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <string>
#include <unordered_map>
#include <algorithm>
using namespace std;

static int nvars = 0;
static vector<vector<int>> cls;
static vector<char> deleted;
static vector<vector<int>> watches;  // index by lit code
static vector<signed char> val;      // per var: 0 unassigned, 1 true, -1 false
static vector<int> trail;
static size_t qhead = 0;

static inline int code(int lit) { return lit > 0 ? 2 * lit : 2 * (-lit) + 1; }
static inline int litval(int lit) { int v = val[abs(lit)]; return lit > 0 ? v : -v; }

static void ensure(int v) {
  if (v > nvars) {
    nvars = v;
    val.resize(nvars + 1, 0);
    watches.resize(2 * nvars + 2);
  }
}
static void assign(int lit) { val[abs(lit)] = lit > 0 ? 1 : -1; trail.push_back(lit); }

// returns false on conflict
static bool propagate() {
  while (qhead < trail.size()) {
    int lit = trail[qhead++];
    int fl = -lit;  // literal that became false
    vector<int> &ws = watches[code(fl)];
    size_t i = 0, j = 0;
    bool conflict = false;
    while (i < ws.size()) {
      int ci = ws[i];
      if (deleted[ci]) { i++; continue; }
      vector<int> &c = cls[ci];
      if (c[0] == fl) swap(c[0], c[1]);
      if (litval(c[0]) == 1) { ws[j++] = ws[i++]; continue; }
      bool found = false;
      for (size_t k = 2; k < c.size(); k++) {
        if (litval(c[k]) != -1) {
          swap(c[1], c[k]);
          watches[code(c[1])].push_back(ci);
          found = true; break;
        }
      }
      if (found) { i++; continue; }
      ws[j++] = ws[i++];
      if (litval(c[0]) == -1) { conflict = true; break; }
      if (litval(c[0]) == 0) assign(c[0]);
    }
    if (conflict) { while (i < ws.size()) ws[j++] = ws[i++]; }
    ws.resize(j);
    if (conflict) return false;
  }
  return true;
}

static bool topConflict = false;

// add clause to DB (assumes literals deduped); handles units/empties at top level
static void addClause(vector<int> c) {
  for (int l : c) ensure(abs(l));
  // drop false-at-top? keep as is; watch two non-false if possible
  int idx = (int)cls.size();
  if (c.empty()) { topConflict = true; cls.push_back(c); deleted.push_back(0); return; }
  if (c.size() == 1) {
    cls.push_back(c); deleted.push_back(0);
    int v = litval(c[0]);
    if (v == -1) topConflict = true;
    else if (v == 0) { assign(c[0]); if (!propagate()) topConflict = true; }
    return;
  }
  // order: non-false literals first
  stable_partition(c.begin(), c.end(), [](int l) { return litval(l) != -1; });
  cls.push_back(c); deleted.push_back(0);
  watches[code(c[0])].push_back(idx);
  watches[code(c[1])].push_back(idx);
  if (litval(c[0]) == -1) { topConflict = true; return; }
  if (litval(c[1]) == -1 && litval(c[0]) == 0) { assign(c[0]); if (!propagate()) topConflict = true; }
}

static bool rup(const vector<int> &c) {
  size_t save = trail.size(), saveq = qhead;
  bool conflict = false;
  for (int l : c) {
    ensure(abs(l));
    int v = litval(l);
    if (v == 1) { conflict = true; break; }  // clause satisfied at top level: trivially implied
    if (v == 0) assign(-l);
  }
  if (!conflict) conflict = !propagate();
  for (size_t k = trail.size(); k > save; k--) val[abs(trail[k - 1])] = 0;
  trail.resize(save);
  qhead = saveq;
  return conflict;
}

static string key(vector<int> c) {
  sort(c.begin(), c.end());
  string s;
  for (int l : c) { s += to_string(l); s += ' '; }
  return s;
}

static bool readClause(FILE *f, vector<int> &c, bool &del, bool &eof) {
  c.clear(); del = false; eof = false;
  int ch;
  // skip spaces/comments
  while (true) {
    ch = fgetc(f);
    if (ch == EOF) { eof = true; return false; }
    if (ch == 'c' || ch == 'p') { while (ch != '\n' && ch != EOF) ch = fgetc(f); continue; }
    if (ch == 'd') { del = true; continue; }
    if (ch == ' ' || ch == '\n' || ch == '\r' || ch == '\t') continue;
    ungetc(ch, f); break;
  }
  int lit;
  while (fscanf(f, "%d", &lit) == 1) {
    if (lit == 0) return true;
    c.push_back(lit);
  }
  return !c.empty();
}

int main(int argc, char **argv) {
  if (argc < 3) { fprintf(stderr, "usage\n"); return 2; }
  FILE *f = fopen(argv[1], "r");
  if (!f) return 3;
  unordered_map<string, vector<int>> index;
  vector<int> c; bool del, eof;
  long long nform = 0;
  while (readClause(f, c, del, eof)) {
    sort(c.begin(), c.end()); c.erase(unique(c.begin(), c.end()), c.end());
    bool taut = false;
    for (size_t i = 0; i + 1 < c.size(); i++) for (size_t j = i + 1; j < c.size(); j++) if (c[i] == -c[j]) taut = true;
    if (taut) continue;
    index[key(c)].push_back((int)cls.size());
    addClause(c);
    nform++;
  }
  fclose(f);
  if (topConflict) { printf("VERIFIED formula conflicts by unit propagation lemmas=0\n"); return 0; }
  FILE *p = fopen(argv[2], "r");
  if (!p) return 4;
  long long nl = 0, nd = 0, line = 0;
  while (true) {
    bool ok = readClause(p, c, del, eof);
    if (eof && c.empty()) break;
    line++;
    sort(c.begin(), c.end()); c.erase(unique(c.begin(), c.end()), c.end());
    if (del) {
      auto it = index.find(key(c));
      if (it != index.end() && !it->second.empty()) {
        int ci = it->second.back(); it->second.pop_back();
        if (cls[ci].size() > 1) deleted[ci] = 1;
      }
      nd++;
      continue;
    }
    if (!rup(c)) { printf("FAILED not-RUP at proof clause %lld\n", line); return 1; }
    nl++;
    if (c.empty()) { printf("VERIFIED lemmas=%lld deletions=%lld\n", nl, nd); return 0; }
    index[key(c)].push_back((int)cls.size());
    addClause(c);
    if (topConflict) { printf("VERIFIED lemmas=%lld deletions=%lld\n", nl, nd); return 0; }
    if (eof) break;
  }
  printf("FAILED no empty clause derived lemmas=%lld\n", nl);
  return 1;
}
