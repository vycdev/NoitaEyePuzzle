// W757: two Park-Miller draws per event, completely free selector between them.
// A rank in a pool of size m with ordinal k fits a visit at clock t iff
// k is the ordinal of draw 2t or of draw 2t+1. Every bin of size >= 2 lies inside
// L=[0,1/2), U=[1/2,1) or M=[1/4,3/4); a rank failing all three regions is a forced singleton.
// Modes: forward | reverse (whole-orbit scans), probe (exact decision on supplied draw pairs).
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
#ifdef _WIN32
#include <windows.h>
#endif
using namespace std;
using U = uint64_t;
using Bits = U __attribute__((vector_size(32)));
constexpr int W = 4, width = 256, page = 65536, levels = 7;
#define CHECK(x) do { if(!(x)) { fprintf(stderr, "CHECK failed %s:%d %s\n", __FILE__, __LINE__, #x); exit(3); } } while(0)

static double cpu_seconds() {
#ifdef _WIN32
    FILETIME a, b, k, u;
    GetProcessTimes(GetCurrentProcess(), &a, &b, &k, &u);
    auto f = [](FILETIME t) { return (double)(((U)t.dwHighDateTime << 32) | t.dwLowDateTime) * 1e-7; };
    return f(k) + f(u);
#else
    return double(clock()) / CLOCKS_PER_SEC;
#endif
}

inline int ordk(U x, int m, int rounded, U p) { return int(rounded ? (U(m - 1) * x + p / 2) / p : (U(m) * x) / p); }
inline U mulmod(U a, U b, U p) { return a * b % p; }
inline U power(U x, U e, U p) { U r = 1; for (x %= p; e; e >>= 1, x = x * x % p) if (e & 1) r = r * x % p; return r; }

// ---------------------------------------------------------------- exact decision
using Pairs = vector<pair<U, U>>;  // one pair of draw states per distinct visit clock
struct Res { int q0 = 0, q1 = 0, members = 0, capacity = 0, stage = 0; long branches = 0; vector<int> cover; };
// stage: 0 region reject, 1 bins reject, 2 members reject, 3 capacity reject,
//        4 exact cover exhausted (reject), 5 cover found (survivor), 6 capped (unknown)

struct Matcher {
    // units: (m,k) slots; each unit needs a distinct rank y with k in E[m][y].
    int n;
    const vector<vector<array<int, 2>>> *E;  // E[m][y] = up to two ordinals (-1 = none)
    vector<int> owner;  // rank -> unit index
    vector<pair<int, int>> units;
    vector<int> seen; int stamp = 0, blocked = -1;
    bool ok(int y, int u) const {
        auto &e = (*E)[units[u].first][y];
        return e[0] == -2 || e[0] == units[u].second || e[1] == units[u].second;  // -2: unseen, universal
    }
    bool aug(int u) {
        for (int y = 0; y < n; y++) {
            if (y == blocked || seen[y] == stamp || !ok(y, u)) continue;
            seen[y] = stamp;
            if (owner[y] < 0 || aug(owner[y])) { owner[y] = u; return true; }
        }
        return false;
    }
    // demand c[m] copies of each ordinal of size m; optional rank fixed to (m,k) first
    bool feasible(const vector<int> &c, int fixy = -1, int fixm = 0, int fixk = 0) {
        units.clear();
        owner.assign(n, -1);
        seen.assign(n, 0); stamp = 0;
        blocked = -1;
        if (fixy >= 0) {
            auto &e = (*E)[fixm][fixy];
            if (e[0] != -2 && e[0] != fixk && e[1] != fixk) return false;
        }
        for (int m = 2; m < (int)c.size(); m++)
            for (int j = 0; j < c[m]; j++)
                for (int k = 0; k < m; k++) {
                    if (fixy >= 0 && j == 0 && m == fixm && k == fixk) continue;
                    units.push_back({m, k});
                }
        if ((int)units.size() > n - (fixy >= 0)) return false;
        blocked = fixy;
        for (int u = 0; u < (int)units.size(); u++) { ++stamp; if (!aug(u)) return false; }
        return true;
    }
};

