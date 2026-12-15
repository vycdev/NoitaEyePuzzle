// W813. Compile as C++17. Two paths, forward nested arcs (0) and
// complementary cyclic gaps (1). No division in the search over shifts.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
#include <set>
#include <tuple>
#include <stdexcept>
using namespace std;
using U = unsigned __int128;
using I = uint64_t;
const int N=82, K=13;
const int64_t P=2147483647;
using Row=array<U,N>;
inline int sizeMax(U x) {
    auto h=I(x>>64);
    return h ? 128-__builtin_clzll(h) : 64-__builtin_clzll(I(x));
}
inline U bit(int i){return U(1)<<i;}
inline int countBits(U x){return __builtin_popcountll(I(x))+__builtin_popcountll(I(x>>64));}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}
double deadline;
void checkTime(){if(cpu()>=deadline)throw runtime_error("CPU cap");}

struct Point {
    int t,y,c; // clock, rank, panel cumulative rank
    array<int8_t,N> q{},upper{};
};
struct Stats {
    I one=0,pairs=0,badPair=0,dead=0,cut1=0,cut2=0,cutUnion=0,leaf=0,fit=0;
    I hash=0,tries[K+1]{},kept[K+1]{}, failDepth[K+1]{};
    int hiSingle=0,loSingle=N+1,hiPair=0,loPair=N+1;
    int firstSum=-1,firstI=-1,firstJ=-1,firstD=-1;
    void record(int s,int i,int j,int d,int score,bool ok){
        if(!ok && firstSum<0)firstSum=s,firstI=i,firstJ=j,firstD=d;
        if(j<0){
            one+=!ok;
            hiSingle=max(hiSingle,score);loSingle=min(loSingle,score);
        }else{
            pairs++;badPair+=!ok;
            hiPair=max(hiPair,score);loPair=min(loPair,score);
        }
    }
    void dump(int L){
        cout<<L<<' '<<one<<' '<<pairs<<' '<<badPair<<' '<<dead<<' '<<cut1<<' '<<cut2<<' '
            <<cutUnion<<' '<<leaf<<' '<<fit<<' '<<hash<<' '<<loSingle<<' '<<hiSingle<<' '
            <<loPair<<' '<<hiPair<<' '<<firstSum<<' '<<firstI<<' '<<firstJ<<' '<<firstD;
        for(auto v:{tries,kept,failDepth})
            for(int j=1;j<=L;++j)cout<<' '<<v[j];
        cout<<'\n';
    }
};
// Full cover test. Active only at surviving leaves. For tiny comparisons
// produce all attainable totals, not just the first permitted one.
struct Solver {
    int route,n,lo,hi,limit,mode,L,S;
    char samp;
    int64_t stop;
    I power[K+1];
    U all,unit,weight[N+1];
    int approx[N+1];
    vector<vector<int>> ys;
    vector<Point> p;
    vector<U> self,edge;
    vector<int> block[K][N];
    Row singles[K],stackMask[K+1];
    vector<Row> pairTable[K][K];  // relative shift d, endpoint in lower phase
    bool ok[K][K][N];
    int h[K],order[K];
    int w[K],book[N];
    Stats stat;
    I nodes=0;
    int truthForced=0;
    vector<int> tiny;
    void read(){
        int panels;
        cin>>n>>stop>>samp>>panels>>lo>>hi>>limit>>mode;
        assert(cin && n<=N && 1<=lo && lo<=hi && hi<=K);
        ys.resize(panels);
        for(auto &r:ys){
            int k;cin>>k;
            r.resize(k);
            for(auto &y:r)cin>>y;
        }
        if(mode==1){
            for(int i=0;i<lo;i++)cin>>w[i];
            for(int i=0;i<n;i++)cin>>book[i];
        }
        all=bit(n)-1;
        unit=1;power[0]=1;
        for(int m=1;m<=n;m++)
            unit*=m/gcd(m,int(unit%m));
        for(int m=1;m<=n;m++){
            weight[m]=unit/m;
            approx[m]=1000000/m;
        }
        for(int j=1;j<=min(hi,10);j++)power[j]=power[j-1]*n;
        for(int i=0;i<hi;i++)for(int j=i+1;j<hi;j++)pairTable[i][j].resize(n);
    }
    // Path 0. Check pairs of lengths, augmented with (0,0),(n-1,m-1).
    void nested(){
        set<tuple<int,int,int>> distinct;
        for(auto &r:ys){
            int c=0;
            int64_t s=stop;
            for(int t=0;t<int(r.size());++t){
                c=(c+r[t])%n;
                s=s*16807%P;
                if(!distinct.emplace(t,r[t],c).second)continue;
                Point a{t,r[t],c};
                U mask=0;
                for(int m=1;m<=n;m++){
                    int R=((m-1)*s+P/2)/P,F=m*s/P;
                    int q=a.q[m-1]=samp=='R'?R:samp=='F'?F:min(R,F);
                    int hi=a.upper[m-1]=samp=='R'?R:samp=='F'?F:max(R,F);
                    if(q<=a.y && m-1-hi<=n-1-a.y)mask|=bit(m-1);
                }
                p.push_back(a); self.push_back(mask);
            }
        }
        int k=p.size();
        edge.resize(k*k);
        for(int i=0;i<k;i++)for(int j=0;j<i;j++){
            auto &a=p[i],&b=p[j];
            int dy=a.y-b.y;
            U mask=0;
            for(int m=0;m<n;m++){
                if(a.upper[m]-b.q[m]>=min(0,dy) && a.q[m]-b.upper[m]<=max(0,dy))mask|=bit(m);
            }
            edge[i*k+j]=edge[j*k+i]=mask;
        }
    }
    // Path 1. Keep all visits, even identical openings. In the gap from
    // b+1 to a, length n-1-y, we must see m-1-q. Reflect the generator
    // fraction instead of subtracting q. No ties or integral F boundaries.
    void gaps(){
        for(auto r=ys.rbegin();r!=ys.rend();++r){
            int64_t s=stop;
            int walked=0;
            for(int t=0;t<int(r->size());t++){
                int y=r->at(t);
                walked+=y;
                s=(s%127773)*16807-(s/127773)*2836;
                if(s<0)s+=P;
                Point a{t,n-1-y,walked%n};
                U mask=0;
                for(int j=n-1;j>=0;--j){
                    int r=((P-s)*j*2+P)/(2*P),f=(P-s)*(j+1)/P;
                    if(samp=='R')f=r;
                    if(samp=='F')r=f;
                    a.q[j]=min(r,f);
                    a.upper[j]=max(r,f);
                    mask=(mask<<1)|(a.q[j]<=n-y-1 && j-a.upper[j]<=y);
                }
                p.push_back(a);self.push_back(mask);
            }
        }
        int k=p.size();
        edge.resize(k*k);
        for(int i=0;i<k;++i)for(int j=i+1;j<k;++j){
            const auto &a=p[p[i].y<p[j].y?i:j];
            const auto &b=p[p[i].y<p[j].y?j:i];
            U yes=0;
            for(int m=n-1;m>=0;--m){
                int holesA=a.y-a.upper[m],holesB=b.y-b.q[m];
                yes=(yes<<1)|((a.q[m]<=b.upper[m]) & (holesA<=holesB));
            }
            edge[i*k+j]=edge[j*k+i]=yes;
        }
    }
    // Sum reciprocals exactly on path 1. On path 0 use floors, falling
    // back to exact arithmetic within n parts per million of the cutoff.
    bool bound(const Row &r, int *score=nullptr)const{
        if(!route){
            int sum=0;
            for(int e=0;e<n;e++)sum+=approx[sizeMax(r[e])];
            if(!score && sum>limit*1000000)return false;
            if(!score && sum+n<=limit*1000000)return true;
        }
        U z=0;
        for(int e=0;e<n;e++)z+=weight[sizeMax(r[e])];
        if(score)*score=int((z+unit-1)/unit);
        return z<=unit*limit;
    }
    void assignPhases(){
        for(int i=0;i<L;i++)for(int e=0;e<n;e++)block[i][e].clear();
        // Alternative path uses a running base per clock, incremented
        // only at the start of a new block.
        int last=-1,phase=-1,drift=0;
        for(int k=0;k<int(p.size());k++){
            auto a=p[k];
            if(!route)block[a.t%L][(a.c+a.t/L*S)%n].push_back(k);
            else{
                if(a.t==0)phase=drift=0;
                else{
                    assert(a.t==last+1);
                    if(++phase==L)phase=0,drift=(drift+S)%n;
                }
                block[phase][(a.c+drift)%n].push_back(k);
                last=a.t;
            }
        }
    }
    U intra(const vector<int>& v)const{
        U z=all;
        for(auto i:v)z&=self[i];
        for(auto i:v)for(auto j:v)if(i<j)z&=edge[i*p.size()+j];
        return z;
    }
    void pairForward(int i,int j){
        for(int d=0;d<n;d++){
            Row &row=pairTable[i][j][d];
            int u=(n-d)%n;
            for(int e=0;e<n;e++){
                U z=singles[i][e]&singles[j][u];
                if(z!=1)for(int a:block[i][e])for(int b:block[j][u])z&=edge[a*p.size()+b];
                row[e]=z;
                if(++u==n)u=0;
            }
        }
    }
    void pairReverse(int i,int j){
        // Scatter all crossed observations to the unique shift that
        // puts them at the same endpoint. Equal visits have separate IDs.
        auto &rows=pairTable[i][j];
        for(int u=0;u<n;u++)for(int e=0;e<n;e++){
            int d=e-u+(e<u?n:0);
            rows[d][e]=singles[j][u]&singles[i][e];
        }
        for(int u=0;u<n;u++)for(int a:block[j][u]){
            const U *adj=&edge[a*p.size()];
            for(int e=0;e<n;e++){
                int d=e-u+(e<u?n:0);
                for(int b:block[i][e])rows[d][e]&=adj[b];
            }
        }
    }
    // Ordered digest of all single- and two-phase size sets, including
    // allowed shifts. Diagnostic only: each path makes its own decisions.
    void digest(const Row &r){
        I x=0,y=0;
        for(int e=0;e<n;e++){
            x=x*1000003+I(r[e]);y=y*65537+I(r[e]>>64);
        }
        stat.hash=stat.hash*1000033+x+10007*y;
    }
    bool prepare(){
        assignPhases();
        bool alive=true;
        for(int i=0;i<L;i++){
            for(int e=0;e<n;e++)singles[i][e]=intra(block[i][e]);
            digest(singles[i]);
            int score;
            bool b=bound(singles[i],&score);
            stat.record(S,i,-1,0,score,b);
            alive&=b;
        }
        bool possible=true;
        for(int i=0;i<L;i++)for(int j=i+1;j<L;j++){
            if(!route)pairForward(i,j);else pairReverse(i,j);
            bool any=false;
            for(int d=0;d<n;d++){
                auto &r=pairTable[i][j][d];
                digest(r);
                int score;
                bool b=bound(r,&score);
                stat.record(S,i,j,d,score,b);
                ok[i][j][d]=ok[j][i][(n-d)%n]=b;
                any|=b;
            }
            possible&=any;
        }
        if(!alive)stat.cut1+=power[L-1];
        else if(!possible)stat.dead++,stat.cut2+=power[L-1];
        return alive && possible;
    }
    // Full words only. A partition is anonymous. A group must pass
    // every visit ending at every one of its members.
    struct Visit{U arc;int id;};
    vector<Visit> visits[N];
    vector<U> groups[N];
    vector<U> chosen;
    unsigned totals=0;
    void tick(){if((++nodes&16383)==0)checkTime();}
    bool valid(U group){
        int m=countBits(group);
        for(int e=0;e<n;e++)if(group&bit(e)){
            for(auto a:visits[e]){
                int q=countBits(group&a.arc);
                if(q<p[a.id].q[m-1]||q>p[a.id].upper[m-1])return false;
            }
        }
        return true;
    }
    void grow(U in,U may,int m){
        tick();
        int need=m-countBits(in);
        if(need>countBits(may))return;
        if(!need){
            if(valid(in))for(int e=0;e<n;e++)if(in&bit(e))groups[e].push_back(in);
            return;
        }
        for(int e=0;e<n;e++)if(in&bit(e))for(auto a:visits[e]){
            int diff=p[a.id].q[m-1]-countBits(in&a.arc);
            int upper=p[a.id].upper[m-1]-countBits(in&a.arc);
            if(upper<0||diff>need||diff>countBits(may&a.arc)||need-upper>countBits(may&~a.arc))return;
        }
        int e=route?sizeMax(may)-1:sizeMax(may&(-may))-1;
        grow(in|bit(e),may^bit(e),m);
        grow(in,may^bit(e),m);
    }
    void cover(U rem,int depth){
        tick();
        if(!rem){
            if(mode==2||depth==27||depth==30||depth==37){
                U seen=0;
                for(auto g:chosen){assert(!(seen&g)&&valid(g));seen|=g;}
                assert(seen==all);
                totals|=1u<<(mode==2?depth:0);
            }
            return;
        }
        if(depth>=limit)return;
        int e=sizeMax(rem)-1;
        if(!route){
            for(int j=0;j<n;j++)
                if((rem&bit(j)) && groups[j].size()<groups[e].size())e=j;
        }
        for(U g:groups[e])if((rem&g)==g){
            chosen.push_back(g);
            cover(rem^g,depth+1);
            chosen.pop_back();
            if(totals && mode!=2)return;
        }
    }
    #include "positive.h"
    void leaf(const Row& r){
        stat.leaf++;
        for(int e=0;e<n;e++)visits[e].clear(),groups[e].clear();
        for(int i=0;i<L;i++)for(int e=0;e<n;e++)for(int id:block[i][e]){
            int b=(e+h[i])%n;
            U arc=0;
            for(int x=1;x<=p[id].y;x++)arc|=bit((b+n+(route?x:-x))%n);
            visits[b].push_back({arc,id});
        }
        if(mode==3 || mode==4){positive(r);return;}
        for(int m=1;m<=n-(mode==2?1:27)+1;m++){
            U may=0;
            for(int e=0;e<n;e++)if(r[e]&bit(m-1))may|=bit(e);
            grow(0,may,m);
        }
        totals=0;
        cover(all,0);
        stat.fit+=totals!=0;
        if(mode==2){
            int index=0,prev=0;
            for(int j=0;j<L;j++){
                index=index*n+(h[j]+n-prev)%n;
                prev=h[j];
            }
            tiny[index]=totals;
        }
    }
    void direct(int depth){
        tick();
        if(depth==L){leaf(stackMask[L]);return;}
        int j=order[depth];
        for(int z=0;z<n;z++){
            bool compatible=true;
            for(int i=0;i<depth;i++){
                int k=order[i];
                if(!ok[k][j][(z+n-h[k])%n]){compatible=false;break;}
            }
            I count=power[L-depth-1];
            if(!compatible){stat.cut2+=count;continue;}
            h[j]=z;
            stat.tries[depth+1]++;
            auto &dst=stackMask[depth+1];
            // Every pair of points is either already in the old
            // union or belongs to one of the new pair intersections.
            for(int i=0;i<depth;i++){
                int k=order[i],u=min(k,j),v=max(k,j);
                const Row &row=pairTable[u][v][(h[v]+n-h[u])%n];
                int x=(n-h[u])%n;
                const Row &src=stackMask[i?depth+1:depth];
                for(int e=0;e<n;e++){
                    dst[e]=src[e]&row[x];
                    if(++x==n)x=0;
                }
            }
            if(!bound(dst)){
                stat.failDepth[depth+1]+=count;stat.cutUnion+=count;
                continue;
            }
            stat.kept[depth+1]++;
            direct(depth+1);
        }
    }
    // Alternate route never rotates a pair table during the join.
    // Rebuild local sets by adding the new gap observations themselves.
    void reverseJoin(int j){
        tick();
        if(j==L-1){leaf(stackMask[L]);return;}
        for(int proposed=n-1;proposed>=0;--proposed){
            h[j]=proposed;
            bool failed=!ok[j][L-1][(S-proposed+n)%n];
            for(int i=0;i<j&&!failed;i++)failed=!ok[i][j][(proposed+n-h[i])%n];
            I count=power[L-2-j];
            if(failed){stat.cut2+=count;continue;}
            stat.tries[j+2]++;
            Row &dest=stackMask[j+2];
            for(int u=0;u<n;u++){
                int e=(u+proposed)%n;
                U z=stackMask[j+1][e]&singles[j][u];
                if(z!=1)for(int a:block[j][u]){
                    auto adj=&edge[a*p.size()];
                    for(int i=-1;i<j && z!=1;i++){
                        int k=i<0?L-1:i;
                        for(int b:block[k][(e+n-h[k])%n])z&=adj[b];
                    }
                }
                dest[e]=z;
            }
            if(!bound(dest)){
                stat.cutUnion+=count;stat.failDepth[j+2]+=count;
                continue;
            }
            stat.kept[j+2]++;
            reverseJoin(j+1);
        }
    }
    void search(){
        h[L-1]=S;
        for(int e=0;e<n;e++)stackMask[1][(e+S)%n]=singles[L-1][e];
        stat.tries[1]++;stat.kept[1]++;
        if(route){reverseJoin(0);return;}
        order[0]=L-1;
        for(int j=1;j<L;j++)order[j]=L-1-j;
        direct(1);
    }
    void supplied(){
        Row r;
        for(int e=0;e<n;e++){
            int b=book[e],m=count(book,book+n,b);
            U z=all;
            vector<int> v;
            for(int i=0;i<L;i++){
                int u=(e+n-h[i])%n;
                auto &ids=block[i][u];
                v.insert(v.end(),ids.begin(),ids.end());
                for(int a:ids){
                    int q=0;
                    for(int j=1;j<=p[a].y;j++)q+=book[(e+n+(route?j:-j))%n]==b;
                    assert(q>=p[a].q[m-1] && q<=p[a].upper[m-1]);
                }
                z&=singles[i][u];
                for(int j=0;j<i;j++){
                    int d=(h[i]+n-h[j])%n;
                    assert(ok[j][i][d]);
                    z&=pairTable[j][i][d][(e+n-h[j])%n];
                }
            }
            assert(intra(v)==z && (z&bit(m-1)));
            r[e]=z;
            truthForced+=z==1;
        }
        int sc;
        assert(bound(r,&sc)&&sc<=limit);
        digest(r);
        cout<<sc<<' '<<truthForced<<' '<<stat.badPair<<' '<<stat.pairs<<' '<<stat.hash<<'\n';
    }
    void run(){
        read();
        assert(hi<=10 || mode==1); if(route)gaps();else nested();
        for(L=lo;L<=hi;L++){
            stat=Stats{};
            if(mode==1){
                S=0;
                for(int i=0;i<L;i++)h[i]=S=(S+w[i])%n;
                bool feasible=prepare();
                assert(S && feasible);
                supplied();
                break;
            }
            if(mode==2)tiny.assign(power[L],0);
            for(S=0;S<n;S++){
                checkTime();
                if(prepare())search();
            }
            assert(stat.cut1+stat.cut2+stat.cutUnion+stat.leaf==power[L]);
            stat.dump(L);
            if(mode==2){
                for(int x:tiny)cout<<x<<' ';
                cout<<'\n';
            }
        }
        cout<<"end "<<nodes<<'\n'<<flush;
    }
};
#ifndef W813_LIBRARY
int main(int argc,char **argv){
    assert(argc==3);
    deadline=stod(argv[2]);
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    try{
        while(cin>>ws && !cin.eof()){
            double start=cpu();
            Solver x{};
            x.route=stoi(argv[1]);
            x.run();
            cout<<"cpu "<<cpu()-start<<'\n'<<flush;
        }
    }catch(const runtime_error &e){
        cerr<<e.what()<<'\n';return 2;
    }
}
#endif
