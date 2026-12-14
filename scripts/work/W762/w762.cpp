// W762: branch on letter selector bits; exact incremental GF(3) elimination of the decided event equations
//   T[a] - H_b[o] - w[t mod m] = d[t]        (mode 1: w = m unknown columns)
//   T[a] - H_b[o]              = d[t]+w[t%m] (mode 0: literal word)
// Every closed node is closed by a linear contradiction whose combination of original events is tracked and
// (optionally) written as a certificate. At a leaf (every seen rank's selector decided) the affine solution set,
// projected on (T,H0,H1), is enumerated if its dimension is <= leafdim and tested for the grouping
// (profile-class balance: 27 triples + one quartet; ranks never seen in any event are wildcards).
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
typedef uint64_t u64;
const int NWV = 6;   // variable columns <= 384 (word periods up to 138)
const int NWE = 17;  // events <= 1088

struct Row {
    u64 v1[NWV], v2[NWV];
    u64 e1[NWE], e2[NWE];
    int c;
};

static inline void add3(u64 &a1, u64 &a2, u64 b1, u64 b2) {
    u64 t = (a1 | b2) ^ (a2 | b1);
    u64 z1 = (a2 | b2) ^ t;
    u64 z2 = (a1 | b1) ^ t;
    a1 = z1; a2 = z2;
}
// r -= coef * p  (coef in {1,2})
static inline void submul(Row &r, const Row &p, int coef) {
    if (coef == 1) {
        for (int i = 0; i < NWV; i++) add3(r.v1[i], r.v2[i], p.v2[i], p.v1[i]);
        for (int i = 0; i < NWE; i++) add3(r.e1[i], r.e2[i], p.e2[i], p.e1[i]);
        r.c = (r.c + 3 - p.c) % 3;
    } else {
        for (int i = 0; i < NWV; i++) add3(r.v1[i], r.v2[i], p.v1[i], p.v2[i]);
        for (int i = 0; i < NWE; i++) add3(r.e1[i], r.e2[i], p.e1[i], p.e2[i]);
        r.c = (r.c + p.c) % 3;
    }
}
static inline void neg(Row &r) {
    for (int i = 0; i < NWV; i++) swap(r.v1[i], r.v2[i]);
    for (int i = 0; i < NWE; i++) swap(r.e1[i], r.e2[i]);
    r.c = (3 - r.c) % 3;
}
static inline void setv(Row &r, int col, int val) {  // add val at col (col currently zero)
    if (val == 1) r.v1[col >> 6] |= 1ULL << (col & 63);
    else if (val == 2) r.v2[col >> 6] |= 1ULL << (col & 63);
}
static inline int getv(const Row &r, int col) {
    if (r.v1[col >> 6] >> (col & 63) & 1) return 1;
    if (r.v2[col >> 6] >> (col & 63) & 1) return 2;
    return 0;
}

int n, nev, nt, mode, m, leafdim, stopFirst;
long long cap;
double secs;
vector<int> d, wv, order, fixedL, L;
vector<int> et, ea, es, eo;
vector<vector<int>> bySel;
int ncols, colT, colH0, colH1;
vector<Row> rows;
vector<int> pivot;     // pivot[col] -> row index or -1
vector<int> pivlog;
long long nodes = 0, closedN = 0, leaves = 0, leafFailG = 0, leafUnknown = 0, sat = 0;
int maxdepth = 0;
bool stopped = false;
string stopReason;
u64 digest = 1469598103934665603ULL;
FILE *certf = nullptr;
vector<int> pathBits;
vector<char> seenRank;
int wildcards = 0;
chrono::steady_clock::time_point t0;
string witness;

static inline void mix(u64 x) { digest = (digest ^ x) * 1099511628211ULL; }

bool insertRow(Row r, Row &contra) {
    while (true) {
        int c = -1;
        for (int i = 0; i < NWV; i++) {
            u64 x = r.v1[i] | r.v2[i];
            if (x) { c = i * 64 + __builtin_ctzll(x); break; }
        }
        if (c < 0) {
            if (r.c != 0) { contra = r; return false; }
            return true;  // redundant
        }
        int pr = pivot[c];
        if (pr < 0) {
            if (getv(r, c) == 2) neg(r);
            rows.push_back(r);
            pivot[c] = (int)rows.size() - 1;
            pivlog.push_back(c);
            return true;
        }
        submul(r, rows[pr], getv(r, c));
    }
}

void restore(size_t nrows, size_t nlog) {
    while (pivlog.size() > nlog) { pivot[pivlog.back()] = -1; pivlog.pop_back(); }
    rows.resize(nrows);
}

