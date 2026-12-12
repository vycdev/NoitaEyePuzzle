#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;
using Bits=__uint128_t;
inline int first(Bits b){
    return uint64_t(b)?__builtin_ctzll(uint64_t(b)):64+__builtin_ctzll(uint64_t(b>>64));
}
inline int sizeOf(Bits b){
    return __builtin_popcountll(uint64_t(b))+__builtin_popcountll(uint64_t(b>>64));
}
struct Timeout{};
struct Work{
    int rev,exact,m,n,k;
    int t[200],v[1100],need[83]={},have[83]={},pick[83];
    vector<array<int,83>> after,before;
    vector<vector<Bits>> present;
    long long nodes=0;
    Clock::time_point start=Clock::now();
    bool visit(Bits used){
        ++nodes;
        if(rev!=2 && nodes>50000000)throw Timeout();
        if(!(nodes%16384) && Clock::now()-start>chrono::seconds(rev==2?60:600))throw Timeout();
        int lo[200],hi[200];
        Bits dom[83];
        int p=0;
        for(int i=0;i<m;++i){
            if(p>n-m+i)return false;
            int x=pick[t[i]];
            lo[i]=x<0?p:after[p][x];
            p=lo[i]+1;
        }
        if(p>n)return false;
        fill(dom,dom+k,exact?~used:~Bits(0));
        p=n;
        for(int i=m-1;i>=0;--i){
            int a=t[i],x=pick[a];
            p=hi[i]=x<0?p-1:before[p][x];
            if(p<lo[i])return false;
            if(x<0 && a<k){
                dom[a]&=present[lo[i]][p];
                if(!dom[a])return false;
            }
        }
        int best=-1,score=100000;
        for(int a=0;a<k;++a)if(pick[a]<0 && (exact || need[a]>1)){
            int q=sizeOf(dom[a]);
            // Select tight groups, breaking ties in favor of frequent ones.
            int weight=100*q/need[a];
            if(weight<score){score=weight;best=a;}
        }
        if(best<0)return true;
        for(Bits b=dom[best];b;b&=b-1){
            int c=first(b);
            if(have[c]<need[best])continue;
            pick[best]=c;
            have[c]-=need[best];
            if(visit(used|(Bits(1)<<c)))return true;
            have[c]+=need[best];
            pick[best]=-1;
        }
        return false;
    }
    void run(){
        assert(m<200 && n<1100 && k<=83);
        fill(pick,pick+83,-1);
        for(int i=0;i<m;i++){cin>>t[i];if(t[i]<0){assert(rev==2 && k<82);t[i]=82;}else ++need[t[i]];}
        for(int i=0;i<n;i++){cin>>v[i];++have[v[i]];}
        if(rev==1){reverse(t,t+m);reverse(v,v+n);}
        after.resize(n+1);before.resize(n+1);
        after[n].fill(n);before[0].fill(-1);
        for(int i=n-1;i>=0;i--){after[i]=after[i+1];after[i][v[i]]=i;}
        for(int i=0;i<n;i++){before[i+1]=before[i];before[i+1][v[i]]=i;}
        present.resize(n);
        for(int i=0;i<n;++i){
            present[i].resize(n);
            Bits mask=0;
            for(int j=i;j<n;++j)present[i][j]=(mask|=Bits(1)<<v[j]);
        }
        int ans=-1;
        try{ans=visit(0);}catch(Timeout&){}
        cout<<ans<<" "<<nodes<<" "<<chrono::duration<double>(Clock::now()-start).count();
        if(rev==2 && ans==1){
            int pos=0;
            for(int i=0;i<m;i++){
                if(pick[t[i]]>=0)pos=after[pos][pick[t[i]]];
                cout<<" "<<pos++;
            }
        }
        cout<<endl;
    }
};
int main(){
    while(true){
        Work q;
        if(!(cin>>q.rev>>q.exact>>q.m>>q.n>>q.k))break;
        q.run();
    }
}
