// Minimum number of blocks departing from a fixed table. All implied
// starts in the represented interval are retained, even on departures.
#include "wider.cpp"
namespace deviation {
using namespace wide;
struct Cost {
    const U* bin;
    int peak[6]={},freq[6][17]={};
    int used[T]={};
    int value=0;
    int insert(int s,int d){
        int k=bin[s],old=peak[k];
        int n=++freq[k][d];
        if(n>old)peak[k]=n;
        else ++value;
        used[s]=d;
        return old;
    }
    void drop(int s,int old){
        int k=bin[s];
        --freq[k][used[s]];
        used[s]=0;
        if(peak[k]==old)--value;
        peak[k]=old;
    }
    int clip(int s,int h){
        int k=bin[s];
        for(int d=max(2,h-s);d<=16;d++)if(freq[k][d]==peak[k])return d;
        return 0;
    }
};
struct Minimize {
    Index &g;
    Cost &z;
    U* witness;
    int best=100;
    L nodes=0,projections=0,leaves=0;
    clock_t limit=0;
    void tick(){
        if(((++nodes)&65535)==0 && clock()>limit)throw 1;
    }
    void complete(int s){
        ++leaves;
        int n=z.clip(s,g.h);
        int score=z.value+!n;
        if(score>=best)return;
        best=score;
        for(int t=0;t<g.h;t++)witness[t]=z.used[t];
        witness[s]=n?n:16;
    }
    void before(int end,int clip){
        tick();
        if(end==0){complete(clip);return;}
        for(int u=max(0,end-16);u<=end-2;u++){
            if(!g.ok[u][end])continue;
            int k=z.insert(u,end-u);
            if(z.value<best)before(u,clip);
            z.drop(u,k);
        }
    }
    void after(int s,int a){
        tick();
        if(g.h-s<=16 && g.ok[s][g.h]){
            if(a>0)before(a,s);else complete(s);
            if(z.value>=best)return;
        }
        for(int e=min(s+16,g.h-1);e>=max(g.last+1,s+2);e--){
            if(!g.ok[s][e])continue;
            int k=z.insert(s,e-s);
            if(z.value<best)after(e,a);
            z.drop(s,k);
        }
    }
    void left(int s,int a,int b){
        if(s==a){after(b,0);return;}
        tick();
        for(int e=min(a,s+16);e>=s+2;e--){
            if(!g.ok[s][e])continue;
            int k=z.insert(s,e-s);
            if(z.value<best)left(e,a,b);
            z.drop(s,k);
        }
    }
    void visit(int p,int outer=-1){
        tick();
        for(int i=g.nodes[p].child;i>=0;i=g.nodes[i].next){
            Node node=g.nodes[i];
            int a=node.start,s=node.step;
            if(!s){
                ++projections;
                int f=outer<0?a:outer;
                if(g.backward)after(f,a);
                else left(0,f,a);
            }else{
                int k=z.insert(a,s);
                if(z.value<best)visit(i,outer<0?(g.backward?a+s:a):outer);
                z.drop(a,k);
            }
            if(z.value>=best)break;
        }
    }
};
}
extern "C" int overrides(int dir,const U* bin,U *out,uint64_t* stats,double budget,int upper){
    deviation::Cost c{bin};
    deviation::Minimize job{wide::ix[dir],c,out};
    job.best=upper;
    job.limit=clock()+clock_t(budget*CLOCKS_PER_SEC);
    try{job.visit(0);}catch(int){return -1;}
    stats[0]=job.nodes;stats[1]=job.projections;stats[2]=job.leaves;
    return job.best;
}
