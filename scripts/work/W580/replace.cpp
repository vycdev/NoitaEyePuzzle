#include "scan.cpp"
// Replace an existing byte, keeping the length n.
extern "C" int replace_cell(const B* x,int n,B marker,B* hits){
    int count=0;
    assert(n>0 && n<M);
    for(int g=0;g<n;g++){
        B y[M];
        int offset[M+1]={},lf[M];
        memcpy(y,x,n);
        y[g]=marker;
        for(int i=0;i<n;i++) ++offset[y[i]+1];
        for(int v=1;v<=167;v++) offset[v]+=offset[v-1];
        for(int i=0;i<n;i++) lf[i]=offset[y[i]]++;
        int len=1;
        for(int j=lf[g];j!=g;j=lf[j]) {len++; assert(len<=n);}
        if(len==n){
            memmove(y+g,y+g+1,n-1-g);
            rebuild(y,n-1,g,marker,nullptr);
            hits[count++]=g;
        }
    }
    return count;
}
