/* Return P exact minima, C lower bounds on outside-alphabet counts for
   0..3 editable wire cells and free per-panel initialization. */
#include <stdio.h>
#include <assert.h>

enum { Q=83, N=135, K=4 };
static int n,w[N],step[N],pos[N];
static int good(int x){ return x<30 || x>=68; }
static int min(int a,int b){return a<b?a:b;}

static int modpow(int x,int power) {
    int z=1;
    while(power){
        if(power&1) z=z*x%Q;
        x=x*x%Q;
        power/=2;
    }
    return z;
}

/* DP over fixed offsets using independent inverse powers. */
static void first(int a,int b,int c,int d,int *ans) {
    int e=1;
    while(e*d%82!=1) e++;
    int errors=0, p=0, dp[K][Q]={{0}};
    for(int t=0;t<n;t++){
        int z=(w[t]-a-c*t+Q*200)%Q;
        int diff=modpow(z*modpow((b+Q)%Q,81)%Q,e);
        p=(p+diff)%Q;
        if(t && !good((diff+w[t-1])%Q)) errors++;
        for(int k=K-1;k>=0;k--){
            int change=N+1;
            if(k) for(int j=0;j<Q;j++) change=min(change,dp[k-1][j]);
            for(int j=0;j<Q;j++) dp[k][j]=min(change,dp[k][j])+!good((p+j)%Q);
        }
    }
    for(int k=0;k<K;k++){
        ans[k]=N;
        for(int j=0;j<Q;j++) ans[k]=min(ans[k],dp[k][j]);
        ans[K+k]=errors>2*k?errors-2*k:0;
    }
}

/* Check forward lookup against the allowed C alphabet and optimize P
   by all segment endpoints. Maintain a histogram of offset support
   as each new point enters its 45 admissible translations. */
static void second(int a,int b,int c,int d,int *ans) {
    int table[Q], used[Q]={0},miss=0;
    for(int x=0;x<Q;x++){
        int v=b;
        for(int i=0;i<d;i++) v=v*x%Q;
        v=(v+Q)%Q;
        assert(!used[v]);
        used[v]=1;
        table[v]=x;
    }
    for(int t=n-1;t>=0;t--){
        int idx=((w[t]-c*t-a)%Q+Q)%Q;
        step[t]=table[idx];
        if(t){
            int ok=0;
            for(int x=-15;x<=29;x++) ok|=(x-w[t-1]-step[t])%Q==0;
            miss+=!ok;
        }
    }
    /* Use the negative suffix relative to the final plaintext. */
    pos[n-1]=0;
    for(int t=n-2;t>=0;t--) pos[t]=(pos[t+1]+Q-step[t+1])%Q;
    int dp[N+1][K]={{0}};
    for(int i=n-1;i>=0;i--){
        int counts[Q]={0},best=0;
        for(int k=0;k<K;k++) dp[i][k]=N+1;
        for(int j=i;j<n;j++){
            for(int r=0;r<45;r++){
                int v=++counts[(pos[j]+r)%Q];
                if(v>best) best=v;
            }
            int cost=j-i+1-best;
            if(j==n-1) dp[i][0]=cost;
            for(int k=1;k<K;k++) dp[i][k]=min(dp[i][k],cost+dp[j+1][k-1]);
        }
    }
    for(int k=0;k<K;k++){
        assert(dp[0][k]==ans[k]);
        assert((miss>2*k?miss-2*k:0)==ans[K+k]);
    }
}

int main(void){
    int a,b,c,d,ans[2*K];
    while(scanf("%d%d%d%d%d",&a,&b,&c,&d,&n)==5){
        assert(n>=1 && n<=N && d%2==1 && d!=41 && d<=81);
        for(int t=0;t<n;t++){
            int ok=scanf("%d",&w[t]);
            assert(ok==1 && w[t]>=0 && w[t]<Q);
        }
        first(a,b,c,d,ans);
        second(a,b,c,d,ans);
        for(int i=0;i<2*K;i++) printf("%d%c",ans[i],i==2*K-1?'\n':' ');
    }
    return 0;
}
