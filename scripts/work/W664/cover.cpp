// Minimum erasure certificate, search A. Incrementally maintain which
// windows agree with at least k token repeats along the current prefix.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
using U=uint32_t;
using I=int64_t;
struct Graph {
    U edges[31]{};
    // Either remove vertex v, or keep it and remove all neighbours.
    int cover(U live,int lim) const {
        if(lim<=0) return 0;
        int maximum=0,v=-1;
        for(U b=live;b;b&=b-1) {
            int u=__builtin_ctz(b);
            int k=__builtin_popcount(edges[u]&live);
            if(k==1) {
                // Some minimum cover contains a leaf's neighbour.
                return 1+cover(live&~edges[u],lim-1);
            }
            if(k>maximum) { maximum=k; v=u; }
        }
        if(!maximum) return 0;
        int best=1+cover(live&~(1u<<v),lim-1);
        if(maximum<best) best=min(best,maximum+cover(live&~edges[v],best-maximum));
        return best;
    }
};
struct Search {
    static constexpr int limit=800;
    int n,m,rule,best,idx=-1;
    U bestpath=0, ranks[limit][31]{}, tok[31]{}, previous[104]{};
    string track[2];
    int distinct[limit]{}, frequency[limit]{}, reached[32][limit],count[32]{};
    vector<int> pairs[31][31];
    I routes=0,checks=0,skips=0;
    void consider(int z,U path) {
        ++checks;
        Graph g;
        for(int p=0;p<n;++p) g.edges[p]=ranks[z][p]^tok[p];
        int d=g.cover((1u<<n)-1,best);
        if(d<best) { best=d; idx=z; bestpath=path; }
    }
    void visit(int p,int a,int last,int bit,int classes,U path) {
        if(p==n) {
            ++routes;
            int k=max(0,n-classes-best+1);
            // At least n-best+1 retained cells. Each retained cell other
            // than a first needs an earlier match of both rank and token.
            if(k>n || count[k]==0) { ++skips; return; }
            for(int j=0;j<count[k];++j) {
                int z=reached[k][j];
                if(frequency[z]+min(distinct[z],classes)<n-best+1) continue;
                consider(z,path);
            }
            return;
        }
        for(int l=0;l<=1;++l) {
            size_t pos=l?p-a:a;
            if(pos>=track[l].size()) continue;
            int x=track[l][pos]-65, run=x+(rule==2?26*l:0);
            int parity=run==last?1-bit:0;
            int t=2*(x+(rule?26*l:0))+parity;
            U mask=previous[t];
            previous[t]|=1u<<p;
            tok[p]=mask;
            // Each (window,p) contributes once, at its earliest
            // common predecessor, including triples and quadruples.
            int delta[limit],used=0;
            for(U b=mask;b;b&=b-1) {
                int i=__builtin_ctz(b);
                tok[i]|=1u<<p;
                for(int z:pairs[p][i]) {
                    if((ranks[z][p]&mask&((1u<<i)-1))!=0) continue;
                    delta[used++]=z;
                    int k=++frequency[z];
                    reached[k][count[k]++]=z;
                }
            }
            visit(p+1,a+1-l,run,parity,classes+!mask,path|(unsigned(l)<<p));
            while(used) {
                int z=delta[--used];
                --count[frequency[z]--];
            }
            previous[t]=mask;
            for(U b=mask;b;b&=b-1) tok[__builtin_ctz(b)]&=~(1u<<p);
        }
    }
    void run() {
        n=track[0].size()+track[1].size();
        assert(n<=31 && m<=limit && m>0);
        best=n+1;
        for(int z=0;z<m;++z) {
            int w[31];
            for(int j=0;j<n;++j) {
                cin>>w[j];
                for(int i=0;i<j;++i) if(w[i]==w[j]) {
                    ranks[z][i]|=1u<<j;
                    ranks[z][j]|=1u<<i;
                    pairs[j][i].push_back(z);
                }
                distinct[z]+=!ranks[z][j];
            }
            reached[0][count[0]++]=z;
        }
        visit(0,0,-1,0,0,0);
        cout<<best<<' '<<idx<<' '<<bestpath<<' '<<routes<<' '<<checks<<' '<<skips<<endl;
    }
};
int main(){
    ios::sync_with_stdio(false); cin.tie(nullptr);
    for(;;) {
        Search s;
        if(!(cin>>s.m>>s.rule>>s.track[0]>>s.track[1])) break;
        s.run();
    }
}
