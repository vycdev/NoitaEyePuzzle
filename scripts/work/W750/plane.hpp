#pragma once
// Full 240-cell null. All geometry is in (a,z=p*b) with rational vertices.
// A: order statistics of first times by label. B: possible/certain label counts
// on each draw prefix. Branch on a disputed threshold, never on a fitted key.
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <cassert>
#include <array>
#include <numeric>
#include <vector>
#include <ctime>
using L=int64_t;
using I=__int128;
using Bits=unsigned __int128;
#ifdef SMALL
constexpr L P=167,M=5;
#else
constexpr L P=2147483647,M=16807;
#endif
constexpr L inverse_mod(L a,L m){
    L v=1;
    while(v*a%m!=1)++v;
    return v;
}
constexpr L lift=M-inverse_mod(P%M,M);
constexpr L inv=(1+P*lift)/M;
constexpr int MAX=35000,CAP=4096;
struct Cap{};
struct CellCap{};
struct Line { L x,c; };
struct Point {
    L u,v,d;
    inline L sign(Line w) const {return u*w.x+v-d*w.c;}
};
using Poly=std::vector<Point>;
I gcd128(I a,I b) {
    while(b) {I z=a%b;a=b;b=z;}
    return a;
}
Poly clip(const Poly& shape,Line w,bool high){
    Poly answer;
    Point prev=shape.back();
    L s=prev.sign(w);
    for(auto cur:shape){
        L t=cur.sign(w);
        if((s>0 && t<0) || (s<0 && t>0)){
            // Positive weighted sum, avoiding signed cross-products near 2^127.
            I a=std::abs(t),b=std::abs(s);
            I u=a*prev.u+b*cur.u,v=a*prev.v+b*cur.v,d=a*prev.d+b*cur.d;
            I g=gcd128(gcd128(u,d),v);
            assert(d/g<=P && u<=d && v<=P*d);
            Point pt{L(u/g),L(v/g),L(d/g)};
            assert(pt.sign(w)==0);
            answer.push_back(pt);
        }
        if(high?t>=0:t<=0)answer.push_back(cur);
        prev=cur;s=t;
    }
    assert(answer.size()>=3);
    return answer;
}
inline int side(const Poly& poly,Line w){
    int q=0;
    for(auto pt:poly) {
        L v=pt.sign(w);
        q|=(v>0)+2*(v<0);
        if(q==3)return -1;
    }
    assert(q);
    return q==1;
}
