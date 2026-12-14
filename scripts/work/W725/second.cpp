// m=2 audit. Use only a fixed-size subset of the necessary singletons.
// Deliberately discard the bit on each predecessor constraint and any
// excess multiplicities. Use a maximal matching + uncovered y instead.
#include <iostream>
#include <algorithm>
#include <bitset>
#include <vector>
#include <array>
#include <cassert>
#include <numeric>
using namespace std;
using B=bitset<82>;
struct Pattern {
    B in, out;
    vector<B> clauses;
    int symbol;
};
struct Proof {
    vector<Pattern> list;
    vector<B> all;
    int table[2][2][82],n,limit,cap;
    int64_t nodes=0;
    int high=0;
    vector<int> chosen;
    bool possible(B forced, B blocked) {
        if(int(forced.count())>limit)return false;
        int cost=int(forced.count());
        B occupied=forced;
        for(int idx:chosen) {
            for(B pair:list[idx].clauses) {
                if((pair&occupied).any())continue;
                pair &= ~blocked;
                if(pair.none() || ++cost>limit)return false;
                occupied |= pair;
            }
        }
        for(B domain:all) {
            if((domain&occupied).any())continue;
            domain &= ~blocked;
            if(domain.none() || ++cost>limit)return false;
            occupied|=domain;
        }
        return true;
    }
    int check(int from,int need,B yes,B no) {
        if(nodes>=cap)return -1;
        ++nodes;
        high=max(high,int(chosen.size()));
        if(need<=0)return 1;
        // List in decreasing successor fanout, largest first. One option per y.
        for(int idx=from;idx<int(list.size());++idx) {
            const auto &p=list[idx];
            if(p.symbol<need)break;
            if((yes&p.out).any()||(no&p.in).any())continue;
            chosen.push_back(idx);
            if(possible(yes|p.in,no|p.out)){
                int k=idx+1;
                while(k<int(list.size()) && list[k].symbol==p.symbol)++k;
                int ret=check(k,need-1,yes|p.in,no|p.out);
                if(ret)return ret;
            }
            chosen.pop_back();
        }
        return 0;
    }
    void run(){
        int count;cin>>count;
        for(auto &a:table)for(auto &b:a)for(int i=0;i<n;++i)cin>>b[i];
        vector<vector<int>> seqs(count);
        array<B,82> next{},prev{};
        B seen;
        for(auto &s:seqs) {
            int k;cin>>k;
            s.resize(k);
            for(auto &v:s){cin>>v;seen.set(v);}
            for(int j=1;j<k;++j) {
                next[s[j-1]].set(s[j]);
                prev[s[j]].set(s[j-1]);
            }
        }
        vector<int> order;
        for(int x=n-1;x>=0;--x)if(seen[x])order.push_back(x);
        stable_sort(order.begin(),order.end(),[&](int a,int b){return next[a].count()>next[b].count();});
        int left=int(order.size());
        for(int y:order){
            B domain;
            for(auto &a:table)for(auto &b:a)domain.set(b[y]);
            all.push_back(domain);
            for(int bit=1;bit>=0;--bit)for(int old=0;old<2;++old)for(int last=0;last<2;++last) {
                Pattern p{};
                p.symbol=left;
                p.in.set(table[old][last][y]);
                for(int i=0;i<2;++i)for(int j=0;j<2;++j) {
                    if(i!=old || j!=last)p.out.set(table[i][j][y]);
                }
                for(int z=n-1;z>=0;--z) {
                    if(next[y][z])p.in.set(table[last][bit][z]);
                    if(prev[y][z]){
                        B clause;
                        for(auto &a:table)clause.set(a[old][z]);
                        p.clauses.push_back(clause);
                    }
                }
                if(!(p.in&p.out).any())list.push_back(p);
            }
            --left;
        }
        int target=2*int(order.size())-4*limit;
        int result=check(0,target,B(),B());
        cout<<result<<' '<<nodes<<' '<<high<<' '<<target<<' '<<list.size()<<'\n';
    }
};
int main(){
    ios::sync_with_stdio(false);cin.tie(nullptr);
    for(;;) {
        Proof a;
        if(!(cin>>a.n>>a.limit>>a.cap))break;
        a.run();
    }
}
