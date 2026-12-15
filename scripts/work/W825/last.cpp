// At most six matched positions. Readings are encoded as an observed
// chart entry (nonnegative) or the complement of an outside card.
#include <cstdint>
#include <cassert>
#include <algorithm>

namespace {
// Break the overlay into components on the short matching's edges.
// Each path with p short edges has p-1 internal long edges. Each end
// incident to another long edge adds one edge. A cycle costs p-1.
int cost(const int *x, const int *y, int a, int b) {
    int u[6],v[6],f[6],deg[6]={},n=0;
    for(int k=a;k<b;++k) {
        if(std::find(u,u+n,x[k])!=u+n) continue;
        u[n]=x[k];v[n]=y[k];++n;
    }
    for(int i=0;i<n;++i) {
        f[i]=n;
        if(u[i]<0) continue;
        int j=std::find(v,v+n,u[i])-v;
        if(j<n) {f[i]=j;++deg[j];}
    }
    int out=n;
    bool seen[6]={};
    for(int i=0;i<n;++i) if(!deg[i]){
        int j=i;
        for(;;) {
            seen[j]=true;
            if(f[j]==n) break;
            j=f[j];
        }
        if(v[i]<0 && u[j]<0) --out;
    }
    for(int i=0;i<n;++i) if(!seen[i]){
        --out;
        int j=i;
        do {seen[j]=true;j=f[j];} while(j!=i);
    }
    return out;
}

// Alternative count via explicit undirected edges. Give distinct names
// to the left and right copies of each card, with one common name per
// observed chart entry for the long matching.
int walk(const int *x,const int *y,int a,int b) {
    int edges[18][2],m=0;
    auto edge=[&](int p,int q){
        for(int i=0;i<m;i++) if(edges[i][0]==p && edges[i][1]==q) return;
        edges[m][0]=p;edges[m++][1]=q;
    };
    for(int k=a;k<b;k++){
        edge(x[k],y[k]);
        if(x[k]>=0) edge(x[k],x[k]);
        if(y[k]>=0) edge(y[k],y[k]);
    }
    // Preserve parallel edges shared between both colors.
    for(int k=a;k<b;k++) if(x[k]==y[k] && x[k]>=0 &&
       std::find(x+a,x+k,x[k])==x+k){
        edges[m][0]=x[k];edges[m++][1]=y[k];
    }
    int out=0;
    unsigned seen=0;
    for(int i=0;i<m;i++) if(!(seen>>i&1)){
        unsigned todo=1u<<i;
        int count=0;
        bool open=false;
        while(todo) {
            int j=__builtin_ctz(todo);
            todo &= todo-1;
            seen |= 1u<<j;
            count++;
            for(int d=0;d<2;d++){
                int degree=0;
                for(int l=0;l<m;l++) if(edges[j][d]==edges[l][d]){
                    degree++;
                    if(!(seen>>l&1)) todo|=1u<<l;
                }
                assert(degree==1||degree==2);
                open|=degree==1;
            }
        }
        out+=count/2-!open;
    }
    return out;
}
}

extern "C" void compatibility(const int *A,int n,const int *B,int m,
                               uint32_t allowed,uint32_t *dest,int audit) {
    for(int i=0;i<n;i++) for(int j=0;j<m;j++) {
        const int *a=A+7*i,*b=B+7*j;
        int d[6][7];
        for(auto& row:d) std::fill(row,row+7,-1);
        uint32_t out=0;
        for(auto remaining=allowed;remaining;remaining&=remaining-1){
            int mask=__builtin_ctz(remaining);
            bool diff=mask&16;
            if(diff ? (a[5]>=0 && a[5]==b[5]) : a[6]!=b[6]) continue;
            bool ok=true;
            int end=diff?5:6,changes=0;
            for(int pos=4;pos>=-1;pos--) if(pos<0 || (pos && (mask>>(pos-1)&1))){
                int start=pos+1;
                if(start<end && end-start>2*changes) {
                    int &c=d[start][end];
                    if(c<0){
                        c=cost(a,b,start,end);
                        if(audit) assert(c==walk(a,b,start,end));
                    }
                    if(c>2*changes){ok=false;break;}
                }
                changes++;
                end=pos;
            }
            if(ok) out |= 1u<<mask;
        }
        dest[i*m+j]=out;
    }
}
