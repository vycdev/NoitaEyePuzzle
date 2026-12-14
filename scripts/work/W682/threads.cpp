// D replay. Scan in actual emission order. Each possible first endpoint
// joins a queue for the next required label. A visit empties that queue.
// Last-occurrence bits count distinct draws between consecutive endpoints.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using Long=uint64_t;
constexpr unsigned P=2147483647;

struct Thread {
    Long low,high;
    unsigned start, index;
    void insert(unsigned r){
        if(r<64) low |= Long(1)<<r;
        else high |= Long(1)<<(r-64);
    }
    int size() const { return __builtin_popcountll(low)+__builtin_popcountll(high); }
};

struct Marks {
    Long bit[128]{};
    void flip(unsigned t){ bit[(t>>6)&127]^=Long(1)<<(t&63); }
    int rank(unsigned start, unsigned stop) const {
        assert(stop>start && stop-start<=4096);
        unsigned a=start>>6, b=(stop-1)>>6;
        Long head=bit[a&127] & (~Long(0)<<(start&63));
        Long mask=~Long(0)>>(63-((stop-1)&63));
        if(a==b) return __builtin_popcountll(head&mask);
        int n=__builtin_popcountll(head)+__builtin_popcountll(bit[b&127]&mask);
        for(unsigned j=a+1;j<b;++j) n+=__builtin_popcountll(bit[j&127]);
        return n;
    }
};

struct Trial {
    vector<Thread> waiting[83];
    vector<unsigned> all[83], first[83];
    unsigned last[384]{},next[384]{},spectrum[3][83]{};
    bool full[3]{};
    Marks used;
    unsigned live=0;
    void run(int round,int charts, const vector<unsigned>& tape) {
        int n;
        cin>>n;
        for(int m=0;m<charts;++m){
            int p=-1;
            for(int j=0;j<n;++j){
                int x; cin>>x;
                unsigned id=128*m+j;
                if(j) {
                    assert(p!=x);
                    next[id-1]=x;
                    all[x].push_back(id);
                } else first[x].push_back(id);
                p=x;
            }
        }
        unsigned length=tape.empty()?P-1:tape.size();
        unsigned extra=max(105u,4096u*n);
        if(!tape.empty()) extra=max(105u,length*unsigned(n));
        unsigned s=234899046;
        unsigned prev[83]{}, maxwait=0;
        int hist[83]{}, cycle[104]{}, high=0;
        for(unsigned i=1;i<=length+extra;++i){
            unsigned y;
            if(tape.empty()){
                double f=double(s)/P;
                y=round?unsigned(82*f+0.5):unsigned(83*f);
                s=(16807ULL*s)%P;
                if(i==length) assert(s==234899046);
            } else y=tape[(i-1)%length];
            if(i>104) --hist[cycle[i%104]];
            cycle[i%104]=y;
            high=max(high, ++hist[y]);
            // Relaxed paths: a reachable occurrence more recent than
            // any other dominates all earlier ones for a 104-draw gap.
            for(unsigned id:all[y]){
                if(last[id-1] && i-last[id-1]<=104){
                    last[id]=i;
                    if(int(id&127)==n-1) full[id>>7]=true;
                }
            }
            for(auto th:waiting[y]){
                int r=used.rank(th.start,i);
                assert(r>=1 && r<=82);
                th.insert(r-1);
                ++th.index;
                if(int(th.index&127)==n-1) {
                    ++spectrum[th.index>>7][th.size()];
                    --live;
                } else {
                    th.start=i;
                    waiting[next[th.index]].push_back(th);
                }
            }
            waiting[y].clear();
            if(i<=length){
                for(auto id:first[y]){
                    last[id]=i;
                    waiting[next[id]].push_back({0,0,i,id});
                    ++live;
                }
            }
            assert(live<100000);
            if(prev[y]){
                maxwait=max(maxwait,i-prev[y]);
                assert(maxwait<=4096);
                used.flip(prev[y]);
            }
            used.flip(i);
            prev[y]=i;
            if(tape.empty() && i%(1u<<28)==0)
                cerr<<"threads "<<round<<" "<<i<<"/"<<length+extra<<endl;
        }
        assert(!live);
        if(tape.empty()) for(auto v:prev) assert(v);
        cout<<length<<" "<<high<<" "<<maxwait<<"\n";
        for(int m=0;m<charts;++m){
            cout<<full[m];
            for(auto c:spectrum[m]) cout<<" "<<c;
            cout<<"\n";
        }
    }
};

int main(){
    ios::sync_with_stdio(false);
    int round,charts,size;
    while(cin>>round>>charts>>size){
        vector<unsigned> tape(size);
        for(auto& c:tape) cin>>c;
        Trial trial;
        trial.run(round,charts,tape);
    }
}
