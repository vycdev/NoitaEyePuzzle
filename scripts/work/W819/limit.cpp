#include "extra.cpp"
// Capping the distance at two is sufficient. No complete card assignments
// are fitted. Each run supplies part of a relative relabelling.
namespace {
int forbidden(const Mapping &a,const Mapping &b,int x,int y,int n){
    if(a.f[x]==y) return n+1;
    int d=distance(a,b,n);
    if(a.f[x]!=-1 || a.g[y]!=-1) return d;
    // At least two isolated vertices on each side are assumed. In an
    // optimal completion the only forced new edge joins the two ends of
    // an odd path. Trace one such path from the forbidden source.
    int u=x;
    while(b.f[u]>=0) {
        if(b.f[u]==y) return d+1;
        u=a.g[b.f[u]];
        if(u<0)break;
    }
    return d;
}
bool fit(const Byte*x,const Byte*y,int n,int j){
    Mapping a,b;
    a.add(x,y,j);
    b.add(x+j+1,y+j+1,n-j-1);
    return forbidden(a,b,x[j],y[j],83)<=2;
}
// First route: W805 predecessor constraints and exchange search.
bool ranges(const Byte*x,const Byte*y,int n,int m,int lo,int w,int pad,int *record) {
    for(int d=w+lo-n;d<=m-w-lo;d++) if(d) {
        int base=lo+std::max(-d,0),len=std::min(n,m-d)-base;
        Ranges k(x+base,y+base+d,len);
        for(int i=0;i+w<=len;i++) {
            int t=i+w-1;
            int a=base+i,b=a+d;
            if(k.earliest[t]<=i){
                record[0]=a+1; record[1]=b+1; record[2]=-1;
                return true;
            }
            int u=std::max(i+pad,k.earliest[t]-1);
            int v=std::min(t-pad,k.latest[i]+1);
            for(int j=u;j<=v;j++) if(k.previous[j]<i && Bridge().possible(x+a,y+b,w,j-i)){
                record[0]=a+1;record[1]=b+1;record[2]=j-i;
                return true;
            }
        }
    }
    return false;
}
// Second route: grow dictionaries directly and compute graph distance.
bool dictionary(const Byte*x,const Byte*y,int n,int m,int lo,int w,int pad,int *record) {
    for(int b=m-w;b>=lo;b--) for(int a=n-w;a>=lo;a--) if(a!=b){
        int l=prefix(x+a,y+b,w,1);
        if(l==w){
            record[0]=a+1;record[1]=b+1;record[2]=-1;
            return true;
        }
        if(l<pad)continue;
        int r=prefix(x+a+w-1,y+b+w-1,w,-1);
        if(l+r<w-1) continue;
        for(int j=std::min(w-pad-1,l);j>=std::max(pad,w-r-1);j--) if(fit(x+a,y+b,w,j)){
            record[0]=a+1;record[1]=b+1;record[2]=j;
            return true;
        }
    }
    return false;
}
}
extern "C" int with_hole(const Byte*f,const Byte*g,int x,int y,int n) {
    Mapping a,b;
    for(int i=0;i<n;i++) {
        if(f[i]<n) assert(a.put(i,f[i]));
        if(g[i]<n) assert(b.put(i,g[i]));
    }
    return forbidden(a,b,x,y,n);
}
extern "C" uint64_t feasible(const Byte* flat,const Byte*lens,int first,int w,int pad,
                             int method,int *examples) {
    uint64_t mask=0;
    int index=0;
    const Byte *row[9];
    for(int p=0;p<9;p++) {row[p]=flat;flat+=lens[p];}
    for(int p=0;p<9;p++) for(int q=p+1;q<9;q++,index++){
        if((method?dictionary:ranges)(row[p],row[q],lens[p],lens[q],first-1,w,pad,examples+3*index))
            mask|=1ULL<<index;
    }
    return mask;
}
