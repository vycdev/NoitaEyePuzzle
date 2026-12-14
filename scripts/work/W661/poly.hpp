#pragma once
// Read column polynomials constant term first by machine word, emit degree+1.
// Fixed allocation is checked on input. No truncation at either end.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using U = uint64_t;
#ifdef LARGE_PROJECT
constexpr int N = 48;
#else
constexpr int N = 32;
#endif
struct P {
    array<U,N> v{};
    int hi() const {
        for(int i=N-1;i>=0;i--) if(v[i]) return 64*i+63-__builtin_clzll(v[i]);
        return -1;
    }
    void add(const P& b, int shift, int top) {
        int k = shift/64, s = shift%64;
        if(!s){
            for(int i=0;i<=top/64;i++) v[k+i]^=b.v[i];
        } else {
            U prev=0;
            for(int i=0;i<=top/64;i++) {
                U x=b.v[i];
                v[k+i]^=(x<<s)^prev;
                prev=x>>(64-s);
            }
            if(prev){assert(k+top/64+1<N);v[k+top/64+1]^=prev;}
        }
    }
    void strip(){
        int k=0;
        while(k<N&&!v[k]) k++;
        if(k==N) return;
        int s=__builtin_ctzll(v[k]);
        if(k==0&&!s) return;
        for(int i=0;i<N-k;i++){
            U x=v[i+k]>>s;
            if(s&&i+k+1<N) x^=v[i+k+1]<<(64-s);
            v[i]=x;
        }
        fill(v.begin()+N-k,v.end(),0);
    }
};
P high_gcd(P a,P b){
    P *u=&a,*v=&b;
    int m=u->hi(),n=v->hi();
    while(m>=0&&n>=0){
        if(m<n){swap(u,v);swap(m,n);}
        u->add(*v,m-n,n);
        while(m>=0&&!u->v[m/64]) m=(m/64)*64-1;
        if(m>=0) m=(m/64)*64+63-__builtin_clzll(u->v[m/64]);
    }
    P g=m<0?*v:*u;
    g.strip();
    return g;
}
P low_gcd(P a,P b){
    a.strip();b.strip();
    int m=a.hi(),n=b.hi();
    if(m<0) return b;
    if(n<0) return a;
    P *u=&a,*v=&b;
    while(true){
        if(m<n){swap(u,v);swap(m,n);}
        if(n==0) return *v;
        for(int i=0;i<=n/64;i++) u->v[i]^=v->v[i];
        u->strip();
        m=u->hi();
        if(m<0) return *v;
    }
}
