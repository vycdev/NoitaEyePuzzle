// W770: k consecutive Park-Miller draws per event, completely free selector among them.
// Generalises W757's two.cpp (k = 2) to any k >= 1.
// A rank in a pool of size m with ordinal o fits a visit at clock t iff o is the ordinal of one of
// the draws x_{kt}, ..., x_{kt+k-1}. Every bin of size >= 2 lies inside L=[0,1/2), U=[1/2,1) or
// M=[1/4,3/4) (W757 lemma, rechecked); a rank failing all three regions is a forced singleton.
// Modes: forward | reverse (orbit scans), probe (exact decision on supplied draws).
#include <algorithm>
#include <array>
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
constexpr int W = 4, width = 256, page = 65536, levels = 7, NST = 8;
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
inline U power(U x, U e, U p) { U r = 1; for (x %= p; e; e >>= 1, x = x * x % p) if (e & 1) r = r * x % p; return r; }

// ---------------------------------------------------------------- exact decision
// rows[y] = flat list of draws, K per visit (visit i uses rows[y][K*i .. K*i+K-1])
using Row = vector<U>;
struct Res { int q0 = 0, q1 = 0, members = 0, capacity = 0, stage = 0, bound = 0, ends = 0; long branches = 0; vector<int> cover; };
// stage: 0 region reject, 1 end-bin bound reject, 2 bins reject,
//        3 count-bound reject (sum (m-1) min(min_o c_m(o), n/m) < n-A), 4 capacity reject
//        (sum (m-1) K_m < n-A, K_m = most disjoint valid size-m pools by b-matching),
//        5 exact cover exhausted (reject), 6 cover found (SURVIVOR), 7 capped (UNKNOWN)
constexpr U ALL = ~U(0);

