#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <vector>

// No count can exceed 2^83. Masks and coefficients therefore fit in 128 bits.
using Wide = unsigned __int128;
using Byte = uint8_t;
using Polynomial = std::array<Wide, 31>;
inline Wide bit(int j) { return Wide(1) << j; }

// Route 1. Multiply the two-state transfer matrices along a cycle.
// The trace closes its final edge and forbids selecting a singleton.
inline Wide transfer(int n, int a, const Byte *s, Wide forced, Wide excluded) {
    if (forced & excluded) return 0;
    Wide seen = 0;
    Polynomial ways{};
    ways[0] = 1;
    for (int root=0; root<n; ++root) if (!(seen & bit(root))) {
        Polynomial both{};
        for (int prev : {0,1}) {
            Polynomial p[2]{};
            p[prev] = ways;
            int x = root;
            do {
                seen |= bit(x);
                bool take = !(excluded & bit(x)), omit = !(forced & bit(x));
                for (int k=a; k>=0; --k) {
                    p[0][k] = omit ? p[0][k]+p[1][k] : 0;
                    p[1][k] = take && k ? p[0][k-1] : 0;
                }
                x = s[x];
            } while (x != root);
            for (int k=0; k<=a; ++k) both[k] += p[prev][k];
        }
        ways = both;
    }
    return ways[a];
}

inline Wide choose(int n, int k) {
    if (k<0 || k>n) return 0;
    Wide v=1;
    for (int j=1; j<=k; ++j) v=v*(n+1-j)/j;
    return v;
}

// Route 2. First remove forced vertices and their neighbours. A remaining
// run of length m admits C(m+1-k,k) k-subsets. Split uncut cycles on one vertex.
inline Wide components(int n, int a, const Byte *s, Wide fixed, Wide ban) {
    if (fixed & ban) return 0;
    bool gone[83]{};
    int left=a;
    for (int x=0; x<n; ++x) {
        if (ban & bit(x)) gone[x]=true;
        if (fixed & bit(x)) {
            if (fixed & bit(s[x])) return 0;
            --left;
            gone[x]=gone[s[x]]=true;
        }
        if (fixed & bit(s[x])) gone[x]=true;
    }
    if (left<0) return 0;
    Polynomial ways{};
    ways[0]=1;
    auto factor = [&](int m, bool circle) {
        Polynomial q = ways;
        for (int k=1; k<=left && 2*k<=m+!circle; ++k) {
            Wide c = circle ? choose(m-k,k)+choose(m-1-k,k-1) : choose(m+1-k,k);
            for (int j=k; j<=left; ++j) q[j] += ways[j-k]*c;
        }
        ways=q;
    };
    bool seen[83]{};
    for (int start=0; start<n; ++start) if (!seen[start]) {
        int i=start, cut=-1, size=0;
        do {
            seen[i]=true;
            if (gone[i]) cut=i;
            ++size;
            i=s[i];
        } while (i!=start);
        if (cut<0) factor(size,true);
        else {
            int run=0;
            for (i=s[cut]; ; i=s[i]) {
                if (gone[i]) {
                    if (run) factor(run,false);
                    run=0;
                } else ++run;
                if (i==cut) break;
            }
        }
    }
    return ways[left];
}
