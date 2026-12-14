// W689. Interval refutations. The cumulative proposal is only a speed heuristic.
// Every credited leaf is proved with actual binary32 comparisons in enclose().
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <vector>
#include <numeric>
using namespace std;
using Mask=unsigned __int128;
using Cards=vector<int>;
using Row=array<float,83>;
constexpr int M=2147483647;
constexpr float base=1.f/82;
constexpr Mask all=(Mask(1)<<83)-1;
constexpr int goal=38;
struct Box { int a,b; float low,high; };
struct Event {
    int z,prev,target; // advanced state, last label, observed label
    Cards past;        // chronological payload, through last label
};
struct Trial {
    Cards deck;
    bool keep;
    vector<Event> events;
};

// Propose possible starts by walking backwards from the target. Include
// a generous numerical margin. No reliance on its size for proof.
Mask propose(const Trial& t,const Event& e,Box b) {
    if(e.prev==e.target) return 0;
    Row L,H;
    L.fill(base); H.fill(base);
    int end=e.past.size(),n=0;
    for(int j=end-1;j>=0;j--) {
        int v=e.past[j];
        if(v==e.prev) continue;
        int offset=t.keep ? n++ : end-j-1;
        if(offset>=b.b) break;
        if(b.high<=1) {
            L[v]*=b.low;
            if(offset<b.a) H[v]*=b.high;
        } else {
            assert(b.low>=1);
            H[v]*=b.high;
            if(offset<b.a) L[v]*=b.low;
        }
    }
    L[e.prev]=H[e.prev]=0;
    double lo=accumulate(L.begin(),L.end(),0.);
    double hi=accumulate(H.begin(),H.end(),0.);
    if(!isfinite(hi)) return all;
    double u=float(e.z*4.656612875e-10);
    double upper=(u+.00004)*hi,lower=(u-.00004)*lo;
    double before=0.,through=H[e.target];
    int r=find(t.deck.begin(),t.deck.end(),e.target)-t.deck.begin();
    Mask result=0;
    for(int j=0;j<83;++j) {
        int v=t.deck[r];
        if(j) {
            before+=L[v];
            through+=H[v];
        }
        if(before>upper) break;
        if(through>=lower || (before==0 && u>.99996)) result|=Mask(1)<<r;
        r=r==0 ? 82:r-1;
    }
    return result;
}

// Independent proof. Determine the two endpoint histories by forward
// compaction and truncation. For each physical order, bound operations
// in the same order as the sampler, with IEEE-754 round-to-nearest.
Row endpoint(const Event& e,int count,float k,bool keep) {
    Row val;
    val.fill(base);
    Cards h=e.past;
    if(keep) h.erase(remove(h.begin(),h.end(),e.prev),h.end());
    int skip=max(0,int(h.size())-count);
    for(int i=skip;i<int(h.size());i++) {
        int v=h[i];
        if(v!=e.prev) val[v]*=k;
    }
    return val;
}

Mask enclose(const Trial& t,const Event& e,Box b) {
    if(e.target==e.prev) return 0;
    bool growth=b.high>1;
    assert(!growth || b.low>=1);
    Row low=endpoint(e,growth?b.a:b.b,b.low,t.keep);
    Row high=endpoint(e,growth?b.b:b.a,b.high,t.keep);
    float u=static_cast<float>(double(e.z)*4.656612875e-10);
    Mask ok=0;
    Cards row=t.deck;
    for(int r=0;r<83;r++) {
        if(r) rotate(row.begin(),row.begin()+1,row.end());
        float sl=0,sh=0;
        for(int v:row) if(v!=e.prev) {
            sl+=low[v];
            sh+=high[v];
        }
        if(sl==0 || !isfinite(sh) || !isfinite(1.f/sl)) return all; // conservative
        const float scaleL=1.f/sh,scaleH=1.f/sl;
        float a=u,c=u;
        int first=row[0]==e.prev?row[1]:row[0];
        bool possible=false,forced=false;
        for(int v:row) if(v!=e.prev) {
            float l=low[v]*scaleL,h=high[v]*scaleH;
            if(v==e.target && h>=a) {
                possible=true;
                break;
            }
            if(l>=c) {
                forced=true;
                break;
            }
            if(v==e.target && first!=v) break;
            a=max(0.f,a-h);
            c-=l;
        }
        if(possible || (first==e.target && !forced)) ok|=Mask(1)<<r;
    }
    return ok;
}

