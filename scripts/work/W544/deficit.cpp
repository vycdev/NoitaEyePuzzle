#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
using namespace std;

using Bits=unsigned __int128;
using Counts=array<int,9>;
using Scores=array<int,5>;
Bits bit(int x){return Bits(1)<<x;}
int first(Bits b){
    return (uint64_t)b?__builtin_ctzll(b):64+__builtin_ctzll(b>>64);
}

struct Problem{
    Counts weight[83]={},demand[5]={};
    Bits adj[83]={},allowed=0;
    int total[83]={};
    Scores best;
    long long leaves=0;
    int peak=0;
    void read(){
        Bits banned=0;
        for(int h=0;h<9;h++){
            int n,prev=-1;cin>>n;
            while(n--){
                int x;cin>>x;
                assert(x>=0 && x<83 && x!=prev);
                allowed|=bit(x);
                total[x]++;
                weight[x][h]++;
                if(prev>=0){
                    adj[x]|=bit(prev);
                    adj[prev]|=bit(x);
                }
                prev=x;
            }
            banned|=bit(prev);
        }
        allowed &= ~banned;
        for(auto &d:demand)for(int &v:d)cin>>v;
        assert(cin);
    }
    void reset(){best.fill(2000);leaves=peak=0;}
    void grade(const Counts &v){
        leaves++;
        int t=0;
        for(auto n:v)t+=n;
        peak=max(peak,t);
        for(int a=0;a<5;a++){
            int cost=0;
            for(int i=0;i<9;i++)cost+=max(0,demand[a][i]-v[i]);
            best[a]=min(best[a],cost);
        }
    }
    // Only maximal pools are needed. Pivot in the complement graph.
    void maximal(Bits possible,Bits done,Counts v){
        if(!possible){
            if(!done)grade(v);
            return;
        }
        int p=first(possible|done);
        Bits candidates=possible&(adj[p]|bit(p));
        while(candidates){
            int x=first(candidates);
            Bits b=bit(x);
            possible^=b;candidates^=b;
            Counts next=v;
            for(int h=0;h<9;h++)next[h]+=weight[x][h];
            maximal(possible&~adj[x],done&~adj[x],next);
            done|=b;
        }
    }
    // Independent replay, including nonmaximal pools. Sum clipped credits.
    void replay(Bits left, Counts v,int size){
        if(!left){
            leaves++;
            peak=max(peak,size);
            for(int a=0;a<5;a++){
                int required=0,credit=0;
                for(int h=0;h<9;h++){
                    required+=demand[a][h];
                    credit+=min(v[h],demand[a][h]);
                }
                best[a]=min(best[a],required-credit);
            }
            return;
        }
        int x=first(left);
        left^=bit(x);
        replay(left,v,size);
        for(int h=0;h<9;h++)v[h]+=weight[x][h];
        replay(left&~adj[x],v,size+total[x]);
    }
};
int main(){
    for(int i=0;i<25;i++){
        Problem q;
        q.read();
        q.reset();
        q.maximal(q.allowed,0,{});
        auto expected=q.best;
        int target=q.peak;
        cout<<q.leaves<<" ";
        q.reset();
        q.replay(q.allowed,{},0);
        assert(expected==q.best && target==q.peak);
        cout<<q.leaves<<" "<<target;
        for(int a:q.best)cout<<" "<<a;
        cout<<endl;
    }
}
