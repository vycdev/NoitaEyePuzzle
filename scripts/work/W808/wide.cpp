#include "practice.h"
// Keep both H,G,J triples in each of twelve rows. Left endpoints at c25..50
// have 234 opportunities per lag, separately from c51 through the last start.
using Vals=array<uint16_t,6>;
using Grid=array<array<Vals,12>,4>;
void windows(const Nine& rows,const Bases& B){
    emit_counts(rows,B);
    auto step=signs(B);
    Grid v{},test{};
    for(int k=0;k<4;k++){
        for(auto& row:rows){
            int h[137]{},n=int(row.size());
            for(int t=1;t+1<n;t++)h[t+1]=h[t]+step[k][row[t]];
            for(int i=25;i<n;i++){
                for(int d=2;d<=24 && i+d<n;d+=2){
                    auto &r=v[k][d/2-1];
                    int p=i<51?0:3;
                    bool b=h[i]==h[i+d],same=row[i]==row[i+d];
                    r[p]+=b;r[p+1]+=same;r[p+2]+=same&&b;
                }
            }
        }
        // Independent sliding count of the minority direction.
        auto pos=inverse(B[k/2]);
        for(auto& row:rows){
            int bits[137];
            for(int i=25;i<int(row.size());i++)
                bits[i]=(k%2?pos[row[i]]>=41:pos[row[i]]%2);
            for(int d=2;d<=24;d+=2){
                int up=accumulate(bits+25,bits+25+d,0);
                auto& r=test[k][d/2-1];
                for(int j=25+d;j<int(row.size());j++){
                    bool bal=up*2==d;
                    int p=j<d+51?0:3;
                    if(bal)r[p]++;
                    if(row[j-d]==row[j]){r[p+1]++;r[p+2]+=bal;}
                    up+=bits[j]-bits[j-d];
                }
            }
        }
    }
    assert(v==test && sizeof(v)==576);
    assert(fwrite(&v,sizeof(v),1,stdout)==1);
}

#define emit_counts windows
#define main wide_practice
#include "extended.cpp"
#undef main
#define main randomizations
#include "nulls.cpp"
#undef main
#undef emit_counts

#ifndef W808_EMBED
int main(int argc,char** argv){
    if(argc==6)return wide_practice(argc,argv);
    return randomizations(argc,argv);
}
#endif
