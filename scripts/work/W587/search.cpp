#include <algorithm>
#include <vector>
#include <cassert>
using Byte = unsigned char;

// Bucket starts by length of initial all-new run (capped at pattern width).
// Every start outside the target bucket has LCP exactly min(two run lengths).
extern "C" void indexed(const Byte *x,int n,const Byte *y,int m,Byte *out){
    assert(m>0 && m<256 && n>=m);
    int last[256],prev[256];
    std::fill_n(last,256,-n);
    std::vector<int> d(n);
    for(int i=0;i<n;++i){ d[i]=i-last[x[i]]; last[x[i]]=i; }
    std::fill_n(last,256,-m);
    int first=m;
    for(int j=0;j<m;++j){
        prev[j]=last[y[j]]<0?0:j-last[y[j]];
        if(prev[j])first=std::min(first,j);
        last[y[j]]=j;
    }
    int distinct=0;
    for(int i=0;i<n;++i){
        distinct=std::min(distinct+1,d[i]);
        int s=i+1-first;
        if(s<0 || s>n-m)continue;
        if(distinct<first){
            int k=1;
            while(k<first && d[s+k]>k)++k;
            out[s]=k;
        }else{
            int k=first;
            while(k<m && (d[s+k]>k?0:d[s+k])==prev[k])++k;
            out[s]=k;
        }
    }
}

// Independently bind symbols in both directions. Each start gets a new epoch.
extern "C" void direct(const Byte *x,int n,const Byte *y,int m,Byte *out){
    int seenX[256]={},seenY[256]={};
    Byte toY[256]={},toX[256]={};
    for(int i=0;i<=n-m;++i){
        int j=0;
        for(;j<m;++j){
            Byte a=x[i+j],b=y[j];
            if((seenX[a]==i+1 && toY[a]!=b) || (seenY[b]==i+1 && toX[b]!=a))break;
            seenX[a]=seenY[b]=i+1;
            toY[a]=b;toX[b]=a;
        }
        out[i]=j;
    }
}
