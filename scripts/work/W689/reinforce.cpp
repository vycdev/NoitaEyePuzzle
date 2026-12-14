// Fixed-stream bank test above 1. Keep finite proofs only.
#define LIBRARY_ONLY
#include "proof.cpp"
#include <limits>

// The first exposed item, two events back, may dominate. Even if the
// last two endpoints for H differ, at this event there is only one item.
bool third(const Trial& t,Box b,Result& r) {
    ++r.verified;
    auto x=enclose(t,t.events[2],b);
    r.push(x);r.push(x>>64);
    if(!x) {
        ++r.missing;
        return true;
    }
    return false;
}

void growth(const Trial& t,Box b,int depth,Result& r) {
    ++r.nodes;r.depth=max(depth,r.depth);
    if(third(t,b,r) || (b.high<=65536 && certify(t,b,r))) {
        ++r.leaves;
        r.largestH=max(r.largestH,b.b-b.a);
        return;
    }
    if(depth>=32 || r.nodes>=60000) {
        ++r.unsupported;
        return;
    }
    // A frequency n multiplies the uncertainty in log(k) by n.
    double weight=log(b.high/double(b.low))*max(1,(b.a+b.b)/2);
    double duration=(b.b-b.a)*log(double(b.high));
    if(b.a<b.b && duration>=weight && enclose(t,t.events[2],{b.a,b.b,b.low,b.low})) {
        int h=(b.a+b.b)/2;
        growth(t,{b.a,h,b.low,b.high},depth+1,r);
        growth(t,{h+1,b.b,b.low,b.high},depth+1,r);
    } else {
        float mid=float(.5*(double(b.low)+b.high));
        if(mid<=b.low || mid>=b.high) {
            ++r.unsupported;
            return;
        }
        growth(t,{b.a,b.b,b.low,mid},depth+1,r);
        growth(t,{b.a,b.b,mid,b.high},depth+1,r);
    }
}

int main() {
    int keep,seed;
    while(cin>>keep>>seed) {
        Trial t;
        t.keep=keep;
        t.deck.resize(83);
        for(int& v:t.deck)cin>>v;
        int n,prev;
        cin>>n>>prev;
        Cards history;
        for(int j=0;j<n;j++) {
            int v;
            cin>>v;
            seed=int((16807LL*seed)%M);
            t.events.push_back({seed,prev,v,history});
            history.push_back(v);
            prev=v;
        }
        assert(cin && n>3);
        Result r;
        // H=0 (and slice H=1) is uniform for all factors. The separate
        // suppression test already covers that program at k=1.
        for(int power=0;power<128;power++) {
            float l=ldexpf(1,power);
            float h=power==127 ? numeric_limits<float>::max():2*l;
            growth(t,{keep?1:2,n-1,l,h},0,r);
        }
        assert(r.nodes+128==2*(r.leaves+r.unsupported));
        r.report();
    }
}