void writeCert(int depth, const Row &r) {
    if (!certf) return;
    fprintf(certf, "C ");
    for (int i = 0; i <= depth; i++) fputc('0' + pathBits[i], certf);
    for (int e = 0; e < nev; e++) {
        int b1 = r.e1[e >> 6] >> (e & 63) & 1, b2 = r.e2[e >> 6] >> (e & 63) & 1;
        if (b1) fprintf(certf, " %d:1", e);
        else if (b2) fprintf(certf, " %d:2", e);
    }
    fprintf(certf, "\n");
}

// ---------------- leaf: enumerate projected affine set, test profile balance ----------------
bool balanced(const vector<int> &val) {
    int cnt[18][3];
    memset(cnt, 0, sizeof cnt);
    for (int r = 0; r < n; r++) {
        if (!seenRank[r]) continue;
        int cls = L[r] * 9 + val[colH0 + r] * 3 + val[colH1 + r];
        cnt[cls][val[colT + r]]++;
    }
    long long sumbal = 0;
    bool anyB = false, anyNon = false;
    for (int c = 0; c < 18; c++) {
        int x[3] = {cnt[c][0], cnt[c][1], cnt[c][2]};
        sort(x, x + 3, greater<int>());
        sumbal += 3LL * x[0] - (x[0] + x[1] + x[2]);
        if (x[0] > x[1] && x[0] >= 2) anyB = true;
        if (x[0] >= 1) anyNon = true;
    }
    long long R = anyB ? sumbal - 2 : sumbal + 1;
    return wildcards >= R && (anyB || anyNon || wildcards >= 4);
}

void leaf(int depth) {
    leaves++;
    // rows whose pivot is a T/H column involve only T/H columns (w columns come first)
    int lo = (mode == 1) ? m : 0;
    vector<int> freecols;
    for (int c = lo; c < ncols; c++) {
        if (pivot[c] >= 0) continue;
        int r = (c - lo) % n;
        if (!seenRank[r]) continue;  // wildcard rank columns: irrelevant, fixed 0
        freecols.push_back(c);
    }
    int f = (int)freecols.size();
    mix(0xABCDEF00ULL + f);
    if (f > leafdim) {
        leafUnknown++;
        if (certf) {
            fprintf(certf, "U ");
            for (int i = 0; i < depth; i++) fputc('0' + pathBits[i], certf);
            fprintf(certf, "\n");
        }
        return;
    }
    // particular solution (free = 0) and homogeneous basis vectors, by back substitution high -> low
    auto solveWith = [&](const vector<int> &freeval, bool homog, vector<int> &val) {
        val.assign(ncols, 0);
        for (int i = 0; i < f; i++) val[freecols[i]] = freeval[i];
        for (int c = ncols - 1; c >= lo; c--) {
            int pr = pivot[c];
            if (pr < 0) continue;
            const Row &R = rows[pr];
            int s = homog ? 0 : R.c;
            for (int j = c + 1; j < ncols; j++) {
                int cf = getv(R, j);
                if (cf) s = (s + 3 * 3 - cf * val[j]) % 3;
            }
            val[c] = s;
        }
    };
    vector<int> base, fv(f, 0);
    solveWith(fv, false, base);
    vector<vector<int>> basis(f);
    for (int i = 0; i < f; i++) {
        vector<int> e(f, 0);
        e[i] = 1;
        solveWith(e, true, basis[i]);
    }
    vector<int> cur = base, digit(f, 0);
    long long total = 1;
    for (int i = 0; i < f; i++) total *= 3;
    for (long long it = 0; it < total; it++) {
        if (balanced(cur)) {
            sat++;
            mix(0x5A7ULL);
            witness = "{\"L\":[";
            for (int r = 0; r < n; r++) witness += (r ? "," : "") + to_string(L[r]);
            witness += "],\"T\":[";
            for (int r = 0; r < n; r++) witness += (r ? "," : "") + to_string(cur[colT + r]);
            witness += "],\"H0\":[";
            for (int r = 0; r < n; r++) witness += (r ? "," : "") + to_string(cur[colH0 + r]);
            witness += "],\"H1\":[";
            for (int r = 0; r < n; r++) witness += (r ? "," : "") + to_string(cur[colH1 + r]);
            witness += "]}";
            if (stopFirst) { stopped = true; stopReason = "SAT"; }
            return;
        }
        // ternary increment
        for (int i = 0; i < f; i++) {
            for (int c = lo; c < ncols; c++) if (basis[i][c]) cur[c] = (cur[c] + basis[i][c]) % 3;
            if (++digit[i] < 3) break;
            digit[i] = 0;
        }
    }
    leafFailG++;
    mix(0x6006ULL);
    if (certf) {
        fprintf(certf, "G ");
        for (int i = 0; i < depth; i++) fputc('0' + pathBits[i], certf);
        fprintf(certf, " %d\n", f);
    }
}

