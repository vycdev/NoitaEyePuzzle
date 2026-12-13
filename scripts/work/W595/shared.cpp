#include <cstdio>
#include <cassert>
#include <cstdint>
#include <algorithm>
using namespace std;
struct Occ {int b,p,t;};
Occ eventlist[83][200];
int ix[83][9][140],len[83][9],countx[83],pre[9][140][83];
int test(int *pool,int k,int panels=511){
    int L=2*k, cuts=(1<<L)-1;
    auto rank=[&](int b,int p){
        int r=0;
        for(int i=0;i<k;i++)r+=pre[b][p][pool[i]];
        return r;
    };
    for(int i=0;i<k;i++){
        int a=pool[i];
        for(int j=0;j<countx[a];j++){
            auto [b,p,t]=eventlist[a][j];
            if(!(panels>>b&1))continue;
            int x=rank(b,p),y=rank(b,t);
            for(int s=0;s<L;s++)if((x+s)/L==(y+s)/L)cuts&=~(1<<s);
            if(!cuts)return 0;
        }
    }
    if(cuts&1)return 2;
    for(int s=1;s<L;s++)if((cuts>>s)&1){
        int left=L-s;
        for(int i=0;i<k && left>=0;i++){
            int a=pool[i],best=0;
            for(int b=0;b<9 && best<2;b++){
                if(!(panels>>b&1))continue;
                while(best<2 && len[a][b]>best && rank(b,ix[a][b][best])<L-s)best++;
            }
            left-=best;
        }
        if(left>=0)return 2;
    }
    return 1;
}
void input_shared(){
    for(int b=0;b<9;b++){
        int n;scanf("%d",&n);assert(n<140);
        for(int i=0;i<n;i++){
            int a;scanf("%d",&a);
            for(int x=0;x<83;x++)pre[b][i][x]=len[x][b];
            int j=len[a][b]++;
            ix[a][b][j]=i;
            if(j>=2)eventlist[a][countx[a]++]={b,ix[a][b][j-2],i};
        }
    }
}
#ifndef STOCKS
int main(int argc,char **argv){
    input_shared();
    FILE* f=fopen(argv[1],"rb");assert(f);
    uint64_t code;
    while(fread(&code,8,1,f)){
        int pool[5],k=0;
        while(code){pool[k++]=(code&127)-1;code>>=7;}
        putchar(test(pool,k));
    }
}
#endif
