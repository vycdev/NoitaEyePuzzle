// Enumerate large rank subsets containing no whole edge.
// A clique of currently incompatible ranks contributes at most one.
// In the reverse branch order, the bound is valid for each prefix.
#include <iostream>
#include <vector>
#include <array>
#include <algorithm>
#include <cassert>
#include <ctime>
using namespace std;
using Mask=__uint128_t;
inline Mask bit(int v){return Mask(1)<<v;}
inline int first(Mask m){
    auto l=(unsigned long long)m;
    return l?__builtin_ctzll(l):64+__builtin_ctzll(m>>64);
}
inline int sizeOf(Mask m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
using Links=array<Mask,83>;
struct Search {
    int n,threshold,best=0;
    double until;
    long long nodes=0;
    bool complete=true;
    vector<Mask> sets;
    vector<pair<int,int>> pairs[83];
    vector<Mask> edges;
    Links initial{};
    Mask allowed;
    bool reverse;
    void save(Mask chosen,int count){
        if(!threshold && count>best)sets.clear();
        best=max(best,count);
        if(sets.size()>=2000000){complete=false;return;}
        sets.push_back(chosen);
    }
    void visit(Mask pool,Mask chosen,int count,const Links &G){
        if((++nodes&65535)==0 && double(clock())/CLOCKS_PER_SEC>=until){complete=false;return;}
        if(!pool)return;
        int order[83],bound[83],used=0,groups=0;
        Mask rem=pool;
        while(rem){
            Mask clique=rem;groups++;
            while(clique){
                int v=first(clique);
                order[used]=v;bound[used++]=groups;
                rem^=bit(v);clique&=G[v];
            }
        }
        while(used && complete){
            --used;
            int goal=threshold?threshold:best;
            if(count+bound[used]<goal)return;
            int v=order[used];pool^=bit(v);
            Mask next=pool&~G[v];
            if(count+1>=goal)save(chosen|bit(v),count+1);
            if(!next || count+1+sizeOf(next)<goal)continue;
            Links H=G;
            for(auto [a,b]:pairs[v]){
                H[a]|=bit(b);H[b]|=bit(a);
            }
            visit(next,chosen|bit(v),count+1,H);
        }
    }
    void run(int m,int sec){
        double start=double(clock())/CLOCKS_PER_SEC;
        until=start+sec;
        allowed=bit(n)-1;
        vector<array<int,3>> input(m);
        int deg[83]={},order[83],code[83];
        for(auto &e:input) for(int &v:e){cin>>v;deg[v]++;}
        for(int i=0;i<n;i++)order[i]=i;
        sort(order,order+n,[&](int a,int b){return deg[a]==deg[b]?a<b:deg[a]<deg[b];});
        if(reverse)std::reverse(order,order+n);
        for(int i=0;i<n;i++)code[order[i]]=i;
        for(auto e:input){
            Mask x=bit(code[e[0]])|bit(code[e[1]])|bit(code[e[2]]);
            edges.push_back(x);
            int a=first(x);x^=bit(a);
            if(!x){allowed&=~bit(a);continue;}
            int b=first(x);x^=bit(b);
            if(!x){initial[a]|=bit(b);initial[b]|=bit(a);continue;}
            int c=first(x);
            pairs[a].push_back({b,c});pairs[b].push_back({a,c});pairs[c].push_back({a,b});
        }
        visit(allowed,0,0,initial);
        int mininter=83;
        for(auto x:sets)for(auto e:edges)assert((x&e)!=e);
        if(sets.size()<=10000){
            for(auto x:sets)for(auto y:sets)mininter=min(mininter,sizeOf(x&y));
        }
        cout<<complete<<" "<<best<<" "<<sets.size()<<" "<<mininter<<" "<<nodes<<" "<<double(clock())/CLOCKS_PER_SEC-start<<endl;
    }
};
#ifndef HAND_LIBRARY
int main(){
    int n,m,k,sec,rev;
    while(cin>>n>>m>>k>>sec>>rev){
        Search s;s.n=n;s.threshold=k;s.reverse=rev;s.run(m,sec);
    }
}
#endif
