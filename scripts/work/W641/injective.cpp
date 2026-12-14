// X only, physical wire excludes the predecessor. Aggregate counts and costs.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using Row=vector<int>;
using Bits=unsigned __int128;
constexpr int M=83,N=M*M,INF=999;
constexpr Bits ONE=1,ALL=(ONE<<83)-2;
int n;
Row w,S;
bool good[M];
int tapA[140],tapB[140];
struct Node {int d=INF; Bits bumps=0;};
Node cost[2][N];
Row layers[140];
int rev[2][N];

int distance(Bits& fixed){
    for(auto& row:layers) row.clear();
    constexpr int start=66*84;
    layers[0].push_back(start);
    cost[0][start]={0,ALL};
    for(int t=0;t<n;t++){
        int y=w[t],last=t?w[t-1]:66;
        Bits delta=ONE<<((y+83-last)%83);
        for(int state:layers[t]){
            auto &a=cost[t&1][state];
            int p=state/M,q=state%M;
            int base=52*M-tapA[t]*p-tapB[t]*q;
            for(int e=0;e<=1;e++){
                int x=(base+(e?last:y))%M;
                if(!good[x]) continue;
                int next=q*M+x;
                auto& b=cost[1-t%2][next];
                if(b.d==INF) layers[t+1].push_back(next);
                b.d=min(b.d,a.d+e);
                b.bumps|=e?(a.bumps&delta):a.bumps;
            }
            a=Node{};
        }
    }
    fixed=0;
    int optimum=INF;
    for(int state:layers[n]){
        auto& z=cost[n&1][state];
        optimum=min(optimum,z.d);
        fixed|=z.bumps;
        z=Node{};
    }
    // Independent suffix costs on the reachable support, no predecessor list.
    for(int t=n;t>=0;t--){
        for(int s:layers[t]){
            int d=INF;
            if(t==n) d=0;
            else{
                int prev=t?w[t-1]:66;
                int shift=(tapA[t]*(s/M)+tapB[t]*(s%M))%M;
                int direct=(w[t]-shift+M)%M,repair=(prev-shift+M)%M;
                if(good[direct]) d=rev[(t+1)&1][s%M*M+direct];
                if(good[repair]) d=min(d,1+rev[(t+1)&1][s%M*M+repair]);
            }
            rev[t&1][s]=d;
        }
    }
    assert(optimum==rev[0][start]);
    return optimum;
}

// Fixed displacement replay: follow direct rank until first possible collision.
// Memo for failed states is unnecessary for these sparse checks.
bool fixed_ok(int t,int p,int q,int d){
    for(;t<n;t++){
        int prev=t?w[t-1]:66;
        int offset=(tapA[t]*p+tapB[t]*q)%M;
        if((prev+d)%M==w[t]){
            int coll=(prev+M-offset)%M;
            if(good[coll] && fixed_ok(t+1,q,coll,d)) return true;
        }
        int x=(w[t]+M-offset)%M;
        if(!good[x]) return false;
        p=q;q=x;
    }
    return true;
}

int reversible(){
    int p=66,q=66;
    for(int t=0;t<n;t++){
        int prev=t?w[t-1]:66;
        int offset=(tapA[t]*p+tapB[t]*q)%M;
        int ordinary=(w[t]+M-offset)%M;
        int take=good[ordinary]?ordinary:(prev+M-offset)%M;
        int natural=-1,collision=-1;
        for(int x:S){
            int r=(x+offset)%M;
            if(r==w[t]) natural=x;
            if(r==prev) collision=x;
        }
        assert((good[take]?take:-1)==(natural>=0?natural:collision));
        if(!good[take]) return t;
        p=q;q=take;
    }
    return n;
}

int main(){
    int size,full;
    while(cin>>size>>n>>full) {
        S.resize(size); w.resize(n);
        fill(good,good+M,false);
        for(int& x:S){cin>>x;good[x]=true;}
        for(int& y:w) cin>>y;
        string a="CORPUSHERMETICUM",b="HERMETICMUSEUM";
        for(int sw=0;sw<2;sw++,swap(a,b)){
            for(int i=0;i<(int)a.size();i++) for(int h:{1,-1})
            for(int j=0;j<(int)b.size();j++) for(int k:{1,-1}){
                for(int t=0;t<n;t++){
                    tapA[t]=a[(i+2240+h*t)%a.size()]-64;
                    tapB[t]=b[(j+2240+k*t)%b.size()]-64;
                }
                Bits fixed;
                int d=distance(fixed);
                for(int z=1;z<=82;z++) assert(fixed_ok(0,66,66,z)==bool(fixed&(ONE<<z)));
                cout<<d<<' '<<reversible()<<' '<<(unsigned long long)(fixed>>64)<<' '
                    <<(unsigned long long)fixed<<'\n';
                if(!full) goto stop;
            }
        }
        stop: ;
    }
}
