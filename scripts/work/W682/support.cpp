// D. One backward scan, no stored phases. At position i with raw label a,
// the required b comes at its next occurrence, so the set of forced jump
// ranks is one bit plus the stored suffix set at the most recent b scan.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U=uint64_t;
using Bits=__uint128_t;
constexpr U p=2147483647;
constexpr U period=p-1;
constexpr int span=104;

struct Arc { int slot,next; };

void run(int sample, int num, const vector<int>& tape){
    int n;
    cin>>n;
    assert(1<n && n<=128 && num<=3);
    vector<Arc> update[83];
    for(int chart=0;chart<num;++chart) {
        vector<int> w(n);
        for(auto& c:w) cin>>c;
        for(int i=0;i<n;++i){
            assert(i+1==n || w[i]!=w[i+1]);
            update[w[i]].push_back({chart*128+i,i+1<n?w[i+1]:-1});
        }
    }
    alignas(16) uint8_t rank[96];
    for(int j=0;j<96;++j) rank[j]=j;
    Bits sets[384]{};
    U valid[384]{}, hit[83]{}, counts[3][83]{};
    int copies[83]{}, window[span]{};
    int multiplicity=0;
    U longest=0;
    bool complete[3]{};
    U length=tape.empty()?period:tape.size();
    U bound=tape.empty()?4096:length;
    U warm=max<U>(span+1,(n+1)*bound);
    U state=1, initial=0;
    for(U t=1;t<=warm+length;++t) {
        int x;
        if(tape.empty()){
            if(t==warm+1) initial=state;
            x=(sample==0 ? 83*state : 82*state+p/2)/p;
            state=state*1407677000%p;
        }else x=tape[length-1-(t-1)%length];
        if(hit[x]) longest=max(longest,t-hit[x]);
        hit[x]=t;
        if(t>span) --copies[window[t%span]];
        window[t%span]=x;
        multiplicity=max(multiplicity,++copies[x]);
        // Zero-based rank in recency order with the current x deleted.
        int old=rank[x];
        for(auto a:update[x]) {
            int u=a.slot, y=a.next;
            if(y<0) {
                valid[u]=t;
                continue;
            }
            int r=int(rank[y])-(old<rank[y]);
            sets[u]=sets[u+1] | (Bits(1)<<r);
            if(valid[u+1] && t-valid[u+1]<=span) valid[u]=t;
            if((u&127)==0 && t>warm){
                int chart=u>>7;
                int size=__builtin_popcountll(U(sets[u]))+
                         __builtin_popcountll(U(sets[u]>>64));
                ++counts[chart][size];
                if(valid[u]==t) complete[chart]=true;
            }
        }
        // Move x to the front of the order of next occurrences.
        for(int j=0;j<96;++j) rank[j]+=rank[j]<old;
        rank[x]=0;
        if(tape.empty() && t%(1ULL<<28)==0)
            cerr<<"support "<<sample<<" "<<t<<"/"<<warm+length<<endl;
    }
    if(tape.empty()) {
        assert(initial==state && longest<=4096);
        for(auto v:hit) assert(v);
    }
    cout<<length<<" "<<multiplicity<<" "<<longest<<"\n";
    for(int m=0;m<num;++m){
        cout<<complete[m];
        for(auto v:counts[m]) cout<<" "<<v;
        cout<<"\n";
    }
}

int main(){
    ios::sync_with_stdio(false);
    int mode,num,size;
    while(cin>>mode>>num>>size){
        vector<int> tape(size);
        for(int& c:tape) cin>>c;
        run(mode,num,tape);
    }
}
