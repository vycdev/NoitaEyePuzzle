// Second inversion for the complete W783 printing menu. No cache.
#include <algorithm>
#include <numeric>
#include <cassert>
#include <cstdint>
using B = unsigned char;
extern "C" int unprint(int k, int start,int width,int kind,const B* order,
                       const B* lengths,const B* src,B* dst) {
    constexpr int M=2147483647;
    int64_t s=234899046;
    for(int i=0;i<k;i++) s=16807*s%M;
    int top=*std::max_element(lengths,lengths+9)-start;
    B rev[150][83],pos[83];
    for(int i=0;i<83;i++) pos[order[i]]=i;
    int bar=start==1 ? order[0] : 5;
    B inverse[83];
    for(int t=0;t<top;t++) {
        if(!t || kind<2) std::iota(inverse,inverse+width,0);
        // Right-compose inverse by each new exchange in its generation order.
        B q[83];
        std::iota(q,q+width,0);
        for(int i=width-1;i>0;i--) {
            s=s*16807%M;
            int j=int(i*s/M)+(i*s%M>M/2);
            std::swap(q[i],q[j]);
        }
        B result[83];
        for(int j=0;j<width;j++) result[q[j]]=inverse[j];
        std::copy_n(result,width,inverse);
        for(int i=0;i<width;i++) {
            if(kind%2) rev[t][inverse[i]]=i;
            else rev[t][i]=inverse[i];
        }
    }
    int invalid=0;
    for(int p=0;p<9;p++) {
        std::copy_n(src,start,dst);
        int a=bar,b=bar;
        for(int j=start;j<lengths[p];j++) {
            int g=src[j],u;
            if(width==82){
                if(a==g) return -1;
                int z=rev[j-start][pos[g]-(pos[g]>pos[a])];
                u=order[z+(z>=pos[b])];
            }else u=rev[j-start][g];
            invalid+=u==b;
            dst[j]=u;
            a=g;
            b=u;
        }
        src+=lengths[p];dst+=lengths[p];
    }
    return invalid;
}
