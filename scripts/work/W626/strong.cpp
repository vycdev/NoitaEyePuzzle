#define NODE_LIMIT 1000000000
#define PACK_PREFIX
#include "combine.cpp"
#include <chrono>
#include <array>

static bool allocate(Pool *d,int n,int *freq,bool allowed){
    if(n==0)return true;
    Pool a=*d;
    for(unsigned u=a.one;u;u&=u-1){
        int x=__builtin_ctz(u);
        if(!freq[x])continue;
        --freq[x];
        if(allowed && a.single && allocate(d+1,n-1,freq,false))return true;
        for(unsigned v=(u&(u-1))|(u&a.two&-u);v;v&=v-1){
            int z=__builtin_ctz(v);
            if(!freq[z])continue;
            --freq[z];
            if(allocate(d+1,n-1,freq,allowed))return true;
            ++freq[z];
        }
        ++freq[x];
    }
    return false;
}
bool Scan::capacity(int limit,int end){
    int last[150];
    for(int k=0;k<limit;k++)last[k]=k;
    for(int k=limit-1;k>=0;k--)if(prev[k]>=0)last[prev[k]]=last[k];
    int j=0;
    for(int i=first;i<end && j<limit;++i){
        auto &w=words[i];
        int stop=min(limit,j+path[i]-(i==first?offset:0));
        Pool d[10];int n=0;
        for(int p=j;p<stop;p++)if(prev[p]>=0 || last[p]!=p)d[n++]=kept[last[p]];
        if(n>=2){
            sort(d,d+n,[](Pool a,Pool b){
                return __builtin_popcount(a.one)<__builtin_popcount(b.one);
            });
            int f[32]={};
            for(int q=0;q<w.length;q++)f[w.letters[q]]++;
            if(!allocate(d,n,f,path[i]*2>w.length))return false;
        }
        j=stop;
    }
    return true;
}
