#include "scan.cpp"

// Symbols encoded as 2,4,...,166. Cut k has value 2k+1.
extern "C" int cuts(const B* x,int n,int k,B* gaps){
    B marker=2*k+1;
    int order[M],lf[M],m=0,hits=0;
    assert(n<M);
    iota(order,order+n,0);
    sort(order,order+n,[&](int a,int b){
        return x[a]==x[b]?a<b:x[a]<x[b];
    });
    for(int j=0;j<n;j++){
        m+=x[j]<marker;
        lf[order[j]]=j+(x[order[j]]>marker);
    }
    for(int g=0;g<=n;g++){
        int r=m,len=1;
        while(r!=g){
            r=lf[r-(r>g)];
            len++;
        }
        if(len==n+1){
            rebuild(x,n,g,marker,nullptr);
            gaps[hits++]=g;
        }
    }
    return hits;
}
