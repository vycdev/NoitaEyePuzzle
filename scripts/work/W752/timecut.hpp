// Included in Add. Estimate each half's effect on neighboring times.
// All estimates merely choose a partition and can never prune a state.
struct Window{
    int low,high,mid,gap;
};
vector<Window> bounds;
bool timeFirst=false;
int timeSplits=0,timeDepth=8;
template<bool left>
double effect(int v,int parent,int limit,int radius)const{
    const auto& w=bounds[v];
    if(left ? limit>=w.high : limit<=w.low)return 0;
    int newEnd=left ? w.low:w.high;
    for(auto x:states[v]){
        if(left && x.l<=limit)newEnd=max(newEnd,min(limit,x.h));
        if(!left && x.h>=limit)newEnd=min(newEnd,max(limit,x.l));
    }
    int old=w.high-w.low, now=left?newEnd-w.low:w.high-newEnd;
    // Large effects on a narrow bottleneck are especially valuable.
    double weight=double(old-now)/((old+20.)*(now+20.));
    if(radius)for(int e:incident[v]){
        int u=e==v?q.parent[v]:e;
        if(u==parent)continue;
        int offset=e==v?(left?0:-side):(left?side:0);
        weight+=effect<left>(u,v,newEnd+offset,radius-1);
    }
    return weight;
}
Cut timeline(Cut fallback){
    bounds.resize(q.N);
    Wire ids{0};
    ids.insert(ids.end(),q.edges.begin(),q.edges.end());
    Runs runs;
    for(int v:ids){
        runs.clear();
        for(auto x:states[v])runs.push_back({x.l,x.h});
        normalize(runs);
        auto& w=bounds[v];
        w.low=runs.front().first;w.high=runs.back().second;
        w.mid=(w.low+w.high)/2;w.gap=0;
        for(int i=1;i<int(runs.size());i++){
            int d=runs[i].first-runs[i-1].second;
            if(d>w.gap){w.mid=runs[i-1].second;w.gap=d;}
        }
    }
    double best=0;
    int at=-1;
    for(int v:ids){
        auto w=bounds[v];
        if(w.high-w.low<max(1,side/6))continue;
        double l=effect<true>(v,-1,w.mid,12);
        double r=effect<false>(v,-1,w.mid+1,12);
        double score=l*r;
        if(score>best){best=score;at=v;}
    }
    if(at<0)return fallback;
    timeSplits++;
    return {pairs+at,Wide(bounds[at].mid)};
}
void branch(Cut c,bool first){
    if(c.key<pairs){
        restrictTo(c.key,first?c.mask:domain[c.key]^c.mask);
        return;
    }
    int v=c.key-pairs;
    Space keep;
    for(auto x:states[v]){
        if(first)x.h=min(x.h,int(c.mask));
        else x.l=max(x.l,int(c.mask)+1);
        if(x.l<=x.h)keep.push_back(x);
    }
    assert(!keep.empty() && keep!=states[v]);
    update(v,keep);
}
