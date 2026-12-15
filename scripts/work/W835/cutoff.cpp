#include "timing.hpp"
#include <memory>
using Mask=__uint128_t;
using Windows=array<U,32>;
using Grid=array<array<bool,83>,83>;
int top(Mask w){
    return w>>64?127-__builtin_clzll(w>>64):63-__builtin_clzll(w);
}
int bottom(Mask w){
    return uint64_t(w)?__builtin_ctzll(w):64+__builtin_ctzll(w>>64);
}
struct Span {int lo,hi;};
struct Bounds {Span ends[2];};
struct Sets {Mask ends[2];};
struct Score {
    Budget budget{};
    int best=0,zero=0,both=0;
    uint64_t hash=0;
    I leaves=0;
    Grid *grid=nullptr;
    void enter(int t,int q,int r,int e,int count,Span x,Span y,int n){
        best=max(t,best);
        if(!x.lo && !y.lo)zero=max(zero,t);
        if(x.hi==82 && y.hi==82)both=max(both,t);
        hash=hash*1000000007+count+((((uint64_t(q*166+2*r+e)*83+x.lo)*83+x.hi)*83+y.lo)*83+y.hi);
        if(t==n){
            leaves+=I(x.hi-x.lo+1)*(y.hi-y.lo+1);
            if(grid)for(int i=x.lo;i<=x.hi;++i)for(int j=y.lo;j<=y.hi;++j)(*grid)[i][j]=true;
        }
    }
};
struct Scan {
    const Library &lib;
    const Model &m;
    const Text &wire;
    const Tables &tables;
    int direction,n;
    Score log{};
    int mark[83]={},bits[83]={};
    void direct(Deck deck,int q,int v,int t,Bounds cuts) {
        int r=find(deck.begin(),deck.end(),wire[t])-deck.begin();
        if(!r)return;
        int old=mark[r],w=lib.gaps.edge(v,old?t+1-old:0);
        if(!w)return;
        mark[r]=t+1;
        for(int e=0;e<=1;++e)if(!old || bits[r]==e){
            bits[r]=e;
            int base=e?r:1,len=e?83-r:r;
            if(t+1==n){
                log.enter(t+1,q,r,e,lib.gaps.nodes[w].count,cuts.ends[0],cuts.ends[1],n);
                continue;
            }
            Deck d=deck;
            swap(d[0],d[r]);
            for(int j=len-1;j>=1;--j)swap(d[base+j],d[base+tables.offsets[q+len][j]]);
            for(int extra:{0,1}){
                Bounds copy=cuts;
                auto &b=copy.ends[e];
                if(extra^((direction>>e)&1))b.lo=max(b.lo,len);
                else b.hi=min(b.hi,len-1);
                if(b.lo>b.hi)continue;
                int next=q+len-1+extra;
                log.budget.visit();
                log.enter(t+1,next,r,e,lib.gaps.nodes[w].count,copy.ends[0],copy.ends[1],n);
                direct(d,next,w,t+1,copy);
            }
        }
        mark[r]=old;
    }
    void positions(Windows p,int q,int t,int i,int j,Sets sets){
        int r=p[t];
        if(!r)return;
        bool fresh=!mark[r];
        if(fresh)mark[r]=t+1;
        auto [l,h]=lib.narrow(i,j,t,mark[r]);
        if(l<h)for(int e=fresh?0:bits[r];e<2;++e) {
            bits[r]=e;
            int dist=e?82-r:r-1;
            Windows z=p;
            auto &dst=tables.dest[q][2*r+e];
            for(int u=t+1;u<n;++u)z[u]=dst[p[u]];
            bool increasing=direction&(1<<e);
            Mask shorter=(Mask(1)<<(dist+1))-1;
            Mask take=increasing?shorter:~shorter;
            for(int call=0;call<=(t+1<n);++call) {
                Sets after=sets;
                if(t+1<n)after.ends[e]&=call?take:~take;
                if(!after.ends[e])continue;
                auto range=[](Mask a){return Span{bottom(a),top(a)};};
                int next=t+1==n?q:q+dist+call;
                log.enter(t+1,next,r,e,h-l,range(after.ends[0]),range(after.ends[1]),n);
                if(t+1<n){
                    log.budget.visit();
                    positions(z,next,t+1,l,h,after);
                }
            }
            if(!fresh)break;
        }
        if(fresh)mark[r]=0;
    }
};
bool short_arm(const Text &book,const Text &wire,const Model &m,int dir,int x,int y){
    // Independent full end tables on the three named characters.
    for(int bits=0;bits<8;++bits){
        int slots[3]={},owners[83]={};
        auto d=m.deck;
        I s=m.seed;
        bool ok=true;
        for(int i=0;i<int(wire.size());++i){
            int r=find(d.begin(),d.end(),wire[i])-d.begin(),l=book[i];
            if(!r || (slots[l] && slots[l]!=r) || (owners[r] && owners[r]!=l+1)){ok=false;break;}
            slots[l]=r;owners[r]=l+1;
            int e=bits>>l&1;
            int len=e?83-r:r;
            Model a=m;
            a.extra=(dir&(1<<e))?len>(e?y:x):len<=(e?y:x);
            a.move(d,s,r,e);
        }
        if(ok)return true;
    }
    return false;
}
int main(){
    string file,tag;
    int depth,count,tasks,ctrl;
    cin>>ctrl;
    map<I,unique_ptr<Tables>> cache;
    double ta=0,tb=0;
    while(cin>>file>>depth>>count>>tasks){
        auto text=readtext(file);
        vector<int> starts(count);
        for(auto &i:starts)cin>>i;
        Library lib(text,starts,depth);
        while(tasks--){
            Model m{};m.n=83;
            int want,x,y;
            cin>>tag>>m.seed>>want>>x>>y;
            for(auto &c:m.deck){int j;cin>>j;c=j;}
            Text w(depth);
            for(auto &c:w){int j;cin>>j;c=j;}
            assert(cin);
            if(!cache.count(m.seed))cache[m.seed]=make_unique<Tables>(m.seed);
            auto &tbl=*cache[m.seed];
            for(int dir=0;dir<4;++dir) {
                if(ctrl && depth==32 && dir!=want)continue;
                Scan a{lib,m,w,tbl,dir,depth},b{lib,m,w,tbl,dir,depth};
                Grid ga{},gb{};
                if(ctrl){a.log.grid=&ga;b.log.grid=&gb;}
                Bounds bounds{};
                Sets sets{};
                for(int e:{0,1}){
                    int j=dir>>e&1;
                    bounds.ends[e]={j,82-j};
                    for(int h=j;h<=82-j;++h)sets.ends[e]|=Mask(1)<<h;
                }
                Times cpu;
                a.direct(m.deck,0,0,0,bounds);
                cpu.add(cpu.a);
                Windows p{};
                for(int i=0;i<depth;++i)p[i]=find(m.deck.begin(),m.deck.end(),w[i])-m.deck.begin();
                b.positions(p,0,0,0,count,sets);
                cpu.add(cpu.b);
                auto &s=a.log;auto &z=b.log;
                assert(s.hash==z.hash && s.budget.visits==z.budget.visits && s.best==z.best &&
                       s.zero==z.zero && s.both==z.both && s.leaves==z.leaves);
                if(ctrl){
                    assert(ga==gb);
                    if(depth==32)assert(ga[x][y]);
                    else for(int i=bounds.ends[0].lo;i<=bounds.ends[0].hi;++i)
                        for(int j=bounds.ends[1].lo;j<=bounds.ends[1].hi;++j)
                            assert(ga[i][j]==short_arm(text,w,m,dir,i,j));
                }
                ta+=cpu.a;tb+=cpu.b;
                cout<<tag<<"."<<dir<<" "<<s.best<<" "<<s.zero<<" "<<s.both<<" "<<s.budget.visits
                    <<" "<<s.leaves<<" "<<s.hash<<" "<<cpu.a<<" "<<cpu.b<<endl;
                if(max(ta,tb)>405)return 0;
            }
        }
    }
}
