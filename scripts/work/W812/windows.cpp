// Relaxed window test. The two scans use opposite directions, a separate
// table construction and independent intersections. No mapping is saved.
#include <cstdint>
#include <cassert>
#include <algorithm>
using B=uint8_t;
using U=uint32_t;
constexpr U FULL=(1u<<30)-1;
extern "C" void windows(int size,const B *book,const B *y,const B *Q,
                        const B *C,const int8_t *D,int *counts){
    U a[64]={},b[64]={};
    for(int t=0;t<64;t++){
        for(int r=0;r<=30;r++){
            int v=D[82*r+y[t]];
            if(v>=0)a[t]|=1u<<v;
        }
        for(int j=0;j<30;j++)for(int r=30;r>=0;r--)
            if(Q[r*82+C[j]]==y[t])b[t]|=1u<<j;
        assert(a[t]==b[t]);
    }
    for(int off=0;off+64<=size;off++){
        const B *x=book+off;
        U front[30],back[30]={};
        std::fill(front,front+30,FULL);
        int stop=0;
        while(stop<64 && (front[x[stop]]&=a[stop]))stop++;
        int last=63;
        while(last>=0){
            back[x[last]]|=FULL^b[last];
            if(back[x[last]]==FULL)break;
            last--;
        }
        assert((stop==64)==(last<0));
        counts[stop]++;
        counts[65+last+1]++;
        if(!off || book[off-1]==29){
            counts[130+stop]++;
            if(stop<64){
                int visits=0;
                for(int t=stop;t>=0;t--)visits+=x[t]==x[stop];
                counts[195]=std::max(counts[195],visits);
            }
        }
    }
}
