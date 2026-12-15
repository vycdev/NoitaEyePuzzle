// W801 delays. Compile using build.sh phase. One process, two timed passes.
// Counts and identities of every edge compared in RAM, no saved edge lists.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using U = __uint128_t;
constexpr U one=1;
constexpr int N=82,H=136;
constexpr long P=2147483647;
using Deck=array<int,N>;
using Wide=array<U,N>;
using Matrix=vector<vector<int>>;
int low(U m){return uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));}
int countBits(U m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
double now(){return double(clock())/CLOCKS_PER_SEC;}
long state(int draws){
    long x=234899046,base=16807;
    while(draws){if(draws&1)x=x*base%P;draws/=2;base=base*base%P;}
    return x;
}
struct Clock {
    vector<Wide> m[2];
    explicit Clock(int end,bool reverse){
        for(auto& c:m)c.resize(end);
        vector<long> values(end+82);
        values[0]=234899046;
        for(int i=1;i<int(values.size());i++)values[i]=16807*values[i-1]%P;
        for(int start=0;start<end;start++){
            Deck q,qi;
            if(!reverse){
                iota(q.begin(),q.end(),0);
                for(int i=81;i>=1;i--){
                    int j=(i*values[start+82-i]+P/2)/P;
                    swap(q[i],q[j]);
                }
                for(int i=0;i<N;i++)qi[q[i]]=i;
                // Mask of all entries strictly lower in the order.
                for(int d:{0,1}){
                    const Deck& row=d?qi:q;
                    U after=0;
                    for(int i=N-1;i>=0;i--){
                        int x=row[i];
                        m[d][start][x]=after;
                        after|=one<<x;
                    }
                }
            }else{
                // Undo the swaps upwards, stepping backwards from draw 81.
                iota(qi.begin(),qi.end(),0);
                long s=state(start+81);
                for(int i=1;i<=81;i++){
                    long v=s*i;
                    int j=v/P+(2*(v%P)>P);
                    swap(qi[i],qi[j]);
                    s=1407677000L*s%P;
                }
                assert(s==state(start));
                for(int i=0;i<N;i++)q[qi[i]]=i;
                // Independent mask of earlier ranks from position comparisons.
                for(int d:{0,1}){
                    const Deck& pos=d?q:qi;
                    for(int x=0;x<N;x++){
                        U before=0;
                        for(int y=0;y<N;y++)if(pos[y]<pos[x])before|=one<<y;
                        m[d][start][x]=before;
                    }
                }
            }
        }
    }
};
#ifndef W801_CLOCK_ONLY
struct Event {int t,y;};
struct Trace {
    int stop;
    vector<Event> e;
    vector<U> aux;
    explicit Trace(const Matrix& rows,int origin,bool reverse):stop(origin){
        if(!reverse){
            array<Wide,H> recent;
            for(auto& a:recent)a.fill(~U(0));
            for(auto& z:rows){
                Deck last;
                last.fill(-1);
                for(int t=0;t<int(z.size());t++){
                    int y=z[t];
                    U fresh=0;
                    for(int x=0;x<N;x++)if(last[x]>last[y])fresh|=one<<x;
                    recent[t][y]&=fresh;
                    last[y]=t;
                }
            }
            for(int t=0;t<H;t++)for(int y=0;y<N;y++)if(recent[t][y]!=~U(0)){
                e.push_back({t,y});
                aux.push_back(recent[t][y]);
            }
        }else{
            // Vertices eligible to precede y must occur since the last y.
            for(auto& z:rows)for(int t=int(z.size())-1;t>=0;t--){
                int y=z[t];
                U between=0;
                for(int k=t-1;k>=0 && z[k]!=y;k--)between|=one<<z[k];
                e.push_back({t,y});
                aux.push_back(~between);
            }
        }
    }
    template<bool check>
    void graph(const Wide* start,int stride,vector<uint16_t>& out)const{
        Wide a;
        a.fill(check?0:((one<<N)-1));
        for(size_t i=0;i<e.size();i++){
            int t=e[i].t,y=e[i].y;
            U info=start[t*stride][y];
            if constexpr(check)a[y]|=info&aux[i];
            else a[y]&=info|aux[i];
        }
        // Two directions of the same pair test, opposite traversal.
        if constexpr(check){
            for(int y=1;y<N;y++)for(U bits=(~a[y])&((one<<y)-1);bits;bits&=bits-1){
                int x=low(bits);
                if(!(a[x]>>y&1))out.push_back(y*N+x);
            }
        }else{
            for(int x=0;x<N-1;x++)for(U bits=a[x]&(~U(0)<<(x+1));bits;bits&=bits-1){
                int y=low(bits);
                if(a[y]>>x&1)out.push_back(y*N+x);
            }
            sort(out.begin(),out.end());
        }
    }
};
struct Summary {
    long long cases=0,pairs=0,residual=0;
    int peak=0,incident=0;
    void add(const vector<uint16_t>& edges,int j,int h,int d,int dir){
        cases++;pairs+=edges.size();
        U support=0;
        for(int a:edges)support|=(one<<(a/N))|(one<<(a%N));
        int width=countBits(support);
        peak=max(peak,int(edges.size()));
        incident=max(incident,width);
        if(edges.size()>=45 && width>=46){
            residual++;
            cout<<"RES "<<j<<" "<<h<<" "<<d<<" "<<dir<<" "<<edges.size()<<" "<<width<<"\n";
        }
    }
};
#ifndef W801_PRIVATE
int main(){
    int mode,delay,hi,traces;
    double cap;
    cin>>mode>>delay>>hi>>traces>>cap;
    vector<Matrix> raw;
    vector<int> origin;
    for(int idx=0;idx<traces;idx++){
        int st,m;
        cin>>st>>m;
        raw.emplace_back(m);origin.push_back(st);
        for(auto& row:raw.back()){
            int len;
            cin>>len;assert(len<=H);
            row.resize(len);
            for(int& y:row){cin>>y;assert(y>=0&&y<82);}
        }
    }
    assert(cin);
    double cpu[2]={},init[2]={};
    vector<Trace> data[2];
    vector<Clock> tables;
    for(int route:{0,1}){
        double t=now();
        tables.emplace_back(83+delay+(H-1)*(81+hi),route);
        for(int idx=0;idx<traces;idx++)data[route].emplace_back(raw[idx],origin[idx],route);
        init[route]=cpu[route]=now()-t;
        if(route)for(int d:{0,1})for(size_t s=0;s<tables[0].m[d].size();s++)
            for(int x=0;x<N;x++)assert(tables[0].m[d][s][x]==(((one<<N)-1)^(one<<x)^tables[1].m[d][s][x]));
    }
    cout<<"INIT "<<init[0]<<" "<<init[1]<<endl;
    vector<Summary> stats(traces*2);
    vector<uint16_t> flat,edges;
    for(int j=0;j<=hi;j++){
        flat.clear();
        // One independent comparison block at a time. Check cap even
        // inside a block. Discard its unpaired part if interrupted.
        for(int route:{0,1}){
            double t=now();
            long long done=0;
            size_t index=0;
            for(int d=0;d<=delay;d++)for(int idx=0;idx<traces;idx++){
                if(d==delay && origin[idx]!=82)continue;
                for(int dir:{0,1}){
                    auto& trace=data[route][idx];
                    auto ptr=tables[route].m[dir].data()+trace.stop+d;
                    edges.clear();
                    if(route)trace.graph<true>(ptr,81+j,edges);
                    else trace.graph<false>(ptr,81+j,edges);
                    if(route){
                        assert(index<flat.size() && flat[index++]==edges.size());
                        for(auto e:edges)assert(flat[index++]==e);
                        if(mode==0)stats[2*idx+dir].add(edges,j,idx,d,dir);
                        if(mode==1){
                            cout<<"E "<<idx<<" "<<dir<<" "<<j<<" "<<d;
                            for(auto e:edges)cout<<" "<<e;
                            cout<<"\n";
                        }
                    }else{
                        flat.push_back(edges.size());
                        flat.insert(flat.end(),edges.begin(),edges.end());
                    }
                    done++;
                    if(!(done%4096) && cpu[route]+now()-t>cap-1){
                        cout<<"CAP "<<route<<" "<<j<<" "<<done<<endl;
                        return 0;
                    }
                }
            }
            if(route)assert(index==flat.size());
            double dt=now()-t;
            cpu[route]+=dt;
            cout<<"TIME "<<route<<" "<<j<<" "<<done<<" "<<dt<<" "<<cpu[route]<<endl;
        }
    }
    for(int i=0;i<int(stats.size());i++){
        auto& s=stats[i];
        cout<<"S "<<i<<" "<<s.cases<<" "<<s.pairs<<" "<<s.peak<<" "<<s.incident<<" "<<s.residual<<"\n";
    }
    cout<<"END "<<cpu[0]<<" "<<cpu[1]<<endl;
}
#endif
#endif
