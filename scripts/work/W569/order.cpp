// Maximal prefix reachable over every panel subset. Reverse the stream and
// source together for the replay, using a direct glyph scan.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <vector>
using namespace std;
using Clock=chrono::steady_clock;

struct Stop{};
struct Probe{
    int m,k,n,rev;
    vector<vector<int>> wire;
    int group[200],req[20]={},avail[83]={},index[20],rankAt[200],nxt[201];
    int cache[9][201],dp[512];
    int jump[9][150][83];

    long long nodes=0;
    Clock::time_point start=Clock::now();
    int forward(int w,int a){
        int p=0,lim=wire[w].size();
        while(a<m){
            int b=nxt[a];
            if(p+b-a>=lim)return min(m,a+lim-p);
            int j=jump[w][p+b-a][rankAt[b]];
            if(j==lim)return b;
            p=j+1;
            a=b+1;
        }
        return m;
    }
    int backward(int w,int a){
        // A literal scan in the reverse traversal, no next-position tables.
        for(int x:wire[w]){
            if(nxt[a]!=a || x==rankAt[a])++a;
            if(a==m)break;
        }
        return a;
    }
    bool possible(int h){
        nxt[m]=m;
        for(int i=m-1;i>=0;--i){
            if(group[i]>=0 && group[i]<h){
                rankAt[i]=index[group[i]];
                nxt[i]=i;
            }else{
                nxt[i]=nxt[i+1];
            }
        }
        for(int i=0;i<n;++i)fill(cache[i],cache[i]+m+1,-1);
        dp[0]=0;
        for(int s=1;s<(1<<n);++s){
            int best=0;
            for(int q=s;q;q&=q-1){
                int j=__builtin_ctz(q),a=dp[s^(1<<j)];
                int &z=cache[j][a];
                if(z==-1)z=rev?backward(j,a):forward(j,a);
                best=max(best,z);
            }
            if(best==m)return true;
            dp[s]=best;
        }
        return false;
    }
    bool search(int h){
        if(++nodes>10000000 || (nodes%4096==0 && Clock::now()-start>chrono::seconds(600)))throw Stop();
        if(!possible(h))return false;
        if(h==k)return true;
        for(int j=0;j<83;++j){
            int x=rev?82-j:j;
            if(avail[x]<req[h])continue;
            avail[x]-=req[h];
            index[h]=x;
            if(search(h+1))return true;
            avail[x]+=req[h];
        }
        return false;
    }
    void run(){
        assert(m<200 && n<=9 && k<20);
        for(int i=0;i<m;++i){
            cin>>group[i];
            if(group[i]>=0)++req[group[i]];
        }
        wire.resize(n);
        for(int j=0;j<n;++j){
            int l;cin>>l;assert(l<150);
            auto &w=wire[j];
            w.resize(l);
            for(int &x:w){cin>>x;++avail[x];}
            if(rev)reverse(w.begin(),w.end());
            fill(jump[j][l],jump[j][l]+83,l);
            for(int a=l-1;a>=0;--a){
                copy(jump[j][a+1],jump[j][a+1]+83,jump[j][a]);
                jump[j][a][w[a]]=a;
            }
        }
        if(rev)reverse(group,group+m);
        int result=-1;
        try{result=search(0);}catch(Stop&){}
        cout<<result<<" "<<nodes<<" "<<chrono::duration<double>(Clock::now()-start).count()<<endl;
    }
};
int main(){
    while(true){
        Probe p;
        if(!(cin>>p.rev>>p.m>>p.k>>p.n))break;
        p.run();
    }
}
