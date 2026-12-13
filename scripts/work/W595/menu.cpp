// Enumerate legal pools. Input is a sequence of cases n,m,cap,copies,free
// then m length-prefixed bodies. Output little-endian uint64 codes, zero terminator.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using Mask=__uint128_t;
int n,m,limit,tickets,anycut;
using Word=vector<int>;
using Panel=vector<Word>;
int bits(const Word& w,int k){
    int len=k*tickets, good=0;
    for(int s=0;s<(anycut?len:1);s++){
        int counts[16]={}, step=s;
        bool valid=true;
        for(int x:w){
            if(++counts[x&15]>tickets){valid=false;break;}
            if(++step==len){fill(counts,counts+k,0); step=0;}
        }
        if(valid)good|=1<<s;
    }
    return good;
}
Panel loc[100];
Mask adj[100];
Panel scratch[17];
bool extend(const Panel& parent,int x,int k,Panel& dest){
    for(int b=0;b<m;b++){
        auto &a=parent[b]; auto &r=loc[x][b], &z=dest[b];
        z.clear();
        for(int t:r) z.push_back(t+k-1);
        z.insert(z.end(),a.begin(),a.end());
        sort(z.begin(),z.end());
        if(!bits(z,k))return false;
    }
    return true;
}
void walk(int k,uint64_t code,Mask rest){
    while(rest){
        int x=(uint64_t)rest?__builtin_ctzll((uint64_t)rest):64+__builtin_ctzll((uint64_t)(rest>>64));
        rest&=rest-1;
        if(!extend(scratch[k],x,k+1,scratch[k+1]))continue;
        uint64_t row=(code<<7)|(x+1);
        fwrite(&row,8,1,stdout);
        if(k+1<limit)walk(k+1,row,rest&adj[x]);
    }
}
int main(int argc,char** argv){
    if(argc>1 && string(argv[1])=="words"){
        int k,l;
        anycut=1;
        while(cin>>k>>tickets>>l){
            Word w(l);for(int& x:w) cin>>x;
            cout<<bits(w,k)<<'\n';
        }
        return 0;
    }
    while(cin>>n>>m>>limit>>tickets>>anycut){
        assert(limit<=9 && limit*tickets<31 && n<=100);
        for(int i=0;i<n;i++){loc[i].assign(m,{});adj[i]=0;}
        for(auto& p:scratch)p.assign(m,{});
        for(int b=0;b<m;b++){
            int l,x;cin>>l;
            for(int i=0;i<l;i++){cin>>x;loc[x][b].push_back(i*16);}
        }
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
            if(extend(loc[i],j,2,scratch[2]))adj[i]|=Mask(1)<<j;
        walk(0,0,(Mask(1)<<n)-1);
        uint64_t end=0;fwrite(&end,8,1,stdout);
    }
}
