#include "compress.hpp"
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    auto old=loadBlocks();
    Packet pkt[4];
    for(int i=0;i<4;i++) pkt[i]=requests(rec,i,rec.lines);
    vector<Block> cases;
    int checked=0;
    for(int dr:{1,-1}){
        Active a(rec,dr);
        Orbit o(a.tape,reducedTicks,82);
        for(int step=1;step<=40;step++) for(int lo=1;lo<=82;lo++){
            if(cpu()>deadline) return 2;
            auto bank=a.bank(lo,step);
            for(int i=0;i<4;i++){
                int n=independentStarts(pkt[i],bank);
                if(!n) continue;
                Problem q(o,pkt[i],bank);
                Wire shared=maskTimes(q.good[0]);
                assert(n>=int(shared.size()));
                cout<<"block "<<dr<<' '<<step<<' '<<lo<<' '<<i<<' '<<n<<' '<<shared.size()<<'\n';
                if(shared.empty()) continue;
                for(auto& before:old) if(dr==before.dr && step==before.step && lo==before.lo && i==before.id){
                    for(int t:before.phases) assert(member(q.good[0],a.effective(t)));
                    checked+=before.phases.size();
                }
                cases.push_back({dr,step,lo,i,std::move(shared)});
            }
        }
        cerr<<dr<<' '<<cases.size()<<' '<<cpu()<<endl;
    }
    assert(checked==95382);
    stable_sort(cases.begin(),cases.end(),[](auto& a,auto& b){return a.phases.size()<b.phases.size();});
    for(auto& x:cases){
        cout<<"shared "<<x.dr<<' '<<x.step<<' '<<x.lo<<' '<<x.id<<' '<<x.phases.size();
        for(int t:x.phases) cout<<' '<<t;
        cout<<'\n';
    }
    cout<<"cpu "<<cpu()<<" mapped "<<checked<<endl;
}
