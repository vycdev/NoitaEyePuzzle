#pragma once
#include "ordinal.hpp"
using namespace std;
using View=vector<Rows>;
using Set=__uint128_t;

inline Set one(int r){ return Set(1)<<r; }
inline int cnt(Set x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
inline int lowbit(Set x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}

// A rank may move to a different ordinal at every reset. This routine
// keeps only constraints that do not require recovering any ordering.
template<bool Replay>
inline int refine(const View& panels,const vector<int>& tape,int i,int dir,int p,int a,int R){
    int n=int(panels.size());
    Set eligible=0;
    Set edges[82]{};
    for(int m=2;m<=n-a+1;m++){
        int label[82][9];
        Set live=0;
        for(int r=0;r<n;r++){
            bool ok=true;
            for(int j=0;j<int(panels[r].size());j++){
                const auto &v=panels[r][j];
                int x=-1;
                if constexpr(Replay){
                    for(int t:v){
                        int s=tape[i+dir*t];
                        int y=U(2*(m-R)*U(s)+R*p)/(2*U(p));
                        if(x!=-1 && x!=y) {ok=false; break;}
                        x=y;
                    }
                }else if(!v.empty()){
                    int l=p,h=0;
                    for(int t:v){
                        int s=tape[i+dir*t];
                        l=min(l,s); h=max(h,s);
                    }
                    x=bin(l,m,p,R);
                    if(x!=bin(h,m,p,R)) ok=false;
                }
                if(!ok) break;
                label[r][j]=x;
            }
            if(ok) live|=one(r);
        }
        eligible|=live;
        if(cnt(live)<m) continue;
        Set near[82]{};
        if constexpr(Replay){
            for(Set f=live;f;f&=f-1){
                int r=lowbit(f);
                near[r]=live^one(r);
            }
            for(int j=0;j<int(panels[0].size());j++){
                Set equal[82]{};
                for(Set f=live;f;f&=f-1){
                    int r=lowbit(f),x=label[r][j];
                    if(x>=0) equal[x]|=one(r);
                }
                for(Set f=live;f;f&=f-1){
                    int r=lowbit(f),x=label[r][j];
                    if(x>=0) near[r]&=~equal[x];
                }
            }
        }else{
            for(Set f=live;f;f&=f-1) for(Set g=f&(f-1);g;g&=g-1){
                int r=lowbit(f),u=lowbit(g);
                bool ok=true;
                for(int j=0;j<int(panels[r].size());j++)
                    if(label[r][j]>=0 && label[r][j]==label[u][j]) {ok=false;break;}
                if(ok){ near[r]|=one(u); near[u]|=one(r); }
            }
        }
        for(;;){
            Set prune=0;
            for(Set f=live;f;f&=f-1){
                int r=lowbit(f);
                if(cnt(near[r]&live)<m-1) prune|=one(r);
            }
            if(!prune) break;
            live^=prune;
        }
        for(Set f=live;f;f&=f-1){
            int r=lowbit(f);
            edges[r]|=near[r]&live;
        }
    }
    if(n-cnt(eligible)>=a) return 1;
    Set group=(one(n)-1), any=0;
    for(int r=0;r<n;r++) any|=edges[r];
    if(n-cnt(any)>=a) return 2;
    while(cnt(group)>a){
        int degree=0,bad=-1;
        for(Set f=group;f;f&=f-1){
            int r=lowbit(f);
            int d=cnt(edges[r]&group);
            if(d>degree){degree=d;bad=r;}
        }
        if(!degree) return 3;
        group^=one(bad);
    }
    return 4;
}
