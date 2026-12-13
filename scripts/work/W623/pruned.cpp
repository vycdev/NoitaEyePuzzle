#include <cstdio>
#include <vector>
#include <algorithm>
#include <cassert>
#include <ctime>
#include <utility>
using namespace std;
using B=unsigned char;
B plain[64][136][82],out[64][136][29];
B wire[136],current[136],witness[136];
int n,k,limit,hist[136],best;
struct Edge {int u,v,remain,first,last;};
vector<Edge> edges;
vector<int> nextedge[83],prevedge[83],early[136],late[136];
long long nodes;
bool connected(int x,bool backwards){
    int q[83]={x},size=1;
    bool seen[83]={};
    seen[x]=true;
    int count=0;
    for(int i=0;i<size;i++){
        auto &choices=backwards?prevedge[q[i]]:nextedge[q[i]];
        for(int id:choices){
            auto &e=edges[id];if(!e.remain)continue;
            count+=e.remain;
            int y=backwards?e.u:e.v;
            if(!seen[y]){q[size++]=y;seen[y]=true;}
        }
    }
    int total=0;
    for(auto &e:edges)total+=e.remain;
    return total==count;
}
int opposite[136];
template<bool back> void walk(int t,int x,int d){
    if(++nodes>20000000)throw 1;
    if(back?t==24:t==n){
        if(x!=(back?wire[24]:wire[n-1]))return;
        if(back)opposite[d]++;
        else{
            hist[d]++;
            if(d>best){best=d;copy(current,current+n,witness);}
        }
        return;
    }
    if(t%12==0 && !connected(x,back))return;
    int required=-1;
    for(int id:back?early[t]:late[t]){
        if(edges[id].remain==0)continue;
        if(required!=-1 || edges[id].remain>1)return;
        required=id;
    }
    auto &choices=back?prevedge[x]:nextedge[x];
    for(int id:choices){
        auto &e=edges[id];
        if(!e.remain || (required>=0&&id!=required))continue;
        if(back){
            int z=e.v-(e.u<e.v);
            if(plain[k][t][z]>=limit)continue;
        }else{
            int a=0;
            while(a<limit && out[k][t][a]+(out[k][t][a]>=e.u)!=e.v)++a;
            if(a==limit)continue;
            current[t]=e.v;
        }
        e.remain--;
        walk<back>(t+(back?-1:1),back?e.u:e.v,d+(e.v!=wire[t]));
        e.remain++;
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
        int mult[83][83]={};
        for(int t=25;t<n;t++)mult[wire[t-1]][wire[t]]++;
        edges.clear();
        for(auto &v:nextedge)v.clear();
        for(auto &v:prevedge)v.clear();
        for(auto &v:early)v.clear();
        for(auto &v:late)v.clear();
        bool ok=true;
        for(int u=0;u<83;u++)for(int v=0;v<83;v++)if(mult[u][v]){
            int lo=n,hi=0;
            for(int t=25;t<n;++t) if(plain[k][t][v-(u<v)]<limit){
                lo=min(lo,t);hi=t;
            }
            if(!hi){ok=false;continue;}
            int id=edges.size();
            early[lo].push_back(id);late[hi].push_back(id);
            nextedge[u].push_back(id);prevedge[v].push_back(id);
            edges.push_back({u,v,mult[u][v],lo,hi});
        }
        fill(hist,hist+n,0);fill(opposite,opposite+n,0);
        copy(wire,wire+25,current);
        best=-1;nodes=0;
        bool cap=false;
        if(ok)try{walk<false>(25,wire[24],0);}catch(int){cap=true;}
        long long forward=nodes;
        nodes=0;
        for(auto &e:edges)e.remain=mult[e.u][e.v];
        if(ok)try{walk<true>(n-1,wire[n-1],0);}catch(int){cap=true;}
        if(cap){puts("CAP");continue;}
        assert(equal(hist,hist+n,opposite));
        printf("%lld ",forward+nodes);
        for(int d=0;d<n;d++)if(hist[d])printf("%d:%d ",d,hist[d]);
        putchar('|');
        if(best>=0)for(int t=0;t<n;t++)putchar(witness[t]+33);
        puts("");
    }
    printf("%.6f\n",double(clock()-start)/CLOCKS_PER_SEC);
}
