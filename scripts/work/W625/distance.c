/* Each input line contains the coefficients, mode (P=1), length, and wire.
   Compute all three distances twice. No backpointers or language scoring. */
#include <stdio.h>
#include <assert.h>
#include <string.h>

enum { Q=83, N=135, CAP=14, INF=999 };
static int a,b,c,d,P,n,w[N],bad[Q],delta[Q],root[Q];
static int cost[2][CAP][Q];

static int forward(int limit) {
    for(int h=0;h<=limit;h++)
        for(int p=0;p<Q;p++) cost[0][h][p]=p==66 && !h?0:INF;
    for(int t=0;t<n;t++){
        int (*cur)[Q]=cost[t%2],(*next)[Q]=cost[1-t%2];
        for(int h=0;h<=limit;h++)
            for(int p=0;p<Q;p++) next[h][p]=INF;
        for(int p=0;p<Q;p++) for(int x=0;x<Q;x++){
            int y=(a+c*t+delta[(x-p+Q)%Q]+Q*200)%Q;
            int dest=P?x:y, error=y!=w[t];
            for(int h=bad[x];h<=limit;h++){
                int v=cur[h-bad[x]][p]+error;
                if(v<next[h][dest]) next[h][dest]=v;
            }
        }
    }
    int best=INF;
    for(int h=0;h<=limit;h++)
        for(int p=0;p<Q;p++)
            if(cost[n%2][h][p]<best) best=cost[n%2][h][p];
    return best;
}

/* Given a possible replacement ciphertext, recover x by an inverse
   power, then charge the cheapest suffix with at most h exceptions. */
static int reverse(int limit) {
    memset(cost,0,sizeof(cost));
    for(int t=n-1;t>=0;t--){
        int (*suffix)[Q]=cost[(t+1)%2],(*now)[Q]=cost[t%2];
        for(int h=0;h<=limit;h++){
            for(int p=0;p<Q;p++){
                int best=INF;
                for(int y=0;y<Q;y++){
                    int z=(y-a-c*t)%Q;
                    int x=(p+root[(z+Q)%Q])%Q;
                    int remaining=h-bad[x];
                    if(remaining>=0){
                        int val=(w[t]!=y)+suffix[remaining][P?x:y];
                        if(val<best) best=val;
                    }
                }
                now[h][p]=best;
            }
        }
    }
    return cost[0][limit][66];
}

int main(void) {
    while(scanf("%d%d%d%d%d%d",&a,&b,&c,&d,&P,&n)==6){
        assert(n>0 && n<=N && (d==3 || d==5));
        for(int t=0;t<n;t++){
            int ok=scanf("%d",&w[t]);
            assert(ok==1 && w[t]>=0 && w[t]<Q);
        }
        int inv=1;
        while((inv*b%Q+Q)%Q!=1) inv++;
        for(int i=0;i<Q;i++){
            int power=b;
            for(int k=0;k<d;k++) power=power*i%Q;
            delta[i]=power;
            root[i]=1;
            for(int k=0;k<(d==3?55:33);k++) root[i]=root[i]*i*inv%Q;
        }
        for(int test=0;test<3;test++){
            int limit=test==2?n/10:0;
            for(int i=0;i<Q;i++) bad[i]=i>=30 && (!test || i<68);
            int ans=forward(limit);
            assert(ans==reverse(limit) && ans>=0 && ans<=n);
            printf("%d%c",ans,test==2?'\n':' ');
        }
    }
    return 0;
}
