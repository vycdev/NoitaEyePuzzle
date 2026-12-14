#include "back.hpp"
#include "audit.hpp"
#include <sys/stat.h>
#include <unistd.h>
#include <cstdio>
using namespace joint;
using namespace sum752;

// Pass only advances to a live independent verifier on a private pipe.
// Never serialize decisions into a log or an artifact.
void transmit(int fd,const Problem& q,const Wire& path,const Packet& packet){
    struct stat attr;
    assert(fstat(fd,&attr)==0 && S_ISFIFO(attr.st_mode));
    FILE* stream=fdopen(fd,"w");assert(stream);
    for(auto& line:packet){
        int p=0;
        for(int i=0;i+1<int(line.size());i++){
            int v=0;
            for(int x:q.tree.nodes[p].children)if(q.x[x]==line[i]){assert(!v);v=x;}
            assert(v);
            int k=path[v]-path[p];
            assert(0<=k && k<=82);
            assert(fputc(k,stream)!=EOF);
            p=v;
        }
    }
    assert(!fclose(stream));
}
int main(int argc,char** argv){
    assert(argc==5);
    int fd=stoi(argv[1]);
    double budget=stod(argv[2]),auditBudget=stod(argv[3]),auditTime=0;
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forwardDeck(1),backwardDeck(-1);
    int id,l,h,lastBlock=-1,cap;
    unique_ptr<Problem> q;
    unique_ptr<physical::Tree> physicalTree;
    Packet pkt;
    cout.precision(9);
    while(cin>>id>>l>>h>>cap){
        assert(0<=cap && cap<=200000);
        if(cpu()-auditTime>=budget || auditTime>=auditBudget)break;
        auto& b=list.at(id);
        const auto& m=b.dr==1?forwardDeck:backwardDeck;
        auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
        if(id!=lastBlock){
            auto& o=b.dr==1?fw:bw;
            auto mask=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
            pkt=requests(rec,b.id,rec.lines);
            q=make_unique<Problem>(o,pkt,mask);
            checkStarts(*q,b.phases);
            double start=cpu();
            physicalTree=make_unique<physical::Tree>(m,b.id,rec.lines);
            physicalTree->back(bank);
            assert(physicalTree->roots()==b.phases);
            auditTime+=cpu()-start;
            lastBlock=id;
        }
        for(int t=l;t<=h;t++)assert(member(q->good[0],t));
        Add a(*q,l,h,budget+auditTime,cap);
        int mode=stoi(argv[4]);
        a.timeFirst=mode!=0;
        a.fast=mode>=3;
        if(mode>=2)a.timeDepth=512;
        long long audited=0,leaves=0,viaMatrix=0;
        string verdict;
        Result result;
        if(mode==4){
            double start=cpu();
            back752::Back g(82,l,h,start+auditBudget-auditTime);
            g.physicalTree(*physicalTree,l,h,bank);
            g.bind(*q,*physicalTree);g.prepare();
            result=g.decide(cap);
            a.splits=a.timeSplits=g.cuts;a.peak=g.peak;
            audited=g.audits;leaves=g.leaves;viaMatrix=g.viaMatrix;
            auditTime+=cpu()-start;
            if(result==exists)a.path=g.path;
            if(result==impossible){
                a.deadline=budget+auditTime;
                a.fast=false;
                bool expired=false;
                bool ok=back752::check(a,g.proof,expired);
                assert(expired || (ok && g.cuts+1==g.leaves));
                verdict=ok?"no":"time";
            }
        }else result=a.runChecked();
        assert(a.splits<=cap);
        if(result==impossible && mode!=4){
            double start=cpu();
            audit752::Audit c(82,l,h,start+auditBudget-auditTime);
            c.physicalTree(*physicalTree,l,h,bank);
            c.bind(*q,*physicalTree);
            c.sparse=a.fast;
            bool checked=mode>=2?c.incremental(a.proof):c.check(a.proof);
            audited=c.audits;leaves=c.leaves;viaMatrix=c.viaMatrix;
            assert(c.cap || (checked && c.cuts==a.splits-a.abandoned));
            verdict=checked?"no":"time";
            auditTime+=cpu()-start;
        }else if(result==exists){
            assert(l<=a.path[0] && a.path[0]<=h);
            int rank=potentials(*q,a.path);
            auto z=forward(*q,a.path,m,b.id,rec.lines,bank);
            cout<<"verified "<<a.path[0]<<' '<<z.events<<' '<<z.advances<<' '<<z.visits
                <<' '<<z.unique<<' '<<z.distinct<<' '<<z.changed<<' '<<z.wraps
                <<' '<<z.zero<<' '<<z.full<<' '<<z.cross<<' '<<rank<<endl;
            transmit(fd,*q,a.path,pkt);
            verdict="yes";
        }else if(result!=impossible)verdict=result==timeout?"time":"cap";
        cout<<"range "<<id<<' '<<l<<' '<<h<<' '<<verdict<<' '<<a.splits<<' '
            <<a.peak<<' '<<a.projected<<' '<<a.shrink<<' '<<a.sums<<' '<<a.tightened
            <<' '<<a.byPair<<' '<<a.byGraph<<' '<<leaves<<' '<<audited<<' '<<viaMatrix
            <<' '<<cpu()-auditTime<<' '<<auditTime<<' '<<a.timeSplits<<' '<<a.abandoned<<endl;
        if(verdict=="yes" || verdict=="time")break;
    }
    cout<<"end "<<cpu()-auditTime<<' '<<auditTime<<endl;
}
