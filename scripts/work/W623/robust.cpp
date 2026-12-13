#include <cstdio>
#include <cassert>
#include <cmath>
#include <algorithm>
#include <vector>
#include <ctime>
using namespace std;
using B=unsigned char;
double costs[2][1<<20];
B text[4][1027],feed[64][135][82];
int lengths[]={98,102,117,101,136,123,118,119,113};
int endAt[1001];
double terms[1001],sums[1001],dp[1001][21];
double gains[1001];
int main(){
    auto start=clock();
    assert(fread(costs,1,sizeof(costs),stdin)==sizeof(costs));
    assert(fread(text,1,sizeof(text),stdin)==sizeof(text));
    assert(fread(feed,1,sizeof(feed),stdin)==sizeof(feed));
    for(int s=0;s<4;s++){
        int n=s<2?26:29;
        double worst=0;
        for(int i=0;i<n;++i)for(int j=0;j<n;++j)for(int k=0;k<n;++k)for(int l=0;l<n;++l)
            worst=max(worst,costs[s/2][(i<<15)+(j<<10)+(k<<5)+l]);
        for(int p=0;p<64;++p)for(int q=0;q<64;++q)if(p!=q){
            B alt[1027];
            int a=p/8+1,b=p%8+1,offset=0;
            for(int len:lengths){
                for(int t=1;t<len;t++){
                    int x=text[s][offset+t],u=(x/2+a*(1+x%2)+t)%41;
                    int v=x%2^((b*u+t)%41%2),z=2*((u+b*v+a)%41)+v;
                    assert(feed[p][t-1][z]==x);
                    alt[offset+t]=min(31,int(feed[q][t-1][z]));
                }
                offset+=len;
            }
            for(int lang=0;lang<2;++lang){
                int j=0,o=0;
                for(int len:lengths){
                    int X=0,Y=0,base=j;
                    for(int t=0;t<len;t++){
                        X=((X<<5)&0xfffff)+text[s][o+t];
                        Y=((Y<<5)&0xfffff)+(t?alt[o+t]:0);
                        if(t<3)continue;
                        double margin=(t==3?0:costs[lang][Y])-costs[s/2][X];
                        j++;
                        terms[j]=margin+worst;
                        sums[j]=sums[j-1]+terms[j];
                        endAt[j]=max(base,j-4);
                        gains[j-1]=sums[j]-sums[endAt[j]];
                    }
                    o+=len;
                }
                assert(j==1000);
                double baseline=sums[1000]-1000*worst,weak=baseline;
                nth_element(gains,gains+20,gains+1000,greater<double>());
                for(int i=0;i<20;i++)weak-=gains[i];
                for(int i=1;i<=1000;i++){
                    int j=endAt[i];
                    for(int k=1;k<=20;k++)
                        dp[i][k]=max(dp[i-1][k],dp[j][k-1]+sums[i]-sums[j]);
                }
                double bound=baseline-dp[1000][20];
                assert(bound>=weak-1e-6);
                printf("%d %d %d %d %.8f %.8f %.8f %.8f\n",s,p,q,lang,baseline,weak,bound,worst);
            }
        }
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
