// W779. Unknown digit and marker at each position within a word.
#include <cstdint>
#include <algorithm>
#include <cassert>
using namespace std;
using Z=unsigned __int128;
using u8=uint8_t;
constexpr int H=136,N=82;
static Z bit(int v){return Z(1)<<v;}
static int size_of(Z x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
static int low(Z x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}

struct Test{
    int n,m,h,width,marker,budget,nodes;
    const u8 *length,*y,*maps;
    Z cover[N],domain[H],seen[H];
    int bound[H],start[9];
    // A: handle one event at a time. domain stores feasible translations.
    int event(int t,int p){
        while(p==n || length[p]<=t){
            if(p==n){
                if(++t==h) return 1;
                p=0;
            }else ++p;
        }
        if(nodes==budget) return -1;
        nodes++;
        int b=start[p],j=t-b,z=maps[b*m+y[p*h+t]];
        Z saved=domain[j],old=seen[j],valid=saved&cover[z];
        if(!valid) return 0;
        int ans=0;
        if(bound[j]>=0){
            domain[j]=valid;
            if(bound[j]==z) start[p]=t+1;
            ans=event(t,p+1);
            start[p]=b;
        }else{
            Z hits=marker<0?valid:valid&bit((z+m-marker)%m);
            Z letters=marker<0?valid:valid&~hits;
            seen[j]|=bit(z);
            if(letters && size_of(seen[j])<width){
                domain[j]=letters;
                ans=event(t,p+1);
            }
            if(!ans && hits && !(old&bit(z))){
                bound[j]=z;
                start[p]=t+1;
                domain[j]=hits;
                ans=event(t,p+1);
                start[p]=b;
                bound[j]=-1;
            }
            seen[j]=old;
        }
        domain[j]=saved;
        return ans;
    }
    // B: process one entire group with equal word age at the same clock.
    // Domain stores possible origins (or marker codes for fixed marker).
    int group(int t,int active){
        while(!active){
            if(++t>=h) return 1;
            for(int i=0;i<n;++i) if(length[i]>t) active|=1<<i;
        }
        if(nodes==budget) return -1;
        nodes++;
        int b=start[31-__builtin_clz(active)],j=t-b;
        int here=0,x[9]={};
        Z incoming=0,live=domain[j],prior=seen[j];
        for(int p=n-1;p>=0;p--){
            if((active>>p&1) && start[p]==b){
                here|=1<<p;
                auto row=maps+b*m;
                int v=int(find(row,row+m,y[p*h+t])-row);
                x[p]=v;
                incoming|=bit(v);
                live&=cover[v];
            }
        }
        if(!live) return 0;
        int fixed=bound[j];
        Z restore=domain[j];
        seen[j]|=incoming;
        Z can=fixed>=0?(incoming&bit(fixed)):(incoming&~prior);
        if(marker>=0) can&=live;
        int ans=0;
        while(can && !ans){
            int z=low(can);
            can^=bit(z);
            bound[j]=z;
            domain[j]=marker<0?live:bit(z);
            for(int p=0;p<n;p++) if((here>>p&1) && x[p]==z) start[p]=t+1;
            ans=group(t,active^here);
            for(int p=0;p<n;p++) if(here>>p&1) start[p]=b;
        }
        bound[j]=fixed;
        if(!ans && (fixed<0 || !(incoming&bit(fixed)))){
            domain[j]=marker<0?live:live&~incoming;
            if(domain[j] && (fixed>=0 || size_of(seen[j])<width))
                ans=group(t,active^here);
        }
        seen[j]=prior;
        domain[j]=restore;
        return ans;
    }
};

extern "C" void free_keys(int method,int m,int h,int n,const u8* length,const u8* y,
                          const u8* maps,int width,const u8* shape,int marker,int budget,int* out){
    Test w{};
    assert(m<=N && h<=H && n<=9 && width<=m);
    w.n=n;w.m=m;w.h=h;w.width=width;w.marker=marker;w.budget=budget;
    w.length=length;w.y=y;w.maps=maps;
    if(!method){
        for(int z=0;z<m;z++) for(int a=0;a<width;a++) w.cover[z]|=bit((m+z-shape[a])%m);
    }else{
        for(int shift=0;shift<m;shift++) for(int a=0;a<width;a++)
            w.cover[(shift+shape[a])%m]|=bit(marker<0?shift:(shift+marker)%m);
    }
    for(int j=0;j<h;j++){w.domain[j]=bit(m)-1;w.bound[j]=-1;}
    out[0]=method?w.group(-1,0):w.event(0,0);
    out[1]=w.nodes;
}
