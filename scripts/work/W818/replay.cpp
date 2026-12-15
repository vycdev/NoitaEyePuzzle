// Verify a physical extension of every accepted timing on the even runs.
#include "../W800/slots.cpp"
#include <ctime>
namespace physical {
using W=unsigned __int128;
using L=uint64_t;
struct Audit {
    int a,b,lo,h,offset[9],bar;
    const U *g,*sizes;
    U undo[160][83],forward[160][83],z[9][160];
    int tr[160],previous[160],next[160];
    W total=0,pre[161]={1},post[161]={};
    bool legal[160][161]={};
    L tested=0,relaxed=0,emissions=0;
    void prepare(int blocked,const U* lens,const U* raw,int lower,int upper){
        bar=blocked;g=raw;sizes=lens;
        a=lower;b=upper;lo=a-15;
        h=*max_element(lens,lens+9);
        offset[0]=0;
        for(int p=1;p<9;p++)offset[p]=offset[p-1]+lens[p-1];
        // From the initial state, use exact integer comparisons to round.
        L s=234899046,mod=2147483647;
        for(int j=0;j<83;j++)s=16807*s%mod;
        assert(s==1914101305);
        for(int t=0;t<h;t++){
            iota(undo[t],undo[t]+N,0);
            iota(forward[t],forward[t]+N,0);
            int js[N];
            for(int j=N-1;j;j--){
                s=16807*s%mod;
                js[j]=(j*s*2+mod)/(mod*2);
                swap(undo[t][j],undo[t][js[j]]);
            }
            for(int j=1;j<N;j++)swap(forward[t][j],forward[t][js[j]]);
            for(int x=0;x<N;x++)assert(forward[t][undo[t][x]]==x);
        }
        // Build an independent graph of legal blocks. Assign the seam
        // comparison to the left edge, including the last shorter panel.
        for(int s=0;s<h;s++)for(int e=s+1;e<=min(h,s+16);e++){
            if(e<h && e-s<2)continue;
            bool ok=true;
            for(int p=0;p<9;p++){
                const U* row=g+offset[p];
                if(s==0 && undo[s][row[0]]==bar)ok=false;
                for(int t=s+1;t<min(e,int(sizes[p]));t++)if(row[t]==row[t-1])ok=false;
                if(e<sizes[p] && undo[s][row[e-1]]==undo[e][row[e]])ok=false;
            }
            if(ok){
                legal[s][e]=true;
                if(pre[s])previous[e]=s;
                pre[e]+=pre[s];
            }
        }
        post[h]=1;
        for(int s=h-1;s>=0;s--)for(int e=s+1;e<=min(h,s+16);e++)if(legal[s][e] && post[e]){
            next[s]=e;post[s]+=post[e];
        }
        assert(pre[h]==post[0]);
    }
    void verify(W bits,int m,const int* act,const U* coords){
        int first=-1,last=-1;
        for(int j=lo;j<=b;j++){
            if(bits&1){
                if(first<0)first=j;
                else assert(legal[last][j] && j>a);
                last=j;
            }
            bits>>=1;tr[j]=last;
        }
        assert(!bits && first>=0 && first<=a && pre[first]);
        for(int e=first;e;e=previous[e])fill(tr+previous[e],tr+e,previous[e]);
        W tail=0;
        for(int e=b+1;e<=min(h,last+16);e++)if(legal[last][e])tail+=post[e];
        assert(tail);
        total+=pre[first]*tail;
        int e=next[last];
        assert(e>b);
        fill(tr+last,tr+e,last);
        for(;e<h;e=next[e])fill(tr+e,tr+next[e],e);
        for(int p=0;p<9;p++){
            int prev=bar;
            for(int t=0;t<sizes[p];t++){
                int x=g[offset[p]+t],s=tr[t];
                assert(s>=0 && s<=t && t-s<16);
                z[p][t]=undo[s][x];
                assert(z[p][t]!=prev && forward[s][z[p][t]]==x);
                prev=z[p][t];emissions++;
            }
        }
        U before[512],reads[512];
        assert(m<512);
        for(int i=0;i<m;i++){
            int p=coords[2*i],t=coords[2*i+1];
            assert(t>0 && t<=sizes[p]);
            reads[i]=t==sizes[p]?N:z[p][t];
            before[i]=z[p][t-1];
        }
        int result=audit(m,act,before,reads);
        assert(result>0);
        relaxed+=result==1;
        ++tested;
    }
};
}
extern "C" int reprint(int bar,const U* sizes,const U* g,int a,int b,int m,const int* act,const U* coords,
                       int n,const uint64_t* marks,double seconds,uint64_t* out){
    using namespace physical;
    Audit z;
    auto stop=clock()+seconds*CLOCKS_PER_SEC;
    z.prepare(bar,sizes,g,a,b);
    for(int i=0;i<n;i++){
        if((i&1023)==0 && clock()>stop)break;
        z.verify(W(marks[2*i])+(W(marks[2*i+1])<<64),m,act,coords);
    }
    L values[]={L(z.total),L(z.total>>64),z.tested,z.emissions,z.relaxed,L(z.pre[z.h]),L(z.pre[z.h]>>64)};
    copy_n(values,7,out);
    return z.tested==L(n);
}
