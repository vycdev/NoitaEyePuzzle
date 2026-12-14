#pragma once
#include "common.h"
#include <map>
#include <tuple>

constexpr int P=2147483647;
struct Rule {
    int stop;
    char base,shuffle,order;
    string frame,op,timing;
    int sentinelDraw;
    int first() const { return frame=="c1"?1:frame=="c3"?3:2; }
    string name() const {
        return to_string(stop)+"-"+base+"-"+shuffle+"-"+order+"-"+frame+"-"+op;
    }
};
using Record=pair<int,int>; // (rank, pre-selection state after step)
using Line=vector<Record>;
using Log=vector<Line>;

int bin(int state,int n,char method) {
    return int(method=='R'?(1LL*state*(n-1)+P/2)/P:1LL*state*n/P);
}
int alternative(int s,int n,char method) {
    return int((2LL*s*(n-(method=='R'))+(method=='R'?P:0))/(2LL*P));
}
int schrage(int &s) {
    s=(s%127773)*16807-(s/127773)*2836;
    if(s<0) s+=P;
    return s;
}
using Pools=vector<vector<int>>;
Line physical(const Rule &k,vector<int> &panel,int lane,
              const vector<int> &plain={}, const Pools &pools={},char picker='R') {
    int state=234899046;
    Order deck=identity();
    for(int i=82;i>82-k.stop;i--) {
        int j=alternative(schrage(state),i+1,'R');
        swap(deck[i],deck[j]);
    }
    assert(deck[74+lane]==panel[0]);
    int separate=state;
    vector<int> cards[83];
    auto permute=[&](vector<int> &row) {
        for(int i=int(row.size())-1;i>0;i--) {
            int j=alternative(schrage(state),i+1,k.shuffle);
            swap(row[i],row[j]);
        }
    };
    auto allocate=[&](int g) {
        auto src=k.base=='D'?deck:identity();
        for(int x:src) if(x!=g) cards[g].push_back(x);
        permute(cards[g]);
    };
    if(k.order!='L') for(int i=0;i<83;i++) allocate(k.order=='N'?i:deck[i]);
    if(k.sentinelDraw) schrage(k.timing=="copy"?separate:state);
    if(k.frame=="sent" && k.op=="mix") {
        vector<int> tmp(deck.begin(),deck.end());
        permute(tmp);
    }
    Line output;
    int n=plain.empty()?int(panel.size())-k.first():int(plain.size());
    for(int j=0;j<n;j++) {
        int g=panel[j+k.first()-1],draw=0;
        if(k.timing=="before") draw=schrage(state);
        if(cards[g].empty()) allocate(g);
        if(k.timing=="copy") draw=schrage(separate);
        if(k.timing=="after") draw=schrage(state);
        auto &row=cards[g];
        if(!plain.empty()) {
            auto &pool=pools[plain[j]];
            panel.push_back(row[pool[alternative(draw,int(pool.size()),picker)]]);
        }
        int x=panel[j+k.first()];
        int rank=int(find(row.begin(),row.end(),x)-row.begin());
        assert(rank<82 && draw>0);
        output.emplace_back(rank,draw);
        if(k.op=="mix") permute(row);
        if(k.op=="move") rotate(row.begin()+rank,row.begin()+rank+1,row.end());
        if(k.op=="swap") swap(row[rank],row.back());
    }
    return output;
}

// Compute all required draws by absolute address, including allocations
// at earlier exits. Transport positions only as the relevant row changes.
Line inverse(const Rule &k,const vector<int> &p) {
    static vector<int> states(1,234899046);
    while(states.size()<32000) states.push_back(int(16807LL*states.back()%P));
    Order deck=identity(),idx=identity();
    for(int t=1;t<=k.stop;t++) swap(deck[83-t],deck[bin(states[t],84-t,'R')]);
    for(int j=0;j<83;j++) idx[deck[j]]=j;
    auto perm=[&](int before) {
        Order to=identity();
        for(int i=1;i<82;i++) swap(to[i],to[bin(states.at(before+82-i),i+1,k.shuffle)]);
        return to;
    };
    Order pos[83];
    int init[83]={},newRows=0;
    int extra=(k.op=="mix" && k.frame=="sent")?82:0;
    Line log;
    for(int c=k.first();c<int(p.size());c++) {
        int g=p[c-1],x=p[c],t=c-k.first(),event=t+k.sentinelDraw;
        int offset=k.stop+t*81*(k.op=="mix")+extra+81*(k.order=='L'?newRows:83);
        bool first=init[g]==0;
        bool allocateNow=first && k.order=='L';
        int address=k.timing=="copy"?k.stop+event+1:
            offset+event+1+81*(allocateNow && k.timing=="after");
        if(first) {
            int start=k.order=='L'?offset+(k.timing!="copy"?event:0)+(k.timing=="before"):
                k.stop+81*(k.order=='N'?g:idx[g]);
            Order dest=perm(start);
            Order order=k.base=='N'?identity():idx;
            for(int y=0;y<83;y++) pos[g][y]=y==g?82:dest[order[y]-(order[g]<order[y])];
            init[g]=1;
            newRows++;
        }
        int r=pos[g][x];
        assert(r<82);
        log.emplace_back(r,states.at(address));
        if(k.op=="mix") {
            auto dest=perm(offset+81*allocateNow+(k.timing!="copy"?event+1:0));
            for(int &q:pos[g]) q=dest[q];
        }
        if(k.op=="move") for(int &q:pos[g]) q=q==r?81:q-(q>r && q<82);
        if(k.op=="swap") for(int &q:pos[g]) q=q==r?81:q==81?r:q;
    }
    return log;
}

