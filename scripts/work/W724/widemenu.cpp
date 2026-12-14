#include "wideback.hpp"
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Machine fw(1),bw(-1);
    auto wires=input(fw);
    auto old=settings();
    int n=0,cells=0,live=0,total=0;
    for(int dr:{1,-1}){
        auto& m=dr==1?fw:bw;
        for(int step=1;step<=41;step++) if(step==2 || step%2){
            int width=step==2?41:step==41?2:39;
            int starts=step==2?2:step==41?41:82;
            for(int lo=1;lo<=starts;lo++) for(int id=0;id<4;id++){
                if(seconds()>deadline) return 2;
                cells++;
                auto bank=Setting{dr,step,lo,id,{}}.bank(width);
                Tree tree(m,id,wires);
                if(!back(tree,bank)) continue;
                auto roots=tree.roots();
                for(auto& before:old) if(dr==before.dr && id==before.id &&
                        (step==2?before.step%2==0 && before.lo%2==lo%2:step==before.step && lo==before.lo)){
                    for(int t:before.times) assert(binary_search(roots.begin(),roots.end(),t));
                    n+=before.times.size();
                }
                live++;total+=roots.size();
                cout<<dr<<' '<<step<<' '<<lo<<' '<<id<<' '<<roots.size();
                for(int t:roots) cout<<' '<<t;
                cout<<'\n';
            }
            if(step%6==1) cerr<<dr<<' '<<step<<' '<<live<<' '<<seconds()<<endl;
        }
    }
    assert(cells==13464 && n==95382);
    cout<<"cpu "<<seconds()<<" cells "<<cells<<" live "<<live<<" total "<<total<<" mapped "<<n<<endl;
}
