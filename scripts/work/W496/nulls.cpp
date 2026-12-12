// Index the designs containing each pair, then eliminate by all conflicts.
#include <bitset>
#include <cstdio>
#include <cassert>
#include <cstdint>
using Mask=std::bitset<1000>;
Mask both[225][225];
int main(){
    for(int design=0;design<1000;++design){
        int n=getchar();
        assert(n>0 && n<=225);
        int a[225];
        for(int i=0;i<n;++i){
            a[i]=getchar();
            for(int j=0;j<i;++j){
                assert(a[j]<a[i]);
                both[a[j]][a[i]].set(design);
            }
        }
    }
    unsigned char src[225],row[225];
    int32_t counts[1000]={};
    assert(fread(src,1,225,stdin)==225);
    while(fread(row,1,225,stdin)==225){
        Mask hits;
        for(int i=0;i<225 && !hits.all();++i)
            for(int j=0;j<i;++j)
                if((src[i]==src[j])!=(row[i]==row[j]))hits|=both[j][i];
        for(int k=0;k<1000;++k)counts[k]+=hits[k];
    }
    fwrite(counts,sizeof(int32_t),1000,stdout);
}
