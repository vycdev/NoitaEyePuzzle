// Weighted clique in the graph of disjoint pools with overlapping draw bins.
// Checks for an improvement over 44 on full packets. Exact maximum on tiny cases.
// Witness indices go only through a pipe for immediate in-memory checking.
#include <algorithm>
#include <vector>
#include <cstdio>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <numeric>
using namespace std;
struct Visit{int t,y;};
struct Bin{int t,l,h;};
struct Pool{vector<int> members; vector<Bin> bins; int w;};
using Word=uint64_t;
struct Rat{
    int a,b;
    bool operator<(const Rat&r) const{return a*r.b<r.a*b;}
    bool operator==(const Rat&r) const{return a*r.b==r.a*b;}
};
int n,T,N,V,top=0;
vector<Visit> vis[82];
vector<Pool> pool;
vector<Rat> pts={{0,1},{1,1}};
pair<Rat,Rat> interval(int m,int o,bool R){
    if(R) return {{max(0,2*o-1),2*m-2},{min(2*m-2,2*o+1),2*m-2}};
    return {{o,m},{o+1,m}};
}
int rankof(Rat r){return lower_bound(pts.begin(),pts.end(),r)-pts.begin();}
void prepare(bool R){
    for(auto &p:pool) for(int o=0;o<=p.w;o++){
        auto [l,h]=interval(p.w+1,o,R); pts.push_back(l);pts.push_back(h);
    }
    sort(pts.begin(),pts.end());pts.erase(unique(pts.begin(),pts.end()),pts.end());
    for(auto &p:pool){
        vector<int> at(T,-1);
        for(int b:p.members) for(auto v:vis[b]){
            int k=0;
            for(int j:p.members) k+=j!=b && (b-j+n)%n<=v.y;
            assert(at[v.t]==-1 || at[v.t]==k);
            if(at[v.t]!=-1)continue;
            at[v.t]=k;
            auto [l,h]=interval(p.w+1,k,R);
            p.bins.push_back({v.t,rankof(l),rankof(h)});
        }
    }
}
vector<vector<int>> adj;
inline Word bit(int i){return Word(1)<<(i&63);}
long long edges;
void graph(){
    adj.resize(V);
    // Construct by 64-target blocks. Scratch support masks require O(T * #thresholds) words.
    int K=pts.size();
    vector<Word> start(T*K),finish(T*K),member(n);
    for(int a=0;a<V;a+=64){
        fill(start.begin(),start.end(),0);
        fill(finish.begin(),finish.end(),0);
        fill(member.begin(),member.end(),0);
        for(int j=a;j<min(V,a+64);j++){
            for(int b:pool[j].members) member[b]|=bit(j);
            for(auto e:pool[j].bins){
                start[e.t*K+e.l]|=bit(j); finish[e.t*K+e.h]|=bit(j);
            }
        }
        for(int t=0;t<T*K;t+=K){
            for(int j=t+1;j<t+K;j++) finish[j]|=finish[j-1];
            for(int j=t+K-2;j>=t;j--) start[j]|=start[j+1];
        }
        for(int i=0;i<min(V,a+64);i++){
            Word good=(V-a>=64)?~Word(0):bit(V)-1;
            if(i>=a)good&=~(bit(i)|(bit(i)-1));
            const auto &p=pool[i];
            for(int j:p.members) good&=~member[j];
            for(auto e:p.bins){
                good&=~(finish[e.t*K+e.l]|start[e.t*K+e.h]);
                if(!good)break;
            }
            while(good){
                int j=a+__builtin_ctzll(good);
                adj[i].push_back(j);adj[j].push_back(i);edges++;
                good&=good-1;
            }
        }
    }
}

using Mask=__uint128_t;
vector<Mask> used;
vector<int> selected,best;
long long nodes;
int maxsave=0;
double budget;
bool capped=false;
vector<vector<Word>> dense;
inline bool edge(int i,int j){
    if(dense[i].empty()) return binary_search(adj[i].begin(),adj[i].end(),j);
    return dense[i][j>>6]&bit(j);
}
inline int size_of(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
void solve(const vector<int>& list,int saved){
    if(saved>maxsave){maxsave=saved;best=selected;}
    if((++nodes&65535)==0 && double(clock())/CLOCKS_PER_SEC>=budget) capped=true;
    if(list.empty()||capped)return;
    Mask prev=0;
    int total=0;
    int first=list.size();
    // Increasing size. A prefix cannot cover more than its union of entries.
    for(int i=0;i<int(list.size());i++){
        int x=list[i],w=pool[x].w;
        total+=w; prev|=used[x];
        if(saved+min(total,size_of(prev)*w/(1+w))>maxsave){first=i;break;}
    }
    vector<int> cand;
    for(int i=int(list.size())-1;i>=first && !capped;i--){
        int x=list[i];
        cand.clear();
        Mask available=0;
        int sum=0;
        for(int j=0;j<i;j++)if(edge(x,list[j])){
            int y=list[j];
            available|=used[y]; sum+=pool[y].w;
            cand.push_back(y);
        }
        int w=pool[x].w;
        if(saved+w+min(sum,size_of(available)*w/(w+1))<=maxsave)continue;
        selected.push_back(x);
        solve(cand,saved+w);
        selected.pop_back();
    }
}
int main(){
    int R;
    int ok=scanf("%d%d%d%d%d%lf",&n,&T,&N,&V,&R,&budget);assert(ok==6);
    for(int i=0;i<N;i++){int b,y,t;ok=scanf("%d%d%d",&b,&y,&t);assert(ok==3);vis[b].push_back({t,y});}
    pool.resize(V);
    for(auto &p:pool){
        int m; ok=scanf("%d",&m);assert(ok==1);
        p.w=m-1;
        p.members.resize(m);
        for(int &b:p.members){ok=scanf("%d",&b);assert(ok==1);}
    }
    prepare(R);
    graph();
    double start=double(clock())/CLOCKS_PER_SEC;
    vector<int> order(V);iota(order.begin(),order.end(),0);

    sort(order.begin(),order.end(),[](int a,int b){
        return pool[a].w==pool[b].w ? adj[a].size()>adj[b].size() : pool[a].w<pool[b].w;
    });
    dense.resize(V);
    used.resize(V);
    long long storage=0;
    for(int i:order){
        for(int b:pool[i].members)used[i]|=Mask(1)<<b;
        if(adj[i].size()>32 && storage<1000000000){
            dense[i].resize((V+63)/64); storage+=dense[i].size()*8;
            for(int j:adj[i])dense[i][j>>6]|=bit(j);
        }else sort(adj[i].begin(),adj[i].end());
    }
    maxsave=n==82?44:0;
    // Partition by largest selected pool.
    vector<int> rank(V);
    for(int i=0;i<V;i++)rank[order[i]]=i;
    for(int i=V-1;i>=0 && !capped;i--){
        int x=order[i];
        if(n*pool[x].w/(pool[x].w+1)<=maxsave)break;
        vector<int> cand;
        for(int j:adj[x])if(rank[j]<i)cand.push_back(j);
        sort(cand.begin(),cand.end(),[&](int a,int b){return rank[a]<rank[b];});
        selected={x};
        solve(cand,pool[x].w);
    }
    if(best.empty())maxsave=0;
    printf("%d %lld %lld %d %.5f %.5f\n",maxsave,nodes,edges,int(capped),start,double(clock())/CLOCKS_PER_SEC);
    for(int x:best) printf("%d ",x);
    puts("");
}
