#pragma once
#include "ordinal.hpp"
#include <ctime>
#include <string>
using namespace std;

using Bits=__uint128_t;
inline int weight(Bits x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
inline Bits bit(int i){return Bits(1)<<i;}
inline int first(Bits x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}
struct Graph {
    Bits closed[82]{};
    Bits live=0;
};

// Is there a k-set whose closed union is below bound?
bool small(const Bits *rows,int n,int k,Bits acc,int bound){
    for(int i=0;i<=n-k;++i){
        Bits x=acc|rows[i];
        if(weight(x)>=bound) continue;
        if(k==1 || small(rows+i+1,n-i-1,k-1,x,bound)) return true;
    }
    return false;
}

// Independent dual search. Need k vertices with at least L common
// non-neighbors. The intersection shrinks, so filter the tail first.
bool biclique(const Bits *opposite,int n,int k,int L,Bits allow){
    Bits temp[82];
    int m=0;
    for(int j=n-1;j>=0;--j){
        Bits z=opposite[j]&allow;
        if(weight(z)<L) continue;
        if(k==1) return true;
        if(m>=k-1 && biclique(temp,m,k-1,L,z)) return true;
        temp[m++]=z;
    }
    return false;
}

template<bool Verify>
bool exclude(const Graph& g,int a,int &cert){
    Bits live=g.live;
    for(int removed=0;removed<=4;removed++){
        int n=weight(live);
        if(n<=a) break;
        Bits data[82];
        int i=0,lo=100,bad=-1;
        for(Bits v=live;v;v&=v-1){
            int r=first(v);
            Bits x=g.closed[r]&live;
            if(weight(x)<lo){ lo=weight(x); bad=r; }
            data[i++]=Verify ? live^x : x;
        }
        for(int k:{5,6,7,8,4,3}){
            if(k>n-a) continue;
            bool fail;
            if constexpr(Verify) fail=biclique(data,n,k,n-a-k+1,live);
            else fail=small(data,n,k,0,a+k);
            if(!fail){cert=10*removed+k; return true;}
        }
        live^=bit(bad);
    }
    return false;
}

