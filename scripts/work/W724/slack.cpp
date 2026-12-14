#include "domain.hpp"
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto list=loadBlocks();
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    int id=0,best=82;
    for(auto &b:list){
        if(cpu()>deadline) return 2;
        auto& orbit=b.dr==1?fw:bw;
        auto bank=(b.dr==1?pos:neg).membership(b.lo,37,b.step);
        auto pkt=requests(rec,b.id,rec.lines);
        Problem q(orbit,pkt,bank);
        checkStarts(q,b.phases);
        int joined=0,one=0,adjust=0;
        for(auto [l,h]:clusters(b.phases)){
            if(cpu()>deadline) return 2;
            assert(best>0);
            Bound group(q,l,h,best-1);
            joined++;
            if(!group.prune()) continue;
            for(int t=l;t<=h;t++) if(group.has(t)){
                Bound stage(q,t,t,best-1);
                one++;
                if(!stage.prune()) continue;
                int low=0,high=best-1;
                while(high-low>1){
                    int k=(low+high)/2;
                    if(Bound(q,t,t,k).prune()) high=k;
                    else low=k;
                    adjust++;
                }
                assert(!Bound(q,t,t,low).prune());
                assert(Bound(q,t,t,82).prune());
                cout<<"boundary "<<id<<' '<<t<<' '<<low<<' '<<high<<endl;
                best=high;
            }
        }
        cout<<"checked "<<id<<' '<<joined<<' '<<one<<' '<<adjust<<' '<<best<<' '<<cpu()<<endl;
        id++;
    }
    cout<<"cpu "<<cpu()<<endl;
}
