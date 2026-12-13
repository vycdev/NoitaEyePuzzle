#include <cstdio>
#include <cassert>
#include <ctime>
#include <cstring>
#include <algorithm>
using namespace std;
using B=unsigned char;
int costs[2][29*29*29*29],ceiling[2]={},sizes[]={98,102,117,101,136,123,118,119,113};
B f[64][135][29],inv[64][135][82],src[4][1027];
int main(){
    auto start=clock();
    assert(fread(costs,1,sizeof(costs),stdin)==sizeof(costs));
    assert(fread(src,1,sizeof(src),stdin)==sizeof(src));
    assert(fread(inv,1,sizeof(inv),stdin)==sizeof(inv));
    for(int k=0;k<64;++k) for(int j=0;j<135;++j) for(int z=0;z<82;++z)
        if(inv[k][j][z]<29)f[k][j][inv[k][j][z]]=z;
    for(int i=0;i<2;++i)for(int c:costs[i])
        if(c<20000000)ceiling[i]=max(ceiling[i],c+1);
    using Cost=long long;
    for(int s=0;s<4;++s){
        Cost minimum=1LL<<60;
        int a=s/2;
        for(int p=0;p<64;++p)for(int q=0;q<64;++q)if(q!=p)
            for(int l=0;l<=1;++l){
                Cost endcost[21]={};
                int offset=0;
                for(int n:sizes){
                    Cost dp[21][4];
                    memset(dp,0x33,sizeof(dp));
                    for(int e=0;e<=20;++e) dp[e][3]=endcost[e];
                    int x=0,y=0,last=-1;
                    for(int t=0;t<n;++t){
                        int orig=src[s][offset+t];
                        int alt=t?inv[q][t-1][f[p][t-1][orig]]:0;
                        if(alt>=29)last=t;
                        x=(x%24389)*29+orig;
                        y=(y%24389)*29+(alt%29);
                        if(!t)continue;
                        int edited=t>=3?-ceiling[a]:0;
                        int clean=t>=3?(t==3?0:t-last<4?20723265:costs[l][y])-costs[a][x]-1:0;
                        for(int e=20;e>=0;--e){
                            auto &v=dp[e];
                            v[3]=min(v[2]+edited,v[3]+clean);
                            v[2]=v[1]+edited;
                            v[1]=v[0]+edited;
                            v[0]=e?*min_element(dp[e-1],dp[e-1]+4)+edited:1LL<<57;
                        }
                    }
                    for(int e=0;e<=20;++e)endcost[e]=*min_element(dp[e],dp[e]+4);
                    offset+=n;
                }
                minimum=min(minimum,endcost[20]);
            }
        printf("%lld\n",minimum);
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
