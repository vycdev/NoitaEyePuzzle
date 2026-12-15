#pragma once
#include "affine.h"

Nine encode(const Draw& a,const Bases& B,Cut cut,int f,int ori,bool fixed,Stream& stream){
    int b=cut.b();
    auto pos=inverse(B[b]);
    auto& k=a.k;
    auto up=[&](int x){return fixed?!ori:((cut.slot(x)<41)!=bool(ori));};
    Perm pi=identity();
    if(f==1){
        int u=a.text[0][1],v=a.text[0][2],x=k.read[u],y=k.after[up(pos[66])][u][k.read[v]];
        pi=stream.random(83);
        swap(pi[x],*find(pi.begin(),pi.end(),pos[66]));
        swap(pi[y],*find(pi.begin(),pi.end(),pos[5]));
    }
    Nine rows;
    for(int p=0;p<9;p++){
        auto &r=rows[p];
        r.resize(L[p]+1);
        r[0]=B[b][74+p];r[1]=66;r[2]=5;
        Perm deck=pi;
        for(int t=f;t<=L[p];t++){
            int u=a.text[p][t];
            int x=deck[k.read[u]];
            r[t]=B[b][x];
            Perm next;
            for(int i=0;i<83;i++)next[i]=deck[k.after[up(x)][u][i]];
            deck=next;
        }
        assert(r[1]==66 && r[2]==5 && r[3]!=5);
    }
    // Change coordinates to put the chosen split at a literal midpoint.
    Bases actual=B;
    actual[b]=cut.transform(B[b]);
    for(auto& x:pi)x=cut.slot(x);
    Rule{b,(fixed?4:2)+ori,f}.replay(a,actual,pi,rows);
    return rows;
}
