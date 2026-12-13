// Minimum transversal search with dynamic conflicts on sign endpoints.
// The replay mode has no access to the graph and only sees verified supports.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Clock = chrono::steady_clock;
constexpr int N=144, V=2*N;
struct Mask {
    uint64_t a=0,b=0,c=0;
    Mask operator|(Mask x) const {return {a|x.a,b|x.b,c|x.c};}
    Mask operator-(Mask x) const {return {a&~x.a,b&~x.b,c&~x.c};}
    bool hits(Mask x) const {return ((a&x.a)|(b&x.b)|(c&x.c))!=0;}
    int size() const {return __builtin_popcountll(a)+__builtin_popcountll(b)+__builtin_popcountll(c);}
    int first() const {return a?__builtin_ctzll(a):b?64+__builtin_ctzll(b):128+__builtin_ctzll(c);}
};
Mask bit[N];
int t[N],n,d,q;
bool verify,links;
Clock::time_point deadline;
unsigned long long nodes;
vector<Mask> database;
vector<Mask> buckets[N+1];
Mask answer;
struct Edge {int v; Mask m;};
vector<Edge> adj[V];
int component[V], que[V], freq[N];
Mask path[V];

Mask conflict(Mask erased){
    for(int i=0;i<2*q;i++){adj[i].clear();component[i]=-1;}
    for(int i=0;i<n;i++){
        int j=(i+d)%n;
        Mask m=links?bit[i]:(bit[i]|bit[j]);
        if(m.hits(erased))continue;
        int a=2*t[i]+1,b=2*t[j];
        adj[a].push_back({b,m});adj[b].push_back({a,m});
    }
    // A forest supplies a valid (possibly redundant) equality path.
    for(int i=0;i<2*q;i++)if(component[i]<0){
        que[0]=i;component[i]=i;path[i]={};
        int end=1;
        for(int k=0;k<end;k++){
            int u=que[k];
            for(auto e:adj[u])if(component[e.v]<0){
                component[e.v]=i;path[e.v]=path[u]|e.m;que[end++]=e.v;
            }
        }
    }
    Mask best;
    int score=n+1;
    for(int i=0;i<q;i++)for(int j=0;j<i;j++){
        if(component[2*i]!=component[2*j] || component[2*i+1]!=component[2*j+1])continue;
        Mask m=path[2*i]|path[2*j]|path[2*i+1]|path[2*j+1];
        if(m.size()<score){score=m.size();best=m;}
    }
    return best;
}
void add(Mask m){
    database.push_back(m);buckets[m.size()].push_back(m);
    while(m.size()){
        int i=m.first();freq[i]++;m=m-bit[i];
    }
}
bool search(int k, Mask erased, Mask forbidden){
    if((++nodes&4095)==0 && Clock::now()>deadline)throw 1;
    Mask packed,choose;
    int count=0,width=n+1;
    for(int h=1;h<=n;h++){
        auto &row=buckets[h];
        for(size_t j=0;j<row.size();j++){
            Mask m=row[j];
            if(m.hits(erased))continue;
            m=m-forbidden;
            if(!m.hits(packed)){
                if(++count>k)return false;
                packed=packed|m;
            }
            int z=m.size();
            if(!z)return false;
            if(z<width){width=z;choose=m;}
        }
    }
    if(!count){
        choose=conflict(erased);
        if(!choose.size()){answer=erased;return true;}
        add(choose);
        choose=choose-forbidden;
        if(!k || !choose.size())return false;
    }
    // Partition completions by the first chosen site in this clause.
    while(choose.size()){
        int i=choose.first();
        for(Mask m=choose;m.size();){
            int a=m.first();
            if(freq[a]>freq[i])i=a;
            m=m-bit[a];
        }
        if(search(k-1,erased|bit[i],forbidden))return true;
        forbidden=forbidden|bit[i];
        choose=choose-bit[i];
    }
    return false;
}
// Independent, static include/exclude recursion over residual supports.
// An excluded site is physically removed from each clause before the next step.
bool transversal(int k, const vector<Mask>& rows){
    if((++nodes&4095)==0 && Clock::now()>deadline)throw 1;
    if(rows.empty())return true;
    if(!k)return false;
    int hits[N]={},maxHits=0,pivot=-1,packed=0;
    Mask used,small=rows[0];
    for(auto m:rows){
        if(!m.size())return false;
        if(!used.hits(m)){
            used=used|m;
            if(++packed>k)return false;
        }
        if(m.size()<small.size())small=m;
        while(m.size()){
            int i=m.first();hits[i]++;m=m-bit[i];
        }
    }
    while(small.size()){
        int i=small.first();
        if(hits[i]>maxHits){maxHits=hits[i];pivot=i;}
        small=small-bit[i];
    }
    Mask x=bit[pivot];
    vector<Mask> subset;
    subset.reserve(rows.size());
    for(auto m:rows)if(!m.hits(x))subset.push_back(m);
    if(transversal(k-1,subset))return true;
    subset.clear();
    for(auto m:rows)subset.push_back(m-x);
    return transversal(k,subset);
}
int main(int argc,char**){
    links=argc>1;
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(int i=0;i<N;i++){
        uint64_t x=uint64_t(1)<<(i%64);
        bit[i]={i<64?x:0,i>=64 && i<128?x:0,i>=128?x:0};
    }
    int budget,num;double seconds;
    while(cin>>verify>>n>>d>>budget>>seconds>>num){
        deadline=Clock::now()+chrono::milliseconds((long long)(1000*seconds));
        database.clear();nodes=0;q=0;answer={};
        for(auto &b:buckets)b.clear();
        fill(freq,freq+N,0);
        for(int i=0;i<n;i++){cin>>t[i];q=max(q,t[i]+1);}
        for(int i=0;i<num;i++){
            int z,p;cin>>z;Mask m;
            while(z--){cin>>p;m=m|bit[p];}
            add(m);
        }
        int result;
        try{
            if(verify){
                sort(database.begin(),database.end(),[](Mask x,Mask y){return x.size()<y.size();});
                result=transversal(budget,database);
            }else result=search(budget,{},{});
        }
        catch(int){result=-1;}
        cout<<result<<" "<<nodes<<" "<<answer.size();
        for(int i=0;i<n;i++)if(answer.hits(bit[i]))cout<<" "<<i;
        cout<<" "<<database.size()-num;
        for(size_t j=num;j<database.size();j++){
            auto m=database[j];
            cout<<" "<<m.size();
            for(int i=0;i<n;i++)if(m.hits(bit[i]))cout<<" "<<i;
        }
        cout<<endl;
    }
}
