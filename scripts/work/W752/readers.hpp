// The local alternatives refer to actual physical slots. None of the
// scores is used as a logical restriction, only to choose a time cut.
struct RangeScore{
    int lo,hi;
    vector<Interval> options;
};
vector<RangeScore> weights;
template<bool left>
double changes(int v,int parent,int limit,int radius)const{
    const auto& w=weights[v];
    if(left ? limit>=w.hi : limit<=w.lo)return 0;
    int newEnd=left ? w.lo:w.hi;
    int n=0;
    for(auto [l,h]:w.options){
        if(left && l<=limit){++n;newEnd=max(newEnd,min(limit,h));}
        if(!left && h>=limit){++n;newEnd=min(newEnd,max(limit,l));}
    }
    int old=w.hi-w.lo, now=left?newEnd-w.lo:w.hi-newEnd;
    auto weight=[](double n,int width){
        return 1./(n*n*(24.+width));
    };
    double score=weight(max(1,n),now)-weight(w.options.size(),old);
    if(radius)for(int e:incident[v]){
        int u=e==v?q.parent[v]:e;
        if(u==parent)continue;
        int offset=e==v?(left?0:-side):(left?side:0);
        score+=changes<left>(u,v,newEnd+offset,radius-1);
    }
    return score;
}
Cut readerCut(Cut fallback){
    weights.resize(q.N);
    Wire ids{0};
    ids.insert(ids.end(),q.edges.begin(),q.edges.end());
    for(int v:ids){
        auto& w=weights[v];
        w.options.clear();w.lo=INT_MAX;w.hi=0;
        int lastKey=-1;
        auto add=[&](int a,int b,int l,int h){
            int k=a*B+b;
            if(lastKey==k)w.options.back().second=h;
            else w.options.push_back({l,h});
            lastKey=k;
            w.lo=min(w.lo,l);w.hi=max(w.hi,h);
        };
        int child=incident[v].back();
        if(child!=v)eachRun(child,add);
        else for(auto [a,l,h]:states[v])add(a,0,l,h);
    }
    double best=0;
    int at=-1,mid=0;
    for(int v:ids){
        const auto& w=weights[v];
        if(w.hi-w.lo<max(1,side/6) && w.options.size()==1)continue;
        auto tryAt=[&](int x){
            if(x<w.lo || x>=w.hi)return;
            double l=changes<true>(v,-1,x,24),r=changes<false>(v,-1,x+1,24);
            double score=l*r;
            if(score>best){best=score;at=v;mid=x;}
        };
        if(w.options.size()<=6)for(auto [l,h]:w.options){
            tryAt(l-1);tryAt(h);
        }
        tryAt((w.lo+w.hi)/2);
    }
    if(at<0)return fallback;
    timeSplits++;
    return {pairs+at,Wide(mid)};
}
