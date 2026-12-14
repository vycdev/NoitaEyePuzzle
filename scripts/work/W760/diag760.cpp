// W760 post-hoc diagnostics (labelled post hoc; no verdict change).
// diag: root propagation only per interval for diagnostic copy tiers 3..8,
//       root rejections replayed by the physical checker.
// forced: at the Tier-1 witness interval, count what the root fixed point
//       forces with and without the copies (counts only, no values).
#include "forward760.hpp"
#include "physical760.hpp"
#include "copies.hpp"
using namespace joint760;
int nodeAt(const Problem& q,const Packet& pkt,int j,int depth){
    int v=0;
    for(int d=0;d<=depth;d++){
        int next=-1;
        for(int c:q.tree.nodes[v].children) if(q.x[c]==pkt[j][d]){assert(next<0);next=c;}
        assert(next>0);v=next;
    }
    return v;
}
int main(int argc,char** argv){
    string mode=argv[1];
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forwardDeck(1),backwardDeck(-1);
    vector<array<int,3>> order;
    {ifstream f("generated/work_W745/order");int id,l,h;while(f>>id>>l>>h) order.push_back({id,l,h});}
    assert(order.size()==1062);
    int lastBlock=-1;
    unique_ptr<Problem> q;unique_ptr<physical::Tree> pt;Packet pkt;
    vector<int> tiers={1};
    if(mode=="diag"){tiers.clear();for(int i=2;i<argc;i++) tiers.push_back(stoi(argv[i]));}
    map<int,array<long long,4>> tally; // tier -> rejected starts, verified, open starts, intervals rejected
    for(auto [id,l,h]:order){
        if(mode=="forced" && !(id==24 && l<=338790 && 338790<=h)) continue;
        auto& b=list.at(id);
        const auto& m=b.dr==1?forwardDeck:backwardDeck;
        auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
        int f=1+2*(b.id/2);
        if(id!=lastBlock){
            auto& o=b.dr==1?fw:bw;
            auto mask=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
            pkt=requests(rec,b.id,rec.lines);
            q=make_unique<Problem>(o,pkt,mask);
            pt=make_unique<physical::Tree>(m,b.id,rec.lines);
            pt->back(bank);
            lastBlock=id;
        }
        for(int tier:tiers){
            auto where=w760::places(w760::runs(tier),f);
            Wire cn;for(auto [j,d]:where) cn.push_back(nodeAt(*q,pkt,j,d));
            Solver a(*q,l,h,1e9,0,cn);
            bool ok=a.propagate();
            if(mode=="forced"){
                Solver p0(*q,l,h,1e9,0);
                assert(p0.propagate() && ok);
                auto count=[&](Solver& s){
                    int single=0;long long sum=0;
                    for(int k=0;k<pairs;k++) single+=bitcount(s.domain[k])==1;
                    return single;
                };
                int forcedReaders=0,maxSet=0,minSet=99;long long sizes=0;
                for(int v:cn){int n=bitcount(a.readersOf(v));forcedReaders+=n==1;sizes+=n;maxSet=max(maxSet,n);minSet=min(minSet,n);}
                int forcedPlain=0;
                for(int v:cn) forcedPlain+=bitcount(p0.readersOf(v))==1;
                long long rootTimes=0,rootTimesPlain=0;
                for(auto x:a.states[0]) rootTimes+=x.h-x.l+1;
                for(auto x:p0.states[0]) rootTimesPlain+=x.h-x.l+1;
                cout<<"forced tier1 copy_nodes "<<cn.size()<<" singleton_readers "<<forcedReaders<<" (without copies "<<forcedPlain
                    <<") reader_set_sizes min/mean/max "<<minSet<<' '<<double(sizes)/cn.size()<<' '<<maxSet
                    <<" singleton_pair_domains "<<count(a)<<" (without copies "<<count(p0)<<")"
                    <<" pair_domain_shrinks "<<a.shrink<<" (without "<<p0.shrink<<")"<<endl;
                continue;
            }
            auto& t=tally[tier];
            if(ok){t[2]+=h-l+1;continue;}
            replay760::Check c(82,l,h,1e9);
            c.physicalTree(*pt,l,h,bank);
            c.copies(*pt,where);
            bool checked=c.cover(vector<Cut>{{-1,0}});
            t[0]+=h-l+1;t[1]+=checked?h-l+1:0;t[3]++;
        }
    }
    for(auto& [tier,t]:tally) cout<<"diag tier "<<tier<<" root_rejected_starts "<<t[0]<<" physically_verified "<<t[1]
        <<" not_rejected_at_root "<<t[2]<<" intervals_rejected "<<t[3]<<endl;
    cout<<"cpu "<<cpu()<<endl;
}