Res decide(const vector<Pairs> &rows, int A, int rounded, U p, long cap) {
    int n = rows.size(), top = n - A + 1;  // largest pool size
    Res r;
    CHECK(1 <= A && A < n);
    // stage 0: regions, scalar
    for (auto &v : rows) {
        if (v.empty()) continue;  // unseen rank: universal
        bool okL = true, okU = true, okM = true;
        for (auto [a, b] : v) {
            okL &= (2 * a < p) || (2 * b < p);
            okU &= (2 * a > p) || (2 * b > p);
            okM &= (4 * a > p && 4 * a < 3 * p) || (4 * b > p && 4 * b < 3 * p);
        }
        r.q0 += !(okL || okU || okM);
    }
    if (r.q0 >= A) { r.stage = 0; return r; }
    // stage 1: exact bins
    vector<vector<array<int, 2>>> E(top + 1, vector<array<int, 2>>(n, {-1, -1}));
    vector<char> any(n, 0);
    for (int m = 2; m <= top; m++)
        for (int y = 0; y < n; y++) {
            auto &v = rows[y];
            if (v.empty()) { E[m][y] = {-2, -2}; any[y] = 1; continue; }
            int c0 = ordk(v[0].first, m, rounded, p), c1 = ordk(v[0].second, m, rounded, p);
            if (c1 == c0) c1 = -1;
            for (size_t i = 1; i < v.size() && (c0 >= 0 || c1 >= 0); i++) {
                int a = ordk(v[i].first, m, rounded, p), b = ordk(v[i].second, m, rounded, p);
                if (c0 >= 0 && c0 != a && c0 != b) c0 = -1;
                if (c1 >= 0 && c1 != a && c1 != b) c1 = -1;
            }
            if (c0 < 0) { c0 = c1; c1 = -1; }
            E[m][y] = {c0, c1};
            if (c0 >= 0) any[y] = 1;
        }
    r.q1 = n - accumulate(any.begin(), any.end(), 0);
    CHECK(r.q1 >= r.q0);
    if (r.q1 >= A) { r.stage = 1; return r; }
    // stage 2: per-size capacity and members
    Matcher M; M.n = n; M.E = &E;
    vector<int> K(top + 1, 0), c(top + 1, 0);
    vector<char> mem(n, 0);
    long cap_sum = 0;
    for (int m = 2; m <= top; m++) {
        fill(c.begin(), c.end(), 0);
        while ((K[m] + 1) * m <= n) {
            c[m] = K[m] + 1;
            if (!M.feasible(c)) break;
            ++K[m];
        }
        cap_sum += long(m - 1) * K[m];
        if (K[m] == 0) continue;
        fill(c.begin(), c.end(), 0); c[m] = 1;
        for (int y = 0; y < n; y++) {
            if (mem[y]) continue;
            for (int k : E[m][y]) if (k >= 0 && !mem[y] && M.feasible(c, y, m, k)) mem[y] = 1;
        }
    }
    r.members = accumulate(mem.begin(), mem.end(), 0);
    r.capacity = cap_sum;
    if (r.members < n - A + 1) { r.stage = 2; return r; }
    if (cap_sum < n - A) { r.stage = 3; return r; }
    // stage 3: exact composition search, sum (m-1) c_m = n - A, b-matching feasibility
    vector<int> ms;
    for (int m = 2; m <= top; m++) if (K[m]) ms.push_back(m);
    vector<long> suffix(ms.size() + 1, 0);
    for (int i = ms.size() - 1; i >= 0; i--) suffix[i] = suffix[i + 1] + long(ms[i] - 1) * K[ms[i]];
    fill(c.begin(), c.end(), 0);
    long branches = 0;
    bool found = false, capped = false;
    auto rec = [&](auto &&self, size_t i, int rem) -> void {
        if (found || capped) return;
        if (rem == 0) { found = true; return; }
        if (i == ms.size() || suffix[i] < rem) return;
        int m = ms[i];
        self(self, i + 1, rem);  // zero copies of this size
        for (int k = 1; k <= K[m] && k * (m - 1) <= rem && !found && !capped; k++) {
            c[m] = k;
            if (++branches > cap) { capped = true; break; }
            if (!M.feasible(c)) break;  // more copies stay infeasible
            self(self, i + 1, rem - k * (m - 1));
        }
        if (!found) c[m] = 0;
    };
    rec(rec, 0, n - A);
    r.branches = branches;
    if (found) { r.stage = 5; r.cover = c; return r; }
    r.stage = capped ? 6 : 4;
    return r;
}

