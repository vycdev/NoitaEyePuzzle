#pragma once
#include "join.hpp"
#include <chrono>
#include <functional>
#include <numeric>

// A gap coordinate counts retained characters strictly to its left.
// d,e are the sorted coordinates of the two removed source characters.
// Terminal removals are padding. Canonicalize padding to coordinate k.
using Bits = uint32_t;
struct Part {
    int lo,hi;
    Bits holes;
};
int lowbit(Bits v){return __builtin_ctz(v);}
int highbit(Bits v){return 31-__builtin_clz(v);}
int sizeOf(Bits v){return __builtin_popcount(v);}
struct Entry {
    uint64_t bits[2];
    int i;
    U d,e;
    int symbol(int t)const { return (bits[t/12]>>(55-5*(t%12)))&31; }
    int source(int j)const {return i+j+(j>=d)+(j>=e);}
    int cost(Bits holes,int k,bool audit)const{
        int h=sizeOf(holes);
        if(e>k) return 3;
        if(!h) return int(d<k)+int(e<k);
        if(audit){
            int left[25]={},right[25]={};
            if(d<k) ++left[d];
            if(e<k) ++left[e];
            for(int offset=0;holes;++offset) {
                ++right[lowbit(holes)-offset];
                holes&=holes-1;
            }
            int v=0;
            for(int j=0;j<=k;++j) v+=max(left[j],right[j]);
            return v;
        }
        if(d==k) return h;
        int a=lowbit(holes),b=h==2?highbit(holes)-1:-1;
        if(e==k) return h+int(d!=a && d!=b);
        if(h==1) return 2+int(d!=a && e!=a);
        return (a==d && b==e)?2:3;
    }
};
struct Lookup {
    const Text &source;
    int n;
    bool audit;
    vector<Entry> rows;
    Lookup(const Text &book,int n,int sep,int avail,bool audit):source(book),n(n),audit(audit){
        vector<int> starts;
        for(int i=0;i+avail<=int(book.size());++i) if(!i || book[i-1]==sep) starts.push_back(i);
        rows.reserve(starts.size()*(n+1)*(n+2)/2);
        for(int i:starts) for(int d=0;d<=n;++d) for(int e=d;e<=n;++e){
            Entry row{{0,0},i,U(d),U(e)};
            U seen[30]={};
            if(!audit) {
                for(int j=0;j<n;++j){
                    int c=book[row.source(j)];
                    row.bits[j/12]|=uint64_t(seen[c])<<(55-5*(j%12));
                    seen[c]=j+1;
                }
            }else{
                int t=0;
                for(int j=0;j<n+2;++j) if(j!=d && j!=e+1){
                    int c=book[i+j];
                    if(!seen[c]) seen[c]=t+1;
                    row.bits[t/12]|=uint64_t(seen[c])<<(55-5*(t%12));
                    ++t;
                }
            }
            rows.push_back(row);
        }
        sort(rows.begin(),rows.end(),[](auto &x,auto &y){
            return x.bits[0]!=y.bits[0]?x.bits[0]<y.bits[0]:x.bits[1]<y.bits[1];
        });
    }
    bool advance(Part &p,int t,int sym)const{
        int l=p.lo,r=p.hi;
        if(sym<rows[l].symbol(t) || sym>rows[r-1].symbol(t)) return false;
        while(l<r){
            int m=(l+r)/2;
            if(rows[m].symbol(t)<sym) l=m+1;
            else r=m;
        }
        if(l==p.hi || rows[l].symbol(t)!=sym) return false;
        p.lo=l;
        r=p.hi;
        while(l<r){
            int m=(l+r)/2;
            if(rows[m].symbol(t)<=sym) l=m+1;
            else r=m;
        }
        p.hi=l;
        return true;
    }
};

