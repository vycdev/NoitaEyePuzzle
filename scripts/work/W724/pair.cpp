#include "domain.hpp"
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    int id=0,passed=0;
    for(auto &b:list){
        auto& o=b.dr==1?fw:bw;
        auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
        auto pkt=requests(rec,b.id,rec.lines);
        Problem q(o,pkt,bank);
        checkStarts(q,b.phases);
        for(auto [l,h]:clusters(b.phases)){
            if(cpu()>deadline) return 2;
            Bound span(q,l,h);
            vector<Domains> pairs(83,o.fresh());
            bool ok=span.prune(&pairs);
            string tag;
            for(int t=l;t<=h;t++){
                if(!ok || !span.has(t)) tag+='G';
                else if(h==l) tag+='?';
                else{
                    Bound one(q,t,t);
                    auto d=pairs;
                    tag+=one.prune(&d)?'?':'S';
                }
            }
            passed+=count(tag.begin(),tag.end(),'?');
            cout<<id<<' '<<l<<' '<<h<<' '<<tag<<' '<<span.rounds<<' '<<cpu()<<'\n';
        }
        if(id%10==0) cerr<<id<<" compatible relaxation "<<passed<<" cpu "<<cpu()<<endl;
        id++;
    }
    cout<<"cpu "<<cpu()<<" undecided "<<passed<<endl;
}