struct Matcher {
    int n;
    const vector<vector<U>> *E;  // E[m][y]: bitmask of eligible ordinals (ALL = unseen, universal)
    vector<int> owner;
    vector<pair<int, int>> units;
    vector<int> seen; int stamp = 0, blocked = -1;
    bool ok(int y, int u) const { return ((*E)[units[u].first][y] >> units[u].second) & 1; }
    bool aug(int u) {
        for (int y = 0; y < n; y++) {
            if (y == blocked || seen[y] == stamp || !ok(y, u)) continue;
            seen[y] = stamp;
            if (owner[y] < 0 || aug(owner[y])) { owner[y] = u; return true; }
        }
        return false;
    }
    bool feasible(const vector<int> &c, int fixy = -1, int fixm = 0, int fixk = 0) {
        units.clear();
        owner.assign(n, -1);
        seen.assign(n, 0); stamp = 0;
        blocked = -1;
        if (fixy >= 0 && !(((*E)[fixm][fixy] >> fixk) & 1)) return false;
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

Res decide(const vector<Row> &rows, int K, int A, int rounded, U p, long cap) {
    int n = rows.size(), top = n - A + 1;  // largest pool size
    Res r;
    CHECK(1 <= A && A < n && top <= 64);
    for (auto &v : rows) {
        if (v.empty()) continue;  // unseen rank: universal
        bool okL = true, okU = true, okM = true;
        for (size_t i = 0; i < v.size(); i += K) {
            bool l = false, u = false, mm = false;
            for (int j = 0; j < K; j++) { U a = v[i + j]; l |= 2 * a < p; u |= 2 * a > p; mm |= (4 * a > p && 4 * a < 3 * p); }
            okL &= l; okU &= u; okM &= mm;
        }
        r.q0 += !(okL || okU || okM);
    }
    if (r.q0 >= A) { r.stage = 0; return r; }
    // stage 1, end-bin bound: every pool of size m' >= m has a bottom rank (ordinal 0 of m', inside the
    // ordinal-0 bin of m, bins nested) and a distinct top rank. N_m = #pools of size >= m satisfies
    // N_m <= b_m, t_m, floor(u_m/2), A-q0, and sum_{m>=2} N_m = n-A.
    {
        vector<U> beta(n, 0), tau(n, p);
        vector<char> seenr(n, 0);
        for (int y = 0; y < n; y++) {
            auto &v = rows[y];
            if (v.empty()) continue;
            seenr[y] = 1;
            U b = 0, t = p;
            for (size_t i = 0; i < v.size(); i += K) {
                U lo = v[i], hi = v[i];
                for (int j = 1; j < K; j++) { lo = min(lo, v[i + j]); hi = max(hi, v[i + j]); }
                b = max(b, lo); t = min(t, hi);
            }
            beta[y] = b; tau[y] = t;
        }
        long eb = 0; int C = A - r.q0;
        for (int m = 2; m <= top; m++) {
            int bm = 0, tm = 0, um = 0;
            for (int y = 0; y < n; y++) {
                bool bb = !seenr[y] || ordk(beta[y], m, rounded, p) == 0;
                bool tt = !seenr[y] || ordk(tau[y], m, rounded, p) == m - 1;
                bm += bb; tm += tt; um += bb || tt;
            }
            eb += min(min(bm, tm), min(um / 2, C));
        }
        r.ends = eb;
        if (eb < n - A) { r.stage = 1; return r; }
    }
    vector<vector<U>> E(top + 1, vector<U>(n, 0));
    vector<char> any(n, 0);
    for (int m = 2; m <= top; m++)
        for (int y = 0; y < n; y++) {
            auto &v = rows[y];
            if (v.empty()) { E[m][y] = ALL; any[y] = 1; continue; }
            U e = (m == 64) ? ALL : ((U(1) << m) - 1);
            for (size_t i = 0; i < v.size() && e; i += K) {
                U h = 0;
                for (int j = 0; j < K; j++) h |= U(1) << ordk(v[i + j], m, rounded, p);
                e &= h;
            }
            E[m][y] = e;
            if (e) any[y] = 1;
        }
    r.q1 = n - accumulate(any.begin(), any.end(), 0);
    CHECK(r.q1 >= r.q0);
    if (r.q1 >= A) { r.stage = 2; return r; }
    // count bound: K_m <= min_o #{y : o in E_m(y)} and K_m <= n/m
    long bound = 0;
    for (int m = 2; m <= top; m++) {
        int lo = n / m;
        for (int o = 0; o < m && lo; o++) {
            int c = 0;
            for (int y = 0; y < n; y++) c += (E[m][y] >> o) & 1;
            lo = min(lo, c);
        }
        bound += long(m - 1) * lo;
    }
    r.bound = bound;
    if (bound < n - A) { r.stage = 3; return r; }
    Matcher M; M.n = n; M.E = &E;
    vector<int> Kc(top + 1, 0), c(top + 1, 0);
    long cap_sum = 0;
    for (int m = 2; m <= top; m++) {
        fill(c.begin(), c.end(), 0);
        while ((Kc[m] + 1) * m <= n) {
            c[m] = Kc[m] + 1;
            if (!M.feasible(c)) break;
            ++Kc[m];
        }
        cap_sum += long(m - 1) * Kc[m];
    }
    r.capacity = cap_sum;
    if (cap_sum < n - A) { r.stage = 4; return r; }
    vector<int> ms;
    for (int m = 2; m <= top; m++) if (Kc[m]) ms.push_back(m);
    vector<long> suffix(ms.size() + 1, 0);
    for (int i = ms.size() - 1; i >= 0; i--) suffix[i] = suffix[i + 1] + long(ms[i] - 1) * Kc[ms[i]];
    fill(c.begin(), c.end(), 0);
    long branches = 0;
    bool found = false, capped = false;
    auto rec = [&](auto &&self, size_t i, int rem) -> void {
        if (found || capped) return;
        if (rem == 0) { found = true; return; }
        if (i == ms.size() || suffix[i] < rem) return;
        int m = ms[i];
        self(self, i + 1, rem);
        for (int k = 1; k <= Kc[m] && k * (m - 1) <= rem && !found && !capped; k++) {
            c[m] = k;
            if (++branches > cap) { capped = true; break; }
            if (!M.feasible(c)) break;
            self(self, i + 1, rem - k * (m - 1));
        }
        if (!found) c[m] = 0;
    };
    rec(rec, 0, n - A);
    r.branches = branches;
    if (found) { r.stage = 6; r.cover = c; return r; }
    r.stage = capped ? 7 : 5;
    return r;
}

// ---------------------------------------------------------------- scans
struct Trace {
    string name;
    vector<vector<int>> times;
    array<U, 84> hist{};
    U st[2][3][NST]{};
    vector<string> notes;
    U first_fit[2][3]{};  // first fitting first-draw per (sampler, alphabet), 0 = none yet
    int skip = 0;  // bit mode*na+a set: cell not evaluated in this run
};

inline Bits align_bits(const U *v, long t) {
    Bits x{}, y{};
    long j = t / 64; int k = t % 64;
    for (int i = 0; i < W; i++) { x[i] = v[j + i]; y[i] = v[j + i + 1]; }
    return k ? (x >> k) | (y << (64 - k)) : x;
}

// bit-sliced helpers
static void csa_count(Bits *q, int cnt, Bits *slice, int nslice) {  // popcount of cnt masks into nslice slices
    for (int k = 0; k < nslice; k++) slice[k] = Bits{};
    for (int k = 0; cnt; ++k) {
        Bits x = q[0]; int j = 1, cc = 0;
        for (; j + 1 < cnt; j += 2) { Bits y = q[j], z = q[j + 1], h = y ^ z; q[cc++] = (y & z) | (x & h); x ^= h; }
        if (j < cnt) { q[cc++] = x & q[j]; x ^= q[j]; }
        CHECK(k < nslice);
        slice[k] = x; cnt = cc;
    }
}
static void add_shifted(Bits *acc, int nacc, const Bits *v, int nv, int shift) {  // acc += v << shift
    Bits carry{};
    for (int k = shift; k < nacc; k++) {
        Bits b = (k - shift < nv) ? v[k - shift] : Bits{};
        Bits s = acc[k] ^ b ^ carry;
        carry = (acc[k] & b) | (carry & (acc[k] ^ b));
        acc[k] = s;
    }
}
static void bs_add_const(Bits *acc, int nacc, U c) {
    Bits carry{};
    for (int k = 0; k < nacc; k++) {
        Bits b = ((c >> k) & 1) ? ~Bits{} : Bits{};
        Bits s = acc[k] ^ b ^ carry;
        carry = (acc[k] & b) | (carry & (acc[k] ^ b));
        acc[k] = s;
    }
}
static Bits geq(const Bits *x, const Bits *y, int nb) {  // lanes where x >= y (unsigned)
    Bits borrow{};
    for (int k = 0; k < nb; k++) borrow = (~x[k] & y[k]) | (~(x[k] ^ y[k]) & borrow);
    return ~borrow;
}

struct Scan {
    U p, g, inv, anchor, limit;
    int n, L = 1, D = 2, na, K = 2, stopfit = 0, ends = 0;
    // packed end-bin bound (ends = 1): ladder sizes, weights, thresholds per sampler
    vector<int> lad = {3, 4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 20, 24, 28, 32, 40, 48, 56}, wt;
    U thb[2][32]{}, tht[2][32]{};
    U ends_checks = 0, ends_refined = 0;
    vector<int> sizes;
    vector<Trace> batch;
    bool rev;
    long cap;
    U seam_checks = 0, refined = 0;
    void read() {
        int jobs;
        cin >> p >> g >> anchor >> limit >> n >> na >> jobs >> cap >> K >> stopfit >> ends;
        for (size_t i = 0; i < lad.size(); i++) wt.push_back((i + 1 < lad.size() ? lad[i + 1] : 57) - lad[i]);
        for (int mode = 0; mode < 2; mode++)
            for (size_t i = 0; i < lad.size(); i++) {
                int m = lad[i];
                U lo = 0, hi = p;  // smallest x with ordk(x) >= 1 (p if none)
                while (lo < hi) { U mid = (lo + hi) / 2; if (ordk(mid, m, mode, p) >= 1) hi = mid; else lo = mid + 1; }
                thb[mode][i] = lo;
                lo = 0, hi = p;    // smallest x with ordk(x) >= m-1
                while (lo < hi) { U mid = (lo + hi) / 2; if (ordk(mid, m, mode, p) >= m - 1) hi = mid; else lo = mid + 1; }
                tht[mode][i] = lo;
            }
        CHECK(1 < n && n <= 82 && na >= 1 && na <= 3 && limit <= p - 1 && K >= 1 && K <= 16);
        inv = power(g, p - 2, p);
        CHECK(g * inv % p == 1);
        sizes.resize(na);
        for (int &a : sizes) cin >> a;
        batch.resize(jobs);
        for (auto &t : batch) {
            cin >> t.name >> t.skip;
            t.times.resize(n);
            for (auto &row : t.times) {
                int k; cin >> k; row.resize(k);
                for (int &v : row) cin >> v;
                CHECK(is_sorted(row.begin(), row.end()) && adjacent_find(row.begin(), row.end()) == row.end());
                if (k) L = max(L, row.back() + 1);
            }
        }
        CHECK(bool(cin));
        D = K * L;
    }
    U step(U s, U mul) const {
        if (p == 2147483647 && mul == g) { U u = s * g, x = (u >> 31) + (u & p); return x >= p ? x - p : x; }
        return s * mul % p;
    }
    int scalar_q0(const Trace &tr, U x0) const {
        vector<U> d(D);
        U s = x0;
        for (int j = 0; j < D; j++) { d[j] = s; s = s * g % p; }
        int q = 0;
        for (auto &ts : tr.times) {
            if (ts.empty()) continue;
            bool l = true, u = true, m = true;
            for (int t : ts) {
                bool a = false, b = false, c = false;
                for (int j = 0; j < K; j++) { U x = d[K * t + j]; a |= 2 * x < p; b |= 2 * x > p; c |= (4 * x > p && 4 * x < 3 * p); }
                l &= a; u &= b; m &= c;
            }
            q += !(l || u || m);
        }
        return q;
    }
    bool all_fit() const {
        if (!stopfit) return false;
        for (auto &tr : batch) for (int mode = 0; mode < 2; mode++) for (int a = 0; a < na; a++) if (!tr.first_fit[mode][a] && !((tr.skip >> (mode * na + a)) & 1)) return false;
        return true;
    }
    void refine(Trace &tr, const vector<U> &d, int count) {
        vector<Row> rows(n);
        for (int y = 0; y < n; y++) for (int t : tr.times[y]) for (int j = 0; j < K; j++) rows[y].push_back(d[K * t + j]);
        ++refined;
        for (int mode = 0; mode < 2; mode++)
            for (int a = 0; a < na; a++) {
                if ((tr.skip >> (mode * na + a)) & 1) continue;
                if (count >= sizes[a]) { ++tr.st[mode][a][0]; continue; }
                if (stopfit && tr.first_fit[mode][a]) { ++tr.st[mode][a][0]; continue; }  // cell settled: not re-decided
                Res r = decide(rows, K, sizes[a], mode, p, cap);
                CHECK(r.q0 == count);
                ++tr.st[mode][a][r.stage];
                if (r.stage == 6 && !tr.first_fit[mode][a]) tr.first_fit[mode][a] = d[0];
                if (r.stage >= 6 && tr.notes.size() < 4000) {
                    string s = to_string(d[0]) + " " + "FR"[mode] + to_string(sizes[a]) + " stage" + to_string(r.stage) +
                               " q1=" + to_string(r.q1) + " bound=" + to_string(r.bound) +
                               " cap=" + to_string(r.capacity) + " branches=" + to_string(r.branches);
                    if (r.stage == 6) { s += " cover"; for (int m = 2; m < (int)r.cover.size(); m++) if (r.cover[m]) s += " " + to_string(m) + "x" + to_string(r.cover[m]); }
                    tr.notes.push_back(s);
                }
            }
    }
    int maxA() const { return *max_element(sizes.begin(), sizes.end()); }

    int run(double cpu_cap) {
        U start = anchor, total = 0, ss = 0, blocks = 0, done = 0;
        const int ext = D + 2 * width + 64;
        vector<U> states(page + ext + 64);
        const int words = states.size() / 64;
        vector<U> A1(words + 2), A2(words + 2);
        const int NL = lad.size();
        vector<U> BB(ends ? 2 * NL * (words + 2) : 0), TB(ends ? 2 * NL * (words + 2) : 0);
        auto bbp = [&](int mode, int i) { return BB.data() + (size_t(mode) * NL + i) * (words + 2); };
        auto tbp = [&](int mode, int i) { return TB.data() + (size_t(mode) * NL + i) * (words + 2); };
        vector<Bits> cb(L), ct(L);
        vector<Bits> m0(L), m1(L), m2(L);
        U pre = rev ? power(g, D - 1, p) : 1;
        const int thr = maxA();
        int status = 0;  // 0 complete, 7 cpu cap, 8 every cell fitted (stopped early)
        for (; done < limit; done += min<U>(page, limit - done)) {
            if (cpu_seconds() >= cpu_cap) { status = 7; break; }
            if (all_fit()) { status = 8; break; }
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
                        s = s * inv % p;
                    } else {
                        x |= U(2 * s > p) << j;
                        y |= U(4 * min(s, p - s) < p) << j;
                        s = step(s, g);
                    }
                }
                A1[i] = x; A2[i] = y;
            }
            A1[words] = A1[words + 1] = A2[words] = A2[words + 1] = 0;
            if (ends) {
                for (int mode = 0; mode < 2; mode++)
                    for (int i = 0; i < NL; i++) {
                        U *pb = bbp(mode, i), *pt = tbp(mode, i);
                        int m = lad[i];
                        for (int w = 0; w < words; w++) {
                            U x = 0, y = 0;
                            for (int j = 0; j < 64; j++) {
                                U s = states[64 * w + j];
                                if (rev) {
                                    int o = ordk(s, m, mode, p);
                                    x |= U(o == 0) << j; y |= U(o == m - 1) << j;
                                } else {
                                    x |= U(s < thb[mode][i]) << j; y |= U(s >= tht[mode][i]) << j;
                                }
                            }
                            pb[w] = x; pt[w] = y;
                        }
                        pb[words] = pb[words + 1] = pt[words] = pt[words + 1] = 0;
                    }
            }
            int off = rev ? D - 1 : 0;
            CHECK(states[off] == anchor);
            for (int i = 0; i < m; i++) { U v = states[off + i]; total += v; ss += v * v; }
            anchor = states[off + m];
            CHECK(anchor == states[off] * power(rev ? inv : g, m, p) % p);
            for (int base = 0; base < m; base += width) {
                int valid = min(width, m - base);
                for (int t = 0; t < L; t++) {
                    if (!rev) {
                        Bits a = ~Bits{}, b = ~Bits{}, c = ~Bits{};
                        for (int j = 0; j < K; j++) {
                            long q = base + long(K) * t + j;
                            Bits h = align_bits(A1.data(), q), o = align_bits(A2.data(), q);
                            a &= h; b &= ~h; c &= o;
                        }
                        m0[t] = a; m1[t] = b; m2[t] = c;  // no draw in L / U / M
                    } else {
                        Bits a{}, b{}, c{};
                        for (int j = 0; j < K; j++) {
                            long q = base + off - long(K) * t - j;
                            Bits l = align_bits(A1.data(), q), mm = align_bits(A2.data(), q);
                            a |= l; b |= ~l; c |= mm;
                        }
                        m0[t] = a; m1[t] = b; m2[t] = c;  // some draw in L / U / M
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
                    Bits pass[2][3];
                    if (ends) {
                        for (int mode = 0; mode < 2; mode++) {
                            Bits Sacc[16]{};
                            for (int li = 0; li < NL; li++) {
                                const U *pb = bbp(mode, li), *pt = tbp(mode, li);
                                for (int t = 0; t < L; t++) {
                                    Bits a{}, c{};
                                    for (int j = 0; j < K; j++) {
                                        long q = rev ? base + off - long(K) * t - j : base + long(K) * t + j;
                                        a |= align_bits(pb, q); c |= align_bits(pt, q);
                                    }
                                    cb[t] = a; ct[t] = c;
                                }
                                Bits qq[84]; int cnt = 0;
                                for (auto &ts : tr.times) {
                                    if (ts.empty()) { qq[cnt++] = ~Bits{}; continue; }
                                    Bits fb = ~Bits{}, ft = ~Bits{};
                                    for (int t : ts) { fb &= cb[t]; ft &= ct[t]; }
                                    qq[cnt++] = fb | ft;
                                }
                                Bits cnts[7];
                                csa_count(qq, cnt, cnts, 7);
                                for (int bit = 0; bit < 6; bit++) if ((wt[li] >> bit) & 1) add_shifted(Sacc, 16, cnts, 7, bit);
                            }
                            bs_add_const(Sacc, 16, 256);  // X = S + 256
                            for (int a = 0; a < na; a++) {
                                Bits Y[16]{};
                                for (int k = 0; k < levels; k++) Y[k + 1] = slice[k];  // 2*q0
                                long c = 2L * (n - 2 * sizes[a]) + 256;
                                CHECK(c >= 0);
                                bs_add_const(Y, 16, U(c));
                                pass[mode][a] = geq(Sacc, Y, 16);  // S - 2 q0 >= 2(n - 2A)
                            }
                        }
                    }
                    for (int i = 0; i < valid; i++) {
                        int w = i / 64, b = i % 64, count = 0;
                        for (int k = 0; k < levels; k++) count |= int((slice[k][w] >> b) & 1) << k;
                        CHECK(count <= n);
                        ++tr.hist[count];
                        int idx = base + i;
                        bool seam = (idx == 0 || idx == m - 1);
                        U x0 = states[off + idx];
                        if (seam) { CHECK(scalar_q0(tr, x0) == count); ++seam_checks; }
                        bool need = count < thr;
                        if (need && ends) {
                            need = false;
                            for (int mode = 0; mode < 2; mode++) for (int a = 0; a < na; a++)
                                if (!((tr.skip >> (mode * na + a)) & 1) && count < sizes[a] && ((pass[mode][a][w] >> b) & 1)) need = true;
                            if (!need) {
                                if (seam) {  // soundness check: the exact chain must also reject every cell by stage 1
                                    vector<U> d(D);
                                    for (int j = 0; j < D; j++) d[j] = rev ? states[off + idx - j] : states[idx + j];
                                    vector<Row> rows(n);
                                    for (int y = 0; y < n; y++) for (int t : tr.times[y]) for (int j = 0; j < K; j++) rows[y].push_back(d[K * t + j]);
                                    for (int mode = 0; mode < 2; mode++) for (int a = 0; a < na; a++) {
                                        if ((tr.skip >> (mode * na + a)) & 1) continue;
                                        Res r = decide(rows, K, sizes[a], mode, p, cap);
                                        CHECK(r.stage <= 1 && (r.stage == 1) == (count < sizes[a]));
                                    }
                                    ++ends_checks;
                                }
                                for (int mode = 0; mode < 2; mode++) for (int a = 0; a < na; a++)
                                    if (!((tr.skip >> (mode * na + a)) & 1)) ++tr.st[mode][a][count < sizes[a] ? 1 : 0];
                                continue;
                            }
                            ++ends_refined;
                        }
                        if (need) {
                            vector<U> d(D);
                            for (int j = 0; j < D; j++) d[j] = rev ? states[off + idx - j] : states[idx + j];
                            CHECK(d[0] == x0 && (D < 2 || d[1] == x0 * g % p));
                            refine(tr, d, count);
                        } else {
                            for (int mode = 0; mode < 2; mode++) for (int a = 0; a < na; a++) if (!((tr.skip >> (mode * na + a)) & 1)) ++tr.st[mode][a][0];
                        }
                    }
                }
            }
            ++blocks;
            if (blocks % 4096 == 0) cerr << (rev ? "reverse " : "forward ") << done + m << " cpu " << cpu_seconds() << endl;
        }
        if (status == 0 && limit == p - 1) CHECK(start == anchor);
        cout << status << ' ' << done << ' ' << total << ' ' << ss << ' ' << blocks << ' ' << cpu_seconds() << ' ' << seam_checks << ' ' << refined << ' ' << ends_checks << ' ' << ends_refined << '\n';
        for (auto &tr : batch) {
            cout << tr.name;
            for (int i = 0; i <= n; i++) cout << ' ' << tr.hist[i];
            for (int mode = 0; mode < 2; mode++)
                for (int a = 0; a < na; a++) {
                    U sum = 0;
                    for (int k = 0; k < NST; k++) { cout << ' ' << tr.st[mode][a][k]; sum += tr.st[mode][a][k]; }
                    CHECK(sum == (((tr.skip >> (mode * na + a)) & 1) ? 0 : done));
                    cout << ' ' << tr.first_fit[mode][a];
                }
            cout << '\n';
            for (auto &s : tr.notes) cout << "# " << tr.name << ' ' << s << '\n';
        }
        return 0;
    }
};

// probe: lines "p n K A rounded cap" then n rows "v d_1 ... d_{K v}"
void probe() {
    U p; int n, K, A, rd; long cap;
    while (cin >> p >> n >> K >> A >> rd >> cap) {
        vector<Row> rows(n);
        for (auto &v : rows) { int k; cin >> k; v.resize(k * K); for (auto &x : v) cin >> x; }
        Res r = decide(rows, K, A, rd, p, cap);
        cout << r.q0 << ' ' << r.ends << ' ' << r.q1 << ' ' << r.bound << ' ' << r.capacity << ' ' << r.stage << ' ' << r.branches;
        for (int m = 2; m < (int)r.cover.size(); m++) if (r.cover[m]) cout << ' ' << m << 'x' << r.cover[m];
        cout << '\n';
    }
}

int main(int argc, char **argv) {
    ios::sync_with_stdio(false);
    CHECK(argc >= 2);
    string mode = argv[1];
    if (mode == "probe") { probe(); return 0; }
    CHECK(mode == "forward" || mode == "reverse");
    double cpu_cap = argc >= 3 ? atof(argv[2]) : 1500.0;
    Scan s; s.rev = mode == "reverse"; s.read();
    return s.run(cpu_cap);
}
