#pragma once
#include <unordered_map>
#include "join.hpp"
#include "relation.hpp"
#include <cstring>

// n+1 source/deletion, n source/replacement and n-1 source/insertion.
// Operation IDs are 0..n (skip) then n+1..2n (replace), 2n+1..3n (insert).
// A 'hole' can match any name but all constraints at its reader survive.
struct Row {
    U signature[24];
    int i,op;
};
struct Index {
    const Text &book;
    int n;
    bool audit;
    vector<Row> rows;
    int slot(const Row &z,int t)const {
        if(z.op<=n) return book[z.i+t+(t>=z.op)];
        int hole=(z.op-1)%n;
        if(t==hole) return 30;
        return book[z.i+t-(z.op>2*n && t>hole)];
    }
    void add(int i,int op,Text &txt) {
        Row r{};
        r.i=i; r.op=op;
        U pos[30]={};
        for(int j=0;j<n;++j) {
            int c=audit?txt[j]:slot(r,j);
            if(c==30) r.signature[j]=31;
            else if(audit){
                if(!pos[c]) pos[c]=j+1;
                r.signature[j]=pos[c];
            }else{
                r.signature[j]=pos[c];
                pos[c]=j+1;
            }
        }
        rows.push_back(r);
    }
    Index(const Text &book,int n,int sep,int avail,bool audit):book(book),n(n),audit(audit){
        rows.reserve((1+count(book.begin(),book.end(),sep))*(3*n+1));
        for(int i=0;i+avail<=int(book.size());++i) if(!i || book[i-1]==sep){
            for(int op=0;op<=3*n;++op){
                Text txt;
                if(audit) {
                    int size=op<=n?n+1:op<=2*n?n:n-1;
                    txt.assign(book.begin()+i,book.begin()+i+size);
                    if(op<=n) txt.erase(txt.begin()+op);
                    else if(op<=2*n) txt[op-n-1]=30;
                    else txt.insert(txt.begin()+op-2*n-1,30);
                }
                add(i,op,txt);
            }
        }
        sort(rows.begin(),rows.end(),[](const Row &a,const Row &b){
            return memcmp(a.signature,b.signature,24)<0;
        });
    }
};
struct Range {
    int lo,hi,hole;
};
// When a wildcard reader is unnamed locally it still binds its action.
// The union of occupied slots must fit in the alphabet.
struct Ext {
    uint64_t lo,hi,ones,high;
};
Ext mask(const Key &key,int extra) {
    Ext e{};
    auto put=[&](int v) {
        if(!v) return;
        int r=v/2;
        uint64_t b=uint64_t(1)<<(r%64);
        (r<64?e.lo:e.hi)|=b;
        if(v%2) (r<64?e.ones:e.high)|=b;
    };
    for(int v:key) put(v);
    put(extra);
    return e;
}
bool ok(Ext a,Ext b,int n){
    if(((a.ones^b.ones)&a.lo&b.lo) || ((a.high^b.high)&a.hi&b.hi)) return false;
    return __builtin_popcountll(a.lo|b.lo)+__builtin_popcountll(a.hi|b.hi)<=n;
}
struct Record {
    List rows;
    vector<int> extra;
    I ways[4]={};
    set<pair<int,int>> align;
    void put(const Index &src,const Row &z,const U *ranks,const U *acts){
        int n=src.n, wild=0;
        Hit h{}; h.off=rows.size();
        for(int t=0;t<n;++t) {
            int c=src.slot(z,t);
            int r=ranks[t],v=2*r+acts[r];
            if(c==30) wild=v;
            else h.key[c]=v;
        }
        rows.push_back(h);
        extra.push_back(wild);
        align.emplace(z.i,z.op);
        ++ways[z.op==n?0:z.op<n?1:z.op<=2*n?2:3];
    }
    void show(){
        cout<<' '<<align.size()<<' '<<rows.size();
        for(auto v:ways) cout<<' '<<v;
    }
};
struct Engine {
    const Index &src;
    const Setting &s;
    const Text &wire;
    Budget &budget;
    Record &out;
    Deck dest[2];
    U act[83]={},rank[24]={};
    U first[83]={},second[83]={},last[83]={},prior[83]={};

    bool step(Range r,int t,int sym,Range &child){
        auto &a=src.rows;
        if(sym<a[r.lo].signature[t] || sym>a[r.hi-1].signature[t]) return false;
        int lo=r.lo,hi=r.hi;
        while(lo<hi){
            int k=(lo+hi)/2;
            if(a[k].signature[t]<sym) lo=k+1;
            else hi=k;
        }
        if(lo==r.hi || a[lo].signature[t]!=sym) return false;
        child.lo=lo; hi=r.hi;
        while(lo<hi) {
            int k=(lo+hi)/2;
            if(a[k].signature[t]<=sym) lo=k+1;
            else hi=k;
        }
        child.hi=lo; child.hole=sym==31?t+1:r.hole;
        return true;
    }
    void visit(Deck d,int t,const Range *live,int count) {
        if(t==src.n) {
            for(int j=0;j<count;++j) for(int k=live[j].lo;k<live[j].hi;++k)
                out.put(src,src.rows[k],rank,act);
            return;
        }
        int r=src.audit?int(d[wire[t]]):int(find(d.begin(),d.end(),wire[t])-d.begin());
        if(!r) return;
        Range next[25];
        int used=0;
        for(int j=0;j<count;++j) {
            auto a=live[j];
            if(!a.hole && step(a,t,31,next[used])) ++used;
            int k;
            if(src.audit) {
                k=first[r];
                if(k==a.hole) k=second[r];
                if(!k) k=t+1;
            }else k=last[r]==a.hole?prior[r]:last[r];
            if(step(a,t,k,next[used])) ++used;
        }
        if(!used) return;
        int u=first[r],v=second[r],w=last[r],z=prior[r];
        if(!u) first[r]=t+1;
        else if(!v) second[r]=t+1;
        prior[r]=w; last[r]=t+1;
        rank[t]=r;
        for(int bit=0;bit<2;++bit) if(!u || bit==act[r]){
            budget.visit(); act[r]=bit;
            Deck e;
            if(src.audit) {
                for(int j=0;j<83;++j) e[j]=dest[bit][d[j]];
                e[t?wire[t-1]:s.d[0]]=dest[bit][r];
                e[wire[t]]=0;
            }else e=s.move(d,r,bit);
            visit(e,t+1,next,used);
        }
        first[r]=u; second[r]=v; last[r]=w; prior[r]=z;
    }
    Engine(const Index &src,const Setting &s,const Text &wire,Budget &budget,Record &out)
        :src(src),s(s),wire(wire),budget(budget),out(out){
        Deck d=s.d;
        if(src.audit) for(int j=0;j<83;++j) {
            d[s.d[j]]=j;
            for(int h:{0,1}) dest[h][s.q[h][j]]=j;
        }
        Range root{0,int(src.rows.size()),0};
        visit(d,0,&root,1);
    }
};
