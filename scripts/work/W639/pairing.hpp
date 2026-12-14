#pragma once
#include "base.hpp"
#include <random>
#include <map>
using M=unsigned __int128;
M bit(int i){return M(1)<<i;}
int sizeOf(M m){return __builtin_popcountll(m)+__builtin_popcountll(m>>64);}
int pick(M m){
    assert(m);
    auto lo=(unsigned long long)m;
    return lo?__builtin_ctzll(lo):64+__builtin_ctzll(m>>64);
}
struct Pairing {
    M g[83]={},pred[83]={},all=0,heads=0;
    int total;
    // Two exact recursions. One matches leaves first, the other
    // splits components then branches at highest degree (W581).
    map<M,int> memo;
    Pairing(const V &y):Pairing(vector<V>{y}){}
    Pairing(const vector<V> &rows,bool fragments=false){
        for(const auto &y:rows)
        for(int j=0;j<int(y.size());j++){
            all|=bit(y[j]);
            if(j)pred[y[j]]|=bit(y[j-1]);
        }
        for(int i=0;i<83;i++)if(all&bit(i))for(int j=0;j<i;j++)if(all&bit(j)){
            bool ok=!(pred[i]&~bit(j)) || !(pred[j]&~bit(i));
            bool a=true,b=true;
            for(const auto &y:rows)for(int k=1;k<int(y.size());k++){
                if(y[k]==i && y[k-1]!=j)a=false;
                if(y[k]==j && y[k-1]!=i)b=false;
            }
            assert(ok==(a||b));
            if(ok){g[i]|=bit(j);g[j]|=bit(i);}
        }
        if(fragments)for(int i=0;i<83;i++)
            if((all&bit(i)) && !pred[i])heads|=bit(i);
        total=checked(all);
    }
    int leaves(M m)const{
        // Start-only vertices can pair with any other present rank.
        // Match exposed vertices of a maximum matching, then pair
        // remaining universal vertices among themselves. split() checks
        // this shortcut independently with ordinary edge branching.
        if(m&heads)return min(sizeOf(m)/2,leaves(m&~heads)+sizeOf(m&heads));
        int add=0;
        while(m){
            int d=84,w=-1;
            for(M q=m;q;q&=q-1){
                int i=pick(q),x=sizeOf(g[i]&m);
                if(x<d){w=i;d=x;if(x<=1)break;}
            }
            m^=bit(w);
            if(!d)continue;
            if(d==1){m^=bit(pick(g[w]&m));add++;continue;}
            int best=leaves(m);
            for(M q=m&g[w];q;q&=q-1)best=max(best,1+leaves(m^bit(pick(q))));
            return best+add;
        }
        return add;
    }
    int split(M m){
        if(!m)return 0;
        auto it=memo.find(m);if(it!=memo.end())return it->second;
        M reach=0,todo=bit(pick(m));
        int d=-1,w=-1;
        while(todo){
            int u=pick(todo);
            reach|=bit(u);todo=(todo|(m&g[u]))&~reach;
            int k=sizeOf(g[u]&m);
            if(k>d){d=k;w=u;}
        }
        int best;
        if(reach!=m)best=split(reach)+split(m^reach);
        else{
            M rem=m^bit(w);best=split(rem);
            for(M q=g[w]&rem;q;q&=q-1)best=max(best,1+split(rem^bit(pick(q))));
        }
        if(memo.size()<200000)memo[m]=best;
        return best;
    }
    int checked(M m){
        int v=leaves(m);assert(split(m)==v);return v;
    }
};
