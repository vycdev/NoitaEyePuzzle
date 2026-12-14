#include "search.hpp"
#define main test_main
#include "test.cpp"
#undef main
// Physical enumeration of all history schedules on two 3-event panels.
// Probes every interval-offset combination by exhaustive schedule masks.
struct Trajectory{
    array<int,2> r,k;
    bool valid;
};
void tolerance(){
    int subsets=0,accept=0,loose=0;
    int n=0,probes=0,trials=0,passes[4]{},feasible[4]{},counter=0;
    for(int dr:{1,-1}){
        vector<Interval> tape={{3,1},{2,1},{1,0}};
        if(dr<0) reverse(tape.begin(),tape.end());
        Orbit orbit(tape,period(tape));
        for(auto bank:vector<Wire>{{1},{1,2},{1,3},{2,3}}){
            Blocks b;
            for(int i=0;i<4;i++){
                b[i].assign(1,0);
                for(int t=0;t<orbit.P;t++)
                    if(count(bank.begin(),bank.end(),orbit.rank(i,t))) b[i][0]|=Word(1)<<t;
            }
            for(int z=0;z<729;z++){
                Packet packet;
                int u=z;
                for(int i=0;i<2;i++) for(int k=0;k<3;k++){
                    packet[i].push_back(1+u%3);u/=3;
                }
                Problem q(orbit,packet,b);
                vector<Wire> rows={glyphs(packet[0],4),glyphs(packet[1],4)};
                for(int t=0;t<orbit.P;t++){
                    n++;
                    Trajectory path[2][16];
                    for(int i=0;i<2;i++) for(int code=0;code<16;code++){
                        auto& p=path[i][code];
                        p.valid=true;
                        p.k={code/4,code%4};
                        Wire d={0,1,2,3};
                        int j=0;
                        auto step=[&](){
                            auto [x,y]=tape[j++%3];
                            if(y) swap(d[x],d[y]);
                        };
                        while(j<t) step();
                        for(int h=0;h<3;h++){
                            int r=find(d.begin(),d.end(),rows[i][h])-d.begin();
                            if(!count(bank.begin(),bank.end(),r)) p.valid=false;
                            if(h==2) break;
                            p.r[h]=r;
                            swap(d[0],d[r]);
                            for(int l=0;l<p.k[h];l++) step();
                        }
                    }
                    int shared=rows[0][0]!=rows[1][0]?0:1+(rows[0][1]==rows[1][1]);
                    for(int e=0;e<(1<<bank.size());e++){
                        subsets++;
                        Wide active=0;
                        for(int k=0;k<int(bank.size());k++) if(e>>k&1) active|=Wide(1)<<bank[k];
                        bool yes=false;
                        for(auto& x:path[0]) if(x.valid) for(auto& y:path[1]) if(y.valid){
                            if(shared && x.k[0]!=y.k[0]) continue;
                            if(shared==2 && x.k[1]!=y.k[1]) continue;
                            int used[4]={-1,-1,-1,-1};
                            bool ok=true;
                            for(auto z:{x,y}) for(int i=0;i<2;i++){
                                int r=z.r[i];
                                if(!(active>>r&1)) continue;
                                if(used[r]>=0 && used[r]!=z.k[i]) ok=false;
                                used[r]=z.k[i];
                            }
                            yes|=ok;
                        }
                        bool pruned=true;
                        if(member(q.good[0],t)){
                            Bound bound(q,t,t);
                            bound.active=active;
                            pruned=!bound.prune();
                        }
                        assert(!yes || !pruned);
                        accept+=yes; loose+=!pruned;
                    }
                    bool prev=false;
                    for(int K=0;K<4;K++){
                        int total=bank.size()==1?4-K:(4-K)*(4-K);
                        probes+=total;
                        bool yes=false;
                        bool hist=member(q.good[0],t);
                        Bound *filter=nullptr;
                        bool ok=false;
                        if(hist){
                            filter=new Bound(q,t,t,K);
                            ok=filter->prune();
                        }
                        for(int offset=0;offset<total;offset++){
                            int f[4]={};
                            f[bank.front()]=offset%(4-K);
                            if(bank.size()==2) f[bank.back()]=offset/(4-K);
                            bool found=false;
                            auto legal=[&](Trajectory& x){
                                if(!x.valid) return false;
                                for(int j:{0,1}) if(x.k[j]<f[x.r[j]] || x.k[j]>f[x.r[j]]+K) return false;
                                return true;
                            };
                            for(auto& a:path[0]) if(legal(a)) for(auto& c:path[1]) if(legal(c)){
                                if(shared>=1 && a.k[0]!=c.k[0]) continue;
                                if(shared>=2 && a.k[1]!=c.k[1]) continue;
                                found=true;
                            }
                            if(found){
                                assert(ok);
                                for(int r:bank) assert((filter->domain[r]>>f[r])&1);
                            }
                            yes|=found;
                        }
                        if(K==0 && hist && !yes && shared==0 && !counter++){
                            cout<<"cross_example "<<dr<<' '<<z<<' '<<t;
                            for(int r:bank) cout<<' '<<r;
                            cout<<endl;
                        }
                        if(K==3) assert(yes==hist && ok==hist);
                        assert(!prev || ok);
                        prev=ok;
                        feasible[K]+=yes;passes[K]+=ok;
                        trials++;
                        delete filter;
                    }
                }
            }
        }
    }
    cout<<"subsets "<<subsets<<' '<<accept<<' '<<loose<<endl;
    cout<<"tolerance "<<n<<' '<<trials<<' '<<probes;
    for(int K=0;K<=3;K++) cout<<' '<<feasible[K]<<' '<<passes[K];
    cout<<endl;
}
int main(){
    tolerance();
    Record rec;
    int n;cin>>n;assert(n==16);
    Phase pos(rec,1),neg(rec,-1);
    Orbit fw(tapeOf(rec,1),ticks),bw(tapeOf(rec,-1),ticks);
    int trials=0;
    for(int i=0;i<n;i++){
        int dr,id,step,lo,w,t,L;cin>>dr>>id>>step>>lo>>w>>t>>L;
        Wire c(83);for(int& x:c) cin>>x;
        vector<Wire> lines(9,Wire(L+1+2*(id/2)));
        for(auto& line:lines) for(int& v:line) cin>>v;
        assert(cin);
        auto pkt=requests(rec,id,lines);
        auto b=(dr==1?pos:neg).membership(lo,w,step);
        Problem q(dr==1?fw:bw,pkt,b);
        Bound ignored(q,t,t);
        for(int r=1;r<=82;r++) if(c[r]==0 || c[r]==82) ignored.active&=~(Wide(1)<<r);
        assert(ignored.prune());
        for(int k:{0,1,11,12,41,82}){
            Bound bound(q,t,t,k);
            assert(bound.prune());
            for(int r=1;r<=82;r++) assert(bound.domain[r]&span(max(0,c[r]-k),min(82-k,c[r])));
            trials++;
        }
    }
    cout<<"trials "<<trials<<" cpu "<<cpu()<<endl;
}