struct Wild {
    U v[2]={};
};
struct Candidate {
    Hit hit{};
    Wild wild;
};
struct Counts {
    I ways[4]={}; // costs 0,1,2 then terminal one-edit alias
    void print(){for(auto w:ways) cout<<' '<<w;}
};
using Test=function<void(const Candidate&,int)>;
struct Search {
    const Lookup &dict;
    const Setting &s;
    const Text &wire;
    Budget &budget;
    Counts &counts;
    const Test &handle;
    Deck dest[2];
    Bits used[83]={};
    U act[83]={},rank[24]={};
    void finish(Part p){
        int n=dict.n,k=n-sizeOf(p.holes);
        // Tied pattern intervals have different suffix order in the two indices.
        // Visit compatible alignments in the same source order for early joins.
        vector<int> sorted;
        if(p.hi-p.lo>1) {
            for(int i=p.lo;i<p.hi;++i)
                if(dict.rows[i].cost(p.holes,k,dict.audit)<=2) sorted.push_back(i);
            sort(sorted.begin(),sorted.end(),[&](int i,int j){
                auto &a=dict.rows[i]; auto &b=dict.rows[j];
                return tie(a.i,a.d,a.e)<tie(b.i,b.d,b.e);
            });
        }
        int count=p.hi-p.lo==1?1:int(sorted.size());
        for(int j=0;j<count;++j){
            int i=sorted.empty()?p.lo:sorted[j];
            auto &row=dict.rows[i];
            int cost=row.cost(p.holes,k,dict.audit);
            if(cost>2) continue;
            Candidate a;
            a.hit.off=row.i;
            for(int t=0,j=0,h=0;t<n;++t) {
                int r=rank[t],v=2*r+act[r];
                if(p.holes>>t&1) a.wild.v[h++]=v;
                else {
                    int c=dict.source[row.source(j++)];
                    a.hit.key[c]=v;
                }
            }
            ++counts.ways[cost];
            // Replacing the very last name and appending a wildcard to the
            // preceding substring have the same retained positions.
            if(cost==1 && p.holes==(1u<<(dict.n-1))) ++counts.ways[3];
            handle(a,cost);
        }
    }
    void visit(Deck d,int t,const Part *parts,int count){
        if(t==dict.n) {
            for(int i=0;i<count;++i) finish(parts[i]);
            return;
        }
        int r=dict.audit?int(d[wire[t]]):int(find(d.begin(),d.end(),wire[t])-d.begin());
        if(!r) return;
        Part next[301];
        int z=0;
        for(int i=0;i<count;++i) {
            Part p=parts[i];
            int h=sizeOf(p.holes);
            if(h<2) next[z++]={p.lo,p.hi,p.holes|(1u<<t)};
            Bits occur=used[r]&~p.holes;
            int k=t-h,code=0;
            if(occur){
                int j=dict.audit?lowbit(occur):highbit(occur);
                code=j+1-sizeOf(p.holes&((1u<<j)-1));
            }else if(dict.audit) code=k+1;
            if(dict.advance(p,k,code)) next[z++]=p;
        }
        if(!z) return;
        assert(z<=301);
        rank[t]=r;
        int before=used[r];
        used[r]|=1u<<t;
        for(int bit=0;bit<2;++bit) if(!before || bit==act[r]){
            budget.visit(); act[r]=bit;
            Deck e;
            if(dict.audit){
                auto &q=dest[bit];
                for(int j=0;j<83;++j) e[j]=q[d[j]];
                e[t?wire[t-1]:s.d[0]]=q[r];
                e[wire[t]]=0;
            }else e=s.move(d,r,bit);
            visit(e,t+1,next,z);
        }
        used[r]=before;
    }
    Search(const Lookup &dict,const Setting &s,const Text &wire,Budget &b,Counts &counts,const Test &op):
        dict(dict),s(s),wire(wire),budget(b),counts(counts),handle(op){
        Deck d=s.d;
        if(dict.audit) for(int i=0;i<83;++i){
            d[s.d[i]]=i;
            for(int a:{0,1}) dest[a][s.q[a][i]]=i;
        }
        Part p{0,int(dict.rows.size()),0};
        visit(d,0,&p,1);
    }
};

