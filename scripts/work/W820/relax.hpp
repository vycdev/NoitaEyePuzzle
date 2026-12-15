#pragma once
#include "graphs.hpp"
#include <random>
#include <unordered_map>
#include <stdexcept>
struct Limit {};
struct Budget {
    U work=0,cap;
    void tick(){if(++work>cap)throw Limit{};}
};
inline int last(Mask x){
    assert(x);
    return U(x>>64)?127-__builtin_clzll(U(x>>64)):63-__builtin_clzll(U(x));
}
// Color a supergraph of the imposed subproblem. Same-color ranks cannot
// both occur in a clique. A color count below m rules out the entire size.
inline int colors(const Graph &g,Mask avail,bool backwards){
    int result=0;
    while(avail){
        Mask layer=avail;
        ++result;
        while(layer){
            int x=backwards?last(layer):first(layer);
            avail^=bit(x);
            layer&=avail&~g.adj[x];
        }
    }
    return result;
}

struct Group {Mask rows;int m;};
using Book=vector<Group>;
struct Instance {
    int n,L,A,k,upper=1,forced;
    vector<Graph> graphs;
    Mask singles,active;
    List maxsize,by_size;
    Instance(const Case &a,bool backwards):n(a.n),L(a.L),A(n+1-L),graphs(L+1),maxsize(n,1){
        Claims c(a);
        Pairs p(a);
        for(int m=2;m<=L;m++){
            auto &g=graphs[m];
            g=backwards?p.make(m):c.make(m);
            if(backwards)Pairs::prune(g,m);else g.peel(m);
            if(colors(g,g.live,false)<m || colors(g,g.live,true)<m)g.live=0;
            if(g.live)upper=m;
            for(Mask f=g.live;f;f&=f-1)maxsize[first(f)]=m;
        }
        active=0;
        for(int i=0;i<n;i++)if(maxsize[i]>1){active|=bit(i);by_size.push_back(i);}
        singles=(bit(n)-1)^active;
        forced=countbits(singles); k=A-forced;
        sort(by_size.begin(),by_size.end(),[&](int i,int j){
            return maxsize[i]==maxsize[j] ? i<j : maxsize[i]<maxsize[j];
        });
    }
    Mask subset(int maxrows,int maxm)const{
        Mask mask=0;
        for(int x:by_size){
            if(countbits(mask)==maxrows || maxsize[x]>maxm)break;
            mask|=bit(x);
        }
        return mask;
    }
    void verify(const Book &book)const{
        Mask used=0;
        assert(int(book.size())==k);
        for(auto g:book){
            assert(g.m==countbits(g.rows) && g.m>0 && g.m<=L && !(used&g.rows));
            if(g.m>1)for(Mask f=g.rows;f;f&=f-1){
                int y=first(f);
                assert((graphs[g.m].live&bit(y)) && !((g.rows^bit(y))&~graphs[g.m].adj[y]));
            }
            used|=g.rows;
        }
        assert(used==active);
    }
};
struct MaskHash {
    size_t operator()(Mask v)const{return U(v)*0x9e3779b97f4a7c15ull+U(v>>64)*137;}
};

// Relaxation for rejection. Restrict a small subset, give every other
// position an unlimited supply of placeholders. Include the singleton case.
struct Maximum {
    const Instance &s;
    Budget &budget;
    vector<unordered_map<Mask,int,MaskHash>> cache;
    bool reverse;
    Maximum(const Instance& z,Budget& b,bool rev):s(z),budget(b),cache(max(1,z.k+1)),reverse(rev){}
    int pivot(Mask mask)const{
        int u=-1;
        for(Mask f=mask;f;){
            int x=reverse?last(f):first(f);
            if(u<0 || s.maxsize[x]<s.maxsize[u])u=x;
            f^=bit(x);
        }
        return u;
    }
    void enumerate(Mask base,Mask pool,Mask mask,int k,int m,int &best){
        budget.tick();
        if(countbits(base)==m || !pool){
            best=max(best,m+dp(mask^base,k-1));
            return;
        }
        while(pool){
            int x=first(pool);
            pool^=bit(x);
            enumerate(base|bit(x),pool&s.graphs[m].adj[x],mask,k,m,best);
        }
    }
    // Alternate route includes all subsets, even nonmaximal ones.
    void subsets(Mask chosen,Mask pool,Mask mask,int k,int m,int &best){
        budget.tick();
        if(!pool || countbits(chosen)>=m){
            int child=dp(mask&~chosen,k-1);
            if(child>=0)best=max(best,child+m);
            return;
        }
        int y=last(pool);
        Mask rest=pool^bit(y);
        subsets(chosen,rest,mask,k,m,best);
        subsets(chosen|bit(y),rest&s.graphs[m].adj[y],mask,k,m,best);
    }
    int dp(Mask mask,int k){
        if(!mask)return k*s.upper;
        if(!k || countbits(mask)>k*s.upper)return -10000;
        auto found=cache[k].find(mask);
        if(found!=cache[k].end())return found->second;
        budget.tick();
        int y=pivot(mask);
        int best=-10000;
        for(int m=1;m<=s.maxsize[y];m++){
            auto &g=s.graphs[m];
            if(m>1 && !(g.live&bit(y)))continue;
            Mask pool=mask&g.live&g.adj[y];
            if(reverse)subsets(bit(y),pool,mask,k,m,best);
            else enumerate(bit(y),pool,mask,k,m,best);
        }
        return cache[k][mask]=best<0?-10000:best;
    }
};
