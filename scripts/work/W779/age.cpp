// External separator proofs by word position. Start sequences may differ.
#include <cstdint>
#include <cassert>
#include <algorithm>
using namespace std;
using u8=uint8_t;
using Z=unsigned __int128;
constexpr int H=136,N=82;
static Z bit(int v){return Z(1)<<v;}
static int low(Z x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
struct Search{
    int n,m,h,nodes,limit;
    const u8 *len,*y,*maps;
    Z allow[N],live[H],letters[H];
    int marker[H],at[9],age[9];
    int scalar(){
        int p=-1,priority=4*h,z=-1;
        for(int i=0;i<n;i++){
            int t=at[i],j=age[i];
            if(t==len[i]) continue;
            int x=maps[(t-j)*m+y[i*h+t]];
            bool forced=marker[j]>=0 || (letters[j]&bit(x)) || !(live[j]&allow[x]);
            int score=j+(forced?0:h);
            if(score<priority){priority=score;p=i;z=x;}
        }
        if(p<0) return 1;
        if(nodes==limit) return -1;
        nodes++;
        int j=age[p],fixed=marker[j],ans=0;
        at[p]++;
        if((fixed<0 || fixed==z) && !(letters[j]&bit(z))){
            marker[j]=z;age[p]=0;
            ans=scalar();
            marker[j]=fixed;
        }
        if(!ans && fixed!=z && (live[j]&allow[z])){
            Z before=live[j],saved=letters[j];
            live[j]&=allow[z];letters[j]|=bit(z);age[p]=j+1;
            ans=scalar();
            live[j]=before;letters[j]=saved;
        }
        at[p]--;age[p]=j;
        return ans;
    }

    // Alternate replay works with a fixed set of observed ordinary labels.
    // Rebuild feasibility from their covering translates at each branch.
    int group(){
        int j=2*h,priority=2*h;
        for(int p=n-1;p>=0;p--){
            if(at[p]==len[p]) continue;
            int k=age[p],w=k+(marker[k]<0?h:0);
            if(w<priority){j=k;priority=w;}
        }
        if(j==2*h) return 1;
        if(nodes==limit) return -1;
        nodes++;
        int idx[9],x[9],k=0;
        Z incoming=0,old=letters[j];
        for(int p=n-1;p>=0;p--){
            if(at[p]==len[p] || age[p]!=j) continue;
            int t=at[p]++;
            auto base=maps+(t-j)*m;
            int a=int(find(base,base+m,y[p*h+t])-base);
            idx[k]=p;x[k++]=a;
            incoming|=bit(a);
        }
        int fixed=marker[j],ans=0;
        Z choices=fixed<0?(incoming&~old):bit(fixed);
        if(fixed<0) choices|=bit(m); // no hit
        while(choices && !ans){
            int s=low(choices);
            choices^=bit(s);
            Z group=old|(incoming&~bit(s)),d=bit(m)-1;
            for(Z a=group;a && d;a&=a-1) d&=allow[low(a)];
            if(!d) continue;
            marker[j]=s==m?-1:s;
            letters[j]=group;
            for(int i=0;i<k;i++) age[idx[i]]=x[i]==s?0:j+1;
            ans=this->group();
        }
        marker[j]=fixed;letters[j]=old;
        for(int i=0;i<k;i++){age[idx[i]]=j;at[idx[i]]--;}
        return ans;
    }
};

extern "C" void age(int method,int m,int h,int n,const u8* length,const u8* y,
                    const u8* maps,int width,const u8* shape,int budget,int* out){
    Search w{};
    assert(m<=N && h<=H && n<=9 && width<m);
    w.n=n;w.m=m;w.h=h;w.limit=budget;
    w.len=length;w.y=y;w.maps=maps;
    if(!method){
        for(int z=0;z<m;z++) for(int a=0;a<width;a++) w.allow[z]|=bit((m+z-shape[a])%m);
    }else{
        for(int shift=0;shift<m;shift++) for(int a=0;a<width;a++)
            w.allow[(shift+shape[a])%m]|=bit(shift);
    }
    for(int j=0;j<h;j++){w.live[j]=bit(m)-1;w.marker[j]=-1;}
    out[0]=method?w.group():w.scalar();
    out[1]=w.nodes;
}
