// Two independent proofs for unrestricted sequences of FB/BF pairs.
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
int bits(Wide x) { return __builtin_popcountll(x)+__builtin_popcountll(x>>64); }
struct Timeout {};

struct Forward {
    // At most one uncancelled side per block. A bit denotes FB.
    struct Event {
        Wide plus,minus,side;
        int offset,width;
    };
    vector<vector<Event>> events;
    vector<U> reject,live;
    Clock::time_point start;
    int budget;
    U calls=0;
    void dfs(int depth,Wide word,Wide used) {
        if((++calls&1048575)==0 && Clock::now()-start>chrono::seconds(600)) throw Timeout{};
        for(auto &e:events[depth]) {
            int k=e.offset+bits(word&e.plus)+bits(~word&e.minus);
            int rank=k+((word&e.side)?0:e.width);
            used|=Wide(1)<<rank;
        }
        if(bits(used)>budget) {
            ++reject[depth];
            return;
        }
        ++live[depth];
        if(depth+1<(int)events.size()) {
            dfs(depth+1,word,used);
            dfs(depth+1,word|(Wide(1)<<depth),used);
        }
    }
    void run(const vector<vector<int>>& x,int m,int k) {
        budget=k;
        events.resize(m+1);
        reject.resize(m+1);
        live.resize(m+1);
        for(auto &row:x) {
            map<int,int> last;
            for(int t=0;t<(int)row.size();t++) {
                int g=row[t];
                if(last.count(g)) {
                    int s=last[g];
                    Wide pos=0,neg=0;
                    for(auto [h,j]:last) if(j>s) {
                        (j%2?neg:pos)|=Wide(1)<<(j/2);
                    }
                    int width=82-bits(pos)-bits(neg);
                    // r = f + width if last sent back, f otherwise.
                    events[t/2+1].push_back({pos&~neg,neg&~pos,Wide(1)<<(s/2),
                        bits(pos&neg)+(s%2?width:0),s%2?-width:width});
                }
                last[g]=t;
            }
        }
        start=Clock::now();
        dfs(1,1,0);
    }
};

struct Reverse {
    // Walk right to left. Under each anchor, count interiors matching
    // its actual side directly on physical clocks, including odd clocks.
    struct Event { int start; array<U,3> interior; };
    vector<vector<Event>> by_start;
    vector<U> reject,live;
    Clock::time_point start;
    int budget;
    U calls=0;
    void visit(int block,array<U,3> front,Wide occupied) {
        if((++calls&1048575)==0 && Clock::now()-start>chrono::seconds(600)) throw Timeout{};
        int depth=by_start.size()-block;
        for(auto &e:by_start[block]) {
            bool f=(front[e.start/64]>>(e.start%64))&1;
            int d=0;
            for(int j=0;j<3;++j) d+=__builtin_popcountll(e.interior[j]&(f?front[j]:~front[j]));
            occupied |= Wide(1)<<(f?d:82-d);
        }
        if(bits(occupied)>budget) {
            ++reject[depth];
            return;
        }
        ++live[depth];
        if(!block) return;
        int j=(block-1)*2;
        for(U b:{1ull,2ull}) {
            auto next=front;
            next[j/64]|=b<<(j%64);
            visit(block-1,next,occupied);
        }
    }
    void run(const vector<vector<int>>& x,int m,int k) {
        budget=k;
        by_start.resize(m);
        reject.resize(m+1);
        live.resize(m+1);
        for(auto &row:x) for(int t=1;t<(int)row.size();++t) {
            array<bool,125> seen{};
            array<U,3> mask{};
            for(int j=t-1;j>=0;--j) {
                if(row[j]==row[t]) {
                    by_start[j/2].push_back({j,mask});
                    break;
                }
                if(!seen[row[j]]) mask[j/64]|=1ull<<(j%64);
                seen[row[j]]=true;
            }
        }
        array<U,3> seed{};
        int j=2*m-1;
        seed[j/64]=1ull<<(j%64);
        start=Clock::now();
        visit(m-1,seed,0);
    }
};

template<class T> void run(const vector<vector<int>>& x,int m,int k) {
    T task;
    try {
        task.run(x,m,k);
        for(int i=1;i<=m;++i) cout<<i<<" "<<task.reject[i]<<" "<<task.live[i]<<"\n";
    } catch(Timeout&) { cout<<"TIMEOUT\n"; }
}

int main() {
    int m,k,rev,panels;
    cin>>m>>k>>rev>>panels;
    assert(m>=1 && m<=68);
    vector<vector<int>> x(panels);
    for(auto &row:x) {
        int n; cin>>n;
        assert(0<=n && n<=2*m);
        row.resize(n);
        for(int &g:row) cin>>g;
    }
    if(rev) run<Reverse>(x,m,k);
    else run<Forward>(x,m,k);
}
