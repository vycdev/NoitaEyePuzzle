#include "search.hpp"
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    int id=0;
    for(auto &b:list){
        if(cpu()>deadline) break;
        auto& orbit=b.dr==1?fw:bw;
        auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
        auto pkt=requests(rec,b.id,rec.lines);
        Problem q(orbit,pkt,bank);
        checkStarts(q,b.phases);
        int bulk=0,single=0,expanded=0,rounds=0,n[4]={},runs=0;
        Count attempts=0,hits=0,jumps=0;
        string verdict;
        for(auto [l,h]:clusters(b.phases)){
            if(cpu()>deadline) break;
            Bound span(q,l,h);
            bool ok=span.prune();
            expanded+=span.steps; rounds+=span.rounds; runs++;
            for(int t=l;t<=h;t++){
                if(!ok || !span.has(t)){
                    bulk++;verdict+='G';continue;
                }
                Bound one(q,t,t);
                one.domain=span.domain;
                if(!one.prune()){
                    single++;verdict+='S';continue;
                }
                Search dfs(q,one.domain,t,deadline);
                Status status=dfs.run();
                n[status]++;
                verdict+="NYCT"[status];
                attempts+=dfs.branches;hits+=dfs.hits;jumps+=dfs.jumps;
                if(status==TIME) break;
            }
        }
        verdict.resize(b.phases.size(),'T');
        cout<<id<<' '<<b.dr<<' '<<b.step<<' '<<b.lo<<' '<<b.id<<' '<<b.phases.size()
            <<' '<<runs<<' '<<bulk<<' '<<single<<' '<<n[NO]<<' '<<n[YES]<<' '<<n[CAP]
            <<' '<<count(verdict.begin(),verdict.end(),'T')<<' '<<attempts<<' '<<hits<<' '<<jumps
            <<' '<<expanded<<' '<<rounds<<' '<<cpu()<<' '<<verdict<<endl;
        id++;
    }
    cout<<"cpu "<<cpu()<<endl;
}
