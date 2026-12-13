// Two exact traversals of a marker parse. Work in reading direction of the length.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <vector>
#include <array>
using U=unsigned char;
using Mask=__uint128_t;
struct Output {
    uint64_t count=0,xorhash=0,sum=0;
    uint64_t freq[84]={};
    void hit(Mask signs,int end){
        uint64_t z=(uint64_t)signs+0x9e3779b97f4a7c15ULL*((uint64_t)(signs>>64)+end*0x1000000ULL);
        z=(z^(z>>30))*0xbf58476d1ce4e5b9ULL;
        z=(z^(z>>27))*0x94d049bb133111ebULL;
        z^=z>>31;
        ++count;xorhash^=z;sum+=z;
        ++freq[__builtin_popcountll(signs)+__builtin_popcountll(signs>>64)];
    }
};
using Sink=void(*)(uint64_t,uint64_t,int);
struct Forward {
    const U *x;
    int n,m,mod;
    Output *out;
    Sink sink;
    int binding[83]={}; // one plus code
    void visit(int p,Mask markers,Mask letters,Mask used){
        if(p==n){return;}
        Mask bit=Mask(1)<<x[p];
        if(bit&letters)return;
        markers|=bit;
        for(int k=1;k<=m;++k){
            if(p+k<n){
                Mask l=Mask(1)<<x[p+k];
                if(l&markers)break;
                letters|=l;
            }
            int code=k%mod;
            Mask tag=Mask(1)<<code;
            int old=binding[x[p]];
            if(old ? old!=code+1 : bool(used&tag))continue;
            binding[x[p]]=code+1;
            if(p+k+1>=n){
                out->hit(markers,k);
                if(sink)sink(markers,markers>>64,k);
            }else visit(p+k+1,markers,letters,used|tag);
            binding[x[p]]=old;
        }
    }
    void run(){
        Mask letters=0;
        for(int i=0;i<=m && i<n;++i){
            visit(i,0,letters,0);
            letters|=Mask(1)<<x[i];
        }
    }
};

// Independently choose rank classes. Selecting a rank obliges every one of
// its positions. A newly selected rank has to debut at this exact position.
// Validate lengths only when both bounding markers have been chosen.
struct Sets {
    const U *x;
    int n,m,mod;
    Output *out;
    int first[83],next[256],rankFor[128];
    int codeFor[83];
    bool legal(int v,int code)const{
        return (rankFor[code]<0 || rankFor[code]==v) &&
               (codeFor[v]<0 || codeFor[v]==code);
    }
    void visit(int p,Mask selected,int required){
        int v=x[p];
        int limit=std::min({n-1,p+m+1,required});
        if(required==n){
            for(int k=std::max(1,n-1-p);k<=m;++k)
                if(legal(v,k%mod))out->hit(selected,k);
        }
        for(int q=p+2;q<=limit;++q){
            int w=x[q];
            if(q!=required && first[w]!=q)continue;
            int code=(q-p-1)%mod;
            if(!legal(v,code))continue;
            int old=codeFor[v];
            rankFor[code]=v;
            codeFor[v]=code;
            int must;
            if(q<required)must=std::min(required,next[q]);
            else {
                must=n;
                for(int j=q+1;j<n;++j)
                    if((selected>>x[j])&1){must=j;break;}
            }
            visit(q,selected|(Mask(1)<<w),must);
            codeFor[v]=old;
            if(old<0)rankFor[code]=-1;
        }
    }
    void run(){
        std::fill_n(first,83,n);
        std::fill_n(rankFor,128,-1);
        std::fill_n(codeFor,83,-1);
        for(int i=n-1;i>=0;--i){next[i]=first[x[i]];first[x[i]]=i;}
        for(int p=0;p<=m && p<n;++p)
            if(first[x[p]]==p)visit(p,Mask(1)<<x[p],next[p]);
    }
};
extern "C" void both(const U *x,int n,int m,int mod,Output *a,Output *b,Sink sink){
    assert(n>m && n<=256 && m<127);
    Forward{x,n,m,mod,a,sink}.run();
    Sets s{};
    s.x=x;s.n=n;s.m=m;s.mod=mod;s.out=b;
    s.run();
}