void dfs(int depth, bool symmetric) {
    if (stopped) return;
    if (depth > maxdepth) maxdepth = depth;
    if (depth == (int)order.size()) { leaf(depth); return; }
    int r = order[depth];
    int b0 = 0, b1 = 1;
    if (fixedL[r] >= 0) b0 = b1 = fixedL[r];
    else if (depth == 0 && symmetric) b1 = 0;
    for (int bit = b0; bit <= b1; bit++) {
        if (stopped) return;
        nodes++;
        if (nodes > cap) { stopped = true; stopReason = "NODECAP"; return; }
        if ((nodes & 1023) == 0) {
            double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
            if (el > secs) { stopped = true; stopReason = "TIMECAP"; return; }
        }
        size_t nr = rows.size(), nl = pivlog.size();
        L[r] = bit;
        pathBits[depth] = bit;
        bool ok = true;
        Row contra;
        for (int e : bySel[r]) {
            Row x;
            memset(&x, 0, sizeof x);
            setv(x, colT + ea[e], 1);
            setv(x, (bit ? colH1 : colH0) + eo[e], 2);
            int c = d[et[e]];
            if (mode == 1) setv(x, et[e] % m, 2);
            else c = (c + wv[et[e] % m]) % 3;
            x.c = c;
            x.e1[e >> 6] |= 1ULL << (e & 63);
            if (!insertRow(x, contra)) { ok = false; break; }
        }
        mix((u64)depth * 7919 + bit * 3 + (ok ? 1 : 2));
        if (!ok) {
            closedN++;
            writeCert(depth, contra);
        } else {
            dfs(depth + 1, symmetric);
        }
        restore(nr, nl);
        L[r] = -1;
    }
}

int main() {
    ios::sync_with_stdio(false);
    string certpath;
    cin >> n >> nev >> nt >> mode >> m >> cap >> secs >> leafdim >> stopFirst >> certpath;
    d.resize(nt);
    for (auto &x : d) cin >> x;
    if (mode == 0) { wv.resize(m); for (auto &x : wv) cin >> x; }
    int no;
    cin >> no;
    order.resize(no);
    for (auto &x : order) cin >> x;
    fixedL.resize(n);
    for (auto &x : fixedL) cin >> x;
    et.resize(nev); ea.resize(nev); es.resize(nev); eo.resize(nev);
    for (int i = 0; i < nev; i++) cin >> et[i] >> ea[i] >> es[i] >> eo[i];
    if (nev > NWE * 64) { fprintf(stderr, "too many events\n"); return 2; }
    int wcols = (mode == 1) ? m : 0;
    colT = wcols; colH0 = wcols + n; colH1 = wcols + 2 * n;
    ncols = wcols + 3 * n;
    if (ncols > NWV * 64) { fprintf(stderr, "too many columns\n"); return 2; }
    pivot.assign(ncols, -1);
    L.assign(n, -1);
    bySel.assign(n, {});
    seenRank.assign(n, 0);
    for (int i = 0; i < nev; i++) {
        bySel[es[i]].push_back(i);
        seenRank[ea[i]] = seenRank[es[i]] = seenRank[eo[i]] = 1;
    }
    for (int r = 0; r < n; r++) if (!seenRank[r]) wildcards++;
    // every seen rank must be in the order exactly once
    vector<int> inord(n, 0);
    for (int r : order) inord[r]++;
    for (int r = 0; r < n; r++) if (inord[r] != (seenRank[r] ? 1 : 0)) { fprintf(stderr, "bad order\n"); return 2; }
    pathBits.assign(no + 1, 0);
    bool symmetric = true;
    for (int r = 0; r < n; r++) if (fixedL[r] >= 0) symmetric = false;
    if (certpath != "-") certf = fopen(certpath.c_str(), "w");
    t0 = chrono::steady_clock::now();
    dfs(0, symmetric);
    if (certf) fclose(certf);
    double el = chrono::duration<double>(chrono::steady_clock::now() - t0).count();
    string status;
    if (sat) status = "SAT";
    else if (stopped) status = stopReason;
    else if (leafUnknown) status = "LEAF_UNKNOWN";
    else status = "EXCLUDED";
    printf("{\"status\":\"%s\",\"nodes\":%lld,\"closed\":%lld,\"leaves\":%lld,\"leaf_grouping_fail\":%lld,"
           "\"leaf_unknown\":%lld,\"maxdepth\":%d,\"order_len\":%d,\"wildcards\":%d,\"symmetric\":%d,"
           "\"seconds\":%.3f,\"digest\":\"%016llx\"%s%s}\n",
           status.c_str(), nodes, closedN, leaves, leafFailG, leafUnknown, maxdepth, no, wildcards,
           (int)symmetric, el, (unsigned long long)digest, witness.empty() ? "" : ",\"witness\":",
           witness.c_str());
    return 0;
}
