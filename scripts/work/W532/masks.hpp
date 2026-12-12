#pragma once
using Mask=__uint128_t;
const Mask ALL=(Mask(1)<<126)-1;
Mask forbidden[136];
#include "spots.hpp"
// Incremental conflict union. Count differences refer to positions BEFORE emission.
Mask allowed(const B* x,const B* y,const int* p,int n){
    int l[40]={},g[83]={},a[136],b[136];
    Mask bad=0;
    for(int j=0;j<n;++j){
        for(int u=l[x[j]];u;u=a[u-1])if(y[u-1]!=y[j])
            bad|=forbidden[p[j]-p[u-1]];
        for(int u=g[y[j]];u;u=b[u-1])if(x[u-1]!=x[j])
            bad|=forbidden[p[j]-p[u-1]];
        if(bad==ALL)return 0;
        a[j]=l[x[j]]; l[x[j]]=j+1;
        b[j]=g[y[j]]; g[y[j]]=j+1;
    }
    return ALL^bad;
}
