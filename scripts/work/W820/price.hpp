#pragma once
#include "tight.hpp"
#include <cmath>
#include <unordered_set>
using Cost=long long;
constexpr Cost SCALE=1000000;
using Weights=array<Cost,82>;
inline Cost sum(const Weights& w,Mask group){
    Cost result=0;
    for(Mask f=group;f;f&=f-1)result+=w[first(f)];
    return result;
}
// Separate a violated clique inequality; search heaviest ranks first.
struct Price {
    const Weights& w;
    Budget &budget;
    List order;
    Price(const Weights& v,Budget &b):w(v),budget(b){
        for(int i=0;i<82;i++)order.push_back(i);
        stable_sort(order.begin(),order.end(),[&](int i,int j){return w[i]>w[j];});
    }
    bool possible(const Graph& g,Mask pool, int need, Cost target){
        // Assign independent colors in nonincreasing weight. No clique can
        // take two members of one color. Stop once need colors have appeared.
        Mask blocked[82]{};
        int used=0;
        for(int x:order)if(bit(x)&pool){
            int c=0;
            while(c<used && (blocked[c]&bit(x)))++c;
            blocked[c]|=g.adj[x];
            if(c==used){
                target-=w[x];
                if(++used==need)return target<0;
            }
        }
        return false;
    }
    Mask find(const Graph& g,Mask pool,int need,Cost target){
        budget.tick();
        if(countbits(pool)<need || !possible(g,pool,need,target))return 0;
        for(int x:order)if(bit(x)&pool){
            if(w[x]*need<=target)return 0;
            if(need==1)return bit(x);
            pool^=bit(x);
            Mask tail=find(g,pool&g.adj[x],need-1,target-w[x]);
            if(tail)return tail|bit(x);
            if(countbits(pool)<need)return 0;
        }
        return 0;
    }
};
// Independent proof check. Color by repeatedly extracting entire
// independent sets, sort their maxima. Split on a high-weight member.
struct Proof {
    const Weights& w;
    Budget& budget;
    bool ok(const Graph& g,Mask avail,int n,Cost cap){
        if(!n)return cap>=0;
        if(countbits(avail)<n)return true;
        budget.tick();
        Cost top[82];
        int colors=0, x=last(avail);
        for(Mask remaining=avail;remaining;){
            Cost large=-1000000000000LL;
            for(Mask layer=remaining;layer;){
                int y=last(layer);
                if(w[y]>w[x])x=y;
                large=max(large,w[y]);
                remaining^=bit(y);
                layer&=remaining&~g.adj[y];
            }
            top[colors++]=large;
        }
        if(colors<n)return true;
        sort(top,top+colors,greater<Cost>());
        if(accumulate(top,top+n,Cost(0))<=cap)return true;
        Mask rest=avail^bit(x);
        return ok(g,rest,n,cap) && ok(g,rest&g.adj[x],n-1,cap-w[x]);
    }
};

struct Columns {
    int n;
    vector<Mask> sets;
    unordered_set<Mask,MaskHash> seen;
    List basis;
    double inv[82][82]{},value[82]{},price[82]{};
    int steps=0;
    explicit Columns(int dim):n(dim){
        for(int i=0;i<n;i++){
            add(bit(i));basis.push_back(i);
            inv[i][i]=value[i]=1;
        }
    }
    bool add(Mask m){
        if(!seen.insert(m).second)return false;
        sets.push_back(m);
        return true;
    }
    double weight(Mask v,const double* z)const{
        double total=0;
        for(;v;v&=v-1)total+=z[first(v)];
        return total;
    }
    bool simplex(){
        // Equality cover, each column costs one. Only the integer check
        // below is authoritative, not the floating-point basis.
        while(steps<50000){
            ++steps;
            for(int j=0;j<n;j++){
                price[j]=0;
                for(int i=0;i<n;i++)price[j]+=inv[i][j];
                if(!isfinite(price[j]) || abs(price[j])>1000)return false;
            }
            double best=1.0000001;
            int enter=-1;
            for(int i=0;i<int(sets.size());i++){
                double v=weight(sets[i],price);
                if(v>best){
                    best=v;enter=i;
                    if(steps>4000)break;
                }
            }
            if(enter<0)return true;
            double direction[82]{},ratio=1e20;
            int leave=-1;
            for(int i=0;i<n;i++){
                double x=direction[i]=weight(sets[enter],inv[i]);
                if(x<=1e-8)continue;
                double r=value[i]/x;
                #ifdef STEADY
                if(r<ratio-1e-10 || (abs(r-ratio)<=1e-10 && (leave<0 || (steps<4000?x>direction[leave]:basis[i]<basis[leave])))){
#else
                if(r<ratio-1e-8 || (abs(r-ratio)<=1e-8 && (leave<0 || basis[i]<basis[leave]))){
#endif
                    ratio=r;leave=i;
                }
            }
            if(leave<0 || ratio < -1e-6)return false;
            basis[leave]=enter;
            value[leave]=ratio;
            for(int j=0;j<n;j++)inv[leave][j]/=direction[leave];
            for(int i=0;i<n;i++)if(i!=leave){
                value[i]-=ratio*direction[i];
                for(int j=0;j<n;j++)inv[i][j]-=direction[i]*inv[leave][j];
            }
        }
        return false;
    }
    Weights costs(){
        Weights v{};
        for(int i=0;i<n;i++)v[i]=llround(price[i]*SCALE);
        return v;
    }
};

// Exact cover using only generated columns. Failure is inconclusive.
struct Select {
    const Columns& lp;
    Budget& budget;
    List at[82];
    vector<Mask> path;
    Select(const Columns& sys,Budget& b):lp(sys),budget(b){
        List priority;
        for(int x:lp.basis)priority.push_back(x);
        for(int j=int(lp.sets.size())-1;j>=0;j--)
            if(find(priority.begin(),priority.begin()+lp.n,j)==priority.begin()+lp.n)priority.push_back(j);
        for(int j:priority)for(Mask f=lp.sets[j];f;f&=f-1)at[first(f)].push_back(j);
    }
    bool search(Mask left,int k,const Weights& w){
        if(!left || !k)return !left && !k;
        if(countbits(left)<k)return false;
        budget.tick();
        int n=100000000, r=-1;
        for(Mask f=left;f;f&=f-1){
            int x=first(f),opts=0;
            for(int j:at[x])if(!(lp.sets[j]&~left))++opts;
            if(opts<n){n=opts;r=x;}
        }
        if(!n)return false;
        for(int j:at[r]){
            auto mask=lp.sets[j];
            if(mask&~left)continue;
            if(sum(w,left^mask)>(k-1)*(SCALE+82))continue;
            path.push_back(mask);
            if(search(left^mask,k-1,w))return true;
            path.pop_back();
        }
        return false;
    }
};
