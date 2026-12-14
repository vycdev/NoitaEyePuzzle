// Necessary support tests in Z/41 (traversal A).
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <array>
#include <vector>
#include <ctime>
#include <iomanip>
#include <string>
using namespace std;
using bits=uint64_t;
constexpr int M=41;
constexpr bits ALL=(bits(1)<<M)-1;
inline int pc(bits x){return __builtin_popcountll(x);}
inline bits rot(bits x,int k){return ((x<<k)|(x>>(M-k)))&ALL;}
inline int take(bits& x){int i=__builtin_ctzll(x);x&=x-1;return i;}
using Constraint=pair<bits,bits>;
using Rows=vector<vector<int>>;

vector<Constraint> projected(const Rows& Y,int a,int b){
    int h=Y[4].size();
    vector<Constraint> c(h);
    for(auto& row:Y){
        int u=0,v=0;
        for(int t=0;t<int(row.size());t++){
            u=(row[t]-Y[4][t]+82+(82-a)*v+(82-b)*u)%82;
            // low and high halves track distinct original residues, not multiplicities
            auto& [low,high]=c[t];
            if(u<M) low|=bits(1)<<u;
            else high|=bits(1)<<(u-M);
            swap(u,v);
        }
    }
    for(auto& [x,y]:c){
        auto common=x&y;
        x|=y;y=common;
    }
    return c;
}

struct Rule{
    bits b[M],d[M];
    int n,m;
    int pos[5];
    void init(Constraint c){
        for(int i=0;i<M;i++){b[i]=rot(c.first,i);d[i]=rot(c.second,i);}
        n=pc(c.first); m=pc(c.second);
        assert(m<=4);
        for(int i=0;i<m;i++) pos[i]=take(c.second);
    }
};
struct Search{
    Rule rules[160];
    int n,base,limit,floorq;
    long long budget,visited;
    // Eliminate subconstraints that impose no new demands. Singletons always fit.
    template<bool joint>
    void prepare(vector<Constraint> rows,int A,int cap){
        base=A;limit=cap;visited=0;
        floorq=0;
        bits gaps=0;
        vector<pair<int,Constraint>> sorted;
        for(auto& [p,q]:rows){
            if(!joint) q=0;
            if(pc(p)+pc(q)<=1)continue;
            if(joint){
                bits g=q;
                while(g) gaps|=rot(q,M-take(g));
            }
            sorted.push_back({100*pc(q)+pc(p),{p,q}});
        }
        while(floorq*(floorq-1)<pc(gaps&~bits(1))) floorq++;
        stable_sort(sorted.begin(),sorted.end(),[](auto& a,auto& b){return a.first>b.first;});
        n=0;
        for(auto& [score,c]:sorted){
            rules[n++].init(c);
        }
    }

    // 0 contradicted, 1 passes this relaxation, 2 unknown.
    template<bool joint>
    int go(int idx,bits B,bits D){
        if(idx==n) return 1;
        if(++visited>budget) return 2;
        const Rule& p=rules[idx];
        int q=pc(D);
        if(joint && p.m && q+p.m>limit){
            bits choices=0;
            if(q==limit){
                choices=rot(D,M-p.pos[0]);
                for(int j=1;j<p.m;j++) choices&=rot(D,M-p.pos[j]);
            }else{
                for(int j=0;j<p.m;j++) choices|=rot(D,M-p.pos[j]);
            }
            while(choices){
                int k=take(choices);
                bits y=D|p.d[k],x=B|p.b[k];
                if(pc(y)>limit || pc(x)+max(pc(y),floorq)>base) continue;
                int out=go<joint>(idx+1,x,y);
                if(out || (x==B&&y==D)) return out;
            }
        }else{
            for(int k=0;k<M;k++){
                bits x=B|p.b[k],y=joint?(D|p.d[k]):0;
                if(pc(x)+(joint?max(pc(y),floorq):0)>base) continue;
                int out=go<joint>(idx+1,x,y);
                if(out || (x==B&&y==D)) return out;
            }
        }
        return 0;
    }
    template<bool joint>
    int run(vector<Constraint> rows,int A,int cap,long long maxnodes){
        prepare<joint>(rows,A,cap);
        budget=maxnodes;
        if(!n) return 1;
        auto& start=rules[0];
        if(start.m>cap || floorq>cap || start.n+max(start.m,floorq)>A) return 0;
        // The entire candidate chart is free to translate.
        return go<joint>(1,start.b[0],start.d[0]);
    }
};
#include "proj_driver.hpp"
