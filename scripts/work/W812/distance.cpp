// Supplied 64-character windows only. Count changes, never supply replacements.
#include <cstdint>
#include <cassert>
#include <algorithm>
#include <array>
#include <numeric>
using namespace std;
using B=uint8_t;
using U=uint32_t;
using Word=uint64_t;
constexpr int A=30;
static inline int count(Word v){return __builtin_popcountll(v);}

// Rectangular assignment, only letters present. 1-based Hungarian potentials.
static int minimum(int n, int m, int cost[][A], const int *letters){
    int u[A+1]={},v[A+1]={},p[A+1]={},way[A+1]={};
    for(int row=1;row<=m;row++){
        p[0]=row;
        bool used[A+1]={};
        int slack[A+1],col=0;
        fill(slack,slack+n+1,10000);
        do{
            used[col]=true;
            int k=p[col],best=10000,next=-1;
            for(int j=1;j<=n;j++) if(!used[j]){
                int cur=cost[letters[k-1]][j-1]-u[k]-v[j];
                if(cur<slack[j]){slack[j]=cur;way[j]=col;}
                if(slack[j]<best){best=slack[j];next=j;}
            }
            assert(next>0);
            for(int j=0;j<=n;j++){
                if(used[j]){u[p[j]]+=best;v[j]-=best;}
                else slack[j]-=best;
            }
            col=next;
        }while(p[col]);
        do{
            int prev=way[col];
            p[col]=p[prev]; col=prev;
        }while(col);
    }
    // Independent optimum certificate. Dual prices lower-bound any injection.
    int primal=0,dual=0;
    bool seen[A+1]={};
    for(int j=1;j<=n;j++){
        if(p[j]){
            assert(!seen[p[j]]);seen[p[j]]=true;
            primal+=cost[letters[p[j]-1]][j-1];
        }
        assert(v[j]<=0);
        dual+=v[j];
    }
    for(int i=1;i<=m;i++){
        assert(seen[i]);dual+=u[i];
        for(int j=1;j<=n;j++) assert(u[i]+v[j]<=cost[letters[i-1]][j-1]);
    }
    assert(primal==dual);
    return primal;
}

struct Result{
    int local=65, exact=65, ties=0, count=0, solves=0, backward_empty=0;
    void add(int lower,int mincost){
        local=min(local,lower);
        if(mincost<exact){ties=0;exact=mincost;}
        if(mincost==exact)ties++;
    }
    void save(int *output){
        output[0]=local; output[1]=exact; output[2]=ties; output[3]=count;
        output[4]=solves;output[5]=backward_empty;
    }
};

extern "C" int distances(int n,int width,const B *Q,const B *C,const int8_t *D,
                         const B *text,int size,const B *y,int *output,int replay){
    assert(n>=2 && n<=A && size>=64);
    Word bad[A]={};
    U cols[64]={};
    U full=(1u<<n)-1;
    for(int t=0;t<64;t++){
        for(int v=0;v<n;v++){
            bool legal=false;
            for(int r=0;r<n+(!t);r++){
                if(D[width*r+y[t]]==v)legal=true;
                if(Q[width*r+C[v]]==y[t])cols[t]|=1u<<v;
            }
            assert(legal==bool((cols[t]>>v)&1));
            if(!legal)bad[v]|=Word(1)<<t;
        }
        if(!cols[t])return t;
    }
    Result all,words;
    // Visit positions of frequent letters first for the lower bound.
    int hist[A]={},order[A];
    for(int t=0;t<size;t++){assert(text[t]<n);hist[text[t]]++;}
    iota(order,order+n,0);
    sort(order,order+n,[&](int a,int b){return hist[a]>hist[b];});
    for(int off=0;off+64<=size;off++){
        bool word=!off || text[off-1]==n-1;
        all.count++;words.count+=word;
        const B *x=text+off;
        Word visit[A]={};
        for(int t=0;t<64;t++)visit[x[t]]|=Word(1)<<t;
        int cap=word?max(words.exact,all.exact):all.exact;
        int lower=0;
        for(int j=0;j<n && lower<=cap;j++){
            Word mask=visit[order[j]];
            if(!(mask&(mask-1)))continue;
            int best=65;
            for(int v=0;v<n;v++)best=min(best,count(mask&bad[v]));
            lower+=best;
        }
        if(replay){
            // Opposite direction, calculate cost thresholds per letter with
            // sets of columns. d[j][k] permits up to k misses on j.
            U d[A][65]; int visits[A]={},loss[A]={},cost=0;
            bool failed=false;
            for(int t=63;t>=0;t--){
                int j=x[t],s=visits[j]++;
                d[j][s]=full;
                for(int k=s;k>0;k--)d[j][k]=(d[j][k]&cols[t])|d[j][k-1];
                d[j][0]&=cols[t];
                if(!d[j][loss[j]]){
                    loss[j]++;cost++;failed=true;
                    if(cost>cap)break;
                }
            }
            assert(min(lower,cap+1)==min(cost,cap+1));
            all.backward_empty+=failed; words.backward_empty+=word && failed;
        }
        if(lower>cap)continue;
        int costs[A][A],letters[A],m=0;
        for(int i=0;i<n;i++)if(visit[i]){
            letters[m++]=i;
            for(int v=0;v<n;v++)costs[i][v]=count(visit[i]&bad[v]);
        }
        int result=minimum(n,m,costs,letters);
        assert(result>=lower);
        all.solves++;all.add(lower,result);
        if(word){words.solves++;words.add(lower,result);}
    }
    all.save(output); words.save(output+6);
    return -1;
}
