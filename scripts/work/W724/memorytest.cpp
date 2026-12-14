#include "domain.hpp"
#define main timing_main
#include "timing.cpp"
#undef main
void tinyPairs(){
    long long cases=0,all=0,feasible=0,pruned=0,samples=0,choices=0,constructed=0;
    for(int dr:{1,-1}){
        vector<Interval> tape={{3,1},{2,1},{1,0}};
        if(dr<0) reverse(tape.begin(),tape.end());
        Orbit orbit(tape,9);
        Blocks b;
        for(int i=0;i<4;i++){
            b[i].assign(1,0);
            for(int t=0;t<orbit.P;t++)
                if(orbit.rank(i,t)>0 && orbit.rank(i,t)<3) b[i][0]|=Word(1)<<t;
        }
        auto step=[&](Wire& d,int k){
            auto [u,v]=tape[k%3]; if(v) swap(d[u],d[v]);
        };
        for(int t=0;t<9;t++){
            bool oracle[81][81]{};
            // Every pair-count table, every pair of four-event inputs.
            for(int key=0;key<4096;key++){
                int seen[16];
                for(int line=0;line<16;line++){
                    Wire d={0,1,2,3},unmoved=d;
                    int at=0,prev=0,z=0;
                    while(at<t) step(d,at++);
                    for(int i=0;i<4;i++){
                        int r=1+((line>>i)&1);
                        int y=find(unmoved.begin(),unmoved.end(),d[r])-unmoved.begin();
                        assert(y>=1 && y<=3);
                        z=z*3+y-1;
                        swap(d[r],d[0]);swap(unmoved[0],unmoved[y]);
                        int k=(key>>(2*(prev*2+r-1)))&3;
                        for(int j=0;j<k;j++) step(d,at++);
                        prev=r;
                    }
                    seen[line]=z;
                }
                for(int u:seen) for(int v:seen) oracle[u][v]=true;
            }
            for(int i=0;i<81;i++) for(int j=0;j<81;j++){
                Packet packet;
                for(int x=0;x<2;x++) for(int n:{27,9,3,1}) packet[x].push_back(1+(x?j:i)/n%3);
                Problem q(orbit,packet,b);
                cases++;
                bool yes=oracle[i][j];feasible+=yes;
                if(!member(q.good[0],t)){assert(!yes);continue;}
                all++;
                auto proj=project(q,t,t);
                assert(!proj[2] && !proj[3]);
                vector<Domains> pairs(4,orbit.fresh());
                bool pass=Bound(q,t,t).prune(&pairs);
                assert(!yes || (pass && !proj[1]));
                pruned+=!pass;
                Suffix suffix(q);
                for(int L=2;L<=4;L++){
                    bool witness=suffix.trial(L,t,i,j+3,true);
                    if(witness) assert(L>2 || yes);
                    else assert(L==2);
                    samples+=witness;
                }
                if(pass){
                    Schedule a(q,t,724+cases);
                    if(a.run(100)){
                        assert(yes);
                        constructed++;
                    }
                    choices+=a.proposed;
                }
            }
        }
    }
    cout<<"tiny "<<cases<<' '<<all<<' '<<feasible<<' '<<pruned<<' '<<samples<<' '<<constructed<<' '<<choices<<endl;
}
int main(){
    tinyPairs();
    Record rec;
    int n;cin>>n;assert(n==16);
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    physical::Machine forward(1),backward(-1);
    int checks=0;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,w,t,L;cin>>dr>>id>>step>>lo>>w>>t>>L;
        Wire c(83);for(int& x:c) cin>>x;
        vector<Wire> lines(9,Wire(L+1+2*(id/2)));
        for(auto& line:lines) for(int& v:line) cin>>v;
        assert(cin);
        auto pkt=requests(rec,id,lines);
        auto b=(dr==1?pos:neg).membership(lo,w,step);
        Problem q(dr==1?fw:bw,pkt,b);
        auto a=project(q,t,t);
        assert(a[0]==0 && a[1]==0 && a[2]==0 && a[3]==0);
        vector<Domains> pairs(83,q.a.fresh());
        assert(Bound(q,t,t).prune(&pairs));
        Suffix s(q);
        s.time[0]=t;
        for(int v:q.edges){
            int p=q.parent[v];
            int r=q.a.rank(q.x[v],s.time[p]);
            s.time[v]=s.time[p]+c[r];
        }
        for(int h=1;h<=4;h++){
            auto bank=physical::Setting{dr,step,lo,id,{}}.bank(w);
            s.verify(dr==1?forward:backward,lines,id,bank,h,t);
            checks++;
        }
    }
    cout<<"positive "<<checks<<" cpu "<<cpu()<<endl;
}
