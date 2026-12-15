// Reuse both one-panel enumerators from visit.cpp. Here the rows have
// different lengths. Cache the complete alternatives for each individual
// prefix, and only charge its splits once per packet, route and model.
#include "visit.cpp"
#include <memory>
#include <numeric>
namespace{
#ifdef LONG_PREFIX
constexpr int width=33;
#else
constexpr int width=10;
#endif
struct One {
    Check c{};
    bool done[9][width+1]{};
    vector<Path> options[9][width+1];
    int frame,active[9],length[9],H=0;
    Path cert[9];
    One(int n,int m,int d,int f,int route,int limit,int cap,
        const Byte *b,const Byte *s,const Byte *q,const Byte *rows):frame(f){
        c.n=n;c.m=m;c.d=d;c.lim=limit;c.route=route;c.cap=cap;
        c.b=b;c.s=s;c.q=q;c.rows=rows;
        for(int i=0;i<n;i++){c.inv[s[i]]=i;c.where[b[i]]=i;}
    }
    const Byte *input(int j){return c.rows+width*j+frame-1;}
    vector<Path>& pairs(int j){
        int l=length[j];
        auto &v=options[j][l];
        if(!done[j][l]){
            done[j][l]=true;c.len=l;
            if(c.route){
                Byte land[width];
                Deck deck{};
                copy(c.b,c.b+c.n,deck.begin());
                c.literal(0,input(j),deck,Path{},land,v);
            }else c.forward(0,input(j),c.where,Path{},v);
            set<pair<Wide,Wide>> keep;
            size_t k=0;
            for(auto &z:v) if(keep.emplace(z.in,z.out).second) v[k++]=z;
            v.resize(k);
        }
        return v;
    }
    void replay(Wide used){
        for(int i=0;i<H;i++){
            int h=active[i];
            auto &u=cert[h];
            Deck deck{};
            copy(c.b,c.b+c.n,deck.begin());
            for(int t=0;t<length[h];t++){
                int r=u.reads[t],g=input(h)[t];
                assert((used&bit(r)) && deck[r]==g);
                auto before=deck;
                for(int j=0;j<c.n;j++) deck[j]=before[c.s[j]];
                if(u.mask>>t&1) swap(deck[c.q[r]],deck[c.q[(r+c.d)%c.n]]);
                for(int j=0;j<c.n;j++) if(used&bit(j)) assert(deck[j]!=g);
            }
        }
        assert(weight(used)<=c.lim);
    }
    bool join(int depth,Wide used,Wide out){
        if(depth==H){replay(used);return true;}
        int h=active[depth];
        bool first=true;
        for(auto &p:pairs(h)){
            if(weight(used|p.in)>c.lim) continue;
            if(!c.route){
                if((p.out&used)||(p.in&out)) continue;
            }else{
                bool ok=true;
                for(int i=0;i<depth;i++){
                    auto &v=cert[active[i]];
                    if(v.in&p.out || v.out&p.in){ok=false;break;}
                }
                if(!ok) continue;
            }
            if(!first)c.split();
            first=false;
            cert[h]=p;
            if(join(depth+1,used|p.in,out|p.out)) return true;
        }
        return false;
    }
    bool feasible(const Byte *lengths){
        H=0;
        for(int i=0;i<c.m;i++){
            length[i]=int(lengths[i])+1-frame;
            if(length[i]>0) active[H++]=i;
        }
        if(c.route) reverse(active,active+H);
        return join(0,0,0);
    }
};
}
extern "C" int smallest(int n,int m,int M,int limit,const Byte *models,const Byte *rows,
                        int count,const Byte *plans,int cap,int *receipt){
    // Full rectangle first, then increasing cost. One positive witness
    // suffices to discard a candidate. To retain it, test every cell.
    vector<unique_ptr<One>> obj[2];
    for(int model=0;model<M;model++){
        const Byte*b=models+model*3*n;
        for(int f:{1,3}) for(int d=1;d<n;d++) for(int route:{0,1})
            obj[route].emplace_back(make_unique<One>(n,m,d,f,route,limit,cap,b,b+n,b+2*n,rows));
    }
    int cells=obj[0].size(),start=0,probes=0;
    int result=-2;
    try{
        for(int k=0;k<count;k++){
            bool ruled=true;
            for(int j=0;j<cells;j++){
                int index=(j+start)%cells;
                bool ok=obj[0][index]->feasible(plans+k*m);
                assert(ok==obj[1][index]->feasible(plans+k*m));
                probes++;
                if(ok){
                    ruled=false;
                    start=index;
                    break;
                }
            }
#ifdef LONG_PREFIX
            if(ruled){result=k+1;break;}
#else
            if(!k && !ruled){result=-1;break;}
            if(k && ruled){result=k;break;}
#endif
        }
    }catch(Exhausted&){result=-3;}
    receipt[0]=probes;
    for(int route=0;route<2;route++){
        for(auto &e:obj[route]){
            receipt[1+route]+=e->c.splits;
            receipt[3+route]=max(receipt[3+route],e->c.splits);
        }
    }
    return result;
}
