// Exact modular determinants of many minors sharing their first n-1 rows.
// Inputs have entries in [-2,2]. Caller supplies primes and bounds.
#include <cstdint>
#include <vector>
#include <algorithm>
#include <cassert>
using std::vector;
using u32=uint32_t;
using u64=uint64_t;
static u64 inverse(u64 a, u64 p) {
    u64 b=1;
    for (u64 k=p-2;k;k>>=1,a=(a*a)%p) if(k&1)b=b*a%p;
    return b;
}

extern "C" void endings(int n, int m, const int8_t* src, u32 p, u32* det) {
    // At most n products <p^2 per coordinate, n<=729, p<2^27.
    assert(n>=1 && m>=n && n<=729 && p<(1U<<27));
    vector<u64> z(n*m);
    for(int i=0;i<n*m;i++) z[i]=(src[i]<0?p+src[i]:src[i]);
    u64 acc=1;
    for(int j=0;j<n-1;j++){
        int i=j, c=j;
        for(;;) {
            while(i<n-1 && z[i*n+c]%p==0) i++;
            if(i<n-1) break;
            if(++c==n) {
                std::fill(det,det+m-n+1,0);
                return;
            }
            i=j;
        }
        if(c!=j) {
            for(int k=j;k<m;k++) std::swap(z[k*n+j],z[k*n+c]);
            acc=p-acc;
        }
        auto *r=&z[j*n];
        if(i!=j){
            std::swap_ranges(r+j,r+n,&z[i*n+j]);
            acc=p-acc;
        }
        u64 a=r[j]%p;
        acc=acc*a%p;
        u64 inv=inverse(a,p);
        for(int k=j+1;k<n;k++) r[k]=r[k]%p;
        for(int l=j+1;l<m;l++) {
            auto *v=&z[l*n];
            u64 f=(v[j]%p)*(p-inv)%p;
            if(!f)continue;
            for(int k=j+1;k<n;k++) v[k]+=f*r[k];
        }
    }
    for(int i=n-1;i<m;i++) det[i-n+1]=acc*(z[i*n+n-1]%p)%p;
}

static int reciproc(int x, int mod) {
    int a=mod,b=x, s=0,t=1;
    while(b){
        int q=a/b;
        int c=a-q*b;
        a=b;b=c;
        c=s-q*t;s=t;t=c;
    }
    assert(a==1);
    return s<0?s+mod:s;
}

// Independent transpose check. First n-1 columns fixed, surplus
// columns each complete the matrix. Smaller primes, normalized pivots,
// reduction every 64 steps. 64*(8190^2)+8191 < 2^32.
extern "C" void transpose_check(int n,int width,const int8_t* a,u32 p,u32* det){
    assert(p<=8191 && width>=n);
    vector<u32> data(width*n);
    vector<u32*> rows(n);
    for(int j=0;j<n;j++){
        rows[j]=&data[width*j];
        for(int i=0;i<width;i++) rows[j][i]=(p+a[i*n+j])%p;
    }
    u32 sign=1;
    for(int i=0;i<n-1;i++){
        int h=n-1;
        while(h>=i && rows[h][i]%p==0) --h;
        if(h<i) {
            std::fill(det,det+width-n+1,0);
            return;
        }
        if(h!=i) {
            std::swap(rows[i],rows[h]);
            sign=p-sign;
        }
        u32 *r=rows[i];
        u32 v=r[i]%p;
        sign=sign*v%p;
        u32 scale=reciproc(v,p);
        for(int c=i+1;c<width;c++) r[c]=r[c]%p*scale%p;
        for(int j=n-1;j>i;j--){
            u32* dst=rows[j];
            u32 multiple=p-dst[i]%p;
            if (multiple!=p) {
                for(int c=i+1;c<width;c++) dst[c]+=multiple*r[c];
            }
        }
        if(i%64==63){
            for(int j=i+1;j<n;j++)
                for(int c=i+1;c<width;c++) rows[j][c]%=p;
        }
    }
    for(int j=n-1;j<width;j++) det[j-n+1]=sign*(rows[n-1][j]%p)%p;
}
