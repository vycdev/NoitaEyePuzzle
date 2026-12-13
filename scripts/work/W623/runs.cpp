#include <cstdio>
#include <cassert>
#include <ctime>
#include <vector>
#include <string>
#include <iostream>
using namespace std;
using B=unsigned char;
int main(){
    auto start=clock();
    B chart[64][135][82];
    assert(fread(chart,1,sizeof(chart),stdin)==sizeof(chart));
    string row;
    int j=0;
    while(getline(cin,row)){
        int n=row.size(),longest=1,best[3]={};
        long long maximum[136]={},second[136]={};
        for(int p=0;p<64;++p){
            int a=p/8+1,b=p%8+1;
            B f[136][29];
            for(int t=1;t<=135;t++)for(int x=0;x<29;x++){
                int u=(x/2+a*(1+x%2)+t)%41;
                int v=x%2^((b*u+t)%41%2);
                f[t][x]=(2*((u+b*v+a)%41)+v+17*t)%82;
                assert(chart[p][t-1][f[t][x]]==x);
            }
            for(int i=0;i+98<=n;++i){
                int last=-1,run=0,m=0;
                for(int t=1;t<=135 && t+i<n;++t){
                    int z=f[t][row[i+t]-65];
                    run=z==last?run+1:1;
                    last=z;m=max(m,run);
                    if(run>longest){longest=run; best[0]=p;best[1]=i;best[2]=t-run+1;}
                }
                ++maximum[m];
            }
            // Independent recurrence backwards over masks of equal neighbors.
            vector<int> length(n,1),peak(n,1);
            for(int t=134;t>=1;--t){
                B next[29];
                for(int x=0;x<29;++x){
                    int z=0;
                    while(chart[p][t-1][z]!=x)++z;
                    next[x]=chart[p][t][z]+65;
                }
                int stop=min(n-97,n-t-1);
                for(int k=0;k<stop;k++){
                    bool same=next[row[k+t]-65]==row[k+t+1];
                    length[k]=same?length[k]+1:1;
                    peak[k]=max(peak[k],length[k]);
                }
            }
            for(int k=0;k+98<=n;++k)++second[peak[k]];
        }
        printf("%d %d %d %d %d",j++,longest,best[0],best[1],best[2]);
        for(int z=1;z<=longest;++z){
            assert(maximum[z]==second[z]);printf(" %lld",maximum[z]);
        }
        puts("");
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
