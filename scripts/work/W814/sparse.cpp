// Anonymous decision for fixed anchors and a budget of nonidentity rows.
// Domains contain possible *post-gather slot numbers*, identity = Q[r].
// Adapted from W791/free.cpp. A single partition tree with independent
// inverse-position and literal gather checks for all decisions.
#include "../W798/banks.hpp"
#include <map>
#include <ctime>
#include <utility>
using namespace std;
namespace{
constexpr int N=83;
using Deck=array<Byte,N>;
int low(Wide x){return uint64_t(x)?__builtin_ctzll(x):64+__builtin_ctzll(x>>64);}
int sizeOf(Wide x){return __builtin_popcountll(x)+__builtin_popcountll(x>>64);}
struct Model{
    int n;
    const Byte *b,*s,*q;
    Deck where{},inv{};
    Wide all;
    // The literal row with reader r and partner j is S with its entries
    // at Q[r] and j exchanged. A single input slot x has only one
    // exceptional partner unless its common landing is the anchor.
    Wide barred[N][N]{};
    Model(int n,const Byte*b,const Byte*s,const Byte*q):n(n),b(b),s(s),q(q),all(bit(n)-1){
        for(int i=0;i<n;i++){where[b[i]]=i;inv[s[i]]=i;}
        for(int r=0;r<n;r++){
            int a=q[r];
            for(int j=0;j<n;j++){
                Deck row{};
                copy(s,s+n,row.begin());
                swap(row[a],row[j]);
                for(int dst=0;dst<n;dst++){
                    int x=row[dst],v=inv[x];
                    int land=v==a?j:v==j?a:v;
                    assert(land==dst);
                    if(x==r) barred[r][dst]|=bit(j);
                }
            }
            for(int j=0;j<n;j++){
                int k=inv[r];
                Wide excluded=k==a?bit(j):j==a?bit(k):j==k?all^bit(k):0;
                assert(barred[r][j]==excluded);
            }
        }
    }
    // Independent via row at the claimed destination. Every partner
    // in the current domain must put the queried slot at that place.
    void check(int r,int x,int dst,Wide domain)const{
        int a=q[r];
        if(dst==a) assert(domain==bit(inv[x]));
        else{
            if(domain&bit(dst)) assert(s[a]==x);
            if(domain&~bit(dst)) assert(s[dst]==x);
        }
    }
};
struct Event {int h,t,g;};
struct Tree{
    const Model&m;
    int H,f;
    const Byte*rows;
    vector<Event> events;
    int id[9][144]{};
    Tree(const Model&m,int H,int f,const Byte*w):m(m),H(H),f(f),rows(w){
        map<pair<int,int>,int> edges;
        for(int t=0;t<143;t++)for(int h=0;h<H;h++){
            if(t+f>=w[h*143]) continue;
            int g=w[h*143+1+f+t];
            int parent=t?id[h][t-1]:-1;
            auto [it,added]=edges.emplace(make_pair(parent,g),int(events.size()));
            if(added) events.push_back({h,t,g});
            id[h][t]=it->second;
        }
    }
};
struct Stop{};
struct Search {
    const Tree&p;
    const Model&m;
    int k,limit,cap;
    const Byte*guide;
    Wide domain[N];
    Byte reads[9*144]{};
    int splits=0,dead=0,byBank=0,byMark=0,byPair=0,deepest=0;
    long long queries=0;
    vector<pair<int,Wide>> trail;
    Search(const Tree&p,int k,int limit,int cap,const Byte*g):p(p),m(p.m),k(k),
        limit(limit),cap(cap),guide(g){
        fill(domain,domain+m.n,m.all);
    }
    void rewind(size_t target){
        while(trail.size()>target){
            auto [r,d]=trail.back();trail.pop_back();
            domain[r]=d;
        }
    }
    bool restrictRow(int r,Wide mask,Wide &active){
        Wide d=domain[r]&mask;
        if(!d){byPair++;return false;}
        if(d==domain[r]) return true;
        trail.emplace_back(r,domain[r]);domain[r]=d;
        if(!(d&bit(m.q[r]))){
            active|=bit(r);
            if(sizeOf(active)>k){
                for(Wide u=active;u;u&=u-1){
                    int j=low(u);assert(!(domain[j]&bit(m.q[j])));
                }
                byMark++;return false;
            }
        }
        return true;
    }
    bool verify(Wide bank,Wide active){
        assert(sizeOf(bank)<=limit && sizeOf(active)<=k && !(active&~bank));
        Deck y{};
        for(int j=0;j<m.n;j++){
            y[j]=active&bit(j)?low(domain[j]):m.q[j];
            assert(domain[j]&bit(y[j]));
        }
        for(int h=0;h<p.H;h++){
            Deck d{};
            copy(m.b,m.b+m.n,d.begin());
            for(int t=0;t+p.f<p.rows[h*143];t++){
                int g=p.rows[h*143+1+p.f+t],r=reads[p.id[h][t]];
                assert(d[r]==g && (bank&bit(r)));
                auto prev=d;
                for(int j=0;j<m.n;j++) d[j]=prev[m.s[j]];
                swap(d[m.q[r]],d[y[r]]);
                for(int j=0;j<m.n;j++) if(bank&bit(j)) assert(d[j]!=g);
            }
        }
        return true;
    }
    bool run(int e, int i,int x, Wide bank,Wide active){
        for(;e<int(p.events.size());e++){
            auto [h,t,g]=p.events[e];
            if(i==0) x=m.where[g];
            for(;i<t;i++){
                queries++;
                int r=reads[p.id[h][i]],a=m.q[r],z=m.inv[x];
                Wide d=domain[r];
                if(sizeOf(active)==k && (d&bit(a))) d=bit(a);
                // If z isn't the anchor, distinguish y=z from every
                // other partner. For z=a, different y all lead to
                // different places. Peel off one possibility at a time.
                if((d&(d-1)) && (z==a || (d&bit(z)))){
                    int y=z!=a?z:(d&bit(a))?a:low(d);
                    Wide left=d&~bit(y),right=bit(y);
                    assert(left && right && !(left&right) && (left|right)==domain[r]);
                    m.check(r,x,z==a?y:a,right);
                    if(z!=a) m.check(r,x,z,left);
                    if(splits>=cap) throw Stop{};
                    splits++;
                    if(guide ? guide[r]==y : y==a) swap(left,right);
                    size_t mark=trail.size();
                    for(Wide part:{left,right}){
                        Wide next=active;
                        if(restrictRow(r,part,next)){
                            if(run(e,i,x,bank,next)) return true;
                        }else dead++;
                        rewind(mark);
                    }
                    return false;
                }
                int dst=z==a?low(d):(d&bit(z))?a:z;
                m.check(r,x,dst,d);
                x=dst;
            }
            i=0;
            reads[e]=x;
            if(bank&bit(x)) continue;
            bank|=bit(x);
            bool ok=sizeOf(bank)<=limit;
            if(!ok) byBank++;
            for(Wide u=bank;ok && u;u&=u-1){
                int j=low(u);
                ok=restrictRow(x,~m.barred[x][j],active) &&
                   restrictRow(j,~m.barred[j][x],active);
            }
            if(!ok){dead++;deepest=max(deepest,t);return false;}
        }
        return verify(bank,active);
    }
};
}
extern "C" int sparse(int n,int H,int f,const Byte*b,const Byte*s,const Byte*q,const Byte*w,
                      int k,int limit,int cap,const Byte*guide,long long *out){
    Model m(n,b,s,q);
    Tree tree(m,H,f,w);
    Search z(tree,k,limit,cap,guide);
    int status;
    try{status=z.run(0,0,0,0,0);}
    catch(Stop&){status=-1;}
    if(!status) assert(z.dead==z.splits+1);
    assert(z.dead==z.byBank+z.byMark+z.byPair);
    out[0]=z.splits;out[1]=z.dead;out[2]=z.byBank;out[3]=z.byMark;out[4]=z.byPair;
    out[5]=z.deepest;out[6]=z.queries;
    return status;
}
