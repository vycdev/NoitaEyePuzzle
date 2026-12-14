// Enumerate exactly the non-singleton pools locally compatible with a common clock.
// Input n T number_of_visits, then b y t. stdout lists pools (entries only).
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <vector>
#include <cstdint>
using namespace std;
using Mask = __uint128_t;
inline Mask bit(int b){return Mask(1)<<b;}
inline int count(Mask p){return __builtin_popcountll(p)+__builtin_popcountll(p>>64);}
inline int first(Mask p){return uint64_t(p)?__builtin_ctzll(p):64+__builtin_ctzll(p>>64);}
struct Visit{int b,y,t; Mask prefix;};
struct Test{Mask plus,minus;};
vector<Visit> vis[256];
vector<Test> eqs[84][84];
vector<Test> live;
Mask adj[84];
int n,T,N;
long long nodes[84];
int path[84];
void enumerate(int len, Mask selected, Mask left){
    nodes[len]++;
    while(left){
        int b=first(left); left^=bit(b); path[len]=b;
        Mask now=selected|bit(b),more=left&adj[b];
        size_t old=live.size();
        for(int i=0;i<len;i++){
            auto &extra=eqs[path[i]][b];
            live.insert(live.end(),extra.begin(),extra.end());
        }
        bool match=true,extend=true;
        for(auto &e:live){
            int d=count(now&e.plus)-count(now&e.minus);
            if(!d) continue;
            match=false;
            if(d > count(more&e.minus) || -d > count(more&e.plus)){
                extend=false;break;
            }
        }
        if(match && len){
            for(int i=0;i<=len;i++) printf("%d%c",path[i],i==len?'\n':' ');
        }
        if(extend && more) enumerate(len+1,now,more);
        live.resize(old);
    }
}
int main(){
    if(scanf("%d%d%d",&n,&T,&N)!=3) return 1;
    assert(n<=82 && T<=256);
    for(int i=0;i<N;i++){
        int b,y,t; int ok=scanf("%d%d%d",&b,&y,&t); assert(ok==3);
        Mask p=0;
        for(int j=1;j<=y;j++) p|=bit((b+n-j)%n);
        vis[t].push_back({b,y,t,p});
    }
    for(int b=0;b<n;b++) adj[b]=bit(n)-1;
    for(int t=0;t<T;t++) for(auto &x:vis[t]) for(auto &z:vis[t]){
        if(&z<=&x) continue;
        int b=min(x.b,z.b),c=max(x.b,z.b);
        Mask l=x.prefix&~z.prefix,r=z.prefix&~x.prefix;
        if(b==c){
            adj[b]&=~(l|r);
        }else if(!l || !r){
            if((l|r)&(bit(b)|bit(c))) adj[b]&=~bit(c);
        }
        if(b!=c) eqs[b][c].push_back({l,r});
    }
    for(int b=0;b<n;b++) for(int c=0;c<b;c++) if(!(adj[b]&bit(c))) adj[c]&=~bit(b);
    enumerate(0,0,bit(n)-1);
    long long total=0;
    for(int j=0;j<=n;j++) total+=nodes[j];
    fprintf(stderr,"%lld\n",total);
}
