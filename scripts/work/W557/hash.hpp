#pragma once
#include "common.hpp"
using U=uint64_t;
const U B=1000003;
U power[140]={1};
U hashseq(const int*s,int n){
    int last[128]={};U h=0;
    for(int i=0;i<n;i++){
        h=h*B+(last[s[i]]?i+1-last[s[i]]:0);
        last[s[i]]=i+1;
    }
    return h;
}
struct Index {
    V prev,next;
    Index(const V&z):prev(z.size()),next(z.size()){
        int last[128]={};
        for(int i=0;i<int(z.size());i++){
            int &j=last[z[i]];
            if(j)next[j-1]=prev[i]=i+1-j;
            j=i+1;
        }
    }
    template<class F> void roll(int n,F check){
        U h=0;int types=0;
        for(int i=0;i<n;i++){h=h*B+prev[i];types+=!prev[i];}
        for(int a=0;;a++){
            check(a,h,types);
            if(a+n==int(prev.size()))break;
            int k=next[a],d=prev[a+n];
            if(k&&k<n)h-=power[n-1-k]*k;
            else --types;
            if(d>=n||!d)d=0,++types;
            h=h*B+d;
        }
    }
};
