#pragma once
#include "../W732/ordinal.hpp"
#include <tuple>
#include <ctime>
#include <string>
using namespace std;
using Mask=__uint128_t;
inline Mask bit(int i){return Mask(1)<<i;}
inline int countbits(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
inline int first(Mask x){assert(x);return U(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
#ifdef WIDE_CONTEXTS
constexpr int maxClasses=144;
#else
constexpr int maxClasses=83;
#endif
struct Visit {int y,x,s;};
struct Case {
    int n,p,R,q,L;
    vector<Visit> rows;
};
inline bool read(Case& a){
    int k;
    if(!(cin>>a.n>>a.p>>a.R>>a.q>>a.L>>k)) return false;
    assert(a.n<=82 && a.L<=a.n && a.q<=maxClasses);
    a.rows.resize(k);
    for(auto& v:a.rows){
        cin>>v.y>>v.x>>v.s;
        assert(cin && v.y>=0 && v.y<a.n && v.s>0 && v.s<a.p && v.x>=0);
    }
    return true;
}
struct Graph {
    Mask live=0;
    array<Mask,82> adj{};
    bool operator==(const Graph& b)const{return live==b.live && adj==b.adj;}
    void peel(int m){
        for(;;){
            Mask gone=0;
            for(Mask f=live;f;f&=f-1){
                int r=first(f);
                if(countbits(adj[r]&live)<m-1) gone|=bit(r);
            }
            if(!gone) break;
            live^=gone;
        }
    }
};

// A. Monotonicity suffices for a rank in one class. Group by claimed bin.
struct Claims {
    int n,p,R;
    struct Span {int h,l,r;};
    array<vector<Span>,82> groups;
    explicit Claims(const Case& a):n(a.n),p(a.p),R(a.R){
        int index[82][maxClasses]{};
        for(auto v:a.rows){
            int h=v.x%a.q;
            int& i=index[v.y][h];
            auto& g=groups[v.y];
            if(!i){g.push_back({h,v.s,v.s}); i=int(g.size());}
            else {
                g[i-1].l=min(g[i-1].l,v.s);
                g[i-1].r=max(g[i-1].r,v.s);
            }
        }
    }
    Graph make(int m)const{
        Graph g;
        Mask taken[maxClasses][82]; // only initialize a bin when first used
        int labels[82][maxClasses];
        for(int y=0;y<n;y++){
            bool ok=true;
            for(auto v:groups[y]){
                int j=bin(v.l,m,p,R);
                if(v.l!=v.r && j!=bin(v.r,m,p,R)){ok=false;break;}
                labels[y][v.h]=j;
            }
            if(!ok) continue;
            g.live|=bit(y);
            for(auto v:groups[y]) taken[v.h][labels[y][v.h]]=0;
        }
        for(Mask f=g.live;f;f&=f-1){
            int y=first(f);
            for(auto v:groups[y]) taken[v.h][labels[y][v.h]]|=bit(y);
        }
        for(Mask f=g.live;f;f&=f-1){
            int y=first(f);
            Mask bad=bit(y);
            for(auto v:groups[y]) bad|=taken[v.h][labels[y][v.h]];
            g.adj[y]=g.live&~bad;
        }
        return g;
    }
};

// B. Compare individual pairs in the same class. No extremes or bins of ranks.
struct Pairs {
    int n,p,R;
    vector<pair<int,int>> tests;
    vector<Visit> visits;
    explicit Pairs(const Case& a):n(a.n),p(a.p),R(a.R),visits(a.rows){
        vector<int> at[maxClasses];
        for(int i=0;i<int(visits.size());i++){
            auto& ids=at[visits[i].x%a.q];
            for(int j:ids) tests.emplace_back(j,i);
            ids.push_back(i);
        }
    }
    Graph make(int m)const{
        Graph g;
        vector<int> o;
        o.reserve(visits.size());
        for(auto v:visits) o.push_back((2*U(v.s)*(m-R)+U(R)*p)/(2*U(p)));
        g.live=bit(n)-1;
        for(int r=0;r<n;r++)g.adj[r]=g.live^bit(r);
        for(auto [i,j]:tests){
            int u=visits[i].y,v=visits[j].y;
            if(u==v){
                if(o[i]!=o[j])g.live&=~bit(u);
            }else if(o[i]==o[j]){
                g.adj[u]&=~bit(v);
                g.adj[v]&=~bit(u);
            }
        }
        for(int r=0;r<n;r++)g.adj[r]=(g.live&bit(r))?g.adj[r]&g.live:0;
        return g;
    }
    static void prune(Graph& g,int m){
        int remaining[82]{};
        List todo;
        for(Mask f=g.live;f;f&=f-1){
            int x=first(f);
            remaining[x]=countbits(g.adj[x]);
            if(remaining[x]<m-1)todo.push_back(x);
        }
        while(!todo.empty()){
            int u=todo.back();todo.pop_back();
            g.live&=~bit(u);
            for(Mask f=g.adj[u]&g.live;f;f&=f-1){
                int x=first(f);
                if(--remaining[x]==m-2)todo.push_back(x);
            }
        }
    }
};
