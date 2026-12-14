// W689. Second, discrete route to shared-stream incompatibility.
// Prefix cutoffs include equality. C++17 IEEE nonnegative bit ordering.
#define LIBRARY_ONLY
#include "shared.cpp"
namespace exact {
using U=uint32_t;
using Region=pair<U,U>;
using Intervals=vector<Region>;
constexpr U one=0x3f800000;

inline U code(float x) { U v;memcpy(&v,&x,4);return v; }
inline float value(U v) { float x;memcpy(&x,&v,4);return x; }

// Largest float input that succeeds by this slot or leaves <= r. This
// is a monotone test. Check both neighbors, with no error tolerance.
inline float undo(float r,float p) {
    U x=code(r+p);
    while(value(x)-p>r) --x;
    while(value(x+1)-p<=r) ++x;
    assert(value(x)-p<=r && value(x+1)-p>r);
    return value(x);
}

inline bool through(const float *w,int n,float u) {
    for(int j=0;j<n;j++) {
        if(w[j]>=u) return true;
        u-=w[j];
    }
    return false;
}

inline U limit(const float *w,int n) {
    if(!n) return 0;
    float cut=w[n-1];
    for(int j=n-2;j>=0;j--) cut=undo(cut,w[j]);
    U v=code(cut);
    assert(through(w,n,value(v)));
    assert(!through(w,n,value(v+1)));
    return v;
}

struct Physical {
    int t,y,pos;
    // Precalculate a doubled tape of survivors and offsets for each turn.
    Cards tape,age,order;
    array<int,83> offset{};
    Physical(const Query& q,int m,int clock):t(clock) {
        const auto& row=q.lines[m];
        int prev=row[t];
        y=row[t+1];
        assert(prev!=y);
        for(int v:q.deck) {
            offset[v]=int(tape.size())%82;
            if(v!=prev) tape.push_back(v);
        }
        pos=offset[y];
        for(int r:q.origins) order.push_back(offset[q.deck[r]]);
        for(int i=0;i<82;i++) tape.push_back(tape[i]);
        for(int j=1;j<=t;j++) if(row[j]!=prev || !q.keep) age.push_back(row[j]);
    }

    // Bound a continuously varying history and k by pointwise weight
    // extrema. No assumption of exact sums across rotated copies.
    Intervals choices(Box box) const {
        Data a,b;
        a.fill(1.f/82);b.fill(1.f/82);
        int n=age.size();
        for(int j=0;j<min(box.b,n);j++) {
            int v=age[n-1-j];
            a[v]*=box.low;
            if(j<box.a) b[v]*=box.high;
        }
        Intervals set;
        for(int start:order) {
            const int *v=tape.data()+start;
            float sl=0,sh=0;
            for(int j=0;j<82;j++) {
                sl+=a[v[j]];
                sh+=b[v[j]];
            }
            if(sl==0 || !isfinite(1.f/sl)) return {{0,one}};
            float h=1.f/sl,l=1.f/sh;
            int idx=(pos-start+82)%82;
            assert(v[idx]==y);
            float small[82],large[82];
            for(int j=0;j<=(idx?idx:81);++j) {
                small[j]=a[v[j]]*l;
                large[j]=b[v[j]]*h;
            }
            U lo=idx?limit(small,idx)+1:0;
            U hi=min(one,limit(large,idx+1));
            if(lo<=hi) set.emplace_back(lo,hi);
            if(!idx) {
                U tail=limit(small,82)+1;
                if(tail<=one) set.emplace_back(tail,one);
            }
        }
        return set;
    }
};

// Check by intersecting the bit ranges, no float comparisons in this phase.
bool contradiction(const vector<Physical>& rows,Box box) {
    Intervals ok={{0,one}};
    for(auto& row:rows) {
        Intervals parts=row.choices(box);
        Intervals next;
        sort(parts.begin(),parts.end());
        for(auto [a,b]:ok) for(auto [l,h]:parts) {
            if(l>b) break;
            if(h<a) continue;
            Region x={max(a,l),min(b,h)};
            if(!next.empty() && next.back().second+1>=x.first)
                next.back().second=max(next.back().second,x.second);
            else next.push_back(x);
        }
        if(next.empty()) return true;
        ok.swap(next);
    }
    return false;
}

struct Work {
    const Query& q;
    vector<vector<Physical>> cells;
    int nodes=0,leaves=0,uncovered=0,compatible=0,depth=0,verified=0;
    array<int,48> clocks{};
    Work(const Query& orig):q(orig) {
        for(int t=0;t<q.clocks;t++) {
            cells.emplace_back();
            for(int m:{0,3,5,8,2,4,1,6,7})cells.back().emplace_back(q,m,t);
        }
    }

    void solve(int first,int last,U lo,U hi,int level=0) {
        Box b{first,last,value(lo),value(hi)};
        ++nodes;
        depth=max(depth,level);
        bool narrow=(first==last && (value(hi)-value(lo))<.0002f)
                    || last==0 || lo==hi;
        // The broad calculation only selects promising clocks. Exact
        // thresholds must also prove a contradiction, independently.
        for(int t=0;t<q.clocks;t++) {
            if(!narrow && !screen(q,t,b)) continue;
            ++verified;
            if(contradiction(cells[t],b)) {
                ++clocks[t];++leaves;
                return;
            }
        }
        if(first==last && (lo==hi || last==0)) {++compatible;return;}
        if(nodes>=6000 || level>=45) { ++uncovered;return; }
        // Split k first for long histories. Often an early contradiction
        // applies regardless of how much older history is also requested.
        if(first<last && (lo==hi || (first<18 && (first==0 ||
             (last-first)*(1-b.low)>max(1,first)*4*(b.high-b.low))) ||
             b.high-b.low<.004f)) {
            int split=first==0?0:(first+last)/2;
            solve(first,split,lo,hi,level+1);
            solve(split+1,last,lo,hi,level+1);
        } else {
            assert(lo<hi);
            U mid=code((value(lo)+value(hi))*.5f);
            if(mid>=hi || mid<lo || (lo==0 && hi<code(1.e-5f))) mid=lo+(hi-lo)/2;
            solve(first,last,lo,mid,level+1);
            solve(first,last,mid+1,hi,level+1);
        }
    }

    void report() const {
        assert(nodes==2*(leaves+uncovered+compatible)-1);
        cout<<nodes<<" "<<leaves<<" "<<uncovered<<" "<<compatible<<" "<<depth<<" "<<verified;
        for(int n:clocks)cout<<" "<<n;
        cout<<endl;
    }
};
}

#ifndef TEST_TIGHT
int main() {
    int keep,n;
    while(cin>>keep>>n) {
        Query q;
        q.keep=keep;q.clocks=48;
        q.deck.resize(83);
        for(int& v:q.deck)cin>>v;
        q.lines.resize(9);
        for(auto& line:q.lines) {
            line.resize(49);
            for(int& v:line)cin>>v;
        }
        for(int j=0;j<n;j++) q.origins.push_back(83*j/n);
        assert(cin && (n==27 || n==30));
        exact::Work run(q);
        run.solve(0,47,0,exact::one);
        run.report();
    }
}
#endif
