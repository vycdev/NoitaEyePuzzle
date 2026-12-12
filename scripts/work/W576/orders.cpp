// Independent rejection sampler using uniform local exit lists, no tree walk.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <random>
#include <ctime>
using namespace std;
constexpr int K=100;
int n,startv,tailv,after,freq[K],degree[K],to[K][K],leftv[K],path[K],edges[K][K],active[K];
int last[K],first[K],arcs[K],bins[1024][1024],vertices;
int main(){
    uint32_t seed[8];
    for(auto &x:seed)cin>>x;
    seed_seq init(begin(seed),end(seed));
    mt19937_64 gen(init);
    int target;cin>>target>>n>>after;
    assert(n<=K);
    for(int i=0;i<n;++i){
        int b;cin>>b;
        ++freq[b];
        if(!i)startv=b;
        else{
            ++edges[tailv][b];
            to[tailv][degree[tailv]++]=b;
        }
        tailv=b;
    }
    for(int i=0;i<K;++i)if(degree[i])active[vertices++]=i;
    int accepted=0;
    uint64_t tries=0;
    while(accepted<target){
        ++tries;
        for(int i=0;i<vertices;++i){
            int a=active[i];
            leftv[a]=degree[a];
            if(degree[a]>1)shuffle(to[a],to[a]+degree[a],gen);
        }
        int j=0,v=startv;
        path[0]=v;
        while(leftv[v]){
            v=to[v][--leftv[v]];
            path[++j]=v;
        }
        assert(v==tailv);
        if(j!=n-1)continue;
        if(accepted%1024==0){
            int test[K][K]={};
            for(int i=1;i<n;i++)++test[path[i-1]][path[i]];
            for(int a=0;a<K;a++)for(int b=0;b<K;b++)assert(edges[a][b]==test[a][b]);
        }
        ++accepted;
        fill(first,first+K,-1);
        int q=0,r=0,c=0;
        for(int i=0;i<n;++i){
            int a=path[i];
            if(freq[a]!=2||a==after)continue;
            if(first[a]<0){arcs[q++]=a;first[a]=i;}
            else last[a]=i;
        }
        for(int i=0;i<q;i++)for(int k=i+1;k<q;k++){
            int a=arcs[i],b=arcs[k];
            r+=last[b]<last[a];
            c+=first[b]<last[a]&&last[a]<last[b];
        }
        assert(r<1024 && c<1024);
        ++bins[r][c];
    }
    cout<<accepted<<" "<<tries<<" "<<double(clock())/CLOCKS_PER_SEC<<"\n";
    for(int i=0;i<1024;i++)for(int j=0;j<1024;j++)if(bins[i][j])cout<<i<<" "<<j<<" "<<bins[i][j]<<"\n";
}
