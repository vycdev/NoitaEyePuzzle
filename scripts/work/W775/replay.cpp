// Arm A independent check for 82 entries. Visit origins come from physical deletion.
// Enumerate pairwise noncontradictory sets in reverse book order. Check common
// ordinal by rotating to the first pool member reached from each visit's origin.
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <vector>
#include <numeric>
#include <cstdint>
#include <ctime>
using namespace std;
using Mask=__uint128_t;
using U=uint64_t;
struct Visit{int t,a,b;};
vector<Visit> at[82],clocks[160];
Mask support[82],cur;
int part[82],req[160],stamp[160],iter;
inline Mask bit(int b){return Mask(1)<<b;}
inline int count(Mask m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
inline int last(Mask x){return U(x>>64)?127-__builtin_clzll(x>>64):63-__builtin_clzll(x);}
struct Group{Mask positions;int size;vector<pair<int,int>> bins;};
vector<Group> groups;
bool test(int m){
    iter++;
    for(int j=0;j<m;j++)for(auto v:at[part[j]]){
        // Descending list. Index of first member clockwise from a.
        int k=m-1;
        while(k>=0 && part[k]<v.a)--k;
        if(k<0)k=m-1;
        int o=k-j;
        if(o<0)o+=m;
        if(stamp[v.t]==iter && req[v.t]!=o)return false;
        stamp[v.t]=iter;req[v.t]=o;
    }
    Group g{cur,m,{}};
    for(int t=0;t<160;t++)if(stamp[t]==iter)g.bins.emplace_back(t,req[t]);
    groups.push_back(std::move(g));
    return true;
}
void subsets(Mask choices,int len){
    while(choices){
        int b=last(choices);
        choices^=bit(b);cur|=bit(b);part[len]=b;
        if(len)test(len+1);
        subsets(choices&support[b],len+1);
        cur^=bit(b);
    }
}
int V,K;
struct Draw{int lo,hi;};
Draw bound[83][83];
vector<vector<U>> adj;
vector<vector<int>> nexts;
long long edges,visits,checks;
int deepest;
int cnt=0;
vector<int> seen;
void prove(const vector<int>&live,int saving,int d){
    visits++;
    deepest=max(deepest,d);
    assert(saving<45);
    Mask available=0;
    for(int x:live)available|=groups[x].positions;
    if(live.empty())return;
    int m=groups[live.front()].size;
    if((45-saving)*m>count(available)*(m-1))return;
    vector<int> tail;
    for(int x:live){
        int k=groups[x].size;
        if((45-saving)*k>count(available)*(k-1))break;
        tail.clear(); Mask u=0;
        for(int y:live)if(y>x && (adj[x][y/64]>>(y%64)&1)){
            u|=groups[y].positions;
            tail.push_back(y);
        }
        checks++;
        if((46-saving-k)*k<=count(u)*(k-1))prove(tail,saving+k-1,d+1);
    }
}
void run(bool rounded){
    // LCM make all bins integer. Bitsets of conflicting groups indexed by
    // (clock,m,ordinal). Use direct interval comparison, no threshold sweeps.
    int scale=1;
    for(auto &g:groups)scale=lcm(scale,rounded?2*(g.size-1):g.size);
    int M=groups[0].size;
    for(int m=2;m<=M;m++)for(int o=0;o<m;o++){
        int den=rounded?2*(m-1):m, center=rounded?2*o:o;
        int l=max(0,(center-int(rounded))*scale/den);
        int h=min(scale,(center+1)*scale/den);
        bound[m][o]={l,h};
    }
    V=groups.size();K=(V+63)/64;
    assert(V<100000 && M<=12);
    vector<vector<U>> occupied(82,vector<U>(K));
    vector<vector<U>> conf(160*M*M,vector<U>(K));
    for(int j=0;j<V;j++){
        auto &g=groups[j];
        U z=U(1)<<(j%64);
        for(Mask a=g.positions;a;){int b=last(a);occupied[b][j/64]|=z;a^=bit(b);}
        for(auto [t,r]:g.bins){
            Draw b=bound[g.size][r];
            for(int m=2;m<=M;m++)for(int o=0;o<m;o++){
                Draw a=bound[m][o];
                if(a.hi<=b.lo || b.hi<=a.lo)conf[t*M*M+(m-1)*M+o][j/64]|=z;
            }
        }
    }
    adj.assign(V,vector<U>(K));nexts.assign(V,{});
    edges=visits=checks=0;deepest=0;
    for(int i=0;i<V;i++){
        auto &g=groups[i];
        auto &row=adj[i];
        for(Mask a=g.positions;a;){
            int b=last(a);a^=bit(b);
            for(int k=i/64;k<K;k++)row[k]|=occupied[b][k];
        }
        for(auto [t,r]:g.bins){
            const auto &h=conf[t*M*M+(g.size-1)*M+r];
            for(int k=i/64;k<K;k++)row[k]|=h[k];
        }
        for(int k=i/64;k<K;k++){
            row[k]=~row[k];
            U mask=row[k];
            while(mask){
                int j=k*64+__builtin_ctzll(mask);
                mask&=mask-1;
                if(j>i && j<V){nexts[i].push_back(j);edges++;}
            }
        }
    }
    for(int i=0;i<V;i++)if(groups[i].size>2)prove(nexts[i],groups[i].size-1,1);
    printf("%d %lld %lld %lld %d\n",rounded,edges,visits,checks,deepest);
    adj.clear();nexts.clear();
}
int main(){
    int a,b,t;
    while(scanf("%d%d%d",&a,&b,&t)==3){
        at[b].push_back({t,a,b});clocks[t].push_back({t,a,b});
    }
    for(auto &s:support)s=bit(82)-1;
    for(auto &vs:clocks)for(auto x:vs)for(auto y:vs){
        if(x.b==y.b){
            int l=(x.b-x.a+82)%82,h=(y.b-y.a+82)%82;
            for(int d=l+1;d<=h;d++){
                int c=(x.b-d+82)%82;
                support[x.b]&=~bit(c);support[c]&=~bit(x.b);
            }
        }else{
            int shortLen=(x.b-x.a+82)%82, longLen=(y.b-y.a+82)%82;
            if(shortLen+(y.b-x.b+82)%82<=longLen){
                support[x.b]&=~bit(y.b); support[y.b]&=~bit(x.b);
            }
        }
    }
    subsets(bit(82)-1,0);
    stable_sort(groups.begin(),groups.end(),[](auto &a,auto &b){return a.size>b.size;});
    printf("%d %zu\n",iter,groups.size());
    run(false);run(true);
    printf("%.4f\n",double(clock())/CLOCKS_PER_SEC);
}
