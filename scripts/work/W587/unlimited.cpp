#include "alpha.cpp"

// mode 0 exact, 1 modulo five, 2 arbitrary deterministic.
struct Open : Parser {
    uint64_t nodes=0,cap;
    int mode,bestK=0,D,stop=0;
    Mask chosen=0;
    int owner[256]={};
    int pairing(Mask signs,bool room){
        Mask free=all^signs;
        int p=graph[room].pairs(free);
        if(room && wild && (free&start)){
            int q=graph[0].pairs(free^start);
            p=max(p,q+(sizeOf(free)-1>2*q));
        }
        return p;
    }
    void save(Mask signs,int end,bool room,int pairs){
        if(!room)pairs=pairing(signs,false);
        int cost=D-sizeOf(signs)-pairs;
        if(cost<best){best=cost;chosen=signs;bestK=end;}
    }
    void go(int p,Mask signs,Mask banned,int pairs){
        if(++nodes>cap)return;
        int a=x[p],old=code[a],s=sizeOf(signs);
        // To add t distinct signs, all preceding new signs have to
        // close a gap. The current sign might already own a code.
        int need=D-s-pairs-best+1;
        if(mode==1 && need>5-s)return;
        if(need>0){
            int budget=n-1-p;
            if(old){budget-=2;--need;}
            for(int gap=1;need>0 && budget>=0;++gap){
                if(!owner[mode==1?gap%5:gap]){
                    budget-=gap+1;
                    --need;
                }
            }
            if(budget<0)return;
        }
        int next=p+1;
        for(;next<n && !(signs&bit(x[next]));++next){}
        if(next==n){
            if(mode==0 && old){
                int k=old-1;
                if(k>=n-1-p)save(signs,k,!suffix || k>n-1-p,pairs);
            }else if(mode==1){
                for(int k=n+1;k<=n+5;++k){
                    if(old ? old==1+k%5 : !owner[k%5]){
                        save(signs,k,true,pairs);
                        break;
                    }
                }
            }else save(signs,n+1,true,pairs);
        }
        if(D-s-pairs>=best && mode==1 && s>=5)return;
        int limit=min(n-1,next);
        for(int q=p+2;q<=limit;++q){
            int u=x[q],k=q-1-p,z=mode==1?k%5:k;
            if(banned&bit(u))continue;
            if(first[u]!=q && !(signs&bit(u)))continue;
            if(old && mode!=2 && old!=1+z)continue;
            int prevOwner=owner[z];
            if(prevOwner && prevOwner!=1+a)continue;
            Mask added=signs|bit(u);
            int after=added==signs?pairs:pairing(added,true);
            owner[z]=a+1;code[a]=z+1;
            go(q,added,banned|adj[u],after);
            owner[z]=prevOwner;code[a]=old;
            if(nodes>cap || best<=stop)return;
        }
    }
    void search(){
        D=sizeOf(all);
        save(0,0,true,pairing(0,true));
        for(int p=0;p<n && best>stop && nodes<=cap;++p)if(first[x[p]]==p)
            go(p,bit(x[p]),adj[x[p]],pairing(bit(x[p]),true));
    }
};
extern "C" void unlimited(const U *y,int n,int mode,int post,uint64_t *result){
    Open z{};
    z.n=n;z.mode=mode;z.suffix=post;z.cap=300000000;
    z.init(y);z.search();
    result[0]=z.nodes;result[1]=z.best;result[2]=z.chosen;
    result[3]=z.chosen>>64;result[4]=z.bestK;
}
