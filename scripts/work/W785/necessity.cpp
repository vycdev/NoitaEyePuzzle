// Test whether restoring each of three distinct omissions makes a chart fail.
// An independent permutation of card labels on each panel leaves this
// condition unchanged, so the fast path can start directly at raw c57.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <numeric>
#include <random>

namespace {
using B=uint8_t;
using Deck=std::array<B,83>;
struct Trial {
    Deck S;
    B i[30],j[30],mask;
};
bool conflict(const B *x,const B *y,int n) {
    B f[83]={},g[83]={};
    for(int k=0;k<n;k++){
        if((f[x[k]] && f[x[k]]!=1+y[k]) || (g[y[k]] && g[y[k]]!=1+x[k])) return true;
        f[x[k]]=y[k]+1;
        g[y[k]]=x[k]+1;
    }
    return false;
}
}
#include "threshold.hpp"
// Only pairs crossing the hole count. Neither endpoint can be the hole.
static bool flank(const B *x,const B *y,int l,int t,int r){
    B f[83]={},g[83]={};
    for(int i=l;i<t;i++){f[x[i]]=1+y[i];g[y[i]]=1+x[i];}
    bool v=false,w=false;
    for(int i=t+1;i<=r;i++){
        v|=(f[x[i]]&&f[x[i]]!=1+y[i]) || (g[y[i]]&&g[y[i]]!=1+x[i]);
    }
    for(int i=l;i<t&&!w;i++) for(int j=t+1;j<=r;j++)
        w|=(x[i]==x[j])!=(y[i]==y[j]);
    assert(v==w);
    return v;
}
extern "C" int baseline(const B *data){
    Deck id[83];
    for(auto &d:id) std::iota(d.begin(),d.end(),0);
    return fullscan(data,id);
}
extern "C" int experiment(const B *text,int A,int act,int variant,uint64_t seed,
                          int save_first,int *hist,B *records){
    std::mt19937_64 rng(seed);
    auto pick=[&](int n){return std::uniform_int_distribution<int>(0,n-1)(rng);};
    int saved=0;
    bool first_trigger=true;
    for(int trial=0;trial<256;trial++){
        Trial key{};
        Deck choices;
        std::iota(choices.begin(),choices.end(),0);
        // R = [0,A). S(R) uniformly sampled from the complement.
        for(int i=0;i<A;i++){
            int t=i+A;
            std::swap(choices[t],choices[t+pick(83-t)]);
            key.S[i]=choices[t];
            choices[t]=i;
        }
        B inverse[83];
        for(int i=A;i<83;i++){
            std::swap(choices[i],choices[i+pick(83-i)]);
            key.S[i]=choices[i];
            inverse[key.S[i]]=i;
        }
        Deck actions[30];
        for(int x=0;x<A;x++){
            actions[x]=key.S;
            if(act==50 && !pick(2)) continue;
            int a,b;
            do {
                a=pick(83); b=pick(83);
            } while(a==b || (a==inverse[x] && b<A) || (b==inverse[x] && a<A));
            key.i[x]=a;
            key.j[x]=b;
            std::swap(actions[x][a],actions[x][b]);
        }
        B rows[3][111];
        for(int p=0;p<3;p++){
            Deck d;
            std::iota(d.begin(),d.end(),0);
            for(int c=57;c<=110;c++){
                int x=text[677+(p>0?118:0)+(p>1?119:0)+c-1];
                rows[p][c]=d[x];
                Deck tmp;
                auto &u=actions[x];
                for(int r=0;r<83;r++) tmp[r]=d[u[r]];
                d=tmp;
            }
        }
        B *a=rows[0],*b=rows[1],*c=rows[2];
        bool first=conflict(a+57,c+58,14) || conflict(a+65,b+68,36+variant);
        bool second=conflict(a+68,c+69,32) || conflict(b+68,c+66,35);
        bool third=conflict(a+68,b+71,40);
        key.mask=first+2*second+4*third;
        hist[key.mask]++;
        bool four=cost4(a,b,c,variant,key.mask);
        bool v1=flank(a,c+1,57,67,70) || flank(a,b+3,65,67,100+variant);
        bool v2=flank(a,c+1,68,71,99) || flank(b+3,c+1,65,71,99);
        bool v3=flank(a,b+3,68,101+variant,107);
        int visible=v1+2*v2+4*v3;
        assert((key.mask&visible)==visible);
        // Mode 2 is the verification replay. Return all three-change
        // witnesses, omitting the full rescan on unrelated packets.
        bool match=four && (save_first!=2 || visible==7) && fullscan(text,actions);
        hist[10+visible]++;
        hist[18]+=four && visible==7;
        hist[19]+=match && visible==7;
        hist[8]+=four;
        hist[9]+=match;
        if(save_first==2 ? visible==7 : (save_first && (trial==0 || (first_trigger && four)))){
            if(four) first_trigger=false;
            key.mask+=8*four+16*match;
            for(B v:key.S) *records++=v;
            for(B v:key.i) *records++=v;
            for(B v:key.j) *records++=v;
            *records++=key.mask;
            saved++;
        }
    }
    return saved;
}
