// Minimum number of contiguous intervals on the consumed raw draw.
// Among sorted starts there must be a cut at every length change.
// Adding more observations cannot eliminate an existing change.
#include "wider.cpp"
namespace bands {
using namespace wide;
struct State {
    const U *rank;
    int by_rank[T]={};
    int used[T]={},top=0;
    int runs=0;
    int place(int s,int d){
        int i=rank[s],p=-1,n=T;
        for(int k=0;k<top;k++){
            int t=used[k];
            if(t<i)p=max(p,t);
            else n=min(n,t);
        }
        assert(!by_rank[i]);
        int old=runs;
        int a=p<0?0:by_rank[p],b=n==T?0:by_rank[n];
        if(!a && !b)runs=1;
        else runs+=(a && a!=d)+(b && b!=d)-(a && b && a!=b);
        by_rank[i]=d;used[top++]=i;
        return old;
    }
    void remove(int old){by_rank[used[--top]]=0;runs=old;}
};
struct Trial {
    Index &g;
    State z;
    U* out;
    int limit;
    L nodes=0,partial=0,tail=0;
    clock_t deadline;
    void tick(){
        if(((++nodes)&65535)==0 && clock()>deadline)throw 1;
    }
    bool done(){
        for(int i=0;i<g.h;i++)out[i]=z.by_rank[z.rank[i]];
        return true;
    }
    // Fill the left side in one of two directions. An unknown right side
    // starts with its last covering block. All steps have nominal lengths.
    bool left(int x,int a,int right){
        tick();
        if(x==a)return right<0?done():after(right,-1);
        for(int n=2;n<=16 && x+n<=a;n++){
            if(!g.ok[x][x+n])continue;
            int k=z.place(x,n);
            if(z.runs<=limit && left(x+n,a,right))return true;
            z.remove(k);
        }
        return false;
    }
    bool prior(int x){
        tick();
        if(!x)return done();
        for(int u=max(0,x-16);u<=x-2;++u)if(g.ok[u][x]){
            int k=z.place(u,x-u);
            if(z.runs<=limit && prior(u))return true;
            z.remove(k);
        }
        return false;
    }
    bool after(int x,int origin){
        tick();
        if(x==g.h){++tail;return origin<0?done():prior(origin);}
        for(int i=2;i<=16;i++){
            int len=g.backward?i:18-i;
            int e=min(x+len,g.h);
            if(e<=g.last || !g.ok[x][e])continue;
            int k=z.place(x,len);
            if(z.runs<=limit && after(e,origin))return true;
            z.remove(k);
        }
        return false;
    }
    bool visit(int x,int outer=-1){
        tick();
        for(int i=g.nodes[x].child;i>=0;i=g.nodes[i].next){
            Node node=g.nodes[i];
            int a=node.start,s=node.step;
            if(!s){
                ++partial;
                int f=outer<0?a:outer;
                if(g.backward?after(f,a):left(0,f,a))return true;
                continue;
            }
            int k=z.place(a,s);
            if(z.runs<=limit && visit(i,outer<0?(g.backward?a+s:a):outer))return true;
            z.remove(k);
        }
        return false;
    }
};
}
extern "C" int intervals(int dir,const U* rank,int q,U* output,uint64_t* stats,double budget){
    bands::Trial t{wide::ix[dir],{rank},output,q,0,0,0,clock()+clock_t(budget*CLOCKS_PER_SEC)};
    try{
        int pass=t.visit(0);
        stats[0]=t.nodes;stats[1]=t.partial;stats[2]=t.tail;
        return pass;
    }catch(int){return -1;}
}
