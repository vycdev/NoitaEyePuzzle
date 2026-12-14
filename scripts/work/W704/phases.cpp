#define PHASES
#include "relax.cpp"
#include <map>
#include <numeric>
using namespace std;

struct Two {
    int n,m,p;
    long limit;
    vector<Row> packet;
    set<Big> eligible,candidates;
    long runs=0,caps=0,calls=0,maxnodes=0;
    bool bipartite(Big mask,bool skip) const {
        // Form pairwise incompatibilities by comparing projections, using
        // a sparse table of the actual deletion inputs in each panel.
        using Key=pair<int,int>;
        vector<map<Key,int>> maps(m);
        for(int i=0;i<m;i++) {
            int visit=0,last=p;
            for(int x:packet[i]) {
                if((mask>>x)&1) {
                    if(last==x) return false;
                    int d=last>=0 && (mask>>last&1)?last:-1;
                    if(!skip || d<0) maps[i][{visit++,d}]=x;
                }
                last=x;
            }
        }
        array<int,9> edges{},side{};
        for(int i=0;i<m;i++) for(int j=0;j<i;j++) {
            for(auto& [key,v]:maps[i]) {
                auto it=maps[j].find(key);
                if(it!=maps[j].end() && it->second!=v) {
                    edges[i]|=1<<j;edges[j]|=1<<i;
                    break;
                }
            }
        }
        for(int i=0;i<m;i++) if(!side[i]) {
            side[i]=1;
            int open=1<<i;
            while(open) {
                int x=__builtin_ctz(open);open&=open-1;
                for(int v=edges[x];v;v&=v-1) {
                    int y=__builtin_ctz(v);
                    if(side[y]==side[x]) return false;
                    if(!side[y]) {side[y]=-side[x];open|=1<<y;}
                }
            }
        }
        return true;
    }

    void evaluate(bool majority) {
        int need=(m+1)/2;
        for(int code=0;code<(1<<m);code++) {
            if(majority?(__builtin_popcount(code)!=need):(code&1)) continue;
            Search s;
            s.n=n;s.prev=p;s.cap=limit;
            s.collect=majority?&candidates:&eligible;
            if(majority) {
                for(int i=m-1;i>=0;i--) if(code>>i&1) s.panels.push_back(packet[i]);
            } else {
                s.panels=packet;
                s.second=code;
            }
            s.m=int(s.panels.size());
            s.solve();
            runs++;calls+=s.calls;maxnodes=max(maxnodes,s.calls);
            if(s.capped) caps++;
            if(s.collect->size()>2000000) break;
        }
        if(majority) for(Big g:candidates) if(bipartite(g,false)) eligible.insert(g);
        array<long,84> freq{};
        for(Big g:eligible) freq[__builtin_popcountll(g)+__builtin_popcountll(g>>64)]++;
        long both=0,skips=0;
        for(int a=0;a<n;a++) for(int b=0;b<a;b++) {
            Big g=(Big(1)<<a)|(Big(1)<<b);
            if(bipartite(g,true)) {
                ++skips;
                both+=eligible.count(g);
                eligible.insert(g);
            }
        }
        long saving=0;
        Big involved=0;
        for(Big g:eligible) {
            involved|=g;
            saving+=__builtin_popcountll(g)+__builtin_popcountll(g>>64)-1;
        }
        cout<<runs<<" "<<caps<<" "<<calls<<" "<<maxnodes<<" "<<candidates.size()
            <<" "<<skips<<" "<<both<<" "<<eligible.size()<<" "<<saving<<" "
            <<__builtin_popcountll(involved)+__builtin_popcountll(involved>>64);
        for(int k=2;k<=n;k++) cout<<" "<<freq[k];
        cout<<endl;
    }
};
int main(int argc,char**) {
    while(true) {
        Two t;
        if(!(cin>>t.n>>t.m>>t.p>>t.limit)) return 0;
        assert(t.m<=9);
        t.packet.resize(t.m);
        for(auto& r:t.packet) {
            int z;cin>>z;r.resize(z);
            for(int& x:r) cin>>x;
        }
        t.evaluate(argc>1);
    }
}
