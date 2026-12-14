#pragma once
#include "physical.hpp"
#include <utility>
#include <functional>

// Replay rejection trees using a different representation. A track
// contains the possible arrivals of one preceding reader, one bit per
// tick. Each edge stores the physical read slot at every possible tick.
// There are no intervals, queue, candidate paths or rank-run operations.
namespace replay745 {
using namespace physical;
struct Track{int reader; Cycle time;};
struct Grid{
    int base;
    vector<Track> a;
};
struct Edge{int source,goal; List lookup;};
struct Check{
    int K;
    U full;
    vector<Grid> grid;
    vector<Edge> edges;
    vector<U> counts;
    long long leaves=0,steps=0,audits=0;
    int cuts=0;
    double end;
    bool cap=false;
    Check(int k,int l,int h,double deadline):K(k),full((U(2)<<k)-1),counts(83*83,full),end(deadline){
        grid.push_back({l/82,{{0,Slice(l,h).bits}}});
    }
    template<class Rank>
    int add(int p,const Slice& initial,Rank rank){
        int v=grid.size();
        auto& from=grid.at(p);
        Grid to{initial.lo,{}};
        array<int,83> index;
        index.fill(-1);
        List lookup(82*from.a[0].time.size(),-1);
        for(int i=0;i<int(lookup.size());i++){
            bool reached=false;
            for(auto& row:from.a) if(row.time[i/82]>>(i%82)&1){reached=true;break;}
            if(!reached)continue;
            int b=rank(i+82*from.base);
            if(!b)continue;
            if(index[b]<0){
                index[b]=to.a.size();
                to.a.push_back({b,initial.bits});
            }
            lookup[i]=index[b];
        }
        assert(!to.a.empty());
        edges.push_back({p,v,std::move(lookup)});
        grid.push_back(std::move(to));
        return v;
    }
    void physicalTree(const physical::Tree& tr,int l,int h,const Deck& bank){
        Proof init(tr,l,h);
        List id(tr.a.size());
        for(int i=1;i<int(tr.a.size());i++){
            auto& node=tr.a[i];
            if(node.kids.empty())continue;
            auto& m=tr.m;
            bool firstCheck=true;
            id[i]=add(id[node.parent],init.arrival[i],[&](int t){
                auto d=moveCards(node.before,m.warm[t%P]);
                int r=where(d,node.card);
                assert(bank[r] && r==m.warm[t%P][node.y]);
                if(firstCheck){
                    audits+=tr.audit(i,t%P,r,bank);
                    firstCheck=false;
                }
                return r;
            });
        }
    }
    static U get(const Cycle& a,int j){return j>=0 && j<int(a.size())?a[j]:0;}
    bool sweep(const Edge& edge,bool& changed){
        steps++;
        auto& src=grid[edge.source];
        auto& dst=grid[edge.goal];
        auto supported=dst.a;
        for(auto& r:supported) fill(r.time.begin(),r.time.end(),0);
        int key=-1;
        U options=0;
        for(auto& a:src.a)for(int turn=0;turn<int(a.time.size());turn++){
            U ok=0;
            int j=turn+src.base-dst.base;
            for(U w=a.time[turn];w;w&=w-1){
                int off=first(w);
                int ix=edge.lookup[turn*82+off];
                if(ix<0)continue;
                auto& b=dst.a[ix];
                int pair=83*a.reader+b.reader;
                U d=counts[pair]&((get(b.time,j)>>off)|(get(b.time,j+1)<<(82-off)));
                if(!d)continue;
                ok|=U(1)<<off;
                options|=d;
                if(key==-1)key=pair;
                if(pair!=key)key=-2;
                auto& reach=supported[ix].time;
                if(j>=0 && j<int(reach.size()))reach[j]|=(d<<off)&fill82;
                if(j+1>=0 && j+1<int(reach.size()))reach[j+1]|=d>>(82-off);
            }
            if(ok!=a.time[turn]){changed=true;a.time[turn]=ok;}
        }
        if(!options)return false;
        for(int j=0;j<int(dst.a.size());j++){
            auto& now=dst.a[j].time;
            if(now!=supported[j].time){now.swap(supported[j].time);changed=true;}
        }
        if(key>=0 && counts[key]!=options){counts[key]=options;changed=true;}
        return true;
    }
    bool stable(){
        bool changed;
        do{
            changed=false;
            for(auto i=edges.rbegin();i!=edges.rend();i++) if(!sweep(*i,changed))return false;
            for(auto& i:edges) if(!sweep(i,changed))return false;
        }while(changed);
        return true;
    }
    // A cover is a prefix-coded full binary tree. Every internal mask
    // and its complement cover all function values, even when unused.
    // Rebuild each leaf from the initial grids and explicit cuts only.
    template<class Cuts> bool cover(const Cuts& tree){
        vector<U> permitted=counts;
        size_t pos=0;
        auto inspect=[&](auto&& self)->bool{
            if(pos>=tree.size())return false;
            auto [key,mask]=tree[pos++];
            if(key<0){
                if(seconds()>=end){cap=true;return false;}
                leaves++;
                auto prior=grid;
                counts=permitted;
                bool empty=!stable();
                grid.swap(prior);
                return empty;
            }
            cuts++;
            U old=permitted.at(key);
            if(!(mask&old) || !(~mask&old))return false;
            permitted[key]=old&mask;
            if(!self(self))return false;
            permitted[key]=old&~mask;
            if(!self(self))return false;
            permitted[key]=old;
            return true;
        };
        bool ok=inspect(inspect);
        return ok && pos==tree.size() && leaves==cuts+1;
    }
};
}
