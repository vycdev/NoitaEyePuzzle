#include "phase.hpp"
struct Tally {
    Count tests=0,passed=0,phases=0;
};
int main(int argc,char** argv){
    assert(argc==2);
    auto start=chrono::steady_clock::now();
    int dr=stoi(argv[1]);
    Record rec;
    Phase phase(rec,dr);
    int cases;
    cin>>cases;
    for(int k=0;k<cases;k++){
        int lo,stride,width,f,h,n,clock;
        cin>>lo>>stride>>width>>f>>h>>n>>clock;
        Wire w(n);
        for(int& c:w) cin>>c;
        auto seq=coordinates(rec,w,f,h,false);
        auto b=phase.membership(lo,width,stride);
        auto m=feasible(b,seq);
        Replay(rec,dr,lo,width,stride).check(seq,m);
        assert((m[clock/64]>>(clock%64))&1);
    }
    cout<<"controls "<<cases<<endl;
    Wire seq[4][9];
    for(int id=0;id<4;id++) for(int m=0;m<9;m++){
        auto a=coordinates(rec,rec.lines[m],1+2*(id/2),id%2,false);
        assert(a==coordinates(rec,rec.lines[m],1+2*(id/2),id%2,true));
        seq[id][m]=a;
    }
    for(int step=1;step<=40;step++){
        Tally stats[4][3];
        for(int lo=1;lo<=82;lo++){
            bool alive[4]={true,true,true,true};
            int idx=0;
            for(int width:{37,30,27}){
                if(none_of(alive,alive+4,[](bool a){return a;})) break;
                auto blocks=phase.membership(lo,width,step);
                Replay other(rec,dr,lo,width,step);
                for(int id=0;id<4;id++) if(alive[id]){
                    auto& q=stats[id][idx];
                    q.tests++;
                    Mask common(words,ones);
                    common.back()=endmask;
                    for(int m:{4,2,7,5,3,6,8,1,0}){
                        auto& w=seq[id][m];
                        Mask pass=feasible(blocks,w);
                        other.check(w,pass);
                        Word any=0;
                        for(int j=0;j<words;j++){
                            common[j]&=pass[j];
                            any|=common[j];
                        }
                        if(!any){
                            alive[id]=false;
                            break;
                        }
                    }
                    if(alive[id]){
                        q.passed++;
                        for(Word v:common) q.phases+=__builtin_popcountll(v);
                    }
                }
                idx++;
            }
        }
        for(int id=0;id<4;id++){
            int idx=0;
            for(int width:{37,30,27}){
                auto q=stats[id][idx];
                assert(q.tests==(idx?stats[id][idx-1].passed:82));
                cout<<"step "<<step<<' '<<1+2*(id/2)<<' '<<id%2<<' '<<width<<' '
                    <<q.tests<<' '<<q.passed<<' '<<q.phases<<"\n";
                idx++;
            }
        }
        cerr<<"completed "<<dr<<" step "<<step<<" in "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    }
    cout<<"elapsed "<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
}
