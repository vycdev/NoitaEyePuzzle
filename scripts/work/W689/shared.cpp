// Exclude arbitrary synchronized draws. Fast cumulative screen and separate
// backward binary32 check. All credited leaves pass both tests.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstring>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Cards=vector<int>;
using Limits=array<double,83>;
using Data=array<float,83>;
using Range=pair<double,double>;
using Set=vector<Range>;
struct Box { int a,b; float low,high; };
struct Query {
    Cards deck, origins;
    bool keep;
    vector<Cards> lines; // last frame label at 0, target at 1+t
    int clocks;
};

// Fast screening calculation. For each origin r, bound the two cumulative
// sums divided by total weight, padded for rounding. This stage may miss a
// contradiction. Its output never suffices for credit.
Set plausible(const Query& q,const Cards& line,int t,Box b) {
    int prev=line[t],target=line[t+1];
    if(target==prev) return {};
    Limits lo,hi;
    lo.fill(1);hi.fill(1);
    lo[prev]=hi[prev]=0;
    int seen=0;
    for(int j=t;j>0;j--) {
        int c=line[j];
        if(c==prev) continue;
        int k=q.keep ? seen++:t-j;
        if(k>=b.b) break;
        lo[c]*=b.low;
        if(k<b.a) hi[c]*=b.high;
    }
    const double L=accumulate(lo.begin(),lo.end(),0.);
    const double H=accumulate(hi.begin(),hi.end(),0.);
    if(L==0) return {{0,1}};
    Limits left,right;
    int pos=find(q.deck.begin(),q.deck.end(),target)-q.deck.begin();
    double x=0,y=hi[target];
    for(int j=0;j<83;j++) {
        int r=(pos+83-j)%83;
        if(j) {
            x+=lo[q.deck[r]];
            y+=hi[q.deck[r]];
        }
        left[r]=max(0.,x/H-.00004);
        right[r]=min(1.,y/L+.00004);
    }
    Set vals;
    for(int r:q.origins) {
        vals.emplace_back(left[r],right[r]);
        int first=q.deck[r]==prev?q.deck[(r+1)%83]:q.deck[r];
        if(first==target) vals.emplace_back(.99996,1.);
    }
    sort(vals.begin(),vals.end());
    Set joined;
    for(auto p:vals) {
        if(joined.empty() || joined.back().second<p.first) joined.push_back(p);
        else joined.back().second=max(joined.back().second,p.second);
    }
    return joined;
}

bool screen(const Query& q,int t,Box b) {
    Set common={{0.,1.}};
    for(auto& line:q.lines) {
        auto parts=plausible(q,line,t,b);
        Set next;
        size_t j=0;
        for(auto p:common) {
            while(j<parts.size() && parts[j].second<p.first) ++j;
            for(size_t k=j;k<parts.size() && parts[k].first<=p.second;k++)
                next.emplace_back(max(p.first,parts[k].first),min(p.second,parts[k].second));
        }
        if(next.empty()) return true;
        common.swap(next);
    }
    return false;
}

// For a failed comparison the remaining value is fl(u-w). Enclose its
// preimage by expanding one representable step before the inverse addition.
// Rounding the addition is safe by monotonicity and fl(u)==u.
float adj(float x,int direction) {
    assert(x>=0 && isfinite(x));
    if(x==0 && direction<0) return 0;
    uint32_t v;
    memcpy(&v,&x,4);
    v+=direction;
    memcpy(&x,&v,4);
    return x;
}

