// Count permutations avoiding position-specific forbidden pairs and triples.
// Prefixes whose last pair has no triple restrictions share the last-letter state.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <numeric>
#include <vector>
using namespace std;
using Count = unsigned long long;
struct Rule { int pos,a,b,c; };
Count avoid(int n,const vector<Rule>& rules,bool reverse) {
    vector<int> pairs(n*n), triples(n*n*n);
    for (auto r:rules) {
        if (reverse) {
            r.pos=n-r.pos-(r.c<0?2:3);
            if (r.c<0) swap(r.a,r.b);
            else swap(r.a,r.c);
        }
        if (r.c<0) pairs[(r.pos+1)*n+r.a]|=1<<r.b;
        else triples[((r.pos+2)*n+r.a)*n+r.b]|=1<<r.c;
    }
    const int full=(1<<n)-1;
    vector<vector<int>> layer(n+1);
    vector<int> index(full+1);
    for (int mask=0;mask<=full;++mask) {
        auto &v=layer[__builtin_popcount(mask)];
        index[mask]=v.size();
        v.push_back(mask);
    }
    vector<int> last,exclude;
    vector<Count> dp(n*n);
    for (int i=0;i<n;++i) {
        last.push_back(i); exclude.push_back(0);
        dp[index[1<<i]*n+i]=1;
    }
    for (int d=1;d<n;++d) {
        vector<int> nextLast,nextExclude(n),state(n*n);
        for (int i=0;i<n;++i) nextLast.push_back(i);
        for (int i=0;i<n;++i) for (int j=0;j<n;++j) {
            int bad=d+1==n?0:triples[((d+1)*n+i)*n+j];
            if (bad) {
                state[i*n+j]=nextLast.size();
                nextLast.push_back(j); nextExclude.push_back(bad);
            } else state[i*n+j]=j;
        }
        vector<Count> ndp(layer[d+1].size()*nextLast.size());
        for (int mask:layer[d]) {
            const Count *row=&dp[index[mask]*last.size()];
            for (int q=0;q<(int)last.size();++q) if (row[q]) {
                int i=last[q];
                int allowed=full&~(mask|exclude[q]|pairs[d*n+i]);
                for (;allowed;allowed&=allowed-1) {
                    int j=__builtin_ctz(allowed);
                    ndp[index[mask|(1<<j)]*nextLast.size()+state[i*n+j]]+=row[q];
                }
            }
        }
        dp.swap(ndp); last.swap(nextLast); exclude.swap(nextExclude);
    }
    return accumulate(dp.begin(),dp.end(),0ULL);
}
int main() {
    int n,m;
    while (cin>>n>>m) {
        assert(2<=n && n<=18);
        vector<Rule> rules(m);
        for (auto &r:rules) {
            cin>>r.pos>>r.a>>r.b>>r.c;
            assert(r.pos>=0 && r.pos+(r.c<0?2:3)<=n);
        }
        Count f=avoid(n,rules,false);
        assert(f==avoid(n,rules,true));
        cout<<f<<endl;
    }
}
