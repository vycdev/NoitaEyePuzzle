#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <set>
#include <vector>
using namespace std;

using Bits=unsigned __int128;
using Pos=array<int,9>;
using Perm=array<uint8_t,82>;
using Mask=array<Perm,140>;
constexpr long long p=2147483647;
constexpr int LAST=83+6806;
constexpr int N=LAST+140*82;
constexpr unsigned LIMIT=2000000;
bool replay, noGrammar, survey;
int mode, clockLaw;
Perm id;
Perm base[N];
Mask masks[4];
Bits bits[82];
struct Trace {
    int lo,hi;
    Pos len;
    uint8_t y[9][140];
};
vector<Trace> traces;
const Trace *tr;
const Mask *mask;
struct Cap{};
int weight(Bits x) {return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
int low(Bits x) {return uint64_t(x) ? __builtin_ctzll(x) : 64+__builtin_ctzll(x>>64);}

Perm inverse(const Perm &v) {
    Perm out;
    for(int i=0;i<82;i++) out[v[i]]=i;
    return out;
}
uint64_t power(int j) {
    uint64_t x=16807, y=1;
    while(j) {if(j&1) y=y*x%p; x=x*x%p; j/=2;}
    return y;
}
void setup() {
    iota(id.begin(),id.end(),0);
    for(int i=0;i<82;i++) bits[i]=Bits(1)<<i;
    // The row at index s starts immediately after s draws from S.
    uint64_t state=234899046, rng[N+1];
    rng[0]=state;
    for(int t=1;t<=N;t++)
        rng[t]=replay ? power(t)*state%p : rng[t-1]*16807%p;
    for(int s=9;s<=N-82;s++) {
        Perm v=id, pos=id;
        for(int i=81;i>=1;--i) {
            uint64_t x=rng[s+82-i]*i;
            int j=replay ? x/p+(2*(x%p)>p) : (x+p/2)/p;
            if(replay) swap(pos[v[i]],pos[v[j]]);
            swap(v[i],v[j]);
        }
        base[s]=replay?pos:v;
    }
}
void compose(int absolute, int stride) {
    Perm carry=id;
    for(int t=0;t<140;t++) {
        const Perm &q=base[absolute+stride*t];
        Perm tmp;
        for(int i=0;i<82;i++) tmp[i]=replay ? carry[q[i]] : q[carry[i]];
        carry=tmp;
        // These are the maps y -> z, in order W,I,C,CI.
        masks[replay?0:1][t]=q;
        masks[replay?1:0][t]=inverse(q);
        masks[replay?2:3][t]=carry;
        masks[replay?3:2][t]=inverse(carry);
    }
}

