#include "domain.hpp"
int main(int argc,char** argv){
    assert(argc==2);
    double deadline=stod(argv[1]);
    Record rec;
    vector<Block> out;
    Packet pkt[4];
    for(int id=0;id<4;id++) pkt[id]=requests(rec,id,rec.lines);
    for(int dr:{1,-1}){
        Phase phase(rec,dr);
        for(int step=1;step<=40;step++) for(int lo=1;lo<=82;lo++){
            if(cpu()>deadline) return 2;
            auto b=phase.membership(lo,37,step);
            for(int id=0;id<4;id++){
                Mask common(words,ones);
                common.back()=endmask;
                bool ok=true;
                for(int i:{4,2,7,5,3,6,8,1,0}){
                    auto mask=feasible(b,pkt[id][i]);
                    Word any=0;
                    for(int j=0;j<words;j++) any|=(common[j]&=mask[j]);
                    if(!any){ok=false;break;}
                }
                if(!ok) continue;
                Wire w;
                for(int j=0;j<words;j++) for(Word v=common[j];v;v&=v-1)
                    w.push_back(j*64+__builtin_ctzll(v));
                out.push_back({dr,step,lo,id,std::move(w)});
            }
        }
        cerr<<"independent "<<dr<<' '<<out.size()<<' '<<cpu()<<endl;
    }
    assert(out.size()==1192);
    stable_sort(out.begin(),out.end(),[](auto& a,auto& b){return a.phases.size()<b.phases.size();});
    for(auto& b:out){
        cout<<b.dr<<' '<<b.step<<' '<<b.lo<<' '<<b.id<<' '<<b.phases.size();
        for(int t:b.phases) cout<<' '<<t;
        cout<<'\n';
    }
    cout<<"cpu "<<cpu()<<endl;
}
