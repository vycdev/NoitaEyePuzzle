// Traversal B. No differential reference: use inverse y histories, then project
// absolute ranks into residue and parity bits. Place from late clocks first.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <ctime>
#include <iomanip>
#include <iostream>
#include <vector>
#include <string>
using namespace std;
using bits=uint64_t;
using Rows=vector<vector<int>>;
using Constraint=pair<bits,bits>;
vector<Constraint> projected(const Rows& Y,int a,int b){
    int h=0;
    for(auto& row:Y) h=max(h,(int)row.size());
    vector<array<bits,2>> hit(h,{0,0});
    for(auto& row:Y){
        int x[180]={};
        for(int t=0;t<int(row.size());t++){
            x[t+2]=(row[t]+82*164-a*x[t+1]-b*x[t])%82;
            hit[t][x[t+2]%2]|=bits(1)<<(x[t+2]%41);
        }
    }
    vector<Constraint> out;
    for(int t=h-1;t>=0;t--) out.emplace_back(hit[t][0]|hit[t][1],hit[t][0]&hit[t][1]);
    return out;
}
static constexpr bits ALL=(bits(1)<<41)-1;
inline int count1(bits k){return __builtin_popcountll(k);}
struct Level{
    array<bits,41> span,both;
    int repeated;
    int where[5];
    void make(bits p,bits q){
        for(int i=0;i<41;i++){
            span[i]=p;both[i]=q;
            p=(p>>1)|((p&1)<<40);
            q=(q>>1)|((q&1)<<40);
        }
        repeated=0;
        while(q){where[repeated++]=__builtin_ctzll(q);q&=q-1;}
    }
};
struct Search{
    long long budget,visited;
    int total,dual,N;
    Level levels[180];
    template<bool mixed>
    int place(int i,bits space,bits extra){
        if(i==N) return 1;
        if(++visited>budget) return 2;
        auto& table=levels[i];
        // Track the still unused residues, separately for both costs.
        int free=dual-(41-count1(extra));
        if(mixed && table.repeated>free){
            // A new collision must coincide with one of the previously
            // doubled sites. Enumerate these pairings directly.
            bits full=ALL^extra;
            bits possible=0;
            while(full){
                int y=__builtin_ctzll(full);full&=full-1;
                for(int j=0;j<=free;j++){
                    int k=table.where[j]-y;
                    possible|=bits(1)<<(k<0?k+41:k);
                }
            }
            while(possible){
                int k=__builtin_ctzll(possible);possible&=possible-1;
                bits p=space&~table.span[k],d=extra&~table.both[k];
                if(count1(d)<41-dual || count1(p)+count1(d)<82-total) continue;
                int ans=place<mixed>(i+1,p,d);
                if(ans || (p==space && d==extra)) return ans;
            }
        }else{
            for(int k=0;k<41;k++){
                bits p=space&~table.span[k];
                bits d=mixed?(extra&~table.both[k]):ALL;
                if(count1(p)+count1(d)<82-total) continue;
                int ans=place<mixed>(i+1,p,d);
                if(ans || (p==space && d==extra)) return ans;
            }
        }
        return 0;
    }
    template<bool mixed>
    int run(const vector<Constraint>& rows,int cost,int bound,long long cap){
        visited=0;budget=cap;total=cost;dual=bound;
        vector<Constraint> sorted[64];
        for(auto [p,q]:rows){
            if(!mixed) q=0;
            if(count1(q)>dual || count1(p)+count1(q)>total) return 0;
            if(count1(p)==1 && !q) continue;
            sorted[count1(q)*10+count1(p)].push_back({p,q});
        }
        N=0;
        for(int score=63;score>=0;score--)
            for(auto& [p,q]:sorted[score]) levels[N++].make(p,q);
        if(!N)return 1;
        return place<mixed>(1,ALL^levels[0].span[0],ALL^levels[0].both[0]);
    }
};
#include "proj_driver.hpp"
