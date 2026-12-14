// Vertices here are occurrences, not labels. Retaining just one event per
// label yields a subgraph for lower bounds, never a feasibility test.
struct EventBank {
    Graph skips;
    int score[N];
    Mask buckets[N]{};
    Mask used=0;
    EventBank(){fill(score,score+N,-1);}
    void add(int x,Mask s){
        int rank=sizeOf(s);
        if(rank>score[x]){
            skips[x]=s;
            score[x]=rank;
        }
    }
    void sortEvents(){
        for(int x=0;x<N;++x) if(score[x]>=0){
            assert(!(skips[x]&bit(x)));
            buckets[score[x]]|=bit(x);
            used|=bit(x);
        }
    }
    // A prior selected event (y,T) with x absent from T can be joined
    // by (x,S) only if S contains y. Propagate precisely those obligations.
    Mask greedy()const{
        Graph required{};
        Mask selected=0;
        int n=0;
        for(int rank=N-1;rank>=0;--rank) for(Mask z=buckets[rank];z;z&=z-1){
            int x=first(z);
            if(required[x]&~skips[x]) continue;
            selected|=bit(x);
            if(++n==38) return selected;
            Mask missing=used & ~selected & ~skips[x];
            for(;missing;missing&=missing-1) required[first(missing)]|=bit(x);
        }
        return selected;
    }
    Mask improve(Mask best)const{
        Mask left=used;
        while(sizeOf(left)>sizeOf(best)){
            int high=0,worst=-1;
            for(Mask r=left;r;r&=r-1){
                int x=first(r),d=0;
                for(Mask j=left & ~skips[x] & ~bit(x);j;j&=j-1)
                    d+=!(skips[first(j)] & bit(x));
                if(d>high){high=d;worst=x;}
            }
            if(!high) return left;
            left^=bit(worst);
        }
        return best;
    }
    void verify(Mask q)const{
        assert(!(q&~used));
        for(Mask r=q;r;r&=r-1){
            int x=first(r);
            // Every later y not blocked by x must explicitly block x.
            for(Mask z=(r&(r-1)) & ~skips[x];z;z&=z-1)
                assert(skips[first(z)]&bit(x));
        }
    }
};

int findClique(const vector<Path>& paths){
    EventBank bank;
    for(auto& path:paths) for(size_t t=1;t<path.word.size();++t)
        bank.add(path.word[t],path.masks[t]);
    bank.sortEvents();
    Mask q=bank.greedy();
    if(sizeOf(q)<38) q=bank.improve(q);
    bank.verify(q);
    return min(38,sizeOf(q));
}
