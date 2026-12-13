/* Relaxed clock recovery. Two independent routes, no plaintext traceback. */
#include <stdio.h>
#include <assert.h>

enum { Q=83, N=136, K=3, D=7, INF=999 };
static int a,b,c,d,P,n,w[N];
static int state[N+1][K+1][D][Q],best[N+1][K+1][D];
static int piece[D][N+1][N+1],dp[N+1][K+1][D];

static int low(int x,int y){return x<y?x:y;}
static int outside(int x){return x>=30 && x<68;}
static void relax(int *target,int value){
    for(int p=0;p<Q;p++) target[p]=low(target[p],value);
}

/* Clock at observed position i equals i+shift. Edit transitions
   discard the feedback register, which can only lower error counts. */
static void registers(void) {
    int inv[Q];
    for(int x=0;x<Q;x++){
        int y=b;
        for(int j=0;j<d;j++) y=y*x%Q;
        inv[(y+Q)%Q]=x;
    }
    for(int i=0;i<=n;i++) for(int e=0;e<=K;e++)
        for(int h=0;h<D;h++) for(int p=0;p<Q;p++)
            state[i][e][h][p]=INF;
    relax(state[0][0][K],0);
    for(int i=0;i<=n;i++) for(int e=0;e<=K;e++)
        for(int h=K-e;h<=K+e;h++){
            int *cur=state[i][e][h],v=INF;
            for(int p=0;p<Q;p++) v=low(v,cur[p]);
            best[i][e][h]=v;
            if(v==INF) continue;
            if(i<n){
                int z=(w[i]-a-c*(i+h-K)+200*Q)%Q;
                int *next=state[i+1][e][h];
                for(int p=0;p<Q;p++){
                    int x=(p+inv[z])%Q;
                    int dest=P?x:w[i];
                    next[dest]=low(next[dest],cur[p]+outside(x));
                }
            }
            if(e<K){
                relax(state[i][e+1][h+1],v);
                if(i<n){
                    relax(state[i+1][e+1][h-1],v);
                    relax(state[i+1][e+1][h],v);
                }
            }
        }
}

/* Precompute cost of every clean span. Count most supported
   translations for P. For C its first output is unconstrained. */
static void intervals(void){
    int scale=1;
    while(((scale*b)%Q+Q)%Q!=1) scale++;
    for(int h=0;h<D;h++){
        int roots[N];
        for(int j=0;j<n;j++){
            int z=((w[j]-a-c*(j+h-K))*scale%Q+Q)%Q;
            int r=1;
            for(int k=0;k<(d==3?55:33);k++) r=r*z%Q;
            roots[j]=r;
        }
        for(int i=0;i<n;i++){
            int offsets[Q]={0},q=0,maximum=0,bad=0;
            for(int j=i;j<n;j++){
                if(P){
                    q=(q+roots[j])%Q;
                    for(int z=0;z<45;z++){
                        int v=++offsets[(z+q)%Q];
                        if(v>maximum) maximum=v;
                    }
                    bad=j-i+1-maximum;
                }else if(j>i){
                    int rank=(roots[j]+w[j-1])%Q;
                    if((rank+15)%Q>=45) bad++;
                }
                piece[h][i][j+1]=bad;
            }
        }
    }
}

/* Split immediately after the final edit. */
static void splits(void){
    for(int e=0;e<=K;e++) for(int i=0;i<=n;i++)
        for(int h=0;h<D;h++){
            int v=INF;
            if(!e && h==K) v=piece[h][0][i];
            if(e && h>=K-e && h<=K+e){
                for(int j=0;j<=i;j++){
                    int prior=h>0?dp[j][e-1][h-1]:INF;
                    if(j){
                        prior=low(prior,dp[j-1][e-1][h]);
                        if(h+1<D) prior=low(prior,dp[j-1][e-1][h+1]);
                    }
                    v=low(v,prior+piece[h][j][i]);
                }
            }
            dp[i][e][h]=v;
            if(h>=K-e && h<=K+e) assert(v==best[i][e][h]);
        }
}

int main(void){
    while(scanf("%d%d%d%d%d%d",&a,&b,&c,&d,&P,&n)==6){
        assert(n>3 && n<=N);
        for(int i=0;i<n;i++){
            int ok=scanf("%d",&w[i]);
            assert(ok==1 && w[i]>=0 && w[i]<Q);
        }
        registers();
        intervals();
        splits();
        for(int e=0;e<=K;e++) for(int h=K-e;h<=K+e;h++)
            printf("%d%c",dp[n][e][h],e==K && h==D-1?'\n':' ');
    }
    return 0;
}
