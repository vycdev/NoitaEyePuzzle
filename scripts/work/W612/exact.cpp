// Anonymous exact cover above a target. Slacks are scaled integers.
#include <cstdint>
#include <cstdio>
#include <cassert>
#include <array>
#include <algorithm>
#include <vector>
#include <chrono>
using namespace std;
using Mask=__uint128_t;
struct Col{int64_t gap;Mask row;int d,id,size;};
vector<Col> menu,adj[83];
int degrees[83],order0[83],answer[28];
uint64_t nodes=0;
long long limit;
auto start=chrono::steady_clock::now();
bool timeout=false;
bool dfs(Mask left,int k,int d,int64_t rem){
    if((++nodes&8191)==0 && chrono::steady_clock::now()-start>chrono::seconds(limit)){
        timeout=true;return false;
    }
    int n=__builtin_popcountll((uint64_t)left)+__builtin_popcountll((uint64_t)(left>>64));
    if(n<k||n>5*k||k<d||d<0||rem<0)return false;
    if(!k)return true;
    int pivot=-1,degree=100000000;
    int64_t bound=0;
    for(int x:order0)if(left&(Mask(1)<<x)){
        int found=0;
        for(auto& c:adj[x]){
            if(c.gap>rem)break;
            if((d==0&&c.d)||(d==k&&!c.d)||(c.row&left)!=c.row)continue;
            if(!found)bound+=c.gap;
            if(++found>=degree)break;
        }
        if(!found||bound>rem*5)return false;
        if(found<degree){degree=found;pivot=x;}
    }
    for(auto& c:adj[pivot]){
        if(c.gap>rem)break;
        if((d==0&&c.d)||(d==k&&!c.d)||(c.row&left)!=c.row)continue;
        answer[k-1]=c.id;
        if(dfs(left^c.row,k-1,d-c.d,rem-c.gap))return true;
        if(timeout)return false;
    }
    return false;
}
int main(){
    int q,n;
    long long rem;
    assert(scanf("%d%d%lld%lld",&q,&n,&rem,&limit)==4);
    for(int i=0;i<n;i++){
        int id,d;long long gap;Mask m=0;int size=0;
        assert(scanf("%d%d%lld",&id,&d,&gap)==3);
        for(int j=0;j<5;j++){
            int x;assert(scanf("%d",&x)==1);
            if(x){m|=Mask(1)<<(x-1);size++;}
        }
        for(int j=0;j<83;j++)if(m&(Mask(1)<<j))adj[j].push_back({gap,m,d,id,size});
    }
    for(int j=0;j<83;j++){
        order0[j]=j;
        sort(adj[j].begin(),adj[j].end(),[](const Col& a,const Col& b){
            return a.gap!=b.gap?a.gap<b.gap:a.id<b.id;
        });
    }
    stable_sort(order0,order0+83,[](int a,int b){return adj[a].size()<adj[b].size();});
    bool hit=dfs((Mask(1)<<83)-1,27,q,rem);
    printf("%s %llu",hit?"yes":timeout?"cap":"no",(unsigned long long)nodes);
    if(hit)for(int a:answer)printf(" %d",a);
    puts("");
}
