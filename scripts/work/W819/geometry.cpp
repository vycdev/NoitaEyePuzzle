// Emit every locally possible shift, including ones without a long hit.
#include "../W805/nc.cpp"
#include <cstdint>
#include <vector>
namespace {
struct Option {
    Byte p,a,q,b,gap,nc; // c1 coordinates. gap=0 intact, else 1+index
};
static_assert(sizeof(Option)==6);
struct Store {
    std::vector<Option> v;
    int p,q;
    void put(int a,int b,int j,bool ok){
        v.push_back({Byte(p),Byte(a+1),Byte(q),Byte(b+1),Byte(j+1),Byte(ok)});
    }
};
static int prefix(const Byte *x,const Byte *y,int width,int stride){
    Byte f[83]={},g[83]={};
    for(int i=0;i<width;i++){
        int a=x[i*stride],b=y[i*stride];
        if((f[a]&&f[a]!=b+1)||(g[b]&&g[b]!=a+1)) return i;
        f[a]=b+1; g[b]=a+1;
    }
    return width;
}
void direct(Store& s,const Byte*x,const Byte*y,int n,int m,int width,int pad,int lo){
    for(int a=lo;a+width<=n;a++) for(int b=lo;b+width<=m;b++) if(a!=b){
        int l=prefix(x+a,y+b,width,1);
        if(l==width) s.put(a,b,-1,true);
        if(l<pad) continue;
        int r=prefix(x+a+width-1,y+b+width-1,width,-1);
        for(int j=std::max(pad,width-1-r);j<=std::min(l,width-pad-1);j++){
            bool old=false;
            for(int k=0;k<j;k++) old|=x[a+k]==x[a+j] && y[b+k]==y[b+j];
            if(!old) s.put(a,b,j,Bridge().possible(x+a,y+b,width,j));
        }
    }
}
void diagonal(Store& s,const Byte*x,const Byte*y,int n,int m,int width,int pad,int lo){
    for(int d=width+lo-n;d<=m-width-lo;d++) if(d){
        int a=lo+std::max(0,-d),len=std::min(n,m-d)-a;
        Ranges k(x+a,y+a+d,len);
        for(int i=0;i+width<=len;i++){
            int t=i+width-1;
            if(k.earliest[t]<=i) s.put(a+i,a+d+i,-1,true);
            for(int j=std::max(i+pad,k.earliest[t]-1);j<=std::min(t-pad,k.latest[i]+1);j++){
                if(k.previous[j]<i)
                    s.put(a+i,a+d+i,j-i,Bridge().possible(x+a+i,y+a+d+i,width,j-i));
            }
        }
    }
}
}
extern "C" int enumerate_options(const Byte* flat,const Byte*lens,int width,int pad,int lo,
                                  int method,Byte* out,int cap){
    Store s;
    const Byte *row[9];
    for(int i=0;i<9;i++){
        row[i]=flat;
        flat+=lens[i];
    }
    for(int p=0;p<9;p++) for(int q=p+1;q<9;q++){
        s.p=p;s.q=q;
        (method?direct:diagonal)(s,row[p],row[q],lens[p],lens[q],width,pad,lo-1);
    }
    assert(s.v.size()<=size_t(cap));
    if(!s.v.empty()) std::memcpy(out,s.v.data(),6*s.v.size());
    return s.v.size();
}
