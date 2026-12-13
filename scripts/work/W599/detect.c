/* Direct absolute-state parallel replay of the 82 alternative wire ranks. */
#include <stdint.h>
#include <assert.h>

void detect(int n, int *seed, int *wire, int *plain, int s, int feedx,
            int fixed, int64_t *totals,int64_t *bylag,int64_t *survive,int *best){
    int clean=1, prev=66;
    int a=seed[0], b=seed[1], c=seed[2], d=seed[3];
    for(int i=0;i<n;++i){
        clean &= wire[i]!=prev;
        prev=wire[i];
    }
    totals[0]+=clean;
    for(int i=0;i<n;++i){
        int shift=(s*(a+b*c)+8300)%83;
        assert((plain[i]+shift)%83==wire[i]);
        int A[83],B[83],C[83],D[83],valid[83];
        int prev=i==0?66:wire[i-1];
        for(int w=0;w<83;w++){
            int x=(w+83-shift)%83;
            int legal = clean && w!=wire[i] && w!=prev && (i+1==n || w!=wire[i+1]);
            totals[1]+=legal;
            valid[w]=legal && x<30;
            A[w]=b; B[w]=c; C[w]=d; D[w]=(a+(feedx?x:w)+d*d)%83;
        }
        if(!fixed){
            for(int j=i+1;j<n;j++){
                int mismatch=0;
                for(int w=0;w<83;w++){
                    int x=(8300+wire[j]-s*(A[w]+B[w]*C[w]))%83;
                    valid[w] &= x<30;
                    int e = (A[w]+(feedx?x:wire[j])+D[w]*D[w])%83;
                    A[w]=B[w]; B[w]=C[w]; C[w]=D[w]; D[w]=e;
                    mismatch+=x!=plain[j];
                }
                bylag[j-i]+=mismatch;
            }
            int e=(a+(feedx?plain[i]:wire[i])+d*d)%83;
            a=b; b=c; c=d; d=e;
        }
        for(int w=0;w<83;w++)if(valid[w]){
            totals[2]++;
            survive[n-i-1]++;
            if(n-i>best[0]){
                best[0]=n-i;
                best[1]=w;
            }
        }
    }
}
