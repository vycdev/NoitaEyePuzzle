#include "domain.hpp"
#define main split_main
#include "split.cpp"
#undef main
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto old=loadBlocks();
    int cells=0,live=0,mapped=0;
    for(int dr:{1,-1}){
        Phase phase(rec,dr);
        Orbit o(tapeOf(rec,dr),ticks);
        Packet pkt[4];
        for(int i=0;i<4;i++) pkt[i]=requests(rec,i,rec.lines);
        for(int step=1;step<=41;step++) if(step==2 || step%2){
            int width=step==2?41:step==41?2:39;
            int starts=step==2?2:step==41?41:82;
            for(int lo=1;lo<=starts;lo++){
                auto bank=phase.membership(lo,width,step);
                for(int id=0;id<4;id++){
                    if(cpu()>deadline) return 2;
                    cells++;
                    int n=independent(pkt[id],bank);
                    if(!n) continue;
                    Problem q(o,pkt[id],bank);
                    Wire roots;
                    for(int t=0;t<ticks;t++) if(member(q.good[0],t)) roots.push_back(t);
                    if(roots.empty()) continue;
                    for(auto& before:old) if(dr==before.dr && id==before.id &&
                           (step==2?before.step%2==0 && before.lo%2==lo%2:step==before.step && lo==before.lo)){
                        for(int t:before.phases) assert(member(q.good[0],t));
                        mapped+=before.phases.size();
                    }
                    cout<<"block "<<dr<<' '<<step<<' '<<lo<<' '<<id<<' '<<roots.size()<<' '<<cpu()<<'\n';
                    live++;
                    function<void(int,int)> test=[&](int l,int h){
                        if(cpu()>deadline) exit(2);
                        Bound s(q,l,h);
                        if(!s.prune()){
                            cout<<l<<' '<<h<<" 0 0 0\n";
                            return;
                        }
                        if(l!=h){
                            int mid=(l+h)/2;
                            test(l,mid);test(mid+1,h);return;
                        }
                        Cuts splits{64,deadline,{}};
                        bool reject=splits.reject(s);
                        cout<<l<<' '<<h<<' '<<(reject?64-splits.left:-1);
                        if(reject) for(auto [v,t]:splits.proof) cout<<' '<<v<<' '<<t;
                        cout<<'\n';
                    };
                    for(auto [l,h]:clusters(roots)) test(l,h);
                }
            }
            if(step%6==1) cerr<<"screen "<<dr<<' '<<step<<' '<<cpu()<<endl;
        }
    }
    assert(mapped==95382 && cells==13464);
    cout<<"cpu "<<cpu()<<" mapped "<<mapped<<" cells "<<cells<<" live "<<live<<endl;
}
