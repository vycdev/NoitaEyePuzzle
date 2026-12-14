// Rank-mask obstruction for W693. No slots or labels in the input.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <set>
#include <vector>
using namespace std;
using Mask = __uint128_t;
using List = vector<Mask>;
using Family = vector<List>;
constexpr int LIMIT = 2000000;
enum Verdict { OPEN=0, REJECT=1, CAP=2 };
int weight(Mask v) {
    return __builtin_popcountll((uint64_t)v)+__builtin_popcountll((uint64_t)(v>>64));
}
int visit(const Family& f, int lim, int d, Mask seen, int& count, int& depth) {
    if (d==(int)f.size()) return OPEN;
    depth = max(depth, d+1);
    for (Mask m : f[d]) {
        if (count==LIMIT) return CAP;
        ++count;
        if (weight(m|seen)<=lim) {
            int v=visit(f,lim,d+1,m|seen,count,depth);
            if (v!=REJECT) return v;
        }
    }
    return REJECT;
}
// Independent breadth-first check on the remaining unused sites.
// Start with a full complement. Intersect with one allowed complement
// from each group. Identical residual sets can be merged exactly.
int breadth(const Family& comp, int lim, int& count, int& depth) {
    const Mask full = (Mask(1)<<83)-2;
    set<Mask> layer{full};
    for (const List& group : comp) {
        ++depth;
        set<Mask> next;
        for (Mask residue : layer) for (Mask spare : group) {
            if (count==LIMIT) return CAP;
            ++count;
            Mask left = residue & spare;
            if (weight(left)>=82-lim) next.insert(left);
        }
        if (next.empty()) return REJECT;
        layer.swap(next);
    }
    return OPEN;
}
int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);
    int n,lim;
    while (cin>>n>>lim) {
        Family f(n), g(n);
        for (int i=0;i<n;++i) {
            int length;
            cin>>length;
            for (int k=0;k<length;k++) {
                uint64_t lo,hi;
                cin>>lo>>hi;
                Mask m=(Mask(hi)<<64)+lo;
                assert(!(m&1) && (m>>83)==0);
                f[i].push_back(m);
            }
            cin>>length;
            for (int k=0;k<length;k++) {
                uint64_t lo,hi;
                cin>>lo>>hi;
                g[i].push_back((Mask(hi)<<64)+lo);
            }
            assert(cin && f[i].size()==g[i].size());
        }
        int a=0,b=0,d=0,e=0;
        int x=visit(f,lim,0,0,a,d), y=breadth(g,lim,b,e);
        assert(x==CAP || y==CAP || x==y);
        cout<<x<<" "<<a<<" "<<d<<" "<<y<<" "<<b<<" "<<e<<endl;
    }
}
