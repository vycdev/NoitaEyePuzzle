// Count a run-limited language by disjoint subtrees of a nested interval order.
#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <iostream>
#include <map>
#include <vector>
using namespace std;
using Wide=unsigned __int128;
using U=unsigned long long;
using Clock=chrono::steady_clock;
inline int pc(U x) { return __builtin_popcountll(x); }
inline int pc(Wide x) { return pc(U(x))+pc(U(x>>64)); }
struct Edge { Wide anchor,inside; int width; };
struct Short { U anchor,inside; int width; };
struct Layer {
    int left,right;
    int side; // physical side being extended next, 0 left or 1 right
    int adjacent,second;
    vector<Edge> edges;
    vector<Short> small;
#ifdef BURST
    array<U,320> rejected{};
    int triple; // 1-based position in allowed interval or 0
#else
    array<U,4> rejected{};
#endif
    U alive=0;
};
struct Timeout {};

struct Engine {
    array<Layer,129> tree{};
    int m,k,limit;
    Clock::time_point start;
    U visits=0;

    // Run states encode whether the outer two letters at each end match.
    // State 0 at length one. Edge masks are in assignment order.
    template<bool replay,class T>
    void dfs(int depth,T word,Wide used,unsigned state) {
        Layer &v=tree[depth];
        if((++visits&16777215)==0 && Clock::now()-start>chrono::seconds(limit)) throw Timeout{};
        auto apply=[&](const auto &edge) {
            int rank;
            if constexpr(replay) {
                bool front=(word&edge.anchor)!=0;
                int distance=pc(edge.inside&(front?word:~word));
                rank=front?distance:82-distance;
            } else {
                rank=pc(edge.inside&word)+((edge.anchor&word)?0:edge.width);
            }
            used|=Wide(1)<<rank;
        };
        if constexpr(sizeof(T)==8) {
            for(auto &e:v.small) apply(e);
        } else {
            for(auto &e:v.edges) apply(e);
        }
        if(pc(used)>k) {
            ++v.rejected[state];
            return;
        }
        ++v.alive;
        if(depth==m) return;
        int previous=(word>>v.adjacent)&1;
        unsigned bit=1u<<v.side;
        auto next=[&](int side,unsigned st) {
            if constexpr(sizeof(T)==8) {
                if(depth==64) {
                    dfs<replay,Wide>(65,Wide(word)|(Wide(side)<<64),used,st);
                    return;
                }
            }
            dfs<replay,T>(depth+1,word|(T(side)<<depth),used,st);
        };
#ifdef BURST
        // State 4*q + endpoint flags. q=0 or 1+3*(first-1)+(last-first).
        unsigned flags=state&3, base=state-flags;
        auto repeat=[&]() {
            if(!v.triple) return;
            int x=v.triple;
            int q=base/4;
            if(q) {
                int a=1+(q-1)/3, b=a+(q-1)%3;
                if constexpr(replay) {
                    // New start must be strictly outside the assigned old ones.
                    if(v.side) {
                        if(x>a+2) return;
                        q=1+3*(a-1)+x-a;
                    } else {
                        if(x<b-2) return;
                        q=1+3*(x-1)+b-x;
                    }
                } else {
                    a=min(a,x);
                    b=max(b,x);
                    if(b-a>2) return;
                    q=1+3*(a-1)+b-a;
                }
            } else q=1+3*(x-1);
            next(previous,4*q+flags);
        };
        if constexpr(replay) {
            for(int b:{1,0}) {
                if(depth>1 && b==previous && ((word>>v.second)&1)==(unsigned)b) {
                    repeat();
                } else {
                    unsigned child=depth==1?(b==previous?3:0):
                        b==previous?state|bit:state&~bit;
                    next(b,child);
                }
            }
        } else {
            next(1-previous,state&~bit);
            if(!(flags&bit)) next(previous,depth==1?3:state|bit);
            else repeat();
        }
#else
        if constexpr(replay) {
            // Direct check on the two neighboring clocks, reverse branch order.
            for(int b:{1,0}) {
                if(depth>1 && b==previous && ((word>>v.second)&1)==(unsigned)b) continue;
                unsigned child=depth==1?(b==previous?3:0):
                               b==previous?state|bit:state&~bit;
                next(b,child);
            }
        } else {
            next(1-previous,state&~bit);
            if(!(state&bit)) next(previous,depth==1?3:state|bit);
        }
#endif
    }

    void run(bool replay) {
        int count;
        cin>>m>>k>>count;
#ifdef BURST
        int lo,hi;
        cin>>lo>>hi;
        assert(hi-lo<25);
        limit=2400;
#else
        limit=m==112?1650:1200;
#endif
        vector<int> order(m),idx(136,-1);
        for(int i=0;i<m;i++) {
            cin>>order[i];
            idx[order[i]]=i;
        }
        int l=order[0],r=l;
        for(int d=1;d<=m;d++) {
            auto &v=tree[d];
            v.left=l;
            v.right=r;
            assert(r-l+1==d);
            if(d<m) {
                v.side=order[d]>r;
#ifdef BURST
                int pos=v.side?r-1:l-1;
                v.triple=(pos>=lo && pos<=hi)?1+pos-lo:0;
#endif
                v.adjacent=idx[v.side?r:l];
                v.second=d==1?-1:idx[v.side?r-1:l+1];
                if(v.side) ++r;
                else --l;
            }
        }
        auto add=[&](int a,int t,Wide inside) {
            if(a<l || t>r+1) return;
            int d=1+max(idx[a],idx[t-1]);
            Wide s=Wide(1)<<idx[a];
            int width=82-pc(inside);
            tree[d].edges.push_back({s,inside,width});
            if(d<=64) tree[d].small.push_back({U(s),U(inside),width});
        };
        for(int i=0;i<count;i++) {
            int n; cin>>n;
            vector<int> x(n);
            for(auto &g:x) cin>>g;
            if(!replay) {
                map<int,int> last;
                for(int t=l;t<n && t<=r+1;t++) {
                    if(last.count(x[t])) {
                        int a=last[x[t]];
                        Wide mask=0;
                        for(auto [g,j]:last) if(j>a) mask|=Wide(1)<<idx[j];
                        add(a,t,mask);
                    }
                    last[x[t]]=t;
                }
            } else {
                for(int t=min(r+1,n-1);t>l;--t) {
                    bool seen[125]={};
                    Wide mask=0;
                    for(int j=t-1;j>=l;j--) {
                        if(x[j]==x[t]) { add(j,t,mask); break; }
                        if(!seen[x[j]]) mask|=Wide(1)<<idx[j];
                        seen[x[j]]=true;
                    }
                }
            }
        }
        start=Clock::now();
        if(replay) dfs<true,U>(1,0,0,0);
        else dfs<false,U>(1,1,0,0);
        for(int d=1;d<=m;d++) {
            auto &v=tree[d];
            cout<<v.left<<" "<<v.right<<" "<<v.alive;
            for(U c:v.rejected) cout<<" "<<c;
            cout<<"\n";
        }
    }
};

int main() {
    int replay; cin>>replay;
    try { Engine().run(replay); }
    catch(Timeout&) { cout<<"TIMEOUT\n"; }
}
