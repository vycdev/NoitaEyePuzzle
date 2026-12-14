#pragma once
// Rank r(t) = P_t[track(t)]. track is computed with top swaps alone.
// P contains the tail motion through t-1; it maps original slots to current slots.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <iostream>
#include <numeric>
#include <vector>
#if defined(__aarch64__)
#include <arm_neon.h>
#endif
using namespace std;
using Byte = uint8_t;
using Deck = array<Byte,83>;
using Set = unsigned __int128;
using Hist = array<long long,83>;

struct alignas(16) Row {
    Byte v[96]{};
    void advance(const Row &scatter) {
#if defined(__aarch64__)
        // The 96-byte table has slots 0..82 and zero padding. Retain the
        // first lookup where the old position is below the second block.
        auto lo = vld1q_u8_x4(scatter.v);
        auto hi = vld1q_u8_x2(scatter.v+64);
        for (int j=0; j<96; j+=16) {
            auto x = vld1q_u8(v+j);
            auto first = vqtbl4q_u8(lo,x);
            vst1q_u8(v+j, vqtbx2q_u8(first,hi,vsubq_u8(x,vdupq_n_u8(64))));
        }
#else
        for (auto &x:v) x = scatter.v[x];
#endif
    }
};
using Bank = array<Row,83>;
using Msg = vector<Byte>;
using Packet = array<Msg,9>;

void read_exact(void *out, size_t n) {
    if (fread(out,1,n,stdin)!=n) { cerr<<"short input\n"; exit(1); }
}
int getnum() {
    Byte a[2]; read_exact(a,2);
    return a[0]+256*a[1];
}
int pop(Set x) { return __builtin_popcountll(x)+__builtin_popcountll(x>>64); }
inline Set bit(int j) { return Set(1)<<j; }

Packet tracks(const Deck &deck, const Packet &ct, int f, bool swap) {
    Packet out;
    for (int i=0;i<9;i++) {
        Deck loc;
        for (int j=0;j<83;j++) loc[deck[j]]=j;
        Byte held=deck[0];
        if (swap) {
            Byte last=ct[i][f-1];
            std::swap(loc[last],loc[held]);
            held=last;
        }
        for (int t=f;t<int(ct[i].size());t++) {
            Byte x=ct[i][t];
            out[i].push_back(loc[x]);
            if (!loc[x]) break;
            std::swap(loc[x],loc[held]);
            held=x;
        }
    }
    return out;
}

struct Trace {
    Byte r[256]{};
    int n=0;
    Set used=0;
};
Trace trace(const Msg &m, const Bank &bank, int sel, int len) {
    Row map;
    iota(map.v,map.v+83,0);
    Trace a;
    for (int t=0;t<int(m.size());t++) {
        int r=map.v[m[t]];
        a.r[t]=r;
        a.n++;
        a.used|=bit(r);
        int k=sel==0 ? r : sel==1 ? 0 : (t%len)%83;
        map.advance(bank[k]);
    }
    return a;
}

void check(const Msg &c, const Deck &initial, const Bank &bank, int sel, int len,
           int f, int swap, const Trace &a) {
    Deck d=initial;
    if (swap) iter_swap(d.begin(),find(d.begin(),d.end(),c[f-1]));
    for (int t=0;t<a.n;t++) {
        int r=find(d.begin(),d.end(),c[t+f])-d.begin();
        assert(a.r[t]==r);
        if (!r) { assert(t==a.n-1); return; }
        std::swap(d[0],d[r]);
        int k=sel==0 ? r : sel==1 ? 0 : (t%len)%83;
        Deck after{};
        for (int j=0;j<83;j++) after[bank[k].v[j]]=d[j];
        d=after;
    }
    assert(a.n==int(c.size())-f);
}

