#include <cstdio>
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <vector>
#include <iostream>
#include <chrono>
#include <random>
using namespace std;
using M=__uint128_t;
struct Row {M mask; int loss,cost,size; uint64_t code;};
vector<Row> rows;
vector<int> by[83];
int orderx[83],path[28],maxcost,scale,tax;
long long nodes;
chrono::steady_clock::time_point deadline;
int bit(M m){return (uint64_t)m?__builtin_ctzll((uint64_t)m):64+__builtin_ctzll((uint64_t)(m>>64));}
int sizeM(M m){return __builtin_popcountll((uint64_t)m)+__builtin_popcountll((uint64_t)(m>>64));}
bool valid(const Row &r,M left,int n,int k,int q,int cost){
    return (r.mask&left)==r.mask && (q || !r.cost) && r.cost<=cost && n-r.size>=k-1 && n-r.size<=5*(k-1);
}
int go(M left,int k,int q,int cost,int budget){
    if(++nodes%1024==0 && chrono::steady_clock::now()>deadline)return -1;
    if(!k)return !left && budget==tax*q+scale*cost;
    int n=sizeM(left);
    if(n<k || n>5*k)return 0;
    int pivot=-1,mincount=1000000000;
    for(int a:orderx)if((left>>a)&1){
        int count=0;
        for(int i:by[a]){
            const Row &r=rows[i];
            if(r.loss>budget)break;
            if(valid(r,left,n,k,q,cost)&&++count>=mincount)break;
        }
        if(!count)return 0;
        if(count<mincount){mincount=count;pivot=a;}
        if(mincount==1)break;
    }
    for(int i:by[pivot]){
        auto &r=rows[i];
        if(r.loss>budget)break;
        if(!valid(r,left,n,k,q,cost))continue;
        path[k]=i;
        int ret=go(left^r.mask,k-1,q-(r.cost!=0),cost-r.cost,budget-r.loss);
        if(ret)return ret;
    }
    return 0;
}
int main(int argc,char **argv){
    int w[83],q,cap,seconds,seed;
    cin>>q>>maxcost>>scale>>tax>>cap>>seconds>>seed;
    int budget=maxcost*scale+q*tax+27*cap;
    for(auto &x:w){cin>>x;budget-=x;}
    assert(budget>=0);
    uint64_t code;
    FILE *f=fopen(argv[1],"rb");assert(f);
    int peak=-1000000000;
    while(fread(&code,8,1,f)){
        int cost=__builtin_popcountll(code>>54);
        uint64_t c=code&((1ull<<54)-1),save=c;
        int loss=cap+cost*scale+(cost?tax:0),k=0;
        M m=0;
        while(c){
            int x=(c&127)-1;
            loss-=w[x];m|=M(1)<<x;k++;c>>=7;
        }
        if(loss<0){cerr<<"weight overflow";return 1;}
        peak=max(peak,cap-loss);
        if(loss<=budget)rows.push_back({m,loss,cost,k,save});
    }
    assert(peak==cap);
    mt19937 gen(seed);
    shuffle(rows.begin(),rows.end(),gen);
    stable_sort(rows.begin(),rows.end(),[](auto &a,auto &b){
        if(a.loss!=b.loss)return a.loss<b.loss;
        return a.size>b.size;
    });
    for(int i=0;i<rows.size();i++)for(M t=rows[i].mask;t;t&=t-1)by[bit(t)].push_back(i);
    for(int i=0;i<83;i++)orderx[i]=i;
    sort(orderx,orderx+83,[](int a,int b){return by[a].size()<by[b].size();});
    deadline=chrono::steady_clock::now()+chrono::seconds(seconds);
    int ret=go((M(1)<<83)-1,27,q,maxcost,budget);
    cout<<ret<<" "<<rows.size()<<" "<<nodes<<" "<<budget;
    if(ret==1)for(int j=1;j<=27;j++)cout<<" "<<rows[path[j]].code;
    cout<<endl;
}
