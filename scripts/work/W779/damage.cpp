// Minimum support with a private chart, with or without one rank fault.
#include <algorithm>
#include <cassert>
#include <cstdint>
using namespace std;
using u8=uint8_t;
using Mask=unsigned __int128;
constexpr int N=82,H=136;
static inline Mask one(int x){return Mask(1)<<x;}
static inline int count(Mask x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}

// Backwards suffix union, then follow each unmodified path once.
static void backwards(int m,int n,const u8 *inv,const u8 *y,const u8 *k,int *out){
    Mask suffix[H+1][N];
    u8 code[H][H];
    for(int s=0;s<m;++s) suffix[n][s]=0;
    for(int b=n-1;b>=0;--b){
        Mask used=0;
        for(int t=b;t<n;t++){
            int v=inv[b*m+y[t]]-k[t-b];
            if(v<0) v+=m;
            code[b][t]=v;
            if(!(used&one(v))) suffix[b][v]=used|suffix[t+1][v];
            used|=one(v);
        }
        for(int s=0;s<m;s++) if(!(used&one(s))) suffix[b][s]=used;
    }
    for(int s=0;s<m;s++){
        Mask before=0,twice=0;
        int best=count(suffix[0][s]);
        out[2*s]=best+1;
        for(int t=0,b=0;t<n;t++){
            int v=code[b][t];
            if(v!=s){
                best=min(best,count(before|suffix[t+1][s]));
                twice|=before&one(v);
                before|=one(v);
            }else{
                // Suppress a true hit. The held word continues under b.
                Mask a=before;
                for(int u=t+1;u<n;u++){
                    int x=code[b][u];
                    if(x==s){a|=suffix[u+1][s];break;}
                    a|=one(x);
                }
                best=min(best,max(count(a),1));
                b=t+1;
            }
        }
        assert(before==suffix[0][s]);
        if(before&~twice) best=min(best,max(1,count(before)-1));
        out[2*s+1]=1+best;
    }
}

// Build first-hit edges from forward permutations, then take the unmodified
// prefix to each prospective fault. Follow both replacements to the end by
// word jumps. We need only the best over all s, keys and packets per panel.
static void branches(int m,int n,const u8 *f,const u8 *y,const u8 *k,int *low){
    struct Edge{Mask letters; int end;};
    Edge jump[H][N];
    int v[H][H];
    for(int b=0;b<n;b++){
        int idx[N];
        for(int j=0;j<m;j++) idx[f[b*m+j]]=j;
        Mask acc=0;
        for(int t=b;t<n;t++){
            int r=(idx[y[t]]+m-k[t-b])%m;
            v[b][t]=r;
            if(!(acc&one(r))) jump[b][r]={acc,t+1};
            acc|=one(r);
        }
        for(int r=0;r<m;r++) if(!(acc&one(r))) jump[b][r]={acc,n};
    }
    for(int s=0;s<m;s++){
        auto finish=[&](int b,Mask used){
            while(b<n){
                const Edge &e=jump[b][s];
                used|=e.letters;
                b=e.end;
            }
            return count(used)+1;
        };
        low[0]=min(low[0],finish(0,0));
        low[1]=min(low[1],low[0]);
        Mask left=0;
        for(int b=0;b<n;){
            const Edge &e=jump[b][s];
            Mask right[H+1];
            right[e.end]=0;
            for(int t=e.end-1;t>=b;t--){
                int x=v[b][t];
                right[t]=right[t+1]|(x==s?0:one(x));
            }
            int next=finish(e.end,0);
            for(int t=b;t<e.end;t++){
                if(count(left)+1>=low[1])
                    break;
                // Replace with a space.
                low[1]=min(low[1],finish(t+1,left));
                // Replace with a nonspace, taking the remainder of this word.
                if(v[b][t]!=s){
                    if(next<low[1]) low[1]=min(low[1],max(2,finish(e.end,left|right[t+1])));
                    left|=one(v[b][t]);
                }else{
                    int j=t+1;
                    Mask extra=left;
                    while(j<n && v[b][j]!=s) extra|=one(v[b][j++]);
                    low[1]=min(low[1],max(2,finish(j+1,extra)));
                }
            }
            if(count(left)+1>=low[1]) break;
            b=e.end;
        }
    }
}

extern "C" int damage(int m,int h,int n,const u8* f,const u8* inv,const u8* y,
                      int nk,const u8* keys,int *out){
    assert(n<=h && h<=H && m<=N);
    int a[2]={m,m},b[2]={m,m};
    for(int j=0;j<nk;j++){
        backwards(m,n,inv,y,keys+h*j,out);
        for(int i=0;i<2*m;i++) a[i%2]=min(a[i%2],out[i]);
        branches(m,n,f,y,keys+h*j,b);
        out+=2*m;
    }
    return a[0]!=b[0] || a[1]!=b[1];
}
