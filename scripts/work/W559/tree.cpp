// Enumerate rooted assignments of labelled exits. Input lists root as vertex n.
// Each current component is rooted at its only unassigned vertex.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <algorithm>
using Count = uint64_t;
struct Edge { int v, len; };
struct Node { int mass, parent, length, size; Edge out[84]; };
Node a[85];
int n;
Count hist[8000];
inline Edge climb(Edge e) {
    while(a[e.v].parent>=0) {
        e.len+=a[e.v].length;
        e.v=a[e.v].parent;
    }
    return e;
}
// Last variable vertices have fewer and fewer possible parents.
template<int K> void finish(int u, int s) {
    Node &b=a[u];
    for(int i=0;i<b.size;i++) {
        Edge e=climb(b.out[i]);
        if(e.v==u) continue;
        int cost=s+b.mass*e.len;
        if constexpr(K==1) {
            assert(e.v==n);
            hist[cost]++;
        } else {
            b.parent=e.v; b.length=e.len;
            a[e.v].mass+=b.mass;
            finish<K-1>(u+1,cost);
            a[e.v].mass-=b.mass;
            b.parent=-1;
        }
    }
}
void visit(int u,int s) {
    if(u==n-4) return finish<4>(u,s);
    if(u==n) { hist[s]++; return; }
    Node &b=a[u];
    for(int i=0;i<b.size;i++) {
        Edge e=climb(b.out[i]);
        if(e.v==u) continue;
        b.parent=e.v; b.length=e.len;
        a[e.v].mass+=b.mass;
        visit(u+1,s+b.mass*e.len);
        a[e.v].mass-=b.mass;
        b.parent=-1;
    }
}
int main() {
    int cost;
    if(scanf("%d%d",&n,&cost)!=2) return 1;
    assert(0<=n && n<84);
    for(int i=0;i<=n;i++) {
        Node &b=a[i];
        b.parent=-1;
        if(scanf("%d%d",&b.mass,&b.size)!=2)return 1;
        assert(b.size>=0 && b.size<=84);
        for(int j=0;j<b.size;j++) {
            Edge &e=b.out[j];
            if(scanf("%d%d",&e.v,&e.len)!=2)return 1;
            assert(e.v>=0 && e.v<=n && e.len>=1);
        }
    }
    visit(0,cost);
    for(int i=0;i<8000;i++) if(hist[i])printf("%d %llu\n",i,(unsigned long long)hist[i]);
}
