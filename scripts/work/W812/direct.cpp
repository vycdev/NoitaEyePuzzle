// Deliberately separate direct product, without an inverted index.
#include <cstdint>
#include <vector>
#include <array>
#include <cassert>
#include <algorithm>
#include <cstring>
using Byte=uint8_t;
using Supports=std::array<uint32_t,30>;

extern "C" int cross(int n,int m,const Byte *u,const Byte *v,
                     const Byte *left,int L,const Byte *right,int R,
                     const Byte *Q,const Byte *C,int *found,int cap){
    auto support=[&](const Byte *y,int size,const Byte *text,int count){
        std::vector<Supports> pool(count);
        uint32_t choices[64]={};
        for(int t=0;t<size;t++)
            for(int j=0;j<30;j++)
                for(int r=0;r<30+(!t);r++)
                    if(Q[82*r+C[j]]==y[t])choices[t]|=1u<<j;
        for(int i=0;i<count;i++){
            pool[i].fill((1u<<30)-1);
            for(int t=0;t<size;t++)pool[i][text[size*i+t]]&=choices[t];
        }
        return pool;
    };
    auto a=support(u,n,left,L),b=support(v,m,right,R);
    int h=0;
    while(h<std::min(n,m)&&u[h]==v[h])h++;
    int k=0;
    for(int i=0;i<L;i++){
        int order[30];
        for(int t=0;t<30;t++)order[t]=t;
        std::sort(order,order+30,[&](int p,int q){
            return __builtin_popcount(a[i][p])<__builtin_popcount(a[i][q]);});
        for(int j=0;j<R;j++){
            if(h && memcmp(left+i*n,right+j*m,h))continue;
            if(h<std::min(n,m) && left[i*n+h]==right[j*m+h])continue;
            bool good=true;
            for(int z:order){
                if(!(a[i][z]&b[j][z])){good=false;break;}
            }
            if(good){
                if(k==cap)return -1;
                found[k*2]=i;
                found[k*2+1]=j;
                k++;
            }
        }
    }
    return k;
}
