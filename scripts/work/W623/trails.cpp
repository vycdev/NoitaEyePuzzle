#include <cstdio>
#include <vector>
#include <algorithm>
#include <cassert>
#include <ctime>
using namespace std;
using B=unsigned char;
B plain[64][136][82],out[64][136][29];
B wire[136],current[136],witness[136];
int n,k,limit,edge[83][83],hist[136],best;
vector<int> succ[83];
long long nodes;
void record(){
    if(current[n-1]!=wire[n-1])return;
    int d=0;
    for(int t=25;t<n;t++)d+=current[t]!=wire[t];
    hist[d]++;
    if(d>best){best=d;copy(current,current+n,witness);}
}
void dfs(int t,int y){
    if(++nodes>5000000)throw 1;
    if(t==n){record();return;}
    for(int v:succ[y]){
        if(!edge[y][v])continue;
        int rank=v-(v>y);
        if(plain[k][t][rank]>=limit)continue;
        current[t]=v;
        edge[y][v]--;
        dfs(t+1,v);
        edge[y][v]++;
    }
}
int multiplicity[83][83],verify[136];
long long alt;
void inverse(int t,int prev,int diff){
    if(++alt>5000000)throw 1;
    if(t==n){
        if(prev==wire[n-1])verify[diff]++;
        return;
    }
    for(int x=0;x<limit;++x){
        int rank=out[k][t][x];
        int y=rank+(rank>=prev);
        if(!multiplicity[y][prev])continue;
        --multiplicity[y][prev];
        inverse(t+1,y,diff+(wire[t]!=y));
        ++multiplicity[y][prev];
    }
}
int main(){
    auto start=clock();
    assert(fread(plain,1,sizeof(plain),stdin)==sizeof(plain));
    for(k=0;k<64;++k)for(int t=1;t<=135;++t)
        for(int x=0;x<29;++x){
            int a=k/8+1,b=k%8+1,u=(x/2+a*(1+x%2)+t)%41;
            int v=x%2^((b*u+t)%41%2);
            out[k][t][x]=(2*((u+b*v+a)%41)+v+17*t)%82;
            assert(plain[k][t][out[k][t][x]]==x);
        }
    while((n=getchar())!=EOF){
        k=getchar();limit=getchar();
        assert(fread(wire,1,n,stdin)==n);
        for(int y=0;y<83;y++){
            fill(edge[y],edge[y]+83,0);
            fill(multiplicity[y],multiplicity[y]+83,0);
            succ[y].clear();
        }
        for(int t=25;t<n;t++){
            edge[wire[t-1]][wire[t]]++;
            multiplicity[wire[t]][wire[t-1]]++;
        }
        for(int y=0;y<83;y++)for(int x=0;x<83;x++)if(edge[y][x])succ[y].push_back(x);
        fill(hist,hist+n,0);fill(verify,verify+n,0);
        copy(wire,wire+25,current);
        best=-1;alt=nodes=0;
        try{
            dfs(25,wire[24]);inverse(25,wire[24],0);
            assert(alt==nodes && equal(hist,hist+n,verify));
            printf("%lld ",nodes);
            for(int d=0;d<n;d++)if(hist[d])printf("%d:%d ",d,hist[d]);
            putchar('|');
            if(best>=0)for(int t=0;t<n;t++)putchar(witness[t]+33);
            puts("");
        }catch(int){puts("CAP");}
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
