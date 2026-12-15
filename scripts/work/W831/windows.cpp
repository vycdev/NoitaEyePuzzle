// Compute exactly which of the possible maximal even overlaps pass, for
// each legal clipped calendar. Preserve a representative in memory only.
#include "errors.cpp"
#include <unordered_map>
namespace windows {
using namespace repair;
struct Bucket {L weight=0,code=0;};
static unordered_map<unsigned,Bucket> hist;
struct Range {int p,a,q,b,n;};
static Range read(const U* x){
    return Range{x[0],x[1],x[2],x[3],x[4]};
}
template <typename Base> struct Cover final: Base {
    using Base::step;using Base::path;using Base::z;using Base::h;
    int count,nr;
    Range runs[32],full[9];
    unsigned sub[9][28][28]={};
    void setup(const U* spans,int n,const U* ranges,int m){
        count=n;nr=m;
        assert(count<=31 && nr<=9);
        for(int i=0;i<nr;i++)full[i]=read(ranges+5*i);
        for(int i=0;i<count;i++){
            int choices=0;
            auto &a=runs[i];a=read(spans+5*i);
            for(int j=0;j<nr;j++){
                auto &b=full[j];int delta=a.a-b.a;
                if(a.p!=b.p || a.q!=b.q || a.b-b.b!=delta || delta<0 || delta+a.n>b.n)continue;
                ++choices;
                for(int l=delta;l<delta+a.n;l++)for(int r=l+1;r<delta+a.n;r++)sub[j][l][r]|=1u<<i;
            }
            assert(choices==1);
        }
    }
    int get(int p,int t)const{return z[(p*h+t)*16+t-path[t]];}
    bool passes(const Range& v){
        int8_t a[83]={},b[83]={};
        for(int i=0;i<v.n;i++){
            int x=get(v.p,v.a+i),y=get(v.q,v.b+i);
            if(a[x] || b[y]){
                if(a[x]!=y+1 || b[y]!=x+1)return false;
            }else {a[x]=y+1;b[y]=x+1;}
        }
        return true;
    }
    unsigned miss(){
        unsigned bits=0;
        for(int i=0;i<nr;i++){
            auto &v=full[i];
            U a[83]={},b[83]={};
            for(int t=v.n-1;t>=0;t--){
                int x=get(v.p,v.a+t),y=get(v.q,v.b+t);
                if(a[x]!=b[y]){
                    int nearest=min(a[x]?a[x]:99,b[y]?b[y]:99)-1;
                    bits|=sub[i][t][nearest];
                }
                a[x]=b[y]=t+1;
            }
        }
        return bits;
    }
    void evaluate(L mult) override{
        unsigned good=0;
        if constexpr (is_same_v<Base,Forward>){
            for(int i=0;i<count;i++)if(passes(runs[i]))good|=1u<<i;
        }else good=((1u<<count)-1)^miss();
        auto &bucket=hist[good];
        if(!bucket.weight){
            for(int k=5;k>=0;k--)bucket.code=bucket.code*16+max(0,step[k]-1);
        }
        bucket.weight+=mult;
    }
};
}
extern "C" int enumerate_sets(int rev,int h,const uint8_t* data,const uint8_t* edges,const uint8_t* bins,int q,
                  int nr,const uint8_t* spans,int nf,const uint8_t* full,double seconds){
    using namespace windows;
    hist.clear();
    L ways=1;for(int i=0;i<q;i++)ways*=15;
    try{
        if(!rev){
            Cover<Forward> f;
            f.init(h,data,bins,0,nullptr,0,0,seconds);
            f.setup(spans,nr,full,nf);
            for(int s=0;s<h;s++)for(int k=2;k<=16;k++)
                if(edges[s*(h+1)+min(h,s+k)])f.choices[s]|=1<<k;
            f.run(0,ways);
        }else{
            Cover<Backward> b;
            b.init(h,data,bins,0,nullptr,1,0,seconds);
            b.setup(spans,nr,full,nf);
            for(int s=0;s<h;s++)for(int k=2;k<=16;k++)
                b.seam[s][k]=edges[s*(h+1)+min(h,s+k)];
            b.go(0,ways);
        }
    }catch(int){return -1;}
    return int(hist.size());
}
extern "C" void get_sets(uint64_t* out){
    for(auto &kv:windows::hist){*out++=kv.first;*out++=kv.second.weight;*out++=kv.second.code;}
}
