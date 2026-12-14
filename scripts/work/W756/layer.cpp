// W756 exact search, implementation 2 (clock-synchronous layers, merged states). Written separately from dfs.cpp.
// Layer t holds distinct (partial pi, letters at clock t-1 of every panel) states. From clock t to t+1:
// pick the digit (supplied, or free with k[1] = 0), then bind every unbound previous letter of an active panel to an
// unused row label, requiring each panel's y to decode legally from its row; decoded letters form the next layer.
// Output: tag status(EMPTY/FOUND/CAP) extensions first_empty_clock max_layer seconds
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <unordered_set>
#include <chrono>
using namespace std;

static int A, N, ARM, NP;
static vector<vector<int>> D;
static vector<int> TAPE;
static vector<vector<int>> Y;
static long long CAP = 5000000, ext;
static double TLIM = 1500.0;
static bool capped;

// state string: A bytes of labels (255 = unbound) followed by NP bytes of letters (255 = finished)
struct Ctx {
    int t, k;
    vector<int> prevs;                 // distinct previous letters of active panels
    vector<vector<int>> panelsOf;      // panels per previous letter
    unordered_set<string>* out;
};

static void bind(Ctx& c, string& s, size_t i, vector<int>& next) {
    if (capped) return;
    if (i == c.prevs.size()) {
        string ns = s;
        for (int p = 0; p < NP; ++p) ns[A + p] = (char)255;
        for (int p = 0; p < NP; ++p) if (next[p] >= 0) ns[A + p] = (char)next[p];
        c.out->insert(ns);
        return;
    }
    int j = c.prevs[i];
    unsigned char lab = (unsigned char)s[j];
    auto tryRow = [&](int u) -> bool {
        int row = (u + c.k) % A;
        for (int p : c.panelsOf[i]) {
            int nj = D[row][Y[p][c.t]];
            if (nj < 0) return false;
            next[p] = nj;
        }
        return true;
    };
    if (lab != 255) {
        if (tryRow(lab)) { if (++ext > CAP) { capped = true; return; } bind(c, s, i + 1, next); }
        for (int p : c.panelsOf[i]) next[p] = -1;
        return;
    }
    vector<char> usedL(A, 0);
    for (int q = 0; q < A; ++q) if ((unsigned char)s[q] != 255) usedL[(unsigned char)s[q]] = 1;
    for (int u = 0; u < A; ++u) {
        if (usedL[u]) continue;
        if (!tryRow(u)) continue;
        if (++ext > CAP) { capped = true; return; }
        s[j] = (char)u;
        bind(c, s, i + 1, next);
        s[j] = (char)255;
        if (capped) return;
    }
    for (int p : c.panelsOf[i]) next[p] = -1;
}

int main(int argc, char** argv) {
    if (argc > 1) CAP = atoll(argv[1]);
    if (argc > 2) TLIM = atof(argv[2]);
    char tag[256];
    while (scanf("%255s %d %d %d %d", tag, &A, &N, &ARM, &NP) == 5) {
        D.assign(A + 1, vector<int>(N));
        for (int r = 0; r <= A; ++r) for (int y = 0; y < N; ++y) scanf("%d", &D[r][y]);
        int tl; scanf("%d", &tl); TAPE.assign(tl, 0); for (int i = 0; i < tl; ++i) scanf("%d", &TAPE[i]);
        Y.assign(NP, {}); int maxlen = 0;
        for (int p = 0; p < NP; ++p) { int n; scanf("%d", &n); Y[p].resize(n); for (int i = 0; i < n; ++i) scanf("%d", &Y[p][i]); maxlen = max(maxlen, n); }
        int npre; scanf("%d", &npre); vector<pair<int,int>> pre(npre);
        for (auto& q : pre) scanf("%d %d", &q.first, &q.second);
        auto T0 = chrono::steady_clock::now();
        ext = 0; capped = false;
        unordered_set<string> cur, nxt;
        // clock 0: common first row r0 in 0..A
        for (int r0 = 0; r0 <= A; ++r0) {
            string s(A + NP, (char)255);
            for (auto& q : pre) s[q.first] = (char)q.second;
            bool ok = true;
            for (int p = 0; p < NP; ++p) {
                if (Y[p].empty()) continue;
                int j = D[r0][Y[p][0]];
                if (j < 0) { ok = false; break; }
                s[A + p] = (char)j;
            }
            if (ok) { ++ext; cur.insert(s); }
        }
        int firstEmpty = cur.empty() ? 0 : -1;
        size_t maxLayer = cur.size();
        bool found = false;
        for (int t = 1; t < maxlen && firstEmpty < 0 && !capped; ++t) {
            nxt.clear();
            for (const string& s0 : cur) {
                string s = s0;
                Ctx c; c.t = t; c.out = &nxt;
                vector<int> next(NP, -1);
                // group active panels (length > t) by previous letter
                vector<int> where(A, -1);
                for (int p = 0; p < NP; ++p) {
                    if ((int)Y[p].size() <= t) continue;
                    int j = (unsigned char)s[A + p];
                    if (where[j] < 0) { where[j] = c.prevs.size(); c.prevs.push_back(j); c.panelsOf.push_back({}); }
                    c.panelsOf[where[j]].push_back(p);
                }
                vector<int> ks;
                if (ARM == 1) ks.push_back(TAPE[t]);
                else if (t == 1 && pre.empty()) ks.push_back(0);   // translation gauge only without fixed labels
                else for (int k = 0; k < A; ++k) ks.push_back(k);
                for (int k : ks) { c.k = k; bind(c, s, 0, next); if (capped) break; }
                if (capped) break;
                double el = chrono::duration<double>(chrono::steady_clock::now() - T0).count();
                if (el > TLIM) { capped = true; break; }
            }
            if (capped) break;
            swap(cur, nxt);
            maxLayer = max(maxLayer, cur.size());
            if (cur.empty()) firstEmpty = t;
        }
        if (!capped && firstEmpty < 0 && !cur.empty()) found = true;
        double el = chrono::duration<double>(chrono::steady_clock::now() - T0).count();
        printf("%s %s %lld %d %zu %.3f\n", tag, capped ? "CAP" : found ? "FOUND" : "EMPTY", ext, firstEmpty, maxLayer, el);
        fflush(stdout);
    }
    return 0;
}
