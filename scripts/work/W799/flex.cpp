// Follow-up 5. All zero/one-per-role change positions outside the common 28.
// A partial label map is a matching. Overlay two matchings. A path with h
// edges costs floor(h/2) swaps; a cycle costs h/2-1. Equal parallel edges
// are length-two cycles. Count via the changes in that sum on merging.
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;

namespace {
struct Links {
    int parent[166],edges[166];
    int find(int x) {
        while(x!=parent[x]) x=parent[x];
        return x;
    }
    int cost(const unsigned char *x,const unsigned char *y,int a,int b,int c,int d) {
        // Initialize only touched vertices; no more edges can be added to
        // a closed cycle because both maps are injective.
        for(int i=a;i<b;i++) {parent[x[i]]=x[i];parent[83+y[i]]=83+y[i];}
        for(int i=c;i<d;i++) {parent[x[i]]=x[i];parent[83+y[i]]=83+y[i];}
        for(int i=a;i<b;i++) {edges[x[i]]=edges[83+y[i]]=0;}
        for(int i=c;i<d;i++) {edges[x[i]]=edges[83+y[i]]=0;}
        int total=0;
        for(int t=0;t<2;t++) {
            uint64_t seen[2]={};
            for(int i=t?c:a;i<(t?d:b);i++) {
                uint64_t &word=seen[x[i]>>6],bit=uint64_t(1)<<(x[i]&63);
                if(word&bit) continue;
                word|=bit;
                int u=find(x[i]),v=find(83+y[i]);
                if(u==v) continue;  // odd path closed: no increment
                total+=(edges[u]|edges[v])&1;
                edges[u]+=edges[v]+1;
                parent[v]=u;
            }
        }
        return total;
    }
};
}

extern "C" void pairs(const unsigned char *x,const unsigned char *y,int lo,int hi,
                      const int *first,int n,const int *second,int m,unsigned char *out){
    // low[b] is the earliest possible bijective start ending just before b.
    // last[t] is the most recent occurrence of the intact arrow at t,
    // where earlier than low[t] is irrelevant.
    int low[52], last[52],px[83]={},py[83]={};
    low[lo]=lo;
    for(int t=lo;t<hi;t++){
        int i=px[x[t]],j=py[y[t]];
        low[t+1]=i==j?low[t]:max(low[t],max(i,j));
        last[t]=(i==j?i-1:-1);
        px[x[t]]=py[y[t]]=t+1;
    }
    // Cache by the two actual split coordinates. A cut outside the shared
    // part has no effect on the pair. -1 denotes no change.
    unsigned char cache[52][52]={};
    for(int u=0;u<n;u++) for(int v=0;v<m;v++) {
        int f=first[u],g=second[v];
        if(f==g && f!=-1){*out++=0;continue;}
        if(f<lo || f>=hi) f=hi;
        if(g<lo || g>=hi) g=hi;
        if(f>g) swap(f,g);
        auto &value=cache[f][g];
        if(!value) {
            int splits[3]={f,g,hi};
            int starts[3]={lo,f+1,g+1};
            int k=(f==hi?1:(g==hi?2:3));
            bool ok=true;
            for(int h=0;h<k;h++){
                int a=starts[h],b=splits[h];
                if(a<low[b] || (b<hi && last[b]>=a)) {ok=false;break;}
            }
            value=ok?3:1;
            if(ok) {
                Links links;
                for(int l=0;l<k;l++) for(int r=l+1;r<k;r++) {
                    if(starts[l]==splits[l] || starts[r]==splits[r]) continue;
                    if(starts[l]>=low[splits[r]]) continue;
                    if(links.cost(x,y,starts[l],splits[l],starts[r],splits[r])>2*(r-l))
                        value=2;
                }
            }
        }
        *out++=value-1;
    }
}

extern "C" void merge3(const unsigned char *ab,const unsigned char *ac,const unsigned char *bc,
                       int n,int m,int h,int *counts) {
    for(int i=0;i<n;i++) for(int j=0;j<m;j++) {
        int f=ab[i*m+j];
        if(f) for(int k=0;k<h;k++){
            int v=min(f,min(int(ac[i*h+k]),int(bc[j*h+k])));
            int edits=(i!=0)+(j!=0)+(k!=0);
            counts[edits]+=v>=1;
            counts[4+edits]+=v>=2;
        }
    }
}
