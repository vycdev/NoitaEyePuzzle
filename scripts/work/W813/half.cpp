// Only the sign of 2*s-p. No ordinal arithmetic, no size-set algorithm.
// Necessary condition on opposite members in circular order at every cut.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Mask=unsigned __int128;
using I=uint64_t;
const int N=82, K=6;
const int64_t P=2147483647;
Mask bit(int k){return Mask(1)<<k;}
int bits(Mask x){return __builtin_popcountll(I(x))+__builtin_popcountll(I(x>>64));}
double cpu(){return double(clock())/CLOCKS_PER_SEC;}
double deadline;
void checkTime(){if(cpu()>=deadline){cerr<<"CPU cap\n";exit(2);}}

struct Sites {
    Mask first,last;
    Sites operator&(const Sites &s)const{return {first&s.first,last&s.last};}
};
bool priority=false;
struct Half {
    int route,n,lo,hi,L,S,G,need,mode,seed;
    vector<vector<int>> ys;
    int word[K],book[N],shift[K],ord[K],actual[K];
    Sites profile[K][N*2],current[K+1][N];
    int cuts[N];
    I power[K+1],tried[K+1],passed[K+1],fail[3],ticks=0;
    I checked=0,digest=0;
    vector<int> tiny;
    void read(){
        char marker;int panels;
        cin>>n>>seed>>marker>>panels>>lo>>hi>>G>>mode;
        assert(marker=='H' && hi<=K && n<=N);
        need=(n-G+1)/2;
        ys.resize(panels);
        for(auto &row:ys){
            int k;cin>>k;
            row.resize(k);
            for(auto &y:row)cin>>y;
        }
        if(mode==1){
            for(int j=0;j<lo;j++)cin>>word[j];
            for(int e=0;e<n;e++)cin>>book[e];
        }
        power[0]=1;
        for(int i=1;i<=hi;i++)power[i]=n*power[i-1];
    }
    void extrema(){
        int H[K][N],T[K][N];
        for(int j=0;j<L;j++)for(int e=0;e<n;e++)H[j][e]=T[j][e]=n-1;
        for(auto &row:ys){
            int64_t s=seed;
            int ysum=0;
            for(int t=0;t<int(row.size());t++){
                s=16807*s%P;
                ysum+=row[t];
                int j=t%L,e=(ysum+t/L*S)%n;
                if(2*s>P)H[j][e]=min(H[j][e],row[t]);
                else T[j][e]=min(T[j][e],n-1-row[t]);
            }
        }
        for(int j=0;j<L;j++)for(int c=0;c<n;c++){
            Sites v{};
            for(int x=0;x<n;x++){
                int e=(c+x)%n;
                if(H[j][e]>=x+1)v.first|=bit(x);
                if(T[j][e]>=n-x)v.last|=bit(x);
            }
            profile[j][c]=v;
        }
    }
    void exclusions(){
        // Reverse bit order. Directly strike disallowed cuts on each
        // observation. Walking by whole blocks supplies drift.
        for(int j=0;j<L;j++)for(int c=0;c<n;c++)
            profile[j][c]={bit(n)-2,bit(n-1)-1};
        for(auto &row:ys){
            int64_t s=seed;
            int b=0,j=0;
            for(int y:row){
                s=(s%127773)*16807-(s/127773)*2836;
                if(s<=0)s+=P;
                b=(b+y)%n;
                if(s>P/2){
                    for(int x=y;x<n;x++)profile[j][(b-x+n)%n].first&=~bit(n-1-x);
                }else{
                    for(int x=0;x<=y;x++)profile[j][(b-x+n)%n].last&=~bit(n-1-x);
                }
                if(++j==L)j=0,b=(b+S)%n;
            }
        }
    }
    int conflict(const Sites& set,int &minCap,int &next,int c)const{
        int u=bits(set.first|set.last);
        if(u<2*need)return 2;
        int a=bits(set.first);
        if(a<need)return 0;
        int b=bits(set.last);
        if(b<need)return 1;
        if(priority){
            int cap=min(u,2*min(a,b));
            if(cap<minCap)minCap=cap,next=c;
        }
        return -1;
    }
    void verifyBook(){
        // Walk the actual group lists after cutting. True copies in
        // each half must survive in the corresponding mask.
        int rot=(S+n-shift[L-1])%n;
        for(int c=0;c<n;c++){
            auto &sites=current[L][(c+n-rot)%n];
            for(int g=0;g<G;g++){
                vector<int> xs;
                for(int x=0;x<n;x++)if(book[(c+x)%n]==g)xs.push_back(x);
                assert(!xs.empty());
                for(int j=0;j<int(xs.size()/2);j++){
                    int a=xs[j],b=xs[xs.size()-1-j];
                    assert(sites.first&bit(route?n-1-a:a));
                    assert(sites.last&bit(route?n-1-b:b));
                    checked+=2;
                }
            }
        }
    }
    void visit(int d,int tight=-1){
        if((++ticks&2047)==0)checkTime();
        if(d==L){
            if(mode==1)verifyBook();
            if(mode==2){
                int ix=0,prev=0;
                for(int j=0;j<L;j++){
                    int h=(shift[j]+S+n-shift[L-1])%n;
                    ix=ix*n+(h+n-prev)%n;
                    prev=h;
                }
                tiny[ix]=1;
            }
            return;
        }
        int j=ord[d];
        for(int z=0;z<(d?n:1);z++){
            int h=(route&&d)?n-1-z:z;
            if(mode==1 && h!=actual[j])continue;
            tried[d+1]++;
            shift[j]=h;
            int reason=-1;
            int minCap=n+1,next=-1;
            if(tight>=0){
                auto x=current[d][tight]&profile[j][n+tight-h];
                reason=conflict(x,minCap,next,tight);
                if(reason>=0){
                    fail[reason]+=power[L-d-1];
                    continue;
                }
                current[d+1][tight]=x;
            }
            if(!route){
                const auto *v=profile[j]+n-h;
                for(int k=0;k<n;k++){
                    int c=cuts[k];
                    if(c==tight)continue;
                    Sites x=current[d][c]&v[c];
                    reason=conflict(x,minCap,next,c);
                    if(reason>=0)break;
                    current[d+1][c]=x;
                }
            }else{
                // Independent direct intersection in incoming coordinates.
                for(int k=0;k<n;k++){
                    int c=cuts[k];
                    if(c==tight)continue;
                    Sites x=profile[j][n+c-h];
                    for(int r=d-1;r>=0;r--)x=x&profile[ord[r]][n+c-shift[ord[r]]];
                    reason=conflict(x,minCap,next,c);
                    if(reason>=0)break;
                    current[d+1][c]=x;
                }
            }
            if(reason>=0){
                fail[reason]+=power[L-d-1];
                continue;
            }
            passed[d+1]++;
            if(d){
                I v=1+S;
                for(int i=0;i<=d;i++){
                    int k=ord[route&&i<2?1-i:i],root=ord[route?1:0];
                    v=v*83+(shift[k]+n-shift[root])%n+1;
                }
                digest+=v*v*v;
            }
            visit(d+1,next);
        }
    }
    void runSum(){
        checkTime();
        if(route)exclusions();else extrema();
        int scores[K]{};
        for(int i=0;i<L;i++){
            ord[i]=i;
            for(int c=0;c<n;c++){
                auto a=profile[i][c];
                profile[i][n+c]=a;
                scores[i]+=bits(a.first)+bits(a.last);
            }
        }
        stable_sort(ord,ord+L,[&](int a,int b){return scores[a]<scores[b];});
        if(route&&L>1)swap(ord[0],ord[1]);
        if(mode==1){
            partial_sum(word,word+L,actual);
            int off=actual[ord[0]]%n;
            for(int i=0;i<L;i++)actual[i]=(actual[i]+n-off)%n;
        }
        auto strength=[&](int c){
            Sites a=profile[ord[0]][c];
            return min({bits(a.first|a.last),bits(a.first)*2,bits(a.last)*2});
        };
        for(int c=0;c<n;c++){
            cuts[c]=route?n-1-c:c;
            current[0][c]={bit(n)-1,bit(n)-1};
        }
        stable_sort(cuts,cuts+n,[&](int a,int b){return strength(a)<strength(b);});
        visit(0);
    }
    void run(){
        read();
        for(L=lo;L<=hi;L++){
            fill(tried,tried+K+1,0);fill(passed,passed+K+1,0);fill(fail,fail+3,0);
            digest=0;
            if(mode==2)tiny.assign(power[L],0);
            if(mode==1){
                S=accumulate(word,word+L,0)%n;
                runSum();assert(passed[L]==1);
            }else{
                for(S=0;S<n;S++)runSum();
                assert(accumulate(fail,fail+3,passed[L])==power[L]);
            }
            cout<<L<<' '<<checked<<' '<<digest<<' '<<passed[L];
            for(auto x:fail)cout<<' '<<x;
            for(auto v:{tried,passed})for(int i=1;i<=L;i++)cout<<' '<<v[i];
            cout<<'\n';
            if(mode==2){
                for(auto x:tiny)cout<<x<<' ';
                cout<<'\n';
            }
        }
        cout<<"end "<<ticks<<'\n';
    }
};
int main(int argc,char **argv){
    assert(argc==3||argc==4);
    priority=argc==4;
    deadline=stod(argv[2]);
    ios::sync_with_stdio(false);cin.tie(nullptr);
    while(cin>>ws && !cin.eof()){
        double start=cpu();
        Half x{};
        x.route=stoi(argv[1]);
        x.run();
        cout<<"cpu "<<cpu()-start<<'\n'<<flush;
    }
}
