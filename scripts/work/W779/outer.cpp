// External separator. Translation applies to ordinary events only.
#include <cstdint>
#include <algorithm>
#include <cassert>
using namespace std;
using Z=unsigned __int128;
using u8=uint8_t;
constexpr int H=136,N=82;
static Z bit(int v){return Z(1)<<v;}

struct External{
    int n,m,h,budget,nodes;
    const u8 *length,*y,*maps;
    Z cover[N],domain[H],letters[H];
    int marker[H],start[9];
    int walk(int t,int p){
        while(p==n || length[p]<=t){
            if(p==n){
                if(++t==h) return 1;
                p=0;
            }else ++p;
        }
        if(nodes==budget) return -1;
        nodes++;
        int b=start[p],j=t-b,z=maps[b*m+y[p*h+t]];
        int ans=0;
        if(z==marker[j]){
            start[p]=t+1;
            ans=walk(t,p+1);
            start[p]=b;
            return ans;
        }
        Z saved=domain[j],old=letters[j];
        if(saved&cover[z]){
            letters[j]|=bit(z);
            domain[j]&=cover[z];
            ans=walk(t,p+1);
            domain[j]=saved;
            letters[j]=old;
        }
        if(!ans && marker[j]<0 && !(old&bit(z))){
            marker[j]=z;
            start[p]=t+1;
            ans=walk(t,p+1);
            start[p]=b;
            marker[j]=-1;
        }
        return ans;
    }

    // For a group use a different ordering and compute the translation
    // intersection for every possible hit by prefix/suffix products.
    int group(int t,int active){
        while(!active){
            if(++t>=h) return 1;
            for(int i=0;i<n;++i) if(length[i]>t) active|=1<<i;
        }
        if(nodes==budget) return -1;
        nodes++;
        int b=start[31-__builtin_clz(active)],j=t-b;
        int here=0,x[9]={},list[9],k=0;
        Z incoming=0,live=domain[j],prior=letters[j];
        Z left[10],right[10];
        left[0]=live;
        for(int p=n-1;p>=0;p--){
            if((active>>p&1) && start[p]==b){
                here|=1<<p;
                auto row=maps+b*m;
                int v=int(find(row,row+m,y[p*h+t])-row);
                x[p]=v;
                if(!(incoming&bit(v))){
                    incoming|=bit(v);
                    list[k]=v;
                    left[k+1]=left[k]&cover[v];
                    k++;
                }
            }
        }
        right[k]=live;
        for(int i=k-1;i>=0;i--) right[i]=right[i+1]&cover[list[i]];
        int fixed=marker[j],ans=0;
        for(int i=0;i<k && !ans;i++){
            int z=list[i];
            if((fixed>=0 && fixed!=z) || (prior&bit(z))) continue;
            domain[j]=left[i]&right[i+1];
            if(!domain[j]) continue;
            letters[j]=prior|(incoming^bit(z));
            marker[j]=z;
            for(int p=0;p<n;p++) if((here>>p&1) && x[p]==z) start[p]=t+1;
            ans=group(t,active^here);
            for(int p=0;p<n;p++) if(here>>p&1) start[p]=b;
        }
        marker[j]=fixed;
        if(!ans && left[k] && (fixed<0 || !(incoming&bit(fixed)))){
            domain[j]=left[k];
            letters[j]=prior|incoming;
            ans=group(t,active^here);
        }
        letters[j]=prior;
        domain[j]=live;
        return ans;
    }
};

extern "C" void outer(int method,int m,int h,int n,const u8* length,const u8* y,
                      const u8* maps,int width,const u8* shape,int budget,int* out){
    External w{};
    assert(m<=N && h<=H && n<=9 && width<m);
    w.n=n;w.m=m;w.h=h;w.budget=budget;
    w.length=length;w.y=y;w.maps=maps;
    if(!method){
        for(int z=0;z<m;z++) for(int a=0;a<width;a++) w.cover[z]|=bit((m+z-shape[a])%m);
    }else{
        for(int shift=0;shift<m;shift++) for(int a=0;a<width;a++)
            w.cover[(shift+shape[a])%m]|=bit(shift);
    }
    for(int j=0;j<h;j++){w.domain[j]=bit(m)-1;w.marker[j]=-1;}
    out[0]=method?w.group(-1,0):w.walk(0,0);
    out[1]=w.nodes;
}
