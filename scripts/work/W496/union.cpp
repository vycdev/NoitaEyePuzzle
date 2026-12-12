// Exact maximum-coverage decision on already-certified nonnegative prices.
#include <cstdio>
#include <cstdlib>
#include <cassert>
#include <vector>
#include <algorithm>
#include <chrono>
#include <cstdint>
using namespace std;
using Price=long long;
constexpr int N=116;
struct Row {Price cost; vector<int> vertices; int active=0;};
vector<Row> rows;
vector<int> contains[N];
Price marginal[N];
int path[N],solution[N];
long long visited;
int n;
using Clock=chrono::steady_clock;
Clock::time_point start;
double elapsed(){return chrono::duration<double>(Clock::now()-start).count();}

#ifdef EXACT
#include "leaf.h"
#endif

bool possible(int level,int slots,const int *available,int size,Price need){
#ifdef EXACT
    if(((++visited)&16383)==0&&elapsed()>time_limit)throw 1;
#else
    if(((++visited)&16383)==0&&elapsed()>300)throw 1;
#endif
    if(need<=0 && slots==0){
#ifdef EXACT
        if(!grade(level))return false;
#endif
        fill(solution,solution+N,-1);
        copy(path,path+level,solution);
        return true;
    }
    if(slots==0||size<slots)return false;
#ifdef EXACT
    if(slots==1){
        for(int j=0;j<size;++j)if(marginal[available[j]]>=need){
            path[level]=available[j];
            if(grade(level+1)){
                copy(path,path+level+1,solution);
                return true;
            }
        }
        return false;
    }
#endif
    int v[N];
    // Before sorting, find a cheap upper bound by retaining the largest gains.
    Price upper=0,top[N+1]={};
    for(int j=0;j<size;++j){
        Price gain=marginal[available[j]];
        if(gain>top[slots-1]){
            upper+=gain-top[slots-1];
            int l=slots-1;
            while(l&&top[l-1]<gain){top[l]=top[l-1];--l;}
            top[l]=gain;
        }
    }
    if(upper<need)return false;
    copy(available,available+size,v);
    sort(v,v+size,[](int a,int b){
#ifdef EXACT
        if(reverse_ties && marginal[a]==marginal[b])return a>b;
#endif
        return marginal[a]!=marginal[b]?marginal[a]>marginal[b]:a<b;});
    for(int j=0;j+slots<=size;++j){
        if(upper<need)break;
#ifdef FOURTEEN
        if((size-j+level==21 || (j==0 && size+level<21)) &&
           !possible_union(level,v+j,size-j))break;
#endif
        int x=v[j];
        path[level]=x;
        Price before=marginal[x];
        for(int i:contains[x]){
            auto &r=rows[i];
            if(!r.active++)for(int u:r.vertices)marginal[u]-=r.cost;
        }
        bool sat=possible(level+1,slots-1,v+j+1,size-j-1,need-before);
        for(int i:contains[x]){
            auto &r=rows[i];
            if(!--r.active)for(int u:r.vertices)marginal[u]+=r.cost;
        }
        if(sat)return true;
        if(j+slots<size)upper+=marginal[v[j+slots]]-before;
    }
    return false;
}

int main(int argc,char** argv){
#ifdef EXACT
    time_limit=atof(argv[1]);
#endif
    int m,lo,hi;
    Price target;
    assert(scanf("%d%d%d%d%lld",&n,&m,&lo,&hi,&target)==5);
    assert(n<=N&&lo>=1&&lo<=hi&&hi<=n);
    rows.resize(m);
    for(int i=0;i<m;++i){
        auto &r=rows[i];
        int length;
        assert(scanf("%lld%d",&r.cost,&length)==2);
        for(int j=0;j<length;++j){
            int x;
            assert(scanf("%d",&x)==1);
            r.vertices.push_back(x);
            contains[x].push_back(i);
            marginal[x]+=r.cost;
        }
    }
#ifdef EXACT
    assert(getchar()=='\n');
    read_data();
#endif
    start=Clock::now();
    int available[N];
    for(int j=0;j<n;++j)available[j]=j;
    for(int k=lo;k<=hi;++k){
        try {
            bool yes=possible(0,k,available,n,target);
#ifdef EXACT
            printf("%lld ",leaves);
#endif
            printf("%s %d %lld %.6f",yes?"sat":"unsat",k,visited,elapsed());
            if(yes)for(int j=0;j<k&&solution[j]>=0;++j)printf(" %d",solution[j]);
            puts("");
            fflush(stdout);
            if(yes)return 0;
        }catch(int){
#ifdef EXACT
            printf("%lld ",leaves);
#endif
            printf("cap %d %lld %.6f\n",k,visited,elapsed());return 0;}
    }
}
