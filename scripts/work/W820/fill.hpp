#pragma once
#include "relax.hpp"

// Positive-only construction. Choose capacities around the number of
// remaining positions per group. Complete and adjust by inter-group swaps.
struct Fill {
    const Instance &s;
    mt19937 gen;
    explicit Fill(const Instance &inst):s(inst),gen(820){}
    int random(int n){return int(gen()%n);}
    int pick(Mask f){
        int i=random(countbits(f));
        while(i--)f&=f-1;
        return first(f);
    }
    bool fits(int m,int y)const{return m==1 || (s.graphs[m].live&bit(y));}
    bool start(Book& book){
        Mask pending=s.active;
        int left=countbits(pending);
        int slack=random(6);
        for(int k=s.k;k>0;k--){
            if(left<k || left>s.upper*k)return false;
            Mask least=0;
            int lim=s.upper;
            for(int y:s.by_size)if(pending&bit(y)){
                if(s.maxsize[y]>lim)break;
                lim=s.maxsize[y];
                least|=bit(y);
            }
            int pivot=least?pick(least):-1;
            int minm=max(1,left-s.upper*(k-1));
            int maxm=min(left-k+1,s.upper);
            int ideal=(left+k-1)/k;
            if(slack>0)ideal+=random(2*slack+1)-slack;
            int size=0;
            for(int m=minm;m<=maxm;m++){
                if(m>1 && !s.graphs[m].live)continue;
                if(pivot>=0 && !fits(m,pivot))continue;
                if(!size || abs(m-ideal)<abs(size-ideal))size=m;
            }
            if(!size)return false;
            Mask core=0;
            Mask pool=pending;
            auto &g=s.graphs[size];
            if(size>1)pool&=g.live;
            if(pivot>=0){
                core=bit(pivot);
                pool&=g.adj[pivot];
            }
            while(pool && countbits(core)<size){
                Mask ties=0;
                int top=s.upper;
                for(int y:s.by_size)if(pool&bit(y)){
                    if(s.maxsize[y]>top)break;
                    ties|=bit(y);top=s.maxsize[y];
                }
                int y=pick(ties);
                core|=bit(y);
                pool&=g.adj[y];
            }
            book.push_back({core,size});
            pending&=~core;
            left-=size;
        }
        // Assign placeholders using unused ranks. These can still have conflicts.
        for(auto &g:book)while(countbits(g.rows)<g.m){
            int y=pick(pending);
            g.rows|=bit(y);pending^=bit(y);
        }
        assert(!pending);
        return true;
    }
    int penalty(int y,int m,Mask rest){
        if(m==1)return 0;
        if(!fits(m,y))return m+2;
        return countbits(rest&~s.graphs[m].adj[y]);
    }
    bool adjust(Book& book,int steps){
        int loc[82]{};
        for(int i=0;i<s.k;i++)for(Mask f=book[i].rows;f;f&=f-1)loc[first(f)]=i;
        for(int iter=0;iter<=steps;iter++){
            Mask bad=0;
            for(int x:s.by_size){
                auto &g=book[loc[x]];
                if(penalty(x,g.m,g.rows^bit(x)))bad|=bit(x);
            }
            if(!bad)return true;
            int x=pick(bad);
            auto &g=book[loc[x]];
            auto base=g.rows^bit(x);
            int old=penalty(x,g.m,base);
            int best=10000;
            Mask opts=0;
            for(int y:s.by_size){
                if(loc[y]==loc[x])continue;
                auto &h=book[loc[y]];
                Mask rest=h.rows^bit(y);
                int price=penalty(y,g.m,base)+penalty(x,h.m,rest)-old-penalty(y,h.m,rest);
                if(price<best){best=price;opts=0;}
                if(price==best)opts|=bit(y);
            }
            if(!opts)break;
            int y=pick(opts);
            book[loc[y]].rows^=bit(y)|bit(x);
            g.rows^=bit(y)|bit(x);
            swap(loc[x],loc[y]);
        }
        return false;
    }
    Book find(int trials,int &attempts){
        for(int i=0;i<trials;i++){
            ++attempts;
            Book book;
            if(start(book) && adjust(book,120)){
                s.verify(book);
                return book;
            }
        }
        return {};
    }
};

