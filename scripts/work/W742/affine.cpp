#include <cstdint>
#include <ctime>
#include <algorithm>
using B=unsigned char;
using U=uint64_t;
struct Turns {
    B offset[64][30];
};
// Forward uses a visit tag and precomputed event x predecessor tables.
// Backward uses raw arithmetic and two occupancy words per excerpt.
extern "C" int phase(int n,int A,int len,const B *src,const int *starts,int count,
                     const B *k,const B *y,int u,int alt,int *out,int cap,double seconds){
    auto start=clock();
    Turns t;
    for(int i=1;i<len;++i)for(int x=0;x<A;x++)t.offset[i][x]=(k[i]+y[i]+u*x)%n;
    B owner[82]={};
    int stamp[82];std::fill_n(stamp,n,-1);
    int hits=0;
    for(int s=0;s<count;s++){
        if((s&16383)==0 && clock()-start>=seconds*CLOCKS_PER_SEC)return -1;
        auto p=src+starts[s];
        if(!alt){
            int i=1;
            for(;i<len;i++){
                int b=t.offset[i][p[i-1]];
                if(stamp[b]==s&&owner[b]!=p[i])break;
                stamp[b]=s;owner[b]=p[i];
            }
            if(i<len)continue;
        }else{
            int i=len-1;
            U used[2]={};
            for(;i>=1;--i){
                int b=(u*p[i-1]+k[i]+y[i]+17)%n;
                U z=U(1)<<(b%64);
                if((used[b/64]&z)&&owner[b]!=p[i])break;
                used[b/64]|=z;owner[b]=p[i];
            }
            if(i)continue;
        }
        if(hits>=cap)return -2;
        out[hits++]=starts[s];
    }
    return hits;
}
