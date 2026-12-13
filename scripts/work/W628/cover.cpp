#include <iostream>
#include <algorithm>
#include <array>
#include <vector>
#include <random>
#include <bitset>
#include <cstring>
using namespace std;
using msk=__uint128_t;
inline msk bit(int v){return msk(1)<<v;}
inline int first(msk a){return (uint64_t)a?__builtin_ctzll((uint64_t)a):64+__builtin_ctzll((uint64_t)(a>>64));}
const int N=83,P=9,L=4096,M=3*N;
using Domain=bitset<L>;
int n,k,plan[64],slots[P][N],stops[P],attempts;
long long calls,limit,leaves;
msk adj[P][N],active[P],req[3],masks[L][3],ok[L][P];
Domain cols[M],bad[L],support[P][N],full;
mt19937 gen;
int prefer[L],guidance;
msk readset(){
    int n;cin>>n;
    msk a=0;
    while(n--){int v;cin>>v;a|=bit(v);}
    return a;
}
int nodes;
bool complete(int p,msk freev,uint64_t* dom){
    if(!freev)return true;
    if(++nodes>5000)return false;
    int v=-1,small=100;
    for(msk z=freev;z;z&=z-1){
        int w=first(z),q=__builtin_popcountll(dom[w]);
        if(!q)return false;
        if(q<small){small=q;v=w;}
    }
    freev^=bit(v);
    for(uint64_t a=dom[v];a;a&=a-1){
        int c=__builtin_ctzll(a);
        uint64_t tmp[N];memcpy(tmp,dom,sizeof tmp);
        for(msk z=adj[p][v]&freev;z;z&=z-1)tmp[first(z)]&=~(1ull<<c);
        slots[p][v]=c;
        if(complete(p,freev,tmp))return true;
    }
    return false;
}
bool finish(){
    leaves++;
    for(int p:{5,4,6,7,8,2,3,1,0}){
        uint64_t dom[N]={};
        msk freev=active[p];
        for(int i=0;i<k;i++){
            int h=plan[i];
            msk pinned=(masks[h][0]|(p==4?masks[h][1]:p==5?masks[h][2]:0))&active[p];
            for(msk z=pinned;z;z&=z-1)slots[p][first(z)]=i;
            freev&=~pinned;
            for(msk z=ok[h][p];z;z&=z-1)dom[first(z)]|=1ull<<i;
        }
        nodes=0;
        if(!complete(p,freev,dom)){stops[p]++;return false;}
    }
    return true;
}
bool dfs(const Domain& available,int d,msk* need,msk* missing){
    calls++;
    if(d==k)return !(need[0]|need[1]|need[2]) && finish();
    int best=L+1,pick=-1;
    for(int i=0;i<3;i++)for(msk m=need[i];m;m&=m-1){
        int v=i*N+first(m);
        int sz=(available&cols[v]).count();
        if(!sz)return false;
        if(sz<best){best=sz;pick=v;}
    }
    if(pick<0)return false;
    for(int p:{5,4,6,7,8,2,3,1,0})for(msk m=missing[p];m;m&=m-1)
        if((available&support[p][first(m)]).none())return false;
    vector<int> opts;
    Domain cand=available&cols[pick];
    for(int i=0;i<n;i++)if(cand[i])opts.push_back(i);
    shuffle(opts.begin(),opts.end(),gen);
    if(guidance && gen()%100<guidance)
        stable_sort(opts.begin(),opts.end(),[](int a,int b){return prefer[a]>prefer[b];});
    for(int h:opts){
        msk next[3],miss[P];
        for(int i=0;i<3;i++)next[i]=need[i]&~masks[h][i];
        for(int i=0;i<P;i++)miss[i]=missing[i]&~ok[h][i];
        plan[d]=h;
        if(dfs(available&~bad[h],d+1,next,miss))return true;
        if(calls>=limit)return false;
    }
    return false;
}
#ifndef EXTENDED
int main(){
    int seed,rounds,budget;
    cin>>k>>n>>seed>>rounds>>budget;gen.seed(seed);
    if(n>L)return 1;
    for(auto& a:req)a=readset();
    for(int i=0;i<n;i++){
        full.set(i);
        for(int j=0;j<3;j++){
            masks[i][j]=readset();
            for(msk z=masks[i][j];z;z&=z-1)cols[j*N+first(z)].set(i);
        }
    }
    for(int j=0;j<P;j++){
        active[j]=readset();
        for(msk z=active[j];z;z&=z-1)adj[j][first(z)]=readset();
    }
    for(int i=0;i<n;i++){
        for(int j=0;j<3;j++)for(msk z=masks[i][j];z;z&=z-1)bad[i]|=cols[j*N+first(z)];
        for(int p=0;p<P;p++){
            msk fixed=masks[i][0]|(p==4?masks[i][1]:p==5?masks[i][2]:0);
            msk a=active[p];
            for(msk z=fixed;z;z&=z-1)a&=~adj[p][first(z)];
            ok[i][p]=a;
            for(msk z=a;z;z&=z-1)support[p][first(z)].set(i);
        }
    }
    if(cin>>guidance)for(int i=0;i<n;i++)cin>>prefer[i];
    for(int j=0;j<rounds;j++){
        limit=calls+budget;
        if(dfs(full,0,req,active)){
            for(int i=0;i<k;i++)cout<<plan[i]<<" ";
            cout<<"\n";
            for(int p=0;p<P;p++){for(int z:slots[p])cout<<z<<" ";cout<<"\n";}
            break;
        }
        if(calls<limit)break;
    }
    cerr<<calls<<" "<<leaves<<" stops";
    for(int z:stops)cerr<<" "<<z;
    cerr<<endl;
}

#endif
