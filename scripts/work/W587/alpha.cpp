#include "marker.cpp"
using std::min;
using std::max;
static int sizeOf(Mask a){return __builtin_popcountll(a)+__builtin_popcountll(a>>64);}
static int low(Mask a){return uint64_t(a)?__builtin_ctzll(a):64+__builtin_ctzll(a>>64);}
static Mask bit(int a){return Mask(1)<<a;}

struct PairGraph {
    Mask adj[83]={},support=0;
    void edge(int a,int b){
        adj[a]|=bit(b);adj[b]|=bit(a);
        support|=bit(a)|bit(b);
    }
    int pairs(Mask left) const{
        left&=support;
        int result=0;
        while(left){
            Mask check=left;
            while(check){
                int a=low(check);
                Mask s=adj[a]&left;
                if(!(s&(s-1))){
                    left&=~(bit(a)|s);
                    result+=bool(s);
                    break;
                }
                check&=check-1;
            }
            if(!check){ // minimum degree two in a pseudoforest
                while(left){
                    int len=0;
                    Mask j=bit(low(left));
                    while(j){
                        int a=low(j);
                        left^=bit(a);++len;
                        j=adj[a]&left;
                    }
                    result+=len/2;
                }
            }
        }
        return result;
    }
};
struct Minima {
    uint64_t hist[84]={},lo=0,hi=0,last=0;
};
struct Parser {
    Output *out;
    Minima *report;
    int m,n,mod;
    bool suffix,wild=false;
    U x[256];
    int first[83],code[83]={};
    Mask occur[83]={},adj[83]={},all=0,start;
    PairGraph graph[2];
    int best=999;
    Mask previous=0;
    int prevCost=-1;
    bool prevRoom=false;
    void init(const U *y){
        int pred[83];
        std::fill_n(pred,83,-1);
        std::fill_n(first,83,n);
        start=bit(y[0]);
        for(int i=0;i<n;++i){
            int a=x[i]=y[suffix?n-1-i:i];
            all|=bit(a);
            first[a]=min(first[a],i);
            if(i){
                adj[x[i-1]]|=bit(a);
                adj[a]|=bit(x[i-1]);
                int &u=pred[y[i]];
                if(u==-1)u=y[i-1];
                else if(u!=y[i-1])u=-2;
            }
        }
        wild=pred[y[0]]==-1;
        for(int v=0;v<83;v++)if(pred[v]>=0){
            graph[1].edge(v,pred[v]);
            if(v!=y[0])graph[0].edge(v,pred[v]);
        }
    }
    void hit(Mask signs,int end,bool room){
        out->hit(signs,end);
        if(previous!=signs || prevRoom!=room){
            Mask free=all^signs;
            int k=sizeOf(free);
            int pairs=graph[room].pairs(free);
            if(room && wild && (free&start)){
                int smaller=graph[0].pairs(free^start);
                pairs=max(pairs,smaller+(k-1>2*smaller));
            }
            prevCost=k-pairs;
            prevRoom=room;
            previous=signs;
        }
        ++report->hist[prevCost];
        if(prevCost<best){
            best=prevCost;
            report->lo=signs;report->hi=signs>>64;report->last=end;
        }
    }
    // A selected sign is incompatible with all neighboring ranks anywhere.
    // Previously skipped ranks can no longer debut. Every intervening copy
    // of a selected rank forces the next boundary.
    void visit(int p,Mask signs,Mask banned,Mask used,bool leftRoom){
        int v=x[p],old=code[v];
        for(int k=1;k<=m;++k){
            if(p+k<n && (signs&bit(x[p+k])))break;
            int z=k%mod;
            if(old ? old!=z+1 : bool(used&bit(z)))continue;
            int q=p+k+1;
            if(q>=n){
                hit(signs,k,suffix ? q>n : leftRoom);
                continue;
            }
            int u=x[q];
            if(banned&bit(u))continue;
            if(first[u]!=q && !(signs&bit(u)))continue;
            code[v]=z+1;
            visit(q,signs|bit(u),banned|adj[u],used|bit(z),leftRoom);
            code[v]=old;
        }
    }
    void run(){
        for(int p=0;p<=m;++p)if(first[x[p]]==p)
            visit(p,bit(x[p]),adj[x[p]],0,p<m);
    }
};
extern "C" void minimum(const U *y,int n,int m,bool mod5,bool suffix,Output *a,Minima *b){
    Parser z{};
    z.n=n;z.m=m;z.mod=mod5?5:127;z.suffix=suffix;
    z.out=a;z.report=b;z.init(y);z.run();
}
