#include <algorithm>
#include <cstdint>
#include <vector>
#include <cstdio>
#include <iostream>
#include <cassert>
#include <random>
#include <chrono>
using namespace std;
using Mask=__uint128_t;
struct Row{ Mask m; int loss,k; };
vector<Row> cols;
vector<int> by[83];
int orderx[83],path[84],nodes;
int bit(Mask m){
    return uint64_t(m)?__builtin_ctzll(uint64_t(m)):64+__builtin_ctzll(uint64_t(m>>64));
}
int sizeM(Mask m){return __builtin_popcountll(uint64_t(m))+__builtin_popcountll(uint64_t(m>>64));}
chrono::steady_clock::time_point deadline;
int go(Mask left,int k,int budget){
    if(++nodes%128==0 && chrono::steady_clock::now()>deadline)return -1;
    if(!k)return left==0 && budget==0;
    int n=sizeM(left);
    if(n<k || n>5*k)return 0;
    int best=-1,minimum=1000000000;
    for(int a:orderx)if((left>>a)&1){
        int count=0;
        for(int i:by[a]){
            const Row &r=cols[i];
            if(r.loss>budget)break;
            if((r.m&left)==r.m && n-r.k<=5*(k-1) && n-r.k>=k-1 && ++count>=minimum)break;
        }
        if(!count)return 0;
        if(count<minimum){minimum=count;best=a;}
        if(minimum==1 || minimum>150 && best==a)break;
    }
    for(int i:by[best]){
        const Row &r=cols[i];
        if(r.loss>budget)break;
        if((r.m&left)!=r.m)continue;
        path[k]=i;
        int ret=go(left^r.m,k-1,budget-r.loss);
        if(ret)return ret;
    }
    return 0;
}
int main(int argc,char **argv){
    int w[83],cap,seed,millis;
    cin>>cap>>seed>>millis;
    int goal=argc>2?atoi(argv[2]):27; int budget=goal*cap;
    for(int &a:w){cin>>a;budget-=a;}
    assert(budget>=0);
    uint64_t code;
    FILE *f=fopen(argv[1],"rb");assert(f);
    mt19937 gen(seed);
    int deg[83]={};
    while(fread(&code,8,1,f)){
        Mask m=0;int cost=cap,k=0;
        while(code){
            int x=(code&127)-1;
            cost-=w[x];m|=Mask(1)<<x;k++;code>>=7;
        }
        assert(cost>=0);
        if(cost>budget)continue;
        cols.push_back({m,cost,k});
        for(;m;m&=m-1)deg[bit(m)]++;
    }
    for(int i=0;i<83;i++)orderx[i]=i;
    sort(orderx,orderx+83,[&](int a,int b){return deg[a]<deg[b];});
    shuffle(cols.begin(),cols.end(),gen);
    // Bucket rows by increasing loss then descending size.
    vector<int> idx(cols.size());
    for(int i=0;i<int(cols.size());i++)idx[i]=i;
    sort(idx.begin(),idx.end(),[](int a,int b){
        return cols[a].loss==cols[b].loss?cols[a].k>cols[b].k:cols[a].loss<cols[b].loss;
    });
    for(int i:idx)for(Mask m=cols[i].m;m;m&=m-1)by[bit(m)].push_back(i);
    deadline=chrono::steady_clock::now()+chrono::milliseconds(millis);
    int ret=go((Mask(1)<<83)-1,goal,budget);
    cout<<ret<<" "<<nodes<<" "<<cols.size()<<"\n";
    if(ret==1)for(int j=1;j<=goal;j++){
        for(Mask m=cols[path[j]].m;m;m&=m-1)cout<<bit(m)<<" ";
        cout<<"\n";
    }
}
