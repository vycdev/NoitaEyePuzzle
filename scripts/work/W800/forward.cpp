// Route B. Extend one block, clock by clock. Keep each partial bijection
// alive across all intervening boundaries, undoing bindings on return.
#include <cstdint>
#include <ctime>
#include <vector>
#include <algorithm>
#include <numeric>
#include <cassert>
using namespace std;
namespace front {
using U=uint8_t;
using Wide=unsigned __int128;
constexpr int N=160;
struct Link {int p,a,q,b,id;};
struct Walker {
    bool adjacent=true;
    int length=0,low=N,high=-1,cap,minstep,blocked;
    vector<int> panels[N];
    vector<Link> ends[N];
    int labels[9][N][N]; // by block start, then clock
    const U* fixed=nullptr;
    bool blocks=false;
    int active[N],mask[N],witness[N];
    int left[32][83]={},right[32][83]={};
    int *trail[32*N*2];
    int depth=0;
    Wide total[N][N]={};
    bool known[N][N]={},first=true,decision;
    uint64_t tries=0,nodes=0,adj=0,clash=0,hits=0,links=0;
    clock_t limit;
    void prepare(int n,const U* lens,const U* g,const U* spans,int nr,int alphabet,
                 int skip,int inv,int width,int bar,int lower,int stride){
        assert(n<=9 && nr<=32 && alphabet<=83);
        cap=width; minstep=lower; blocked=bar; adjacent=bar!=alphabet;
        blocks=stride<0; if(blocks)stride=-stride;
        int offset[9];
        int size=0;
        for(int p=0;p<n;p++){
            offset[p]=size;
            size+=lens[p];
            assert(lens[p]<=N);
            length=max(length,int(lens[p]));
            for(int t=0;t<lens[p];t++)panels[t].push_back(p);
        }
        int state=234899046;
        auto next=[&](){
            state=16807*(state%127773)-2836*(state/127773);
            if(state<0) state+=2147483647;
            return state;
        };
        // Retain Schrage states at pre-draw offsets for the delayed menu.
        // A single-threaded traversal fills each position just once.
        static vector<int> state_at{234899046};
        state=state_at.back();
        while(int(state_at.size())<=skip) state_at.push_back(next());
        state=state_at[skip];
        for(int s=0;s<length;s++){
            int u[83],swapTo[83];
            iota(u,u+alphabet,0);
            for(int j=alphabet-1;j>=alphabet-stride;j--){
                int64_t r=int64_t(next())*j;
                swapTo[j]=int(r/2147483647)+(r%2147483647>=1073741824);
            }
            // Reverse swap order on an identity list to undo W directly.
            if(!inv) for(int j=alphabet-stride;j<alphabet;j++) swap(u[j],u[swapTo[j]]);
            else for(int j=alphabet-1;j>=alphabet-stride;j--) swap(u[j],u[swapTo[j]]);
            for(int t=s;t<(blocks?length:min(length,s+cap));t++)
                for(int p:panels[t]) labels[p][s][t]=u[g[offset[p]+t]];
        }
        for(int k=0;k<nr;k++){
            int p=*spans++,a=*spans++,q=*spans++,b=*spans++,m=*spans++;
            assert(a+m<=lens[p] && b+m<=lens[q]);
            for(int j=0;j<m;j++) {
                int t=max(a,b)+j;
                ends[t].push_back({p,a+j,q,b+j,k});
                low=min(low,min(a,b)+j);
                high=max(high,t);
            }
        }
    }
    bool extend(int s,int t,int k) {
        active[t]=s; mask[t]=blocks?k:s;
        if(adjacent) for(int p:panels[t]){
            int prev=t?labels[p][mask[t-1]][t-1]:blocked;
            if(labels[p][mask[t]][t]==prev){++adj;return false;}
        }
        for(auto x:ends[t]){
            ++links;
            int a=labels[x.p][mask[x.a]][x.a], b=labels[x.q][mask[x.b]][x.b];
            auto &u=left[x.id][a],&v=right[x.id][b];
            if(u || v){
                if(u!=b+1 || v!=a+1){++clash;return false;}
            }else{
                u=b+1; v=a+1;
                trail[depth++]=&u;
                trail[depth++]=&v;
            }
        }
        return true;
    }
    Wide walk(int s,int k=0) {
        if(s==length){
            if(first){first=false;copy_n(active,length,witness);}
            return 1;
        }
        if((++nodes & 8191)==0 && clock()>limit) throw 1;
        int old=depth;
        // First check the seam. After that the preceding block has
        // no effect outside the copy region, even for the final clip.
        int index=blocks?k:0;
        if(!extend(s,s,k)){
            while(depth>old) *trail[--depth]=0;
            return 0;
        }
        bool cache=s<=low || s>high;
        if(cache && known[s][index]){
            ++hits;
            while(depth>old) *trail[--depth]=0;
            return total[s][index];
        }
        Wide ways=0;
        for(int e=s+1;e<=min(s+cap,length);e++){
            if(e>s+1 && !extend(s,e-1,k))break;
            if(e<s+minstep && e!=length)continue;
            if(fixed && e!=length && fixed[e]!=e) continue;
            ++tries;
            ways+=walk(e,k+1);
            if(fixed) break;
            if(ways && decision)break;
        }
        while(depth>old) *trail[--depth]=0;
        if(cache){known[s][index]=true;total[s][index]=ways;}
        return ways;
    }
};
}
extern "C" int search(int n,const uint8_t* lens,const uint8_t* prints,const uint8_t* spans,int nr,
                      int alpha,int stop,int typ,int width,int bar,int lo,int stride,
                      int once,double budget,uint8_t* witness,uint64_t* out){
    using namespace front;
    Walker w;
    w.limit=clock()+budget*CLOCKS_PER_SEC;
    w.decision=once;
    if(once==2) w.fixed=witness;
    w.prepare(n,lens,prints,spans,nr,alpha,stop,typ,width,bar,lo,stride);
    Wide value=0;
    int status=0;
    try{value=w.walk(0);status=value>0;}catch(int){status=-1;}
    if(status==1)copy_n(w.witness,w.length,witness);
    uint64_t r[]={uint64_t(value),uint64_t(value>>64),w.nodes,w.tries,w.adj,w.clash,w.hits,w.links};
    copy_n(r,8,out);
    return status;
}
