#include <cstdio>
#include <cassert>
#include <vector>
#include <algorithm>
#include <unordered_map>
#include <ctime>
using namespace std;
using B=unsigned char;
using Mask=__uint128_t;
using Count=unsigned long long;
struct Hash {
    size_t operator()(Mask u)const{
        size_t a=u,b=u>>64;
        a^=b*0x9E3779B97F4A7C15ULL;
        a^=a>>30;a*=0xBF58476D1CE4E5B9ULL;
        a^=a>>27;a*=0x94D049BB133111EBULL;
        return a^(a>>31);
    }
};
struct Poly {int offset,size;B take;};
struct Edge {int u,v;Mask group;};
struct Point {Count freq;int d;};
unordered_map<Mask,Poly,Hash> memo;
vector<Point> pool;
B plain[64][136][82],out[64][136][29],wire[136],best[136];
vector<Edge> succ[83],prevs[83];
int n,k,limit;
Mask allowed[136],deadline[136],first[136],last[136];
int states;
template<bool back> Poly solve(Mask rem,int x,int t){
    if(!rem)return {0,1,0};
    auto it=memo.find(rem);
    if(it!=memo.end())return it->second;
    if(++states>2000000)throw 1;
    Count sum[136]={};
    int peak=-1,choice=0;
    Mask due=rem&(back?first[t]:last[t]);
    bool connected=true;
    if(t%13==0){
        int list[83]={x},size=1;
        bool seen[83]={};seen[x]=true;
        Mask found=0;
        for(int i=0;i<size;i++)for(auto &e:back?prevs[list[i]]:succ[list[i]]){
            if(!(e.group&rem))continue;
            found|=e.group;
            int y=back?e.u:e.v;
            if(!seen[y]){seen[y]=true;list[size++]=y;}
        }
        connected=(found&rem)==rem;
    }
    if(connected && !(due&(due-1)))for(auto &e:back?prevs[x]:succ[x]){
        Mask candidates=e.group&rem;
        if(!candidates || !(allowed[t]&candidates) || (due && !(candidates&due)))continue;
        int y=back?e.u:e.v;
        Poly child=solve<back>(rem^(candidates&-candidates),y,t+(back?-1:1));
        for(int i=0;i<child.size;i++){
            Point z=pool[child.offset+i];
            int d=z.d+(wire[t]!=e.v);
            if(sum[d]+z.freq<sum[d])throw 2;
            sum[d]+=z.freq;
            if(d>peak){peak=d;choice=y;}
        }
    }
    int begin=pool.size();
    if(begin>20000000)throw 3;
    for(int d=0;d<=peak;d++)if(sum[d])pool.push_back({sum[d],d});
    Poly result={begin,int(pool.size())-begin,B(choice)};
    memo.emplace(rem,result);
    return result;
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
        int mult[83][83]={};
        for(int t=25;t<n;t++)mult[wire[t-1]][wire[t]]++;
        for(auto &v:succ)v.clear();
        for(auto &v:prevs)v.clear();
        fill(first,first+136,0);fill(last,last+136,0);
        Mask full=0;
        for(int u=0;u<83;u++)for(int v=0;v<83;v++)if(mult[u][v]){
            Mask group=((Mask(1)<<mult[u][v])-1)*(full+1);
            full|=group;
            int lo=135,hi=0;
            for(int t=25;t<n;t++)if(plain[k][t][v-(u<v)]<limit){lo=min(t,lo);hi=t;}
            if(hi){first[lo]|=group;last[hi]|=group;}
            succ[u].push_back({u,v,group});prevs[v].push_back({u,v,group});
        }
        Count counts[2][136]={};
        int total=0;bool cap=false;
        for(int dir=0;dir<2;dir++){
            memo.clear();pool.clear();pool.push_back({1,0});states=0;
            fill(allowed,allowed+136,0);
            for(auto &list:succ)for(auto &e:list)for(int t=25;t<n;t++){
                bool valid=false;
                if(dir)valid=plain[k][t][e.v-(e.u<e.v)]<limit;
                else for(int x=0;x<limit;++x)if(out[k][t][x]+(out[k][t][x]>=e.u)==e.v)valid=true;
                if(valid)allowed[t]|=e.group;
            }
            try{
                Poly result=dir?solve<true>(full,wire[n-1],n-1):solve<false>(full,wire[24],25);
                for(int i=0;i<result.size;i++){
                    Point p=pool[result.offset+i];
                    counts[dir][p.d]=p.freq;
                }
                if(!dir && result.size){
                    copy(wire,wire+25,best);
                    Mask rem=full;
                    for(int t=25;t<n;t++){
                        int x=best[t-1],y=best[t]=memo.at(rem).take;
                        for(auto &e:succ[x])if(e.v==y){
                            Mask a=e.group&rem;
                            assert(a);rem^=a&-a;
                        }
                    }
                    assert(!rem && best[n-1]==wire[n-1]);
                }
            }catch(int reason){cap=true;fprintf(stderr,"cap %d %d %d %d %d\n",reason,n,k,limit,dir);}
            total+=states;
        }
        if(cap){puts("CAP");continue;}
        assert(equal(counts[0],counts[0]+n,counts[1]));
        printf("%d ",total);
        bool has=false;
        for(int d=0;d<n;d++)if(counts[0][d]){printf("%d:%llu ",d,counts[0][d]);has=true;}
        putchar('|');
        if(has)for(int t=0;t<n;t++)putchar(best[t]+33);
        puts("");
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
