// Inputs are bytes 1..83. Sentinels are 0 or 84.
#include <algorithm>
#include <cassert>
#include <cstring>
#include <numeric>
using namespace std;
using B=unsigned char;
constexpr int M=256;

// No LF walk here. Stable sort the actual marked L positions to
// get the row of the next rotation. Read F forward from primary row.
static void rebuild(const B* x,int n,int g,B marker,B* source){
    B last[M], doubled[2*M];
    int row[M],m=n+1;
    memcpy(last,x,g);
    last[g]=marker;
    memcpy(last+g+1,x+g,n-g);
    iota(row,row+m,0);
    sort(row,row+m,[&](int a,int b){
        return last[a]==last[b]?a<b:last[a]<last[b];
    });
    int p=g;
    for(int k=0;k<m;k++){
        p=row[p];
        doubled[k]=last[p];
        assert((k==n)==(last[p]==marker));
    }
    assert(p==g);
    if(source) memcpy(source,doubled,n);
    memcpy(doubled+m,doubled,m);
    sort(row,row+m,[&](int a,int b){
        return memcmp(doubled+a,doubled+b,m)<0;
    });
    assert(row[g]==0);
    for(int k=0;k<m;k++) assert(doubled[row[k]+n]==last[k]);
}

extern "C" int scan(const B* x,int n,int high,B* gaps,B* sources){
    assert(n>=0 && n<M);
    int base[M]={},lf[M],hits=0;
    for(int i=0;i<n;i++) ++base[x[i]+1];
    base[0]=!high;
    for(int k=1;k<=83;k++) base[k]+=base[k-1];
    for(int i=0;i<n;i++) lf[i]=base[x[i]]++;
    for(int g=0;g<=n;g++){
        int r=high?n:0,length=1;
        while(r!=g){
            r=lf[r-(r>g)];
            length++;
        }
        if(length==n+1){
            rebuild(x,n,g,high?84:0,sources?sources+n*hits:nullptr);
            gaps[hits++]=g;
        }
    }
    return hits;
}
