// Second implementation. Direct destination table, ordinary membership only.
#include <cstdio>
#include <cassert>
#include <algorithm>
#include <array>
using namespace std;
int k[]={9,10,16,23,24,25},start[]={0,10,11,17,24,25};
int n[9],y[9][136],ok[83][2][2][7];
int main(){
    for(int j=0;j<9;j++){
        if(scanf("%d",n+j)!=1||n[j]>136)return 1;
        for(int i=0;i<n[j];i++)if(scanf("%d",y[j]+i)!=1)return 2;
    }
    for(int v=0;v<83;v++)for(int s=0;s<2;s++)for(int h=0;h<2;h++)for(int i=0;i<6;i++){
        int x=(v+83+(s?1:-1)*k[i])%83;
        bool pass=x<30||(h&&(x>=68||(30<=x&&x<=31)||x==36||x==37||x==38||
                              (41<=x&&x<=43)||x==55||x==56||x==60));
        ok[v][s][h][i]=pass;
        ok[v][s][h][6]|=pass;
    }
    array<int,6> order={0,1,2,3,4,5};
    do{
        for(int mask=0;mask<8;mask++){
            int d[27][26];
            for(int len=1;len<=26;len++){
                int t=0;
                for(int j:order){
                    int a=start[j],b=min(k[j]+1,len);
                    bool rev=j==0?(mask&1):j==2?(mask&2):j==3?(mask&4):false;
                    for(int i=a;i<b;i++) d[len][rev?b-1-i+a:i]=t++;
                }
                assert(t==len);
            }
            for(int mode=0;mode<52;mode++){
                int z=mode-4;
                int s=z<0?mode/2:z/24,h=z<0?mode%2:0;
                int total=0,runs[9]={};
                for(int j=0;j<9;j++){
                    int streak=0;
                    for(int a=0;a<n[j];a+=26){
                        int len=min(26,n[j]-a);
                        for(int i=0;i<len;i++){
                            int t=d[len][i];
                            int phase=z<0?6:((z%24>=12?t:i)+(z%12>=6?0:a)+z%6)%6;
                            int valid=ok[y[j][a+t]][s][h][phase];
                            total+=valid;
                            streak=valid?streak+1:0;
                            runs[j]=max(runs[j],streak);
                        }
                    }
                }
                printf("%d",total);
                for(int v:runs)printf(" %d",v);
                puts("");
            }
        }
    }while(next_permutation(order.begin(),order.end()));
}
