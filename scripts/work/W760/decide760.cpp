// W760 Eye decision: W745's two-reader swap tape plus the copy premise.
// Writes no witness. A verified witness's anonymous advances are printed on
// one stdout line that the Python driver consumes in memory and never logs.
#include "forward760.hpp"
#include "physical760.hpp"
#include "copies.hpp"
#include <cstdio>
using namespace joint760;
constexpr double deadline=1750;

// Solver trie node reached by panel j at the given depth (walk by coordinate).
int nodeAt(const Problem& q,const Packet& pkt,int j,int depth){
    int v=0;
    for(int d=0;d<=depth;d++){
        int next=-1;
        for(int c:q.tree.nodes[v].children) if(q.x[c]==pkt[j][d]){assert(next<0);next=c;}
        assert(next>0);
        v=next;
    }
    return v;
}
Wire solverNodes(const Problem& q,const Packet& pkt,const vector<pair<int,int>>& where){
    Wire out;
    for(auto [j,d]:where) out.push_back(nodeAt(q,pkt,j,d));
    return out;
}
string advances(const Problem& q,const Wire& path,const Packet& packet){
    string s;
    for(auto& line:packet){
        int p=0;
        for(int i=0;i+1<int(line.size());i++){
            int v=0;
            for(int x:q.tree.nodes[p].children)if(q.x[x]==line[i]){assert(!v);v=x;}
            assert(v);
            int k=path[v]-path[p];
            assert(0<=k && k<=82);
            s+=' '+to_string(k);
            p=v;
        }
    }
    return s;
}
int main(int argc,char** argv){
    // argv[1]: "eye" (default) ; optional argv[2]: max intervals (testing)
    int maxIntervals=argc>2?stoi(argv[2]):1<<30;
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forwardDeck(1),backwardDeck(-1);
    vector<array<int,3>> order;
    {
        ifstream f("generated/work_W745/order");
        int id,l,h;
        while(f>>id>>l>>h) order.push_back({id,l,h});
    }
    assert(order.size()==1062);
    // W745 witness interval first, then the W745 order.
    int first=-1;
    for(int i=0;i<int(order.size());i++) if(order[i][0]==24 && order[i][1]<=338790 && 338790<=order[i][2]) first=i;
    assert(first>=0);
    vector<array<int,3>> todo={order[first]};
    for(int i=0;i<int(order.size());i++) if(i!=first) todo.push_back(order[i]);
    cout<<"start order_first "<<todo[0][0]<<' '<<todo[0][1]<<' '<<todo[0][2]<<endl;
    int lastBlock=-1,processed=0;
    unique_ptr<Problem> q;
    unique_ptr<physical::Tree> physicalTree;
    Packet pkt;
    bool done[3]={false,false,false}; // done[tier]: verified existence found
    long long refused=0,refusalTests=0;
    for(auto [id,l,h]:todo){
        if(processed>=maxIntervals || cpu()>=deadline) break;
        if(done[1] && done[2]) break;
        auto& b=list.at(id);
        const auto& m=b.dr==1?forwardDeck:backwardDeck;
        auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
        int f=1+2*(b.id/2);
        if(id!=lastBlock){
            auto& o=b.dr==1?fw:bw;
            auto mask=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
            pkt=requests(rec,b.id,rec.lines);
            q=make_unique<Problem>(o,pkt,mask);
            checkStarts(*q,b.phases);
            physicalTree=make_unique<physical::Tree>(m,b.id,rec.lines);
            physicalTree->back(bank);
            assert(physicalTree->roots()==b.phases);
            lastBlock=id;
        }
        for(int t=l;t<=h;t++)assert(member(q->good[0],t));
        bool timedOut=false;
        for(int tier:{2,1}){
            if(done[tier]) continue;
            if(cpu()>=deadline){timedOut=true;break;}
            auto where=w760::places(w760::runs(tier),f);
            Wire cn=solverNodes(*q,pkt,where);
            // Diagnostic: does W745's copy-free joint propagation alone reject?
            int plainReject;
            {Solver p0(*q,l,h,deadline,0);plainReject=!p0.propagate();}
            Solver a(*q,l,h,deadline,200000,cn);
            a.copyFirst=true; // Follow-up 1, fixed before any Eye decision
            auto result=a.run(true);
            assert(a.splits<=200000);
            long long audited=0,leaves=0,prunes=0;
            string verdict;
            if(result==impossible){
                replay760::Check c(82,l,h,deadline);
                c.physicalTree(*physicalTree,l,h,bank);
                c.copies(*physicalTree,where);
                bool checked=c.cover(a.proof);
                audited=c.audits;leaves=c.leaves;prunes=c.copyPrunes;
                assert(c.cap || checked);
                verdict=checked?"no":"time";
                // Checker sanity: a one-leaf proof that needs the copies must be
                // refused by the same checker with the copy equalities removed.
                if(checked && !plainReject && a.proof.size()==1){
                    replay760::Check d(82,l,h,deadline);
                    d.physicalTree(*physicalTree,l,h,bank);
                    refused+=!d.cover(a.proof);
                    refusalTests++;
                }
            }else if(result==exists){
                assert(l<=a.path[0] && a.path[0]<=h);
                auto z=forward(*q,a.path,m,b.id,rec.lines,bank);
                assert(z.changed && z.advances>z.unique);
                // Copy equalities on the physically recovered reader slots.
                for(auto r:w760::runs(tier)) for(int k=r.lo;k<=r.hi;k++)
                    assert(z.positions[r.a][k-f]==z.positions[r.b][k-f]);
                cout<<"verified "<<tier<<' '<<id<<' '<<a.path[0]<<' '<<z.events<<' '<<z.advances<<' '<<z.visits
                    <<' '<<z.unique<<' '<<z.distinct<<' '<<z.changed<<' '<<z.wraps
                    <<' '<<z.zero<<' '<<z.full<<' '<<z.cross<<endl;
                cout<<"advances"<<advances(*q,a.path,pkt)<<endl;
                verdict="yes";
                done[tier]=true;
                if(tier==2) done[1]=true;
            }else verdict=result==timeout?"time":"cap";
            cout<<"range "<<tier<<' '<<id<<' '<<l<<' '<<h<<' '<<verdict<<' '<<a.splits<<' '<<a.nodeSplits<<' '
                <<a.restarts<<' '<<a.abandoned<<' '<<a.peak<<' '<<a.projected<<' '<<a.shrink<<' '
                <<a.copyRevisions<<' '<<a.copyShrink<<' '<<leaves<<' '<<audited<<' '<<prunes<<' '<<plainReject<<' '<<cpu()<<endl;
            if(verdict=="time"){timedOut=true;break;}
            if(tier==2 && verdict=="yes") break; // implies tier 1
        }
        processed++;
        if(timedOut) break;
    }
    cout<<"refusal "<<refusalTests<<' '<<refused<<endl;
    cout<<"end "<<processed<<' '<<cpu()<<endl;
}
