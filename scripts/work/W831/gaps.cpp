// For each conflict the missing column must lie within its endpoints.
// Distinct runs have disjoint direct links. Their overlap (if any) uses a
// common track, so the implied comparison follows from those two maps.
#include "errors.cpp"
namespace gaps {
using namespace repair;
struct Missing final:Forward {
    L pass[61]={};
    const U *spans;
    int get(int p,int t)const{return z[(p*h+t)*16+t-path[t]];}
    void evaluate(L mult) override{
        int lo=0,hi=59;
        const U* v=spans;
        for(int k=0,shift=0;k<3;k++,v+=5){
            U a[83]={},b[83]={};
            for(int j=0;j<v[4];j++){
                int x=get(v[0],v[1]+j),y=get(v[2],v[3]+j);
                if(a[x]!=b[y]){
                    lo=max(lo,shift+max(a[x],b[y])-1);
                    hi=min(hi,shift+j);
                    if(lo>hi)return;
                }
                a[x]=b[y]=j+1;
            }
            shift+=v[4];
        }
        for(int i=lo;i<=hi;i++)pass[i]+=mult;
        if(!lo && hi==59)pass[60]+=mult;
    }
};
}
extern "C" int losses(int h,const uint8_t* data,const uint8_t* edges,const uint8_t* bins,int q,
                  const uint8_t* spans,double seconds,uint64_t* out){
    using namespace gaps;
    Missing f;
    f.init(h,data,bins,0,nullptr,0,0,seconds);
    f.spans=spans;
    for(int s=0;s<h;s++)for(int k=2;k<=16;k++)
        if(edges[s*(h+1)+min(h,s+k)])f.choices[s]|=1<<k;
    L ways=1;for(int i=0;i<q;i++)ways*=15;
    try{f.run(0,ways);}catch(int){return -1;}
    copy_n(f.pass,61,out);
    return 0;
}
