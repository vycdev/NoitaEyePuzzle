// Domain pruning and exact polynomial counting with independent components.
#include <cstdio>
#include <cassert>
#include <ctime>
#include <algorithm>
#include <array>
#include <unordered_map>
#include <string>
using namespace std;
using B=unsigned char;
using M=__uint128_t;
using Domains=array<M,112>;
using Vector=array<B,112>;
using U=unsigned long long;
struct Edge{int u,v,count;};
Edge edge[112];
B plain[64][136][82],out[64][136][29],wire[136];
int n,k,limit,len,types,nodes;
M succ[83],prevs[83],nextEdge[112],prevEdge[112];
long long visited=0;
clock_t start;
inline int bit(M x){
    return (unsigned long long)x?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);
}
inline int pop(M x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
#define EACH(i,m) for(M _##i=(m),i=0;_##i && ((i=bit(_##i)),true);_##i&=_##i-1)
struct Result {
    array<U,112> hist={};
    Vector path={};
    int peak=-1;
    void add(const Result& r){
        if(r.peak>peak || (r.peak==peak && r.path<path))path=r.path;
        peak=max(peak,r.peak);
        for(int i=0;i<=r.peak;i++){
            if(hist[i]+r.hist[i]<hist[i])throw 3;
            hist[i]+=r.hist[i];
        }
    }
    void multiply(const Result& r){
        if(peak<0 || r.peak<0){peak=-1;return;}
        array<U,112> h={};
        for(int i=0;i<=peak;i++)if(hist[i])for(int j=0;j<=r.peak;j++)if(r.hist[j]){
            M v=M(hist[i])*r.hist[j]+h[i+j];
            if(v>>64)throw 3;
            h[i+j]=v;
        }
        hist=h;peak+=r.peak;
        for(int i=0;i<len;i++)path[i]|=r.path[i];
    }
};
unordered_map<string,Result> memo;
size_t bytesused;
M follow(M choices,bool reverse){
    M r=0;
    EACH(i,choices)r|=reverse?prevEdge[i]:nextEdge[i];
    return r;
}
template<bool reverse> Result solve(Domains d,M active,Vector need,M used){
    if(++nodes>2000000)throw 1;
    if((++visited&1023)==0 && double(clock()-start)/CLOCKS_PER_SEC>=360)throw 2;
    M loc[112];
    int which=-1;
    bool again=true;
    M live=0;
    while(again){
        again=false;
        for(int pass=0;pass<2;pass++){
            bool rev=reverse^pass;
            M pending=active;
            while(pending){
                int i;
                if(!rev)i=bit(pending);
                else i=(pending>>64)?127-__builtin_clzll(pending>>64):63-__builtin_clzll(pending);
                pending^=M(1)<<i;
                int j=rev?i-1:i+1;
                if(j>=0 && (pending>>j&1)){
                    M m=d[j]&follow(d[i],rev);
                    if(!m)return {};
                    if(m!=d[j]){again=true;d[j]=m;}
                }
            }
        }
        fill(loc,loc+types,0);
        B fixed[112]={};
        which=-1;live=0;
        int small=200;
        EACH(i,active){
            M m=d[i];
            if(!m)return {};
            if(!(m&(m-1)))++fixed[bit(m)];
            else{
                live|=M(1)<<i;
                int z=pop(m);
                if(z<small || (reverse && z==small)){small=z;which=i;}
            }
            EACH(j,m)loc[j]|=M(1)<<i;
        }
        EACH(j,used){
            int remain=pop(loc[j]),want=need[j];
            if(remain<want || fixed[j]>want)return {};
            if(fixed[j]==remain)continue;
            M flag=M(1)<<j;
            if(remain==want){
                EACH(t,loc[j]&live){
                    if(!(d[t]&flag))return {};
                    if(d[t]!=flag){again=true;d[t]=flag;}
                }
            }else if(fixed[j]==want){
                EACH(t,loc[j]&live){
                    if(d[t]&flag){d[t]^=flag;again=true;}
                    if(!d[t])return {};
                }
            }
        }
    }
    Result fixed;
    fixed.peak=0;
    EACH(i,active^live){
        int j=bit(d[i]);
        --need[j];
        fixed.path[i]=edge[j].v;
        fixed.peak+=fixed.path[i]!=wire[i+25];
    }
    fixed.hist[fixed.peak]=1;
    if(!live)return fixed;
    M rem=0;
    string key;
    key.append((char*)&live,16);
    EACH(i,live){
        rem|=d[i];
        key.append((char*)&d[i],16);
    }
    EACH(j,rem)if(edge[j].count>1)key.push_back(need[j]);
    auto it=memo.find(key);
    if(it!=memo.end()){fixed.multiply(it->second);return fixed;}
    // Join adjacent undecided ticks and all positions competing for an edge.
    M comp=M(1)<<which,queue=comp,typesHere=0;
    while(queue){
        int i=bit(queue);queue&=queue-1;
        M add=(M(1)<<i)>>1 | (M(1)<<i)<<1;
        EACH(j,d[i]&~typesHere)add|=loc[j];
        typesHere|=d[i];
        add&=live&~comp;
        comp|=add;queue|=add;
    }
    Result outvalue;
    if(comp!=live){
        outvalue=solve<reverse>(d,comp,need,typesHere);
        if(outvalue.peak>=0)outvalue.multiply(solve<reverse>(d,live^comp,need,rem^typesHere));
    }else{
        EACH(j,d[which]){
            Domains child=d;
            child[which]=M(1)<<j;
            outvalue.add(solve<reverse>(child,live,need,rem));
        }
    }
    if(bytesused<200000000){
        bytesused+=key.size()+sizeof(Result)+128;
        memo.emplace(move(key),outvalue);
    }
    fixed.multiply(outvalue);
    return fixed;
}
int main(int argc,char **argv){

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
        Result answer[2];
        bool cap=false;
        int both=0;
        for(int dir=0;dir<2;dir++){
            Domains d={};
            nodes=0;
            memo.clear();bytesused=0;
            Vector need={};
            for(int j=0;j<types;j++){
                int u=edge[j].u,v=edge[j].v; need[j]=edge[j].count;
                nextEdge[j]=succ[v];prevEdge[j]=prevs[u];
                for(int t=25;t<n;t++){
                    bool ok=false;
                    if(dir)ok=plain[k][t][v-(u<v)]<limit;
                    else for(int x=0;x<limit;++x)if(out[k][t][x]+(out[k][t][x]>=u)==v)ok=true;
                    if(ok)d[t-25]|=M(1)<<j;
                }
            }
            d[0]&=succ[wire[24]];
            d[len-1]&=prevs[wire[n-1]];
            M active=(M(1)<<len)-1,used=(M(1)<<types)-1;
            try{answer[dir]=dir?solve<true>(d,active,need,used):solve<false>(d,active,need,used);}
            catch(int e){cap=true;if(e==2)timeout=true;}
            both+=nodes;
        }
        if(cap){puts("CAP");continue;}
        auto &a=answer[0];
        assert(a.peak==answer[1].peak);
        printf("%d ",both);
        for(int i=0;i<=a.peak;i++){
            assert(a.hist[i]==answer[1].hist[i]);
            if(a.hist[i])printf("%d:%llu ",i,a.hist[i]);
        }
        putchar('|');
        if(a.peak>=0){
            assert(a.path==answer[1].path);
            for(int t=0;t<n;t++)putchar(33+(t<25?wire[t]:a.path[t-25]));
        }
        puts("");
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
