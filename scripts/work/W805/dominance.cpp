// For every practice position count dominated eye vectors in each prefix.
// Every candidate block is contiguous within one such array.
#include <cstdint>
#include <vector>
#include <cassert>
using B=uint8_t;
extern "C" void lower(const B*eye,int n,const B*train,int m,const B*wrong,
                      const int *bounds,int r,int dims,B *answer) {
    std::vector<int> prefix(m*(n+1));
    for(int i=0;i<m;i++) {
        int *p=prefix.data()+i*(n+1);
        for(int j=0;j<n;j++){
            bool keep=true;
            for(int k=0;k<dims;k++) {
                if(train[9*i+k]<eye[9*j+k]) {keep=false;break;}
            }
            p[j+1]=p[j]+int(keep);
        }
    }
    for(int k=0;k<r;k++){
        int a=bounds[2*k],b=bounds[2*k+1],len=b-a;
        assert(0<=a && b<=n && len>=8);
        int start=0,latest=-1;
        B status=0;
        for(int i=0;i<m;i++) {
            const int *p=prefix.data()+i*(n+1);
            if(p[b]==p[a]) {start=i+1;continue;}
            if(wrong[i]) latest=i;
            if(i+1-start>=len) {
                status=1;
                if(latest>=start) {status=2;break;}
            }
        }
        answer[k]=status;
    }
}
