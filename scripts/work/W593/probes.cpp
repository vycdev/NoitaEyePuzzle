#include "columns.cpp"
// Expose both necessary filters separately from the downstream solver.
extern "C" int both(const unsigned char* input,const int* lengths){
    col::Record r[9];
    for(int i=0;i<9;i++){
        r[i].n=lengths[i]; r[i].sum=0;
        for(int j=0;j<lengths[i];j++)r[i].sum+=(r[i].a[j]=*input++);
    }
    int flags=col::filter(r,true)?2:0;
    for(auto& t:r)reverse(t.a,t.a+t.n);
    return flags+col::filter(r,false);
}
