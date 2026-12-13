#include <algorithm>
#include <vector>
#include <cassert>
using namespace std;

static vector<int> prevpos(const int *x,int n){
    vector<int> p(n),t(4096,-1000000);
    for(int i=0;i<n;++i){
        assert(0<=x[i] && x[i]<4096);
        p[i]=t[x[i]];
        t[x[i]]=i;
    }
    return p;
}

// d = source offset minus wire offset. Latest disagreeing consecutive copies
// of one symbol give the earliest admissible start of a suffix ending here.
extern "C" void trim(int n,const int *x,int m,const int *y,int *out){
    auto a=prevpos(x,n),b=prevpos(y,m);
    for(int d=1-m;d<n;d++){
        int lo=max(0,-d),hi=min(n-d,m);
        int u=lo,v=lo;
        for(int j=lo;j<hi;++j){
            int p=a[j+d]-d,q=b[j];
            if(p>=u && y[p]!=y[j])u=p+1;
            if(q>=v && x[q+d]!=x[j+d])v=q+1;
            int left[]={u,v,max(u,v)};
            for(int t=0;t<3;t++){
                int len=j+1-left[t];
                int *row=out+4*t;
                if(len>row[0]){
                    row[0]=len;row[1]=left[t]+d;row[2]=left[t];
                }
                row[3]+=len==m;
            }
        }
    }
}

// Independently disprove a longer interval. Test fresh tables, skip all starts
// containing the first witnessed disagreement, retaining neither table.
extern "C" int check(int n,const int *x,int m,const int *y,int t,int width){
    int seenX[4096]={},seenY[83]={},ix[4096],iy[83],id=0;
    for(int d=width-m;d<=n-width;++d){
        int i=max(0,-d),end=min(n-d,m);
        while(i+width<=end){
            ++id;
            int old=i;
            for(int j=i;j<old+width;j++){
                int a=x[j+d],b=y[j];
                if(t!=1 && seenX[a]==id && y[ix[a]]!=b){i=ix[a]+1;break;}
                if(t!=0 && seenY[b]==id && x[iy[b]+d]!=a){i=iy[b]+1;break;}
                seenX[a]=seenY[b]=id;
                ix[a]=iy[b]=j;
            }
            if(i==old)return 0;
        }
    }
    return 1;
}
