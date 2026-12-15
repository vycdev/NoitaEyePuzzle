#pragma once
#include "relax.hpp"

// Clique of at least need vertices induced by pool. One version colors
// greedily, the other branches on a whole independent set at a time.
struct Clique {
    Budget &b;
    bool reverse;
    bool ordered(const Graph& g,Mask pool,int need){
        if(need<=1)return need==0 || pool;
        if(countbits(pool)<need)return false;
        b.tick();
        int vertices[82],bounds[82],n=0,c=0;
        for(Mask avail=pool;avail;){
            ++c;
            for(Mask layer=avail;layer;){
                int y=first(layer);
                layer&=~(g.adj[y]|bit(y));
                avail^=bit(y);
                vertices[n]=y;bounds[n++]=c;
            }
        }
        for(int i=n-1;i>=0 && bounds[i]>=need;i--){
            int x=vertices[i];
            pool^=bit(x);
            if(ordered(g,pool&g.adj[x],need-1))return true;
        }
        return false;
    }
    bool layer(const Graph& g,Mask pool,int need){
        while(need>0){
            if(countbits(pool)<need || colors(g,pool,true)<need)return false;
            b.tick();
            Mask avail=pool;
            while(avail){
                int x=last(avail);
                pool^=bit(x);
                avail&=pool&~g.adj[x];
                if(layer(g,pool&g.adj[x],need-1))return true;
            }
        }
        return true;
    }
    bool exists(const Graph& g,Mask pool,int need){
        if(!need)return true;
        return reverse ? layer(g,pool,need) : ordered(g,pool,need);
    }
    void tighten(Instance& s){
        s.maxsize.assign(s.n,1);
        s.upper=1;
        s.active=0;
        s.by_size.clear();
        for(int m=2;m<=s.L;m++){
            auto &g=s.graphs[m];
            Mask original=g.live;
            if(!original)continue;
            if(!exists(g,original,m)){g.live=0;continue;}
            for(Mask f=original;f;f&=f-1){
                int x=first(f);
                if(!exists(g,original&g.adj[x],m-1))g.live^=bit(x);
                else s.maxsize[x]=m;
            }
            s.upper=m;
            s.active|=g.live;
        }
        s.singles=(bit(s.n)-1)^s.active;
        s.forced=countbits(s.singles);s.k=s.A-s.forced;
        for(int m=2;m<=s.upper;m++)
            for(int y=0;y<s.n;y++)if(s.maxsize[y]==m)s.by_size.push_back(y);
    }
};