int bits(Mask x) {
    return __builtin_popcountll(x)+__builtin_popcountll(x>>64);
}

struct Result {
    long long nodes=0,leaves=0,missing=0,unsupported=0,verified=0;
    int depth=0,largestH=0,kleaves=0;
    unsigned long long fingerprint=14695981039346656037ULL;
    void push(uint64_t v) { fingerprint=(fingerprint^v)*1099511628211ULL; }
    void report() const {
        cout<<nodes<<" "<<leaves<<" "<<missing<<" "<<unsupported<<" "<<verified
            <<" "<<depth<<" "<<largestH<<" "<<kleaves<<" "<<fingerprint<<endl;
    }
};

// Independently re-evaluate the implicated events. Nearby uncertainty may
// enlarge the candidate set, so check the actual disjointness again.
bool certify(const Trial& t,Box b,Result& res) {
    vector<int> singles,more;
    Mask used=0;
    vector<Mask> maybe;
    auto verify=[&](int i) {
        ++res.verified;
        auto y=enclose(t,t.events[i],b);
        res.push(i);res.push(y);res.push(y>>64);
        return y;
    };
    for(int i=0;i<int(t.events.size());i++) {
        Mask m=propose(t,t.events[i],b);
        if(!m) {
            if(!verify(i)) {
                ++res.missing;
                return true;
            }
            return false;
        }
        maybe.push_back(m);
        if(m&used) continue;
        if((m&(m-1))==0) {
            singles.push_back(i); used|=m;
            if(bits(used)>=goal) break;
        } else more.push_back(i);
    }
    if(int(singles.size())<goal) {
        stable_sort(more.begin(),more.end(),[&](int i,int j){return bits(maybe[i])<bits(maybe[j]);});
        for(int i:more) if(!(maybe[i]&used)) {
            singles.push_back(i);
            used|=maybe[i];
            if(int(singles.size())==goal) break;
        }
    }
    if(int(singles.size())<goal) return false;
    Mask seen=0;
    for(int i:singles) {
        auto check=verify(i);
        if(!check) {
            ++res.missing;
            return true;
        }
        if(seen&check) return false;
        seen|=check;
    }
    return true;
}

void split(const Trial& t,Box b,int depth,Result& r) {
    ++r.nodes;
    r.depth=max(depth,r.depth);
    if(certify(t,b,r)) {
        ++r.leaves;
        r.largestH=max(r.largestH,b.b-b.a);
        r.kleaves+=b.low==0 && b.high==1;
        return;
    }
    if(depth>=30 || r.nodes>=60000) {
        ++r.unsupported;
        return;
    }
    float dH=(b.b-b.a)*(1-b.low);
    float dK=(b.high-b.low)*max(1,(b.a+b.b)/2);
    if(b.a<b.b && dH>=dK) {
        int h=(b.a+b.b)/2;
        split(t,{b.a,h,b.low,b.high},depth+1,r);
        split(t,{h+1,b.b,b.low,b.high},depth+1,r);
    } else {
        float mid=(b.low+b.high)/2;
        if(mid==b.low || mid==b.high) {
            ++r.unsupported;
            return;
        }
        split(t,{b.a,b.b,b.low,mid},depth+1,r);
        split(t,{b.a,b.b,mid,b.high},depth+1,r);
    }
}

#ifndef LIBRARY_ONLY
int main() {
    int count,keep,seed;
    while(cin>>count>>keep>>seed) {
        Trial t;
        t.keep=keep;
        t.deck.resize(83);
        for(int &v:t.deck) cin>>v;
        int limit=0;
        for(int m=0;m<count;m++) {
            int n,prev;
            cin>>n>>prev;
            limit=max(n-1,limit);
            Cards past;
            int z=seed;
            for(int j=0;j<n;j++) {
                int v;
                cin>>v;
                z=(16807LL*z)%M;
                t.events.push_back({z,prev,v,past});
                past.push_back(v);
                prev=v;
            }
        }
        assert(cin && count>0 && limit>0);
        Result r;
        split(t,{0,limit,0,1},0,r);
        assert(r.nodes==2*(r.leaves+r.unsupported)-1);
        r.report();
    }
}
#endif
