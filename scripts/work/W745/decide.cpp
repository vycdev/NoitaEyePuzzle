#include "forward.hpp"
#include "physical_check.hpp"
#include <sys/stat.h>
#include <unistd.h>
#include <cstdio>
using namespace joint;
constexpr double deadline=1400;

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
    assert(argc==2);
    int fd=stoi(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forwardDeck(1),backwardDeck(-1);
    ifstream order("generated/work_W745/order");
    int id,l,h,lastBlock=-1,processed=0;
    unique_ptr<Problem> q;
    unique_ptr<physical::Tree> physicalTree;
    Packet pkt;
    while(order>>id>>l>>h){
        if(cpu()>=deadline)break;
        auto& b=list.at(id);
        const auto& m=b.dr==1?forwardDeck:backwardDeck;
        auto bank=physical::Setting{b.dr,b.step,b.lo,b.id,{}}.bank();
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
        Solver a(*q,l,h,deadline);
        auto result=a.run(true);
        assert(a.splits<=200000);
        long long audited=0,leaves=0;
        string verdict;
        if(result==impossible){
            replay745::Check c(82,l,h,deadline);
            c.physicalTree(*physicalTree,l,h,bank);
            bool checked=c.cover(a.proof);
            audited=c.audits;leaves=c.leaves;
            assert(c.cap || checked);
            verdict=checked?"no":"time";
        }else if(result==exists){
            assert(l<=a.path[0] && a.path[0]<=h);
            auto z=forward(*q,a.path,m,b.id,rec.lines,bank);
            assert(z.changed && z.advances>z.unique);
            cout<<"verified "<<a.path[0]<<' '<<z.events<<' '<<z.advances<<' '<<z.visits
                <<' '<<z.unique<<' '<<z.distinct<<' '<<z.changed<<' '<<z.wraps
                <<' '<<z.zero<<' '<<z.full<<' '<<z.cross<<endl;
            transmit(fd,*q,a.path,pkt);
            verdict="yes";
        }else verdict=result==timeout?"time":"cap";
        cout<<"range "<<id<<' '<<l<<' '<<h<<' '<<verdict<<' '<<a.splits<<' '
            <<a.restarts<<' '<<a.abandoned<<' '<<a.peak<<' '<<a.projected<<' '<<a.shrink
            <<' '<<leaves<<' '<<audited<<' '<<cpu()<<endl;
        processed++;
        if(verdict=="yes" || verdict=="time")break;
    }
    cout<<"end "<<processed<<' '<<cpu()<<endl;
}
