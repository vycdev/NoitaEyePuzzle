// Independent all-character scan. 12 base-32 lanes per word. A kernel
// short relation sums without any inter-lane carry. Long ones fold every 14.
#include <cstdint>
#include <vector>
#include <algorithm>
using namespace std;
using L = uint64_t;
static constexpr L ones = (~L(0) >> 4)/31;
static inline L mod3(L x) {
    // Fold at 4: 0..30 -> 0..10 -> 0..4. Subtract 3 once if >=3.
    x = (x & (3*ones)) + ((x>>2) & (7*ones));
    x = (x & (3*ones)) + ((x>>2) & (3*ones));
    return x - 3*(((x+ones)>>2)&ones);
}
static inline L mix(L x) {
    x = (x ^ (x>>29))*0xd6e8feb86659fd93ULL;
    return x ^ (x>>32);
}
extern "C" int scan(const uint8_t* t,int size,const uint8_t* rel,int width,int* pairs,int cap) {
    int m=size-4*width+1;
    if(m<=0 || m>=(1<<21)) return -2;
    vector<L> pos(size-3),neg(size-3);
    for(int i=0;i<size-3;i++) {
        L a=0,b=0;
        for(int j=0;j<12;j++) {
            L d=t[3*i+j];
            a|=d<<(5*j);
            b|=((3-d)%3)<<(5*j);
        }
        pos[i]=a; neg[i]=b;
    }
    vector<L> hash(m,0), sums(m,0);
    for(int d=0;d<2;d++) {
        fill(sums.begin(),sums.end(),0);
        int terms=0;
        for(int j=0;j<width;j++) {
            int k=rel[width*d+j];
            if(!k) continue;
            const L *x=(k==1?pos:neg).data()+4*j;
            for(int i=0;i<m;i++) sums[i]+=x[i];
            terms++;
#ifdef LONG_RELATIONS
            if (terms==14){
                for(int i=0;i<m;i++) sums[i]=mod3(sums[i]);
                terms=0;
            }
#endif
        }
        if(terms>15) return -3;
        for(int i=0;i<m;i++) {
            L a=mod3(sums[i]);
            hash[i] = mix(hash[i]+a+0x9e3779b97f4a7c15ULL);
        }
    }
    int slots=1;
    while(slots<2*m) slots*=2;
    vector<L> table(slots,0);
    constexpr L lower=(1<<21)-1;
    int count=0;
    for(int i=0;i<m;i++) {
        L k=hash[i]&~lower;
        int j=hash[i] & (slots-1);
        while(table[j]) {
            if((table[j]&~lower)==k) {
                if(count>=cap) return -1;
                pairs[2*count]=int(table[j]&lower)-1;
                pairs[2*count+1]=i;
                count++;
            }
            j=(j+1)&(slots-1);
        }
        table[j]=k | (i+1);
    }
    return count;
}
