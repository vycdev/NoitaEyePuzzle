// Rank of T by elimination of its columns on bit planes (A) or of its
// transposed coordinates in byte arrays (B). Inclusion checked separately.
#include <cstdint>
#include <algorithm>
using namespace std;
struct Vec {
    unsigned one,two;
    unsigned nz() const { return one|two; }
    Vec operator+(Vec u) const {
        unsigned z=~nz(),w=~u.nz();
        return {(one&w)|(z&u.one)|(two&u.two),(two&w)|(z&u.two)|(one&u.one)};
    }
    Vec neg() const { return {two,one}; }
};
static int by_col(const uint8_t* a,const uint8_t* b,int n){
    Vec base[12]={};
    int rank=0;
    for(int j=0;j<n && rank<12;j++){
        Vec x{0,0};
        for(int i=0;i<12;i++){
            int v=3+int(a[12*j+i])-int(b[12*j+i]);
            x.one|=unsigned(v==1||v==4)<<i;
            x.two|=unsigned(v==2||v==5)<<i;
        }
        while(x.nz()){
            int k=__builtin_ctz(x.nz());
            if(!base[k].nz()){
                base[k]=(x.one>>k)&1 ? x : x.neg();
                rank++;
                break;
            }
            x=x+(((x.one>>k)&1)?base[k].neg():base[k]);
        }
    }
    return rank;
}
static int by_row(const uint8_t* a,const uint8_t* b,int n){
    uint8_t r[12][20];
    for(int i=0;i<12;i++) for(int j=0;j<n;j++)
        r[i][j]=(b[12*j+i]+3-a[12*j+i])%3;
    int k=0;
    for(int j=n-1;j>=0&&k<12;j--){
        int p=k;
        while(p<12 && !r[p][j]) p++;
        if(p==12) continue;
        if(p!=k) swap(r[k],r[p]);
        for(int i=k+1;i<12;i++){
            if(!r[i][j]) continue;
            unsigned u=(r[i][j]==r[k][j]?2:1);
            for(int t=0;t<j;t++)
                r[i][t]=(r[i][t]+u*r[k][t])%3;
        }
        k++;
    }
    return k;
}
extern "C" int ranks(int route,const uint8_t* t,int size,int n,const int* pairs,int count,uint8_t* ans){
    if(n<1||n>20) return -1;
    for(int i=0;i<count;i++){
        int u=pairs[2*i],v=pairs[2*i+1];
        if(min(u,v)<0 || max(u,v)+4*n>size) return -1;
        ans[i]=route?by_row(t+3*u,t+3*v,n):by_col(t+3*u,t+3*v,n);
    }
    return 0;
}
