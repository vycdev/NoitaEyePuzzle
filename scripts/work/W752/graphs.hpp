#pragma once
#include "sum.hpp"
#include "audit.hpp"
using namespace sum752;
using Graph=vector<Wide>;
bool rejects(const Graph& d){
    audit752::Audit a(82,0,0,20);
    a.counts=d;
    bool changed=false;
    return !a.pathsOK(changed);
}
struct CycleStats{
    int vertices=0,edges=0,walks=0,cycles=0,nonfull=0,bad=0;
    int shortest=0,longest=0;
    bool cap=false;
};
CycleStats scan(const Graph& d,bool prune,bool scalar,int maxWalks=10000000,double deadline=19.5){
    vector<Wire> adj(N);
    CycleStats s;
    for(int k=0;k<pairs;k++)if(d[k]!=physical::fill83){
        adj[k/B].push_back(B+k%B);
        adj[B+k%B].push_back(k/B);
        s.edges++;
    }
    for(auto& row:adj)s.vertices+=!row.empty();
    bool in[N]={};
    auto step=[&](Wide m,int i,int j){
        bool f=i<B;
        Wide out=0,w=f?d[i*B+j-B]:d[j*B+i-B];
        if(scalar){
            for(int x=0;x<B;x++)if(m>>x&1)
                for(int y=0;y<B;y++)if(w>>y&1)
                    out|=Wide(1)<<((x+(f?y:B-y))%B);
        }else for(;w;w&=w-1){
            int k=f?lowbit(w):83-lowbit(w);
            out|=((m<<k)|(m>>(83-k)))&physical::fill83;
            if(out==physical::fill83)break;
        }
        return out;
    };
    for(int a=0;a<B;a++)for(int b:adj[a]){
        in[a]=true;
        auto visit=[&](auto&& self,int v,int depth,Wide m)->void{
            if(s.cap)return;
            if(++s.walks>maxWalks || (!(s.walks%1024) && cpu()>deadline)){
                s.cap=true;return;
            }
            if(prune && m==physical::fill83)return;
            in[v]=true;
            for(int x:adj[v]){
                if(x==a && v>b){
                    Wide g=step(m,v,x);
                    s.cycles++;
                    s.nonfull+=g!=physical::fill83;
                    if(!(g&1)){
                        s.bad++;
                        if(!s.shortest || depth+1<s.shortest)s.shortest=depth+1;
                        s.longest=max(s.longest,depth+1);
                    }
                }else if(x>a && !in[x])self(self,x,depth+1,step(m,v,x));
            }
            in[v]=false;
        };
        visit(visit,b,1,step(1,a,b));
        in[a]=false;
    }
    return s;
}
