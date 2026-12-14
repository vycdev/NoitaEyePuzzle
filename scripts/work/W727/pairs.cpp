// Two-panel certificates, no selected delays. Input consists of symmetric
// conflict rows, intersected over every start in each endpoint group.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iostream>
#include <vector>
using namespace std;
using B=__uint128_t;
using U=uint64_t;
struct Graph {B row[83]{};};
int n,k;
B bit(int i){return B(1)<<i;}
int pop(B x){return __builtin_popcountll(U(x))+__builtin_popcountll(U(x>>64));}
int low(B x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}
int high(B x){return U(x>>64)?127-__builtin_clzll(U(x>>64)):63-__builtin_clzll(U(x));}
int nextV(B x,bool reverse){return reverse?high(x):low(x);}

B greedy(const Graph& a,const Graph& b,bool reverse){
    B chosen=0,live=bit(n)-1;
    int count=0;
    while(live){
        int i=nextV(live,reverse);
        chosen|=bit(i);
        if(++count>k) return chosen;
        live&=a.row[i]|b.row[i];
    }
    return 0;
}

B improve(const Graph& a,const Graph& b,bool reverse){
    B left=bit(n)-1;
    while(pop(left)>k){
        int degree=0,worst=-1;
        B todo=left;
        while(todo){
            int i=nextV(todo,reverse);
            todo^=bit(i);
            int absent=pop(left & ~(a.row[i]|b.row[i]|bit(i)));
            if(absent>degree){
                degree=absent;
                worst=i;
            }
        }
        if(worst<0) return left;
        left^=bit(worst);
    }
    return 0;
}

int solve(const Graph& a,const Graph& b){
#ifdef REPLAY
    const bool reverse=true;
#else
    const bool reverse=false;
#endif
    B q=greedy(a,b,reverse);
    int which=1;
    if(!q){q=greedy(a,b,!reverse); which=2;}
    if(!q){q=improve(a,b,reverse); which=3;}
    if(!q){q=improve(a,b,!reverse); which=4;}
    if(!q) return 0;
    assert(pop(q)>k);
#ifdef REPLAY
    B common=bit(n)-1;
    for(B left=q;left;left&=left-1){
        int x=low(left);
        common &= a.row[x] | b.row[x] | bit(x);
    }
    assert(!(q & ~common));
#else
    for(B left=q;left;left&=left-1){
        int i=low(left);
        assert(((a.row[i]|b.row[i]) & q)==(q^bit(i)));
    }
#endif
    return which;
}

int main(){
    ios::sync_with_stdio(false);
    int count;
    double limit;
    while(cin>>limit>>n>>k>>count){
        assert(1<=n && n<=83 && 1<=k && k<=n);
        vector<vector<Graph>> panels(count);
        for(auto& panel:panels){
            int m;
            cin>>m;
            panel.resize(m);
            for(auto& g:panel){
                U weight;cin>>weight;
                assert(weight>0);
                for(int i=0;i<n;++i){
                    U a,b;cin>>a>>b;
                    g.row[i]=B(a)|(B(b)<<64);
                    assert(g.row[i]<bit(n) && !(g.row[i]&bit(i)));
                    for(int j=0;j<i;++j) assert(bool(g.row[i]&bit(j))==bool(g.row[j]&bit(i)));
                }
            }
        }
        for(int p=0;p<count;++p) for(int r=p+1;r<count;++r){
            U bins[5]{};
            for(auto& a:panels[p]){
                if(double(clock())/CLOCKS_PER_SEC>=limit) return 3;
                for(auto& b:panels[r]) ++bins[solve(a,b)];
            }
            cout<<p<<" "<<r;
            for(auto c:bins) cout<<" "<<c;
            cout<<" "<<double(clock())/CLOCKS_PER_SEC<<endl;
        }
    }
}
