// Pool-specific monotone copy functions. Necessary compatibility by absence
// of reversed clock pairs. Compute conflicts two ways; branch on largest pool.
#include <cstdio>
#include <vector>
#include <array>
#include <algorithm>
#include <numeric>
#include <cassert>
#include <ctime>
#include <cstdint>
using namespace std;
using Mask=__uint128_t;using U=uint64_t;
struct Pool{
    Mask entries=0;
    int m=0;
    vector<int> edges;
    vector<pair<int,int>> ord;
    vector<U> neighbors;
};
vector<Pool> pools;
int n,T,N,V,alt,target,maxdepth;
double budget;
long long links,branches,nodes;
bool cap,hit;
int sizeOf(Mask v){return __builtin_popcountll(v)+__builtin_popcountll(v>>64);}
inline Mask bit(int b){return Mask(1)<<b;}
inline int last(Mask x){return U(x>>64)?127-__builtin_clzll(x>>64):63-__builtin_clzll(x);}
inline int upper(int m,Mask v){return sizeOf(v)*(m-1)/m;}
struct Word{int k;U v;};
void dfs(const vector<Word>&cand,int need,int d){
    if(need<=0){hit=true;return;}
    nodes++;
    maxdepth=max(maxdepth,d);
    vector<Word> next;
    next.reserve(cand.size());
    for(int z=int(cand.size())-1;z>=0;--z){
        U x=cand[z].v;
        while(x){
            int i=cand[z].k*64+63-__builtin_clzll(x);
            const auto &p=pools[i];
            if((n-((target-need)+d))* (p.m-1) < need*p.m)return;
            x^=U(1)<<(i%64);
            if(((++branches)&262143)==0 && double(clock())/CLOCKS_PER_SEC>=budget)cap=true;
            if(cap || hit)return;
            int remain=need-(p.m-1);
            if(remain<=0){hit=true;return;}
            next.clear();
            Mask u=0;
            for(int j=0;j<=z;j++){
                int k=cand[j].k;
                U a=cand[j].v&p.neighbors[k];
                if(a){
                    next.push_back({k,a});
                    if(upper(p.m,u)<remain)while(a){
                        u|=pools[64*k+__builtin_ctzll(a)].entries;
                        a&=a-1;
                    }
                }
            }
            if(upper(p.m,u)>=remain)dfs(next,remain,d+1);
        }
    }
}
int main(){
    int ok=scanf("%d%d%d%d%d%lf%d",&n,&T,&N,&V,&alt,&budget,&target);assert(ok==7);
    vector<vector<pair<int,int>>> vis(n);
    for(int j=0;j<N;j++){
        int b,y,t;ok=scanf("%d%d%d",&b,&y,&t);assert(ok==3);
        vis[b].push_back({y,t});
    }
    pools.resize(V);
    for(auto &p:pools){
        ok=scanf("%d",&p.m);assert(ok==1);
        vector<int> group(p.m);
        for(int &b:group){ok=scanf("%d",&b);assert(ok==1);p.entries|=bit(b);}
        vector<int> rank(T,-1);
        for(int b:group)for(auto [y,t]:vis[b]){
            int k=0;
            if(!alt){
                for(int j:group)k+=j!=b && (b-j+n)%n<=y;
            }else{
                int a=(b+n-y)%n;
                for(int j:group)k+=(j+n-a)%n<y;
            }
            assert(rank[t]<0 || rank[t]==k);
            if(rank[t]<0)p.ord.push_back({k,t});
            rank[t]=k;
        }
        sort(p.ord.begin(),p.ord.end());
        for(auto [k,t]:p.ord)for(auto [l,u]:p.ord)if(k<l)p.edges.push_back(t*T+u);
    }
    stable_sort(pools.begin(),pools.end(),[](auto &a,auto &b){
        if(a.m!=b.m)return a.m<b.m;
        return alt?a.edges.size()>b.edges.size():a.edges.size()<b.edges.size();
    });
    for(int i=0;i<V;i++)pools[i].neighbors.resize(i/64+1);
    // Primary masks: for each ordered pair of clocks, other groups requiring its reverse.
    // Alternate sweep: for each visited clock and candidate threshold of the other pool,
    // find an ordered pair crossing that threshold backwards.
    vector<U> forbid(T*T),low(T*84),high(T*84),occupied(n);
    for(int b=0;b<V;b+=64){
        fill(occupied.begin(),occupied.end(),0);
        if(!alt)fill(forbid.begin(),forbid.end(),0);
        else{fill(low.begin(),low.end(),0);fill(high.begin(),high.end(),0);}
        int top=0;
        for(int j=b;j<min(V,b+64);j++){
            auto &q=pools[j];
            U u=U(1)<<(j%64);
            for(Mask a=q.entries;a;){int e=last(a);occupied[e]|=u;a^=bit(e);}
            if(!alt)for(int e:q.edges)forbid[(e%T)*T+e/T]|=u;
            else{
                top=max(top,q.m);
                for(auto [k,t]:q.ord){
                    for(int h=1;h<q.m;h++)(k<h?low:high)[h*T+t]|=u;
                }
            }
        }
        for(int i=b;i<V;i++){
            auto &p=pools[i];
            U good=(i>=b+64)?~U(0):(U(1)<<(i%64))-1;
            for(Mask a=p.entries;a;){int e=last(a);good&=~occupied[e];a^=bit(e);}
            if(!alt){
                for(int e:p.edges)if(!(good&=~forbid[e]))break;
            }else{
                for(int h=1;h<top && good;h++){
                    U prior=0,here=0;int prev=-1;
                    for(auto [k,t]:p.ord){
                        if(prev!=k){prior|=here;prev=k;}
                        here|=high[h*T+t];
                        good&=~(prior&low[h*T+t]);
                        if(!good)break;
                    }
                }
            }
            p.neighbors[b/64]=good;links+=__builtin_popcountll(good);
        }
    }
    double prep=double(clock())/CLOCKS_PER_SEC;
    vector<Word> all;
    for(int k=0;k<V;k+=64)all.push_back({k/64,V-k>=64?~U(0):(U(1)<<(V-k))-1});
    dfs(all,target,0);
    printf("%d %d %lld %lld %lld %d %.5f %.5f\n",int(cap),int(hit),links,nodes,branches,maxdepth,prep,double(clock())/CLOCKS_PER_SEC);
}
