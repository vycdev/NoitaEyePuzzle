#include "forward.hpp"
#include "physical_check.hpp"
using namespace joint;
struct Example{
    physical::Setting s;
    int t,e,delta,r;
};
Example build(const physical::Machine& m,int id){
    // Slots named physically at tick t-1. Require both the entrance
    // and the sweep beyond the exit to cross the warm-up period.
    for(int t=ticks-2-id;t>ticks-76;t--){
        auto& move=m.image[(t-1)%82];
        for(int step=1;step<=40;step++)for(int lo=1;lo<=82;lo++){
            physical::Setting s={m.dr,step,lo,id,{}};
            auto b=s.bank();
            for(int e=1;e<=82;e++){
                if(!b[e] || move[1][e]!=e || b[move[2][e]])continue;
                bool out=true;
                for(int d=3;d<=82;d++)if(b[move[d][e]])out=false;
                if(!out || b[m.image[t%82][82][e]])continue;
                for(int z=1;z<=82;z++){
                    int d=0;
                    while(d<=82 && !b[move[d][z]])d++;
                    if(d<3 || d>82 || t+d-1<ticks)continue;
                    return {s,t,e,d-1,move[d][z]};
                }
            }
        }
    }
    abort();
}
physical::Rows generate(const Example& x,const physical::Machine& m,int start){
    int f=1+2*(x.s.id/2);
    auto bank=x.s.bank();
    Wire readers;
    for(int i=1;i<=82;i++)if(bank[i])readers.push_back(i);
    physical::Rows rows;
    map<array<int,3>,int> counts;
    for(int j=0;j<9;j++){
        Wire row={m.deal[74+j]};
        if(f==3){row.push_back(66);row.push_back(5);}
        auto d=physical::moveCards(m.start(x.s.id,row),m.warm[start]);
        int t=start,a=0,b=0;
        for(int i=0;i<116;i++){
            int r=i<3?x.e:i==3?x.r:readers[(i*11+j*7)%37];
            assert(bank[r]);
            row.push_back(d[r]);
            swap(d[0],d[r]);
            int k=(a==x.e && b==x.e && r==x.e)?x.delta:
                  (!a && !b && r==x.e)?x.t-start:
                  !a?0:(a*19+b*31+r*7)%83;
            if(i<115){
                auto [it,ok]=counts.emplace(array<int,3>{a,b,r},k);
                assert(ok || it->second==k);
                d=physical::moveCards(d,m.image[t%82][k]);t+=k;
            }
            a=b;b=r;
        }
        rows.push_back(row);
    }
    return rows;
}
int main(){
    Record rec;
    int cases=0,steps=0,audits=0;
    for(int dr:{1,-1}){
        physical::Machine m(dr);
        Orbit o(tapeOf(rec,dr),ticks);
        Phase phase(rec,dr);
        for(int id=0;id<4;id++){
            auto x=build(m,id);
            int l=x.t-1,h=x.t;
            auto lines=generate(x,m,h);
            assert(lines==generate(x,m,l));
            auto bank=x.s.bank();
            Problem q(o,requests(rec,id,lines),phase.membership(x.s.lo,37,x.s.step));
            assert(member(q.good[0],l) && member(q.good[0],h));
            Solver a(q,l,h,60);
            assert(a.run(true)==impossible);
            physical::Tree tr(m,id,lines);
            tr.back(bank);
            auto starts=tr.roots();
            assert(binary_search(starts.begin(),starts.end(),l));
            assert(binary_search(starts.begin(),starts.end(),h));
            replay745::Check c(82,l,h,60);
            c.physicalTree(tr,l,h,bank);
            assert(c.cover(a.proof));
            cases++;
            steps+=c.steps;
            audits+=c.audits;
        }
    }
    cout<<"three_reader_cases "<<cases<<" starts "<<2*cases
        <<" pair_rejected "<<2*cases<<" replay_edges "<<steps<<" interval_audits "<<audits
        <<" cpu "<<cpu()<<endl;
}