// ---------------------------------------------------------------- scans
struct Trace {
    string name;
    vector<vector<int>> times;  // distinct clocks per rank
    array<U, 84> hist{};
    U st[2][3][7]{};
    vector<string> notes;
};

inline Bits align_bits(const U *v, long t) {
    Bits x{}, y{};
    long j = t / 64; int k = t % 64;
    for (int i = 0; i < W; i++) { x[i] = v[j + i]; y[i] = v[j + i + 1]; }
    return k ? (x >> k) | (y << (64 - k)) : x;
}

struct Scan {
    U p, g, inv, anchor, limit;
    int n, L = 1, D = 2, na;
    vector<int> sizes;
    vector<Trace> batch;
    bool rev;
    long cap;
    U seam_checks = 0, refined = 0;
    void read() {
        int jobs;
        cin >> p >> g >> anchor >> limit >> n >> na >> jobs >> cap;
        CHECK(1 < n && n <= 82 && na >= 1 && na <= 3 && limit <= p - 1);
        inv = power(g, p - 2, p);
        CHECK(g * inv % p == 1);
        sizes.resize(na);
        for (int &a : sizes) cin >> a;
        batch.resize(jobs);
        for (auto &t : batch) {
            cin >> t.name;
            t.times.resize(n);
            for (auto &row : t.times) {
                int k; cin >> k; row.resize(k);
                for (int &v : row) cin >> v;
                CHECK(is_sorted(row.begin(), row.end()) && adjacent_find(row.begin(), row.end()) == row.end());
                if (k) L = max(L, row.back() + 1);
            }
        }
        CHECK(bool(cin));
        D = 2 * L;
    }
    U step(U s, U mul) const {
        if (p == 2147483647 && mul == g) { U u = s * g, x = (u >> 31) + (u & p); return x >= p ? x - p : x; }
        return s * mul % p;
    }
    // scalar q0 straight from the first draw (independent of the packed path)
    int scalar_q0(const Trace &tr, U x0) const {
        vector<U> d(D);
        U s = x0;
        for (int j = 0; j < D; j++) { d[j] = s; s = s * g % p; }
        int q = 0;
        for (auto &ts : tr.times) {
            if (ts.empty()) continue;
            bool l = true, u = true, m = true;
            for (int t : ts) {
                U a = d[2 * t], b = d[2 * t + 1];
                l &= (2 * a < p) || (2 * b < p);
                u &= (2 * a > p) || (2 * b > p);
                m &= (4 * a > p && 4 * a < 3 * p) || (4 * b > p && 4 * b < 3 * p);
            }
            q += !(l || u || m);
        }
        return q;
    }
    void refine(Trace &tr, const vector<U> &d, int count) {
        // d[j] = draw j of this phase
        vector<Pairs> rows(n);
        for (int y = 0; y < n; y++) for (int t : tr.times[y]) rows[y].push_back({d[2 * t], d[2 * t + 1]});
        ++refined;
        for (int mode = 0; mode < 2; mode++)
            for (int a = 0; a < na; a++) {
                if (count >= sizes[a]) { ++tr.st[mode][a][0]; continue; }
                Res r = decide(rows, sizes[a], mode, p, cap);
                CHECK(r.q0 == count);
                ++tr.st[mode][a][r.stage];
                if (r.stage >= 5 && tr.notes.size() < 400) {
                    string s = to_string(d[0]) + " " + "FR"[mode] + to_string(sizes[a]) + " stage" + to_string(r.stage) +
                               " q1=" + to_string(r.q1) + " members=" + to_string(r.members) + " cap=" + to_string(r.capacity) +
                               " branches=" + to_string(r.branches);
                    if (r.stage == 5) { s += " cover"; for (int m = 2; m < (int)r.cover.size(); m++) if (r.cover[m]) s += " " + to_string(m) + "x" + to_string(r.cover[m]); }
                    tr.notes.push_back(s);
                }
            }
    }
    int maxA() const { return *max_element(sizes.begin(), sizes.end()); }

