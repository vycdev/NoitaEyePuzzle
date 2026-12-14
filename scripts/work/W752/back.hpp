#pragma once
#include "sum.hpp"
#include "audit.hpp"
namespace back752 {
using namespace sum752;
using physical::U;
// Independent search from the physical grid. For scoring only, bound
// the range of a charge by the extrema of neighboring arrival masks.
// A fixed reader on both sides makes this a particular table entry.
struct Back : audit752::Audit{
    using Audit::Audit;
    struct Window{int lo,hi,reader,num;};
    struct Info{
        Window w;
        int split;
        vector<Window> by;
        physical::Cycle possible;
    };
    vector<Info> local;
    vector<Cut> proof;
    Wire original,path;
    int peak=0;
    void prepare(){
        setup();sparse=true;
        local.resize(grid.size());
        original.resize(grid.size());
        for(int i=0;i<int(index.size());i++)if(index[i]>=0)original[index[i]]=i;
    }
    void windows(){
        for(int i=0;i<int(grid.size());i++){
            auto& g=grid[i];auto& u=local[i];
            u.possible.assign(g.a.front().time.size(),0);
            u.by.clear();
            int left=INT_MAX,right=-1,who=-1;
            for(auto& row:g.a){
                int firstTick=INT_MAX,lastTick=-1;
                for(int j=0;j<int(row.time.size());j++)if(auto d=row.time[j]){
                    u.possible[j]|=d;
                    firstTick=min(firstTick,(g.base+j)*82+physical::first(d));
                    lastTick=max(lastTick,(g.base+j)*82+physical::last(d));
                }
                if(lastTick>=0){
                    u.by.push_back({firstTick,lastTick,row.reader,1});
                    left=min(left,firstTick);right=max(right,lastTick);
                    who=row.reader;
                }
            }
            int n=u.by.size();assert(n>0);
            u.w={left,right,who,n};
            int gap=0,prev=-1;
            u.split=(left+right)/2;
            for(int j=0;j<int(u.possible.size());j++){
                U x=u.possible[j];
                while(x){
                    int a=physical::first(x);
                    int b=physical::first(~(x>>a))+a-1;
                    int l=(g.base+j)*82+a;
                    if(prev>=0 && l-prev>gap && l-prev>4){gap=l-prev;u.split=prev;}
                    prev=l+b-a;
                    x&=~((U(2)<<b)-1);
                }
            }
        }
    }
    // Return the clipped time envelope. No values are removed by this
    // estimate. Graph implications at this point can only affect order.
    template<bool low>
    Window clip(int i,int t)const{
        auto& u=local[i];
        Window a=u.w;
        if(low?t>=a.hi:t<=a.lo)return a;
        t=clamp(t,a.lo,a.hi);
        int j=t/82-grid[i].base;
        U one=U(1)<<(t%82);
        if(low){
            U ok=u.possible[j]&((one<<1)-1);
            while(!ok)ok=u.possible[--j];
            a.hi=82*(grid[i].base+j)+physical::last(ok);
        }else{
            U ok=u.possible[j]&~(one-1);
            while(!ok)ok=u.possible[++j];
            a.lo=82*(grid[i].base+j)+physical::first(ok);
        }
        a.num=0;
        for(auto& r:u.by)if(r.hi>=a.lo && r.lo<=a.hi){a.num++;a.reader=r.reader;}
        return a;
    }
    double weight(Window a,Window b)const{
        int lo=max(0,b.lo-a.hi),hi=min(K,b.hi-a.lo);
        if(hi<lo)return 12.;
        int n=a.num*b.num;
        if(n==1){
            auto d=counts[83*a.reader+b.reader];
            int keep=bitcount(d&span(lo,hi));
            if(!keep)return 12.;
            return (K+1.-keep)/(keep+9.);
        }
        return double(K+1-hi+lo)/(n*n*25.);
    }
    template<bool low>
    double trace(int v,int back,Window until,int depth)const{
        auto now=local[v].w;
        if(depth<=0 || (until.hi==now.hi && until.lo==now.lo))return 0.;
        double score=0;
        for(int i:incidence[v]){
            const auto& edge=edges[i];
            bool down=edge.source==v;
            int k=down?edge.goal:edge.source;
            if(k==back)continue;
            int limit=low?until.hi+(down?K:0):until.lo-(down?0:K);
            auto u=clip<low>(k,limit);
            double delta=(down?weight(until,u):weight(u,until))-
                         weight(local[edge.source].w,local[edge.goal].w);
            score+=max(0.,delta)+trace<low>(k,v,u,depth-1);
        }
        return score;
    }
    pair<int,int> pick(){
        windows();
        double best=-1;
        int at=-1,threshold=0;
        for(int i=0;i<int(local.size());i++){
            auto& u=local[i];
            if(u.w.lo==u.w.hi)continue;
            auto test=[&](int mid){
                if(mid>=u.w.hi || mid<u.w.lo)return;
                double l=trace<true>(i,-1,clip<true>(i,mid),14);
                double r=trace<false>(i,-1,clip<false>(i,mid+1),14);
                double score=(l+.05)*(r+.05);
                if(score>best){best=score;at=i;threshold=mid;}
            };
            test(u.split);
            if(u.by.size()>1 && u.by.size()<=3)
                for(auto& r:u.by)if(r.hi!=u.split)test(r.hi);
        }
        return {at,threshold};
    }
    Result decide(int limit,int prev=-1,int depth=0){
        if(physical::seconds()>=end)return timeout;
        peak=max(peak,depth);
        if(!settle(prev,-1)){
            leaves++;proof.push_back({-1,0});return impossible;
        }
        auto [i,t]=pick();
        if(i<0){
            path.assign(index.size(),0);
            for(int j=0;j<int(grid.size());j++)path[original[j]]=local[j].w.lo;
            return exists;
        }
        if(cuts==limit)return capped;
        cuts++;
        proof.push_back({pairs+original[i],Wide(t)});
        auto parent=grid;
        auto d=counts;
        auto m=mat;
        for(bool low:{true,false}){
            auto& g=grid[i];
            for(auto& r:g.a)for(int j=0;j<int(r.time.size());j++){
                int n=clamp(t+1-82*(g.base+j),0,82);
                U part=(U(1)<<n)-1;
                r.time[j]&=low?part:~part;
            }
            auto z=decide(limit,i,depth+1);
            if(z!=impossible)return z;
            if(low){grid=parent;counts=d;mat=m;}
        }
        return impossible;
    }
};

// Check the cut list in the interval implementation. Recompute the
// two child states by complementary clips in unrolled time.
inline bool check(Add& a,const vector<Cut>& proof,bool& expired){
    size_t index=0;
    auto read=[&](auto&& self,size_t mark)->bool{
        if(cpu()>=a.deadline){expired=true;return false;}
        if(index==proof.size())return false;
        auto c=proof[index++];
        bool kept=a.close(mark);
        if(c.key<0)return !kept;
        if(!kept || c.key<pairs || c.key-pairs>=a.q.N)return false;
        size_t next=a.trail.size();
        for(bool low:{true,false}){
            a.branch(c,low);
            if(!self(self,next))return false;
            a.rollback(next);
        }
        return true;
    };
    return read(read,0) && index==proof.size();
}
}
