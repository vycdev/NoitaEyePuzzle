// Minimum-length selection. Reuse diagonal conflict bounds from follow-up 3.
#include "intervals.cpp"
namespace {
constexpr int K=83;
struct Bridge {
    int inv[K],g[K];
    bool occupied[K];
    int hx,hy;
    // The full old map f must disagree at hx,hy. Require the new map
    // g = f o mu with mu reachable in at most two transpositions.
    bool fits(int i,int j) const {
        if(g[i]<0) return true;
        if(j==hx && g[i]==hy) return false;
        int target=inv[g[i]];
        return target==-1 ? !occupied[j] : target==j;
    }
    bool possible(const Byte*x,const Byte*y,int n,int cut) {
        hx=x[cut]; hy=y[cut];
        std::fill_n(inv,K,-1); std::fill_n(g,K,-1);
        std::fill_n(occupied,K,false);
        for(int i=0;i<cut;i++) {
            inv[y[i]]=x[i];
            occupied[x[i]]=true;
        }
        if(inv[hy]==hx) return false;
        int bad[4],m=0;
        for(int i=cut+1;i<n;i++) {
            int u=x[i];
            if(g[u]>=0) continue;
            g[u]=y[i];
            if(!fits(u,u)) {
                if(m==4) return false;
                bad[m++]=u;
            }
        }
        if(!m) return true;
        // Fix a violated row a -> b first. Afterwards at most one more
        // swap, not touching a, can be made. This includes both 3-cycles.
        int a=bad[0];
        for(int b=0;b<K;b++) if(b!=a && fits(a,b)){
            int left[4],count=0;
            if(!fits(b,a)) left[count++]=b;
            for(int i=1;i<m;i++) if(bad[i]!=b) left[count++]=bad[i];
            if(count>2) continue;
            if(!count) return true;
            int c=left[0];
            auto swap_ok=[&](int d){
                return d!=a && d!=c && fits(c,d==b?a:d) && fits(d,c==b?a:c);
            };
            if(count==2) {
                if(swap_ok(left[1])) return true;
            } else {
                for(int d=0;d<K;d++) if(swap_ok(d)) return true;
            }
        }
        return false;
    }
};

struct Collector {
    int low=0,high=N,shift=0;
    bool different=false,excluded[N]={};
    void add(int d,int first,int width,int cut){
        if(!shift) shift=d;
        if(d!=shift) different=true;
        low=std::max(low,first);
        high=std::min(high,first+width);
        if(cut>=0) excluded[first+cut]=true;
    }
};
}

extern "C" int check_gap(const Byte *x,const Byte *y,int n,int cut) {
    return Bridge().possible(x,y,n,cut);
}

// Return zero for no feasible shift, 999 for several. With mask null
// only existence is requested. The direction is supplied by the caller.
extern "C" int pair_nc(const Byte *x,const Byte *y,int a,int b,
                       int width,int pad,Byte *mask) {
    Collector results;
    Bridge bridge;
    if(mask) std::memset(mask,0,a);
    for(int d=width+49-a;d<=b-width-49;d++){
        if(!d) continue;
        int base=49+std::max(0,-d);
        int n=std::min(a,b-d)-base;
        const Byte *u=x+base,*v=y+base+d;
        Ranges k(u,v,n);
        for(int s=0;s+width<=n;s++){
            int t=s+width-1;
            if(k.earliest[t]<=s) {
                if(!mask) return d;
                results.add(d,s+base,width,-1);
                if(results.different) return 999;
            }
            int lo=std::max(s+pad,k.earliest[t]-1);
            int hi=std::min(t-pad,k.latest[s]+1);
            for(int j=lo;j<=hi;++j){
                if(k.previous[j]>=s) continue;
                if(!bridge.possible(u+s,v+s,width,j-s)) continue;
                if(!mask) return d;
                results.add(d,s+base,width,j-s);
                if(results.different) return 999;
            }
        }
    }
    if(mask && results.shift)
        for(int j=results.low;j<results.high;j++) mask[j]=!results.excluded[j];
    return results.shift;
}
