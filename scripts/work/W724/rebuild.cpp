#define main w700_main_unused
#include "../W700/history.cpp"
#undef main
#include <ctime>

double cpu(){ return double(clock())/CLOCKS_PER_SEC; }
int main(){
    Record rec;
    vector<Frame> frames;
    for(int id=0;id<4;id++){
        Packet packet;
        for(int i=0;i<9;i++){
            auto &w=rec.lines[i];
            int f=1+2*(id/2), h=id%2;
            packet[i]=coordinates(rec,w,f,h,false);
            assert(packet[i]==coordinates(rec,w,f,h,true));
        }
        frames.emplace_back(packet);
    }
    for(int dr:{1,-1}){
        Phase phase(rec,dr);
        Summary s[4];
        for(int step=1;step<=40;step++){
            for(int lo=1;lo<=82;lo++){
                if(cpu()>1470) return 2;
                auto b=phase.membership(lo,37,step);
                for(int id=0;id<4;id++){
                    Packet packet;
                    for(int i=0;i<9;i++) packet[i]=coordinates(rec,rec.lines[i],1+2*(id/2),id%2,false);
                    Count n=independent(packet,b);
                    if(!n) continue;
                    auto &frame=frames[id];
                    auto mask=frame.trie.evaluate(b);
                    Count shared=0,common=0;
                    if(!mask.empty()){
                        Replay replay(rec,dr,lo,37,step);
                        shared=checked(frame.trie,b,replay,frame.packet,false);
                        common=checked(frame.common,b,replay,frame.packet,true);
                        cout<<"block "<<dr<<' '<<step<<' '<<lo<<' '<<id<<' '<<shared;
                        Count len=0;
                        for(int t=0;t<ticks;t++) if(mask[t/64]>>(t%64)&1){
                            cout<<' '<<t; len++;
                        }
                        assert(len==shared && shared>0);
                        cout<<'\n';
                    }
                    int j=0;
                    for(Count cnt:{n,shared,common}){
                        s[id].blocks[j]+=cnt!=0;
                        s[id].phases[j]+=cnt;
                        j++;
                    }
                }
            }
            if(step%5==0) cerr<<"rebuilt "<<dr<<' '<<step<<" CPU "<<cpu()<<endl;
        }
        for(int i=0;i<4;i++){
            cout<<"total "<<dr<<' '<<i;
            for(int j=0;j<3;j++) cout<<' '<<s[i].blocks[j]<<' '<<s[i].phases[j];
            cout<<endl;
        }
    }
    cout<<"seconds "<<cpu()<<endl;
}
