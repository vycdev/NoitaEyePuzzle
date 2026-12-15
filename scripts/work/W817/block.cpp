#include "filter.cpp"

// For an unchanged block of length >= H find its maximum length. Returning
// H-1 on a miss is a conservative upper bound for the other end.
struct Bound {
    const Frame &f;
    const U *wire;
    int N,H,route;
    bool reverse;
    At pt[MAXL];
    Bound(const Frame &f,const U *w,int n,int h,int route,bool reverse):
        f(f),wire(w),N(n),H(h),route(route),reverse(reverse){
        for(int i=0;i<N;i++) pt[i]=f.pt[w[reverse?N-1-i:i]];
    }
    int operator()(const U *edge,int available){
        int n=std::min(N,available);
        U tmp[MAXL],gap[MAXL];
        for(int j=0;j<n;j++) tmp[j]=reverse?edge[-1-j]:edge[j];
        if(!route){
            int last[MAXA]; std::fill_n(last,f.a,-1);
            for(int j=0;j<n;j++){
                int &l=last[tmp[j]];
                gap[j]=l<0?0:j-l;
                l=j;
            }
        }
        auto ok=[&](int k){
            return route?run_b(f,tmp,pt,k)==0:run_a(f,tmp,pt,k,gap)==0;
        };
        if(!ok(H)) return H-1;
        if(!route){
            int k=H; while(k<n && ok(k+1)) k++;
            return k;
        }
        int lo=H,hi=n+1;
        while(hi>lo+1) {
            int k=(lo+hi)/2;
            if(ok(k)) lo=k; else hi=k;
        }
        return lo;
    }
};

// Counts in order: covered smaller-or-equal input placements, maximal
// placements, candidates after both end bounds, linear hits, distinct offsets.
// The all-size count includes each possible pair (removed,inserted) at each cut.
extern "C" void blocks(int route,int a,int n,const U *B,const U *S,const U *wire,
                       const U *book,int size,const int *starts,int count,int N,int K,
                       int64_t *totals,int *hits){
    assert(a+1<=MAXA && N+1<=MAXL && N>K && !((N-K)&1));
    Frame f(a+1,n,B,S,route);
    int H=(N-K)/2;
    Bound left(f,wire,N,H,route,false),right(f,wire,N,H,route,true);
    int last_end=std::min(size,starts[count-1]+N+K);
    std::vector<int> tail(last_end+1,-1);
    for(int k=0;k<count;k++){
        int i=starts[k];
        assert(i>=0 && i+N<=size);
        int lmax=left(book+i,size-i);
        for(int d=-K;d<=K;d++){
            int delta=route?-d:d;
            int end=i+N+delta;
            if(end>size) continue;
            int v=K-std::max(delta,0), kept=N-v;
            int low=std::max(-delta,0);
            totals[0]+=int64_t(v-low+1)*(2*(N+1)-low-v)/2;
            totals[1]+=kept+1;
            if(tail[end]<0) tail[end]=right(book+end,end);
            int l0=std::max(0,kept-tail[end]),l1=std::min(kept,lmax);
            for(int L=l0;L<=l1;L++){
                int R=kept-L;
                totals[2]++;
                U text[MAXL],gap[MAXL]; At z[MAXL];
                // Unique extra symbol, hence its fake observation adds no row.
                for(int j=0;j<L;j++){
                    text[j]=book[i+j]; z[j]=f.pt[wire[j]];
                }
                text[L]=a; z[L]=f.pt[wire[0]];
                for(int j=0;j<R;j++){
                    text[L+1+j]=book[end-R+j]; z[L+1+j]=f.pt[wire[N-R+j]];
                }
                int len=kept+1;
                if(route){
                    if(run_b(f,text,z,len)) continue;
                }else{
                    int prev[MAXA]={};
                    for(int j=0;j<len;j++){
                        int &b=prev[text[j]];
                        gap[j]=b?j+1-b:0; b=j+1;
                    }
                    if(run_a(f,text,z,len,gap)) continue;
                }
                totals[3]++; hits[k]++;
            }
        }
        totals[4]+=bool(hits[k]);
    }
}