Set backward(const Query& q,const Cards& line,int t,Box b) {
    const int prev=line.at(t),target=line.at(t+1);
    if(prev==target) return {};
    Cards h(line.begin()+1,line.begin()+1+t);
    if(q.keep) h.erase(remove(h.begin(),h.end(),prev),h.end());
    auto weights=[&](int count,float strength) {
        Data w;
        w.fill(1.f/82);
        int start=max(0,int(h.size())-count);
        for(int j=start;j<int(h.size());j++)
            if(h[j]!=prev) w[h[j]]*=strength;
        return w;
    };
    Data low=weights(b.b,b.low),high=weights(b.a,b.high);
    Set options;
    for(int r:q.origins) {
        Cards cards;
        cards.reserve(82);
        for(int j=r;j<r+83;++j) if(q.deck[j%83]!=prev) cards.push_back(q.deck[j%83]);
        assert(cards.size()==82);
        float sumLo=0,sumHi=0;
        for(int c:cards) {
            sumLo+=low[c];
            sumHi+=high[c];
        }
        if(sumLo==0 || !isfinite(1.f/sumLo)) return {{0.,1.}};
        float normLo=1.f/sumHi,normHi=1.f/sumLo;
        int j=find(cards.begin(),cards.end(),target)-cards.begin();
        assert(j<82);
        float left=0,right=high[target]*normHi;
        auto undo=[&](int i) {
            int v=cards[i];
            float minimum=low[v]*normLo;
            left=max(adj(minimum,1),adj(left,-1)+minimum);
            right=adj(right,1)+high[v]*normHi;
        };
        for(int i=j-1;i>=0;i--) undo(i);
        if(left<=1 && left<=right) options.emplace_back(left,min(1.f,right));
        if(j==0) {
            left=0;right=1;
            for(int i=81;i>=0;--i) undo(i);
            if(left<=1) options.emplace_back(left,1.);
        }
    }
    return options;
}

bool conflict(const Query& q,int t,Box b) {
    // Independent sweep. At a shared endpoint additions precede removals.
    vector<pair<double,int>> events;
    int m=0;
    for(auto& line:q.lines) {
        auto vals=backward(q,line,t,b);
        if(vals.empty()) return true;
        for(auto p:vals) {
            events.emplace_back(p.first,-(m+1));
            events.emplace_back(p.second,m+1);
        }
        ++m;
    }
    sort(events.begin(),events.end());
    int active=0;
    vector<int> at(m+1,0);
    for(auto [v,k]:events) {
        if(k<0) {
            if(!at[-k]++) ++active;
            if(active==m) return false;
        } else if(!--at[k]) --active;
    }
    return true;
}

struct Tally {
    int nodes=0,open=0,leaves=0,deepest=0,checks=0,extra=0;
    array<int,48> clocks{};
};

void cover(const Query& q,Box b,Tally& result,int depth=0) {
    ++result.nodes;
    result.deepest=max(result.deepest,depth);
    for(int t=0;t<q.clocks;t++) {
        if(screen(q,t,b)) {
            ++result.checks;
            if(conflict(q,t,b)) {
                ++result.clocks[t];
                ++result.leaves;
                return;
            }
            ++result.extra;
        }
    }
    if(depth>=22 || result.nodes>=5000) {++result.open;return;}
    if(b.a<b.b && (b.b-b.a)*(1-b.low)>=(b.high-b.low)*max(1,(b.a+b.b)/2)) {
        int cut=(b.a+b.b)/2;
        cover(q,{b.a,cut,b.low,b.high},result,depth+1);
        cover(q,{cut+1,b.b,b.low,b.high},result,depth+1);
    } else {
        float mid=(b.low+b.high)/2;
        cover(q,{b.a,b.b,b.low,mid},result,depth+1);
        cover(q,{b.a,b.b,mid,b.high},result,depth+1);
    }
}

#ifndef LIBRARY_ONLY
int main() {
    int n,keep,clocks,size,spread;
    while(cin>>n>>keep>>clocks>>size>>spread) {
        Query q;
        q.clocks=clocks;q.keep=keep;
        for(int x=0;x<size;x++) q.origins.push_back(spread?83*x/size:x);
        q.deck.resize(83);
        for(auto& v:q.deck) cin>>v;
        q.lines.resize(n);
        for(auto& row:q.lines) {
            row.resize(clocks+1);
            for(auto& v:row) cin>>v;
        }
        assert(cin && clocks>0 && clocks<=48);
        Tally result;
        cover(q,{0,clocks-1,0.f,1.f},result);
        assert(result.nodes==2*(result.leaves+result.open)-1);
        cout<<result.nodes<<" "<<result.leaves<<" "<<result.open<<" "<<result.deepest
            <<" "<<result.checks<<" "<<result.extra;
        for(int j:result.clocks)cout<<" "<<j;
        cout<<endl;
    }
}
#endif
