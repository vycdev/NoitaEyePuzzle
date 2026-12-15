#pragma once
#include "tight.hpp"
#include "fill.hpp"

// A failed heuristic construction says nothing. The only output that
// receives positive credit is a checked disjoint cover with no placeholders.
struct Joint : Fill {
    Maximum &high;
    Budget &budget;
    Mask hard;
    Joint(const Instance& z, Maximum& h,Mask mask):Fill(z),high(h),budget(h.budget),hard(mask){}

    void partial(Mask rest, Mask chosen, Mask pool,int left,int k,int size, Book& candidates){
        budget.tick();
        if(countbits(rest^chosen)<=left-size && high.dp(rest^chosen,k-1)>=left-size)
            candidates.push_back({chosen,size});
        if(countbits(chosen)==size)return;
        while(pool){
            int x=first(pool);
            pool^=bit(x);
            partial(rest,chosen|bit(x),pool&s.graphs[size].adj[x],left,k,size,candidates);
        }
    }
    bool shape(Book& out){
        Mask rest=hard;
        int left=countbits(s.active);
        for(int k=s.k;k>0;k--){
            Book candidates;
            int y=rest?high.pivot(rest):-1;
            for(int size=max(1,left-s.upper*(k-1));size<=min(s.upper,left+1-k);size++){
                auto &g=s.graphs[size];
                if(size>1 && !g.live)continue;
                if(y<0){candidates.push_back({0,size});continue;}
                if(!fits(size,y))continue;
                partial(rest,bit(y),rest&g.live&g.adj[y],left,k,size,candidates);
            }
            if(candidates.empty())return false;
            Group best{};
            int score=-10000;
            for(const auto &candidate:candidates){
                int distance=abs(candidate.m-(left+k-1)/k);
                int price=2*countbits(candidate.rows)-distance+random(15);
                if(price>score){best=candidate;score=price;}
            }
            out.push_back(best);
            rest^=best.rows;
            left-=best.m;
        }
        assert(!rest && !left);
        return true;
    }
    Mask clique(int m,Mask pool, int need,int& ticks){
        if(!need)return 0;
        budget.tick();
        if(++ticks>512 || countbits(pool)<need)return 0;
        auto& g=s.graphs[m];
        if(need>6 && colors(g,pool,false)<need)return 0;
        while(countbits(pool)>=need && ticks<=512){
            Mask ties=0;
            int high=-1;
            for(Mask f=pool;f;f&=f-1){
                int y=first(f),score=countbits(g.adj[y]&pool)+random(4);
                if(score>high){ties=0;high=score;}
                if(score==high)ties|=bit(y);
            }
            int y=pick(ties);
            pool^=bit(y);
            Mask tail=clique(m,pool&g.adj[y],need-1,ticks);
            if(tail || need==1)return tail|bit(y);
        }
        return 0;
    }
    bool complete(Book& book){
        Mask free=s.active^hard;
        shuffle(book.begin(),book.end(),gen);
        stable_sort(book.begin(),book.end(),[](Group a,Group b){return a.m>b.m;});
        for(auto &g:book){
            int need=g.m-countbits(g.rows);
            if(!need)continue;
            Mask pool=g.m>1?free&s.graphs[g.m].live:free;
            for(Mask f=g.rows;f;f&=f-1)pool&=s.graphs[g.m].adj[first(f)];
            int ticks=0;
            Mask extra=clique(g.m,pool,need,ticks);
            if(!extra){
                if(g.m>8 && random(3))return false;
                while(need--){
                    int y=pick(pool?pool:free);
                    g.rows|=bit(y);
                    free^=bit(y);
                    pool&=free&s.graphs[g.m].adj[y];
                }
            }else{
                g.rows|=extra;
                free^=extra;
            }
        }
        assert(!free);
        return adjust(book,120);
    }
    Book generate(int trials,int &attempts){
        for(int i=0;i<trials;i++){
            ++attempts;
            Book book;
            if(shape(book) && complete(book)){
                s.verify(book);
                return book;
            }
        }
        return {};
    }
};
