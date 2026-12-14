#include "domain.hpp"
#include "physical.hpp"
namespace replay {
using physical::Tree; using physical::turns;
#include "wideback.hpp"
}
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    int cells=0,live=0,total=0,verified=0;
    for(int dr:{1,-1}){
        Phase phase(rec,dr);
        Orbit o(tapeOf(rec,dr),ticks);
        physical::Machine machine(dr);
        for(int step:{2,41}){
            int width=step==2?41:2;
            for(int lo=1;lo<=step;lo++){
                auto bank=phase.membership(lo,width,step);
                auto set=physical::Setting{dr,step,lo,0,{}}.bank(width);
                for(int id=0;id<4;id++){
                    if(cpu()>deadline) return 2;
                    cells++;
                    auto pkt=requests(rec,id,rec.lines);
                    physical::Tree tree(machine,id,rec.lines);
                    bool history=replay::back(tree,set);
                    if(!independent(pkt,bank)){assert(!history);continue;}
                    Problem q(o,pkt,bank);
                    Wire starts=history?tree.roots():Wire{};
                    checkStarts(q,starts);
                    if(!history) continue;
                    live++;
                    int done=0;
                    for(auto [l,h]:clusters(starts)){
                        total+=h-l+1;
                        Bound s(q,l,h);
                        if(s.prune()) continue;
                        physical::Proof proof(tree,l,h);
                        replay::Allowed d;d.fill(physical::fill83);
                        int fail=0;
                        while(!fail){
                            auto prev=d;
                            if(!replay::narrow(tree,set,d,proof.arrival,fail,0,physical::fill83,true) || d==prev) break;
                        }
                        assert(fail);
                        verified+=h-l+1;
                        done+=h-l+1;
                    }
                    cout<<dr<<' '<<step<<' '<<lo<<' '<<id<<' '<<starts.size()<<' '<<done<<endl;
                }
            }
        }
    }
    cout<<"cpu "<<cpu()<<" cells "<<cells<<" live "<<live<<" total "<<total<<" verified "<<verified<<endl;
}
