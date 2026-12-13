#include <cstdio>
#include <cassert>
#include <ctime>
#include <algorithm>
#include <array>
using namespace std;
using B=unsigned char;
using M=__uint128_t;
using Domains=array<M,112>;
struct Edge{int u,v,count;};
Edge edge[112];
B plain[64][136][82],out[64][136][29],wire[136],best[136],candidate[136];
int n,k,limit,len,types,peak,nodes;
int hist[136],other[136];
M succ[83],prevs[83],nextEdge[112],prevEdge[112];
long long visited=0;
clock_t start;
bool partial;
inline int bit(M x){
    return (unsigned long long)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);
}
inline int pop(M x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
template<bool reverse> void search(Domains &d){
    if(++nodes>(partial?250000:150000))throw 1;
    if((++visited&1023)==0 && double(clock()-start)/CLOCKS_PER_SEC>=600)throw 2;
    bool again=true;
    int which=-1;
    M loc[112];
    while(again){
        again=false;
        for(int pass=0;pass<2;pass++){
            bool backward=pass^reverse;
            M ok=backward?prevs[wire[n-1]]:succ[wire[24]];
            for(int t=0;t<len;t++){
                int i=backward?len-1-t:t;
                M m=d[i]&ok;
                if(!m)return;
                if(d[i]!=m){again=true;d[i]=m;}
                ok=0;
                for(;m;m&=m-1)ok|=backward?prevEdge[bit(m)]:nextEdge[bit(m)];
            }
        }
        fill(loc,loc+types,0);
        int fixed[112]={};
        which=-1;
        int small=200;
        for(int t=0;t<len;t++){
            int i=reverse?len-1-t:t;
            M m=d[i];
            if(!(m&(m-1)))++fixed[bit(m)];
            else if(pop(m)<small){small=pop(m);which=i;}
            for(;m;m&=m-1)loc[bit(m)]|=M(1)<<i;
        }
        for(int j=0;j<types;j++){
            int remain=pop(loc[j]),want=edge[j].count;
            if(remain<want || fixed[j]>want)return;
            if(fixed[j]==remain)continue;
            M flag=M(1)<<j;
            if(remain==want){
                for(M s=loc[j];s;s&=s-1){
                    int t=bit(s);
                    if(!(d[t]&flag))return;
                    if(d[t]!=flag){again=true;d[t]=flag;}
                }
            }else if(fixed[j]==want){
                for(M s=loc[j];s;s&=s-1){
                    int t=bit(s);
                    if(d[t]!=flag && (d[t]&flag)){
                        d[t]^=flag;again=true;
                    }
                }
            }
        }
    }
    if(which<0){
        int dist=0;
        for(int i=0;i<len;i++){
            int y=edge[bit(d[i])].v;
            candidate[i+25]=y;dist+=y!=wire[i+25];
        }
        if(reverse)other[dist]++;
        else{
            hist[dist]++;
            if(dist>peak || (peak==dist && lexicographical_compare(candidate+25,candidate+n,best+25,best+n))){
                peak=dist;copy(candidate+25,candidate+n,best+25);
            }
        }
        return;
    }
    for(M m=d[which];m;m&=m-1){
        Domains child=d;
        child[which]=m&-m;
        search<reverse>(child);
    }
}
int main(int argc,char **argv){
    partial=argc>1;
    start=clock();
    assert(fread(plain,1,sizeof(plain),stdin)==sizeof(plain));
    for(k=0;k<64;++k)for(int t=1;t<=135;++t)
        for(int x=0;x<29;++x){
            int a=k/8+1,b=k%8+1,u=(x/2+a*(1+x%2)+t)%41;
            int v=x%2^((b*u+t)%41%2);
            out[k][t][x]=(2*((u+b*v+a)%41)+v+17*t)%82;
            assert(plain[k][t][out[k][t][x]]==x);
        }
    bool timeout=false;
    while((n=getchar())!=EOF){
        k=getchar();limit=getchar();
        assert(fread(wire,1,n,stdin)==n);
        if(timeout){puts("CAP");continue;}
        len=n-25;
        int mult[83][83]={};
        for(int t=25;t<n;t++)mult[wire[t-1]][wire[t]]++;
        fill(succ,succ+83,0);fill(prevs,prevs+83,0);types=0;
        for(int u=0;u<83;u++)for(int v=0;v<83;v++)if(mult[u][v]){
            succ[u]|=M(1)<<types;prevs[v]|=M(1)<<types;
            edge[types++]={u,v,mult[u][v]};
        }
        fill(hist,hist+n,0);fill(other,other+n,0);
        copy(wire,wire+25,best);peak=-1;
        bool cap=false;
        int both=0;
        for(int dir=0;dir<2;dir++){
            Domains d={};
            nodes=0;
            for(int j=0;j<types;j++){
                int u=edge[j].u,v=edge[j].v;
                nextEdge[j]=succ[v];prevEdge[j]=prevs[u];
                for(int t=25;t<n;t++){
                    bool ok=false;
                    if(dir)ok=plain[k][t][v-(u<v)]<limit;
                    else for(int x=0;x<limit;++x)if(out[k][t][x]+(out[k][t][x]>=u)==v)ok=true;
                    if(ok)d[t-25]|=M(1)<<j;
                }
            }
            try{if(dir)search<true>(d);else search<false>(d);}
            catch(int e){cap=true;if(e==2)timeout=true;}
            both+=nodes;
        }
        if(cap && !partial){puts("CAP");continue;}
        if(!cap)assert(equal(hist,hist+n,other));
        if(cap)printf("partial ");
        printf("%d ",both);
        for(int d=0;d<n;d++)if(hist[d])printf("%d:%d ",d,hist[d]);
        putchar('|');
        if(peak>=0)for(int t=0;t<n;t++)putchar(best[t]+33);
        puts("");
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
