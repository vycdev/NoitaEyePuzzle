// Necessary conditions on differences of periodic turns. No search for
// turns: delete differences which violate equality or a three-class sum.
#include <cstdint>
#include <algorithm>
#include <cassert>
using namespace std;
using B=unsigned char;
using U=unsigned __int128;
inline int index1(U z){return uint64_t(z)?__builtin_ctzll(z):64+__builtin_ctzll(z>>64);}
inline U one(int j){return U(1)<<j;}

extern "C" int samephase(const B *text,const int *idx,int num,int n,int len,
                         const B *y,int period,int alt,int *out){
    int seen[82*16],owner[82*16];fill_n(seen,82*period,-1);
    int h=0;
    for(int j=0;j<num;j++){
        auto s=text+idx[j];
        bool ok=true;
        if(!alt){
            for(int t=0;t<len;t++){
                int b=(t%period)*n+(y[t]+(t?s[t-1]:0))%n;
                if(seen[b]==j&&owner[b]!=s[t]){ok=false;break;}
                seen[b]=j;owner[b]=s[t];
            }
        }else{
            for(int t=0;t<len&&ok;t++){
                int b=(y[t]+(t?s[t-1]:0))%n;
                for(int u=t-period;u>=0;u-=period)if(s[u]!=s[t]&&b==(y[u]+(u?s[u-1]:0))%n){
                    ok=false;break;
                }
            }
        }
        if(ok)out[h++]=idx[j];
    }
    return h;
}

struct Eq {
    int n,p;
    U all;
    int group[16][128],name[128],z[128],count[16]={};
    U d[16][16];
    U shift(U a,int k){return ((a<<k)&all)|(a>>(n-k));}
    void read(const B* s,const B* y,int len,int off){
        for(int t=0;t<len;t++){
            z[t+off]=(y[t]+(t?s[t-1]:0))%n;name[t+off]=s[t];
            group[t%p][count[t%p]++]=t+off;
        }
    }
    U legal(int i,int j,int alt){
        U allowed=all;
        if(!alt){
            for(int a=0;a<count[i];a++){
                int t=group[i][a];
                for(int b=0;b<count[j];b++){
                    int u=group[j][b];
                    if(name[t]!=name[u])allowed&=~one((z[t]+n-z[u])%n);
                }
            }
        }else{
            int at[82];fill_n(at,n,-1);
            for(int a=0;a<count[i];a++){
                int t=group[i][a];at[z[t]]=name[t];
            }
            allowed=0;
            for(int k=0;k<n;k++){
                bool valid=true;
                for(int b=0;b<count[j];b++){
                    int u=group[j][b];
                    int x=at[(z[u]+k)%n];
                    if(x>=0&&x!=name[u]){valid=false;break;}
                }
                if(valid)allowed|=one(k);
            }
        }
        return allowed;
    }
    int classify(int alt){
        for(int i=0;i<p;i++)for(int j=i+1;j<p;j++){
            d[i][j]=legal(i,j,alt);
            if(!d[i][j])return 0;
            d[j][i]=0;
            for(U b=d[i][j];b;b&=b-1)d[j][i]|=one((n-index1(b))%n);
        }
        // Primary uses set addition, replay checks each d_ij against
        // all d_ik and d_kj by direct modular subtraction.
        bool again=true;
        while(again){
            again=false;
            for(int v=0;v<p;v++){
                int k=alt?p-1-v:v;
                for(int i=0;i<p;i++)if(i!=k)for(int j=0;j<p;j++)if(j!=k&&j!=i){
                    U possible=0;
                    if(!alt){
                        for(U b=d[i][k];b;b&=b-1){
                            possible|=shift(d[k][j],index1(b));
                            if((d[i][j]&~possible)==0)break;
                        }
                    }else{
                        for(U b=d[i][j];b;b&=b-1){
                            int h=index1(b);
                            for(U c=d[i][k];c;c&=c-1)if(d[k][j]&one((n+h-index1(c))%n)){
                                possible|=one(h);break;
                            }
                        }
                    }
                    U prev=d[i][j];d[i][j]&=possible;
                    if(!d[i][j])return 1;
                    again|=prev!=d[i][j];
                }
            }
        }
        return 2;
    }
};
extern "C" void cycle(const B *text,const int *pairs,int num,int n,int len,const B *y1,
                      const B *y2,int period,int alt,B *out){
    assert(period<=16&&len<=64&&n<=82);
    for(int j=0;j<num;j++){
        Eq e;
        e.n=n;e.p=period;e.all=one(n)-1;
        e.read(text+pairs[2*j],y1,len,0);
        e.read(text+pairs[2*j+1],y2,len,len);
        out[j]=e.classify(alt);
    }
}