    int run() {
        U start = anchor, total = 0, ss = 0, blocks = 0;
        const int ext = D + 2 * width + 64;
        vector<U> states(page + ext + 64);
        const int words = states.size() / 64;
        vector<U> A1(words + 2), A2(words + 2);
        vector<Bits> m0(L), m1(L), m2(L);
        U pre = rev ? power(g, D - 1, p) : 1;  // reverse page begins D-1 positions earlier
        const int thr = maxA();
        for (U done = 0; done < limit; done += min<U>(page, limit - done)) {
            if (cpu_seconds() >= 1790) return 7;
            int m = int(min<U>(page, limit - done));
            U s = anchor * pre % p;
            for (int i = 0; i < words; i++) {
                U x = 0, y = 0;
                for (int j = 0; j < 64; j++) {
                    int k = 64 * i + j;
                    states[k] = s;
                    if (rev) {
                        U h = (s + p / 2) / p, t3 = (2 * s + p / 2) / p;  // R(2), R(3) ordinals
                        x |= U(h == 0) << j;   // L
                        y |= U(t3 == 1) << j;  // M
                        s = step(s, inv);
                    } else {
                        x |= U(2 * s > p) << j;                        // U
                        y |= U(4 * min(s, p - s) < p) << j;            // outside M
                        s = step(s, g);
                    }
                }
                A1[i] = x; A2[i] = y;
            }
            A1[words] = A1[words + 1] = A2[words] = A2[words + 1] = 0;
            int off = rev ? D - 1 : 0;  // array index of phase 0's first draw
            CHECK(states[off] == anchor);
            for (int i = 0; i < m; i++) { U v = states[off + i]; total += v; ss += v * v; }
            anchor = states[off + m];
            CHECK(anchor == states[off] * power(rev ? inv : g, m, p) % p);
            for (int base = 0; base < m; base += width) {
                int valid = min(width, m - base);
                for (int t = 0; t < L; t++) {
                    if (!rev) {
                        long j = base + 2 * t;
                        Bits h0 = align_bits(A1.data(), j), h1 = align_bits(A1.data(), j + 1);
                        Bits o0 = align_bits(A2.data(), j), o1 = align_bits(A2.data(), j + 1);
                        m0[t] = h0 & h1;     // no draw in L
                        m1[t] = ~(h0 | h1);  // no draw in U
                        m2[t] = o0 & o1;     // no draw in M
                    } else {
                        long j0 = base + off - 2 * t, j1 = j0 - 1;
                        Bits l0 = align_bits(A1.data(), j0), l1 = align_bits(A1.data(), j1);
                        Bits c0 = align_bits(A2.data(), j0), c1 = align_bits(A2.data(), j1);
                        m0[t] = l0 | l1;     // some draw in L
                        m1[t] = ~(l0 & l1);  // some draw in U
                        m2[t] = c0 | c1;     // some draw in M
                    }
                }
                for (auto &tr : batch) {
                    Bits slice[levels]{};
                    if (!rev) {
                        for (auto &ts : tr.times) {
                            if (ts.empty()) continue;
                            Bits a{}, b{}, c{};
                            for (int t : ts) { a |= m0[t]; b |= m1[t]; c |= m2[t]; }
                            Bits inc = a & b & c;
                            for (int k = 0; k < levels; k++) { Bits sv = slice[k]; slice[k] ^= inc; inc &= sv; }
                        }
                    } else {
                        Bits q[84]; int cnt = 0;
                        for (int y = n - 1; y >= 0; y--) {
                            auto &ts = tr.times[y];
                            if (ts.empty()) continue;
                            Bits a = ~Bits{}, b = ~Bits{}, c = ~Bits{};
                            for (auto it = ts.rbegin(); it != ts.rend(); ++it) { a &= m0[*it]; b &= m1[*it]; c &= m2[*it]; }
                            q[cnt++] = ~(a | b | c);
                        }
                        for (int k = 0; cnt; ++k) {
                            Bits x = q[0]; int j = 1, cc = 0;
                            for (; j + 1 < cnt; j += 2) { Bits y = q[j], z = q[j + 1], h = y ^ z; q[cc++] = (y & z) | (x & h); x ^= h; }
                            if (j < cnt) { q[cc++] = x & q[j]; x ^= q[j]; }
                            CHECK(k < levels);
                            slice[k] = x; cnt = cc;
                        }
                    }
                    for (int i = 0; i < valid; i++) {
                        int w = i / 64, b = i % 64, count = 0;
                        for (int k = 0; k < levels; k++) count |= int((slice[k][w] >> b) & 1) << k;
                        CHECK(count <= n);
                        ++tr.hist[count];
                        int idx = base + i;
                        bool seam = (idx == 0 || idx == m - 1);
                        if (seam || count < thr) {
                            U x0 = states[off + idx];
                            if (seam) { CHECK(scalar_q0(tr, x0) == count); ++seam_checks; }
                            if (count < thr) {
                                vector<U> d(D);
                                for (int j = 0; j < D; j++) d[j] = rev ? states[off + idx - j] : states[idx + j];
                                CHECK(d[0] == x0 && (D < 2 || d[1] == x0 * g % p));
                                CHECK(scalar_q0(tr, x0) == count);
                                refine(tr, d, count);
                            } else {
                                for (int mode = 0; mode < 2; mode++) for (int a = 0; a < na; a++) ++tr.st[mode][a][0];
                            }
                        } else {
                            for (int mode = 0; mode < 2; mode++) for (int a = 0; a < na; a++) ++tr.st[mode][a][0];
                        }
                    }
                }
            }
            ++blocks;
            if (blocks % 4096 == 0) cerr << (rev ? "reverse " : "forward ") << done + m << " cpu " << cpu_seconds() << endl;
        }
        if (limit == p - 1) CHECK(start == anchor);
        cout << limit << ' ' << total << ' ' << ss << ' ' << blocks << ' ' << cpu_seconds() << ' ' << seam_checks << ' ' << refined << '\n';
        for (auto &tr : batch) {
            cout << tr.name;
            for (int i = 0; i <= n; i++) cout << ' ' << tr.hist[i];
            for (int mode = 0; mode < 2; mode++)
                for (int a = 0; a < na; a++) {
                    U sum = 0;
                    for (int k = 0; k < 7; k++) { cout << ' ' << tr.st[mode][a][k]; sum += tr.st[mode][a][k]; }
                    CHECK(sum == limit);
                }
            cout << '\n';
            for (auto &s : tr.notes) cout << "# " << tr.name << ' ' << s << '\n';
        }
        return 0;
    }
};

// probe: lines "p n A rounded cap" then n rows "k a1 b1 ... ak bk"
void probe() {
    U p; int n, A, rd; long cap;
    while (cin >> p >> n >> A >> rd >> cap) {
        vector<Pairs> rows(n);
        for (auto &v : rows) { int k; cin >> k; v.resize(k); for (auto &x : v) cin >> x.first >> x.second; }
        Res r = decide(rows, A, rd, p, cap);
        cout << r.q0 << ' ' << r.q1 << ' ' << r.members << ' ' << r.capacity << ' ' << r.stage << ' ' << r.branches;
        for (int m = 2; m < (int)r.cover.size(); m++) if (r.cover[m]) cout << ' ' << m << 'x' << r.cover[m];
        cout << '\n';
    }
}

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    CHECK(argc == 2);
    string mode = argv[1];
    if (mode == "probe") { probe(); return 0; }
    CHECK(mode == "forward" || mode == "reverse");
    Scan s; s.rev = mode == "reverse"; s.read();
    return s.run();
}
