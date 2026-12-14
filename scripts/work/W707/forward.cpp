// W707. Traverse all common states before the split, not generator seeds.
// Input rows: prime multiplier update(0,1,2) lead length zE... zW...
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <vector>
using namespace std;
using U = uint64_t;
struct Map { U a, b; };
struct Counts {
    U hit = 0;
    vector<U> here, full;
    Counts(int n): here(n), full(n) {}
    void record(int len, bool valid) {
        for(int i=0;i<len;i++) { ++here[i]; full[i] += valid; }
    }
    void dump() const {
        cout << hit << ' ';
        for(auto k : here) cout << k << ' ';
        for(auto k : full) cout << k << ' ';
    }
};
U inverse(U a, U p) {
    U r=1;
    for(U e=p-2;e;e>>=1,a=a*a%p) if(e&1) r=r*a%p;
    return r;
}
template<U P> void census(U prime, U g, int mode, int lead, int n) {
    const U p = P ? P : prime;
    array<vector<Map>,2> affine;
    vector<U> faults;
    // a*s+b is the draw before feeding back event i. Add roots of
    // post-event states through lead-1, including zeros followed by revival.
    for(auto &path:affine) {
        U a=1,b=0;
        for(int i=0;i<lead+n;i++) {
            U z; cin>>z;
            assert(z>0 && z<p);
            a=a*g%p; b=b*g%p;
            path.push_back({a,b});
            if(mode==2) {a=a*z%p; b=b*z%p;}
            else b=(b+(mode?g:1)*z)%p;
            if(i<lead && b) faults.push_back((p-b)*inverse(a,p)%p);
        }
        path.push_back({a,b});   // nonzero final state required too
    }
    sort(faults.begin(),faults.end());
    faults.erase(unique(faults.begin(),faults.end()),faults.end());
    faults.push_back(p);
    auto bad=faults.begin();
    Counts r(n),m(n);
    auto R=[=](U u){return (81*u+p/2)/p;};
    Map e=affine[0][lead], w=affine[1][lead];
    U x=e.b,y=w.b;
    for(U s=1;s<p;s++) {
        x+=e.a; if(x>=p) x-=p;
        y+=w.a; if(y>=p) y-=p;
        bool a=R(x)==R(y), b=x%82==y%82;
        if(s==*bad) {++bad; continue;}
        if(!a && !b) continue;
        r.hit+=a; m.hit+=b;
        int nr=a,nm=b;
        bool legal=true;
        for(int j=1;j<=n;j++) {
            Map h=affine[0][lead+j], k=affine[1][lead+j];
            U u=(h.a*s+h.b)%p,v=(k.a*s+k.b)%p;
            // A zero draw at j means the state after j-1 faulted.
            if(!u || !v) { legal=false; nr=min(nr,j-1); nm=min(nm,j-1); break; }
            if(j==n) break;
            if(nr==j && R(u)==R(v)) ++nr;
            if(nm==j && u%82==v%82) ++nm;
            if(nr+nm==0 || (mode==2 && max(nr,nm)<=j)) break;
        }
        r.record(nr,legal); m.record(nm,legal);
    }
    assert(*bad==p);
    r.dump(); m.dump(); cout<<'\n';
}
int main() {
    U p,g; int mode, lead,n;
    while(cin>>p>>g>>mode>>lead>>n) {
        assert(g>0 && g<p && n>0 && p<=2147483647);
        if(p==2147483647) census<2147483647>(p,g,mode,lead,n);
        else census<0>(p,g,mode,lead,n);
    }
}
