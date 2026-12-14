#pragma once
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <vector>

using U = uint64_t;
using List = std::vector<int>;
using Rows = std::vector<List>;

inline int bin(int s, int m, int p, int rounded) {
    return (U(m-rounded)*s + (rounded ? p/2 : 0))/p;
}

struct Bound {
    int coarse=0, forced=0, members=0, capacity=0;
    int stage(int n, int a) const {
        if(coarse>=a) return 0;
        if(forced>=a) return 1;
        if(members<n-a+1) return 2;
        if(capacity<n-a+1) return 3;
        return 4; // unknown
    }
};

// A seen rank has at most one possible ordinal per size. Unseen ranks
// are universal. k whole pools of size m require k copies of each slot.
// Their exact deficit in seen ranks must fit within the unseen supply.
inline Bound check(const Rows &draws, int a, int rounded, int p) {
    int n=int(draws.size()), unseen=0;
    assert(1<=a && a<n);
    Bound out;
    List low(n,p), high(n), local(n), used(n);
    for(int r=0;r<n;r++){
        if(draws[r].empty()){ ++unseen; continue; }
        auto x=std::minmax_element(draws[r].begin(),draws[r].end());
        low[r]=*x.first;
        high[r]=*x.second;
        out.coarse += U(2)*low[r]<U(p) && U(2)*high[r]>U(p) &&
                      (U(4)*low[r]<U(p) || U(4)*high[r]>U(3)*p);
    }
    for(int m=2;m<=n-a+1;m++){
        List eligible,count(m);
        for(int r=0;r<n;r++){
            if(!high[r]) continue;
            int k=bin(low[r],m,p,rounded);
            if(k!=bin(high[r],m,p,rounded)) continue;
            ++count[k];
            eligible.push_back(r);
            local[r]=1;
        }
        for(int k=1;k*m<=n;k++){
            int deficit=0;
            for(int c:count) deficit+=std::max(k-c,0);
            if(deficit>unseen) break;
            out.capacity+=m;
            // Substitute any seen eligible rank at its one ordinal.
            // Any unseen rank can fill a hole or replace an incumbent.
            if(k==1) for(int r:eligible) used[r]=1;
        }
    }
    out.forced=n-unseen-std::accumulate(local.begin(),local.end(),0);
    out.members=std::accumulate(used.begin(),used.end(),0)+(out.capacity ? unseen : 0);
    assert(out.forced>=out.coarse);
    return out;
}

inline Rows read_rows(int n){
    Rows t(n);
    for(auto &row:t){
        int k; std::cin>>k;
        row.resize(k);
        for(int &v:row) std::cin>>v;
    }
    assert(std::cin);
    return t;
}

inline void probe(){
    int p,n,a,r;
    while(std::cin>>p>>n>>a>>r){
        auto rows=read_rows(n);
        auto b=check(rows,a,r,p);
        std::cout<<b.coarse<<' '<<b.forced<<' '<<b.members<<' '<<b.capacity<<' '<<b.stage(n,a)<<'\n';
    }
}
